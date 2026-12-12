"""`wander release <slug>`: export one place as a standalone Linux game and publish it.

Steps: closure of files the place needs -> Linux export preset for it -> project.godot feature-tag
overrides (main scene, window title, own user:// folder) -> headless export -> off-screen smoke
test of the binary -> staged folder (binary + README/CREDITS/licences) -> zip in build/<slug>/dist/.
--push uploads the staged folder to itch.io with butler; --github attaches the zip to a GitHub
release. Per-place settings live in places/<slug>/release.json. See docs/RELEASING.md.
"""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zipfile
from pathlib import Path

from . import godot
from .paths import CAGE_ROOT, GODOT, ROOT, place_dir

FILES = Path(__file__).resolve().parent / "release_files"
PRESETS = ROOT / "export_presets.cfg"
PLACEHOLDER = "ITCH_USER"
# Feature tag for a place's export: prefixed so it can't be a built-in Godot feature ("editor",
# "linux", ...), and injective because release slugs are ^[a-z0-9]+(-[a-z0-9]+)*$ (no "_").
TAG_PREFIX = "wander_place_"
SLUG_RX = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def legacy_tag(slug: str) -> str:
    """The tag used before 2026-12-07 (slug with - -> _), removed from presets and project.godot."""
    return slug.replace("-", "_")
BUTLER = shutil.which("butler") or str(Path.home() / ".local/bin/butler")
BUTLER_CREDS = Path.home() / ".config/itch/butler_creds"


# The release lock's fd. Publishing children inherit it (pass_fds), so the flock stays held while
# butler or gh still runs even if this Python process is killed.
_LOCK_FD: list[int] = []


