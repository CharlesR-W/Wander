#!/usr/bin/env python3
"""Arctic Station sound pass (2026-12-06): room-tone loops, sparse point-source loops and three
footstep sets that the station lacked. Synthesised loops are built in the frequency domain over
exactly the loop length (random phase, integer-cycle hums and LFOs), so they are seamless by
construction; recorded loops are crossfaded tail-into-head.

    uv run --with numpy python assets/shared/audio/make_arctic_sound.py [names...]

Freesound sources (all CC0) are fetched as HQ Ogg previews into ~/.cache/wander-audio-src/<id>/
(outside the repo) using FREESOUND_API_KEY from .env.local. Writes:

  ambience/arctic_room_quiet.ogg    60 s stereo  still small-room tone, no hum (bedrooms, far room)
  ambience/arctic_plant_thrum.ogg   60 s stereo  distant plant room: low thrum, 50 Hz family, air
  ambience/arctic_glass_hall.ogg    60 s stereo  big glazed hall: low building rumble, wide soft air,
                                                 slow pressure swells (library, arm, dome)
  ambience/arctic_glass_ticks[_b].ogg 60 s mono  sparse thermal ticks of glazing frames (point source;
                                                 two variants so neighbouring emitters don't tick in step)
  ambience/arctic_ice_creaks[_b].ogg  64 s mono  sparse deep ice creaks (cavern point sources; two variants)
  ambience/arctic_screen_rattle.ogg 60 s mono    loose metal screen rattling in the storm (exterior)
  core/audio/footsteps/linoleum/    10 steps     sneaker on tile/lino (Freesound 170503)
  core/audio/footsteps/stone/       10 steps     boots on stone flags (Freesound 409610)
  core/audio/footsteps/ice/         10 steps     boots on ice (Freesound 4056xx, 539683)
  core/audio/footsteps/glass/       10 steps     synthesised: Kenney hard step + glass-slab modes

Levels: beds -23 LUFS integrated (as every arctic_* bed); sparse point loops about -33 LUFS
(as clock_tick); footsteps RMS of the first 150 ms -21 dB, peak <= -1 dBFS (as the Kenney sets).
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
CACHE = os.path.expanduser("~/.cache/wander-audio-src")
rng = np.random.default_rng(20261206)


# ---------------------------------------------------------------- io

def key():
    k = os.environ.get("FREESOUND_API_KEY")
    if k:
        return k
    for line in open(os.path.join(ROOT, ".env.local")):
        if line.startswith("FREESOUND_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("FREESOUND_API_KEY missing")


def source(fid):
    p = os.path.join(CACHE, str(fid), "preview.ogg")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        meta = json.load(urllib.request.urlopen(
            f"https://freesound.org/apiv2/sounds/{fid}/?fields=previews,license&token={key()}"))
        assert "publicdomain/zero" in meta["license"], (fid, meta["license"])
        urllib.request.urlretrieve(meta["previews"]["preview-hq-ogg"], p)
    return p


def load(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).astype(np.float64)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def write(x, out, target_lufs=None, peak_db=-1.0):
    """x: (n,) or (n, ch). Normalise to target LUFS (two passes) with a peak ceiling, write Vorbis q5."""
    if x.ndim == 1:
        x = x[:, None]
    x = x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for _ in range(2 if target_lufs is not None else 1):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
            with wave.open(t.name, "wb") as w:
                w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-c:a", "libvorbis", "-q:a", "5", out],
                           check=True)
            os.unlink(t.name)
        if target_lufs is None:
            break
        g = 10 ** ((target_lufs - lufs(out)) / 20)
        if np.abs(x).max() * g > 10 ** (peak_db / 20):
            g = 10 ** (peak_db / 20) / np.abs(x).max()
        x = x * g
    print(f"  {os.path.relpath(out, ROOT)}: {len(x) / SR:.2f} s, {x.shape[1]} ch, "
          f"{lufs(out) if len(x) > SR * 0.5 else float('nan'):.1f} LUFS, peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")


# ---------------------------------------------------------------- synthesis helpers

def shaped_noise(n, shape, seed=None):
    """Periodic noise of n samples with magnitude spectrum shape(f) (seamless when looped)."""
    r = np.random.default_rng(seed) if seed is not None else rng
    f = np.fft.rfftfreq(n, 1 / SR)
    mag = shape(np.maximum(f, 1e-3))
    mag[0] = 0
    X = mag * np.exp(2j * np.pi * r.random(len(f)))
    x = np.fft.irfft(X, n)
    return x / (np.std(x) + 1e-12)


def tone(n, freq, phase=0.0):
    """Sine with an integer number of cycles over n samples (rounded), so it loops."""
    cyc = round(freq * n / SR)
    return np.sin(2 * np.pi * cyc * np.arange(n) / n + phase)


def lfo(n, period_s, depth_db, phase=0.0):
    """Slow periodic gain (integer cycles over the loop)."""
    cyc = max(1, round(n / SR / period_s))
    return 10 ** (depth_db / 20 * np.sin(2 * np.pi * cyc * np.arange(n) / n + phase))


def bandshape(lo, hi, slope_db_oct=0.0, ref=100.0):
    def s(f):
        g = (f / ref) ** (slope_db_oct / 6.02)
        g *= 1 / np.sqrt(1 + (lo / f) ** 8)        # 4th-order-ish high-pass
        g *= 1 / np.sqrt(1 + (f / hi) ** 8)        # 4th-order-ish low-pass
        return g
    return s


def stereo(n, shape, corr=0.5, seed=0):
    a = shaped_noise(n, shape, seed)
    b = shaped_noise(n, shape, seed + 1)
    c = shaped_noise(n, shape, seed + 2)
    k = np.sqrt(corr)
    return np.stack([k * a + np.sqrt(1 - corr) * b, k * a + np.sqrt(1 - corr) * c], 1)


def crossfade_loop(x, xf_s=3.0):
    """Seamless loop from a recording: overlap the tail into the head (equal power)."""
    m = int(xf_s * SR)
    a = np.linspace(0, np.pi / 2, m)
    fin, fout = np.sin(a), np.cos(a)
    if x.ndim > 1:
        fin, fout = fin[:, None], fout[:, None]
    # output = [tail faded out + head faded in, middle]; its end runs straight into the tail's start
    return np.concatenate([x[-m:] * fout + x[:m] * fin, x[m:-m]])


def fft_filter(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = (1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)) * (1 / np.sqrt(1 + (f / hi) ** 4))
    if x.ndim == 1:
        return np.fft.irfft(np.fft.rfft(x) * g, len(x))
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, i]) * g, len(x)) for i in range(x.shape[1])], 1)


# ---------------------------------------------------------------- beds

def room_quiet():
    n = 60 * SR
    x = stereo(n, bandshape(35, 4500, -4.0), corr=0.55, seed=10)
    x *= lfo(n, 30, 0.8)[:, None]
    write(x, os.path.join(HERE, "ambience/arctic_room_quiet.ogg"), -23.0)


def plant_thrum():
    n = 60 * SR
    low = stereo(n, bandshape(22, 260, -6.0, ref=40), corr=0.8, seed=20) * 1.0
    low *= lfo(n, 12, 1.5)[:, None]                         # slow breathing of the plant
    hum = (0.10 * tone(n, 50) + 0.16 * tone(n, 100) + 0.05 * tone(n, 100.05)   # 20 s beat on 100 Hz
           + 0.06 * tone(n, 150, 1.0) + 0.025 * tone(n, 200, 2.0) + 0.012 * tone(n, 300, 0.5))
    hum *= lfo(n, 20, 2.0, 1.3)
    air = stereo(n, bandshape(400, 6000, -3.0, ref=1000), corr=0.3, seed=21) * 0.06
    x = fft_filter(low * 0.4 + hum[:, None] * 0.9 + air, 28, 20000)
    write(x, os.path.join(HERE, "ambience/arctic_plant_thrum.ogg"), -23.0)


def glass_hall():
    n = 60 * SR
    rumble = stereo(n, bandshape(18, 120, -6.0, ref=30), corr=0.85, seed=30)
    rumble *= lfo(n, 15, 3.0)[:, None] * lfo(n, 60, 2.0, 2.0)[:, None]   # pressure swells
    body = stereo(n, bandshape(60, 1800, -5.0), corr=0.35, seed=31)
    # long-hall modes: gentle narrow bumps
    modes = sum(stereo(n, (lambda c: (lambda f: np.exp(-0.5 * ((f - c) / (c * 0.03)) ** 2)))(c), corr=0.5, seed=40 + i)
                for i, c in enumerate([48.0, 71.0, 97.0, 142.0]))
    air = stereo(n, bandshape(1500, 9000, -2.0, ref=2000), corr=0.1, seed=32)
    air *= lfo(n, 20, 2.0, 0.7)[:, None]
    x = 0.30 * rumble + 0.45 * body + 0.10 * modes + 0.08 * air
    write(x, os.path.join(HERE, "ambience/arctic_glass_hall.ogg"), -23.0)


# ---------------------------------------------------------------- sparse point loops

def place_events(n, events, times):
    out = np.zeros(n)
    for ev, t in zip(events, times):
        i = int(t * SR)
        L = min(len(ev), n - i)
        out[i:i + L] += ev[:L]
        if L < len(ev):                       # wrap so the loop stays seamless
            out[:len(ev) - L] += ev[L:]
    return out


def glass_ticks(seed=7, name="arctic_glass_ticks.ogg"):
    n = 60 * SR
    r = np.random.default_rng(seed)
    events, times = [], []
    t = 1.3
    while t < 58:
        L = int(0.12 * SR)
        k = np.arange(L) / SR
        burst = r.standard_normal(L) * np.exp(-k / 0.0015)
        burst = fft_filter(burst, 1500, 7000)
        ring = sum(a * np.sin(2 * np.pi * f * k + r.random() * 6) * np.exp(-k / d)
                   for f, a, d in [(r.uniform(1600, 2200), 1.0, 0.018), (r.uniform(3000, 3600), 0.6, 0.010),
                                   (r.uniform(5200, 6000), 0.3, 0.006)])
        thump = 0.4 * np.sin(2 * np.pi * r.uniform(180, 260) * k) * np.exp(-k / 0.012)
        ev = (burst * 0.8 + ring * 0.25 + thump * 0.3) * 10 ** (r.uniform(-14, 0) / 20)
        # sometimes a double tick (frame and pane)
        if r.random() < 0.3:
            ev = ev + np.concatenate([np.zeros(int(r.uniform(0.04, 0.09) * SR)), ev * 0.5])[:L]
        events.append(ev); times.append(t)
        t += r.uniform(2.5, 9.0)
    x = place_events(n, events, times)
    x += shaped_noise(n, bandshape(200, 8000, -3), 70) * 10 ** (-66 / 20)   # keep it from being digital zero
    write(x, os.path.join(HERE, "ambience", name), -34.0, peak_db=-6.0)


def ice_creaks(seed=11, name="arctic_ice_creaks.ogg"):
    """Vrymaa 735401 (CC0): designed creaks (pitched-down leather), cut into events, spaced."""
    src = load(source(735401), 1)[:, 0]
    src = fft_filter(src, 35, 6000)
    h = 441
    env = np.sqrt(np.convolve(src ** 2, np.ones(h) / h, "same"))[::h]
    db = 20 * np.log10(env + 1e-9)
    floor = np.percentile(db, 30)
    active = db > floor + 15
    # contiguous active regions of 0.6-4 s
    regs, i = [], 0
    while i < len(active):
        if active[i]:
            j = i
            while j < len(active) and (active[j] or (j + 25 < len(active) and active[j:j + 25].any())):
                j += 1
            if 60 <= j - i <= 400:
                regs.append((i, j))
            i = j
        else:
            i += 1
    regs.sort(key=lambda r: -db[r[0]:r[1]].max())
    picks = sorted(regs[:7])
    print(f"  ice creaks: {len(regs)} regions, using {[(a / 100, b / 100) for a, b in picks]}")
    events = []
    for a, b in picks:
        s, e = max(0, a * h - 2205), min(len(src), b * h + 8820)
        ev = src[s:e].copy()
        fi, fo = int(0.03 * SR), int(0.4 * SR)
        ev[:fi] *= np.linspace(0, 1, fi); ev[-fo:] *= np.linspace(1, 0, fo) ** 2
        events.append(ev)
    n = 64 * SR
    r = np.random.default_rng(seed)
    events = [events[i] for i in r.permutation(len(events))]
    times = np.cumsum(r.uniform(5.0, 11.0, len(events)))
    times = times / times[-1] * 58.0
    gains = 10 ** (r.uniform(-8, 0, len(events)) / 20)
    x = place_events(n, [e * g for e, g in zip(events, gains)], times)
    x += shaped_noise(n, bandshape(30, 3000, -6), 71) * 10 ** (-60 / 20)
    write(x, os.path.join(HERE, "ambience", name), -33.0, peak_db=-6.0)


def screen_rattle():
    """CHallSmith 870882 (CC0): metal window screens rattling in a storm, contact mics.
    A 63 s stretch, low-passed a little, crossfaded to a 60 s loop."""
    src = load(source(870882), 1)[:, 0]
    h = SR
    rms = np.array([np.sqrt(np.mean(src[i:i + h] ** 2)) for i in range(0, len(src) - h, h)])
    # choose the 63 s window whose loudness varies most smoothly (std of 1 s RMS in dB lowest, no peaks)
    best, bi = 1e9, 0
    dbs = 20 * np.log10(rms + 1e-9)
    for i in range(0, len(dbs) - 63):
        w = dbs[i:i + 63]
        score = w.std() + max(0, w.max() - np.median(w) - 8)
        if score < best:
            best, bi = score, i
    print(f"  screen rattle: window {bi}-{bi + 63} s (score {best:.2f})")
    seg = src[bi * SR:(bi + 63) * SR]
    seg = fft_filter(seg, 200, 7000)   # contact-mic rumble below 200 Hz would otherwise carry the level
    write(crossfade_loop(seg, 3.0), os.path.join(HERE, "ambience/arctic_screen_rattle.ogg"), -23.0)


# ---------------------------------------------------------------- footsteps

FOOT = os.path.join(ROOT, "core/audio/footsteps")


def pick_steps(x, min_gap=0.35, rel_db=14, maxlen=0.5):
    """Peak-pick steps in a stereo recording; return list of (n, 2) clips starting just before onset."""
    m = x.mean(1)
    h = 220
    env = np.sqrt(np.convolve(m ** 2, np.ones(h) / h, "same"))[::h]
    db = 20 * np.log10(env + 1e-9)
    top = db.max()
    gap = int(min_gap * SR / h)
    peaks = [i for i in range(len(db)) if db[i] > top - rel_db and db[i] == db[max(0, i - gap):i + gap + 1].max()]
    clips = []
    for p in peaks:
        o = p
        while o > 0 and p - o < int(0.08 * SR / h) and db[o] > db[p] - 22:
            o -= 1
        e = p
        while e < len(db) - 1 and (e - o) < int(maxlen * SR / h) and db[e] > db[p] - 38:
            e += 1
        clips.append((db[p], x[o * h:(e + 1) * h].copy()))
    return clips


def finish_step(c, target=-21.0, peak=-1.0):
    fi = int(0.002 * SR)
    c[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(len(c) * 0.35)
    c[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 2)[:, None]
    m = c.mean(1)
    i = np.argmax(np.abs(m))
    seg = m[max(0, i - 441):i + int(0.15 * SR)]
    g = 10 ** ((target - 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12)) / 20)
    g = min(g, 10 ** (peak / 20) / (np.abs(c).max() + 1e-12))
    return c * g


def write_set(kind, clips):
    d = os.path.join(FOOT, kind)
    os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, f"footstep_{kind}_*.ogg")):
        os.unlink(f)
    for i, c in enumerate(clips):
        c = finish_step(c)
        write(c, os.path.join(d, f"footstep_{kind}_{i:03d}.ogg"), None, peak_db=20 * np.log10(np.abs(c).max()))


def steps_linoleum():
    x = load(source(170503))
    x = fft_filter(x, 70, 14000)
    clips = pick_steps(x, min_gap=0.4, rel_db=12, maxlen=0.42)
    clips = sorted(clips, key=lambda c: -c[0])[:12]
    # drop the two loudest (scuff/stamp outliers), keep 10 most typical
    clips = [c for _, c in clips[2:12]]
    write_set("linoleum", clips)


def steps_stone():
    """Boots on stone flags (Freesound 409610 "Pasos piedra", CC0), 10 typical steps."""
    x = load(source(409610))
    x = fft_filter(x, 70, 14000)
    clips = pick_steps(x, min_gap=0.4, rel_db=12, maxlen=0.42)
    clips = sorted(clips, key=lambda c: -c[0])[:12]
    write_set("stone", [c for _, c in clips[2:12]])


def steps_ice():
    clips = []
    for fid in [405634, 405633, 405631, 405638, 405637, 405636, 405635, 539683]:
        x = load(source(fid))
        x = fft_filter(x, 90, 15000)
        cs = pick_steps(x, min_gap=0.25, rel_db=8, maxlen=0.55)
        clips += [c for _, c in sorted(cs, key=lambda c: -c[0])[:2]]
    clips = [c for c in clips if len(c) > 0.12 * SR][:10]
    write_set("ice", clips)


def steps_glass():
    """No CC0 recording of walking on a glass floor exists on Freesound (only broken glass).
    Kenney's hard concrete heel (CC0, in-repo) is high-passed and given the modes of a thick
    laminated slab: a dull knock with a short, faint ring; pitch-varied so 5 sources give 10 steps."""
    srcs = sorted(glob.glob(os.path.join(FOOT, "concrete", "footstep_concrete_*.ogg")))
    r = np.random.default_rng(5)
    clips = []
    for i in range(10):
        x = load(srcs[i % len(srcs)])
        rate = r.uniform(0.93, 1.07)
        idx = np.arange(0, len(x) - 1, rate)
        x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
        x = fft_filter(x, 180, 12000)
        L = int(0.32 * SR)
        k = np.arange(L) / SR
        exc = np.zeros(L); exc[:len(x)] = x.mean(1)[:L]
        modes = np.zeros(L)
        for f, a, d in [(r.uniform(420, 470), 0.35, 0.030), (r.uniform(1180, 1260), 0.25, 0.022),
                        (r.uniform(2350, 2480), 0.18, 0.016), (r.uniform(3900, 4150), 0.10, 0.010)]:
            ir = np.sin(2 * np.pi * f * k) * np.exp(-k / d)
            modes += a * np.fft.irfft(np.fft.rfft(exc, 2 * L) * np.fft.rfft(ir, 2 * L), 2 * L)[:L] / 40
        y = np.zeros((L, 2))
        y[:len(x)] += x[:L] * 0.8
        y += np.stack([modes, np.roll(modes, 9)], 1)
        clips.append(y)
    write_set("glass", clips)


JOBS = {
    "room_quiet": room_quiet, "plant_thrum": plant_thrum, "glass_hall": glass_hall,
    "glass_ticks": glass_ticks, "glass_ticks_b": lambda: glass_ticks(8, "arctic_glass_ticks_b.ogg"),
    "ice_creaks": ice_creaks, "ice_creaks_b": lambda: ice_creaks(12, "arctic_ice_creaks_b.ogg"),
    "screen_rattle": screen_rattle,
    "linoleum": steps_linoleum, "stone": steps_stone, "ice": steps_ice, "glass": steps_glass,
}

if __name__ == "__main__":
    for name in (sys.argv[1:] or JOBS):
        print(name)
        JOBS[name]()
