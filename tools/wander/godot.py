"""Running Godot: off-screen (inside a headless `cage` compositor) or on the user's desktop."""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from .paths import CAGE_ROOT, GODOT, ROOT

NOISE = re.compile(r"xkbcomp|Symbol map|Multiple symbols|Using last definition|Using F2|ignoring XF86|Errors from xkbcomp"
                   r"|^\s*$|wlr_xdg_surface|failed to read Wayland events|Couldn't get Vulkan surface capabilities"
                   r"|swap_chain_resize|^Godot Engine v|^Vulkan |^\s+at: |\[INFO\]|xdg-toplevel-icon|XDG activation|FIFO protocol|glamor|parse RenderingServer meshes at runtime|were leaked at exit|Pages in use exist at exit|BUG: Unreferenced static string|resources still in use at exit|instances were leaked|Wayland client error code 32|\[ERROR\] \[xwayland|Failed to create wd\.xic|RIDs of type \S+ were leaked")


@contextlib.contextmanager
def _flock(name: str | Path, block: bool = True):
    with open(ROOT / name, "a") as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | (0 if block else fcntl.LOCK_NB))
        except BlockingIOError:
            yield False
            return
        yield True


# Several agents share this checkout, so each render takes a lane (a flock file) and waits while
# all are busy. Lanes are handed out in arrival order through .godot-queue.lock.
#
# This machine (since 2026-12-31): one GPU, an Intel Arc Pro B390 (iGPU), 16 threads, 32 GB RAM.
#   - Three Intel lanes. Measured 2027-01-01 on night-office (8 views), wall seconds for a batch
#     started at once, two runs each, imports excluded:
#         lanes                         1          2          3         4         6
#         6 full shots (1280x720)   15.1-16.0   9.4-10.3   8.3-9.1   8.9-9.1   7.6-8.7
#         12 drafts (640x360)       17.0-17.9  10.5-12.3   7.7-8.9   7.3-8.6   6.2-7.4
#     A full run holds its lane 2.2 s alone, 3.3-4.0 s with three lanes, 4.7 s with four, about 6 s with
#     six: past three the GPU is full and only the single run gets slower. 640 pictures taken with
#     1, 2, 3, 4 and 6 lanes were identical to the single-lane ones, bit for bit.
#   - Memory is the other limit, because the iGPU uses system RAM: three arctic-station renders at
#     once took about 7 GB and left 1 GB with other agents running. A lane beside a busy one is
#     therefore taken only when memory allows (_room_for_extra_lane); the same test then kept 2.9 GB.
#   - About one run in twenty hangs at exit after writing its report (normal exit: 0.15-0.35 s).
#     The lane waits EXIT_GRACE for it, then kills it. It used to wait 6 s, longer than the render.
#   - WANDER_LANES=n sets the lane count for one process, for measuring.
#
# Off-screen jobs do not present: the harness switches the render loop off (job["offscreen"]) and
# draws without swapping, at a fixed 30 fps time step, so a render does not depend on machine load
# and no time goes into a swapchain nobody sees. WANDER_PRESENT=1 restores the presenting loop.
#
# Frame-time measurements (perf, sweep, floor, bake) take every lane plus the import lock and use
# Godot's default GPU, the one the player uses: numbers are only comparable without other renders.
# perf/sweep/floor are off-screen too. Presenting under cage's pixman renderer loses the Vulkan
# surface every frame (no dmabuf), so presenting runs (`perf --present`, bake) get a GLES2 cage
# renderer (_intel_present_env). On this machine that loop is held to V-Sync (16 ms), so
# `perf --present` checks that presenting works and says nothing about cost.
#
# Where an NVIDIA driver is installed (the old laptop: Quadro P620 + Intel UHD 630) there is one
# lane per GPU, NVIDIA first; that card was 3-4x faster than the UHD 630 and a second lane on either
# gained nothing (2026-12-06). If an NVIDIA run leaves no usable report, the job is run again on
# Intel and the NVIDIA lane rests for NVIDIA_REST seconds. That lane works inside cage only through
# X11 (cage's Xwayland): under Wayland the card has no present queue there. It hides the Intel
# driver with VK_DRIVER_FILES rather than trusting --gpu-index order.
NVIDIA_ICD = Path("/usr/share/vulkan/icd.d/nvidia_icd.json")
NVIDIA_FAILED = ROOT / ".godot" / "wander-nvidia-failed"
NVIDIA_REST = 600
NVIDIA_WAIT = 4  # seconds a job holds out for the NVIDIA lane (about half a run there) before taking an Intel lane, which is 3-4x slower
MAX_INTEL_LANES = 6
INTEL_LANES = 1 if NVIDIA_ICD.exists() else 3
with contextlib.suppress(KeyError, ValueError):   # WANDER_LANES=n overrides, to measure a new machine
    INTEL_LANES = min(MAX_INTEL_LANES, max(1, int(os.environ["WANDER_LANES"])))
