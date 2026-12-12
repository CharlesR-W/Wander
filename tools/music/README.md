# tools/music: generated ambient layers

Music layers for places (round 1: beatless drones; round 2: composed background music, see below), made with **Stable Audio 3 medium** on a Modal H100,
then looped, filtered and levelled on the laptop. Everything is centred on **D** (A, its fifth,
also counts as home) so layers from different areas crossfade without clashing.

| file | does |
|---|---|
| `prompts.py` | areas, their intended tone, 3 prompts each; `jobs()` expands to 6 candidates per area (each prompt at cfg 1, and at cfg 3 with a negative prompt), fixed seeds |
| `gen_modal.py` | Modal app. The image clones [Stability-AI/stable-audio-3](https://github.com/Stability-AI/stable-audio-3) and runs its own `optimized/tensorRT/install.sh` (prebuilt H100 engines from the ungated HF repo `stabilityai/stable-audio-3-optimized`); generation calls its `sa3` CLI. WAVs go to the Modal Volume `wander-music` under `raw/` |
| `postprocess.py` | trim, shift to D/A if within 3 semitones, 30 Hz high-pass, 10 kHz low-pass, 8 s crossfade loop, gain to −30 LUFS (true peak ≤ −6.5 dBTP), Vorbis q4; measures and flags each loop; writes `candidates.json` with a shortlist of 3 per area |
| `audition.py` | writes the self-contained `audition.html` next to the candidates |
| `prompts2.py`, `postprocess2.py`, `audition2.py` | round 2: composed prompts, -18 LUFS levelling and screen, `candidates2/` + `candidates2.json` + `audition2.html` |
| `gen_lyria.py` | round 2 prompts through Google Lyria 3.5 (Gemini API) |
| `prompts3.py`, `postprocess3.py`, `audition3.py` | round 3: structured prompts (theme, build, peak, release), pieces levelled by their loud section and measured for arc and punch, the audition page with loudness curves |
| `gen_acestep.py` | round 3: the same kind of directions through ACE-Step 1.5 XL on a Modal L40S (Volume `wander-acestep`) |

## Round 2 (2026-12-08): composed background music, audible on a laptop

The user on round 1, verbatim: "I think most of these are broadly inappropriate because I would like at
least some of them to be actual background music rather than just noise. Also, many of them have their
audio very hard to hear. I can't hear most of them other than the baseline drone over the fan of my
laptop running, even at full volume."

What changed, and why:
- **Prompts** (`prompts2.py`): round 1 asked for drones with "no melody". Round 2 gives each area two
  musical directions (felt piano, string ensemble, piano and cello, Rhodes and pads, celesta and
  vibraphone, solo cello, string trio, choir-like pads), slow (48-60 BPM), no drums, in D minor / D major
  (F major as relative) so areas still crossfade. Arrival, rail and cavern keep one drone-leaning
  direction with moving harmony and audible mid-range. Each direction at cfg 1 and at cfg 3 with a
  negative prompt (drums, vocals, build-ups, sub-bass rumble): 4 Stable Audio candidates per area.
- **Levels** (`postprocess2.py`): every loop at **-18 LUFS** integrated (round 1: -30), true peak
  <= -1.5 dBTP through a loop-safe limiter; a 120 Hz high-pass when less than 40% of a clip's energy
  is above 200 Hz (laptop speakers reproduce little below that), 60 Hz otherwise. All 32 round-2
  loops end with 38-98% of their energy above 200 Hz.
- **Loop point**: the cut is placed where the clip's last 5 s best match its first 5 s (chroma and
  level), then crossfaded, so melodic material joins in the same harmony.
- **Screen**: adds percussive share (HPSS), a syllable-rate (3-7 Hz) voice-band modulation proxy for
  vocals, clipping, near-silent gaps and noise-likeness. Still no listening.
- **Game level**: `station_music.gd` `volume_db` -23 -> **-11** (about -29 LUFS indoors, against room
  tones near -45 and outdoor wind near -31), with arrival and rail trimmed -3 dB.

```bash
cd tools/music && uvx modal run --detach gen_modal.py --round2                      # 32 clips, raw2/ on the volume
uvx modal volume get --force wander-music raw2/ /var/tmp/wander-music2              # keep /tmp free: it is a small tmpfs
cd ../.. && uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess2.py /var/tmp/wander-music2/raw2
python3 tools/music/audition2.py                                                     # audio/music/audition2.html
```

