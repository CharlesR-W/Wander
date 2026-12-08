#!/usr/bin/env python3
"""Event sounds (2026-12-07): the world answering the player (stones rising out of a lake, a pool draining,
a stone door grinding open, lanterns lighting one by one, a beacon fire igniting, a bell answered by
distant bells, a flock startled into the air). Freesound CC0 recordings (licence checked through the API,
HQ Ogg previews cached in ~/.cache/wander-audio-src/<id>/, FREESOUND_API_KEY from .env.local) plus a
synthesised thump. Reuses the helpers of make_outdoor_sound.py (and through it make_arctic_sound.py).

    uv run --with numpy python assets/shared/audio/make_event_sound.py [names...]   (no names: all, then review)
    uv run --with numpy python assets/shared/audio/make_event_sound.py review       (measure + spectrograms only)

One-shots (sfx/, mono, peak -3 dBFS, Vorbis q2):
  ev_stone_grind.ogg    7.8 s  heavy stone slab dragged over stone, soft ends  PostProdDog 578490 + Rooms_Boxes 424169
  ev_stone_rise.ogg     2.6 s  stone surging up out of water: splash, grind, thump  qubodup 442773 + PostProdDog 578491 + synth
  ev_rumble.ogg         6.0 s  deep earth rumble, swelling and fading          CHallSmith 870683 + Reitanna 217657
  ev_water_drain.ogg   12.0 s  a pool draining: whirl, gurgles, last slurp; long fade  bOmbhead 20837 + BonnyOrbit 442475
  ev_fire_ignite.ogg    3.2 s  fire catching: whump into crackle               hnhnh 244926 + schulmancreative 414298
  ev_bell_strike.ogg   11.0 s  large church bell struck close (hum ~124 Hz), long decay  Kalomina 611469
  ev_bell_mid.ogg       8.0 s  a different, deeper bell at ~1 km: soft, low-passed, outdoor tail  daytripper 73678
  ev_wings.ogg          4.0 s  pigeon flock taking off together, no calls      TRP 616623
  ev_lantern.ogg        0.9 s  small flame catching, a soft fwump              kyles 637533
  ev_splash.ogg         1.5 s  heavy body breaking the surface, slowed a little  qubodup 442773
  ev_chime.ogg          5.0 s  soft-mallet singing bowl, pitched down to ~210 Hz  steffcaffrey 449951

Loop (ambience/, MONO, -23 LUFS integrated, crossfaded tail into head, Vorbis q2):
  ev_fire_loop.ogg     40 s    crackling fire / brazier, steady (steadiest 44 s of the take)  schulmancreative 414298

Reused rather than made: sfx/out_bell_far.ogg (more distant bells), sfx/out_rock_clatter.ogg (small stones).

`review` writes a spectrogram per file and ev_measurements.md into _review/ (which has a .gdignore).
"""
import importlib.util
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mos", os.path.join(HERE, "make_outdoor_sound.py"))
mos = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mos)
mas = mos.mas
SR = mos.SR
AMB, SFX, REVIEW = mos.AMB, mos.SFX, mos.REVIEW
flt, fade, mono, src, oneshot, cut = mos.flt, mos.fade, mos.mono, mos.src, mos.oneshot, mos.cut


# ---------------------------------------------------------------- helpers

def seg(fid, start, end, lo=20, hi=20000):
    """Mono slice [start, end) s of a source, band-limited (24 dB/oct when hi is low)."""
    m = flt(mono(src(fid)), lo, hi)
    if hi < 12000:
        m = flt(m, 20, hi)
    return m[int(start * SR):int(end * SR)]


def speed(x, rate):
    """Varispeed: rate < 1 is slower and lower (a bigger body)."""
    return np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)


def rms(x):
    return np.sqrt((x ** 2).mean()) + 1e-12


def swell(n, up_s, down_s):
    """Envelope: sin^2 rise over up_s, hold, cos^2 fall over the last down_s."""
    e = np.ones(n)
    a, b = int(up_s * SR), int(down_s * SR)
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[n - b:] = np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return e


