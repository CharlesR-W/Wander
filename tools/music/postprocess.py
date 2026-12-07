"""Turn raw Stable Audio WAVs into quiet seamless .ogg loops, and screen them by measurement.

  uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess.py RAW_DIR [--areas a,b]

RAW_DIR holds <area>/<nn>.wav and log.jsonl (from gen_modal.py). Writes
places/arctic-station/audio/music/candidates/<area>/<nn>.ogg and candidates.json.
Intermediates go to a temp dir, never into the repo.

Per clip: trim 2 s head / 3 s tail, shift to D or A (D's fifth) if the estimate is within 3 semitones
(rubberband, pitch only), seamless loop (8 s equal-power crossfade of tail into head), 30 Hz
high-pass + 10 kHz low-pass (ffmpeg), linear gain to -30 LUFS with true peak <= -6 dBTP, Vorbis q4.

Screening scores are proxies; nobody has listened:
  pulse      max autocorrelation of onset strength at 40-200 BPM lags (beat regularity), 0-1
  onsets     attacks per minute: peaks where log-mel bands rise > 2.5 dB in ~90 ms (notes, hits)
  lra        EBU loudness range, LU (swells / build-ups)
  swing      max - min of 3 s short-term loudness, dB
  seam       spectral jump across the loop point / median jump elsewhere (1 = invisible)
  speech     share of energy in 1-4 kHz (masking risk under an audiobook)
  key        estimated tonal centre before shifting
"""
import argparse, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "places/arctic-station/audio/music"
SR = 44100
PCS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MODEL = "Stable Audio 3 medium (stabilityai/stable-audio-3-optimized, TensorRT fp16, 8-step pingpong)"


def ff(args, **kw):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True, **kw)


