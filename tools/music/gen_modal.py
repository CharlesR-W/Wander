"""Generate the arctic-station music candidates with Stable Audio 3 medium on a Modal H100.

Uses Stability's own TensorRT runtime (github.com/Stability-AI/stable-audio-3, optimized/tensorRT)
unchanged: the image clones it and runs its install.sh, which downloads prebuilt sm_90 engines
from the ungated HF repo stabilityai/stable-audio-3-optimized. Generation shells out to its `sa3`
CLI, one call per candidate. WAVs land on the Modal Volume `wander-music`.

  uvx modal run --detach tools/music/gen_modal.py            # all areas
  uvx modal run --detach tools/music/gen_modal.py --areas library,cavern
  uvx modal volume get wander-music raw/ <local-dir>         # fetch WAVs (keep them out of the repo)
"""
import json, subprocess, sys, time
from pathlib import Path
import modal

sys.path.insert(0, str(Path(__file__).parent))
import prompts  # noqa: E402

SA3 = "/opt/sa3/optimized/tensorRT"
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "curl", "ca-certificates")
    .pip_install("uv")
    .run_commands(
        "git clone --depth 1 https://github.com/Stability-AI/stable-audio-3 /opt/sa3",
        f"cd {SA3} && bash install.sh -y --engines medium",
        gpu="H100",
    )
    .add_local_python_source("prompts")
)
vol = modal.Volume.from_name("wander-music", create_if_missing=True)
app = modal.App("wander-music", image=image)


@app.function(gpu="H100", volumes={"/out": vol}, timeout=3600)
def generate(job_list: list[dict]) -> list[dict]:
    log = []
    for j in job_list:
        out = Path(f"/out/raw/{j['area']}/{j['nn']}.wav")
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [f"{SA3}/sa3", "--prompt", j["prompt"], "--dit", "medium", "--decoder", "same-l",
               "--seconds", str(j["seconds"]), "--seed", str(j["seed"]), "--cfg", str(j["cfg"]),
               "--out", str(out), "--quiet"]
        if j["negative"]:
            cmd += ["--negative-prompt", j["negative"]]
        t = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True)
        rec = {**j, "ok": r.returncode == 0 and out.exists(), "gen_s": round(time.time() - t, 1)}
        if not rec["ok"]:
            rec["err"] = (r.stdout[-1500:] + r.stderr[-1500:])
        print(json.dumps({k: rec[k] for k in ("area", "nn", "ok", "gen_s")}), flush=True)
        log.append(rec)
        (Path("/out/raw") / "log.jsonl").open("a").write(json.dumps(rec) + "\n")
        vol.commit()
    return log


@app.local_entrypoint()
def main(areas: str = "", limit: int = 0):
    js = prompts.jobs()
    if areas:
        js = [j for j in js if j["area"] in areas.split(",")]
    if limit:
        js = js[:limit]
    res = generate.remote(js)
    print(f"done: {sum(r['ok'] for r in res)}/{len(res)} ok")
    for r in res:
        if not r["ok"]:
            print(r["area"], r["nn"], r.get("err", "")[-800:])