LANES = ([(".godot-lane-nv0.lock", "nvidia")] if NVIDIA_ICD.exists() else []) + [
    (f".godot-lane{i}.lock", None) for i in range(INTEL_LANES)]
# What an exclusive job takes: every lane any process may use, whatever its WANDER_LANES.
ALL_LOCKS = [".godot-lane-nv0.lock"] + [f".godot-lane{i}.lock" for i in range(MAX_INTEL_LANES)]
JOB_MB, JOB_LOAD_S, MEM_FLOOR_MB = 2500, 10, 1000  # see _room_for_extra_lane
EXIT_GRACE = 2.0  # seconds Godot gets to exit after writing its report (normally 0.15-0.35)


def _nvidia_usable() -> bool:
    if os.environ.get("WANDER_GPU") in ("0", "intel") or not NVIDIA_ICD.exists():
        return False
    try:
        return time.time() - NVIDIA_FAILED.stat().st_mtime > NVIDIA_REST
    except OSError:
        return True


def _room_for_extra_lane(name: str) -> bool:
    """Whether memory allows one more render beside those running (always true for the first lane).

    The iGPU's memory is system memory: a heavy place takes about 2.5 GB in all. Lanes taken in the
    last JOB_LOAD_S seconds count in full, because their memory does not show in MemAvailable yet."""
    others = [n for n, gpu in LANES if gpu is None and n != name]
    loading = busy = 0
    for other in others:
        with _flock(other, block=False) as free:
            if not free:
                busy += 1
                loading += time.time() - (ROOT / other).stat().st_mtime < JOB_LOAD_S
    if not busy:
        return True
    try:
        avail = int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) // 1024
    except (OSError, TypeError):
        return True
    return avail > MEM_FLOOR_MB + JOB_MB * (1 + loading)


@contextlib.contextmanager
def render_lane(exclusive: bool, nvidia: bool = True):
    """Yields the GPU of the lane obtained: "nvidia", or None for Godot's default (Intel)."""
    forced = os.environ.get("WANDER_GPU")  # "1"/"nvidia" or "0"/"intel": this run alone, on that GPU
    started = time.monotonic()
    # Everyone waits in one queue while acquiring lanes. Without it, exclusive jobs (which block on
    # the lanes) always beat the jobs that poll for any free lane: on 2026-12-06 a shots run waited
    # 12 minutes while five perf runs that arrived after it went first.
    with contextlib.ExitStack() as turn:
        turn.enter_context(_flock(".godot-queue.lock"))
        if exclusive or forced is not None:
            with contextlib.ExitStack() as st:
                # Fixed order: import first, then lanes in list order.
                st.enter_context(_flock(".godot-import.lock"))
                for name in ALL_LOCKS:
                    st.enter_context(_flock(name))
                turn.close()
                yield "nvidia" if nvidia and forced in ("1", "nvidia") and NVIDIA_ICD.exists() else None
            return
        while True:
            usable = nvidia and _nvidia_usable()
            for name, gpu in LANES:
                if gpu == "nvidia" and not usable:
                    continue
                if gpu != "nvidia" and usable and time.monotonic() - started < NVIDIA_WAIT:
                    continue
                with _flock(name, block=False) as got:
                    # Checked again under the lock: the lane's last user may just have marked it failed.
                    if got and (_nvidia_usable() if gpu == "nvidia" else _room_for_extra_lane(name)):
                        os.utime(ROOT / name)   # when the lane was taken
                        turn.close()
                        yield gpu
                        return
            time.sleep(0.1)


