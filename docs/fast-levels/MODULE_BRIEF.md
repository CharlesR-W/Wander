# Brief for module builders (2026-12-07)

You are adding room **modules** to Wander's fast-level kit. Wander is a Godot 4.7 project (this repo)
where agents build small first-person places with a Source-engine look. A quick-level builder will
later assemble a level from these modules in minutes with `./wander scaffold`, so each module must be
finished enough to walk through without further work: believable materials, 2–3 light fixtures with
darkness between them, dressing along the walls and where the eye lands, room tone, footstep surface.
Plain boxes with a desk are not enough; a module should look like a specific kind of room.

## Read (in this order, and nothing else in full)
1. `docs/fast-levels/MODULES.md`: the convention. Follow it exactly; it was proven in `places/spike-modules/`.
2. One existing module as a template: `assets/shared/modules/source/room_square.tscn` (and
   `stair_half.tscn` if you build anything with levels).
3. `docs/fast-levels/QUICK.md` sections "Kit", "Scale" and "Things that bite".
4. `ls assets/shared/props assets/shared/materials assets/shared/audio/ambience` and
   `./wander asset list` for parts. `docs/RECIPES.md` is now a short index: open a topic file only
   for a specific need (e.g. `docs/recipes/props-and-furniture.md`).

## Rules
- Write modules by hand as `.tscn` text in `assets/shared/modules/source/`, one file per module,
  named `<theme>_<what>.tscn`. No Python generators, no new kit scripts.
- **At most 3 lights per module** (the spike's assembled sightline was already 39 ms against a 40 ms
  budget on this laptop); fills unshadowed. Light comes from visible fixtures.
- Sockets: give every module at least two; put them where a real building would have doors. Standard
  door socket only (1.0 × 2.1, `wall_depth` 0.15) unless MODULES.md defines the kind you need.
- Up to 6 new CC0 downloads for your whole set (`./wander asset search …` → look at the contact
  sheet → `asset get`); prefer what is already in `assets/library/`. Props on the walking route need
  a collider. Check a prop's facing in a draft shot: backwards furniture is the common mistake.
- Materials: reuse `assets/shared/materials/`; if you need a variant, put it in
  `assets/shared/modules/source/materials/` with your theme prefix. Never `clearcoat_enabled`.
- Build a showroom to check your work: a layout file that chains all your modules, scaffolded to
  `places/mod-<theme>/` with `./wander scaffold`. `./wander check` after every edit; `walk` must be
  all ok. Render budget: about 4 runs per module, `--draft` while iterating, one full `shots` at the
  end that you look at full size, module by module. No `perf` (one agent will measure all modules later).
- The render lanes are shared with several other builders and the user's CPU is in use: batch
  changes, don't loop on renders, and if a render queues, write the next module meanwhile.
- Don't edit anything outside `assets/shared/modules/source/`, `places/mod-<theme>/` and
  `assets/library/` (via `asset get`). In particular not `core/`, `tools/`, other themes' modules,
  `places/arctic-station*`, `places/as-*`. If the convention or the scaffold is wrong or missing
  something, don't work around it silently: write it in `places/mod-<theme>/GAPS.md`.
- No commit, no `./wander play`. Never print the contents of `.env.local`.
- You may spawn your own subagents at your discretion; be kind to them and pass that on.

## Report
Lead with how many modules are done and walkable. Then per module: one line (what it is, size,
sockets, lights) and the wall-clock it took you, honestly. Then the path of your final `sheet.png`,
the contents of GAPS.md, and anything you could not verify.