def mix(n, *parts):
    """parts: (signal, start_s, gain)."""
    out = np.zeros(n)
    for x, t, g in parts:
        i = int(t * SR)
        L = min(len(x), n - i)
        out[i:i + L] += g * x[:L]
    return out


def thump(length_s=0.9, f0=62.0, f1=38.0, seed=5):
    """A low body thump: a falling sine (f0 -> f1) with a fast decay over a short low-passed noise burst."""
    n = int(length_s * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.12)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    nz = flt(np.random.default_rng(seed).standard_normal(n), 30, 260) * np.exp(-t / 0.05)
    x = s + 0.6 * nz * rms(s) / rms(nz)
    x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return x


def outdoor_tail(x, t60=2.2, wet_db=-9.0, seed=7):
    """A soft, diffuse late tail (decaying low-passed noise impulse) for something heard across open land."""
    n = int(t60 * SR)
    t = np.arange(n) / SR
    ir = flt(np.random.default_rng(seed).standard_normal(n), 80, 1500) * 10 ** (-3 * t / t60)
    ir[:int(0.04 * SR)] = 0                   # pre-delay: the direct sound arrives first
    wet = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n), len(x) + n)
    y = np.concatenate([x, np.zeros(n)])
    return y + wet * rms(x) / rms(wet) * 10 ** (wet_db / 20)


# ---------------------------------------------------------------- one-shots
# Times were read off a 20-500 ms band envelope of each source (onset to the end of the decay).

def stone_grind():
    """578490 (a heavy stone lid dragged open; steady from 1.4 s to 12.4 s, energy at 200-700 Hz) is the body;
    424169 (a slab pushed around on a sandy tiled floor), slowed to 0.8x and high-passed, adds grit 9 dB under it."""
    g = seg(578490, 1.0, 8.8, 35, 10000)
    grit = speed(seg(424169, 20.0, 26.3, 250, 9000), 0.8)[:len(g)]
    x = g + grit * rms(g) / rms(grit) * 10 ** (-9 / 20)
    oneshot(x * swell(len(x), 0.6, 2.0), os.path.join(SFX, "ev_stone_grind.ogg"))


def stone_rise():
    """A low thump and a big splash at the start (442773, slowed 0.85x), under a short swelling grind (578491)."""
    n = int(2.6 * SR)
    sp = speed(seg(442773, 0.0, 1.6, 60, 9000), 0.85)
    sp = fade(sp, 0.005, 0.5)
    gr = seg(578491, 4.0, 6.4, 35, 8000)
    gr = gr * swell(len(gr), 0.25, 1.2)
    th = thump()
    x = mix(n, (th, 0.0, 1.0 / rms(th)), (sp, 0.04, 1.1 / rms(sp)), (gr, 0.1, 0.8 / rms(gr)))
    oneshot(fade(x, 0.003, 0.5), os.path.join(SFX, "ev_stone_rise.ogg"))


def rumble():
    """870683 (slow organic sub rumble, all under 1 kHz) for weight, with 217657 (objects rumbled and slowed:
    some low-mid texture, so it still reads on small speakers) 4 dB under it; swells in over 2 s, out over 2.5 s."""
    a = seg(870683, 20.0, 26.0, 25, 400)
    b = seg(217657, 10.0, 16.0, 30, 1400)
    x = a / rms(a) + b / rms(b) * 10 ** (-4 / 20)
    oneshot(x * swell(len(x), 2.0, 2.5), os.path.join(SFX, "ev_rumble.ogg"))


def water_drain():
    """The last stretch of a bathtub whirlpool going down (20837: whirl, gurgles, a final slurp at 101.5 s),
    slowed to 0.85x for a bigger body of water, over a rush (the waterfall_near source 442475, low-passed)
    that dies away over the first 8 s; the whole faded out from 6.5 s."""
    g = speed(seg(20837, 95.0, 105.2, 40, 9000), 0.85)
    n = len(g)
    r = seg(442475, 10.0, 10.0 + n / SR, 40, 2500)
    t = np.arange(n) / SR
    r = r * 10 ** (-24 * np.clip(t / 8.0, 0, 1) / 20)
    x = g / rms(g[:2 * SR]) + 0.8 * r / rms(r[:2 * SR])
    e = swell(n, 0.25, n / SR - 6.5)
    oneshot(x * e, os.path.join(SFX, "ev_water_drain.ogg"))


