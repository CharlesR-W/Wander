#!/usr/bin/env python3
"""Synthesised sounds for the crossing car and the airlock door (no CC0 recording fitted).

python3 assets/shared/audio/make_car_door_sfx.py  -> writes
  ambience/rail_car_wheels.ogg  6 s seamless loop: low rolling rumble, faint roller whir and two
                                 soft bogie joint knocks (axle pairs). The car scales its pitch with speed.
  sfx/airlock_hiss.ogg          0.9 s pneumatic seal release.
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(42)


def band(x, lo, hi, tilt=0.0):
    """Circular FFT band-pass (so loops stay seamless). tilt<0 darkens toward hi."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X = np.fft.rfft(x)
    g = ((f >= lo) & (f <= hi)).astype(float)
    if tilt:
        g *= np.where(f > 0, (np.maximum(f, 1) / max(lo, 1)) ** tilt, 0)
    # soft edges
    g = np.convolve(g, np.hanning(31) / np.hanning(31).sum(), mode="same")
    return np.fft.irfft(X * g, len(x))


def write_ogg(x, rel):
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    pcm = (x * 32767).astype(np.int16)
    out = os.path.join(HERE, rel)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        with wave.open(t.name, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
    tmp = out + ".tmp.ogg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-c:a", "libvorbis", "-q:a", "5", tmp], check=True)
    os.replace(tmp, out)
    os.unlink(t.name)


def knock(n, t0, gain, length):
    """A soft steel-on-steel joint knock placed circularly at t0 seconds."""
    k = int(0.25 * SR)
    t = np.arange(k) / SR
    burst = band(rng.standard_normal(k), 500, 2600) * np.exp(-t / 0.018)
    thump = np.sin(2 * np.pi * 68 * t) * np.exp(-t / 0.07) * 1.6
    ring = np.sin(2 * np.pi * 1730 * t) * np.exp(-t / 0.12) * 0.08
    s = (burst * 0.7 + thump + ring) * gain
    out = np.zeros(length)
    i = int(t0 * SR)
    idx = (np.arange(k) + i) % length
    out[idx] += s
    return out


def wheels():
    n = int(6.0 * SR)
    t = np.arange(n) / SR
    rumble = band(rng.standard_normal(n), 25, 180, tilt=-1.2)
    rumble /= np.abs(rumble).max()
    rumble *= 1 + 0.25 * np.sin(2 * np.pi * t / 3.0)  # integer cycles per loop: seamless
    whir = band(rng.standard_normal(n), 380, 470)
    whir /= np.abs(whir).max()
    whir *= 0.10 * (1 + 0.5 * np.sin(2 * np.pi * t / 1.5))
    hiss = band(rng.standard_normal(n), 2000, 7000, tilt=-1.0)
    hiss /= np.abs(hiss).max()
    x = rumble * 0.55 + whir + hiss * 0.025
    x += knock(n, 0.40, 0.55, n) + knock(n, 0.78, 0.45, n)
    x += knock(n, 3.42, 0.42, n) + knock(n, 3.80, 0.36, n)
    write_ogg(x, "ambience/rail_car_wheels.ogg")


def hiss():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    air = band(rng.standard_normal(n), 1200, 9000, tilt=-0.6)
    air /= np.abs(air).max()
    env = np.minimum(t / 0.012, 1) * np.exp(-t / 0.22)
    pff = band(rng.standard_normal(n), 120, 700)
    pff /= np.abs(pff).max()
    pff *= np.minimum(t / 0.004, 1) * np.exp(-t / 0.05)
    click = np.zeros(n)
    click[:300] = band(rng.standard_normal(n), 1500, 5000)[:300] * np.exp(-np.arange(300) / 40)
    x = air * env + pff * 0.7 + click * 3
    x[-2000:] *= np.linspace(1, 0, 2000)
    write_ogg(x, "sfx/airlock_hiss.ogg")


if __name__ == "__main__":
    wheels()
    hiss()
    print("ok")