INTEL_ICD = Path("/usr/share/vulkan/icd.d/intel_icd.json")


def _intel_present_env() -> dict:
    """Presenting on Intel inside cage: cage's default pixman renderer offers no dmabuf, so Mesa's
    Wayland swapchain loses its surface every frame (VK_ERROR_SURFACE_LOST_KHR). A GLES2 renderer on
    Intel's render node gives a working swapchain. The Intel Vulkan driver is forced too: with a
    working surface Godot would pick an NVIDIA card where there is one."""
    node = None
    for n in sorted(Path("/sys/class/drm").glob("renderD*")):
        try:
            if (n / "device" / "vendor").read_text().strip() == "0x8086":
                node = f"/dev/dri/{n.name}"
        except OSError:
            pass
    if node is None or not INTEL_ICD.exists():
        return {}
    return {"WLR_RENDERER": "gles2", "WLR_RENDER_DRM_DEVICE": node,
            "VK_DRIVER_FILES": str(INTEL_ICD), "VK_ICD_FILENAMES": str(INTEL_ICD)}


def gpu_args() -> list[str]:
    g = os.environ.get("WANDER_GPU")  # `play` only: a Vulkan device index, e.g. "1"
    return ["--gpu-index", g] if g and g.isdigit() else []


IMPORT_STAMP = ROOT / ".godot" / "wander-import-stamp"


def _tree_fingerprint() -> str:
    """Hash of everything an import depends on. Takes about 20 ms.

    Every file's path counts, and its mtime and size too unless Godot loads it without importing
    (.tscn, .tres) or never reads it (.md, .py).
    """
    h = hashlib.sha1(str(GODOT).encode())
    for d, dirs, files in os.walk(ROOT):
        if ".gdignore" in files:
            dirs[:] = []
            continue
        dirs[:] = sorted(x for x in dirs if not x.startswith("."))
        for f in sorted(files):
            if f.startswith(".") or f.endswith((".md", ".py", ".pyc")):
                continue
            item = os.path.join(d, f)
            if not f.endswith((".tscn", ".tres")):
                try:
                    st = os.stat(item)
                except OSError:
                    continue
                item = f"{item}|{st.st_mtime_ns}|{st.st_size}"
            h.update(item.encode() + b"\n")
    return h.hexdigest()


def _import_current() -> bool:
    """True if a clean import has run on exactly this tree."""
    try:
        return (ROOT / ".godot" / "imported").is_dir() and IMPORT_STAMP.read_text() == _tree_fingerprint()
    except OSError:
        return False


