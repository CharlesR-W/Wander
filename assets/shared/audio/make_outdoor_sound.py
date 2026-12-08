#!/usr/bin/env python3
"""Outdoor ambience set for large landscapes (2026-12-07): quiet, wide beds that loop seamlessly over
60-120 s (all of different lengths, so layers never realign), sparse event loops, and mono one-shots
for a Soundscape node. Freesound CC0 recordings (licence checked through the API, HQ Ogg previews cached
in ~/.cache/wander-audio-src/<id>/, FREESOUND_API_KEY from .env.local) plus a little synthesis.
Reuses the helpers of make_arctic_sound.py.

    uv run --with numpy python assets/shared/audio/make_outdoor_sound.py [names...]   (no names: all, then review)
    uv run --with numpy python assets/shared/audio/make_outdoor_sound.py review       (measure + spectrograms only)

Loops (ambience/, -23 LUFS integrated, true peak <= -1 dBFS, Vorbis q3 stereo / q2 mono):
  out_wind_soft.ogg       97 s  light breeze in dunes, steady                 Kinoton 393567
  out_wind_moor.ogg      113 s  steady wind over open grassland               bruno.auzet 785224
  out_wind_strong.ogg     89 s  heavy gusting wind, exposed                   Kinoton 656680
  out_wind_pines.ogg     107 s  wind in high pines                            bruno.auzet 670307
  out_wind_leaves.ogg     83 s  wind in cottonwood leaves                     Danjocross 579250
  out_grass_rustle.ogg   101 s  wind in dry grass, mic near the ground        felix.blume 666177
  out_sea_far.ogg         94 s  distant surf: crashes over a steady wash      TRP 577324 + TRP 717853
  out_sea_shore.ogg       91 s  waves lapping on a sand-and-pebble beach      acollier123 401160
  out_lake_lap.ogg        86 s  small waves lapping at a lake edge            TRP 573191
  out_stream.ogg         109 s  MONO small brook, close                       TRP 567730
  out_waterfall_near.ogg 103 s  MONO big waterfall in a forest                BonnyOrbit 442475
  out_waterfall_far.ogg  117 s  MONO small waterfall heard from a distance    pippone59 788715
  out_rain_grass.ogg      79 s  rain on grass and leaves                      SamsterBirdies 584268
  out_insects_night.ogg   73 s  night crickets                                Nox_Sound 637083 + timothyd4y 587907
  out_birds_dawn.ogg     119 s  dawn chorus by a lake, even, no lead bird     Garuda1982 852696
  out_birds_moor.ogg     111 s  larks, lapwing: 5 sparse appearances (gated)  Elanor1995 688868
  out_gulls_far.ogg       71 s  cliff gulls, distant waves: 3 sparse (gated)  nikitralala 317676
  out_thunder_far.ogg     99 s  sparse distant thunder rolls (event loop)     fran_marenco 796529 + Yuval 196125
  out_air_high.ogg        61 s  quiet high open-air floor                     synth
  out_creak_mast.ogg      67 s  MONO sparse wooden and metal creaks (events)  Sacha.Julien 726217 + LiftPizzas 611149

One-shots (sfx/, mono, peak -3 dBFS, Vorbis q2):
  out_bird_a.ogg  raven calls            SoundsLikeYukon 723570
  out_bird_b.ogg  raptor calls (buzzard?)  Jaturo 194678
  out_bird_c.ogg  blackbird phrase       tinga 189526
  out_bird_d.ogg  songbird phrase (wren?)  Joker313 683402
  out_bird_e.ogg  skylark snippet        Kinoton 387426
  out_owl.ogg     tawny owl hoot         Vrymaa 735744
  out_gust_a.ogg  single gust            ZIP.Creates 726317
  out_gust_b.ogg  single gust            ZIP.Creates 726316
  out_bell_far.ogg      church bell at ~300 m, two strikes   TSP-Talk 846302
  out_rock_clatter.ogg  small stones falling                 Tim_Verberne 576103 + 576104
  out_dog_far.ogg       dog barking in the distance          fleurescence 573146
  out_sheep_far.ogg     sheep bleat, softened for distance   zachrau 383144
  out_creak_a.ogg       wooden tree creak                    Sacha.Julien 726217
  out_creak_b.ogg       metal windmill squeak                LiftPizzas 611149

`review` writes a spectrogram per file and measurements.md into _review/ (which has a .gdignore).
"""
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mas", os.path.join(HERE, "make_arctic_sound.py"))
mas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mas)
SR = mas.SR
AMB = os.path.join(HERE, "ambience")
SFX = os.path.join(HERE, "sfx")
REVIEW = os.path.join(HERE, "_review")
SOURCES = {}       # output name -> source note (for the review table)