def _run_child(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    """subprocess.run in its own process group, holding the release lock; on any exception
    (Ctrl-C included) the whole group is killed and reaped before re-raising."""
    capture = kw.pop("capture_output", False)
    if capture:
        kw.update(stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    proc = subprocess.Popen(cmd, pass_fds=tuple(_LOCK_FD), start_new_session=True, **kw)
    try:
        out, err = proc.communicate()
    except BaseException:
        godot._stop_group(proc)
        proc.wait()
        raise
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err)


class Fail(SystemExit):
    def __init__(self, step: str, msg: str):
        super().__init__(f"release FAILED at {step}: {msg}")


# ---------------------------------------------------------------- closure
# Static closure of res:// files a place needs: ext_resource paths and every res:// string literal
# in text resources and scripts (following directories named by literals ending in '/'), plus
# scripts referenced only by class_name, which Godot's own dependency filter misses. Godot then
# adds imported deps (gltf textures etc.) itself.
TEXT = {".tscn", ".tres", ".gd", ".gdshader", ".gdshaderinc", ".cfg", ".godot"}
RES_RX = re.compile(r'res://[^"\'\s)\]]+')
SKIP_DIRS = {"_shots", "concept", ".godot"}
TOO_BROAD = {"", "places", "assets", "core", "assets/library", "assets/shared"}
TOOLING = (".md", ".html", ".py", ".sh", ".import", ".uid")
# Files the game reads with FileAccess (not resources): Godot's "resources" export filter drops
# them, so they go in the preset's include_filter, and the pack check below asserts they shipped.
DATA = (".json", ".txt", ".csv", ".cfg", ".ini", ".dat", ".yaml", ".xml", ".r16", ".rg8", ".rgba8")   # .r16/.rg8: Terrain height and paint maps


def closure(roots: list[str]) -> tuple[list[str], list[str], list[str]]:
    """Returns (resources, data files, res:// literals that point nowhere)."""
    classes: dict[str, str] = {}
    for g in ROOT.rglob("*.gd"):
        rel = g.relative_to(ROOT)
        if rel.parts[0] in ("build", ".godot", "tools"):
            continue
        m = re.search(r"^class_name\s+(\w+)", g.read_text(errors="replace"), re.M)
        if m:
            classes[m.group(1)] = "res://" + str(rel)
    class_rx = re.compile(r"\b(" + "|".join(map(re.escape, classes)) + r")\b") if classes else None
    seen: set[str] = set()
    out: set[str] = set()
    missing: list[str] = []
    stack = list(roots)
    while stack:
        r = stack.pop()
        if r in seen:
            continue
        seen.add(r)
        rel = r[len("res://"):]
        if rel.rstrip("/") in TOO_BROAD:
            continue  # a launcher or a comment naming a top-level folder
        if rel.endswith("/"):
            d = ROOT / rel
            if d.is_dir():
                for f in sorted(d.rglob("*")):
                    frel = f.relative_to(ROOT)
                    if f.is_file() and not f.name.endswith((".import", ".uid")) and not (SKIP_DIRS & set(frel.parts)):
                        stack.append("res://" + str(frel))
            continue
        p = ROOT / rel
        if not p.is_file():
            if not p.is_dir():
                missing.append(r)
            continue
        out.add(r)
        if p.suffix == ".r16":  # Terrain reads the .json sidecar and paint map beside it by name
            stack.extend("res://" + str(f.relative_to(ROOT)) for f in p.parent.iterdir()
                         if f.is_file() and f.name.endswith(DATA))
        if p.suffix in TEXT:
            text = p.read_text(errors="replace")
            if class_rx and p.suffix in (".gd", ".tscn", ".tres"):
                stack.extend(classes[c] for c in set(class_rx.findall(text)))
            for m in RES_RX.findall(text):
                m = m.rstrip(",;")
                # format strings such as res://core/audio/footsteps/%s -> the parent directory
                if "%" in m or "{" in m:
                    m = m[:m.find("%") if "%" in m else m.find("{")].rsplit("/", 1)[0] + "/"
                stack.append(m)
    res = sorted(f for f in out if not f.endswith(TOOLING + DATA))
    return res, sorted(f for f in out if f.endswith(DATA)), sorted(missing)


def autoload_roots() -> list[str]:
    roots, section = [], None
    for ln in (ROOT / "project.godot").read_text().splitlines():
        if ln.startswith("["):
            section = ln.strip()
        elif section == "[autoload]" and "=" in ln:
            roots.append(ln.split("=", 1)[1].strip().strip('"').lstrip("*"))
    return roots


# ---------------------------------------------------------------- preset + project.godot
EXCLUDE = "*/_shots/*, */concept/*, tools/*, build/*, docs/*, *.md, *.html, *.py"


def write_preset(tag: str, name: str, files: list[str], data: list[str], out_bin: Path, drop: tuple = ()) -> None:
    """Replace this place's preset(s) in export_presets.cfg (matched by feature tag), keep the rest."""
    blocks: dict[int, list[str]] = {}
    cur = None
    if PRESETS.exists():
        for ln in PRESETS.read_text().splitlines():
            m = re.match(r"\[preset\.(\d+)(\.options)?\]", ln)
            if m:
                cur = int(m.group(1))
            if cur is not None:
                blocks.setdefault(cur, []).append(ln)
    gone = {f'custom_features="{x}"' for x in (tag, *drop)}
    keep = [b for _, b in sorted(blocks.items()) if not any(g in "\n".join(b) for g in gone)]
    files_s = ", ".join(f'"{f}"' for f in files)
    mine = f'''[preset.0]

name="{name}"
platform="Linux"
runnable=true
advanced_options=false
dedicated_server=false
custom_features="{tag}"
export_filter="resources"
export_files=PackedStringArray({files_s})
include_filter="{", ".join(d[len("res://"):] for d in data)}"
exclude_filter="{EXCLUDE}"
encryption_include_filters=""
encryption_exclude_filters=""
seed=0
encrypt_pck=false
encrypt_directory=false
script_export_mode=2
export_path="{out_bin.relative_to(ROOT)}"

[preset.0.options]

custom_template/debug=""
custom_template/release=""
debug/export_console_wrapper=0
binary_format/embed_pck=true
texture_format/s3tc_bptc=true
texture_format/etc2_astc=false
shader_baker/enabled=false
binary_format/architecture="x86_64"
'''.splitlines()
    parts = []
    for i, b in enumerate([mine] + keep):
        parts.append("\n".join(re.sub(r"^\[preset\.\d+", f"[preset.{i}", ln) for ln in b).rstrip() + "\n")
    tmp = PRESETS.with_suffix(".cfg.tmp")
    tmp.write_text("\n".join(parts))
    os.replace(tmp, PRESETS)


def ensure_overrides(tag: str, settings: dict[str, str], drop: tuple = ()) -> bool:
    """Make sure project.godot [application] has `<key>.<tag>=<value>` for each setting, and no
    `<key>.<old tag>` lines for the tags in `drop`. Edits only those lines; True if it changed."""
    pg = ROOT / "project.godot"
    lines = pg.read_text().splitlines()
    stale = {f"{k}.{d}" for k in settings for d in drop}
    kept = [ln for ln in lines if ln.split("=", 1)[0] not in stale]
    changed = len(kept) != len(lines)
    lines = kept
    for key, val in settings.items():
        full = f"{key}.{tag}"
        want = f"{full}={val}"
        idx = next((i for i, ln in enumerate(lines) if ln.split("=", 1)[0] == full), None)
        if idx is not None:
            if lines[idx] != want:
                lines[idx], changed = want, True
            continue
        start = lines.index("[application]")
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("[")), len(lines))
        while end > start + 1 and not lines[end - 1].strip():
            end -= 1
        lines.insert(end, want)
        changed = True
    if changed:
        pg.write_text("\n".join(lines) + "\n")
    return changed