def import_assets() -> list[str]:
    """Re-import changed assets. Returns error lines.

    Godot takes about 8 s to find that nothing changed, and imports run one at a time, so the
    import is skipped while the tree's fingerprint matches the last clean one (WANDER_IMPORT=always
    forces it). Editing an existing .tscn or .tres needs no import; a new, removed or changed asset
    or script does. The stamp is written only after an import that exited 0, reported nothing and
    saw no file change under it, so a new asset costs two imports (Godot writes its .import file
    during the first) and an import with problems is repeated until they are fixed.
    """
    with _flock(".godot-import.lock"):   # imports write .godot/; one at a time
        if os.environ.get("WANDER_IMPORT") != "always" and _import_current():
            return []
        before = _tree_fingerprint()
        IMPORT_STAMP.unlink(missing_ok=True)
        # The shell reports Godot's exit status in the log; _run_watched returns only the text.
        log = _run_watched(["/bin/sh", "-c", '"$@"; echo "wander-import-exit=$?"', "sh",
                            str(GODOT), "--headless", "--path", str(ROOT), "--import"],
                           os.environ.copy(), 600)
        probs = problems(log)
        clean = "wander-import-exit=0" in log
        if not clean and not probs:
            probs = ["ERROR: asset import did not finish cleanly: " + " | ".join(log.strip().splitlines()[-2:])]
        if clean and not probs and _tree_fingerprint() == before:
            tmp = IMPORT_STAMP.with_name(f"{IMPORT_STAMP.name}.{os.getpid()}.tmp")
            tmp.write_text(before)
            os.replace(tmp, IMPORT_STAMP)
    return probs


def problems(text: str) -> list[str]:
    """Error/warning lines worth showing an agent, with their `at:` location line."""
    out, lines = [], text.splitlines()
    for i, ln in enumerate(lines):
        if re.search(r"ERROR|SCRIPT ERROR|WARNING|Parse Error|Failed|Invalid", ln) and not NOISE.search(ln):
            loc = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].strip().startswith("at:") else ""
            item = f"{ln.strip()}  {loc}".strip()
            if item not in out:
                out.append(item)
    return out


def run_job(job: dict, timeout: int = 600) -> tuple[dict, list[str]]:
    """Run a harness job off-screen. Returns (report, problem lines)."""
    out = Path(job["out"])
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({
        "LD_LIBRARY_PATH": f"{CAGE_ROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", ""),
        "WLR_BACKENDS": "headless", "WLR_RENDERER": "pixman", "WLR_LIBINPUT_NO_DEVICES": "1",
        "XDG_RUNTIME_DIR": env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"),
    })
    env.pop("DISPLAY", None)
    w, h = job.get("width", 1280), job.get("height", 720)
    rp = out / "report.json"
    # Frame-time jobs measure the Intel GPU alone (every lane, Godot's default GPU). perf/sweep/floor
    # measure off-screen unless job["present"]; bake keeps the presenting loop.
    measured = bool({"perf", "sweep", "floor", "bake"} & set(job.get("tasks", [])))
    timed = measured and (job.get("present") or "bake" in job.get("tasks", []))
    offscreen = not timed and not os.environ.get("WANDER_PRESENT")
    if offscreen:
        job = {**job, "offscreen": True}
    for try_nvidia in (not measured, False):   # measured jobs use the Intel GPU, whatever WANDER_GPU says
        rp.unlink(missing_ok=True)
        with tempfile.NamedTemporaryFile("w", suffix=".json") as job_file, render_lane(measured, try_nvidia) as gpu:
            json.dump(job, job_file)
            job_file.flush()
            nv = gpu == "nvidia"
            lane_env = {**env, "VK_DRIVER_FILES": str(NVIDIA_ICD), "VK_ICD_FILENAMES": str(NVIDIA_ICD)} if nv else env
            if not nv and not offscreen:
                lane_env = {**lane_env, **_intel_present_env()}
            cmd = [str(CAGE_ROOT / "usr/bin/cage"), "--", str(GODOT), "--path", str(ROOT),
                   "--display-driver", "x11" if nv else "wayland", "--resolution", f"{w}x{h}",
                   *(["--fixed-fps", "30"] if offscreen else []),
                   *(["--gpu-profile"] if job.get("profile") else []),
                   # Harness runs are silent: off-screen walks run faster than real time and
                   # would otherwise play their (sped-up) footsteps on the user's speakers.
                   "--audio-driver", "Dummy",
                   "--", f"--harness={job_file.name}"]
            text = _run_watched(cmd, lane_env, timeout, rp)
            script_error = FATAL.search(text) and not NO_VULKAN.search(text)
            if not nv or _vulkan_report(rp) or script_error:
                break
            # The NVIDIA lane produced nothing usable (driver updated without a reboot, GPU hung
            # or gone, Xwayland missing): keep its log, rest the lane while still holding it, and
            # run the job on Intel.
            (out / "godot.nvidia.log").write_text(text)
            with contextlib.suppress(OSError):
                NVIDIA_FAILED.touch()
            print(f"note: NVIDIA lane failed (see {out / 'godot.nvidia.log'}); re-running on Intel, "
                  f"NVIDIA lanes rest for {NVIDIA_REST // 60} min", file=sys.stderr)
    (out / "godot.log").write_text(text)
    report = json.loads(rp.read_text()) if rp.exists() else {"errors": ["no report.json (Godot crashed?) — see godot.log"]}
    return report, problems(text)


