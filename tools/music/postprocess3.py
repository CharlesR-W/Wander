"""Round 3 (2026-12-10): level and measure whole pieces (not loops) from every source, for the audition page.

  uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess3.py \
      --sa3 /var/tmp/wander-music3/raw3 --acestep /var/tmp/wander-music3/acestep \
      --human /var/tmp/wander-music3/human/manifest_*.json [--only area/id,...]

Inputs: Stable Audio dirs (<area>/<nn>.wav + log.jsonl from gen_modal.py --round3), ACE-Step dirs (same layout,
from gen_acestep.py) and manifests of human-composed tracks (JSON lists with area, file, title, composer, url,
license, license_url, attribution, why). Every piece is decoded to 44.1 kHz stereo, trimmed of silence at its
ends, high-passed at 35 Hz, given a 3 s fade if it stops abruptly (generated pieces end at a fixed length), and
then levelled **by its loud section, not its integrated loudness**: the 95th percentile of its 3 s (short-term)
loudness goes to PEAK_TARGET, so every piece's climax lands at the same level and quiet openings sit below it
as composed. Where the quietest tenth sits more than MAX_RANGE LU under that, a slow (4 s) gain ride lifts the
quiet parts half-way back (2:1 on the excess), so an opening is not lost under a laptop fan; the peak is
untouched. A limiter keeps true peak <= -1 dBTP. Output: Vorbis q5 in OUT/audio/<area>/<id>.ogg and
OUT/candidates3.json with each piece's metadata and measures. Intermediates in /var/tmp; nothing in the repo.

Measures (proxies; nobody has listened):
  curve     short-term loudness (LUFS, 3 s window) at 1 s steps, after levelling: the arc
  peak_at   where the 10 s-smoothed loudness peaks, as a fraction of the length
  rise/fall LU from the opening 20 s up to the peak, and from the peak down to the last 15 s
  punch     largest rise of momentary (0.4 s) loudness within 1.5 s that lands within 6 LU of the loud section, in LU
            (3rd largest of events >= 3 s apart, so one glitch can't win); hits = count of such rises over 6 LU
  lra       EBU loudness range of the levelled piece; hf200, perc, vocal, pulse as in postprocess2.py
"""
import argparse, json, re, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d

sys.path.insert(0, str(Path(__file__).parent))
from postprocess2 import ff, ebur, load, screen, SR  # noqa: E402

OUT = Path.home() / "Results/Wander/arctic-music-audition-3"
META = Path("/var/tmp/wander-music3/meta")   # one record per processed piece; merged into candidates3.json
PEAK_TARGET, MAX_RANGE, TP = -14.0, 14.0, -1.0
ENGINES = {"sa3": "Stable Audio 3 medium on Modal", "acestep": "ACE-Step on Modal", "human": "human-composed"}


def frames(path):
    """Momentary (0.4 s) and short-term (3 s) loudness every 0.1 s."""
    r = ff(["-v", "verbose", "-i", str(path), "-af", "ebur128=framelog=verbose", "-f", "null", "-"])
    m = re.findall(r"M:\s*(-?[\d.]+|-inf)\s+S:\s*(-?[\d.]+|-inf)", r.stderr)
    a = np.array([[float(x.replace("-inf", "-120")) for x in p] for p in m]).reshape(-1, 2)
    return np.maximum(a[:, 0], -70), np.maximum(a[:, 1], -70)


