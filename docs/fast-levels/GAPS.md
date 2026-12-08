# Fast-level gaps, consolidated (2026-12-07)

Merged from `places/{q-motel,q-island,mod-home,mod-inst,mod-cur,mod-road,mod-out-wip}/GAPS.md`. Each line:
gap · count (sources) · cost where stated · **status** with the file that proves it. Ranked by count, then cost.

## Parts (props, prefabs)
1. **Furniture/appliance props** (bed, nightstand, dresser, TV, reception counter, washer, fridge) · 3 (q-motel, mod-road, mod-home) · ~10 min CSG, 5 CSG nodes per washer · **partly**: `road_room`, `road_office`, `road_laundromat`, `home_kitchen` contain them; no standalone props in `assets/shared/props/`.
2. **Window glass/frame/view-through part** · 3 (q-island ×3, mod-home, mod-road) · **partly**: module windows are glazed (`*_night_pane`), the scaffold adds `SkyPortal`s, `facade.gd` has fake lit windows. A custom `Room` window is still a blank opening.
3. **Hinged door with frame** · 3 (q-island ×2, q-motel, mod-home) · 1 walk run · **partly**: the `Doorway` join owns casing and threshold; caps are fixed leaves (MODULES.md "Joins"). An opening leaf is a hand-built `door.gd` assembly (example in `places/spike-modules`). `door_slab.tscn` is still a centred slab.
4. **Street/lot props** (car, streetlight, parking bay, puddle, key board) · 1 (q-motel ×2) · ~15 min + 6 min on a puddle · **partly**: `porch_pad` lamp post, `lot_wet` ground (`assets/shared/environments/ground/`). No car, streetlight or puddle part.
5. **Signs with text / neon / flicker material** · 1 (q-motel ×2) · **partly**: `road_neon_*` and `road_sign_motel` in `modules/source/materials/`, facade `sign_text` (Label3D). No text-to-emissive helper.
6. **Jetty/sea props and distant silhouettes** (boat, lantern, barrel, buoy, far light) · 1 (q-island ×3) · **partly**: `out_jetty` (lantern, barrel, crate), `prefabs/outdoor/prop_rowing_boat.tscn`, Treeline `bank`. No distant buoy/light part.
7. **Theme props** (brass instrument, wooden barrel/keg) · 2 (q-island, mod-cur) · **partly**: `out_lookout` has a telescope; `wine_barrel_01` was downloaded to the library but no tinted shared barrel prop exists.
8. **TV static screen** · 2 (q-motel, mod-road) · **fixed by modules**: `modules/source/materials/road_static.tres`, CRT in `road_room`. (The `crt.tscn` keyboard trap is Traps #24.)

## Kit and tools
9. **Room has one material inside and out** · 4 (q-motel ×3, q-island, mod-out-wip, MODULES.md "Known limits") · CSG siding by hand plus a lost walk run · **fixed by the outdoor kit** for module groups: `[[facade]]` cladding (`core/kit/facade.gd`). **Partly** for custom `Room`s, which still have no outer material.
10. **Library models: unknown size and variant sets before download; no oversize warning** · 4 (mod-road, mod-inst, q-motel, mod-home) · **25 min** (mod-road) + 3 of 6 downloads wasted (mod-inst) + ~10 min (q-motel) · **partly**: QUICK.md "Things that bite" and `catalog --kind library` say "variant SETS: `wander info` first". `asset search`/`list` still show no size or set flag, and `check` does not warn about meshes over ~3 m.
11. **"Glow" / no-visible-source Fixture** (sign, TV, stove; `lamp` always draws a shade) · 3 (q-motel ×3, mod-road, mod-cur) · **addressed by the guide**: QUICK.md kit table ("emissive material plus a bare unshadowed `OmniLight3D`"). There is no `glow` kind in `fixture.gd`.
12. **`lights` metadata undercounts** (panel/dome = 2 Light3D; CRT carries its own Omni) · 4 (mod-inst, mod-road, mod-cur, mod-home) · **partly**: QUICK.md says panel/dome are 2 lights, and `fixture.gd` gained `ceiling_fill = false`. Module `metadata/lights` still counts Fixtures (`inst_corridor_corner` says 3; mod-inst counted 6).
13. **Round/polygonal rooms, towers, curved stairs** · 2 (q-island, mod-cur) · ~150 lines per module · **partly**: `cur_tower` module, and `curved_stairs.gd` is now in the QUICK.md kit table. No `PolyRoom` node.
14. **Rain** · 1 (q-motel ×3) · ~10 min of hand-written particles · **fixed by the outdoor kit**: `environments/night_rain.tscn` (Weather streaks), `wet` in `core/look/terrain.gdshader`.
15. **Terrain, vegetation, shoreline, water** · 1 (q-island ×2) · **fixed by the outdoor kit**: `terrain.gd` (island/field, water, grass, rocks), `treeline.gd`.
16. **Gable roof, eaves, soffit, fascia** · 3 (q-island, q-motel, mod-cur) · **fixed by the outdoor kit** outside (`facade.gd` gable/flat roof with eaves) and **by modules** inside (`cur_attic`).
17. **Per-node material UV scale/tint** (Carpet004 checker, Wood087 stripes) · 2 (q-island ×2, q-motel ×2) · **partly**: module palettes have ready rugs and floors (`home_rug_*`, `cur_rug_red`). There is no override on Room or CSG; copying the `.tres` is still the way.
18. **Scatter helper** (boulders/stacks along an edge or ring) · 1 (q-island) · most of one pass · **partly**: Terrain `rocks`/`grass` and Treeline scatter themselves. No general scatter.
19. **Module pre-check** (nav chokepoints inside a module; off-centre sockets pushing rooms into neighbours) · 2 (mod-cur, mod-road) · **partly**: the scaffold refuses overlaps (`tools/wander/scaffold.py`). No `modcheck` that bakes each module's nav from anchors to sockets.
20. **Ground slab under floors / lot step** · 1 (q-motel) · ~4 min · **fixed by the outdoor kit**: Terrain `pads` from module ground contacts.
21. **Clear fog inside one room** · 1 (q-island) · **fixed by the outdoor kit**: `Weather.indoor_fog` (OUTDOORS.md); every preset is a Weather.
22. **Island always centred on the origin; jetty pad blends grass under the deck** · 1 (mod-out-wip) · **fixed** (Terrain `center`); `pad_falloff` under jetties is still **open**.
23. Also open, each from 1 source: **`window` socket kind** facing an outdoor module (mod-road; MODULES.md "Known limits"); **per-tube flicker** (mod-inst); **`AnchorJoin<Socket>` override** for join shots (mod-home; `scaffold.py` still places them at 0.75 × depth); **`Indoors` is one box** (mod-cur); **Terrace/plinth node** with side and top materials (q-island; `out_lookout` and the facade plinth only cover their own cases). **Partly**: Treeline invisible at night with no horizon glow (q-motel ×2): re-checked 2026-12-07: `night_stars` had a black horizon (trees invisible); its horizon and fog colour were lifted to a faint blue glow and treeline silhouettes now read (`places/day-house-night`). `night_rain` still ends in a flat dark-brown fog band with no treeline: **open**.

## Traps (things that silently go wrong)
24. **`crt.tscn` keyboard**: floats when the prop is scaled; it has to be hidden with `[editable]` · 2 (q-motel, mod-road) · **open** (the prop is unchanged).
25. **Scaffold writes anchors into `place.tscn` once**: a later anchor edit needs `scaffold --force` · 2 (mod-inst, mod-road) · **partly**: QUICK.md covers moving instances, not anchor edits.
26. **Decorative door leaf or prop in a doorway gives `no_nav_path`** · 2 (q-island, q-motel) · 1 walk run · **addressed by the guide** (QUICK.md "Things that bite").
27. **Window `Fixture` sits outside module bounds**: a neighbour can swallow it, unchecked · 2 (mod-cur, mod-home) · **fixed (rule + check)**: MODULES.md "Windows" forbids sockets on a window wall and `modlint` warns (4 existing modules flagged, not moved).
28. **`Fixture bulb cord=0` → "Vector3 cannot be normalized"** · 2 (q-island, mod-cur) · ~3 min · **fixed** 2026-12-07: `fixture.gd` skips the cord mesh below 5 mm (a `bulb` with `cord = 0` loads with no error).
29. **Glossy black surfaces** (puddle reflecting an empty sky; metallic `arctic_fridge`/sink with no probe) · 2 (q-motel, mod-home) · 6 min · **partly**: the QUICK.md quality bar forbids glossy black slabs; there is no puddle part or probe advice.
30. **Waypoint anchor order** (`Waypoint`, `2`, `3`; extras make the walk detour) · 2 (mod-cur, mod-inst) · **fixed** 2026-12-07: `scaffold.py` `_waypoint_anchors` walks them in number order (`Waypoint10` last) and reversed when the route enters by a socket nearer the last one; MODULES.md states it.
31. **Stair risers 0.18 m stop `walk`** (nav climb 0.15, 0.05 m cells) · 1 (mod-cur) · **fixed** 2026-12-07: the walk now matches the player, who walks only the `Stairs` ramp: `stairs.gd` puts its visual steps in group `nav_skip`, which `harness.gd` leaves out of the navmesh (`_nav_parse_exclude`). Default 0.175 kept (existing places unchanged); proof `places/fix-risers018` (mod-cur with 0.18 m cellar risers) walks 4/4.
32. **Hanging fixtures count as ceiling for `walk`** · 1 (mod-cur) · **addressed by the guide** (QUICK.md "Scale": ≥ 1.85 m).
33. **ext/sub_resource ids mixed up by hand** · 1 (q-motel) · ~3 min · **addressed by the guide**.
34. **CSG subtraction cut faces render grey** · 1 (q-island) · **addressed by the guide** (kit table).
35. **`route` after `[[module]]` belongs to the module** · 1 (mod-out-wip) · **fixed**: `scaffold.py` rejects it, and QUICK.md says so.
36. **`out_porch` bounds overlapped its socket** · 1 (mod-out-wip) · **fixed**: `out_porch.tscn` `bounds_max.z = 0.6`.
37. **Navmesh "edge errors" after terrain changes** · 1 (mod-out-wip) · harmless · **open**.

## Docs
38. **Non-box room techniques** (L/T corridors from several Rooms, n-gon from CSG, attic headroom under a slope, a raised socket under a low ceiling, balustrade on a slope) · 2 (mod-inst ×2, mod-cur ×3) · **partly**: the modules exist as examples (`inst_corridor_*`, `cur_tower`, `cur_attic`, `cur_cellar`, `inst_stair_full`) and `railing.gd` is in `docs/recipes/structural-steel.md`. MODULES.md has no paragraph on them.
39. **Footstep metadata on CSG; `curved_stairs.gd` unlisted** · 1 (q-island) · **addressed by the guide** (QUICK.md kit table).
40. **`walk` over the 120 s tool timeout; `perf --only` syntax** · 1 (q-island) · ~1 failed call · **addressed by the guide** (rule 5: 600000 ms; "Things that bite").

## Round 2 (q2-* levels, built by `tools/quick/make.sh` with QUICK.md v1, 2026-12-07)
Sources: `places/{q2-motel,q2-island,q2-house,q2-house-ps1}/GAPS.md`. Count = levels that hit it.
R1. **`out_porch` 12 cm step blocks `walk`** (and may snag the player; still `stuck` in q2-house's final walk) · 3 (q2-island, q2-house, q2-house-ps1) · ~6–15 min each, hand-made ramps · **fixed** 2026-12-07: the player's capsule stops at the 12 cm edge (the navmesh was fine); `out_porch` has an invisible `StepRamp` over the step (SocketS `floor_rise = 0.12` for modlint). Proof: `places/q2-island-fix` (q2-island minus its two hand ramps) 7/7, `places/q2-island-scaffold` (fresh scaffold) 7/7, `places/q2-house-fix` porch leg ok, `places/mod-out` 6/6.
R2. **`stair_half` + `cur_attic` give `no_nav_path` when the stair joins `living.W`** (q2-house: ~35 min and ~10 walk runs over build and two polishes, still failing at the end; risers 0.14 and facades changed nothing). The same two modules joined at `hall.W` walk fine (q2-house-ps1), so it depends on the join, not the modules alone · 1 · **fixed** 2026-12-07. Cause: Godot's navmesh parser reads `MeshInstance3D`s whatever their `visible`; a Terrain-scattered `prop_rock_moss_a` hides five unused rocks of its model set, and one (rock10, 2.2 × 2.6 m, metres from the prop's origin) lay across the living/stair doorway. Nothing to do with the join or the stair. `harness.gd` `_nav_parse_exclude` now leaves hidden meshes out of the walk's navmesh. Proof: `places/q2-house-fix` (re-scaffolded `q2-house/layout.toml`) 4/6 → 6/6.
R3. **Terrain vs module height**: a jetty off a yard is buried or fronted by a cliff depending on island size/shore; ~6 draft renders; jetty still over grass · 1 (q2-island) · ~25 min · **open** (wants a landing/beach module or a lower-ground flag per footprint; cf. "Sunken modules" below).
R4. **Lot edge / horizon at night**: no car, road verge, streetlight or treeline that reads at night; builders made CSG cones and box cars that a reviewer called the worst thing in view · 1 (q2-motel, all 3 passes) · **open**.
R5. **Module touches not retextable without a copy** (fingerpost says LOOKOUT; study's green CoreLight; blue Barrel_02 in jetty and tower) · 1 (q2-island) · **partly**: copying the module works (MODULES.md); a module could expose text/colour as metadata.
R6. **Window light**: no sun-through-window at dusk (module windows are night panes; `window` Fixture pools a coloured blob on the floor) · 2 (q2-house-ps1, q2-motel) · **fixed** 2026-12-07: `DaylightWindow` in every windowed module (MODULES.md "Windows"); proof `places/day-house*`, pairs in `places/day-house/_shots/compare/`.
R7. **Missing props for domestic ideas**: dust sheets over furniture, coats on hooks, a cardigan, photo frames, a letter prop; CSG stand-ins were what every reviewer named as weakest · 2 (q2-house, q2-house-ps1) · **open**.
R7b. **Low sun does not reach module interiors** (a DirectionalLight through facade window cuts lit nothing; builders faked sun patches with additive or opaque floor quads) · 2 (q2-house, q2-house-ps1) · **fixed** 2026-12-07. Cause: facade cladding (or its opaque fake-window glass) covered every module window, and Weather switches its sun off while the camera's Indoors is concealed. Now the scaffold cuts real facade holes by day and each window carries its own sun spot (MODULES.md "Windows").
R7c. **Visible roof meshes near ceilings and shrubs block `walk`'s navmesh** · 1 (q2-house-ps1) · ~10 min · **open**.
R7d. **`Fixture bulb` cord (4 mm) vanishes under PS1** · 1 (q2-house-ps1) · **open**.
R8. **Out-of-module shells**: a stairwell and attic stacked behind a facade show bare untextured outer walls from the yard (the facade covers one rectangular group only) · 1 (q2-house) · **fixed** 2026-12-07 (guide): QUICK.md step 2 says stacked or out-of-rectangle modules get a second `[[facade]]`.
R9. **`out_tower` needs `metadata/nav_partition = 2` on the place root** for `walk`, added by hand · 1 (q2-island) · **fixed**: `scaffold.py` copies the smallest module `nav_partition` to the place root; proof `places/q2-island-scaffold` (fresh scaffold of q2-island's layout) walks 7/7 with the tower's three legs.
R10. **Label3D under PS1 depth snapping hides behind its board** unless ≥ 10 cm proud · 1 (q2-house-ps1) · **fixed** 2026-12-07: in `core/style/ps1/README.md`.
R11. **No static-hiss / car-pass sound loops** · 1 (q2-motel) · **open**.
R12. **Builder slips**: line-number `sed` on `place.tscn` after the header changed clobbered the root (q2-island); 16 render runs against a cap of 15 (q2-island, q2-house build) · **guide**: QUICK.md "Things that bite" already forbids line-number edits (checked 2026-12-07).

## Scaffold (proposals from the module QC pass, 2026-12-07; not implemented)
Each is small and keeps "scaffold writes place.tscn once"; numbers are where the cost showed up.
1. **Join shots land in furniture** (the camera goes 75% of the module's depth back from the socket,
   ignoring props). Proposal: a module may carry `AnchorJoin<Socket>` (eye position, e.g.
   `AnchorJoinS`); the scaffold uses it for `ShotJoin_<id>-<Socket>_*` and falls back to today's rule.
   `wander modlint` already warns about view anchors inside or just above furniture; give it the
   fallback camera position too so it can warn before any render.
2. *(Done 2026-12-07: `wander scaffold <slug> --markers`; shots the builder pruned stay pruned, hand-made markers are kept.)* **Editing a module's anchors needs `--force`.** Proposal: `wander scaffold <slug> --markers` rewrites
   only the `Markers` node (Spawn, waypoints, shots) from the current module anchors and the layout,
   leaving every other node of a hand-edited `place.tscn` alone; refuses if an instance's transform
   no longer matches the layout (then the markers would be wrong anyway).
3. **Socket x-offsets can push a neighbour into another module without warning.** The bounds overlap
   check catches it only when the two modules' boxes overlap; a neighbour that clips a third module's
   *keep-clear* side (window light, sign glow, porch) goes unseen. Proposal: modules declare
   `metadata/keep_clear = "N"` (sides, `wander modlint` reports them from lights and window fixtures
   outside bounds); the scaffold refuses a module whose bounds enter a 2 m slab beyond a declared
   keep-clear side of another module, and warns (not refuses) for any other side touched by a
   non-joined neighbour.
4. **No window convention.** A module can't tell a facade "there is a real window here", so facades
   cut nothing and window light is swallowed. Proposal: a `Window<Name>` Marker3D (same placement rule
   as a socket: centre of the opening's bottom edge on the outer face, −Z out) with `window_width`,
   `window_height` (sill = marker y); `facade.gd` cuts and frames it like a door socket; `keep_clear`
   is implied for that side. Facade `windows = [...]` in the layout stays for blank walls.
5. *(Done 2026-12-07: number order, reversed when entered nearer the last; see trap 30.)* **Walk order of several waypoints per module is undocumented** and fragile: today the scaffold
   visits `AnchorWaypoint*` in name order (`Waypoint`, `Waypoint2`, … ; `Waypoint10` sorts before
   `Waypoint2`), whatever socket the route enters by, so a stair entered from the top walks down to
   the first landing and back up. Proposal: order them by distance from the entry socket (the
   socket joined to the previous route module), and document it in MODULES.md (done there for the
   current behaviour).
6. **"capped socket … opens against" is noisy** (`places/mod-stone`: 4 warnings, none a mistake).
   It tests one point 30 cm outside each unused socket against the neighbours' *bounding boxes*, so
   (a) an L-shaped neighbour's empty corner counts (cloistera.N → crypt: the crypt's box covers
   ground beside its stairwell), (b) a fixed cap backed by a neighbour's solid wall counts, though that
   is just a blind door (cloisterb.W2, cloisterc.W1 → chapel; cloisterc.W2 → scriptorium), and
   (c) wall-less `open` sockets are called "capped" though they get no cap. Proposal: warn only when
   the point lies within 0.1 m of another module's *unused* socket (a missed join, the case it was
   meant for); otherwise print one quiet line per cap under `--verbose`, and call open sockets "open".
   A per-layout `blind = ["cloisterb.W2", …]` list could silence acknowledged ones.

## Ground and footsteps (from mod-stone, 2026-12-07; for the outdoor/Terrain builder)
- *(Resolved 2026-12-07 by the outdoor builder: `metadata/buried = true` + a `Ground*` contact at roof height, MODULES.md.)* **Sunken modules poke out of Terrain.** `stone_crypt` sits 1.4 m down (joined below the turret),
  but Terrain gives default ground at y −0.04 everywhere, so its roof stands out of the lawn and its
  lower S door (capped) opens into the hillside. Terrain needs a carve-style ground contact: a module
  (or the scaffold, from bounds) declares a `GroundCut` box/marker where the ground must sit at the
  module's roof or be cut away, and a `GroundContact` for doors that need ground at their sill. Not
  changed here; Terrain is the outdoor builder's.
- *(Resolved 2026-12-07: `core/audio/footsteps/stone/` added; the stone modules use it, and `modlint` now errors on unknown kinds.)* **No `stone` footstep kind** in `core/audio/footsteps/` (carpet, concrete, glass, grass, gravel, ice,
  linoleum, metal, snow, tile, wood). The stone modules use `concrete` (one `wood`); flagstone and stone stairs
  want their own set (CC0: Kenney's impact sounds or Freesound "stone footsteps").