# Without Vulkan, Godot falls back to OpenGL (llvmpipe inside cage): a different renderer, so a
# wrong picture, and slow. Treated as fatal; an NVIDIA lane then falls back to Intel.
NO_VULKAN = re.compile(r"switching to OpenGL 3")
FATAL = re.compile(r"Failed to instantiate an autoload|Parse Error|Failed to load script \"res://core/harness|"
                   + NO_VULKAN.pattern)


def _vulkan_report(rp: Path) -> bool:
    """True if the run wrote a report and did not fall back to the OpenGL renderer."""
    try:
        return json.loads(rp.read_text()).get("renderer") == "forward_plus"
    except (OSError, ValueError):
        return False


def _stop_group(proc: subprocess.Popen) -> None:
    """Stop any surviving group members, even when the compositor exited first."""
    deadline = time.monotonic() + 1.0
    try:
        os.killpg(proc.pid, signal.SIGTERM)
        while True:
            proc.poll()  # reap the group leader as soon as it exits
            if time.monotonic() >= deadline:
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                os.killpg(proc.pid, 0)
            time.sleep(0.05)
    except ProcessLookupError:
        proc.wait()


def _run_watched(cmd: list[str], env: dict, timeout: int, done_file: Path | None = None) -> str:
    """Watch a private process group, holding its lane until all children exit."""
    cancelled = None

    def cancel(signum, _frame):
        nonlocal cancelled
        cancelled = signum

    lines: list[str] = []
    fatal = threading.Event()
    with contextlib.ExitStack() as cleanup:
        # Record cancellation even during Popen. Raising there can lose the new PID.
        for sig in (signal.SIGINT, signal.SIGTERM):
            old_handler = signal.signal(sig, cancel)
            cleanup.callback(signal.signal, sig, old_handler)
        def reader():
            with proc.stdout:
                for ln in proc.stdout:
                    lines.append(ln)
                    if FATAL.search(ln):
                        fatal.set()

        thread = threading.Thread(target=reader, daemon=True)
        proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace", start_new_session=True)
        try:
            thread.start()
            deadline = time.monotonic() + timeout
            done_at = None
            while proc.poll() is None and cancelled is None:
                if done_file and done_file.exists():
                    done_at = done_at or time.monotonic()
                    if time.monotonic() - done_at > EXIT_GRACE:
                        break  # Intel driver sometimes hangs after writing the report.
                if fatal.is_set():
                    lines.append("\nERROR: fatal script error or no Vulkan; harness aborted\n")
                    break
                if time.monotonic() > deadline:
                    lines.append(f"\nERROR: harness timed out after {timeout}s\n")
                    break
                time.sleep(0.1)
        finally:
            _stop_group(proc)
            if thread.ident is not None:
                thread.join()
            proc.stdout.close()
    if cancelled == signal.SIGINT:
        raise KeyboardInterrupt
    if cancelled is not None:
        raise SystemExit(128 + cancelled)
    return "".join(lines)


def play(scene: str | None) -> None:
    """Launch on the user's desktop (normal window)."""
    cmd = [str(GODOT), "--path", str(ROOT), *gpu_args()]
    if scene:
        cmd.append(scene)
    subprocess.Popen(cmd, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
