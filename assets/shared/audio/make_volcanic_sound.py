#!/usr/bin/env python3
"""Geothermal point-source loops for the volcanic kit (2026-12-07): mono, seamless, -23 LUFS integrated,
true peak <= -1 dBFS, Vorbis q2, each a different length so neighbouring emitters never realign. Meant for
an AudioStreamPlayer3D / SoundPoint at the vent, heard to ~25-40 m (the roar to ~60 m). Freesound CC0
recordings (licence checked through the API, HQ previews cached in ~/.cache/wander-audio-src/<id>/,
FREESOUND_API_KEY from .env.local) plus numpy synthesis. Reuses the helpers of make_outdoor_sound.py
(and through it make_arctic_sound.py).

    uv run --with numpy python assets/shared/audio/make_volcanic_sound.py [names...]   (no names: all, then review)
    uv run --with numpy python assets/shared/audio/make_volcanic_sound.py review       (measure + spectrograms only)

Loops (ambience/):
  volc_steam_hiss.ogg     67 s  steam vent: broadband hiss, slow wavering, soft sputters, low rumble   synth
  volc_fumarole_roar.ogg  77 s  big fumarole: jet-like roar with hiss on top        keng-wai-chane-chick-te 441152 + synth hiss
  volc_hot_spring.ogg     71 s  hot spring pool gently bubbling, small bubbles      tammarpokk 414762 + synth small bubbles
  volc_mud_pot.ogg        59 s  mud pot: slow low blubs ~1/s over a quiet simmer    Breviceps 456806 + qubodup 783118 + synth blubs; simmer tammarpokk 414762

Synthesised parts are made over exactly the loop length (periodic noise, wrapped events), so they are
seamless by construction; recordings are crossfaded tail into head. `review` writes volc_*.png
spectrograms and volcanic_measurements.md into _review/ (which has a .gdignore).
"""
import importlib.util
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("mos", os.path.join(HERE, "make_outdoor_sound.py"))
mos = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mos)
mas = mos.mas
SR = mas.SR
AMB = mos.AMB
REVIEW = mos.REVIEW


# ---------------------------------------------------------------- synthesis helpers

def slow(n, hz, seed):
    """Periodic smooth random signal (std 1, zero mean) with content below ~hz: seamless over n samples."""
    return mas.shaped_noise(n, lambda f: 1 / np.sqrt(1 + (f / hz) ** 4), seed)


def noise(n, lo, hi, seed, slope=0.0, ref=1000.0):
    return mas.shaped_noise(n, mas.bandshape(lo, hi, slope, ref=ref), seed)


def burst(r, dur, lo, hi):
    """Short band-limited noise burst with an exponential decay (a droplet, a click, a splat)."""
    k = max(16, int(dur * SR))
    z = mos.flt(r.standard_normal(k + 256), lo, hi)[128:128 + k]
    t = np.arange(k) / SR
    return z * np.exp(-t / (dur / 4)) * np.minimum(1, t / 0.0015)


