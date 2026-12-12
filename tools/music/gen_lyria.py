"""Generate round-2 arctic-station music candidates with Google Lyria 3.5 through the Gemini API.

  uv run --no-project --with requests python tools/music/gen_lyria.py OUT_DIR [--areas a,b] [--takes 2] [--model lyria-3.5]

`--takes` clips per direction in prompts2.py (2 directions per area), written to OUT_DIR/<area>/lNN.(wav|mp3)
(direction 1 = l01, l02; direction 2 = l03, l04 with --takes 2) with OUT_DIR/log.jsonl, ready for
postprocess2.py. Keep OUT_DIR outside the repo (and off /tmp, a small RAM disk).
The key is GEMINI_API_KEY from the environment or the repo's gitignored .env.local; it is never printed.
API (checked 2026-12-08, aistudio.google.com/docs/music-generation and live requests): REST
POST v1beta/interactions with header Api-Revision: 2026-05-20, body {model, input, response_format:
{type: "audio", mime_type: "audio/wav"}} (the google-genai SDK's interactions.create returned 404 for
lyria-3.5). Key, tempo and length are prompt text (no seed, no negative prompt, takes differ anyway).
0.08 USD per song for lyria-3.5, **paid tier only**: on a free-tier key every Lyria model answers 429
"limit: 0 ... Free Tier". Every clip carries a SynthID watermark.
"""
import argparse, base64, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prompts2  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
API = "https://generativelanguage.googleapis.com/v1beta/interactions"
TAIL = (" Instrumental only, no vocals, no singing, no drums, no percussion. Quiet, slow background music for "
        "walking through a place, steady from start to finish with no big build-up and no ending; about 2 minutes.")


def key():
    k = os.environ.get("GEMINI_API_KEY")
    env = REPO / ".env.local"
    if not k and env.exists():
        m = re.search(r"^GEMINI_API_KEY=\s*['\"]?([^'\"\s]+)", env.read_text(), re.M)
        k = m and m.group(1)
    if not k:
        sys.exit("no GEMINI_API_KEY")
    return k


def audio_blocks(o):
    """Every {"type": "audio", "data": ...} block anywhere in the response (steps -> content)."""
    if isinstance(o, dict):
        if o.get("type") == "audio" and isinstance(o.get("data"), str):
            yield o
        for v in o.values():
            yield from audio_blocks(v)
    elif isinstance(o, list):
        for v in o:
            yield from audio_blocks(v)


def texts(o):
    if isinstance(o, dict):
        if o.get("type") == "text" and isinstance(o.get("text"), str):
            yield o["text"]
        for v in o.values():
            yield from texts(v)
    elif isinstance(o, list):
        for v in o:
            yield from texts(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--areas", default="")
    ap.add_argument("--takes", type=int, default=2)
    ap.add_argument("--model", default="lyria-3.5")
    a = ap.parse_args()
    import requests
    k = key()
    out = Path(a.out)
    jobs = []
    for area, ad in prompts2.AREAS.items():
        if a.areas and area not in a.areas.split(","):
            continue
        for di, (label, p) in enumerate(ad["dirs"]):
            for t in range(a.takes):
                jobs.append({"area": area, "nn": f"l{di * a.takes + t + 1:02d}", "direction": label, "take": t + 1,
                             "engine": "lyria", "model": f"Google {a.model} via the Gemini API",
                             "prompt": prompts2.lyria_prompt(p) + TAIL})

    def run(j):
        t0 = time.time()
        rec = dict(j)
        for attempt in range(3):
            try:
                r = requests.post(API, timeout=900, headers={"x-goog-api-key": k, "Api-Revision": "2026-05-20"},
                                  json={"model": a.model, "input": j["prompt"],
                                        "response_format": {"type": "audio", "mime_type": "audio/wav"}})
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
                d = r.json()
                blocks = list(audio_blocks(d))
                if not blocks:
                    raise RuntimeError("no audio in response: " + json.dumps(d)[:300])
                data = base64.b64decode(blocks[-1]["data"])
                ext = ".wav" if data[:4] == b"RIFF" else ".flac" if data[:4] == b"fLaC" else ".mp3"
                dst = out / j["area"] / (j["nn"] + ext)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
                rec.update(ok=True, bytes=len(data), text=" | ".join(texts(d))[:400], err=None)
                break
            except Exception as e:  # noqa: BLE001
                rec.update(ok=False, err=str(e)[:400])
                if "429" in rec["err"] and "limit: 0" in rec["err"]:
                    break  # free tier: retrying cannot help
                time.sleep(10 * (attempt + 1))
        rec["gen_s"] = round(time.time() - t0, 1)
        print(json.dumps({k2: rec.get(k2) for k2 in ("area", "nn", "ok", "gen_s", "err")}), flush=True)
        return rec

    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        recs = list(ex.map(run, jobs))
    with (out / "log.jsonl").open("a") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print(f"done: {sum(r['ok'] for r in recs)}/{len(recs)} ok (about {0.08 * sum(r['ok'] for r in recs):.2f} USD)")


if __name__ == "__main__":
    main()
