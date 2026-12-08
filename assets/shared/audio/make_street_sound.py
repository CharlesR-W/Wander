#!/usr/bin/env python3
"""Two street/motel ambience loops (GAPS.md R11), built from Freesound CC0 recordings with the helpers in
make_arctic_sound.py (same cache ~/.cache/wander-audio-src/, FREESOUND_API_KEY from .env.local).

  ambience/tv_static_hiss.ogg   30 s  an old CRT tuned to nothing: steady hiss            (Freesound 649637, CC0)
  ambience/car_pass_wet.ogg     ~62 s wet country road at night: near quiet, one close car passes,
                                      later a farther one                                 (Freesound 613963 + 462862, CC0)

Run: python3 assets/shared/audio/make_street_sound.py [tv_static_hiss|car_pass_wet]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_arctic_sound as m  # noqa: E402

SR = m.SR
AMB = os.path.join(m.ROOT, "assets", "shared", "audio", "ambience")


def tv_static_hiss():
    x = m.load(m.source(649637), 2)
    x = m.crossfade_loop(x, 2.0)
    # take the fizz off the very top a little so it sits under a room rather than on top of it
    x = m.fft_filter(x, 40, 12000) if x.ndim == 1 else np.stack([m.fft_filter(x[:, c], 40, 12000) for c in range(x.shape[1])], 1)
    m.write(x, os.path.join(AMB, "tv_static_hiss.ogg"), target_lufs=-26)


def car_pass_wet():
    a = m.load(m.source(613963), 2)          # 39.7 s: quiet wet road, a car passes at ~12-14 s
    b = m.load(m.source(462862), 2)          # 5.8 s: a passing car on a wet road, used farther away
    bed = a[int(18 * SR):]                   # the quiet after the pass (~22 s)
    n = len(a) + len(bed)
    out = np.zeros((n, 2))
    out[:len(a)] += a
    xf = int(1.5 * SR)
    w = np.linspace(0, 1, xf)[:, None]
    out[len(a) - xf:len(a)] *= (1 - w)
    seg = bed.copy()
    seg[:xf] *= w
    out[len(a) - xf:len(a) - xf + len(seg)] += seg
    # far car: low-passed, quieter, at ~50 s
    far = np.stack([m.fft_filter(b[:, c], 30, 5000) for c in range(2)], 1) * 10 ** (-24 / 20)
    t0 = int(48 * SR)
    out[t0:t0 + len(far)] += far[: n - t0]
    out = out[: len(a) - xf + len(seg)]
    out = m.crossfade_loop(out, 3.0)
    m.write(out, os.path.join(AMB, "car_pass_wet.ogg"), target_lufs=-28)


JOBS = {"tv_static_hiss": tv_static_hiss, "car_pass_wet": car_pass_wet}

if __name__ == "__main__":
    for name in (sys.argv[1:] or JOBS):
        print(name)
        JOBS[name]()