# ---------------------------------------------------------------- pack check
def pack_files(binary: Path) -> set[str]:
    """Paths in the PCK embedded at the end of an exported binary (format 2-4: Godot 4.x)."""
    with open(binary, "rb") as f:
        f.seek(-12, 2)
        size, magic = struct.unpack("<Q4s", f.read(12))
        if magic != b"GDPC":
            raise ValueError("no embedded pack")
        start = f.seek(-12 - size, 2)
        h = f.read(40)
        ver, flags = struct.unpack_from("<I", h, 4)[0], struct.unpack_from("<I", h, 20)[0]
        if h[:4] != b"GDPC" or ver < 2 or flags & 1:
            raise ValueError(f"unsupported pack (version {ver}, flags {flags})")
        f.seek(start + struct.unpack_from("<Q", h, 32)[0] if ver >= 3 else start + 96)
        names = set()
        for _ in range(struct.unpack("<I", f.read(4))[0]):
            n = struct.unpack("<I", f.read(4))[0]
            names.add(f.read(n).rstrip(b"\0").decode())
            f.read(8 + 8 + 16 + (4 if ver >= 2 else 0))
    return names


def missing_from_pack(binary: Path, wanted: list[str]) -> list[str]:
    names = pack_files(binary)
    out = []
    for r in wanted:
        rel = r[len("res://"):]
        alts = (rel, rel + ".remap", rel + ".import", rel[:-3] + ".gdc" if rel.endswith(".gd") else rel)
        if not any(a in names for a in alts):
            out.append(r)
    return out


# ---------------------------------------------------------------- smoke test
# Lines that mean the exported game is missing something or a script broke. Anything else Godot
# reports as ERROR is printed but does not fail the release.
FATAL = re.compile(r"Cannot open file|Failed loading resource|Failed to load (script|resource)|Parse Error|"
                   r"SCRIPT ERROR|No loader found|Resource file not found|Failed to instantiate|"
                   r"Can't load|Cannot load|Missing dependenc|Could not find (type|class)|"
                   r"Nonexistent function|Invalid call|Attempt to call|Unable to load|ERROR: Resource|"
                   r"SHADER ERROR|Shader compilation failed|cannot read height map")


