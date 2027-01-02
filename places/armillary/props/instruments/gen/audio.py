"""Synthesise the Listening room's loops and the event list the spectrograph roll and the score are drawn from.
uv run --with numpy python gen/audio.py     (needs ffmpeg)
Whistler: a lightning stroke's energy travels a field line to the other hemisphere; low notes travel slower, so
f(t) = (D/t)^2 with t counted from the stroke. Echoes that bounce n times have D, 3D, 5D ... Everything is
added into a circular buffer, so each file loops without a seam."""
import numpy as np, json, subprocess, pathlib
H = pathlib.Path(__file__).resolve().parent.parent; A = H / "audio"; SR = 32000
rng = np.random.default_rng(7)
def noise(n, lo, hi, tilt=-.5):
    f = np.fft.rfftfreq(n, 1/SR); m = np.where(f > 0, np.maximum(f, 1)**tilt, 0) * (1/(1+(lo/np.maximum(f, 1))**6)) * (1/(1+(f/hi)**6))
    x = np.fft.irfft(m*np.exp(2j*np.pi*rng.random(len(f))), n); return x/x.std()
def add(buf, x, t):
    i = (int(t*SR)+np.arange(len(x))) % len(buf); np.add.at(buf, i, x)
def whistler(D, amp=1., fhi=7600, flo=620, ducts=3, seed=0):
    r = np.random.default_rng(seed); out = None
    for k in range(ducts):
        d = D*(1+k*.022+r.uniform(-.004, .004)); t0, t1 = d/fhi**.5, d/flo**.5
        t = np.arange(int(t0*SR), int(t1*SR))/SR; f = (d/t)**2
        ph = -2*np.pi*d*d/t; s = (t-t0)/(t1-t0)
        e = np.minimum(1, s/.08)*np.minimum(1, (1-s)/.3)*(f/2500)**-.15 * (1+.25*np.sin(2*np.pi*r.uniform(3, 7)*t+k))
        y = np.sin(ph+r.uniform(0, 6))*e*(.6**k); pad = int(t0*SR)
        y = np.concatenate([np.zeros(pad), y]); out = y if out is None else np.pad(out, (0, max(0, len(y)-len(out)))) + np.pad(y, (0, max(0, len(out)-len(y))))
    return amp*out
def sferic(amp=1., tweek=False):
    n = int(.06*SR); t = np.arange(n)/SR; x = rng.standard_normal(n)*np.exp(-t/.0018)*(1-np.exp(-t/.0002))
    if tweek:   # earth-ionosphere waveguide: rings down onto 1.7 kHz
        f = 1700/np.sqrt(1-1/(1+.35*(t+.0006)*100)**2); x = x*.6 + np.sin(2*np.pi*np.cumsum(np.minimum(f, 7000))/SR)*np.exp(-t/.016)*.7
    return amp*x
def rise(f0, f1, d, amp):
    t = np.arange(int(d*SR))/SR; s = t/d; f = f0+(f1-f0)*(.25*s+.75*s**2.2)
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*s)**.7
def save(x, name, lufs):
    x = x/np.abs(x).max()*.8; raw = (x*32767).astype("<i2").tobytes()
    i = ["ffmpeg", "-y", "-loglevel", "info", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-"]
    e = subprocess.run(i+["-af", "ebur128", "-f", "null", "-"], input=raw, capture_output=True).stderr.decode()
    g = lufs-float(e.split("I:")[-1].split("LUFS")[0])
    subprocess.run(i+["-af", f"volume={g}dB,alimiter=limit=0.9:level=0", "-c:a", "libvorbis", "-q:a", "5", str(A/name)], input=raw, capture_output=True, check=True); print(name, f"{g:+.1f} dB", len(x)/SR, "s")
# 1. whistlers, 48 s. Strokes chosen so their tails fall into a slow phrase; the score is transcribed from this list.
n = 48*SR; b = noise(n, 400, 6500)*.055 + noise(n, 40, 260, -1)*.05
ev = [(2.0, 62, 1.0), (7.6, 74, .7), (11.2, 58, .9), (16.5, 66, 1.0), (23.0, 80, .6), (27.4, 62, .95), (31.2, 70, .6), (36.5, 54, 1.0)]
for i, (t, D, a) in enumerate(ev):
    add(b, sferic(1.1), t); add(b, whistler(D, .42*a, seed=i), t)
    if i in (0, 3, 7): add(b, whistler(3*D, .17*a, 5200, 700, 2, seed=i+20), t)      # the echo, three times as slow
    if i == 7: add(b, whistler(5*D, .08*a, 4300, 900, 2, seed=40), t)
for t in rng.uniform(0, 48, 70): add(b, sferic(rng.exponential(.16), rng.random() < .4), t)
save(b, "whistlers.ogg", -23); np.save(H/"src/whistlers.npy", b.astype("f4"))
(H/"src/events.json").write_text(json.dumps([dict(t=t, D=D, amp=a) for t, D, a in ev]))
# 2. dawn chorus, 40 s
n = 40*SR; b = noise(n, 500, 5000)*.05 + noise(n, 1200, 2600, 0)*.03; t = 0
while t < 40:
    f = rng.normal(1500, 260); add(b, rise(f, f*rng.uniform(1.3, 2.1), rng.uniform(.12, .45), rng.exponential(.16)*(1+.6*np.sin(2*np.pi*t/20))), t); t += rng.exponential(.16)
save(b, "chorus.ogg", -23)
# 3. sferics and tweeks, 30 s: the ordinary crackle of the planet's weather
n = 30*SR; b = noise(n, 300, 7000)*.04 + noise(n, 40, 200, -1)*.05
for t in rng.uniform(0, 30, 260): add(b, sferic(rng.exponential(.22), rng.random() < .35), t)
save(b, "sferics.ogg", -25)
