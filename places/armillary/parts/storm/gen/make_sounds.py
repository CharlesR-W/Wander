#!/usr/bin/env python3
"""The storm's sound: loops mixed from the kit's CC0 loops plus synthesized rain and hull rumble, and
synthesized thunder. Writes ../audio/*.ogg.   uv run --with numpy --with scipy python gen/make_sounds.py"""
import os, subprocess, concurrent.futures as cf
import numpy as np
from scipy import signal
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/../audio/"; AMB = H + "/../../../../../assets/shared/audio/ambience/"
SR = 44100; L = 48 * SR; r = np.random.default_rng(3)
def load(n):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", AMB + n + ".ogg", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).reshape(-1, 2).T.astype(float); return x / np.sqrt((x**2).mean())
def loop(x, n=L):
    """Exactly n samples that loop: the source is tiled with equal-power crossfades, wrapping at the end."""
    f = min(3 * SR, x.shape[1] // 4); step = x.shape[1] - f; k = max(1, round(n / step)); out = np.zeros((2, n)); hop = n / k
    m = min(x.shape[1], int(hop) + f); w = np.ones(m); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.minimum(w[-f:], np.cos(np.linspace(0, np.pi / 2, f)))
    for i in range(k): at = (int(i * hop) + np.arange(m)) % n; out[:, at] += x[:, :m] * w
    return out
def noise(shape, n=L):           # periodic noise with spectrum shape(f)
    f = np.fft.rfftfreq(n, 1 / SR); a = shape(np.maximum(f, 1)); out = np.stack([np.fft.irfft(a * np.exp(2j * np.pi * r.random(f.size)), n) for _ in range(2)])
    return out / out.std()
def band(x, lo, hi):             # circular filter, keeps the loop seamless
    f = np.fft.rfftfreq(x.shape[1], 1 / SR); g = 1 / (1 + (lo / np.maximum(f, .1))**4) / (1 + (f / hi)**4); return np.fft.irfft(np.fft.rfft(x) * np.sqrt(g), x.shape[1])
def slow(lo, hi, per):           # periodic gust curve
    t = np.arange(L) / L * 2 * np.pi; s = sum(np.sin(k * t + r.random() * 6.3) / k**.5 for k in per); s = (s - s.min()) / np.ptp(s); return lo + (hi - lo) * s
def drops(rate, n=L, f0=(900, 4200), dec=.006):   # separate drops on a pane
    out = np.zeros((2, n)); m = int(.03 * SR); t = np.arange(m) / SR
    for at in r.integers(0, n, int(rate * n / SR)):
        s = np.sin(2 * np.pi * r.uniform(*f0) * t) * np.exp(-t / (dec * r.uniform(.4, 1.6))) * r.pareto(2.5)
        p = r.random(); i = (at + np.arange(m)) % n; out[0, i] += s * (1 - p); out[1, i] += s * p
    return out / out.std()
def write(name, x, lufs=None, peak=None):
    x = x / np.abs(x).max() * (peak or .5)
    if lufs is not None:         # gain and soft peaks here: ffmpeg's alimiter delays by 5 ms and breaks the loop
        x = x * 10 ** ((lufs - measure(x)) / 20); k = .6; o = np.abs(x) > k; x[o] = np.sign(x[o]) * (k + .3 * np.tanh((np.abs(x[o]) - k) / .3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", OUT + name + ".ogg"], input=x.T.astype(np.float32).tobytes(), check=True); print(name, round(x.shape[1] / SR, 1))
def measure(x):
    e = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.T.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(e.rsplit("I:", 1)[1].split()[0])
strong, howl, hail, muff, rumb, rain = (loop(load(n)) for n in ("out_wind_strong", "arctic_blizzard_howl", "arctic_hail_on_glass", "arctic_wind_muffled", "ride_rumble_loop", "env_rain"))
roar = noise(lambda f: f**-.9 / (1 + (35 / f)**4)); hiss = noise(lambda f: f**-.1 / (1 + (1500 / f)**4) / (1 + (f / 9000)**2)); hull = noise(lambda f: f**-1.6 / (1 + (28 / f)**6) / (1 + (f / 160)**2))
g = slow(.45, 1, (2, 3, 5, 9)); g2 = slow(.25, 1, (3, 4, 7, 13))
write("storm_outside", g * roar * .9 + strong * .8 * g2 + howl * .55 * g + hiss * .4 * g2 + rain * .25, -20)
write("inside_windward", band(roar, 30, 420) * .8 * g + hull * .7 + band(strong + howl * .7, 60, 900) * .5 * g2 + hail * .5 * g2 + drops(420) * .55 * g + band(hiss, 800, 5000) * .22 * g2, -22)
write("inside_lee", band(muff, 30, 500) * .7 * g2 + hull * .8 + band(howl, 120, 600) * .22 * g + drops(24, dec=.009) * .07, -28)
write("inside_core", hull * 1.0 + band(rumb, 25, 180) * .5 + band(roar, 25, 120) * .5 * g, -32)
def thunder(sec, crack, body, lp, claps, peak, seed):
    q = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; x = np.zeros((2, n))
    def nz(beta, lo, hi):
        f = np.fft.rfftfreq(n, 1 / SR); a = np.maximum(f, 8)**-beta / (1 + (lo / np.maximum(f, 1))**4) / (1 + (f / hi)**2)
        y = np.stack([np.fft.irfft(a * np.exp(2j * np.pi * q.random(f.size)), n) for _ in range(2)]); return y / y.std()
    low, mid, hi = nz(1.3, 22, lp), nz(.7, 60, lp * 4), nz(.1, 500, 11000)
    for i in range(claps):       # each stretch of the channel arrives on its own
        at = 0 if i == 0 and crack else q.uniform(0, sec * .45) ** 1.05; a = q.uniform(.4, 1) * (1 if i == 0 else np.exp(-at / (sec * .3)))
        u = np.maximum(t - at, 0); rise = 1 - np.exp(-u / (.004 if crack else .25)); pan = q.uniform(.6, 1.4)
        e = rise * a * np.stack([np.full(n, pan), np.full(n, 2 - pan)])
        x += e * (low * np.exp(-u / (sec * .17)) + mid * body * np.exp(-u / (sec * .07)))
        if crack: x += e * hi * crack * np.exp(-u / .05) * (1 + 2 * (q.random(n) > .9985))
    x = np.tanh(x * 1.1 / np.abs(x).max() * 2.2); end = int(sec * SR * .25); x[:, -end:] *= np.cos(np.linspace(0, np.pi / 2, end))**2
    write_queue.append((name_of[seed], x, peak))
write_queue = []; name_of = {1: "thunder_ship", 2: "thunder_near_1", 3: "thunder_near_2", 4: "thunder_far_1", 5: "thunder_far_2", 6: "thunder_far_3"}
thunder(9, 1.6, 1.0, 130, 9, .8, 1); thunder(12, .7, .8, 110, 12, .85, 2); thunder(13, .45, .9, 90, 14, .85, 3)
thunder(15, 0, .25, 80, 9, .6, 4); thunder(18, 0, .2, 65, 12, .6, 5); thunder(13, 0, .3, 90, 7, .6, 6)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: write(j[0], j[1], peak=j[2]), write_queue))