def smoke_test(binary: Path, user_dir: str, frames: int, logdir: Path, render: bool, user_args: tuple = ()) -> dict:
    """Run the exported binary with a fresh user:// (a first launch) and read its log.
    render=False: --headless (no GPU, no lane; every resource and script still loads).
    render=True: presenting like a real desktop inside headless cage on the Intel GPU (waits for a
    render lane). On 2026-12-07 one of four such runs hung after the ice cavern was generated (all
    threads idle in futex waits, no CPU use) under heavy load from other renders, so it has a timeout."""
    shutil.rmtree(logdir, ignore_errors=True)
    xdg = logdir / "xdg-data"
    xdg.mkdir(parents=True)
    env = dict(os.environ)
    env["XDG_DATA_HOME"] = str(xdg)
    # stdbuf: Godot's stdout is block-buffered into a file, so a killed run would leave no log.
    game = ["stdbuf", "-oL", "-eL", str(binary), "--audio-driver", "Dummy", "--quit-after", str(frames), "--print-fps"]
    if render:
        env.pop("DISPLAY", None)
        env.update({"LD_LIBRARY_PATH": f"{CAGE_ROOT}/usr/lib:" + env.get("LD_LIBRARY_PATH", ""),
                    "WLR_BACKENDS": "headless", "WLR_RENDERER": "pixman", "WLR_LIBINPUT_NO_DEVICES": "1",
                    "XDG_RUNTIME_DIR": env.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"),
                    **godot._intel_present_env()})
        cmd = [str(CAGE_ROOT / "usr/bin/cage"), "--", *game, "--display-driver", "wayland", "--resolution", "1280x720"]
        timeout = 60 + frames // 5
    else:
        cmd = [*game, "--headless"]
        timeout = 180
    if user_args:
        cmd += ["--", *user_args]
    log = logdir / "godot.log"
    lane = godot.render_lane(False, False) if render else contextlib.nullcontext()
    with lane, open(log, "w") as f:
        proc = subprocess.Popen(cmd, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            godot._stop_group(proc)
            code = f"timeout ({timeout} s; hung?)"
    text = log.read_text(errors="replace")
    lines = text.splitlines()
    errs = [ln.strip() for ln in lines if re.search(r"ERROR|Parse Error|Failed", ln) and not godot.NOISE.search(ln)]
    fatal = [ln.strip() for ln in lines if FATAL.search(ln) and not godot.NOISE.search(ln)]
    fps = [int(m.group(1)) for m in re.finditer(r"Project FPS: (\d+)", text)]
    shared = xdg / "godot/app_userdata"
    return {"exit": code, "fatal": list(dict.fromkeys(fatal)), "errors": list(dict.fromkeys(errs)),
            "fps": fps, "own_user_dir": (xdg / user_dir).is_dir(),
            "shared_user_dir": shared.is_dir() and any(shared.iterdir()), "log": log}


# ---------------------------------------------------------------- publishing
def butler_env() -> dict:
    env = dict(os.environ)
    if env.get("BUTLER_API_KEY"):
        return env
    dot = ROOT / ".env.local"
    if dot.exists():
        for ln in dot.read_text().splitlines():
            if ln.startswith("BUTLER_API_KEY="):
                key = ln.split("=", 1)[1].strip().strip('"').strip("'")
                if key:
                    env["BUTLER_API_KEY"] = key
                    return env
    if BUTLER_CREDS.exists():
        return env  # butler reads its own login
    raise Fail("push", "no itch.io API key. The key must be provided by the user; do not try to obtain "
               "it yourself. Ask the user to either run `butler login` (writes ~/.config/itch/butler_creds), "
               "or copy their key from https://itch.io/user/settings/api-keys and run "
               "`bash tools/save-key.sh BUTLER_API_KEY` (saves the clipboard to .env.local), "
               "or export BUTLER_API_KEY.")


def butler_push(stage: Path, target: str, version: str) -> None:
    env = butler_env()
    key = env.get("BUTLER_API_KEY", "")
    cmd = [BUTLER, "push", str(stage), f"{target}:linux", "--userversion", version]
    print("$ " + " ".join(cmd), flush=True)
    r = _run_child(cmd, env=env, capture_output=True, text=True)
    out = (r.stdout + r.stderr).replace(key, "***") if key else r.stdout + r.stderr
    print(out.rstrip())
    if r.returncode != 0:
        hint = ""
        if re.search(r"(?i)not found|invalid game|no such game|404|doesn't exist|does not exist", out):
            hint = (f" butler cannot create itch.io projects: the page {target} must exist first. Ask the "
                    "user to create it at https://itch.io/game/new (kind: Downloadable, pricing: "
                    "No payments / free, project URL matching the slug), then re-run.")
        elif re.search(r"(?i)invalid key|unauthori[sz]ed|401|403|forbidden", out):
            hint = " The API key was rejected: ask the user for a fresh one (see docs/RELEASING.md)."
        raise Fail("push", f"butler exited {r.returncode}.{hint}")


def github_release(tag: str, title: str, zip_path: Path, notes: str) -> None:
    if not shutil.which("gh"):
        raise Fail("github", "the `gh` CLI is not installed")
    exists = _run_child(["gh", "release", "view", tag], cwd=ROOT, capture_output=True).returncode == 0
    if exists:
        cmd = ["gh", "release", "upload", tag, str(zip_path), "--clobber"]
    else:
        cmd = ["gh", "release", "create", tag, str(zip_path), "--title", title, "--notes", notes]
    print("$ " + " ".join(cmd), flush=True)
    r = _run_child(cmd, cwd=ROOT)
    if r.returncode != 0:
        raise Fail("github", f"`gh` exited {r.returncode} (is `gh auth status` logged in, and HEAD pushed?)")


class _Bg(threading.Thread):
    def __init__(self, fn, *a):
        super().__init__(daemon=True)
        self.fn, self.a, self.result = fn, a, {}
        self.start()

    def run(self):
        try:
            self.result["value"] = self.fn(*self.a)
        except BaseException as e:  # reported by the main thread
            self.result["error"] = e


def package(slug: str, cfg: dict, version: str, user_dir: str, binary_path: Path, run: Path) -> tuple[Path, Path]:
    """Stage <binary>-<version>-linux/ (binary + README/CREDITS/licences) and zip it, all inside this
    run's private folder; cmd_release promotes the results only once everything has passed."""
    subprocess.run([sys.executable, str(ROOT / "tools/credits.py")], check=True, capture_output=True)
    name = f"{cfg['binary']}-{version}-linux"
    stage = run / "stage" / name
    stage.mkdir(parents=True)
    os.link(binary_path, stage / binary_path.name)  # same filesystem: no 650 MB copy
    (stage / binary_path.name).chmod(0o755)
    (stage / "README.txt").write_text(render_readme(slug, cfg, version, f"~/.local/share/{user_dir}"))
    shutil.copy(ROOT / "CREDITS.md", stage / "CREDITS.txt")
    for f in ("LICENSE.txt", "GODOT_LICENSE.txt", "GODOT_COPYRIGHT.txt"):
        shutil.copy(FILES / f, stage / f)
    (run / "dist").mkdir()
    zpath = run / "dist" / f"{slug}-{version}-linux.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:  # level 6: 3x slower for 8% smaller
        for f in sorted(stage.iterdir()):
            z.write(f, f"{name}/{f.name}")  # keeps the binary's executable bit
    h = hashlib.sha256()
    with open(zpath, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    zpath.with_name(zpath.name + ".sha256").write_text(f"{h.hexdigest()}  {zpath.name}\n")
    return stage, zpath


# ---------------------------------------------------------------- command
def load_config(slug: str) -> dict:
    p = place_dir(slug) / "release.json"
    if not p.exists():
        raise Fail("config", f"{p.relative_to(ROOT)} is missing. Create it, e.g. "
                   f'{{"title": "...", "itch": "<itch-user>/{slug}", "version": "0.1", "binary": "...", '
                   f'"description": "..."}} (see docs/RELEASING.md)')
    cfg = json.loads(p.read_text())
    for k in ("title", "itch", "version", "binary"):
        if not cfg.get(k):
            raise Fail("config", f"{p.relative_to(ROOT)} needs a non-empty \"{k}\"")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", cfg["binary"]):
        raise Fail("config", "\"binary\" may contain only letters, digits, - and _")
    return cfg


def render_readme(slug: str, cfg: dict, version: str, user_dir: str) -> str:
    own = place_dir(slug) / "README.txt"
    text = (own if own.exists() else FILES / "README.template.txt").read_text()
    subs = {"{TITLE}": cfg["title"].upper(), "{title}": cfg["title"], "{version}": version,
            "{binary}": cfg["binary"], "{user_dir}": user_dir,
            "{description}": cfg.get("description", "")}
    for k, v in subs.items():
        text = text.replace(k, v)
    lines = text.splitlines()
    if len(lines) > 1 and lines[1] and set(lines[1]) == {"="}:
        lines[1] = "=" * len(lines[0].rstrip())
    return "\n".join(lines) + "\n"


def cmd_release(args):
    t0 = time.monotonic()
    times: list[tuple[str, float]] = []

    def lap(name: str, since: float) -> float:
        now = time.monotonic()
        times.append((name, now - since))
        print(f"  [{name}: {now - since:.1f} s]", flush=True)
        return now

    slug = args.slug
    pdir = place_dir(slug)
    if not (pdir / "place.tscn").exists():
        raise Fail("config", f"{pdir.relative_to(ROOT)}/place.tscn is missing")
    if not SLUG_RX.fullmatch(slug):
        raise Fail("config", f"slug {slug!r} can't be released: use lowercase letters and digits in "
                   "groups joined by single hyphens (e.g. ice-base), so its feature tag is unique")
    cfg = load_config(slug)
    version = args.version or str(cfg["version"])
    if not re.fullmatch(r"[0-9A-Za-z._-]+", version):
        raise Fail("config", f"bad version {version!r}")
    tag = TAG_PREFIX + slug.replace("-", "_")
    user_dir = f"wander-{slug}"

    # Check publishing prerequisites before spending minutes on an export.
    if args.push:
        if PLACEHOLDER in cfg["itch"] or not re.fullmatch(r"[\w-]+/[\w-]+", cfg["itch"]):
            raise Fail("push", f"release.json \"itch\" is {cfg['itch']!r}; it must be \"<itch-user>/<project>\" for an "
                       "itch.io page that already exists. Ask the user for their itch.io username and to create "
                       "the project page (docs/RELEASING.md, first-time setup), then set it in "
                       f"places/{slug}/release.json.")
        if not Path(BUTLER).exists():
            raise Fail("push", f"butler not found ({BUTLER}); install it from https://itch.io/docs/butler/")
        butler_env()

    # One release at a time (any slug): export_presets.cfg, project.godot overrides, CREDITS.md and
    # the build folders are shared state. Held through push/github, so what is published is the
    # build this run validated.
    with open(ROOT / ".godot-release.lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("waiting for another `wander release` to finish ...", flush=True)
            fcntl.flock(lock, fcntl.LOCK_EX)
        _LOCK_FD[:] = [lock.fileno()]
        try:
            _release_locked(args, slug, cfg, version, tag, user_dir, lap, times, t0)
        finally:
            _LOCK_FD.clear()


def _release_locked(args, slug, cfg, version, tag, user_dir, lap, times, t0):
    binary = cfg["binary"]
    bdir = ROOT / "build" / slug
    out_bin = bdir / "out" / f"{binary}.x86_64"
    logs = bdir / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    for stale in bdir.glob(".run-*"):  # left by a killed run (we hold the release lock)
        shutil.rmtree(stale, ignore_errors=True)
    for old in sorted(bdir.glob("stage.old-*")):  # a promotion interrupted between its renames
        if not (bdir / "stage").exists():
            os.rename(old, bdir / "stage")
        else:
            shutil.rmtree(old, ignore_errors=True)
    # Everything this run makes goes here first; the previous good build is replaced only after the
    # export, pack check, smoke test and packaging have all passed.
    run = bdir / f".run-{os.getpid()}"
    run.mkdir()
    pkg = None
    try:
        print(f"== closure ({slug})", flush=True)
        t = time.monotonic()
        roots = [f"res://places/{slug}/place.tscn", "res://core/place.gd", "res://core/player/", *autoload_roots()]
        roots += [r if r.startswith("res://") else "res://" + r for r in cfg.get("extra_roots", [])]
        files, data, missing = closure(roots)
        print(f"  {len(files)} resources, {len(data)} data files" + (
            f"; {len(missing)} res:// literals point nowhere (comments or runtime-built paths; see "
            f"{logs / 'closure-missing.txt'})" if missing else ""))
        (logs / "closure.txt").write_text("\n".join(files + data) + "\n")
        (logs / "closure-missing.txt").write_text("\n".join(missing) + "\n")
        preset = f"{cfg['title']} (Linux)"
        write_preset(tag, preset, files, data, out_bin, drop=(legacy_tag(slug),))
        if ensure_overrides(tag, {
            "run/main_scene": f'"res://places/{slug}/place.tscn"',
            "config/name": json.dumps(cfg["title"]),
            "config/use_custom_user_dir": "true",
            "config/custom_user_dir_name": json.dumps(user_dir),
        }, drop=(legacy_tag(slug),)):
            print(f"  project.godot: added/updated the .{tag} overrides")
        t = lap("closure+preset", t)

        new_bin = run / "out" / out_bin.name
        new_bin.parent.mkdir()
        if not args.skip_export:
            print(f"== export (preset \"{preset}\"; waits for the import lock)", flush=True)
            with godot._flock(".godot-import.lock"), open(logs / "export.log", "w") as f:
                try:
                    r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--export-release", preset,
                                        str(new_bin)], stdout=f, stderr=subprocess.STDOUT, timeout=1500)
                    code = r.returncode
                except subprocess.TimeoutExpired:
                    code = "timeout"
            text = (logs / "export.log").read_text(errors="replace")
            if code != 0 or not new_bin.exists():
                tail = "\n    ".join(godot.problems(text)[-15:] or text.strip().splitlines()[-15:])
                raise Fail("export", f"Godot exited {code}; log {logs / 'export.log'}:\n    {tail}")
            print(f"  {new_bin.stat().st_size / 1e6:.0f} MB")
            t = lap("export", t)
        elif out_bin.exists():
            os.link(out_bin, new_bin)
        else:
            raise Fail("export", f"--skip-export but {out_bin} does not exist")

        # Every file of the closure must be in the pack (as itself, its .import/.remap, or .gdc).
        try:
            absent = missing_from_pack(new_bin, files + data)
        except (OSError, ValueError, struct.error) as e:
            raise Fail("pack check", f"could not read the pack embedded in {new_bin}: {e}")
        if absent:
            raise Fail("pack check", f"{len(absent)} needed files are not in the exported pack:\n    "
                       + "\n    ".join(absent[:20]) + "\n  A data file needs its suffix in release.py DATA "
                       "(so it goes in include_filter); a resource may be dropped by EXCLUDE.")
        print(f"== pack check: all {len(files) + len(data)} files present")

        # Packaging (mostly zipping ~650 MB) runs in a thread while the smoke test runs.
        pkg = _Bg(package, slug, cfg, version, user_dir, new_bin, run)

        if not args.skip_smoke:
            passes = [("headless", False)] + ([("rendered", True)] if args.smoke_render else [])
            for label, render in passes:
                frames = args.smoke_frames or (600 if render else 300)
                print(f"== smoke test, {label} ({frames} frames, fresh user folder"
                      + ("; Intel GPU in headless cage, waits for a render lane" if render else "") + ")", flush=True)
                s = smoke_test(new_bin, user_dir, frames, logs / f"smoke-{label}", render)
                avg = sum(s["fps"][2:]) / max(1, len(s["fps"][2:])) if len(s["fps"]) > 2 else 0
                print(f"  exit {s['exit']}" + (f", avg {avg:.0f} fps after warm-up" if render and avg else "")
                      + f", own user dir: {s['own_user_dir']}")
                for e in s["errors"]:
                    if e not in s["fatal"]:
                        print(f"  note: {e}")
                why = []
                if s["fatal"]:
                    why.append("missing resources / script / shader errors:\n    " + "\n    ".join(s["fatal"][:20]))
                if s["exit"] != 0:
                    why.append(f"the game exited {s['exit']}" + (" (crash?)" if isinstance(s["exit"], int) else ""))
                if render and not s["fps"]:
                    why.append("the game never reported a frame rate (did not reach the main loop)")
                if not s["own_user_dir"] or s["shared_user_dir"]:
                    why.append(f"user data did not go to its own folder ~/.local/share/{user_dir} "
                               "(project.godot custom_user_dir override missing?)")
                if why:
                    raise Fail(f"smoke test ({label})", "; ".join(why) + f"\n  log: {s['log']}. If a file is "
                               "missing from the export, add its res:// path to \"extra_roots\" in release.json. "
                               f"The previous build in build/{slug}/ is untouched.")
                t = lap(f"smoke-{label}", t)

        pkg.join()
        if "error" in pkg.result:
            raise Fail("package", repr(pkg.result["error"]))
        new_stage, new_zip = pkg.result["value"]

        # Promote: everything passed. Each step is a rename, so an interruption leaves either the
        # old or the new artifact (a stage set aside as stage.old-* is restored on the next run).
        out_bin.parent.mkdir(parents=True, exist_ok=True)
        os.replace(new_bin, out_bin)
        aside = bdir / f"stage.old-{os.getpid()}"
        if (bdir / "stage").exists():
            os.rename(bdir / "stage", aside)
        os.rename(new_stage.parent, bdir / "stage")
        shutil.rmtree(aside, ignore_errors=True)
        stage = bdir / "stage" / new_stage.name
        (bdir / "dist").mkdir(exist_ok=True)
        zpath = bdir / "dist" / new_zip.name
        sha = zpath.with_name(zpath.name + ".sha256")
        sha.unlink(missing_ok=True)       # no checksum beats a wrong one
        os.replace(new_zip, zpath)
        os.replace(new_zip.with_name(new_zip.name + ".sha256"), sha)
        print(f"== package\n  {zpath.relative_to(ROOT)}  {zpath.stat().st_size / 1e6:.0f} MB\n"
              f"  staged: {stage.relative_to(ROOT)}\n  binary: {out_bin.relative_to(ROOT)}")
        t = lap("package (after smoke)", t)
    finally:
        if pkg is not None:
            pkg.join()
        shutil.rmtree(run, ignore_errors=True)

    if args.push:
        print(f"== itch.io push -> {cfg['itch']}:linux", flush=True)
        butler_push(stage, cfg["itch"], version)
        t = lap("push", t)
    if args.github:
        print("== GitHub release", flush=True)
        github_release(f"{slug}-v{version}", f"{cfg['title']} {version}", zpath,
                       f"{cfg['title']} {version} for 64-bit Linux. Unzip and run ./{binary}.x86_64.")
        t = lap("github", t)

    print(f"release OK: {slug} {version} in {time.monotonic() - t0:.0f} s ("
          + ", ".join(f"{n} {s:.0f} s" for n, s in times) + ")")


# ---------------------------------------------------------------- all levels in one build
ALL_TAG = "wander_all"          # not wander_place_*, so it can't collide with a place's tag
ALL_DIR = ROOT / "build" / "wander"
LEVELS_JSON = "res://core/hub/levels.json"


def cmd_release_all(args):
    """One executable with every level in core/hub/levels.json behind the hub menu. Local use only:
    no zip, itch or GitHub. Smoke-tests the menu, then each level with `-- --place=<slug>`."""
    t0 = time.monotonic()
    levels = json.loads((ROOT / LEVELS_JSON[len("res://"):]).read_text())
    slugs = [lv["slug"] for g in levels["groups"] for lv in g["levels"]]
    present = [s for s in slugs if (place_dir(s) / "place.tscn").exists()]
    absent = [s for s in slugs if s not in present]
    with open(ROOT / ".godot-release.lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("waiting for another `wander release` to finish ...", flush=True)
            fcntl.flock(lock, fcntl.LOCK_EX)
        out_bin = ALL_DIR / "out" / "Wander.x86_64"
        logs = ALL_DIR / "logs"
        logs.mkdir(parents=True, exist_ok=True)
        print(f"== closure ({len(present)} levels)", flush=True)
        roots = ["res://core/hub/hub.tscn", LEVELS_JSON, "res://core/place.gd", "res://core/player/", *autoload_roots()]
        for s in present:
            roots.append(f"res://places/{s}/place.tscn")
            rj = place_dir(s) / "release.json"
            if rj.exists():
                roots += [r if r.startswith("res://") else "res://" + r
                          for r in json.loads(rj.read_text()).get("extra_roots", [])]
        files, data, _missing = closure(roots)
        print(f"  {len(files)} resources, {len(data)} data files")
        (logs / "closure.txt").write_text("\n".join(files + data) + "\n")
        preset = "Wander, all levels (Linux)"
        write_preset(ALL_TAG, preset, files, data, out_bin)
        ensure_overrides(ALL_TAG, {
            "run/main_scene": '"res://core/hub/hub.tscn"',
            "config/name": '"Wander"',
            "config/use_custom_user_dir": "true",
            "config/custom_user_dir_name": '"wander"',
        })
        new_bin = ALL_DIR / f".run-{os.getpid()}" / out_bin.name
        new_bin.parent.mkdir(parents=True, exist_ok=True)
        try:
            if not args.skip_export:
                print(f"== export (waits for the import lock)", flush=True)
                with godot._flock(".godot-import.lock"), open(logs / "export.log", "w") as f:
                    r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--export-release", preset,
                                        str(new_bin)], stdout=f, stderr=subprocess.STDOUT, timeout=1500)
                if r.returncode != 0 or not new_bin.exists():
                    raise Fail("export", f"Godot exited {r.returncode}; log {logs / 'export.log'}")
                print(f"  {new_bin.stat().st_size / 1e6:.0f} MB  [{time.monotonic() - t0:.0f} s]", flush=True)
            elif out_bin.exists():
                shutil.copy2(out_bin, new_bin)
            else:
                raise Fail("export", f"--skip-export but {out_bin} does not exist")
            gone = missing_from_pack(new_bin, files + data)
            if gone:
                raise Fail("pack check", f"{len(gone)} files missing from the pack:\n    " + "\n    ".join(gone[:20]))
            print(f"== pack check: all {len(files) + len(data)} files present", flush=True)

            # Smoke: the menu (fatal), then every level headless, a few at a time (reported, not fatal).
            from concurrent.futures import ThreadPoolExecutor
            runs = [("menu", ())] + ([] if args.skip_levels else [(s, (f"--place={s}",)) for s in present])
            print(f"== smoke tests, headless: menu + {len(runs) - 1} levels, {args.jobs} at a time", flush=True)
            with ThreadPoolExecutor(args.jobs) as ex:
                res = dict(zip([n for n, _ in runs], ex.map(
                    lambda r: smoke_test(new_bin, "wander", args.smoke_frames, logs / f"smoke-{r[0]}", False, r[1]), runs)))
            bad = {}
            for name, s in res.items():
                why = s["fatal"][:8] + ([f"exit {s['exit']}"] if s["exit"] != 0 else []) + \
                      ([] if s["own_user_dir"] else ["user data not in ~/.local/share/wander"])
                print(f"  {name}: " + ("ok" if not why else "FAILED"), flush=True)
                if why:
                    bad[name] = why
                    for w in why:
                        print(f"      {w}")
                    print(f"      log: {s['log']}")
            if "menu" in bad:
                raise Fail("smoke test (menu)", "the menu itself failed; previous build kept")
            out_bin.parent.mkdir(parents=True, exist_ok=True)
            os.replace(new_bin, out_bin)
        finally:
            shutil.rmtree(new_bin.parent, ignore_errors=True)
    print(f"release-all OK in {time.monotonic() - t0:.0f} s: {out_bin}  ({out_bin.stat().st_size / 1e6:.0f} MB)")
    if absent:
        print(f"  not in the build (no place.tscn): {', '.join(absent)}")
    if bad:
        print(f"  levels that FAILED their smoke test (still listed in the menu): {', '.join(bad)}")


