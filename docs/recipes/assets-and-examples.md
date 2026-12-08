## Reusable stock (`assets/shared/`)
- `props/crt.tscn`, `props/filing_cabinet.tscn`, `props/door_slab.tscn` (office kit, CSG + materials).
  The CRT screen image is `art/crt_screen.png`; override it per place.
- `audio/ambience/room_tone.ogg`, `fluoro_hum.ogg`, `pc_fan.ogg`, `clock_tick.ogg`: synthesized
  loops (numpy + ffmpeg). Use them in `AmbientZone`, as `Fixture.hum`, or in an `AudioStreamPlayer3D`.
- `materials/`: door wood, knob metal, cabinet enamel, paper, CRT plastic.
- `assets/library/`: every CC0 download so far (`wander asset list`). Reuse before searching again.

## Worked example
`places/night-office/` is the first finished place: a 1990s office corridor at night, built from one
concept. Read its `place.tscn` and `brief.md` for how the kit, fixtures, materials and sound fit together.


## Other legal asset sources (not wired into `wander asset` yet)
- **Quaternius** (quaternius.com) and **Kenney** (kenney.nl): CC0 low-poly models and packs, which
  fill the props Poly Haven lacks. Kenney downloads need a browser User-Agent and Referer header.
- **Sketchfab**: a huge range, including period props; filter by CC0 or CC-BY. CC-BY requires credit,
  so log the author in `assets/LICENSES.csv`. API token: `SKETCHFAB_API_TOKEN` in `.env.local` (gitignored;
  load with `set -a && source .env.local && set +a`).
- **Sonniss GDC bundles** (royalty-free SFX) and **freesound.org** (filter CC0): ambience and foley.
  Freesound key: `FREESOUND_API_KEY` in `.env.local` (pass as `token=`).
