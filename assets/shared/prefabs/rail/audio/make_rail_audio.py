#!/usr/bin/env python3
"""Synthesised sounds for the narrow-gauge inspection car (Wickham-style motor trolley). All mono, 44.1 kHz.

uv run --with numpy python assets/shared/prefabs/rail/audio/make_rail_audio.py  -> writes, next to this script:
  rail_roll_loop.ogg    8 s seamless loop, -23 LUFS: steel wheels on old rail (low rumble, faint ring, loose rattle), no joint clacks.
  rail_engine_loop.ogg  4 s seamless loop, -23 LUFS: small single-cylinder petrol engine, 18 firings/s (72 per loop), muffled putter + tappet tick.
  rail_clack.ogg        0.3 s one-shot, peak -3 dBFS: one wheel over a rail joint (bright clack, low thump, short ring).
  rail_clack_b.ogg      0.3 s one-shot, peak -3 dBFS: a variant (lower thump, different ring, later rebound).
  rail_brake.ogg        2.5 s one-shot, peak -4 dBFS: brake blocks grinding as the car slows, thin squeal near the end, stop clunk at 2.15 s.
  rail_start.ogg        1.5 s one-shot, peak -4 dBFS: clutch clunk, engine putter revs up and settles, a jolt as the car moves off.
  rail_lever.ogg        0.4 s one-shot, peak -4 dBFS: heavy iron lever thrown: latch click, ratchet, clunk.
  rail_bell.ogg         2.2 s one-shot, peak -5 dBFS: two strikes of a small brass hand bell.
Loops are built in the frequency domain / by circular convolution over exactly the loop length, so they are
seamless by construction. The script prints duration, peak, LUFS, spectral centroid and (loops) the seam jump of
each decoded .ogg. Temp files go to ~/.cache/wander-scratch/rail/.
"""
import os
import re
import subprocess
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
SCRATCH = os.path.expanduser("~/.cache/wander-scratch/rail")
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- helpers

def band(x, lo, hi, tilt=0.0, edge=None):
    """Circular FFT band-pass with raised-cosine edges `edge` Hz wide (loops stay seamless).
    tilt<0 darkens toward hi (gain ~ (f/lo)**tilt)."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X = np.fft.rfft(x)
    e = edge if edge is not None else max(1.0, 0.15 * lo)
    up = np.clip((f - (lo - e / 2)) / e, 0, 1)
    dn = np.clip(((hi + e / 2) - f) / e, 0, 1)
    g = (0.5 - 0.5 * np.cos(np.pi * up)) * (0.5 - 0.5 * np.cos(np.pi * dn))
    if tilt:
        g *= np.where(f > 0, (np.maximum(f, 1) / max(lo, 1)) ** tilt, 0)
    return np.fft.irfft(X * g, len(x))


def nrm(x):
    return x / (np.abs(x).max() + 1e-12)


def noise(n):
    return rng.standard_normal(n)


def slow(n, lo, hi):
    """Circular slow random wander in [-1, 1] (for amplitude LFOs in loops)."""
    return nrm(band(noise(n), lo, hi, edge=min(lo, 0.2)))


def cconv(train, kernel):
    """Circular convolution of an impulse train with a kernel (kernel shorter than the train)."""
    k = np.zeros(len(train))
    k[: len(kernel)] = kernel
    return np.fft.irfft(np.fft.rfft(train) * np.fft.rfft(k), len(train))


def modes(t, freqs, amps, taus, beat=0.0):
    """Sum of exponentially decaying sines; beat>0 splits each mode into a slightly detuned pair."""
    y = np.zeros_like(t)
    for f, a, tau in zip(freqs, amps, taus):
        ph = rng.uniform(0, 2 * np.pi)
        if beat:
            d = beat * rng.uniform(0.5, 1.5)
            y += a * 0.5 * (np.sin(2 * np.pi * (f - d / 2) * t + ph) + np.sin(2 * np.pi * (f + d / 2) * t + ph)) * np.exp(-t / tau)
        else:
            y += a * np.sin(2 * np.pi * f * t + ph) * np.exp(-t / tau)
    return y


def burst(n, lo, hi, tau, tilt=0.0):
    """Band-passed noise burst with an exponential decay, n samples long."""
    t = np.arange(n) / SR
    return band(noise(n), lo, hi, tilt) * np.exp(-t / tau)


def place(out, s, t0, gain=1.0):
    """Add one-shot s into out at t0 seconds (truncated at the end)."""
    i = int(round(t0 * SR))
    m = min(len(s), len(out) - i)
    if m > 0:
        out[i : i + m] += s[:m] * gain


def thump(dur, f0, tau, f_end=None):
    """Low sine thump with optional downward pitch glide."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 if f_end is None else f_end + (f0 - f_end) * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f * np.ones(n)) / SR
    return np.sin(ph) * np.exp(-t / tau) * np.minimum(t / 0.0008, 1)