def register(sub):
    p = sub.add_parser("release", help="export a place as a standalone Linux game, smoke-test, zip; "
                       "optionally push to itch.io / GitHub (docs/RELEASING.md)")
    p.add_argument("slug")
    p.add_argument("--version", help="override release.json \"version\" for this run")
    p.add_argument("--push", action="store_true", help="upload to itch.io with butler (channel linux)")
    p.add_argument("--github", action="store_true", help="attach the zip to GitHub release <slug>-v<version>")
    p.add_argument("--smoke-render", action="store_true", help="also smoke-test with real rendering (Intel GPU, "
                   "headless cage; waits for a render lane, ~1-2 min). Use for a first release or after shader changes")
    p.add_argument("--smoke-frames", type=int, help="frames each smoke pass runs (default 300 headless, 600 rendered)")
    p.add_argument("--skip-export", action="store_true", help="reuse the last exported binary")
    p.add_argument("--skip-smoke", action="store_true", help="skip the smoke test (not for real releases)")
    p.set_defaults(func=cmd_release)
    q = sub.add_parser("release-all", help="one local Linux executable with every level behind the hub menu "
                       "(build/wander/out/Wander.x86_64; docs/RELEASING.md)")
    q.add_argument("--skip-export", action="store_true", help="re-test the last build")
    q.add_argument("--skip-levels", action="store_true", help="smoke-test only the menu")
    q.add_argument("--jobs", type=int, default=4, help="level smoke tests run at once (default 4)")
    q.add_argument("--smoke-frames", type=int, default=300, help="frames per smoke test (default 300)")
    q.set_defaults(func=cmd_release_all)