`gen_lyria.py` generates the same directions with Google Lyria 3.5 through the Gemini API (REST
`v1beta/interactions`, WAV out, 2 takes per direction = 4 per area as `l01`-`l04`, 0.08 USD per song,
SynthID-watermarked; key `GEMINI_API_KEY` from `.env.local`). `postprocess2.py` takes its output dir as a
second RAW_DIR and cuts Lyria's songs to their steady middle before looping.
**Status 2026-12-08: no Lyria candidates yet.** The key is valid but its Google project is on the
**free tier, where every Lyria model's quota is 0** (HTTP 429 "limit: 0 ... Free Tier"; Lyria is paid
tier only). Enabling billing on that project in AI Studio (ai.dev, "Upgrade" / set up billing) lifts it.
Then:

```bash
uv run --no-project --with requests python tools/music/gen_lyria.py /var/tmp/wander-lyria   # 32 songs, ~2.60 USD
uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess2.py /var/tmp/wander-music2/raw2 /var/tmp/wander-lyria
python3 tools/music/audition2.py && cp -r places/arctic-station/audio/music/{audition2.html,candidates2,candidates2.json} ~/Results/Wander/arctic-music-audition-2/   # page: rename audition2.html to index.html there
```

Lyria RealTime (`lyria-realtime-exp`) shuts down 2026-12-15.

Cost of round 2: about 32 + 16 clips of 100 s on an H100 (a second run duplicated the last four
areas to save time), well under 1 USD.

## Round 3 (2026-12-10): pieces with punch and arc

The user, verbatim: "Lets definitely get some real tracks for the music, I think there needs to be both
punch and arc". Round 2's arrival s02 was "pretty great actually". So round 3 looks for composed pieces
(a theme, a build, a peak, a release) and the station plays them as pieces: once from the top on entering
an area (on the reveal in the REVEAL areas), then room tone for `rest` s, no repeat for `replay_after` s
(`places/arctic-station/station_music.gd`, header comment).

Sources, all on one page:
- **Human-composed, CC BY 4.0**: Scott Buckley (licence stated on each track page) and Kevin MacLeod
  (incompetech, site-wide CC BY 4.0). Anything wired in gets a row in `assets/LICENSES.csv`, then
  `python3 tools/credits.py` regenerates `CREDITS.md`. No NC/ND/SA tracks.
- **Stable Audio 3** (`gen_modal.py --round3`, `prompts3.py`): 6 per area, plus 3 continuations of s02
  (keep 0-70 s, inpaint the rest). Arcs came out weak (2-10 LU rises); the continuations are flat.
- **ACE-Step 1.5 XL** (`gen_acestep.py`): 2 per area, with section tags as the "lyrics". Weights licence
  checked on GitHub (MIT) only, not on the Hugging Face cards.
- **Lyria 3**: still free tier on 2026-12-10 (HTTP 429, "limit: 0"), so none.

Levelling (`postprocess3.py`): the 95th percentile of short-term loudness goes to -14 LUFS, so the peaks
match everywhere; if the quietest tenth is more than 14 LU below that, a slow gain ride lifts it (2:1, at
most 12 dB). In game `volume_db` -9 puts peaks at about -23 LUFS. The page shows each piece's loudness
curve, peak time, rise, fall, punch and flags; nobody listened.

```bash
cd tools/music && uvx modal run --detach gen_modal.py --round3          # 51 SA3 clips -> raw3/ on the volume
uvx modal volume get --force wander-music raw3/ /var/tmp/wander-music3     # outside the repo
uvx modal run gen_acestep.py && uvx modal volume get wander-acestep / /var/tmp/wander-music3/acestep   # 16 clips
cd ../.. && uv run --with numpy,scipy,soundfile,librosa python tools/music/postprocess3.py \
    --sa3 /var/tmp/wander-music3/raw3 --acestep /var/tmp/wander-music3/acestep \
    --human /var/tmp/wander-music3/human/manifest_*.json                 # -> ~/Results/Wander/arctic-music-audition-3/
# (the human manifests are kept beside the page; their files were deleted: fetch each `download_url` to `file` first)
# edit ~/Results/Wander/arctic-music-audition-3/shortlist3.json (area -> ids, in-game pick first), then
python3 tools/music/audition3.py                                         # index.html there
```

The shortlisted files are copied to `places/arctic-station/audio/music/candidates3/<area>/<id>.ogg`, so
changing a track is a one-line edit of TRACKS.

## Regenerate or add an area (round 1)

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
