"""Generate instrumental music candidates for Wander with ACE-Step 1.5 XL (SFT) on a Modal GPU.

Model: ACE-Step 1.5 (github.com/ace-step/ACE-Step-1.5, code licence MIT, LICENSE file verified
2026-12-10). DiT `acestep-v15-xl-sft` (4B, 50 steps, CFG) plus the 5Hz LM `acestep-5Hz-lm-4B`
(weights from huggingface.co/ACE-Step; the repo README states MIT for the project; check the
model cards before redistributing audio). Unmodified: the repo's own `generate_music()` API
(docs/en/INFERENCE.md) is called. Instrumental control: lyrics are section tags only
([Intro - ...] / [Build] / [Climax] / [Outro]; docs/en/Tutorial.md "Writing Instrumental Music"),
plus "instrumental, no vocals" in the caption. Note: the `instrumental` flag is documented but
the shipped inference.py only records it, so the section-tag lyrics are what keep vocals out.

WAVs (48 kHz stereo) land on the Modal Volume `wander-acestep`; the log is log.jsonl there.

  uvx modal run tools/music/gen_acestep.py --areas arrival --takes 1     # pilot
  uvx modal run --detach tools/music/gen_acestep.py                      # all 8 areas x 2
  uvx modal volume get wander-acestep / /var/tmp/wander-music3/acestep
"""
import json, os, time
from pathlib import Path
import modal

GPU = "L40S"
ROOT = "/opt/ace"
image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "curl", "ca-certificates", "ffmpeg", "libsndfile1", "build-essential")
    .pip_install("uv")
    .run_commands(
        f"git clone --depth 1 https://github.com/ace-step/ACE-Step-1.5 {ROOT}",
        f"cd {ROOT} && git rev-parse HEAD > COMMIT && uv sync --frozen",
    )
    .env({"ACESTEP_PROJECT_ROOT": ROOT, "ACESTEP_CHECKPOINTS_DIR": f"{ROOT}/checkpoints",
          "PATH": f"{ROOT}/.venv/bin:/usr/local/bin:/usr/bin:/bin"})
    .run_commands(
        f"cd {ROOT} && .venv/bin/python -c \"from acestep.model_downloader import download_main_model, download_submodel as d; "
        "print(download_main_model()); print(d('acestep-v15-xl-sft')); print(d('acestep-5Hz-lm-4B'))\""
    )
)
vol = modal.Volume.from_name("wander-acestep", create_if_missing=True)
app = modal.App("wander-acestep", image=image)

DIT, LM = "acestep-v15-xl-sft", "acestep-5Hz-lm-4B"
STEPS, CFG, SHIFT = 50, 7.0, 3.0
NEG = "no vocals, no singing, no drums, no drum kit, no percussion kit, no electronic beat"
SUF = ", instrumental, no vocals, cinematic orchestral, slow, spacious, reverberant, warm, dynamic crescendo"

def S(*tags):
    return "\n\n".join(tags)

# area: (seconds, bpm, key, caption, structure)
AREAS = {
 "arrival": (200, 56, "D minor",
  "cold lonely strings over a sustained D drone, sparse wistful violin theme, polar blizzard, swells to a wide climax with low brass and timpani, falls back to the drone",
  S("[Intro - quiet D drone, cold sustained strings]", "[Theme - lonely violin melody, sparse]", "[Build - strings rising, low brass enters, timpani rolls]",
    "[Climax - powerful, wide full orchestra, low brass, timpani, big strings]", "[Outro - fades back to the quiet D drone]")),
 "commons": (160, 66, "D major",
  "homely felt piano with a simple singable melody, small warm string swell, intimate, cozy, ends softly",
  S("[Intro - soft felt piano]", "[Theme - singable piano melody]", "[Build - warm strings enter gently]", "[Climax - small warm string swell with piano]", "[Outro - soft piano, quiet ending]")),
 "library": (200, 58, "D major",
  "tender string chorale in a great reading room, warm hushed strings, warmth that does not quite succeed, bittersweet",
  S("[Intro - quiet strings, hushed]", "[Chorale - tender string chorale]", "[Build - strings grow fuller and warmer]",
    "[Climax - big warm string and brass swell, full orchestra, timpani]", "[Outro - fades, unresolved, left open, not quite resolved]")),
 "observatory": (180, 60, "D major",
  "glass dome over snow, celesta, harp, high shimmering strings, radiant awe, ethereal, crystalline",
  S("[Intro - celesta and harp, sparse, quiet]", "[Theme - high strings, shimmering]", "[Build - rising, widening, strings and harp arpeggios]",
    "[Climax - radiant awe, full strings, brass swell, timpani]", "[Outro - dissolves into shimmering high strings and celesta]")),
 "rail": (140, 72, "D minor",
  "slow cable car crossing a crevasse in a white-out, pulsing string ostinato, tension without threat, low strings, subtle timpani",
  S("[Intro - quiet pulsing string ostinato]", "[Build - ostinato intensifies, low brass enters]",
    "[Climax - powerful peak, full orchestra, brass, timpani]", "[Outro - settles, ostinato slows, calm]")),
 "far-room": (150, 52, "D minor",
  "sparse solo piano and a solo cello, quiet heartbreak, a clean room never used, intimate, aching",
  S("[Intro - single piano notes, sparse]", "[Theme - solo cello melody, mournful]", "[Climax - one aching swell, cello and piano, soft strings]", "[Outro - quiet, sparse piano]")),
 "cavern": (220, 54, "D major",
  "vast ice cavern reveal, deep reverberant tone, noble French horn theme, wonder not ominous, majestic full orchestra, timpani",
  S("[Intro - deep reverberant tone, vast space]", "[Theme - noble solo horn melody]", "[Build - strings and brass gather, timpani rolls]",
    "[Climax - majestic full orchestra, brass, timpani, wonder]", "[Outro - recedes into the deep reverberant tone]")),
 "cavern-room": (160, 62, "D major",
  "small warm room at the end of the journey, piano and cello, gentle, consoling, resolved",
  S("[Intro - soft piano]", "[Theme - cello and piano melody, warm]", "[Climax - gentle peak, fuller cello and piano, soft strings]", "[Outro - resolved, peaceful ending on D major]")),
}
SEEDS = {1: 1101, 2: 2202}