# ---------------------------------------------------------------- io and measurement

def src(fid, ch=2):
    return mas.load(mas.source(fid), ch)


def encode(x, out, q):
    if x.ndim == 1:
        x = x[:, None]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        with wave.open(t.name, "wb") as w:
            w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-c:a", "libvorbis", "-q:a", str(q), out],
                   check=True)
    os.unlink(t.name)


def measure(path):
    """Integrated LUFS, true peak dBFS, max short-term LUFS (after the first 3 s)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true:framelog=info",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", r)[-1])
    st = [float(s) for t, s in re.findall(r"t: ([\d.]+)\s+TARGET.*?S:\s*(-?[\d.]+)", r) if float(t) > 3.0]
    return i, tp, (max(st) if st else float("nan"))


def limit(x, ceil_db):
    """Look-ahead peak limiter (5 ms) so sample peaks stay under ceil_db."""
    c = 10 ** (ceil_db / 20)
    a = np.abs(x).max(1) if x.ndim > 1 else np.abs(x)
    g = np.minimum(1.0, c / (a + 1e-12))
    w = int(0.005 * SR)
    # running minimum over +-w, then smooth (attack/release)
    from numpy.lib.stride_tricks import sliding_window_view
    gp = np.pad(g, (w, w), constant_values=1.0)
    gm = sliding_window_view(gp, 2 * w + 1).min(1)
    k = np.hanning(2 * w + 1); k /= k.sum()
    gs = np.convolve(np.pad(gm, (w, w), mode="edge"), k, "valid")   # <= g everywhere: every term is a min over n
    return x * (gs[:, None] if x.ndim > 1 else gs)


def finish(x, out, target_lufs=-23.0, q=3, peak_db=-1.0):
    """Loudness-normalise (measured on the encoded file) with a true-peak ceiling; write Vorbis q."""
    x = x / (np.abs(x).max() + 1e-12) * 0.5
    over = 0.7          # margin between the sample-peak ceiling and the true-peak target (Vorbis overshoot)
    for _ in range(6):
        encode(x, out, q)
        i, tp, _ = measure(out)
        g = target_lufs - i
        if abs(g) < 0.15 and tp <= peak_db:
            break
        if tp > peak_db:
            over += tp - peak_db + 0.2
        x = x * 10 ** (g / 20)
        if 20 * np.log10(np.abs(x).max() + 1e-12) > peak_db - over:
            x = limit(x, peak_db - over)
    i, tp, smax = measure(out)
    print(f"  {os.path.relpath(out, mas.ROOT)}: {len(x) / SR:.2f} s, {x.shape[1] if x.ndim > 1 else 1} ch, "
          f"{i:.1f} LUFS, true peak {tp:.1f} dBFS, max short-term {smax:.1f} LUFS")


def oneshot(x, out, peak_db=-3.0, q=2):
    x = x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)
    encode(x, out, q)
    i, tp, _ = measure(out)
    print(f"  {os.path.relpath(out, mas.ROOT)}: {len(x) / SR:.2f} s, {i:.1f} LUFS, true peak {tp:.1f} dBFS")


# ---------------------------------------------------------------- processing helpers

def flt(x, lo, hi):
    return mas.fft_filter(x, lo, hi)


def db_env(m, h):
    k = len(m) // h
    return 10 * np.log10((m[:k * h].reshape(k, h) ** 2).mean(1) + 1e-12)


def best_window(x, length_s, lo=None, hi=None, avoid=(), spike_db=8.0, lf_hz=None):
    """Start (s) of the length_s window whose 1 s loudness is steadiest, without isolated loud events,
    and whose head and tail match (for the crossfade). Optional band limits for the measurement,
    `avoid` = [(a, b) s] spans to exclude, `lf_hz` adds a penalty on low-band swells (aircraft)."""
    m = x.mean(1) if x.ndim > 1 else x
    mb = flt(m, lo or 20, hi or 20000) if (lo or hi) else m
    d = db_env(mb, SR)
    dl = db_env(flt(m, 20, lf_hz), SR) if lf_hz else None
    L = int(length_s)
    best, bs = 1e9, 0
    for s in range(0, len(d) - L + 1):
        if any(s < b and s + L > a for a, b in avoid):
            continue
        w = d[s:s + L]
        med = np.median(w)
        score = w.std() + 0.5 * max(0, w.max() - med - spike_db) + 0.3 * abs(w[:4].mean() - w[-4:].mean())
        if dl is not None:
            wl = dl[s:s + L]
            score += 0.5 * max(0, wl.max() - np.median(wl) - 6)
        if score < best:
            best, bs = score, s
    return bs, best


def window(x, start_s, length_s):
    a = int(start_s * SR)
    return x[a:a + int(length_s * SR)]


def narrow(x, max_side_db=-6.0):
    """Limit stereo width: side power at most max_side_db relative to mid."""
    if x.ndim == 1:
        return x
    mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    r = 10 * np.log10((side ** 2).mean() / ((mid ** 2).mean() + 1e-20) + 1e-20)
    if r > max_side_db:
        side = side * 10 ** ((max_side_db - r) / 20)
    return np.stack([mid + side, mid - side], 1)


def mono(x):
    if x.ndim == 1:
        return x
    mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    if (side ** 2).mean() > 0.5 * (mid ** 2).mean():     # wide/phasey source: a single channel is safer
        return x[:, 0]
    return mid


def loop(x, length_s, xf_s):
    """Crossfade a (length_s + xf_s) recording into an exactly length_s seamless loop."""
    n = int((length_s + xf_s) * SR)
    assert len(x) >= n, (len(x) / SR, length_s + xf_s)
    return mas.crossfade_loop(x[:n], xf_s)


def tile(x, n):
    reps = int(np.ceil(n / len(x)))
    return np.concatenate([x] * reps)[:n]


def events(m, lo, hi, rel_db=12, min_s=0.4, max_s=12.0, pre=0.25, post=1.5, gap_s=0.6):
    """Find event regions in mono m: band envelope (50 ms) above the 30th-percentile floor + rel_db.
    Returns [(start_sample, end_sample, peak_db)] with pre/post padding (post extends the tail)."""
    h = int(0.05 * SR)
    d = db_env(flt(m, lo, hi), h)
    floor = np.percentile(d, 30)
    act = d > floor + rel_db
    g = int(gap_s / 0.05)
    regs, i = [], 0
    while i < len(act):
        if act[i]:
            j = i
            while j < len(act) and act[j:j + g].any():
                j += 1
            if min_s <= (j - i) * 0.05 <= max_s:
                # extend the tail until the envelope is near the floor (no cut-off decays)
                e = j
                while e < len(d) - 1 and d[e] > floor + 4 and (e - j) * 0.05 < post * 3:
                    e += 1
                a = max(0, i * h - int(pre * SR))
                b = min(len(m), e * h + int(post * SR))
                regs.append((a, b, float(d[i:j].max())))
            i = j
        else:
            i += 1
    return regs


def fade(ev, fi=0.02, fo=0.5):
    ev = ev.copy()
    a, b = int(fi * SR), min(int(fo * SR), len(ev) // 2)
    ev[:a] *= np.linspace(0, 1, a)
    ev[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return ev


def place(n, evs, times):
    return mas.place_events(n, evs, times)


# ---------------------------------------------------------------- beds

def bed(name, fid, length_s, xf_s=4.0, lo=40, hi=18000, out_mono=False, start=None, measure_band=(None, None),
        avoid=(), side_db=-6.0, gate=None, lf_hz=None, spike_db=8.0):
    x = src(fid)
    if start is None:
        start, score = best_window(x, length_s + xf_s + 1, *measure_band, avoid=avoid, lf_hz=lf_hz, spike_db=spike_db)
        print(f"  source {fid}: window {start}-{start + length_s + xf_s:.0f} s of {len(x) / SR:.0f} s (score {score:.2f})")
    seg = flt(window(x, start, length_s + xf_s), lo, hi)
    if hi < 12000:                      # twice: 24 dB/oct, so a low-pass really removes what it is for
        seg = flt(seg, 20, hi)
    y = loop(seg, length_s, xf_s)
    if gate:
        y = gate(y)
    if out_mono:
        y = mono(y)
    else:
        y = narrow(y, side_db)
    finish(y, os.path.join(AMB, name), -23.0, q=2 if out_mono else 3)


def wind_soft():
    bed("out_wind_soft.ogg", 393567, 97, 5, lo=40, hi=9000)   # above 9 kHz it is only recorder hiss


def wind_moor():
    bed("out_wind_moor.ogg", 785224, 113, 5, lo=70)


def wind_strong():
    # avoid the last 40 s: a much louder squall at ~190 s
    bed("out_wind_strong.ogg", 656680, 89, 5, lo=45, avoid=[(150, 200)])


def wind_pines():
    # a few faint small-bird calls sit at 7-8.5 kHz in this stretch; the needle hiss is below 5 kHz
    bed("out_wind_pines.ogg", 670307, 107, 5, lo=45, hi=5500, measure_band=(2500, 9000), spike_db=6)


def wind_leaves():
    bed("out_wind_leaves.ogg", 579250, 83, 4, lo=60)


def grass_rustle():
    # birds sit above 2.5 kHz: choose the stretch with the steadiest high band (fewest calls)
    bed("out_grass_rustle.ogg", 666177, 101, 5, lo=60, measure_band=(2500, 9000))


def sea_far():
    """TRP 577324 (distant crashes, 100 s) over TRP 717853 (steady distant wash, tiled), low-passed for distance."""
    a = src(577324)
    b = src(717853)
    n = int(98 * SR)
    a = a[:n]
    bl = loop(b, 83, 4)
    mix = a + 0.7 * tile(bl, n) * np.sqrt((a ** 2).mean() / ((bl ** 2).mean() + 1e-20))
    mix = flt(mix, 30, 3500)
    finish(narrow(loop(mix, 94, 4), -6), os.path.join(AMB, "out_sea_far.ogg"), -23.0, q=3)


def sea_shore():
    bed("out_sea_shore.ogg", 401160, 91, 5, lo=40, start=4)


def lake_lap():
    bed("out_lake_lap.ogg", 573191, 86, 4, lo=60, hi=7000, start=2)   # close-miked: soften the splash tops


def stream():
    bed("out_stream.ogg", 567730, 109, 4, lo=60, out_mono=True)


def waterfall_near():
    bed("out_waterfall_near.ogg", 442475, 103, 4, lo=45, out_mono=True, start=3)


def waterfall_far():
    # already distant; soften the top a little more
    bed("out_waterfall_far.ogg", 788715, 117, 5, lo=40, hi=7000, out_mono=True)


def rain_grass():
    bed("out_rain_grass.ogg", 584268, 79, 4, lo=50)


def insects_night():
    """Nox_Sound 637083 (the env_crickets source; a 60 s loop) is too short alone for a 73 s bed, so it is
    tiled under the calm middle of timothyd4y 587907 (crickets, katydids) and the mix crossfaded."""
    a = src(587907)
    a = flt(window(a, 16, 76), 300, 16000)
    c = loop(src(637083), 57, 2)
    c = flt(tile(c, len(a)), 300, 16000)
    mix = a + c * np.sqrt((a ** 2).mean() / ((c ** 2).mean() + 1e-20))
    finish(narrow(loop(mix, 73, 3), -6), os.path.join(AMB, "out_insects_night.ogg"), -23.0, q=3)


def birds_dawn():
    # a dense even chorus (richwise 466242 was tried first: one bird sings every ~9 s over all of it);
    # measure the song band, so the chosen stretch has no single bird far louder than the rest
    bed("out_birds_dawn.ogg", 852696, 119, 5, lo=60, lf_hz=300, measure_band=(2000, 9000), spike_db=5)


def sparse_gate(seed, on=(5.0, 10.0), spacing=16.0, floor_db=-20.0, ramp=1.5, band=(1500, 9000)):
    """Return a function that thins a busy loop into sparse appearances: the loop is held floor_db down
    except in a few on-windows centred on its most active moments (cyclic, so the seam is untouched)."""
    def g(y):
        n = len(y)
        m = flt(y.mean(1) if y.ndim > 1 else y, *band)
        h = SR // 10
        e = db_env(np.concatenate([m, m[:h]]), h)[:n // h]
        e = np.convolve(np.concatenate([e[-10:], e, e[:10]]), np.ones(21) / 21, "valid")
        r = np.random.default_rng(seed)
        centres = []
        for i in np.argsort(-e):
            t = i / 10
            dist = [min(abs(t - c), n / SR - abs(t - c)) for c in centres]
            if all(dd >= spacing for dd in dist):
                centres.append(t)
        env = np.full(n, 10 ** (floor_db / 20))
        k = np.arange(n) / SR
        for c in centres:
            L = r.uniform(*on)
            a = c - L * 0.4
            for off in (-n / SR, 0, n / SR):       # cyclic
                d = k - (a + off)
                up = np.clip(d / ramp, 0, 1)
                down = np.clip((L - d) / ramp, 0, 1)
                w = np.sin(np.pi / 2 * np.minimum(up, down)) ** 2
                env = np.maximum(env, w)
        print(f"  gate: {len(centres)} windows at {sorted(round(float(c), 1) for c in centres)} s")
        return y * (env[:, None] if y.ndim > 1 else env)
    return g


def birds_moor():
    # the recording is a near-continuous skylark song: high-pass off its wind (the beds supply wind) and gate
    # it to a handful of 5-10 s appearances with the birds still faint (-20 dB) in between
    bed("out_birds_moor.ogg", 688868, 111, 5, lo=700, hi=7000, start=8, gate=sparse_gate(51))


def gulls_far():
    # binaural: narrow it; drop the low wave/wind energy a little
    # a busy colony: gate to sparse appearances, waves and far calls staying at -14 dB between them
    bed("out_gulls_far.ogg", 317676, 71, 4, lo=150, hi=7000, start=6,
        gate=sparse_gate(52, on=(4.0, 8.0), spacing=14.0, floor_db=-14.0, band=(800, 5000)))


def thunder_far():
    """Event loop: thunder rolls cut from fran_marenco 796529 (dry storm, km away) and Yuval 196125 (low-passed
    to 500 Hz, which removes its birds), placed sparsely over a faint low rumble."""
    evs, bgs = [], []
    for fid, hi in [(796529, 900), (196125, 500)]:
        m = flt(src(fid, 1)[:, 0], 25, hi)
        regs = events(m, 25, 300, rel_db=12, min_s=2.0, max_s=14.0, pre=1.0, post=2.5, gap_s=1.5)
        regs.sort(key=lambda r: -r[2])
        # skip the very loudest (a close strike), take the next ones
        pick = sorted(regs[1:4] if len(regs) > 4 else regs[:3])
        print(f"  thunder {fid}: {len(regs)} rolls, using {[(round(a / SR, 1), round(b / SR, 1)) for a, b, _ in pick]}")
        for a, b, _ in pick:
            ev = m[a:b]
            bgs.append(np.percentile(np.sqrt(np.convolve(ev ** 2, np.ones(4410) / 4410, "valid")), 10))
            evs.append(fade(ev, 2.5, 4.0))
    n = 99 * SR
    r = np.random.default_rng(31)
    evs = [evs[i] for i in r.permutation(len(evs))][:5]
    # sparse: rolls 14-24 s apart, quieter ones further back
    times = np.cumsum(r.uniform(14, 24, len(evs)))
    times = times / times[-1] * 86.0 - r.uniform(6, 9)
    times = np.clip(times, 2, None)
    gains = 10 ** (r.uniform(-9, 0, len(evs)) / 20)
    scale = [1 / (np.sqrt((e ** 2).mean()) + 1e-12) for e in evs]
    x = place(n, [e * s * g for e, s, g in zip(evs, scale, gains)], times)
    # floor at the level the rolls' own background had (after their scaling), so nothing switches on and off
    bg = np.median([b * s * g for b, s, g in zip(bgs, scale, gains)])
    x += mas.shaped_noise(n, mas.bandshape(25, 450, -6, ref=40), 91) * bg
    y = np.stack([x, np.roll(x, 11)], 1)       # near-mono: distant thunder has little width
    finish(y, os.path.join(AMB, "out_thunder_far.ogg"), -23.0, q=3)


def air_high():
    """Synthesised still open air: soft hiss falling ~4.5 dB/oct from 300 Hz, wide, two slow
    breathing LFOs, a faint high sheen. Seamless by construction (periodic spectrum over the loop)."""
    n = 61 * SR
    body = mas.stereo(n, mas.bandshape(120, 9000, -4.5, ref=300), corr=0.25, seed=401)
    body *= mas.lfo(n, 20, 1.2)[:, None] * mas.lfo(n, 61 / 4, 0.8, 1.1)[:, None]
    sheen = mas.stereo(n, mas.bandshape(3000, 12000, -2.0, ref=4000), corr=0.1, seed=402)
    sheen *= mas.lfo(n, 30, 2.0, 2.0)[:, None]
    x = body + 0.12 * sheen
    finish(narrow(x, -5), os.path.join(AMB, "out_air_high.ogg"), -23.0, q=3)


def creak_mast():
    """Event loop: wooden creaks (Sacha.Julien 726217, chestnut and pine in wind) and metal squeaks of an old
    windmill (LiftPizzas 611149), slowed a little so they read as a big structure, 3-9 s apart."""
    evs = []
    m = flt(flt(src(726217, 1)[:, 0], 80, 5000), 20, 5000)
    regs = events(m, 300, 4000, rel_db=15, min_s=0.8, max_s=4.0, pre=0.1, post=0.6, gap_s=0.3)
    regs.sort(key=lambda r: -r[2])
    for a, b, _ in sorted(regs[:7]):
        evs.append(fade(m[a:b], 0.02, 0.4))
    print(f"  creaks 726217: {len(regs)} found, using {len(evs)}")
    w = flt(src(611149, 1)[:, 0], 150, 9000)
    for a, b in [(1.4, 2.7), (3.7, 5.3), (5.6, 7.0)]:     # squeaks, read off its envelope
        evs.append(fade(w[int(a * SR):int(b * SR)], 0.02, 0.3) * 0.6)
    r = np.random.default_rng(41)
    out = []
    for e in evs:       # slow to ~0.85x: a heavier structure
        rate = r.uniform(0.8, 0.9)
        idx = np.arange(0, len(e) - 1, rate)
        out.append(np.interp(idx, np.arange(len(e)), e))
    out = [out[i] for i in r.permutation(len(out))]
    out = [e / (np.abs(e).max() + 1e-12) for e in out]
    n = 67 * SR
    times = np.cumsum(r.uniform(3.0, 9.0, len(out)))
    times = times / times[-1] * 62.0
    gains = 10 ** (r.uniform(-10, 0, len(out)) / 20)
    x = place(n, [e * g for e, g in zip(out, gains)], times)
    x += mas.shaped_noise(n, mas.bandshape(150, 4000, -4), 93) * 10 ** (-52 / 20)
    finish(x, os.path.join(AMB, "out_creak_mast.ogg"), -23.0, q=2)


# ---------------------------------------------------------------- one-shots
# Times were read off a 100 ms band envelope of each source (onset to the end of the decay).

def cut(fid, start, end, lo, hi, fi=0.01, fo=0.4):
    m = flt(mono(src(fid)), lo, hi)
    if hi < 12000:
        m = flt(m, 20, hi)
    return fade(m[int(start * SR):int(end * SR)], fi, fo)


def bird_a():   # three raven caws
    oneshot(cut(723570, 0.25, 2.9, 250, 12000, fo=0.35), os.path.join(SFX, "out_bird_a.ogg"))


def bird_b():   # two bursts of descending raptor calls (sold as buzzard); low-passed off a high whine
    oneshot(cut(194678, 1.5, 5.0, 300, 6000, fi=0.05, fo=0.4), os.path.join(SFX, "out_bird_b.ogg"))


def bird_c():   # a blackbird phrase
    oneshot(cut(189526, 0.0, 3.3, 300, 14000, fi=0.005, fo=0.5), os.path.join(SFX, "out_bird_c.ogg"))


def bird_d():   # wren song; the recording's background is close under it, so high-pass hard (song is 3-8 kHz)
    oneshot(cut(683402, 0.25, 6.5, 2000, 14000, fi=0.05, fo=0.5), os.path.join(SFX, "out_bird_d.ogg"))


def bird_e():   # skylark: the last phrase of a long song, which ends at ~74.6 s
    oneshot(cut(387426, 69.6, 75.2, 600, 14000, fi=0.3, fo=0.5), os.path.join(SFX, "out_bird_e.ogg"))


def owl():      # female tawny owl: two kewick calls
    oneshot(cut(735744, 4.1, 7.3, 150, 8000, fi=0.05, fo=0.15), os.path.join(SFX, "out_owl.ogg"))


def gust_a():   # swells 0.4-3.7 s, gone by ~6 s
    oneshot(cut(726317, 0.4, 6.1, 60, 4500, fi=0.4, fo=0.8), os.path.join(SFX, "out_gust_a.ogg"))


def gust_b():   # swells 0.3-4.5 s, gone by ~7 s
    oneshot(cut(726316, 0.6, 6.9, 60, 4500, fi=0.4, fo=0.9), os.path.join(SFX, "out_gust_b.ogg"))


def bell_far():  # first two strikes (1.4 s and 4.3 s) and their decay, faded over the last 2.5 s; low-passed
    oneshot(cut(846302, 1.15, 9.2, 150, 4500, fi=0.01, fo=2.5), os.path.join(SFX, "out_bell_far.ogg"))


def rock_clatter():
    a = flt(mono(src(576103)), 80, 16000)
    b = flt(mono(src(576104)), 80, 16000)
    n = max(len(a), int(0.45 * SR) + len(b))
    x = np.zeros(n)
    x[:len(a)] += a
    x[int(0.45 * SR):int(0.45 * SR) + len(b)] += 0.55 * b
    e = 20 * np.log10(np.abs(x) + 1e-9)
    last = np.nonzero(e > e.max() - 50)[0][-1]
    oneshot(fade(x[:min(n, last + int(0.2 * SR))], 0.003, 0.3), os.path.join(SFX, "out_rock_clatter.ogg"))


def dog_far():   # three distant barks
    oneshot(cut(573146, 0.0, 2.6, 200, 6000, fi=0.05, fo=0.4), os.path.join(SFX, "out_dog_far.ogg"))


def sheep_far():  # a mid-level bleat; band-limited for distance (loses breath and top)
    oneshot(cut(383144, 26.2, 28.8, 180, 2800, fi=0.05, fo=0.6), os.path.join(SFX, "out_sheep_far.ogg"))


def creak_a():   # a 1.4 s wooden creak (stick-slip train) of a tree in wind
    oneshot(cut(726217, 4.8, 6.6, 150, 6000, fi=0.01, fo=0.4), os.path.join(SFX, "out_creak_a.ogg"))


def creak_b():   # an old metal windmill squeak
    oneshot(cut(611149, 3.7, 5.3, 150, 9000, fi=0.02, fo=0.4), os.path.join(SFX, "out_creak_b.ogg"))


# ---------------------------------------------------------------- review

LOOPS = ["out_wind_soft", "out_wind_moor", "out_wind_strong", "out_wind_pines", "out_wind_leaves", "out_grass_rustle",
         "out_sea_far", "out_sea_shore", "out_lake_lap", "out_stream", "out_waterfall_near", "out_waterfall_far",
         "out_rain_grass", "out_insects_night", "out_birds_dawn", "out_birds_moor", "out_gulls_far", "out_thunder_far",
         "out_air_high", "out_creak_mast"]
SHOTS = ["out_bird_a", "out_bird_b", "out_bird_c", "out_bird_d", "out_bird_e", "out_owl", "out_gust_a", "out_gust_b",
         "out_bell_far", "out_rock_clatter", "out_dog_far", "out_sheep_far", "out_creak_a", "out_creak_b"]


def source_notes():
    notes = {}
    for line in __doc__.splitlines():
        mm = re.match(r"\s+(out_\w+)\.ogg\s+(.*)", line)
        if mm:
            notes[mm.group(1)] = re.sub(r"\s{2,}", "; ", mm.group(2).strip())
    return notes


def cut_metrics(m, i):
    """At boundary i of the cyclic signal m: sample jump relative to the median step in the 100 ms around it,
    and the RMS step (dB) from the 50 ms before to the 50 ms after."""
    w = int(0.05 * SR)
    z = np.roll(m, -i)              # boundary now at the wrap
    jump = abs(z[0] - z[-1]) / (np.median(np.abs(np.diff(np.concatenate([z[-w:], z[:w]])))) + 1e-12)
    a, b = np.sqrt((z[-w:] ** 2).mean()), np.sqrt((z[:w] ** 2).mean())
    return jump, 20 * np.log10((b + 1e-12) / (a + 1e-12))


def seam(y):
    """Seam metrics at the wrap, and the 95th percentile of the same metrics at 300 random interior
    points (what an ordinary moment of this file looks like)."""
    m = y.mean(1)
    j, st = cut_metrics(m, 0)
    r = np.random.default_rng(0)
    ref = np.array([cut_metrics(m, int(i)) for i in r.integers(SR, len(m) - SR, 300)])
    return j, st, np.percentile(ref[:, 0], 95), np.percentile(np.abs(ref[:, 1]), 95)


def review():
    os.makedirs(REVIEW, exist_ok=True)
    open(os.path.join(REVIEW, ".gdignore"), "w").close()
    notes = source_notes()
    rows, total = [], 0
    for kind, names, folder in [("loop", LOOPS, AMB), ("one-shot", SHOTS, SFX)]:
        for nm in names:
            p = os.path.join(folder, nm + ".ogg")
            if not os.path.exists(p):
                rows.append(f"| {nm} | MISSING | | | | | | |")
                continue
            total += os.path.getsize(p)
            ch = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout.strip())
            y = mas.load(p, ch)
            i, tp, smax = measure(p)
            m = y.mean(1)
            h = SR // 10
            k = len(m) // h
            d = 10 * np.log10((m[:k * h].reshape(k, h) ** 2).mean(1) + 1e-20)
            q = d < -60
            run = longest = 0
            for v in q:
                run = run + 1 if v else 0
                longest = max(longest, run)
            clip = int((np.abs(y) > 0.999).sum())
            if ch == 2:
                mid, side = y[:, 0] + y[:, 1], y[:, 0] - y[:, 1]
                width = f"{10 * np.log10((side ** 2).mean() / ((mid ** 2).mean() + 1e-20) + 1e-20):.1f}"
            else:
                width = "mono"
            sm = "{:.1f}x / {:+.1f} dB (interior p95 {:.1f}x / {:.1f} dB)".format(*seam(y)) if kind == "loop" else "-"
            short = f"{smax:.1f}" if kind == "loop" else "-"
            rows.append(f"| {nm}.ogg | {notes.get(nm, '')} | {len(m) / SR:.1f} | {ch} | {i:.1f} | {short} | {tp:.1f} | "
                        f"{sm} | {width} | {longest / 10:.1f} | {clip} | {os.path.getsize(p) / 1e6:.2f} |")
            png = os.path.join(REVIEW, nm + ".png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-lavfi",
                            "aformat=channel_layouts=mono,showspectrumpic=s=1000x320:legend=1:scale=log:fscale=lin:stop=16000",
                            png], check=True)
            print(rows[-1])
    hdr = ("# Outdoor sound set: measurements\n\nMade by `assets/shared/audio/make_outdoor_sound.py review`. "
           "LUFS = integrated (EBU R128); S max = loudest 3 s short-term loudness (loops); peak = true peak dBFS; "
           "seam = sample jump across the wrap relative to the median sample step around it (1x is an ordinary "
           "step) / RMS change from the last 50 ms to the first 50 ms, followed by the 95th percentile of the same two "
           "numbers at 300 random interior points of the file (a seam inside that range is indistinguishable from "
           "any other moment); S/M = side-to-mid power, dB; silence = "
           "longest run of 100 ms windows under -60 dBFS, s; clip = samples at full scale; size MB.\n\n"
           "| file | source | length s | ch | LUFS | S max | peak | seam | S/M | silence s | clip | MB |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    with open(os.path.join(REVIEW, "measurements.md"), "w") as f:
        f.write(hdr + "\n".join(rows) + f"\n\nTotal: {total / 1e6:.1f} MB\n")
    print(f"total {total / 1e6:.1f} MB")


JOBS = {
    "wind_soft": wind_soft, "wind_moor": wind_moor, "wind_strong": wind_strong, "wind_pines": wind_pines,
    "wind_leaves": wind_leaves, "grass_rustle": grass_rustle, "sea_far": sea_far, "sea_shore": sea_shore,
    "lake_lap": lake_lap, "stream": stream, "waterfall_near": waterfall_near, "waterfall_far": waterfall_far,
    "rain_grass": rain_grass, "insects_night": insects_night, "birds_dawn": birds_dawn, "birds_moor": birds_moor,
    "gulls_far": gulls_far, "thunder_far": thunder_far, "air_high": air_high, "creak_mast": creak_mast,
    "bird_a": bird_a, "bird_b": bird_b, "bird_c": bird_c, "bird_d": bird_d, "bird_e": bird_e, "owl": owl,
    "gust_a": gust_a, "gust_b": gust_b,
    "bell_far": bell_far, "rock_clatter": rock_clatter, "dog_far": dog_far, "sheep_far": sheep_far,
    "creak_a": creak_a, "creak_b": creak_b,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(JOBS) + ["review"]
    for nm in names:
        print(nm)
        review() if nm == "review" else JOBS[nm]()
