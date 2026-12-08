# Adventure levels: kits round (brief shared by all kit builders, 2026-12-07)

## The user's direction (verbatim)
"I'd like you to try your hand at creating some more adventure-y levels that I'd actually want to
play. Probably try gpt for some concept art. I have in mind things like myst or syberia but dont
index too hard on them pls - i just mean fun places to explore, id prefer more on the environment
side than on the knick knacks and buildings etc from myst"
"u can choose ones that would also entail building useful kits, up to you."
Earlier the same day: "larger sweeping environments in general, where the details of houses etc
dont matter much."

Orchestrator's reading: places with a journey. A destination seen from the start, a route that
passes through distinct spaces (open, enclosed, high, low), things to find off the path, moments
of reveal. The environment does the work: land, rock, water, weather, light. Structures are small
and few. Light interaction is welcome (a lever, a door, a ride); puzzles are not wanted.

### Correction from the user after seeing the first concept art (verbatim, same day)
"hm I think I'd say theyre beautiful landscapes but I think I want something with adventure or
story, not just ambience - things happening, locations to see etc. Something dreamlike and
imaginative like myst"

Orchestrator's reading, which **overrides the reading above where they differ**: beautiful nature
is not enough. Each level needs (1) a strange, imagined premise (an orrery on a sea stack, a ship
frozen in a glacier, a door standing in a lake), (2) distinct named locations to reach and look at,
(3) things that happen: you pull, ring, light or ride something and the world answers (a bridge
rises, lanterns light down a path, a door opens, the tide or the sky changes), (4) a past written into the world. The user added: "(not really "a story", but places where there
is a narrative past written into the world)". So: no plot, no narrator, few or no notes; instead
the place itself shows what was built here, what it was for and what became of it (works half
finished or half drowned, a route someone maintained, a machine left running, things arranged
with intent, wear and repair). The player pieces it together by looking. Still no puzzles to get
stuck on, and the land is still the stage. The new concept images are
`places/adv-*/concept/dream-*.png`; the earlier un-prefixed ones are superseded. Biome kits stay
useful as the ground these places stand on; lean your showroom toward the dream images.

On the orrery premise (verbatim): "nice - love the orrery - esp if you can make it enormous and
walkable-inside, its own little world". It has its own builder (`core/kit/orrery/`).

## Six level ideas (first round; see the dream images for the current premises, plus `adv-isles`) (concept art in `places/adv-<name>/concept/` as it arrives)
- `adv-canyon`: a red sandstone slot canyon that opens on a hidden oasis.
- `adv-stacks`: sea stacks, arches and a tidal causeway; a sea cave; a waterfall into the sea.
- `adv-glacier`: a glacier valley climbing to a blue ice cave and a refuge on a shoulder.
- `adv-caldera`: a volcanic highland: black sand, vents, a crater lake, basalt columns, a hot spring.
- `adv-railway`: a ride on a small rail car along a mountain line: viaduct, tunnel, halts, a lake below.
- `adv-forest`: an ancient rainforest ravine: giant trees, a fallen-trunk bridge, mist, a clearing.

## What exists (read before building anything)
`docs/fast-levels/LANDSCAPES.md` is the method for large shaped land (landform script, layout,
`[[prop]]` landmarks, `[[lake]]`/`[[river]]`/`[[fall]]`, scatter bands, frame budget) and points to:
`docs/fast-levels/OUTDOORS.md` (presets, "Vistas", FarLand), `docs/recipes/nature.md`,
`landmarks.md`, `water.md`, `ambient-life.md`, `sound.md` ("Outdoor soundscape"), and
`./wander catalog` (`--kind` for more). Worked places: `places/vista-pilot`, `land-gorge`,
`land-alpine`, `land-steppe`, `water-show`. The arctic work has an ice kit (`core/kit/ice_*.gd`),
a rail car (`core/kit/rail_car.gd`, `rail_call_box.gd`, `assets/shared/props/rail_car.tscn`) and
many recipes under `docs/recipes/` (see `docs/RECIPES.md`). CLI and harness: AGENTS.md.

## Rules for every kit builder
- **Reuse first.** Existing kit, prefabs, library, then CC0 downloads (Poly Haven via
  `./wander asset search`, ambientCG; sources in `docs/fast-levels/ASSET_SURVEY.md`; licence rows in
  `assets/LICENSES.csv` and regenerate `CREDITS.md`), then new code. Say what you reused.
- **Own files only.** Each kit has its own directories (named in your task). Do not edit
  `core/kit/terrain.gd`, `snowfield.gd`, `tools/wander/scaffold.py`, `landform.py`, `core/harness/`,
  `core/look/terrain.gdshader`, `LANDSCAPES.md`'s body, or another kit's files. If you need a
  change there, write the exact request in your report and work around it meanwhile. You may
  append one section to `LANDSCAPES.md` and add your directory to `tools/wander/catalog.py`
  (re-read right before editing; others are doing the same).
- **Drop-in.** Each piece is a prefab or node a builder adds with one layout entry or a few lines,
  documented in one `docs/recipes/<kit>.md` with a worked snippet, and listed by `./wander catalog`.
- **Prove it** in your own showroom place built with the landscape method; judge full-size frames,
  not only sheets; `./wander walk` must pass through or over anything meant to be walked.
- **Frame budget:** Intel UHD 630, 1600×900 medium, median ≤ 35 ms in your showroom's two
  heaviest views. `./wander perf` blocks every render lane for everyone and about ten agents are
  rendering: **one** perf run, at the end, `--only` two views. Give every render a 600000 ms
  timeout, run in the foreground, use `--draft --only` while iterating, batch changes.
- Existing places must not change. No commits. Never `./wander play`. **No Codex.** Don't send
  the project's or user's name to outside services; never print `.env.local`.
- **Disk:** nothing over a few MB in the session scratchpad under `/tmp` (it has a quota and
  filled up today). Use `~/.cache/wander-scratch/<your-kit>/` and delete it when done.
- Be kind to any subagent you use, and tell it that it may spawn its own. At most 2 children.
  `squeeze -- <cmd>` for noisy output.

## Report (plain prose, at most 350 words)
What you built and what you reused; the lines a builder writes; showroom sheet path and the 3
best frames; frame time (median and p95) and walk result; requests for the terrain/scaffold
owner; what still looks weak; what is unverified or needs the user's eye in play.
