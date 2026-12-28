# Quick level: the whole guide (v1, 2026-12-07)

You are building one small first-person place in Wander (Godot 4.7), alone, quickly and cheaply,
mostly from finished **modules**. Lower polish than a full build is accepted; a broken, bare or
unlit one is not. This guide plus `./wander catalog` replaces `AGENTS.md` and `docs/RECIPES.md`
(don't read those in full; grep `docs/fast-levels/MODULES.md` or `docs/recipes/` for one thing if
stuck). `tools/quick/make.sh` runs you. Be kind to any subagent; you rarely need one.

## Settings
- **Vision**: `surprise` (default: no check-ins, your choices); `pick` (an earlier session wrote
  three options in `places/<slug>/PICK.md`; build the user's choice with their notes); `directed`
  is not this guide (the AGENTS.md workflow with the user).
- **Look**: `source` (default: real materials, haze, lit fixtures) or `ps1` (the same modules
  through a PS1 render: 270 lines, snapped vertices, depth fog; ~8 ms a frame instead of 30–40).
  For `ps1`, set the layout's `environment` to a PS1 preset: `ps1_dusk_meadow`, `ps1_foggy_overcast`,
  `ps1_night_moon` or (interiors) `ps1_interior_night`. PS1 rules: letters
  ≥ 12 cm tall; signs and pictures as thin quads (< 1 cm) or thin CSG (< 5 cm); no emission
  textures for screens; no soft-alpha materials; atmosphere from depth fog only. Lamp shadows need
  `light_shadows = true` on the `PS1Style` child. Chunky extra props: `catalog --kind ps1kit`.

## Rules
1. **Scope:** 3–7 modules plus your touches; a 2–5 minute walk. Decide the layout once, in writing.
2. **Existing parts first:** `./wander catalog` (`--kind library,materials` for more). At most 5
   new CC0 downloads. No kit scripts, generators or procedural GDScript; after scaffolding,
   `place.tscn` is edited by hand. Never edit `assets/shared/` or `core/`.
3. **Looking: at least 5, at most 15 render runs** (`shots`, `walk`, `perf` each count; `check` is
   free). Batch changes. `--draft` while building, full runs for judging. After `shots` read
   `sheet.png` (and `ab.png` once a previous run of the same kind exists); after `walk` read
   `walk_sheet.png`. Open at least 3 full-size frames before you finish.
4. **Don't stop at "walkable".** Stop when the quality bar passes or the budget is spent.
5. **Small context:** read slices; don't re-read. Renders queue on shared lanes: give `shots`,
   `walk` and `perf` a 600000 ms timeout.
6. **GAPS.md:** keep `places/<slug>/GAPS.md`: parts you wished existed, minutes lost, downloads.
7. No `./wander play`, no commits, no edits outside `places/<slug>/` (except `asset get`).

## Steps
1. **Plan (no renders).** `./wander catalog`. Write `places/<slug>/brief.md`, 10 lines: idea,
   environment, modules and joins, route, the 2–4 **touches** that make it *this* idea rather than
   the showroom (a sign, a note, an object the idea names, one custom room), sound. Optional: one
   `./wander concept <slug> "<prompt>" -n 1` (1–2 min) to aim at.
2. **Layout** `places/<slug>/layout.toml`; copy the shape of `places/mod-road/layout.toml`
   (indoor, `[ground]`) or `places/mod-out/layout.toml` (`[terrain]`, `[treeline]`, `[[facade]]`).
   All top-level keys (`title`, `environment` or `look`, `route`) go **before any `[table]`**, or
   TOML files them under that table. The first module sits at the origin (`at`, `yaw` allowed);
   every other module has `join = "<my socket> <earlier id>.<its socket>"` and is placed by that
   join alone (its `yaw` is ignored). Joined sockets must match in kind and size (`door` to `door`,
   `open` to `open`). A `[[facade]]` skins one rectangular group of modules at right angles: it
   covers module windows with fake ones and cuts doors only on the group's outer envelope. Every module
   seen from outside needs a facade group, or it shows bare walls: modules stacked or outside the
   group's rectangle (a stairwell and attic behind the house) get a second `[[facade]]`.
3. **Scaffold.** `./wander scaffold <slug>` (no `wander new`). If it refuses an overlap, join the
   module to a different socket or reorder. Then `./wander check <slug>` and `./wander walk <slug>`
   (all ok). The scene now has many `shot` markers (module views, both sides of every join): keep
   **6–8** that show the place (entry, each space's best view, a look-back, an outdoor overview)
   and delete the rest; keep `Spawn` and every waypoint.
4. **Touches**, by hand in `place.tscn` (this is where the level becomes the idea):
   - **Change a module:** copy it into `places/<slug>/modules/` and repoint the instance
     (MODULES.md "After scaffolding"; keep `Socket*`, move `Anchor*` only if needed, then
     `./wander scaffold <slug> --markers` re-derives the markers and keeps your other edits).
   - **A custom room** on a free socket: a `Room` (`thickness = 0.15`) whose wall sits back to back
     with the module's at that socket, with a 1.0 × 2.1 opening there (`frame: false`); on the
     module's `Cap<Socket>` set `leaf = "none"` and `depth_out = 0.15`; give the room an `Indoors`
     box, an `AmbientZone` room tone and a `Fixture`; add a waypoint (next `order`) and a shot.
   - **Signs, notes, pictures:** `./wander concept <slug> "<text>" --art` on a thin
     `MeshInstance3D` quad; `note.gd` for readable text; `Label3D` for short lettering.
   - **Props** where the eye lands on the route. Shared props marked `+col` in the catalogue have
     colliders; library models never do: add a `StaticBody3D` + `BoxShape3D` if one is on the
     walking line.
   - **Sound:** modules carry room tone; add an `AudioStreamPlayer3D` for the idea's own sound.
   Then `shots --draft`, look, fix, repeat.
5. **Judge** with a full `shots` run: sheet plus ≥ 3 full-size frames, against the quality bar; fix
   what fails; re-shoot with the same markers.
6. **Final:** full `shots`, `walk` (all ok), and `./wander perf <slug> --only <A>,<B>` with two
   marker names exactly as in `place.tscn` (e.g. `Shot_hall_View`, `00_spawn` for the spawn view):
   the heaviest views, usually inside looking out through a door, or the most lights. Check that
   two rows came back. Median ≤ 40 ms is the target.
7. Append to `brief.md`: what you built, render runs used, the quality bar (pass/fail per item,
   with the view), and what you would do with another hour.

## Quality bar (check against the final sheet and full-size frames)
1. Every view has a visible light source and real darkness somewhere; none is mostly black or
   blown out; no white-hot spot from a lamp against a wall.
2. No grey or untextured surface, no giant or stretched texture, no glossy black slab.
3. Nothing floating, sunk, intersecting or z-fighting; no hole into the void.
4. No bare wall or floor filling half a view: dressing where the eye lands in every space.
5. Outdoors: the world's edge is fog, sea, hills or trees, never a hard cut or black void;
   windows show something (sky, fog, a lit facade), not flat white.
6. Each element the idea names is clearly visible in at least one view.
7. `walk` is all ok, and the spawn view makes you want to walk somewhere.

## Polish pass (started with a REVIEW.md)
**At least 3, at most 10** render runs. Fix in the review's order, batched; finish with full
`shots` + `walk` and the quality bar. Don't rebuild what works.

## Placing set pieces by relation
For a room's few big pieces (table, sofa, cabinets, crates): describe them in
`places/<slug>/placement.toml`, run **`tools/quick/place.py <slug>`** (no render, < 1 s), and read
`furniture_plan.png` (1 m grid, N = −Z up, arrow = front, red = error). It writes `furniture.tscn`
(generated: rewritten every run, never edit it) and exits 1 without writing it when a piece leaves its
zone, two pieces overlap in 3D, a piece covers a `clear` spot, or a name/model is unknown (`--force`
writes anyway). Reference it once in layout.toml, then `wander scaffold`:
`[[prop]]` `name = "Furniture"` `scene = "./furniture.tscn"` (no `pos`/`at`: it holds place
coordinates). Anything you add by hand goes in another `[[prop]]` or scene.
- `packs = ["res://assets/ps1/kenney-retro-fantasy"]`: `model = "<name>"` from a pack's CATALOG.md
  (sizes and the real pivot are read for you). Other scenes: `scene = "res://…"` + `size = [x, y, z]`
  in the scene's own axes (`wander catalog` / the prop's collider give it; origin assumed at the base centre).
- `[[zone]] name, min = [x, z], max = [x, z], floor`: the free interior rectangle in place coordinates
  (inset 3 cm for baseboards). With one zone, pieces need no `zone`. `[[clear]] at = [x, z], r = 0.6`:
  doorways and waypoints.
- `[[piece]] name` + exactly one relation: `wall = "N|S|E|W"` (`along` 0 → 1 = flush with the W/N end
  → flush with the E/S end, `gap` 0.03); `corner = "NE"` (back on the N/S wall); `centre = true`
  (`offset = [dx, dz]`); `beside = "<piece>"`, `side = left|right|front|behind` (the piece's *own*
  left/right, backs aligned, same facing); `row = true` + `wall` + `count` + `spacing` (centred on
  `along`) or `from`/`to` (names `<name>_1`, `_2` …); `on = "<piece>"` (stands on its top, `offset`);
  `at = [x, y, z]` (the raw node position). Any piece: `yaw` (an extra turn of the relation's facing),
  `lift` (m above the floor, wall cupboards), `yaw_fix`, `allow_overlap = true`.
- **Scale:** `scale = 0.9` on a piece (uniform, default 1.0) fixes a generated model that came out a bit big or
  small; the box, wall/floor contact, overlap checks and plan use the scaled size. A top-level `[scales]` table (`model_name = 0.8`) sets it for every piece of that model; a piece's own `scale` wins.
- **Convention:** a piece's front is its scene's +Z; wall pieces face into the room. Many shared props
  are built facing −Z (reading chairs and armchairs, sofa_home): give them `yaw_fix = 180`; filing_cabinet
  and the kitchen units face +Z. Check the arrows on the plan.
Worked example: `places/b-placetest/placement.toml` (every relation once):
```toml
[[piece]]
name = "table"
scene = "res://assets/shared/props/reading_table_walnut.tscn"
size = [1.9, 0.75, 0.88]
wall = "N"
along = 0.1
[[piece]]
name = "chair"
scene = "res://assets/shared/props/reading_chair_walnut.tscn"
size = [0.484, 0.91, 0.536]
yaw_fix = 180      # built facing -Z
beside = "table"
side = "front"
yaw = 180          # turned to face the table
```

## Kit (`core/kit/`; read a script's header comment before first use)
| node | use |
|---|---|
| `Room` (`room.gd`) | `size` (interior), `thickness`, `openings`, `skip_walls`, materials, `trim_material`, `footstep` |
| `Stairs` (`stairs.gd`) | total `rise`, `run`; climbs toward −Z; the player and `walk` use its invisible ramp |
| `curved_stairs.gd` | helical stair: `inner_radius`, `width`, `sweep`, `mirror`; origin at the arc centre |
| `CSGBox3D` etc. | brushwork; `use_collision = true` for solid things; `metadata/footstep` on floors. A subtracting CSG needs a material or its cut faces are grey |
| `Fixture` (`fixture.gd`) | `panel`/`bulb`/`lamp`/`window`/`sconce`/`dome`; `flicker`, `hum`, `shadows`. `panel`/`dome` add a fill light unless `ceiling_fill = false`; `lamp` always draws a shade. A glow (sign, screen, stove): emissive material plus a bare unshadowed `OmniLight3D` |
| `door.gd` | hinged leaf: origin = hinge; solid part an `AnimatableBody3D` with `sync_to_physics = false`. Example in a join: `places/spike-modules/place.tscn`, `Join_hall-N_corridor-S/Leaf` |
| `light_switch.gd`, `note.gd`, `narration.gd` | [E] interactions; header comments show use |
| `ambient_zone.gd` / `indoors.gd` | room tone while inside / clears outdoor fog and weather inside a box |
| markers (`markers.gd`) | `kind` = `spawn` / `shot` / `waypoint` (`order`); `aim = true` + `aim_at` |

## Scale (metres)
Eye 1.62; door 1.0 × 2.1 (module sockets); ceiling home 2.5–2.8, office 2.7–3.0; corridor 1.2
home, 1.8–2.4 public; sill 0.9; desk 0.75, seat 0.45, counter 0.9. No unsupported step over
0.15 m. Hanging lights ≥ 1.85 m above any floor (they count as ceiling for `walk`).

## Things that bite
- `.tscn`: unique `ext_resource` ids, distinct from `sub_resource` ids; `position` +
  `rotation_degrees`, not matrices. `check` after every edit; it gives the line.
- Edit `place.tscn` by matching text (the Edit tool), never by line number: scaffold and your
  own edits shift lines.
- Moving a scaffolded instance: move its joins and markers too, or edit the layout and
  `scaffold --force` before any hand edits (that discards them).
- Library models are often variant *sets*, offset or mis-scaled: `./wander info` first.
- `walk` navmeshes visible meshes too: a decorative leaf or prop in a doorway gives `no_nav_path`.
- Never set `clearcoat_enabled`. Emission textures: `emission_operator = 1`.
- Every light whose range covers a pixel costs time. Module `lights` counts Fixtures (a panel is
  two lights): count before adding; `shadows = false` on fills.

### Generated set pieces

`assets/gen/arctic-b/` is a pack of 27 AI-generated furniture pieces (table with chair, armchair with
lamp, stocked shelves); see its `CATALOG.md` and `catalog.png`. They were made with `tools/gen3d/`
(GPT-image concept, then TRELLIS.2 on Modal, about $0.03 a piece when warm) and wrapped with
`./wander kit-wrap assets/gen/arctic-b`. Sizes and facing are approximate: check `catalog.png` and use
`scale` / `yaw_fix` in `placement.toml`. The trial that produced them, with costs and lessons, is in
`docs/fast-levels/b-trial/README.md`.
