Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7; small walkable
first-person places built by agents) at ~/Programming/Wander. This is a trial of a faster, coarser way
to build: rooms from ready modules and kit brushes, then a few large furniture "set pieces" per room
placed by a tool in a later stage. Speed matters more than polish here; lighting and look are secondary.

Read first: AGENTS.md, docs/fast-levels/QUICK.md, docs/fast-levels/MODULES.md, `./wander catalog`
(and the recipes under docs/recipes/ that your brief's kits point to; read only the ones you need).

## This stage: the SHELL of `places/{SLUG}/` (no set pieces yet)
Build the architecture, joins, route, markers (explicit `[spawn]`, `[[waypoint]]`, `[[shot]]` tables in
layout.toml where the scaffold does not make the ones the brief asks for), the fixtures, and the
catalogue props/kits the brief lists as "reuse". Do NOT build or fake the generated set pieces named in
the brief (the furniture with names like `dining_table_one_chair`): leave their floor space empty.
They arrive as models in the next stage.

Decisions that override the wing brief below:
- Bookshelves are the existing kit `shelf_run` (core/kit/shelf_run.gd), not generated pieces. Wherever
  the brief says `shelf_bay_tall_walnut` or `shelf_bay_gallery_walnut`, use `shelf_run` runs.
- The two wings are separate places; the door where they would meet stays a capped door.
- Reuse over repetition: if two parts are the same (for example the library's two arms), build one
  module scene and instance it twice. Splitting a large custom module into a few module scenes is fine.
- Shared materials and existing kit scripts only: no new scripts, no new downloaded assets. Flat colours
  or shared materials for anything missing. If the brief asks for something the kits cannot do in
  reasonable time, build the simplest thing that reads right and note it.

Hard limits for this stage (renders are shared with other agents and were the main cost last time):
at most **4 picture runs** (`shots`, `shots --draft` and `plan` each count as one) and **3 `walk` runs**.
`./wander check` is free; use it after every edit. Plan the whole shell before the first render; do not
render to see small changes. No `perf`, `bake` or `play`. No redesign after seeing a render: fix only
what is broken (cannot walk, wrong scale, holes, floating or missing parts, black rooms).
Only write inside `places/{SLUG}/`. Do not commit or push.

## Also write `places/{SLUG}/furnish_notes.md`
For every room or area that gets set pieces: its name, the interior floor rectangle in PLACE coordinates
(min x,z and max x,z) and floor height y, which side is N/S/E/W in those coordinates, and the spots
that must stay clear (door centres, waypoints, stair feet) as x,z. The next stage places furniture from
this file alone, so make it exact (take it from the scaffolded place.tscn, not from memory).

## Final reply (short)
What exists, what you left out or simplified, the walk result, how many picture runs and walk runs you
used, and anything the furnishing stage should know. Add one dated line to the status log in brief.md.

---
