"""Running Godot: off-screen (inside a headless `cage` compositor) or on the user's desktop."""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from .paths import CAGE_ROOT, GODOT, ROOT

NOISE = re.compile(r"xkbcomp|Symbol map|Multiple symbols|Using last definition|Using F2|ignoring XF86|Errors from xkbcomp"
                   r"|^\s*$|wlr_xdg_surface|failed to read Wayland events|Couldn't get Vulkan surface capabilities"
                   r"|swap_chain_resize|^Godot Engine v|^Vulkan |^\s+at: |\[INFO\]|xdg-toplevel-icon|XDG activation|FIFO protocol|glamor|parse RenderingServer meshes at runtime|were leaked at exit|Pages in use exist at exit|BUG: Unreferenced static string|resources still in use at exit|instances were leaked|Wayland client error code 32|\[ERROR\] \[xwayland")


def gpu_args() -> list[str]:
    g = os.environ.get("WANDER_GPU")  # e.g. "1" for the NVIDIA card; default: Godot's choice (Intel)
    return ["--gpu-index", g] if g else []


def import_assets() -> list[str]:
    """Re-import changed assets (fast when nothing changed). Returns error lines."""
    r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--import"],
                       capture_output=True, text=True, timeout=600)
    return problems(r.stdout + r.stderr)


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
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(job, f)
        jpath = f.name
    env = dict(os.environ)
    env.update({
        "LD_LIBRARY_PATH": f"{CAGE_ROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", ""),
        "WLR_BACKENDS": "headless", "WLR_RENDERER": "pixman", "WLR_LIBINPUT_NO_DEVICES": "1",
        "XDG_RUNTIME_DIR": env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"),
    })
    env.pop("DISPLAY", None)
    w, h = job.get("width", 1280), job.get("height", 720)
    cmd = [str(CAGE_ROOT / "usr/bin/cage"), "--", str(GODOT), "--path", str(ROOT),
           "--display-driver", "wayland", "--resolution", f"{w}x{h}", *gpu_args(),
           "--", f"--harness={jpath}"]
    (out / "report.json").unlink(missing_ok=True)
    text = _run_watched(cmd, env, timeout, out / "report.json")
    os.unlink(jpath)
    (out / "godot.log").write_text(text)
    rp = out / "report.json"
    report = json.loads(rp.read_text()) if rp.exists() else {"errors": ["no report.json (Godot crashed?) — see godot.log"]}
    return report, problems(text)


FATAL = re.compile(r"Failed to instantiate an autoload|Parse Error|Failed to load script \"res://core/harness")


def _run_watched(cmd: list[str], env: dict, timeout: int, done_file: Path | None = None) -> str:
    """Run, streaming output; kill early on fatal script errors (else Godot would idle forever)."""
    import threading
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lines: list[str] = []
    fatal = threading.Event()

    def reader():
        for ln in proc.stdout:
            lines.append(ln)
            if FATAL.search(ln):
                fatal.set()
    t = threading.Thread(target=reader, daemon=True)
    t.start()
    deadline = time.monotonic() + timeout
    done_at = None
    while proc.poll() is None:
        if done_file and done_file.exists():
            done_at = done_at or time.monotonic()
            if time.monotonic() - done_at > 6:  # Godot sometimes hangs on quit (Intel + resized window)
                proc.kill()
                break
        if fatal.is_set():
            time.sleep(1.0)  # collect the rest of the error burst
            proc.kill()
            lines.append("\nERROR: fatal script error; harness aborted\n")
            break
        if time.monotonic() > deadline:
            proc.kill()
            lines.append(f"\nERROR: harness timed out after {timeout}s\n")
            break
        time.sleep(0.2)
    proc.wait()
    t.join(timeout=2)
    return "".join(lines)


def play(scene: str | None) -> None:
    """Launch on the user's desktop (normal window)."""
    cmd = [str(GODOT), "--path", str(ROOT), *gpu_args()]
    if scene:
        cmd.append(scene)
    subprocess.Popen(cmd, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
