"""Round 2 (2026-12-08): turn raw generated music into audible, seamless .ogg loops, and screen them.

  uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess2.py RAW_DIR [RAW_DIR ...] [--areas a,b]

Each RAW_DIR holds <area>/<nn>.wav (or .mp3/.flac) and log.jsonl, one JSON record per clip with at
least area, nn, prompt, engine (gen_modal.py --round2 and gen_lyria.py write these). Writes
places/arctic-station/audio/music/candidates2/<area>/<nn>.ogg and candidates2.json. Intermediates go
to a temp dir, never into the repo.

What changed from postprocess.py, and why: the user found round 1 inaudible on laptop speakers
(-30 LUFS, energy in the low bass). Here every clip is levelled to -18 LUFS integrated, true peak
<= -1.5 dBTP (a gentle limiter catches piano peaks), and if less than 40% of its energy is above
200 Hz a 2nd-order high-pass at 120 Hz is applied (60 Hz otherwise). The loop point is no longer
"the end": the cut is placed where the last few seconds best match the opening (chroma + level),
then crossfaded over 5 s, so melodic material joins in the same harmony. Lyria clips (engine "lyria")
are songs with a build and an ending, so they are first cut to their longest steady stretch
(`steady_section`: 3 s loudness within 4 dB of the median, minus the last 4 s; recorded as `trim_s`).

Screening proxies (nobody has listened):
  pulse     beat regularity of the onset envelope at 40-200 BPM, 0-1 (flag > 0.45)
  perc      share of energy in the percussive part of an HPSS split (flag > 0.25: drums?)
  vocal     share of 300-3000 Hz envelope modulation at 3-7 Hz, the syllable rate (flag > 0.45)
  hf200     share of energy above 200 Hz after filtering (flag < 0.35: inaudible on laptops)
  gaps      seconds with short-term loudness 25 LU under the mean (flag > 6 s)
  flat      mean spectral flatness, noise-likeness (flag > 0.25)
  clip      raw clipped samples (flag > 50)
  swing     max - min 3 s loudness (flag > 14 dB), seam: spectral jump at the join / median (flag > 2.5)
"""
import argparse, json, re, subprocess, tempfile
from pathlib import Path
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt, sosfiltfilt

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "places/arctic-station/audio/music"
SR = 44100
PCS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
HOME = {2, 9, 5, 7}   # D, A (fifth), F (relative major), G (subdominant): all sit in D minor/major
TARGET, TP_MAX, XF = -18.0, -1.5, 5
ENGINES = {"sa3": "Stable Audio 3 medium (TensorRT fp16, 8 steps) on Modal",
           "lyria": "Google Lyria via the Gemini API"}


def ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True)