def trim(y, thr_db=-55):
    e = np.abs(y).max(axis=1)
    on = np.where(e > 10 ** (thr_db / 20))[0]
    if len(on) == 0: return y
    a, b = max(on[0] - SR // 5, 0), min(on[-1] + SR // 5, len(y))
    return y[a:b]


def shape(y, tmp):
    """High-pass, fades; then level by the loud section, lift too-quiet passages, limit."""
    y = sosfiltfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    n = len(y)
    fi = int(0.05 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]
    sf.write(tmp / "a.wav", y, SR, subtype="FLOAT")
    mom, st = frames(tmp / "a.wav")
    tail = st[-30:] if len(st) > 60 else st
    abrupt = bool(np.median(tail) > np.median(st[st > -69]) - 10)
    if abrupt:                                   # stops at the generator's length limit: fade the last 3 s
        fo = 3 * SR; y[-fo:] *= np.cos(np.linspace(0, np.pi / 2, fo))[:, None] ** 2
    valid = st[st > -69]
    p95, p10 = np.percentile(valid, 95), np.percentile(valid, 10)
    g = PEAK_TARGET - p95
    # slow gain ride on the quiet parts: excess below (p95 - MAX_RANGE) is halved
    lifted = 0.0
    if p95 - p10 > MAX_RANGE:
        st_s = uniform_filter1d(st, 40)          # 4 s smoothing of the 0.1 s frames
        excess = np.maximum((p95 - MAX_RANGE) - st_s, 0)
        ride_db = np.minimum(excess * 0.5, 12.0)
        ride_db = uniform_filter1d(ride_db, 40)
        t_fr = (np.arange(len(ride_db)) + 0.5) * 0.1
        ride = 10 ** (np.interp(np.arange(n) / SR, t_fr, ride_db) / 20)
        y = y * ride[:, None]
        lifted = float(ride_db.max())
    lim = 10 ** ((TP - 0.5) / 20)
    sf.write(tmp / "b.wav", y, SR, subtype="FLOAT")
    for _ in range(3):
        ff(["-i", str(tmp / "b.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit={lim:.3f}:attack=5:release=120:level=disabled",
            "-c:a", "pcm_f32le", str(tmp / "c.wav")])
        _, st2 = frames(tmp / "c.wav")
        d = PEAK_TARGET - np.percentile(st2[st2 > -69], 95)
        if abs(d) < 0.3: break
        g += d
    y2, _ = sf.read(tmp / "c.wav", always_2d=True)
    return y2, round(float(g), 1), abrupt, round(lifted, 1), round(float(p95 - p10), 1)


def measures(path, dur):
    mom, st = frames(path)
    t = np.arange(len(st)) * 0.1
    sec = np.arange(0, dur, 1.0)
    curve = np.interp(sec, t, st)
    sm = uniform_filter1d(curve, 10)
    k = int(np.argmax(sm))
    rise = float(sm[k] - np.median(sm[: min(20, len(sm))]))
    fall = float(sm[k] - np.median(sm[-15:]))
    # punch: momentary loudness rise within 1.5 s
    w = 15
    lo = np.array([mom[max(i - w, 0): i + 1].min() for i in range(len(mom))])
    loud = np.percentile(st[st > -69], 95) - 6   # only rises that land near the piece's loud section count
    jump = np.where(mom >= loud, mom - lo, 0.0)
    peaks = []
    order = np.argsort(-jump)
    for j in order:               # distinct events, >= 3 s apart
        if all(abs(j - p) > 30 for p in peaks): peaks.append(j)
        if len(peaks) >= 3: break
    punch = float(jump[peaks[-1]]) if peaks else 0.0
    idx = np.where(jump > 6)[0]                  # events: frames over 6 LU, separated by >= 2 s
    nev = int(len(idx) > 0) + int((np.diff(idx) > 20).sum()) if len(idx) else 0
    m = ebur(path)
    return dict(curve=[round(float(c), 1) for c in curve], peak_at=round(k / max(len(sm) - 1, 1), 2),
                peak_s=int(k), rise=round(rise, 1), fall=round(fall, 1), punch=round(punch, 1),
                hits=nev, lufs=m["lufs"], lra=m["lra"], tp=m["tp"])


def collect(a):
    items = []
    for kind, dirs in (("sa3", a.sa3), ("acestep", a.acestep)):
        for d in dirs:
            d = Path(d)
            logs = {}
            for line in (d / "log.jsonl").read_text().splitlines() if (d / "log.jsonl").exists() else []:
                r = json.loads(line)
                if r.get("ok", True): logs[(r["area"], r["nn"])] = r
            for f in sorted(d.glob("*/*.wav")):
                r = logs.get((f.parent.name, f.stem), {})
                items.append({"area": f.parent.name, "id": f.stem, "src": str(f), "engine": kind,
                              "direction": r.get("direction", ""), "prompt": r.get("prompt", ""),
                              "seed": r.get("seed"), "model": r.get("model", ENGINES[kind]),
                              "structure": r.get("structure", ""), "license": "generated",
                              "init": r.get("init", ""), "inpaint": r.get("inpaint", "")})
    for mf in a.human:
        for r in json.loads(Path(mf).read_text()):
            f = Path(r["file"])
            if not f.exists(): continue
            areas = r["area"] if isinstance(r["area"], list) else [r["area"]]
            for ar in areas:
                items.append({**r, "area": ar, "id": "h-" + f.stem, "src": str(f), "engine": "human"})
    return items


def proc(it):
    tmp = Path(tempfile.mkdtemp(dir="/var/tmp/wander-music3"))
    dst = OUT / "audio" / it["area"] / f"{it['id']}.ogg"
    y = trim(load(Path(it["src"]))).astype(np.float32)
    raw_clip = int((np.abs(y) > 0.999).sum())
    sc = screen(y[: SR * 120])
    y2, gain, abrupt, lifted, range_raw = shape(y, tmp)
    sf.write(tmp / "out.wav", y2, SR, subtype="PCM_16")
    dst.parent.mkdir(parents=True, exist_ok=True)
    ff(["-i", str(tmp / "out.wav"), "-c:a", "libvorbis", "-q:a", "5", str(dst)])
    shutil.rmtree(tmp, ignore_errors=True)
    dur = len(y2) / SR
    ms = measures(dst, dur)
    flags = []
    if sc["vocal"] > 0.45: flags.append("vocal?")
    if sc["perc"] > 0.25 and sc["pulse"] > 0.45: flags.append("drums?")
    if sc["hf200"] < 0.35: flags.append("bass-heavy")
    if ms["rise"] < 5 and ms["fall"] < 5: flags.append("flat")
    if ms["punch"] < 4: flags.append("soft")
    if raw_clip > 50: flags.append("clipped")
    rec = {**{k: v for k, v in it.items() if k != "src"}, "file": f"audio/{it['area']}/{it['id']}.ogg",
           "duration": round(dur, 1), "gain_db": gain, "faded_end": abrupt, "lifted_db": lifted,
           "range_raw": range_raw, **ms, **{k: round(float(v), 3) for k, v in sc.items() if k != "seam"},
           "raw_clip": raw_clip, "flags": flags}
    print(f"{it['area']:12s} {it['id']:28s} {dur:6.0f}s peak@{ms['peak_at']:.2f} rise {ms['rise']:5.1f} fall {ms['fall']:5.1f} "
          f"punch {ms['punch']:4.1f} hits {ms['hits']:3d} lra {ms['lra']:4.1f} lift {lifted:4.1f} hf {sc['hf200']:.2f} "
          f"voc {sc['vocal']:.2f} perc {sc['perc']:.2f} {' '.join(flags)}", flush=True)
    META.mkdir(parents=True, exist_ok=True)
    (META / f"{it['area']}__{it['id']}.json").write_text(json.dumps(rec))
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sa3", nargs="*", default=[]); ap.add_argument("--acestep", nargs="*", default=[])
    ap.add_argument("--human", nargs="*", default=[]); ap.add_argument("--only", default="")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--force", action="store_true", help="redo pieces already measured")
    a = ap.parse_args()
    items = collect(a)
    only = set(filter(None, a.only.split(",")))
    jf = OUT / "candidates3.json"
    done = {p.stem for p in META.glob("*.json")} if not a.force else set()
    todo = [it for it in items if (not only or f"{it['area']}/{it['id']}" in only)
            and (only or f"{it['area']}__{it['id']}" not in done)]
    print(f"{len(todo)} to process ({len(items) - len(todo)} already done or not selected)", flush=True)
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:     # 3 workers: a 7-minute piece needs ~1.5 GB each
        for f in as_completed([ex.submit(proc, it) for it in todo]):
            f.result()
    recs = [json.loads(p.read_text()) for p in sorted(META.glob("*.json"))]
    jf.write_text(json.dumps(sorted(recs, key=lambda c: (c["area"], c["id"])), indent=1))
    print("wrote", jf, len(recs), "pieces")

if __name__ == "__main__":
    main()
