#!/usr/bin/env python3
"""Weight for a slow, heavy rail car (the arctic crevasse crossing): body rumble, motor strain, rail-joint
knocks, structural creaks, a departure jolt and an arrival settle. Mono, 44.1 kHz Ogg.

  uv run -q --with numpy --with scipy python assets/shared/audio/make_ride_sound.py

Freesound sources (CC0, HQ Ogg previews cached in ~/.cache/wander-audio-src/<id>/ by the fetch helper used for
make_arctic_sound.py; rows in assets/LICENSES.csv):
  726352  "Contact microphone Cable car" (Sacha.Julien)   -> ride_rumble_loop body
  742725  "Lift #4 (engine)" (himura.kazuto)              -> ride_strain_loop
  794554  "metal groans and squeaks" (sup_dude)          -> ride_creak_1..4
  500008  "liner gangplank groaning" (phonoflora)        -> ride_creak_5..6, settle tail
Synthesised: the sub-bass layer of the rumble, the joint knocks, the jolt and settle thumps.

Writes:
  ambience/ride_rumble_loop.ogg  20 s seamless loop: heavy body/undercarriage rumble, nothing above ~500 Hz.
  ambience/ride_strain_loop.ogg   4 s seamless loop: electric winch motor under load (the car's script bends its pitch).
  sfx/ride_joint_a|b|c.ogg      ~0.5 s: one bogie over a rail joint, a low knock with a dull steel ring.
  sfx/ride_creak_1..6.ogg       0.8-3 s: the shell and frame working (pitched down: a big structure, not a gate).
  sfx/ride_jolt.ogg             ~2.5 s: brake released, the car takes up slack: clunk, deep thump, a groan.
  sfx/ride_settle.ogg           ~3 s: the car stops and rocks back on its springs: thump, second smaller thump, groan.
"""
import glob
import os
import subprocess
import tempfile
import wave

import numpy as np
from scipy import signal

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser("~/.cache/wander-audio-src")
rng = np.random.default_rng(11)


def load(fid, start=0.0, dur=None):
    f = glob.glob(f"{CACHE}/{fid}/preview.*")[0]
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(dur)] if dur else []) + \
          ["-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def filt(x, kind, f, order=4):
    sos = signal.butter(order, f, kind, fs=SR, output="sos")
    return signal.sosfiltfilt(sos, x)


def fade(x, a=0.01, b=0.05):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb) ** 2
    return x


def loopify(x, xf=1.0):
    """Seamless loop: crossfade the tail into the head (equal power)."""
    n = int(xf * SR); body = x[:-n].copy(); t = np.linspace(0, np.pi / 2, n)
    body[:n] = body[:n] * np.sin(t) + x[-n:] * np.cos(t)
    return body


def pitch(x, ratio):
    """Resample to play ratio x slower (ratio < 1 = lower and longer)."""
    return signal.resample(x, int(len(x) / ratio))


def peak_norm(x, db):
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (db / 20)


def rms_norm(x, db):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12) * 10 ** (db / 20)


def write(rel, x):
    out = os.path.join(HERE, rel)
    x = np.clip(x, -1, 1)
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        with wave.open(t.name, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", t.name, "-c:a", "libvorbis", "-q:a", "5", out], check=True)
    pk = 20 * np.log10(np.max(np.abs(x)) + 1e-12); r = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    print(f"{rel:32s} {len(x) / SR:5.2f} s  peak {pk:6.1f}  rms {r:6.1f}")


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t / decay)


