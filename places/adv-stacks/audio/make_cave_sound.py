# adv-stacks: the keepers' cave loop: the sea outside, muffled through rock, and sparse drips with a
# short cave echo. 48 s, seamless (drips wrap round; the sea bed is crossfaded tail into head).
import numpy as np, subprocess, wave, sys
SR = 44100; T = 48.0; N = int(SR * T)
src = '/home/crw/Programming/Wander/assets/shared/audio/ambience/out_sea_shore.ogg'
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-af', 'lowpass=f=320,lowpass=f=320',
                      '-f', 'f32le', '-'], capture_output=True, check=True).stdout
sea = np.frombuffer(raw, np.float32).astype(np.float64)
X = int(SR * 3.0)
need = N + X
sea = np.tile(sea, int(np.ceil(need / len(sea))) + 1)[:need]
fade = np.linspace(0, 1, X)
bed = sea[:N].copy()
bed[:X] = sea[:X] * fade + sea[N:N + X] * (1 - fade)
bed /= np.sqrt(np.mean(bed ** 2)) + 1e-9
rng = np.random.default_rng(3)
drips = np.zeros(N)
t = 0.4
while t < T:
    n = int(0.09 * SR); tt = np.arange(n) / SR
    f0 = rng.uniform(900, 2200)
    f = f0 * (1 + 0.9 * np.exp(-tt * 60))
    ph = 2 * np.pi * np.cumsum(f) / SR
    d = np.sin(ph) * np.exp(-tt * rng.uniform(35, 60)) * rng.uniform(0.3, 1.0)
    i = int(t * SR)
    idx = (i + np.arange(n)) % N
    drips[idx] += d
    t += rng.exponential(1.8) + 0.35
# cave echo: a few taps, wrapped
echo = drips.copy()
for dl, g in [(0.043, 0.5), (0.071, 0.4), (0.113, 0.3), (0.167, 0.22), (0.241, 0.15), (0.33, 0.1)]:
    echo += np.roll(drips, int(dl * SR)) * g
echo /= np.max(np.abs(echo)) + 1e-9
mix = bed * 0.22 + echo * 0.35
mix /= np.max(np.abs(mix)) / 0.8
pcm = (mix * 32767).astype(np.int16)
with wave.open('/home/crw/.cache/wander-scratch/adv-stacks/approach/cave.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