def end_fade(n, s):
    """Gain that falls smoothly to 0 over the last s seconds (no truncation click)."""
    g = np.ones(n)
    k = min(n, int(s * SR))
    g[n - k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return g


def bubble(r, f0, dur, rise, harm=0.15):
    """A bursting bubble: sine whose pitch rises as the cavity closes (f ~ 3/radius), fast attack,
    exponential decay."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + rise * (t / dur) ** 1.3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t / 0.003) * np.exp(-t / (dur / 3.5)) * end_fade(n, 0.006)
    return env * (np.sin(ph) + harm * np.sin(2 * ph + 0.7))


def blub(r, f0, dur):
    """A mud bubble: a slow swelling low tone (the membrane stretching), pitch rising as it bursts,
    a gloopy low-noise body, then a soft wet click on release and a little splat of mud falling back."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    att = r.uniform(0.02, 0.05)
    f = f0 * (1 + r.uniform(0.3, 0.9) * (t / dur) ** 1.6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (np.sin(np.pi / 2 * np.minimum(1, t / att)) ** 2 * np.exp(-np.maximum(0, t - att) / (dur / 3.0))
           * end_fade(n, 0.03))
    tone = env * (np.sin(ph) + 0.25 * np.sin(2 * ph + 1.1) + 0.08 * np.sin(3 * ph + 0.3))
    body = mos.flt(r.standard_normal(n + 512), 40, 2.2 * f0)[256:256 + n] * env * 0.35
    rel = int(min(n - 1, att * SR + r.uniform(0.25, 0.55) * (n - att * SR)))
    out = np.zeros(n + int(0.2 * SR))
    out[:n] = tone + body
    c = burst(r, r.uniform(0.004, 0.009), 700, 3500) * r.uniform(0.25, 0.5)
    out[rel:rel + len(c)] += c
    s = burst(r, r.uniform(0.03, 0.07), 250, 1400) * r.uniform(0.08, 0.18)
    j = rel + int(r.uniform(0.04, 0.12) * SR)
    out[j:j + len(s)] += s[:len(out) - j]
    return out


def poisson_times(r, length_s, rate, min_gap):
    times, t = [], r.uniform(0, 1 / rate)
    while t < length_s:
        times.append(t)
        t += max(min_gap, r.exponential(1 / rate))
    # the wrap gap (last -> first + length) must also respect min_gap
    if times and times[0] + length_s - times[-1] < min_gap:
        times.pop()
    return np.array(times)


def circ_env(x, win_s):
    """Circular moving RMS (seamless envelope of a loop)."""
    w = int(win_s * SR)
    p = np.concatenate([x[-w:], x, x[:w]]) ** 2
    c = np.cumsum(np.concatenate([[0], p]))
    e = (c[2 * w:] - c[:-2 * w]) / (2 * w)
    return np.sqrt(e[:len(x)] + 1e-20)


def rms(x):
    return np.sqrt((x ** 2).mean() + 1e-20)


# ---------------------------------------------------------------- loops

def steam_hiss():
    """Synthesised fumarole hiss: two hiss bands (1-3.5 kHz and 3-9 kHz) under independent slow wavering
    (0.2-1 Hz, about +-3 dB) and a faint faster flutter, so the timbre drifts as well as the level; a low
    roar 70-400 Hz at about -16 dB; soft sputters (a breathy chuff with a few spat droplets) every 4-11 s."""
    L = 67
    n = L * SR
    r = np.random.default_rng(601)
    lo_h = noise(n, 350, 3500, 602, slope=3.0, ref=2000)     # rising from 350 Hz: no hole above the rumble
    hi_h = noise(n, 2800, 9500, 603, slope=-1.5, ref=4000)
    wav = slow(n, 0.6, 604)
    lo_h *= 10 ** ((2.2 * wav + 1.0 * slow(n, 0.25, 605) + 0.5 * slow(n, 5.0, 606)) / 20)
    hi_h *= 10 ** ((2.2 * (0.7 * wav + 0.7 * slow(n, 0.9, 607)) + 0.6 * slow(n, 6.0, 608)) / 20)
    hiss = lo_h + 0.8 * hi_h
    rumble = noise(n, 70, 400, 609, slope=-5.0, ref=100) * 10 ** ((1.5 * slow(n, 0.3, 610)) / 20)
    x = hiss + rumble * 10 ** (-16 / 20) * rms(hiss) / rms(rumble)
    # sputters
    times = poisson_times(r, L, 1 / 7.0, 4.0)
    evs = []
    for _ in times:
        d = r.uniform(0.25, 0.7)
        k = int(d * SR)
        t = np.arange(k) / SR
        chuff = mos.flt(r.standard_normal(k), 250, 2200) * np.sin(np.pi * t / d) ** 2
        ev = chuff * r.uniform(0.6, 1.0)
        for _ in range(r.integers(3, 12)):
            dr = burst(r, r.uniform(0.004, 0.02), 900, 6000) * r.uniform(0.6, 2.2)
            i = int(r.uniform(0, max(0.01, d - 0.03)) * SR)
            ev[i:i + len(dr)] += dr[:k - i]
        evs.append(ev / rms(ev))
    sp = mas.place_events(n, evs, times)
    x = x + sp * rms(x) * 10 ** (-3 / 20)
    print(f"  {len(times)} sputters")
    mos.finish(mos.flt(x, 50, 14000), os.path.join(AMB, "volc_steam_hiss.ogg"), -23.0, q=2)


def fumarole_roar():
    """keng-wai-chane-chick-te 441152 (a geyser/fumarole field at Sol de Manana, Bolivia: dense turbulent roar
    with sputter and gurgle, steady over its 83 s) crossfaded into a 77 s loop, plus a synthesised jet hiss
    (1.5-10 kHz) that follows the roar's own 0.25 s envelope, so the two read as one vent."""
    L, xf = 77, 4
    x = mos.mono(mos.src(441152))
    seg = mos.flt(mos.window(x, 1.0, L + xf), 40, 14000)
    y = mos.loop(seg, L, xf)
    n = len(y)
    e = circ_env(mos.flt(y, 150, 3000), 0.25)
    e = (e / e.mean()) ** 0.8
    hiss = noise(n, 1500, 10000, 621, slope=-1.0, ref=3000) * e
    hiss *= 10 ** ((1.5 * slow(n, 0.5, 622)) / 20)
    # hiss about 9 dB under the roar's body (the recording alone is ~12 dB down above 2 kHz)
    mix = y + hiss * rms(y) * 10 ** (-9 / 20) / rms(hiss)
    mos.finish(mix, os.path.join(AMB, "volc_fumarole_roar.ogg"), -23.0, q=2)


def hot_spring():
    """tammarpokk 414762 (a bubbling Icelandic hot spring, ~350 s; it surges and settles over ~100 s cycles):
    the steadiest 75 s, its slow level swings halved (a 6 s circular envelope), plus a faint layer of
    synthesised small bubbles (400-1500 Hz, 15-60 ms) for the fine top the recording lacks."""
    L, xf = 71, 4
    x = mos.mono(mos.src(414762))
    start, score = mos.best_window(x, L + xf + 1, 60, 3000)
    print(f"  source 414762: window {start}-{start + L + xf} s (score {score:.2f})")
    seg = mos.flt(mos.window(x, start, L + xf), 45, 12000)
    y = mos.loop(seg, L, xf)
    n = len(y)
    e = circ_env(y, 3.0)
    y = y * (e.mean() / e) ** 0.5
    r = np.random.default_rng(631)
    times = poisson_times(r, L, 5.0, 0.03)
    evs = []
    for _ in times:
        f0 = np.exp(r.uniform(np.log(400), np.log(1500)))
        evs.append(bubble(r, f0, r.uniform(0.015, 0.06), r.uniform(0.2, 0.8)) * 10 ** (r.uniform(-12, 0) / 20))
    b = mas.place_events(n, evs, times)
    b = mos.flt(b, 300, 6000)
    mix = y + b * rms(y) * 10 ** (-14 / 20) / rms(b)
    print(f"  {len(times)} small bubbles")
    mos.finish(mix, os.path.join(AMB, "volc_hot_spring.ogg"), -23.0, q=2)


MUD_REAL = [  # (freesound id, start s, end s, high-pass Hz): single big blubs read off 50 ms band envelopes
    (456806, 1.85, 2.55, 40), (456806, 6.55, 7.30, 40),
    (783118, 0.70, 1.35, 90), (783118, 1.95, 2.40, 90), (783118, 10.85, 11.45, 90), (783118, 12.05, 12.60, 90),
]


def mud_pot():
    """Thick slow blubs at ~0.5-2 per second (Poisson, mean ~1/s, gaps >= 0.3 s): real mud-pool blubs cut
    from Breviceps 456806 (New Zealand) and qubodup 783118 (Te Puia; high-passed off its wind/handling
    rumble), resampled 0.75-1.15x for variety, mixed 1:2 with synthesised blubs (70-250 Hz, 80-250 ms, soft
    release click and splat); under them a quiet simmer: another stretch of tammarpokk 414762, low-passed."""
    L, xf = 59, 3
    n = L * SR
    r = np.random.default_rng(641)
    real = []
    srcs = {}
    for fid, a, b, hp in MUD_REAL:
        if fid not in srcs:
            srcs[fid] = mos.mono(mos.src(fid))
        m = mos.flt(mos.flt(srcs[fid], hp, 2500), 20, 2500)
        # the sources bubble continuously: cut tight around the blub's peak (20 ms envelope, 60-600 Hz) and
        # impose a blub-shaped envelope (50 ms rise, ~90 ms decay), so no patch of their background comes along
        seg = mos.flt(m, 60, 600)[int(a * SR):int(b * SR)]
        h = int(0.02 * SR)
        k = len(seg) // h
        pk = int(a * SR) + int(np.argmax((seg[:k * h].reshape(k, h) ** 2).mean(1)) * h + h // 2)
        i0, i1 = pk - int(0.05 * SR), pk + int(0.4 * SR)
        t = np.arange(i1 - i0) / SR
        env = (np.sin(np.pi / 2 * np.minimum(1, t / 0.05)) ** 2 * np.exp(-np.maximum(0, t - 0.05) / 0.09)
               * end_fade(i1 - i0, 0.05))
        real.append(m[i0:i1] * env)
    times = poisson_times(r, L, 1.0, 0.3)
    evs = []
    for _ in times:
        if r.random() < 0.33:
            e = real[r.integers(len(real))]
            rate = r.uniform(0.75, 1.15)
            e = np.interp(np.arange(0, len(e) - 1, rate), np.arange(len(e)), e)
            e = e / rms(e[:int(0.15 * SR)] if len(e) > 0.15 * SR else e) * 0.9
        else:
            f0 = np.exp(r.uniform(np.log(70), np.log(250)))
            dur = r.uniform(0.08, 0.25) * (130 / f0) ** 0.3
            e = blub(r, f0, dur)
            e = e / rms(e[:int(dur * SR)])
            if r.random() < 0.2:      # a double glug
                f2 = f0 * r.uniform(1.1, 1.4)
                e2 = blub(r, f2, dur * 0.8)
                e2 = e2 / rms(e2[:int(dur * 0.8 * SR)]) * 0.6
                off = int(r.uniform(0.08, 0.16) * SR)
                ee = np.zeros(max(len(e), off + len(e2)))
                ee[:len(e)] += e
                ee[off:off + len(e2)] += e2
                e = ee
        evs.append(e * 10 ** (r.uniform(-9, 0) / 20))
    blubs = mos.flt(mas.place_events(n, evs, times), 35, 6000)
    s = mos.mono(mos.src(414762))
    sim = mos.flt(mos.flt(mos.window(s, 280, L + xf), 50, 2200), 20, 2200)
    sim = mos.loop(sim, L, xf)
    mix = blubs + sim * rms(blubs) * 10 ** (-11 / 20) / rms(sim)
    print(f"  {len(times)} blubs ({len(times) / L:.2f}/s)")
    mos.finish(mix, os.path.join(AMB, "volc_mud_pot.ogg"), -23.0, q=2)


# ---------------------------------------------------------------- review

LOOPS = ["volc_steam_hiss", "volc_fumarole_roar", "volc_hot_spring", "volc_mud_pot"]


def review():
    os.makedirs(REVIEW, exist_ok=True)
    open(os.path.join(REVIEW, ".gdignore"), "w").close()
    notes = {}
    for line in __doc__.splitlines():
        mm = re.match(r"\s+(volc_\w+)\.ogg\s+(.*)", line)
        if mm:
            notes[mm.group(1)] = re.sub(r"\s{2,}", "; ", mm.group(2).strip())
    rows = []
    for nm in LOOPS:
        p = os.path.join(AMB, nm + ".ogg")
        if not os.path.exists(p):
            rows.append(f"| {nm} | MISSING | | | | | |")
            continue
        y = mas.load(p, 1)
        i, tp, smax = mos.measure(p)
        sm = "{:.1f}x / {:+.1f} dB (interior p95 {:.1f}x / {:.1f} dB)".format(*mos.seam(y))
        clip = int((np.abs(y) > 0.999).sum())
        rows.append(f"| {nm}.ogg | {notes.get(nm, '')} | {len(y) / SR:.1f} | {i:.1f} | {smax:.1f} | {tp:.1f} | {sm} | "
                    f"{clip} | {os.path.getsize(p) / 1e6:.2f} |")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-lavfi",
                        "aformat=channel_layouts=mono,showspectrumpic=s=1000x320:legend=1:scale=log:fscale=lin:stop=16000",
                        os.path.join(REVIEW, nm + ".png")], check=True)
        print(rows[-1])
    hdr = ("# Volcanic sound set: measurements\n\nMade by `assets/shared/audio/make_volcanic_sound.py review`. "
           "All mono. LUFS = integrated (EBU R128); S max = loudest 3 s short-term loudness; peak = true peak dBFS; "
           "seam = sample jump across the wrap relative to the median sample step around it / RMS change from the "
           "last 50 ms to the first 50 ms, then the 95th percentile of the same at 300 random interior points; "
           "clip = samples at full scale; size MB.\n\n"
           "| file | source | length s | LUFS | S max | peak | seam | clip | MB |\n"
           "|---|---|---|---|---|---|---|---|---|\n")
    with open(os.path.join(REVIEW, "volcanic_measurements.md"), "w") as f:
        f.write(hdr + "\n".join(rows) + "\n")


JOBS = {"steam_hiss": steam_hiss, "fumarole_roar": fumarole_roar, "hot_spring": hot_spring, "mud_pot": mud_pot}

if __name__ == "__main__":
    names = sys.argv[1:] or list(JOBS) + ["review"]
    for nm in names:
        print(nm)
        review() if nm == "review" else JOBS[nm]()