@app.function(gpu=GPU, volumes={"/out": vol}, timeout=3300)
def generate(jobs: list[dict]) -> list[dict]:
    import sys
    os.chdir(ROOT); sys.path.insert(0, ROOT)
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationParams, GenerationConfig, generate_music
    t0 = time.time()
    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=ROOT, config_path=DIT, device="cuda", offload_to_cpu=False)
    print("dit", ok, msg[:200]); assert ok
    lm = LLMHandler()
    msg, ok = lm.initialize(checkpoint_dir=f"{ROOT}/checkpoints", lm_model_path=LM, backend="pt", device="cuda", offload_to_cpu=False, dtype=None)
    print("lm", ok, msg[:200]); assert ok
    print(f"loaded in {time.time()-t0:.0f}s")
    logs = []
    for j in jobs:
        sec, bpm, key, cap, struct = AREAS[j["area"]]
        prompt = cap + SUF
        t1 = time.time(); ok = False; err = ""
        try:
            params = GenerationParams(task_type="text2music", caption=prompt, lyrics=struct, instrumental=True,
                bpm=bpm, keyscale=key, timesignature="4", duration=sec, vocal_language="unknown",
                inference_steps=STEPS, guidance_scale=CFG, shift=SHIFT, seed=j["seed"],
                thinking=True, use_cot_metas=False, use_cot_caption=False, use_cot_language=False)
            cfg = GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=False, seeds=[j["seed"]])
            tmp = f"/tmp/ace_{j['area']}_{j['nn']}"
            res = generate_music(dit, lm, params, cfg, save_dir=tmp)
            if res.success and res.audios:
                dst = Path(f"/out/{j['area']}/{j['nn']}.wav"); dst.parent.mkdir(parents=True, exist_ok=True)
                import shutil; shutil.copy(res.audios[0]["path"], dst); ok = True
            else:
                err = str(res.error)
        except Exception as e:
            err = repr(e)[:300]
        rec = dict(area=j["area"], nn=j["nn"], model=f"ACE-Step-1.5 {DIT} + {LM}", prompt=prompt, structure=struct,
                   seed=j["seed"], seconds=sec, steps=STEPS, guidance=CFG, shift=SHIFT, bpm=bpm, keyscale=key,
                   ok=ok, error=err, gen_s=round(time.time()-t1, 1))
        print(rec["area"], rec["nn"], ok, rec["gen_s"], err)
        logs.append(rec)
        with open("/out/log.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
        vol.commit()
    return logs


@app.local_entrypoint()
def main(areas: str = "", takes: int = 2):
    names = [a for a in AREAS if not areas or a in areas.split(",")]
    jobs = [dict(area=a, nn=f"a{n:02d}", seed=SEEDS[n] + i) for i, a in enumerate(names) for n in range(1, takes + 1)]
    logs = generate.remote(jobs)
    out = Path("/var/tmp/wander-music3/acestep"); out.mkdir(parents=True, exist_ok=True)
    with open(out / "log.jsonl", "a") as f:
        for r in logs: f.write(json.dumps(r) + "\n")
    print(sum(r["ok"] for r in logs), "/", len(logs), "ok")
