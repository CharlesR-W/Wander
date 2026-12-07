# tools/music: generated ambient layers

Beatless, melody-free music layers for places, made with **Stable Audio 3 medium** on a Modal H100,
then looped, filtered and levelled on the laptop. Everything is centred on **D** (A, its fifth,
also counts as home) so layers from different areas crossfade without clashing.

| file | does |
|---|---|
| `prompts.py` | areas, their intended tone, 3 prompts each; `jobs()` expands to 6 candidates per area (each prompt at cfg 1, and at cfg 3 with a negative prompt), fixed seeds |
| `gen_modal.py` | Modal app. The image clones [Stability-AI/stable-audio-3](https://github.com/Stability-AI/stable-audio-3) and runs its own `optimized/tensorRT/install.sh` (prebuilt H100 engines from the ungated HF repo `stabilityai/stable-audio-3-optimized`); generation calls its `sa3` CLI. WAVs go to the Modal Volume `wander-music` under `raw/` |
| `postprocess.py` | trim, shift to D/A if within 3 semitones, 30 Hz high-pass, 10 kHz low-pass, 8 s crossfade loop, gain to −30 LUFS (true peak ≤ −6.5 dBTP), Vorbis q4; measures and flags each loop; writes `candidates.json` with a shortlist of 3 per area |
| `audition.py` | writes the self-contained `audition.html` next to the candidates |

## Regenerate or add an area

```bash
# 1. edit prompts.py (add an entry to AREAS, or change prompts/seeds)
cd tools/music
uvx modal run --detach gen_modal.py --areas my-area      # ~10 s per 90 s clip; image build ~7 min first time
# 2. fetch raw WAVs OUTSIDE the repo (Godot imports everything under res://)
uvx modal volume get --force wander-music raw/ /tmp/wander-music
# 3. loop, level, screen; then rebuild the page
cd ../.. && uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess.py /tmp/wander-music/raw --areas my-area
python3 tools/music/audition.py
```

`postprocess.py --areas` keeps the other areas' entries in `candidates.json`. The output folder is
currently fixed to `places/arctic-station/audio/music/` (`OUT` at the top of the script).

Cost (2026-12-06, Modal billing report): about 1.40 USD for the first set (one image build, a
2-clip pilot and 48 clips of 90 s).

## Screening (proxies, not listening)

`pulse` (beat regularity, flag > 0.35), `onsets_per_min` (attacks, flag > 12), `lra` / `swing_db`
(swells, flag LRA > 8 LU or swing > 12 dB), `seam` (spectral jump at the loop join over the median,
flag > 2.5), `speech_band` (1–4 kHz energy share, flag > 12%), `key`. The shortlist is fewest
flags, then lowest combined score. None of this replaces listening.

## Licence

Stable Audio 3 is under the Stability AI Community Licence (free for individuals and organisations
under 1M USD annual revenue; see the model's `LICENSE.md`). The standard `stable-audio-3-medium` and
`stable-audio-open-*` repos are gated on Hugging Face; this account has not accepted their terms,
which is why the ungated `-optimized` TensorRT build is used.