def ebur(path):
    r = ff(["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr[r.stderr.rfind("Summary:"):]
    g = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", s).group(1).replace("-inf", "-120"))
    return {"lufs": g("I"), "lra": g("LRA"), "tp": g("Peak")}


def shortterm(path):
    r = ff(["-v", "verbose", "-i", str(path), "-af", "ebur128=framelog=verbose", "-f", "null", "-"])
    return np.array([float(m) for m in re.findall(r"S:\s*(-?[\d.]+)", r.stderr)][30:])


def load(src):
    if src.suffix != ".wav":
        tmp = Path(tempfile.mkdtemp(dir="/var/tmp")) / "x.wav"
        ff(["-i", str(src), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", str(tmp)])
        src = tmp
    y, sr = sf.read(src, always_2d=True)
    if sr != SR:
        y = librosa.resample(y.T, orig_sr=sr, target_sr=SR).T
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    return y


def find_loop_end(y):
    """Cut where the last XF seconds best match the first XF seconds (chroma + level)."""
    mono = y.mean(axis=1)
    hop = 2048
    C = librosa.feature.chroma_stft(y=mono, sr=SR, hop_length=hop, n_fft=4096)
    rms = librosa.feature.rms(y=mono, frame_length=4096, hop_length=hop)[0]
    w = int(XF * SR / hop)
    head_c, head_r = C[:, :w].mean(axis=1), np.log(rms[:w].mean() + 1e-6)
    n = C.shape[1]
    lo, hi = max(w + 1, n - int(32 * SR / hop)), n - int(3 * SR / hop)
    best, bt = -1e9, hi
    for t in range(max(lo, int(45 * SR / hop)), hi):
        c = C[:, t - w:t].mean(axis=1)
        sim = float(c @ head_c / (np.linalg.norm(c) * np.linalg.norm(head_c) + 1e-9))
        lev = abs(np.log(rms[t - w:t].mean() + 1e-6) - head_r)
        s = sim - 0.15 * lev
        if s > best:
            best, bt = s, t
    return bt * hop, round(best, 3)


def steady_section(y, win=3.0):
    """Lyria writes songs: an intro that builds and an ending that resolves or fades. Keep the longest
    stretch whose 3 s loudness stays within 4 dB of the clip's median (that drops the quiet intro and
    the fade-out), then shave 4 s off its end so a final cadence is not what loops."""
    mono = y.mean(axis=1)
    hop = SR // 2
    rms = librosa.feature.rms(y=mono, frame_length=int(win * SR), hop_length=hop, center=True)[0]
    db = 20 * np.log10(rms + 1e-9)
    ok = np.abs(db - np.median(db)) <= 4.0
    best, run, start = (0, 0), 0, 0
    for i, o in enumerate(ok):
        if o:
            if run == 0: start = i
            run += 1
            if run > best[1] - best[0]: best = (start, i + 1)
        else:
            run = 0
    a, b = best[0] * hop, min(best[1] * hop, len(y)) - 4 * SR
    if (b - a) < 60 * SR:  # too short to loop well: keep the whole clip minus its last 8 s
        a, b = 0, len(y) - 8 * SR
    return y[a:b], [round(a / SR, 1), round(b / SR, 1)]


def make_loop(y, end):
    xf = XF * SR
    y = y[:end]
    t = np.linspace(0, np.pi / 2, xf)[:, None]
    body = y[xf:].copy()
    body[-xf:] = y[-xf:] * np.cos(t) + y[:xf] * np.sin(t)
    return body


def screen(y):
    mono = y.mean(axis=1)
    hop = 512
    env = librosa.onset.onset_strength(y=mono, sr=SR, hop_length=hop)
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    ac /= ac[0] + 1e-9
    fps = SR / hop
    pulse = float(ac[int(fps * 60 / 200):int(fps * 60 / 40)].max())
    seg = mono[: SR * 60]
    S = librosa.stft(seg, n_fft=2048, hop_length=512)
    H, P = librosa.decompose.hpss(np.abs(S) ** 2, margin=2.0)
    perc = float(P.sum() / (H.sum() + P.sum() + 1e-12))
    flat = float(librosa.feature.spectral_flatness(S=np.abs(S)).mean())
    # syllable-rate modulation in the voice band
    sos = butter(4, [300, 3000], "bp", fs=SR, output="sos")
    envv = np.abs(sosfilt(sos, seg))
    envv = librosa.resample(envv, orig_sr=SR, target_sr=100)
    envv = envv - envv.mean()
    M = np.abs(np.fft.rfft(envv * np.hanning(len(envv)))) ** 2
    fm = np.fft.rfftfreq(len(envv), 1 / 100)
    vocal = float(M[(fm >= 3) & (fm <= 7)].sum() / (M[(fm >= 0.5) & (fm <= 20)].sum() + 1e-12))
    P2 = np.abs(librosa.stft(mono, n_fft=4096, hop_length=2048)) ** 2
    f = librosa.fft_frequencies(sr=SR, n_fft=4096)
    hf200 = float(P2[f >= 200].sum() / P2.sum())
    speech = float(P2[(f >= 1000) & (f <= 4000)].sum() / P2.sum())
    # attacks per minute: log-mel bands rising > 2.5 dB in ~90 ms (as in postprocess.py)
    Mm = librosa.power_to_db(librosa.feature.melspectrogram(y=mono, sr=SR, n_fft=4096, hop_length=2048, n_mels=64), top_db=None)
    rise = np.maximum(Mm[:, 2:] - Mm[:, :-2], 0).mean(axis=0)
    pk = (rise[1:-1] > 2.5) & (rise[1:-1] >= rise[:-2]) & (rise[1:-1] > rise[2:])
    onsets = pk.sum() / (len(mono) / SR / 60)
    two = np.concatenate([y, y]).mean(axis=1)
    L = np.log(np.abs(librosa.stft(two, n_fft=2048, hop_length=1024)) + 1e-6)
    d = np.sqrt(((L[:, 1:] - L[:, :-1]) ** 2).mean(axis=0))
    j = len(y) // 1024
    seam = float(d[j - 2: j + 2].max() / np.median(d))
    return dict(pulse=pulse, perc=perc, flat=flat, vocal=vocal, hf200=hf200, speech=speech, onsets=onsets, seam=seam)


def level(y, stage):
    """Gain to TARGET LUFS; a limiter (sample peak -3 dBFS) catches peaks so true peak stays <= TP_MAX.
    The loop is padded with 1 s of itself on each side while limiting, so the join stays seamless."""
    n = len(y)
    sf.write(f"{stage}-L0.wav", np.concatenate([y[-SR:], y, y[:SR]]), SR, subtype="FLOAT")
    m = ebur(f"{stage}-L0.wav")
    g = TARGET - m["lufs"]
    for _ in range(3):
        ff(["-i", f"{stage}-L0.wav", "-af", f"volume={g:.2f}dB,alimiter=limit=0.708:attack=5:release=80:level=disabled:asc=1:latency=1",
            "-c:a", "pcm_f32le", f"{stage}-L1.wav"])
        y2, _ = sf.read(f"{stage}-L1.wav", always_2d=True)
        y2 = y2[SR:SR + n]
        sf.write(f"{stage}-L2.wav", y2, SR, subtype="FLOAT")
        m2 = ebur(f"{stage}-L2.wav")
        if abs(m2["lufs"] - TARGET) < 0.3:
            break
        g += TARGET - m2["lufs"]
    return y2, g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw", nargs="+")
    ap.add_argument("--areas", default="")
    a = ap.parse_args()
    want = set(a.areas.split(",")) if a.areas else None
    import sys; sys.path.insert(0, str(Path(__file__).parent))
    import prompts2
    cj = OUT / "candidates2.json"
    prev = json.loads(cj.read_text()) if cj.exists() else {"candidates": []}
    tmp = Path(tempfile.mkdtemp(prefix="wander-music2-", dir="/var/tmp"))
    recs, done = [], set()
    for rd in map(Path, a.raw):
        for line in (rd / "log.jsonl").read_text().splitlines():
            j = json.loads(line)
            if not j.get("ok", True) or (want and j["area"] not in want) or (j["area"], j["nn"]) in done:
                continue
            src = next((rd / j["area"] / f"{j['nn']}{ext}" for ext in (".wav", ".mp3", ".flac") if (rd / j["area"] / f"{j['nn']}{ext}").exists()), None)
            if src is None:
                continue
            done.add((j["area"], j["nn"]))
            raw = load(src)
            clipped = int((np.abs(raw) >= 0.999).sum())
            y = raw[1 * SR: len(raw) - 2 * SR]
            ch = librosa.feature.chroma_cqt(y=y.mean(axis=1)[: SR * 60], sr=SR, hop_length=4096).mean(axis=1)
            pc, conf = int(np.argmax(ch)), float(ch.max() / ch.sum())
            need = 0 if pc in HOME else min(((2 - pc + 6) % 12 - 6, (9 - pc + 6) % 12 - 6), key=abs)
            shift = need if abs(need) <= 3 else 0
            stage = tmp / f"{j['area']}-{j['nn']}"
            if shift:
                sf.write(f"{stage}-a.wav", y, SR, subtype="FLOAT")
                ff(["-i", f"{stage}-a.wav", "-af", f"rubberband=pitch={2 ** (shift / 12):.6f}:pitchq=quality", "-c:a", "pcm_f32le", f"{stage}-b.wav"])
                y, _ = sf.read(f"{stage}-b.wav", always_2d=True)
            P = np.abs(librosa.stft(y.mean(axis=1), n_fft=4096, hop_length=4096)) ** 2
            f = librosa.fft_frequencies(sr=SR, n_fft=4096)
            hf_raw = float(P[f >= 200].sum() / P.sum())
            hp = 120 if hf_raw < 0.40 else 60
            y = sosfiltfilt(butter(2, hp, "hp", fs=SR, output="sos"), y, axis=0)
            y = sosfiltfilt(butter(2, 15000, "lp", fs=SR, output="sos"), y, axis=0)
            trim = None
            if j.get("engine") == "lyria":
                y, trim = steady_section(y)
            end, match = find_loop_end(y)
            y = make_loop(y, end)
            y, gain = level(y, stage)
            dst = OUT / "candidates2" / j["area"] / f"{j['nn']}.ogg"
            dst.parent.mkdir(parents=True, exist_ok=True)
            ff(["-i", f"{stage}-L2.wav", "-c:a", "libvorbis", "-q:a", "5", str(dst)])
            fm = ebur(dst)
            st = shortterm(dst)
            st = st[st > -70] if (st > -70).any() else np.array([-70.0])
            swing = float(st.max() - st.min())
            gaps = float((st < fm["lufs"] - 25).sum() * 0.1)
            s = screen(y)
            flags = []
            if s["pulse"] > 0.45: flags.append("beat")
            if s["perc"] > 0.25: flags.append("drums?")
            if s["vocal"] > 0.45: flags.append("vocal?")
            if s["hf200"] < 0.35: flags.append("bass-heavy")
            if gaps > 6: flags.append("gaps")
            if s["flat"] > 0.25: flags.append("noisy")
            if clipped > 50: flags.append("clipped")
            if swing > 14 or fm["lra"] > 10: flags.append("swells")
            if s["seam"] > 2.5: flags.append("seam")
            if s["speech"] > 0.30: flags.append("speech-band")
            if abs(need) > 3: flags.append("key")
            if fm["tp"] > TP_MAX + 0.2 or abs(fm["lufs"] - TARGET) > 1: flags.append("level")
            score = (s["pulse"] / 0.45 + s["perc"] / 0.25 + s["vocal"] / 0.45 + max(0.5 - s["hf200"], 0) * 5
                     + swing / 14 + max(s["seam"] - 1, 0) / 1.5 + s["speech"] / 0.30 + max(s["onsets"] - 40, 0) / 20)
            rec = {"area": j["area"], "file": f"candidates2/{j['area']}/{j['nn']}.ogg", "engine": j.get("engine", "sa3"),
                   "model": j.get("model") or ENGINES[j.get("engine", "sa3")], "direction": j.get("direction", ""),
                   "prompt": j["prompt"], "negative_prompt": j.get("negative"), "cfg": j.get("cfg"), "seed": j.get("seed"),
                   "duration": round(len(y) / SR, 1), "trim_s": trim, "loop_match": match, "lufs": fm["lufs"], "true_peak_db": fm["tp"],
                   "lra": fm["lra"], "gain_db": round(gain, 1), "highpass_hz": hp, "hf200_raw": round(hf_raw, 3),
                   "key_estimate": PCS[pc], "key_confidence": round(conf, 3), "shift_semitones": shift,
                   "clipped_samples": clipped, "gaps_s": round(gaps, 1), "swing_db": round(swing, 1),
                   **{k: round(v, 3) for k, v in s.items()}, "flags": flags, "score": round(score, 3)}
            import shutil; [Path(f).unlink(missing_ok=True) for f in map(str, stage.parent.glob(stage.name + "-*"))]
            print(f"{j['area']:12} {j['nn']:4} {rec['engine']:5} key {PCS[pc]:2}{shift:+d} pulse {s['pulse']:.2f} perc {s['perc']:.2f} "
                  f"voc {s['vocal']:.2f} hf200 {hf_raw:.2f}->{s['hf200']:.2f} ons {s['onsets']:4.0f} swing {swing:4.1f} seam {s['seam']:4.2f} "
                  f"lufs {fm['lufs']:5.1f} tp {fm['tp']:5.1f} {','.join(flags)}", flush=True)
            recs.append(rec)
    new = {c["file"] for c in recs}
    allc = [c for c in prev["candidates"] if c["file"] not in new] + recs
    short = {}
    for area in prompts2.AREAS:
        cs = sorted([c for c in allc if c["area"] == area], key=lambda c: (len(c["flags"]), c["score"]))
        short[area] = [c["file"] for c in cs[:3]]
        for c in cs:
            c["shortlisted"] = c["file"] in short[area]
    json.dump({"tonal_centre": "D", "note": "Screening scores are measurement proxies; nobody has listened.",
               "areas": {k: v["tone"] for k, v in prompts2.AREAS.items()}, "shortlist": short,
               "candidates": sorted(allc, key=lambda c: c["file"])}, cj.open("w"), indent=1, default=float)
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", cj)


if __name__ == "__main__":
    main()