def fade(x, t_in=0.0, t_out=0.0):
    if t_in:
        k = int(t_in * SR)
        x[:k] *= np.linspace(0, 1, k)
    if t_out:
        k = int(t_out * SR)
        x[-k:] *= np.linspace(1, 0, k) ** 2
    return x


# ---------------------------------------------------------------- output and measurement

def write_wav(x, path):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def lufs(path):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def decode(path):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def encode(x, name):
    wav = os.path.join(SCRATCH, name + ".wav")
    write_wav(x, wav)
    tmp = os.path.join(SCRATCH, name + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5", tmp], check=True)
    os.unlink(wav)
    return tmp


def finish(x, name, peak_db=None, target_lufs=None):
    """Normalise to a peak (one-shots) or integrated loudness (loops), encode, correct once after decoding."""
    x = np.asarray(x, dtype=float)
    if peak_db is not None:
        x = nrm(x) * 10 ** (peak_db / 20)
        for _ in range(4):
            tmp = encode(x, name)
            got = 20 * np.log10(np.abs(decode(tmp)).max())
            if abs(got - peak_db) < 0.15:
                break
            x = x * 10 ** ((peak_db - got) / 20)
    else:
        x = nrm(x) * 0.25
        for _ in range(2):
            wav = os.path.join(SCRATCH, name + ".wav")
            write_wav(x, wav)
            x = x * 10 ** ((target_lufs - lufs(wav)) / 20)
            os.unlink(wav)
        assert np.abs(x).max() < 0.98, f"{name}: would clip at {target_lufs} LUFS"
        tmp = encode(x, name)
    os.replace(tmp, os.path.join(HERE, name + ".ogg"))


def report(name, loop=False):
    path = os.path.join(HERE, name + ".ogg")
    y = decode(path).astype(float)
    pk = 20 * np.log10(np.abs(y).max())
    spec = np.abs(np.fft.rfft(y))
    f = np.fft.rfftfreq(len(y), 1 / SR)
    cen = (spec * f).sum() / spec.sum()
    loud = f"{lufs(path):6.1f} LUFS" if len(y) > 0.5 * SR else "  (short) "  # integrated LUFS needs >= 400 ms blocks
    line = f"{name + '.ogg':22s} {len(y) / SR:5.2f} s ({len(y)} smp)  peak {pk:6.1f} dBFS  {loud}  centroid {cen:6.0f} Hz"
    if loop:
        # seam: the sample step across end->start against typical steps, and RMS of the last/first 10 ms
        steps = np.abs(np.diff(y))
        seam = abs(y[0] - y[-1])
        k = int(0.01 * SR)
        r_end, r_start = np.sqrt((y[-k:] ** 2).mean()), np.sqrt((y[:k] ** 2).mean())
        line += f"  seam step {seam / np.percentile(steps, 99):.2f}x p99, rms end/start {r_end / r_start:.2f}"
    print(line)


# ---------------------------------------------------------------- engine pulse (shared by loop and start)

def putter_kernel():
    """One muffled exhaust pulse of a small single-cylinder engine through a can silencer."""
    n = int(0.07 * SR)
    t = np.arange(n) / SR
    pop = band(noise(n), 60, 1400, tilt=-0.8) * np.exp(-t / 0.008)
    can = np.sin(2 * np.pi * 95 * t) * np.exp(-t / 0.018) * 0.9  # silencer resonance
    body = np.sin(2 * np.pi * 240 * t + 1.0) * np.exp(-t / 0.010) * 0.6 + np.sin(2 * np.pi * 410 * t) * np.exp(-t / 0.006) * 0.3
    k = nrm(pop) * 1.0 + can + body
    return k * np.minimum(t / 0.0015, 1)


def tick_kernel():
    """A valve tappet tick: tiny bright click with a short ring."""
    n = int(0.02 * SR)
    t = np.arange(n) / SR
    return nrm(burst(n, 2500, 7000, 0.0012)) + np.sin(2 * np.pi * 4300 * t) * np.exp(-t / 0.004) * 0.4


# ---------------------------------------------------------------- sounds

def roll_loop():
    n = int(8.0 * SR)
    t = np.arange(n) / SR
    wander = 1 + 0.30 * slow(n, 0.12, 0.7)
    rumble = nrm(band(noise(n), 38, 200, tilt=-1.0, edge=12)) * wander
    # wheel rotation (~5 rev/s at speed): a soft periodic 'wub' in the low mids, 40 cycles per loop
    rot = 1 + 0.18 * np.sin(2 * np.pi * 5.0 * t) + 0.08 * np.sin(2 * np.pi * 10.0 * t + 1.3)
    body = nrm(band(noise(n), 180, 600, tilt=-1.5)) * rot * (1 + 0.25 * slow(n, 0.2, 1.0))
    # faint metallic ring / whine: narrow partials that drift in level
    ring = np.zeros(n)
    for f, a in ((1240, 1.0), (1785, 0.7), (2330, 0.8), (2910, 0.45)):
        ring += nrm(band(noise(n), f - 3, f + 3, edge=3)) * a * (0.6 + 0.4 * slow(n, 0.1, 0.5))
    ring = nrm(ring)
    # gravelly rattle of loose parts: sparse random clicks, clustered by a slow envelope
    clust = np.clip(0.5 + 0.7 * slow(n, 0.3, 2.0), 0, None)
    rattle = np.zeros(n)
    for lo, hi, tau, rate, g in ((350, 1400, 0.006, 30, 1.0), (1500, 5000, 0.002, 45, 0.6)):
        train = np.zeros(n)
        idx = rng.integers(0, n, int(rate * 8))
        np.add.at(train, idx, rng.exponential(1.0, len(idx)) * clust[idx])
        k = burst(int(0.03 * SR), lo, hi, tau)
        rattle += nrm(cconv(train, k)) * g
    rattle = nrm(rattle)
    hiss = nrm(band(noise(n), 2000, 8000, tilt=-1.5)) * (1 + 0.3 * slow(n, 0.2, 1.0))
    x = rumble * 1.0 + body * 0.45 + ring * 0.035 + rattle * 0.18 + hiss * 0.035
    finish(x, "rail_roll_loop", target_lufs=-23)


def engine_loop():
    n = int(4.0 * SR)
    fires = 72  # 18 per second: integer cycles per loop
    P = n / fires
    i = np.arange(fires)
    # slow rpm wobble (integer cycles over the loop) plus small per-cycle jitter
    pos = i * P + 0.04 * P * np.sin(2 * np.pi * 3 * i / fires) + rng.normal(0, 0.025 * P, fires)
    amp = np.clip(rng.normal(1.0, 0.13, fires), 0.5, 1.4)
    amp[rng.choice(fires, 3, replace=False)] *= 0.55  # an occasional weak firing
    train = np.zeros(n)
    np.add.at(train, np.round(pos).astype(int) % n, amp)
    putter = cconv(train, putter_kernel())
    # tappets: two valve events per cycle
    ticks = np.zeros(n)
    for off, g in ((0.32, 1.0), (0.68, 0.8)):
        np.add.at(ticks, np.round(pos + off * P).astype(int) % n, g * rng.uniform(0.7, 1.0, fires))
    ticks = cconv(ticks, tick_kernel())
    # crankcase / chain mechanical whirr, pulsing with the firing
    t = np.arange(n) / SR
    mech = nrm(band(noise(n), 300, 1500, tilt=-1.0)) * (0.6 + 0.4 * np.cos(2 * np.pi * 18 * t))
    x = nrm(putter) + nrm(ticks) * 0.07 + mech * 0.07
    finish(x, "rail_engine_loop", target_lufs=-23)


def clack(name, thump_f, ring_f, ring_tau, burst_tau, rebound):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    click = burst(n, 2500, 11000, 0.0012)
    hit = burst(n, 700, 5500, burst_tau, tilt=-0.4)
    th = thump(0.3, thump_f * 1.4, 0.045, f_end=thump_f) + thump(0.3, thump_f * 2.1, 0.02) * 0.4
    ring = modes(t, ring_f, (0.08, 0.06, 0.04, 0.03), ring_tau)
    one = nrm(click) * 0.8 + nrm(hit) * 1.0 + th * 0.7 + ring * 1.5
    place(x, one, 0.002)
    place(x, nrm(click) * 0.25 + nrm(hit) * 0.3 + th * 0.25, 0.002 + rebound)  # wheel drops onto the next rail end
    finish(fade(x, t_out=0.05), name, peak_db=-3)


def brake():
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    ts = 2.15  # stop
    v = np.clip(1 - t / ts, 0, 1) ** 0.75  # speed, 1 -> 0
    rot = 2 * np.pi * np.cumsum(5.0 * v) / SR  # wheel rotation phase (~5 rev/s at speed)
    rough = 1 + 0.7 * nrm(band(noise(n), 8, 60))
    wheel = 1 + 0.3 * np.sin(rot) + 0.15 * np.sin(2 * rot + 0.7)
    att = np.minimum(t / 0.1, 1)
    low = nrm(band(noise(n), 150, 700, tilt=-0.8)) * v ** 0.6
    mid = nrm(band(noise(n), 700, 2200)) * v ** 0.9
    high = nrm(band(noise(n), 2200, 6500, tilt=-0.8)) * v ** 1.8
    grind = (low * 0.8 + mid * 0.6 + high * 0.35) * rough * wheel * att * (0.35 + 0.65 * v) * (v > 0)
    # thin squeal near the end, rising slightly as it slows, cut by the stop
    sq_env = np.clip((t - 1.25) / 0.5, 0, 1) ** 1.5 * np.clip((ts - t) / 0.06, 0, 1)
    sq_f = 3050 + 160 * np.clip((t - 1.25) / 0.9, 0, 1) + 12 * np.sin(2 * np.pi * 6.0 * t)
    ph = 2 * np.pi * np.cumsum(sq_f) / SR
    squeal = (np.sin(ph) + 0.15 * np.sin(2 * ph)) * sq_env * (1 + 0.3 * nrm(band(noise(n), 2, 9)))
    x = grind * 1.0 + squeal * 0.10
    # final clunk as it stops, and the car rocking back
    cl = thump(0.35, 85, 0.07, f_end=58) + nrm(burst(int(0.35 * SR), 250, 1600, 0.02)) * 0.5
    cl += modes(np.arange(int(0.35 * SR)) / SR, (720, 1310), (0.08, 0.05), (0.08, 0.06))
    place(x, cl, ts, 0.75)
    place(x, thump(0.3, 60, 0.06, f_end=45), ts + 0.17, 0.25)
    finish(fade(x, t_out=0.12), "rail_brake", peak_db=-4)


def start():
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    # engine putter: 14 firings/s, revs to 23, settles at 18
    rate = 18 + 5 * np.exp(-((t - 0.55) / 0.22) ** 2) - 4 * np.exp(-t / 0.15)
    ph = np.cumsum(rate) / SR
    fire = np.nonzero(np.diff(np.floor(ph)) > 0)[0] + 1
    env = 0.55 + 0.45 * np.clip((t - 0.1) / 0.35, 0, 1) - 0.25 * np.clip((t - 0.8) / 0.4, 0, 1)
    train = np.zeros(n)
    train[fire] = env[fire] * np.clip(rng.normal(1.0, 0.12, len(fire)), 0.6, 1.3)
    putter = np.convolve(train, putter_kernel())[:n]
    x += nrm(putter) * 0.6
    # clutch engages: clunk
    tt = np.arange(int(0.4 * SR)) / SR
    clunk = thump(0.4, 80, 0.06, f_end=52) + nrm(burst(len(tt), 200, 1400, 0.02)) * 0.6
    clunk += modes(tt, (480, 910, 1620), (0.12, 0.08, 0.04), (0.09, 0.07, 0.05))
    place(x, clunk, 0.03, 1.0)
    # the jolt as the car moves off: low lurch + loose parts rattling
    place(x, thump(0.5, 50, 0.12, f_end=38), 0.30, 0.8)
    for k in range(7):
        place(x, nrm(burst(int(0.03 * SR), 500, 3500, 0.004)) * rng.uniform(0.1, 0.25), 0.31 + rng.uniform(0, 0.18))
    finish(fade(x, t_out=0.3), "rail_start", peak_db=-4)


def lever():
    n = int(0.4 * SR)
    x = np.zeros(n)
    k = int(0.03 * SR)
    tk = np.arange(k) / SR

    def pawl(g):
        return (nrm(burst(k, 1800, 7000, 0.0018)) + modes(tk, (2900, 4100), (0.25, 0.15), (0.006, 0.004))) * g

    place(x, pawl(0.9), 0.005)  # latch released
    for tc, g in ((0.045, 0.7), (0.075, 0.75), (0.100, 0.8), (0.121, 0.85), (0.139, 0.9), (0.154, 0.9)):
        place(x, pawl(g), tc)
    tt = np.arange(int(0.22 * SR)) / SR
    clunk = thump(0.22, 120, 0.04, f_end=88) + thump(0.22, 190, 0.02) * 0.4
    clunk += nrm(burst(len(tt), 300, 1800, 0.012)) * 0.7
    clunk += modes(tt, (640, 1170, 1890), (0.15, 0.10, 0.06), (0.07, 0.05, 0.04))
    place(x, clunk, 0.172)
    place(x, nrm(burst(int(0.02 * SR), 800, 4000, 0.003)) * 0.15, 0.235)  # settle
    finish(fade(x, t_out=0.06), "rail_lever", peak_db=-4)


def bell():
    n = int(2.2 * SR)
    x = np.zeros(n)
    f0 = 1060.0
    ratios = (0.52, 1.0, 2.32, 2.74, 3.96, 5.25, 6.8)
    amps = (0.12, 1.0, 0.5, 0.38, 0.26, 0.15, 0.08)
    taus = (0.9, 0.75, 0.45, 0.38, 0.25, 0.17, 0.11)
    for t0, g in ((0.0, 1.0), (0.78, 0.85)):
        m = n - int(t0 * SR)
        tt = np.arange(m) / SR
        s = modes(tt, [f0 * r for r in ratios], amps, taus, beat=1.4)
        s += nrm(burst(m, 2500, 9000, 0.002)) * 0.25  # clapper
        place(x, s * np.minimum(tt / 0.0005, 1), t0, g)
    finish(fade(x, t_out=0.35), "rail_bell", peak_db=-5)


if __name__ == "__main__":
    os.makedirs(SCRATCH, exist_ok=True)
    roll_loop()
    engine_loop()
    clack("rail_clack", 78, (1480, 2270, 3650, 5120), (0.09, 0.07, 0.05, 0.03), 0.011, 0.016)
    clack("rail_clack_b", 66, (1320, 2060, 3410, 4720), (0.12, 0.08, 0.06, 0.035), 0.008, 0.024)
    brake()
    start()
    lever()
    bell()
    for nm, loop in (("rail_roll_loop", True), ("rail_engine_loop", True), ("rail_clack", False),
                     ("rail_clack_b", False), ("rail_brake", False), ("rail_start", False),
                     ("rail_lever", False), ("rail_bell", False)):
        report(nm, loop)
    try:
        os.rmdir(SCRATCH)
    except OSError:
        pass
