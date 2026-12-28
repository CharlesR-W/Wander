# Pipeline B trial: commons + library of the arctic station (rev 2, after GPT review)

## Goal
Measure how fast and cheaply two wings of the arctic station (commons, library) can be rebuilt from
their final specs when (a) rooms come from kit brushes / ready modules / existing kits (`glass_vault`,
`shelf_run`), (b) furnishing is a few AI-generated **set pieces** per room (clutter fused in, no loose
small objects), (c) pieces are placed by relation, checked without a render, and (d) builders have a
hard render ceiling. Light and look are secondary.

## What is reported (two separate results, not one "speedup")
1. **Whole-pipeline throughput per wing:** wall-clock, summed agent time, cost-weighted tokens, render
   runs (counted from timestamped `_shots` run folders, not from command strings). The original wings
   are a historical reference only (commons: 70 render runs, 2 design passes; library: 163, 6 passes),
   since brief, render allowance and quality target all changed.
2. **Furnishing cost:** generation, wrapping, placement and corrections, separate from the shell.
   How many generated designs/instances survive into the final scene. **Control:** on the finished
   commons shell, one builder furnishes the same rooms from existing shared props only, same caps.
All sessions (helper, generator, wrapper, builders, reviewer, retries) run through
`tools/quick/lib.sh` `stage` so each leaves `stream.jsonl` + `cost.txt` under
`docs/fast-levels/runs/b-trial/`. One-time tooling is listed apart from per-wing cost; both count.

## Fixed by the user
Scope commons + library; coarse is fine; no sound; Modal <= $5 total and for 3D generation only; laptop
renders only; single objects must remain addable later; push to main approved.

## Where things run
- VPS: orchestration, image-to-3D on Modal, GLB post-processing (CPU).
- Laptop (`~/Programming/Wander`, the only machine with Godot): everything touching the repo. One
  shared checkout on `main`, agents own disjoint new paths.

## Steps
0. **Placement tool** (laptop, Opus, running now): `tools/quick/place.py`. Builders declare interior
   **zones** (rectangle + floor height, place coordinates) and `clear` spots; pieces relate to a zone
   (`wall`, `corner`, `centre`, `beside`, `row`, `on`, explicit `at`). Output is a fully regenerated
   `furniture.tscn` (referenced once from `layout.toml`) and a top-down `furniture_plan.png`; 3D overlap,
   out-of-zone and blocked-door errors fail the run. Hand additions live outside it.
1. **Manifest:** filter `plan/setpieces.json` to the designs used by commons or library (about 12),
   one generation per design, instance counts from the two wing briefs. The library shelving is the
   existing `shelf_run` kit, not a generated piece.
2. **Shells first, in parallel with generation** (laptop, one Opus builder per wing): architecture,
   route, markers from the wing brief; explicit `[spawn]`, `[[waypoint]]`, `[[shot]]` tables. Library:
   the wing brief is authoritative (two arms + a plain walkable connector where the centre wing would
   be; tower end capped). One walk, one shots run. Furnishing uses footprint stand-ins from the manifest
   sizes in `placement.toml`, so placement is settled before GLBs arrive.
3. **One piece end to end before the batch:** an asymmetric textured table+chairs cluster goes
   image -> TRELLIS.2 -> GLB -> laptop -> `kit-wrap` -> placed in a room. Check material, facing, base,
   footprint. Only then generate the rest. Decimate before texturing in the generator (accept triangle
   overshoot); uniform scale to target height then report footprint; per-design `yaw_fix`.
   No previews rendered on Modal; the review picture is `kit-wrap`'s `catalog.png` on the laptop.
   Budget: cost so far + estimated outstanding (incl. cold starts) must stay under $5 before each launch;
   retries (max one per design) are dropped first.
4. **Wrap** (laptop, Sonnet): `assets/gen/arctic-b/{models,pack.json}`, `./wander kit-wrap`, one Opus look
   at `catalog.png` -> keep / regenerate / replace by an existing prop.
5. **Furnish** (same two builders, resumed): swap stand-ins for wrapped pieces, `place.py`, `check`, one
   furnished walk, shots. **Ceilings, not targets:** 8 shots, 6 walks per wing (drafts count); aim for
   2-3 shots and 2 walks. No redesign after renders; fix only what is broken.
6. **Control run** (see above), then **report:** fresh-eyes Opus scores both wings and the control
   against the brief; one `perf` view per wing after all builders stop; cost table; commit, push,
   `results publish` the sheets. No joined third place.

## Risks
- Generated meshes with wrong facing/scale, floor planes or broken thin parts: step 3 gate, chunky
  prompts, box collision, fallback to existing props.
- Frame time from many textured pieces on the Intel GPU: textures capped at 1024; one `perf` at the end.
- Shared render lanes: at most two builders rendering at once.

## Out of scope
Sound, narration, note text, lighting polish, other wings, a joined place, Atlas/splat routes.
