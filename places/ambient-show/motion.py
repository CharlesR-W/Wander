#!/usr/bin/env python3
"""Motion strips for the ambient-life showroom: stills can't show motion, so render N frames from the
same view `gap` frames apart (the harness runs at a fixed 30 fps, so 30 frames = 1 s of scene time),
then put them side by side (strip PNG) and loop them (GIF) under _shots/motion/.

    python3 places/ambient-show/motion.py clouds birds ...     (names below; none = all)
    WANDER_WEATHER=vista_golden_hour python3 places/ambient-show/motion.py motes

Uses only `wander shots --view` (no harness change): consecutive identical ad-hoc views are rendered
one after another with `--settle gap` frames between them.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "_shots" / "motion"

# name: (eye, look-at, frames, gap in frames)
EFFECTS = {
    "grass":  ((-50, 2.5, 35), (30, -1, -60), 6, 15),
    "shrubs": ((-19, 1.9, 14.5), (-20, 1.2, 9), 6, 15),
    "clouds": ((0, 30, 40), (0, -40, -400), 4, 90),
    "birds":  ((-20, 2.0, 60), (0, 32, 0), 6, 30),
    "gulls":  ((0, 6, 90), (10, 16, 112), 6, 30),
    "coast":  ((0, 3.5, 90), (20, -0.8, 106), 6, 30),
    "surf":   ((40, 3, 116), (27, 1, 104), 6, 30),
    "mist":   ((22, 2.2, -2), (60, -0.5, -26), 4, 90),
    "air":    ((-30, 2.4, 20), (-120, 4, 50), 6, 15),
    "drift":  ((0, 2.4, 40), (0, 8, -300), 4, 150),
}


def main() -> None:
    names = sys.argv[1:] or list(EFFECTS)
    res = os.environ.get("MOTION_RES", "960x540")
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names:
        eye, look, n, gap = EFFECTS[name]
        views = []
        for i in range(n):
            views += ["--view", f"{name}_{i}:{eye[0]},{eye[1]},{eye[2]}:{look[0]},{look[1]},{look[2]}"]
        cmd = [str(ROOT / "wander"), "shots", "ambient-show", "--no-plan", "--only", "none",
               "--res", res, "--settle", str(gap)] + views
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        run = next((l.split("contact sheet: ")[1].rsplit("/", 1)[0] for l in out.stdout.splitlines() if "contact sheet:" in l), None)
        if run is None:
            print(out.stdout[-2000:], out.stderr[-2000:]); sys.exit(1)
        tag = os.environ.get("WANDER_WEATHER", "")
        stem = f"{name}{'_' + tag if tag else ''}"
        frames = [Path(run) / f"shot_{name}_{i}.png" for i in range(n)]
        d = OUT / stem
        d.mkdir(exist_ok=True)
        for i, f in enumerate(frames):
            shutil.copy(f, d / f"{i}.png")
        secs = gap / 30.0
        # strip: frames side by side (half size), labelled with scene time
        inputs = sum((["-i", str(f)] for f in frames), [])
        filt = ";".join(f"[{i}:v]scale=iw/2:-1,drawtext=text='t+{i * secs:.1f}s':x=8:y=8:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5[v{i}]" for i in range(n))
        filt += ";" + "".join(f"[v{i}]" for i in range(n)) + f"hstack=inputs={n}[out]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", filt, "-map", "[out]", str(OUT / f"{stem}_strip.png")], check=True)
        # loop at real speed
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", f"{1 / secs:.3f}", "-i", str(d / "%d.png"),
                        "-vf", "scale=640:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse",
                        "-loop", "0", str(OUT / f"{stem}.gif")], check=True)
        print(f"{name}: {OUT / (stem + '_strip.png')}  {OUT / (stem + '.gif')}  ({n} frames, {secs:.1f} s apart; run {run})")


if __name__ == "__main__":
    main()
