"""valve_hum.ogg and relays.ogg for the Sun hall. uv run --with numpy --with scipy python make_sun_sound.py (needs ffmpeg)."""
import numpy as np, subprocess, pathlib
from scipy.signal import butter, sosfilt
H = pathlib.Path(__file__).parent; SR = 44100; rng = np.random.default_rng(117)
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), np.concatenate([x, x]))[len(x):]   # wraps, so it loops
def save(x, name, rms_db):
    x = x * 10 ** (rms_db / 20) / np.sqrt((x ** 2).mean()); x = np.tanh(x)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", str(H / name)], input=x.astype("f4").tobytes(), check=True)
n = SR * 20; t = np.arange(n) / SR
hum = sum(a * np.sin(2 * np.pi * f * t + p) * (1 + .15 * np.sin(2 * np.pi * k / 20 * t + p)) for f, a, k, p in
          [(50, .35, 3, 0), (100, 1, 2, 1), (100.1, .5, 1, 2), (200, .3, 5, 3), (300, .16, 4, 4), (400, .05, 7, 5), (600, .03, 3, 1)])
hum += 9 * band(rng.normal(size=n), 250, 1400) * .05 + band(rng.normal(size=n), 2500, 6000) * .05     # cooling air, a little heater hiss
save(hum, "valve_hum.ogg", -20)
n = SR * 32; x = np.zeros(n)
def click(at, g):
    m = int(.05 * SR); u = np.arange(m) / SR
    for d, k in ((0, 1), (rng.uniform(.004, .009), .45)):          # armature, then contact bounce
        s = sum(np.sin(2 * np.pi * f * rng.uniform(.93, 1.07) * u) * np.exp(-u * q) * a for f, q, a in [(620, 130, 1), (1750, 260, .7), (3900, 480, .4)])
        s += rng.normal(size=m) * np.exp(-u * 900) * .8
        i = (int((at + d) * SR) + np.arange(m)) % n; np.add.at(x, i, s * g * k)
c = .6
while c < 31:                                                     # a word is shifted in, a pause, sometimes a long carry
    k = int(rng.choice([3, 5, 8, 12, 20])); step = rng.choice([.05, .08, .12]); g = rng.uniform(.35, 1)
    for i in range(k):
        if rng.random() < .8: click(c + i * step + rng.normal() * .002, g * rng.uniform(.6, 1))
    c += k * step + rng.uniform(.4, 2.6)
save(band(x, 180, 6500), "relays.ogg", -27)
