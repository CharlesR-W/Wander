Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7, small walkable
first-person places built by agents) at ~/Programming/Wander. Read AGENTS.md, docs/fast-levels/QUICK.md and
docs/fast-levels/MODULES.md first, and skim tools/wander/scaffold.py (how `[[prop]]` entries and layout.toml
become place.tscn) and tools/wander/kitwrap.py (wrapped model packs and their CATALOG.md).

## Task: a small relational furniture placer, `tools/quick/place.py`
We are trialling a faster way to furnish rooms: a few large "set pieces" per room (wrapped .tscn models with
a known bounding box) placed BY RELATION instead of by hand-typed coordinates, checked without a render.
Write the smallest tool that does this well. Stdlib Python plus PIL (already used by the wander CLI).

Input: `places/<slug>/placement.toml` (you may adjust names if something reads better; keep it terse):
- `packs = ["res://assets/..."]`: wrapped packs; piece sizes (x, y, z in metres, min y) come from each
  pack's CATALOG.md table, scene = `<pack>/wrapped/<name>.tscn`. A piece may instead give
  `scene = "res://..."` plus `size = [w, h, d]` for shared props that are not in a pack.
- `[[zone]] name, min = [x, z], max = [x, z], floor = y`: an interior furnishing rectangle in PLACE
  coordinates, declared by the builder (do not derive it from module bounds: those are outer boxes).
- `[[clear]] at = [x, z], r = 0.6`: spots that must stay free (doors, waypoints).
- `[[piece]] name, model, zone` and exactly one relation:
  - `wall = "N|S|E|W"` with `along` (0-1 along the wall, default 0.5) and `gap` (default 0.03): back
    against that wall of the zone, front facing into the room;
  - `corner = "NE|NW|SE|SW"`;
  - `centre = true` with optional `offset = [dx, dz]` and `yaw`;
  - `beside = "<piece name>"` with `side = "left|right|front|behind"` and `gap`;
  - `row`: `wall` plus `count` and either `spacing` or `from`/`to` (fractions along the wall), for
    repeated pieces;
  - `on = "<piece name>"`: stands on top of that piece (y = its top), centred or with `offset`;
  - `at = [x, y, z]` with `yaw`: explicit escape hatch.
  Optional on any piece: `lift` (metres above the floor, for wall-mounted things), `yaw_fix` (degrees,
  when a model's front is not where the convention says), `allow_overlap = true`.
- Convention: a piece's front faces +Z in its own space and its origin is at the footprint centre on
  the floor. Check what kit-wrap actually produces (pivot, min y) and compensate from CATALOG.md if
  needed, so that a piece really ends up where the relation says.

Output, fully rewritten on every run (never appended):
- `places/<slug>/furniture.tscn`: one Node3D root with the instances (position + rotation_degrees),
  marked as generated in a comment. The builder references it once from layout.toml as a `[[prop]]`
  (check which key the scaffold wants for an indoor prop at the origin and say so in the docs); things
  added by hand later go in separate `[[prop]]` entries or an extras scene, which the tool never touches.
- `places/<slug>/furniture_plan.png`: top-down drawing, 1 m grid: zones, clear spots, each piece's
  footprint with its name and an arrow for its front. This is how a builder checks placement without
  waiting for a render, so make it legible.
- A printed table (piece, x y z, yaw, size) and errors.
Fail with a clear message and non-zero exit when: a piece's footprint leaves its zone; two solid pieces
overlap in 3D (unless `on` or `allow_overlap`); a piece covers a `clear` spot; a name or model is unknown.

## Test and finish
- Make a scratch place (suggest `places/b-placetest/`, one existing module from the catalogue, e.g.
  `source/stn_mess` or `source/room_square`) and place 5-8 pieces from an existing wrapped pack or shared
  props using every relation once. Run `./wander scaffold`, `./wander check`, then ONE `./wander shots
  b-placetest --draft` and look at the image to confirm pieces sit on the floor, against the walls and
  face into the room. Renders are shared with other agents: please keep it to two render commands at most.
- Add a short "Placing set pieces by relation" section to docs/fast-levels/QUICK.md (the toml keys, the
  command, the convention, one example). Keep the scratch place as the worked example if it is tidy.
- Do not commit or push; do not touch existing places; do not run `./wander play` or anything that opens
  a window. No test suite; the scratch place is the test.
- Final reply, short: what you built, the exact command line, the layout.toml line a builder needs,
  anything that surprised you about kit-wrap pivots or the scaffold, and how many render commands you ran.