def ebur(path):
    r = ff(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr[r.stderr.rfind("Summary:"):]
    g = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", s).group(1).replace("-inf", "-120"))
    return {"lufs": g("I"), "lra": g("LRA"), "tp": g("Peak")}


def tonal_centre(y):
    mono = librosa.to_mono(y.T) if y.ndim == 2 else y
    ch = librosa.feature.chroma_cqt(y=mono[: SR * 40], sr=SR, hop_length=4096).mean(axis=1)
    pc = int(np.argmax(ch))
    return pc, float(ch[pc] / ch.sum())


def make_loop(y, xf):
    n = len(y)
    t = np.linspace(0, np.pi / 2, xf)[:, None]
    body = y[xf:].copy()
    body[-xf:] = y[n - xf:] * np.cos(t) + y[:xf] * np.sin(t)
    return body


def screen(y, loop_len):
    mono = y.mean(axis=1)
    hop = 512
    env = librosa.onset.onset_strength(y=mono, sr=SR, hop_length=hop)
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    ac /= ac[0] + 1e-9
    fps = SR / hop
    lo, hi = int(fps * 60 / 200), int(fps * 60 / 40)
    pulse = float(ac[lo:hi].max())
    # attacks in absolute terms: mean positive rise of log-mel bands over ~90 ms, peaks above 2.5 dB
    M = librosa.power_to_db(librosa.feature.melspectrogram(y=mono, sr=SR, n_fft=4096, hop_length=2048, n_mels=64), top_db=None)
    rise = np.maximum(M[:, 2:] - M[:, :-2], 0).mean(axis=0)
    pk = (rise[1:-1] > 2.5) & (rise[1:-1] >= rise[:-2]) & (rise[1:-1] > rise[2:])
    onsets = pk.sum() / (len(mono) / SR / 60)
    S = np.abs(librosa.stft(mono, n_fft=4096, hop_length=2048)) ** 2
    f = librosa.fft_frequencies(sr=SR, n_fft=4096)
    speech = float(S[(f >= 1000) & (f <= 4000)].sum() / S.sum())
    # seam: compare the loop played twice; spectral jump at the join vs elsewhere
    two = np.concatenate([y, y]).mean(axis=1)
    L = np.log(np.abs(librosa.stft(two, n_fft=2048, hop_length=1024)) + 1e-6)
    d = np.sqrt(((L[:, 1:] - L[:, :-1]) ** 2).mean(axis=0))
    j = loop_len // 1024
    seam = float(d[j - 2: j + 2].max() / np.median(d))
    return pulse, onsets, speech, seam


def shortterm_swing(path):
    r = ff(["-v", "verbose", "-i", str(path), "-af", "ebur128=framelog=verbose", "-f", "null", "-"])
    st = [float(m) for m in re.findall(r"S:\s*(-?[\d.]+)", r.stderr)]
    st = [s for s in st[30:] if s > -70]
    return float(max(st) - min(st)) if st else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("--areas", default="")
    a = ap.parse_args()
    raw = Path(a.raw)
    log = {(j["area"], j["nn"]): j for j in map(json.loads, (raw / "log.jsonl").read_text().splitlines())}
    sys.path.insert(0, str(Path(__file__).parent))
    import prompts
    cj = OUT / "candidates.json"
    prev = json.loads(cj.read_text()) if cj.exists() else {"candidates": []}
    keep = [c for c in prev["candidates"] if a.areas and c["area"] not in a.areas.split(",")]
    tmp = Path(tempfile.mkdtemp(prefix="wander-music-"))
    recs = []
    for j in prompts.jobs():
        if a.areas and j["area"] not in a.areas.split(","):
            continue
        src = raw / j["area"] / f"{j['nn']}.wav"
        y, sr = sf.read(src, always_2d=True)
        assert sr == SR, sr
        y = y[2 * SR: len(y) - 3 * SR]
        pc, conf = tonal_centre(y)
        # D and A (its fifth) are both at home; otherwise move to whichever is nearer
        need = 0 if pc in (2, 9) else min(((2 - pc + 6) % 12 - 6, (9 - pc + 6) % 12 - 6), key=abs)
        shift = need
        stage = tmp / f"{j['area']}-{j['nn']}"
        sf.write(f"{stage}-a.wav", y, SR, subtype="FLOAT")
        if shift and abs(shift) <= 3:
            ff(["-i", f"{stage}-a.wav", "-af", f"rubberband=pitch={2 ** (shift / 12):.6f}:pitchq=quality", "-c:a", "pcm_f32le", f"{stage}-b.wav"])
            y, _ = sf.read(f"{stage}-b.wav", always_2d=True)
        else:
            shift = 0  # too far to shift cleanly: leave it, flagged "key" below
        # filters before looping so the join is filtered identically on both sides
        y = sosfilt(butter(4, 30, "hp", fs=SR, output="sos"), y, axis=0)
        y = sosfilt(butter(2, 10000, "lp", fs=SR, output="sos"), y, axis=0)
        y = make_loop(y, 8 * SR)
        sf.write(f"{stage}-c.wav", y, SR, subtype="FLOAT")
        m = ebur(f"{stage}-c.wav")
        gain = -30 - m["lufs"]
        gain = min(gain, -6.5 - m["tp"])
        y = y * 10 ** (gain / 20)
        sf.write(f"{stage}-d.wav", y, SR, subtype="FLOAT")
        dst = OUT / "candidates" / j["area"] / f"{j['nn']}.ogg"
        dst.parent.mkdir(parents=True, exist_ok=True)
        ff(["-i", f"{stage}-d.wav", "-c:a", "libvorbis", "-q:a", "4", str(dst)])
        fm = ebur(dst)
        pulse, onsets, speech, seam = screen(y, len(y))
        swing = shortterm_swing(f"{stage}-d.wav")
        rec = {"area": j["area"], "file": f"candidates/{j['area']}/{j['nn']}.ogg", "prompt": j["prompt"],
               "negative_prompt": j["negative"], "cfg": j["cfg"], "seed": j["seed"], "model": MODEL,
               "generated_seconds": j["seconds"], "duration": round(len(y) / SR, 1),
               "lufs": fm["lufs"], "true_peak_db": fm["tp"], "lra": fm["lra"],
               "key_estimate": PCS[pc], "key_confidence": round(conf, 3), "shift_semitones": shift,
               "pulse": round(pulse, 3), "onsets_per_min": round(onsets, 1), "swing_db": round(swing, 1),
               "seam": round(seam, 2), "speech_band": round(speech, 3)}
        flags = []
        if pulse > 0.35: flags.append("beat")
        if onsets > 12: flags.append("busy")
        if fm["lra"] > 8 or swing > 12: flags.append("swells")
        if seam > 2.5: flags.append("seam")
        if speech > 0.12: flags.append("speech-band")
        if abs(need) > 3: flags.append("key")
        rec["flags"] = flags
        rec["score"] = round(pulse * 2 + onsets / 12 + fm["lra"] / 8 + swing / 12 + max(seam - 1, 0) / 1.5 + speech / 0.12, 3)
        print(f"{j['area']:12} {j['nn']} key {PCS[pc]:2}{shift:+d} pulse {pulse:.2f} ons {onsets:5.1f} lra {fm['lra']:4.1f} "
              f"swing {swing:4.1f} seam {seam:4.2f} sp {speech:.3f} tp {fm['tp']:5.1f} lufs {fm['lufs']:5.1f} {','.join(flags)}", flush=True)
        recs.append(rec)
    allc = keep + recs
    short = {}
    for area in prompts.AREAS:
        cs = sorted([c for c in allc if c["area"] == area], key=lambda c: (len(c["flags"]), c["score"]))
        short[area] = [c["file"] for c in cs[:3]]
        for c in cs:
            c["shortlisted"] = c["file"] in short[area]
    json.dump({"tonal_centre": "D", "note": "Screening scores are measurement proxies; nobody has listened.",
               "areas": {k: v["tone"] for k, v in prompts.AREAS.items()}, "shortlist": short,
               "candidates": allc}, cj.open("w"), indent=1)
    print("wrote", cj)


if __name__ == "__main__":
    main()