def thump(dur, f0, f1, decay, noise_bp=(120, 900), noise_db=-10, ring=(), ring_decay=0.25, ring_db=-24):
    """Low knock: a sine sweeping f0->f1, a short filtered noise hit, optional dull inharmonic ring."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.04)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, decay)
    hit = filt(rng.standard_normal(n), "bandpass", noise_bp, 2) * env(n, 0.0005, 0.025) * 10 ** (noise_db / 20)
    x = body + hit * 4
    for k, fr in enumerate(ring):
        x += np.sin(2 * np.pi * fr * t + k) * env(n, 0.001, ring_decay * (1 - 0.15 * k)) * 10 ** (ring_db / 20)
    return x


def place(dst, src, at):
    i = int(at * SR); m = min(len(src), len(dst) - i)
    dst[i:i + m] += src[:m]


def main():
    # -- body rumble: contact-mic cable car, low band only, plus a slow sub layer for mass --
    r = load(726352, 30.0, 21.5)
    r = filt(filt(r, "lowpass", 480, 6), "highpass", 28, 2)
    r = rms_norm(r, -22)
    n = len(r); t = np.arange(n) / SR
    sub = filt(rng.standard_normal(n), "lowpass", 70, 4)
    sub *= 1 + 0.35 * np.sin(2 * np.pi * t / 2.75) * np.sin(2 * np.pi * t / 7.1)  # slow heave, not a beat
    r = r + rms_norm(sub, -26)
    write("ambience/ride_rumble_loop.ogg", rms_norm(loopify(r, 1.5), -20))

    # -- motor strain: the lift engine's steady run, band-limited so it reads as a motor through a floor --
    s = load(742725, 4.0, 5.0)
    s = filt(filt(s, "highpass", 50, 2), "lowpass", 2500, 4)
    write("ambience/ride_strain_loop.ogg", rms_norm(loopify(s, 1.0), -20))

    # -- rail joints: low knock + dull ring; three variants --
    write("sfx/ride_joint_a.ogg", fade(peak_norm(
        thump(0.5, 95, 52, 0.09, (150, 1100), -8, (310, 517, 833), 0.12, -26), -3), 0.0, 0.08))
    write("sfx/ride_joint_b.ogg", fade(peak_norm(
        thump(0.5, 80, 46, 0.11, (110, 800), -9, (277, 461, 742), 0.14, -27), -3), 0.0, 0.08))
    write("sfx/ride_joint_c.ogg", fade(peak_norm(
        thump(0.45, 105, 58, 0.07, (180, 1400), -7, (352, 590), 0.10, -25), -3), 0.0, 0.08))

    # -- creaks: loud events picked from the metal-groan reel, pitched down 0.72 for size --
    g = load(794554)
    hop = int(0.25 * SR)
    e = np.array([np.sqrt(np.mean(g[i:i + hop] ** 2)) for i in range(0, len(g) - hop, hop)])
    edb = 20 * np.log10(e + 1e-9)
    picks = []
    for i in np.argsort(-edb):
        if edb[i] < -16: break
        if all(abs(i - j) > 16 for j in picks): picks.append(i)
        if len(picks) == 4: break
    for k, i in enumerate(sorted(picks)):
        a = max(0, (i - 3) * hop); c = g[a:a + int(1.6 * SR)]
        c = filt(filt(pitch(c, 0.72), "highpass", 70, 2), "lowpass", 3500, 4)
        write(f"sfx/ride_creak_{k + 1}.ogg", fade(peak_norm(c, -6), 0.03, 0.4))
    # two long groans from the gangplank reel
    for k, (a, d) in enumerate([(26.8, 3.0), (63.5, 2.6)]):
        c = load(500008, a, d)
        c = filt(filt(pitch(c, 0.8), "highpass", 60, 2), "lowpass", 3000, 4)
        write(f"sfx/ride_creak_{k + 5}.ogg", fade(peak_norm(c, -6), 0.15, 0.6))

    # -- jolt: brake clunk, the car takes up slack (deep thump), then the frame groans --
    j = np.zeros(int(2.6 * SR))
    place(j, peak_norm(thump(0.3, 160, 90, 0.03, (400, 2500), -4, (640, 1010), 0.06, -22), 0.6), 0.0)
    place(j, peak_norm(thump(0.9, 62, 34, 0.22, (80, 500), -12, (190, 300), 0.3, -30), 1.0), 0.18)
    place(j, peak_norm(thump(0.6, 70, 40, 0.12, (90, 600), -12), 0.45), 0.52)
    gro = load(500008, 15.2, 2.0)
    gro = filt(filt(pitch(gro, 0.75), "highpass", 60, 2), "lowpass", 2200, 4)
    place(j, fade(peak_norm(gro, -9), 0.2, 0.8), 0.45)
    write("sfx/ride_jolt.ogg", fade(peak_norm(j, -3), 0.0, 0.3))

    # -- settle: the car stops and rocks back: thump, a smaller second thump, a short groan --
    st = np.zeros(int(3.2 * SR))
    place(st, peak_norm(thump(0.9, 58, 32, 0.25, (80, 450), -12, (170, 280), 0.3, -30), 1.0), 0.0)
    place(st, peak_norm(thump(0.7, 64, 36, 0.15, (80, 450), -14), 0.4), 0.62)
    gro = load(500008, 56.0, 2.4)
    gro = filt(filt(pitch(gro, 0.7), "highpass", 55, 2), "lowpass", 1800, 4)
    place(st, fade(peak_norm(gro, -12), 0.3, 1.0), 0.3)
    write("sfx/ride_settle.ogg", fade(peak_norm(st, -3), 0.0, 0.5))


if __name__ == "__main__":
    main()
