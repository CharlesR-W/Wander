#!/usr/bin/env python3
"""Outdoor ambience beds for the environment presets (2026-12-07). Freesound CC0 recordings
(HQ Ogg previews, cached in ~/.cache/wander-audio-src/), trimmed, crossfaded tail into head,
-23 LUFS like every bed. Reuses the helpers of assets/shared/audio/make_arctic_sound.py.

    uv run --with numpy python assets/shared/environments/make_env_sound.py [names...]

  ambience/env_rain.ogg       rain outside, steady (speakwithanimals 525046)
  ambience/env_sea.ogg        gentle waves on a shore (straget 412308)
  ambience/env_crickets.ogg   calm night crickets (Nox_Sound 637083)
  ambience/env_birds_wind.ogg light wind in trees with birds (Nox_Sound 570492)
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mas", os.path.join(HERE, "../audio/make_arctic_sound.py"))
mas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mas)
OUT = os.path.join(HERE, "../audio/ambience")
SR = mas.SR


def bed(fid, name, start_s=0.0, length_s=75.0, xf=4.0, lo=None, hi=None):
    x = mas.load(mas.source(fid))
    a = int(start_s * SR)
    x = x[a:a + int((length_s + xf) * SR)]
    if lo or hi:
        x = mas.fft_filter(x, lo or 20, hi or 20000)
    print(f"  source {fid}: {len(x) / SR:.1f} s used")
    mas.write(mas.crossfade_loop(x, xf), os.path.join(OUT, name), target_lufs=-23.0)


JOBS = {
    "rain": lambda: bed(525046, "env_rain.ogg", 2, 60),
    "sea": lambda: bed(412308, "env_sea.ogg", 10, 80, 5),
    "crickets": lambda: bed(637083, "env_crickets.ogg", 0, 54, 3),
    "birds": lambda: bed(570492, "env_birds_wind.ogg", 0, 26, 2),
}

if __name__ == "__main__":
    for n in (sys.argv[1:] or JOBS):
        print(n)
        JOBS[n]()
