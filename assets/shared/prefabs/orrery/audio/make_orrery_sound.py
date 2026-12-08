#!/usr/bin/env python3
"""Orrery sounds (docs/recipes/orrery.md), all synthesized (no sources), reusing the helpers of
assets/shared/audio/make_arctic_sound.py.

    python3 -I assets/shared/prefabs/orrery/audio/make_orrery_sound.py

orrery_tick.ogg   24 s loop MONO  the escapement in the drum: a slow, uneven tick-tock (1.3 s), each
                                  a struck brass plate (inharmonic partials) with a soft gear whirr under it
orrery_hum.ogg    40 s loop MONO  the running machine heard from the hub: low drone of turning shafts,
                                  slow beating partials, occasional faint ratchet clicks
orrery_grind.ogg  20 s loop MONO  the outer ring moving: heavy grinding rumble, ratchet pawls, groans
orrery_clunk.ogg  one-shot MONO   the lever's catch releasing: a heavy clunk and a ringing brass tail
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../audio")))
import make_arctic_sound as A  # noqa: E402

SR = A.SR
OUT = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1871)


def strike(dur, partials, decay, seed=0, bright=1.0):
    """A struck metal object: inharmonic partials [(freq, amp)] with exponential decays."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = np.zeros(n)
    for f, a in partials:
        f = f * (1 + r.normal(0, 0.004))
        x += a * np.sin(2 * np.pi * f * t + r.random() * 6.28) * np.exp(-t * decay * (f / 400.0) ** 0.5 * bright)
    click = r.normal(0, 1, n) * np.exp(-t * 900)
    return x + click * 0.25


def place(buf, clip, at):
    i = int(at * SR) % len(buf)
    m = min(len(clip), len(buf) - i)
    buf[i:i + m] += clip[:m]
    if m < len(clip):
        buf[:len(clip) - m] += clip[m:]


def tick():
    n = 24 * SR
    x = A.shaped_noise(n, A.bandshape(300, 2500, -3), seed=3) * 0.012 * A.lfo(n, 6, 3)
    plate_a = [(612, 1.0), (1480, 0.5), (2710, 0.25), (4100, 0.12)]
    plate_b = [(540, 1.0), (1302, 0.55), (2480, 0.3), (3900, 0.1)]
    t = 0.0
    k = 0
    while t < 24 - 0.01:
        p = plate_a if k % 2 == 0 else plate_b
        c = strike(0.9, p, 9.0, seed=k, bright=1.0) * (0.85 + 0.3 * rng.random())
        c = A.fft_filter(c, 120, 6000)
        place(x, c, t)
        t += 1.3 + (0.05 if k % 2 else -0.04)
        k += 1
    A.write(x, os.path.join(OUT, "orrery_tick.ogg"), target_lufs=-26)


def hum():
    n = 40 * SR
    x = A.shaped_noise(n, A.bandshape(25, 240, -6, 60), seed=5) * 0.5
    for f, a in [(36, 0.5), (54.5, 0.3), (72.3, 0.22), (108.7, 0.1), (163, 0.05)]:
        x += a * A.tone(n, f) * A.lfo(n, 8 + f % 7, 2.5, phase=f)
    x *= A.lfo(n, 13, 1.5)
    for i in range(14):
        c = strike(0.25, [(1900, 1), (3100, 0.5)], 40, seed=100 + i) * 0.08
        place(x, A.fft_filter(c, 800, 7000), rng.random() * 40)
    A.write(x, os.path.join(OUT, "orrery_hum.ogg"), target_lufs=-27)


def grind():
    n = 20 * SR
    x = A.shaped_noise(n, A.bandshape(30, 900, -4, 80), seed=9) * A.lfo(n, 2.5, 4) * A.lfo(n, 0.7, 2, 1.0)
    for f, a in [(41, 0.7), (82.5, 0.35), (123, 0.2)]:
        x += a * A.tone(n, f) * A.lfo(n, 3.3, 4, phase=f)
    # ratchet pawl: a click every 0.42 s, groans every few seconds
    for i, t in enumerate(np.arange(0, 20, 0.42)):
        c = strike(0.18, [(880, 1), (2300, 0.5), (3600, 0.2)], 30, seed=200 + i) * 0.35
        place(x, A.fft_filter(c, 300, 6000), t)
    for i, t in enumerate([1.5, 6.8, 11.2, 16.4]):
        m = int(2.4 * SR)
        tt = np.arange(m) / SR
        f = 70 + 25 * np.sin(np.pi * tt / 2.4)
        g = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 2.4) ** 2
        g += 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2.71) / SR) * np.sin(np.pi * tt / 2.4) ** 3
        place(x, g * 0.6, t)
    A.write(x, os.path.join(OUT, "orrery_grind.ogg"), target_lufs=-20)


def clunk():
    d = 4.5
    x = strike(d, [(92, 1.0), (233, 0.7), (418, 0.45), (777, 0.3), (1250, 0.15)], 2.2, seed=7)
    n = len(x)
    t = np.arange(n) / SR
    thud = A.fft_filter(np.random.default_rng(8).normal(0, 1, n) * np.exp(-t * 25), 30, 400) * 3.0
    x = x * 0.6 + thud
    A.write(x, os.path.join(OUT, "orrery_clunk.ogg"), peak_db=-3.0)


if __name__ == "__main__":
    tick(); hum(); grind(); clunk()
