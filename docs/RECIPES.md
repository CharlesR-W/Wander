# Recipes: things that worked

A shared notebook for building agents. **Before you build something, search this file and
`assets/shared/`. After you solve something non-obvious, append a short recipe**, with the file
it lives in and one line on why it works. Keep entries short.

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

## Materials
- **Wall grime that varies with height** (`places/night-office/materials/wall_beige.tres`): a grime
  texture as `detail_albedo` on UV2 world-triplanar, with a per-axis `uv2_scale` (tall on Y), so
  stains run vertically and don't repeat in step with the base texture.
- **Screens, signs and panel faces:** emission defaults to ADD and washes them out. Use multiply
  (`emission_operator = 1`), or `Fixture.source_texture` for a light's visible face
  (`source_glow` sets its brightness).
- **Anything that moves** (doors) needs local, not world, triplanar, or the texture swims.

## Lighting
- Leave a dark far end with one small coloured source (a red EXIT sign) at the end of a corridor. It
  gives the darkness a destination.
- Desaturate slightly and let light fall off between fixtures. Even lighting reads as a prototype.

## Sound
- Loop flags are forced on at runtime for ambience, hum and bed streams, so `.import` edits aren't needed.

## Other legal asset sources (not wired into `wander asset` yet)
- **Quaternius** (quaternius.com) and **Kenney** (kenney.nl): CC0 low-poly models and packs, which
  fill the props Poly Haven lacks. Kenney downloads need a browser User-Agent and Referer header.
- **Sketchfab**: a huge range, including period props; filter by CC0 or CC-BY. CC-BY requires credit,
  so log the author in `assets/LICENSES.csv`. API token: `SKETCHFAB_API_TOKEN` in `.env.local` (gitignored;
  load with `set -a && source .env.local && set +a`).
- **Sonniss GDC bundles** (royalty-free SFX) and **freesound.org** (filter CC0): ambience and foley.
  Freesound key: `FREESOUND_API_KEY` in `.env.local` (pass as `token=`).
- Don't rip assets from commercial games (Source/HL2 etc.): their licences don't allow it.
Record every non-CC0 asset's licence and author in `assets/LICENSES.csv`.