def fire_ignite():
    """244926 (diesel thrown on a fire: a deep whump, 0.25-3.4 s), high-passed so it isn't all sub, into the
    crackle of the fire loop's own source (414298) rising from 0.5 s."""
    n = int(3.2 * SR)
    w = seg(244926, 0.2, 3.6, 70, 12000)     # the first 0.2 s is a sub-only bump before the whump
    w = flt(w, 70, 20000)
    c = seg(414298, 12.0, 15.2, 60, 16000)
    c = c * swell(len(c), 1.0, 0.1)
    x = mix(n, (w, 0.0, 1.0 / rms(w)), (c, 0.5, 0.45 / rms(c)))
    oneshot(fade(x, 0.01, 0.9), os.path.join(SFX, "ev_fire_ignite.ogg"))


def bell_strike():
    """The 12th and last strike of a church bell tolling noon, recorded close (611469): onset at 50.32 s,
    hum ~124 Hz, nominal ~747 Hz, decays ~28 dB in 11 s. The 11 s before it ring under it a little."""
    oneshot(cut(611469, 50.28, 61.28, 50, 16000, fi=0.03, fo=3.0), os.path.join(SFX, "ev_bell_strike.ogg"))


def bell_mid():
    """A different, deeper bell (73678, 'very large bell', strike at 0 s, 7.9 s of decay), as if ~1 km away:
    band-limited 90 Hz-1.8 kHz (which also drops the take's 37 Hz sub tone, the slowest part of its decay),
    attack softened, a diffuse outdoor tail added; the audible partials (main one 432 Hz) are gone by ~7 s."""
    m = seg(73678, 0.0, 7.9, 90, 1800)
    m = fade(m, 0.04, 0.8)
    y = outdoor_tail(m, t60=3.0, wet_db=-4.0)[:int(8.0 * SR)]
    oneshot(fade(y, 0.04, 1.5), os.path.join(SFX, "ev_bell_mid.ogg"))


def wings():
    """A flock of pigeons flies away (616623): first flaps at 1.1 s, the burst peaks 1.5-2 s and thins out
    by 6 s. High-passed at 300 Hz to drop the city rumble under it."""
    oneshot(cut(616623, 0.95, 4.95, 300, 14000, fi=0.05, fo=1.3), os.path.join(SFX, "ev_wings.ogg"))


def lantern():
    """A barbecue flame burst (637533): a soft fwump peaking at 0.1 s, gone by 0.7 s; the top rolled off."""
    oneshot(cut(637533, 0.0, 0.85, 80, 6000, fi=0.01, fo=0.3), os.path.join(SFX, "ev_lantern.ogg"))


def splash():
    """qubodup's big splash (442773; body 0-1 s, water falling back 1.3-1.6 s), slowed to 0.92x."""
    x = speed(seg(442773, 0.0, 1.4, 50, 14000), 0.92)
    oneshot(fade(x, 0.004, 0.35), os.path.join(SFX, "ev_splash.ogg"))


def chime():
    """A singing bowl struck with a soft mallet (449951: partials 265/582/1008 Hz), slowed to 0.8x
    (212/466/807 Hz): a low, soft resonant tone."""
    x = speed(seg(449951, 0.0, 4.0, 60, 12000), 0.8)
    oneshot(fade(x, 0.004, 1.4), os.path.join(SFX, "ev_chime.ogg"))


def fire_loop():
    # the steadiest 44 s of a loopable fireplace recording (std 1.3 dB over 1 s windows; the campfire
    # takes 729396/729395 and 350757 swing 15-25 dB between quiet stretches and bursts)
    mos.bed("ev_fire_loop.ogg", 414298, 40, 4, lo=50, out_mono=True, start=5)


# ---------------------------------------------------------------- review

LOOPS = ["ev_fire_loop"]
SHOTS = ["ev_stone_grind", "ev_stone_rise", "ev_rumble", "ev_water_drain", "ev_fire_ignite", "ev_bell_strike",
         "ev_bell_mid", "ev_wings", "ev_lantern", "ev_splash", "ev_chime"]


def source_notes():
    notes = {}
    for line in __doc__.splitlines():
        mm = re.match(r"\s+(ev_\w+)\.ogg\s+(.*)", line)
        if mm:
            notes[mm.group(1)] = re.sub(r"\s{2,}", "; ", mm.group(2).strip())
    return notes


def review():
    """Length, LUFS, true peak, onset (first 10 ms window within 20 dB of the loudest), the loudest moment,
    first/last 50 ms level, longest run under -60 dBFS, clipping; spectrogram per file."""
    os.makedirs(REVIEW, exist_ok=True)
    open(os.path.join(REVIEW, ".gdignore"), "w").close()
    notes = source_notes()
    rows, total = [], 0
    for kind, names, folder in [("loop", LOOPS, AMB), ("one-shot", SHOTS, SFX)]:
        for nm in names:
            p = os.path.join(folder, nm + ".ogg")
            if not os.path.exists(p):
                rows.append(f"| {nm} | MISSING | | | | | | | | | | |")
                continue
            total += os.path.getsize(p)
            ch = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels", "-of", "csv=p=0", p],
                                    capture_output=True, text=True).stdout.strip())
            y = mas.load(p, ch)
            m = y.mean(1)
            i, tp, _ = mos.measure(p)
            d10 = mos.db_env(m, SR // 100)
            onset = int(np.argmax(d10 > d10.max() - 20)) / 100
            loudest = int(np.argmax(d10)) / 100
            head = 10 * np.log10((m[:SR // 20] ** 2).mean() + 1e-20)
            tail = 10 * np.log10((m[-SR // 20:] ** 2).mean() + 1e-20)
            q = mos.db_env(m, SR // 10) < -60
            run = longest = 0
            for v in q:
                run = run + 1 if v else 0
                longest = max(longest, run)
            clip = int((np.abs(y) > 0.999).sum())
            sm = "{:.1f}x / {:+.1f} dB (interior p95 {:.1f}x / {:.1f} dB)".format(*mos.seam(y)) if kind == "loop" else "-"
            rows.append(f"| {nm}.ogg | {notes.get(nm, '')} | {len(m) / SR:.2f} | {ch} | {i:.1f} | {tp:.1f} | "
                        f"{onset:.2f} | {loudest:.2f} | {head:.0f} / {tail:.0f} | {sm} | {longest / 10:.1f} | {clip} |")
            png = os.path.join(REVIEW, nm + ".png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-lavfi",
                            "aformat=channel_layouts=mono,showspectrumpic=s=1000x320:legend=1:scale=log:fscale=lin:stop=16000",
                            png], check=True)
            print(rows[-1])
    hdr = ("# Event sound set: measurements\n\nMade by `assets/shared/audio/make_event_sound.py review`. "
           "LUFS = integrated (EBU R128); peak = true peak dBFS; onset = first 10 ms window within 20 dB of the "
           "loudest one, s; loudest = time of the loudest 10 ms window, s; head / tail = level of the first and last "
           "50 ms, dBFS; seam (loops) = sample jump across the wrap relative to the median sample step around it / "
           "RMS change across it, then the 95th percentile of the same at 300 interior points; silence = longest run "
           "of 100 ms windows under -60 dBFS, s; clip = samples at full scale.\n\n"
           "| file | source | length s | ch | LUFS | peak | onset | loudest | head / tail | seam | silence s | clip |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    with open(os.path.join(REVIEW, "ev_measurements.md"), "w") as f:
        f.write(hdr + "\n".join(rows) + f"\n\nTotal: {total / 1e6:.2f} MB\n")
    print(f"total {total / 1e6:.2f} MB")


JOBS = {
    "stone_grind": stone_grind, "stone_rise": stone_rise, "rumble": rumble, "water_drain": water_drain,
    "fire_ignite": fire_ignite, "fire_loop": fire_loop, "bell_strike": bell_strike, "bell_mid": bell_mid,
    "wings": wings, "lantern": lantern, "splash": splash, "chime": chime,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(JOBS) + ["review"]
    for nm in names:
        print(nm)
        review() if nm == "review" else JOBS[nm]()
