# Modules: the join specification

A **module** is a finished small scene in `assets/shared/modules/<style>/<name>.tscn` that
`wander scaffold` instances into a place. This is the contract between module authors and the
scaffold. Proven on `places/spike-modules` (2026-12-07). `wander catalog` lists the modules.

## Module scene
- Root: plain `Node3D` named after the file, no script, identity transform. Never `Place`. No
  `WorldEnvironment`, `Weather`, sun, ground, node named `Spawn`, or `markers.gd` markers anywhere
  inside: the place owns environment, sky, ground, spawn, shots and route.
- Origin: floor of the main level at y = 0 (centre of the main room is usual). Unit scale.
- Indoor modules: one `Indoors` box per interior (inside the walls), `AmbientZone` room tone, Room
  `footstep`. Outdoor modules: no `Indoors`; floor CSG with `metadata/footstep`.
- Root metadata, all read as text: `module_kind` (room | corridor | outdoor | stair), `style`,
  `indoor` (bool), `bounds_min` / `bounds_max` (Vector3: the OUTER box of walls, slabs and props,
  module space; everything but window/sign lights meant to sit outside), `lights` (the scene's real
  `Light3D` count, **≤ 3**: a panel or dome Fixture is 2 (its spot plus a hidden, unshadowed ceiling-fill omni; `ceiling_fill = false` drops the fill and counts 1), `crt.tscn`
  adds 1), `summary` (one line). `frame_ms` (worst showroom view, Intel 1600×900 medium) is written by
  the QC pass, as a reference note.
- Check with **`wander modlint <name>`** (no render, ~1 s per module) before the showroom: no
  errors. It catches wrong light counts, geometry outside bounds, sockets off the outer face, missing
  room tone/footsteps, clearcoat, props offset from their node (Sketchfab models often sit metres
  away: `wander info` prints the offset; wrap the instance in a `Node3D` placed where the prop
  stands), and warns about keep-clear sides and cameras inside furniture.
- Modules ship **uncapped**: every socket opening is open in the module file.

## Sockets
- A plain `Marker3D` child of the root named `Socket<Name>`, authored with `position` and
  `rotation_degrees = Vector3(0, yaw, 0)` only. Any position and yaw; there is no grid.
- At the centre of the doorway's bottom edge **on the module's outer wall face**, −Z pointing out.
  N wall of a Room of interior depth D and thickness t: `(x, 0, -(D/2 + t))`, yaw 0; S: yaw 180;
  E: yaw −90; W: yaw 90.
- Metadata: `socket_kind` (`door`), `socket_width` (1.0), `socket_height` (2.1), `wall_depth`
  (the module's wall thickness there; **0.15** for walled modules: set Room `thickness = 0.15`,
  its default is 0.2; 0 for a wall-less outdoor edge).
- The wall: a Room opening of exactly `socket_width × socket_height`, `frame: false` (the join owns
  the casing). Keep the opening's edge ≥ 0.15 m from an inside corner and the ceiling ≥ 0.15 m above
  its head. Room `frame_width` stays 0.07 (its baseboards leave exactly that gap for the casing).
- **Socket at another height** (stairs): socket y = that floor's height, and the Room opening's
  `sill` = the same height measured from **that Room's own floor**. The wall below the sill is the
  floor of the reveal; the landing inside must reach the wall's inner face.
- **Stairs and `walk`** (tested 2026-12-07): use kit `Stairs` (its invisible ramp makes any riser
  walkable; 0.18 m risers pass at any height). Hand-built CSG steps need risers ≤ 0.15 m. `walk`
  bakes visual meshes too, so a hung bulb, pendant or cord < 1.85 m above any floor, stair or landing
  under it blocks the route (the player walks under it, the navmesh doesn't).

## Joins
- Kinds equal, widths and heights within 1 mm. Placement: `T_B = T_A · S_A · Ry(180°) · S_B⁻¹`
  (S = the socket's local transform; yaw-only, translation includes y). The scaffold re-checks
  that the two sockets coincide (1 mm, 0.1°) and refuses a socket joined twice. Layouts are trees:
  no loops.
- The wall between two modules is **two module walls back to back** (0.30 m reveal). This is not the
  kit's single shared wall (`room.gd` adjacency); modules never `skip_walls` toward a socket.
  Floor and ceiling slabs end at each module's outer face, so floors meet edge to edge.
- **Casing material**: root metadata `casing_material = "res://….tres"` (default: the layout's
  `trim`, painted white). Each half of the reveal takes its own module's casing (the Doorway's
  `trim_material` / `trim_material_out`); a wall-less side shares the walled module's; caps use the
  module's own.
- **Cap look**: root metadata `leaf_material`, `knob_material` (the closed cap door; default the
  layout's leaf and a brass knob), `plug_material` (a `plug` cap's fill; default the casing: set it
  to your wall material for a blank wall) and `cap_leaf = "plug"` to make every cap of the module a
  blank wall (a layout's per-socket `caps = { E = "fixed" }` still wins). Vertical boards:
  `materials/stone_door_planks.tres`.
- **The join owns casing, threshold and leaf**: one `Doorway` (`core/kit/doorway.gd`) under the
  place's `Joins` node at the socket. Jambs and head line the whole reveal and stand 2 cm proud of
  both exposed faces; a 12 mm threshold covers the floor seam. Clear passage **0.976 × 2.076 m**
  above the threshold. A hinged leaf is a `door.gd` assembly added by hand as a child of the
  `Doorway` (example: `places/spike-modules`, `Join_hall-N_corridor-S/Leaf`).
- **Unused sockets are capped by the scaffold**: a `Doorway` child of the instance named
  `Cap<Name>`, `depth_out = 0`, `leaf = fixed` (a closed door that does not open; `plug` fills it
  instead). Wall-less sockets get no cap. The scaffold warns when a cap opens against another module.
- Overlap: the transformed `bounds` (world axis-aligned, so conservative for yaws that are not
  multiples of 90°) of each pair, each shrunk 5 mm, must not intersect.

## Markers: anchors, not shots
- Modules hold **anchors**: plain `Marker3D` (no script, so the harness never sees them) named
  `Anchor<Name>`, `position` only, plus `metadata/aim_at` (module space) for views.
  `AnchorWaypoint` (required; on the floor, inside the main space; more as `AnchorWaypoint2`…,
  walked in number order (`Waypoint`, `Waypoint2`, … `Waypoint10`), reversed when the route enters
  by a socket nearer the last one, so a stair entered from the top walks down),
  `AnchorView<Name>` (eye height 1.62).
- The scaffold writes the place's own `markers.gd` markers under `Markers`, positions and aims in
  place space: `Spawn` (first route module's waypoint, facing the next join), `<Anchor>_<id>` waypoints
  (e.g. `Waypoint_hall`; `order` = route position), `Shot_<id>_<View>`, and `ShotJoin_<id>-<socket>_<other>` from both sides
  of every join. Ids are `[a-z][a-z0-9]*`; every name is checked unique.

## Layout file (`places/<slug>/layout.toml`; reference only after scaffolding)
```toml
title = "…"   ;   look = "dusk"            # core/look preset, copied to look.tres
route = ["porch", "hall"]       # optional, default module order; top-level keys go ABOVE any [table]
[ground]  material = "res://…tres"  y = -0.1  size = 60  footstep = "gravel"     # optional
[sun]     pitch = 9  yaw = 140  color = [1, 0.72, 0.5]  energy = 0.7             # optional
[[module]]  id = "porch"  scene = "source/porch_pad"           # first: at origin (or at/yaw)
[[module]]  id = "hall"   scene = "source/room_square"  join = "S porch.N"   # my S to porch's N
            caps = { E = "plug" }                               # optional, default "fixed"
```
(In TOML a key after `[[module]]` belongs to that module; the scaffold refuses a module with `route`.)
A room hung on a corridor's **side** socket extends both ways along the corridor; if it is longer
than the corridor's remaining length it runs past the corridor's end into the next module. Stagger
side sockets (or check `wander plan`) before relying on the overlap refusal alone.
`scene` is a name under `assets/shared/modules/`, `./file.tscn` in the place folder, or `res://…`.

## After scaffolding
`place.tscn` is the only authority; `scaffold` refuses to overwrite it without `--force`. Instances,
their caps, joins and markers are separate nodes: **to move an instance, move its joins and
markers with it** (or edit the layout and re-scaffold with `--force` before any hand edits).
Refining one instance keeps every transform (done in `places/spike-modules`):
```
mkdir places/<slug>/modules && cp assets/shared/modules/source/room_square.tscn places/<slug>/modules/office_study.tscn
# edit the copy (materials, props, lights); leave its Socket* and Anchor* nodes unchanged
# place.tscn: add [ext_resource type="PackedScene" path="res://places/<slug>/modules/office_study.tscn" id="m_office_study"]
# place.tscn: on [node name="office" …] change instance=ExtResource("m_room_square") to "m_office_study"
./wander check <slug> && ./wander walk <slug> && ./wander shots <slug> --draft   # caps stay: they are children of the instance
```

## Frame time (measured 2026-12-07, Intel UHD 630, 1600×900, medium)
The cost is per pixel (half the render scale halves the frame), not draws. What the scaffold now
writes on every place root, each measured in the same run on the worst showroom views:
- `vfog_grid = Vector2i(64, 64)` (core/place.gd): the project's 96×96 froxel grid costs 7–8 ms more
  per view in every `look`-based place (a Weather already sets 64). Fog looks the same.
- `shadow_filter = 1` (soft shadows "very low" instead of "low"): 3–5 ms where shadowed lights are
  in view; edges a little crisper. Hard (0) gains nothing more.
- `ModuleLights` (core/kit/module_lights.gd): shadows fade beyond 6 m from the camera: 0–1.5 ms.
For authors: a **shadowed omni (bulb, lamp) costs ~2.4 ms wherever it is in view**, including a
neighbour's seen through a door; a shadowed spot ~0.5 ms. One shadowed omni per module; the rest
unshadowed with ranges that stay near the room (`modlint` warns when an unshadowed light reaches
> 3 m past the bounds: it leaks through walls and costs per pixel there). With every light off a
view still costs ~25–30 ms (opaque pass, SSAO, glow, tonemap/FSR, fog): that is the floor.

## Windows (day, dusk and night from one module; 2026-12-07)
Every framed window gets a `DaylightWindow` node (`core/kit/daylight_window.gd`) as a **root child
named `Daylight<Wall>`**, at the centre of the glass with -Z pointing into the room (n wall: yaw 180,
s: 0, e: 90, w: -90), `size` = the opening. Paths are relative to the module root: `night_only` (the
moon/streetlight `window` Fixture, opaque night pane objects), `panes` (night panes: clear glass by
day; `day_pane = null` keeps stained glass and only stops it casting shadows), `lamps_off` (lamps
switched off by day, on again at night), `glow_off` (lamp models whose emissive shade goes dark with
them; a Fixture's own bulb is dimmed too, also under PS1). By day it also raises the room's `Indoors`
exposure (2.0), gives it sky ambient (`room_daylight`), and grows its probe box so walls and floor take
the indoor ambient (the probe's 0.25 m blend edge otherwise gave them full outdoor ambient: flat light);
day panes get a pale sky veil, so the window is the brightest thing in the room. It reads the place's
Weather at load: night looks (`indoor_light_energy` < 0.17) change nothing, pixel for pixel; day and dusk
add a shadowed sun spot through the opening when the sun faces it (a shaped patch with muntin
shadows; also in PS1), a faint shaft scaled by the look's haze, and an unshadowed sky wash (an omni just inside the glass, steep fall-off). The scaffold
cuts real facade holes over these windows under day/dusk presets only. `WANDER_DAYLIGHT=0` turns
it off for A/B shots. Covered: `home_*` (living, kitchen, bedroom, bathroom), `cur_*` (attic, study,
workshop, tower), `road_*` (diner, laundromat, office, room), `stone_*` (chapel, scriptorium,
turret). `inst_*` and `stn_*` have no framed windows.
- **No socket on a window wall** (modlint warns): a neighbour joined there covers the window and
  swallows its outside `window` Fixture (GAPS Trap 27). Existing offenders: `cur_attic` N,
  `road_diner` S, `road_room` N, `stone_chapel` W: cap those sockets or accept a dark window.
- A window behind a facade must be on the facade's envelope; a recessed module (an L-shaped house)
  needs its own `[[facade]]`, or it looks onto the facade's inside (the scaffold warns).

## Known limits
- Exterior faces are the module's interior wall material (Room has one wall material); seen from
  outside, give the group a `[[facade]]` (addition below).
- A wide room's outer wall stays visible past a narrow neighbour from outside; fine indoors.
- Yaw-only, tree-only layouts; overlap is AABB, so 45° joins may be refused.

## Addition (2026-12-07): outdoors — `open` sockets, ground contacts, environment, terrain, facades
Proven in `places/mod-out` (layout there). Indoor modules are authored exactly as before.
- **`open` socket**: an edge of walkable outdoor ground with no wall or head. `socket_kind = "open"`,
  `socket_width` = the path width (**2.0** standard), `socket_height = 0.0`, `wall_depth = 0.0`. Same
  placement rule (centre of the edge at its floor height, −Z out). `open`↔`open` joins get **no
  Doorway** (the scaffold writes only the transform and the ShotJoin markers); unused ones stay open
  (the path just meets the terrain). Outdoor-to-building joins stay `door` with `wall_depth 0` on the
  outdoor side; the scaffold puts a `SkyPortal` (VisibleOnScreenNotifier3D, group `sky_portals`) on
  every indoor↔outdoor join, so from a room you can see out of, Weather keeps the outdoors drawn
  (`Indoors.concealed()` is false while any portal is on screen; places without portals unchanged).
- **Steps the player meets**: the player's capsule stops at a 12 cm edge (out_porch, q2-house). Put an
  invisible `StaticBody3D` ramp (convex shape) over any visible step or kerb on the route, as
  `out_porch`'s `StepRamp` does; if the ramp starts at a socket, give that socket
  `metadata/floor_rise` (m) so `modlint` accepts the higher floor 0.35 m inside.
- **Ground contacts**: `Marker3D` children named `Ground<Name>` with `metadata/ground_size =
  Vector3(w, 0, d)`: the terrain is held at the marker's y over that rect (module space, axis
  aligned) and blends back over a few metres. Without any, the scaffold uses the module's bounds
  footprint at y −0.04 (right for rooms). Declare them for outdoor modules (a stoop, each landing of a
  slope path, only the land end of a jetty). `metadata/no_ground = true` on the root: no contact.
  **Buried modules** (a crypt, a cellar): root `metadata/buried = true` and one `Ground*` contact at
  roof height over the footprint (stone_crypt: `GroundBuried` at y 2.45). The scaffold cuts a Terrain
  `hole` over the bounds and holds the ground at the roof all round, so the roof is a flush stone
  slab in the grass and taller parts (its stairwell head) stand up as a small entrance; lower doors
  open into earth (cap them). A grassed-over mound does not work beside a ground-level door: the 1 m
  terrain grid ramps through the doorway (walk fails).
- **Light volumes**: a beam, glow card or light shaft that may leave the bounds (out_tower's beams):
  `metadata/light_volume = true` on its node or a parent; `modlint` then skips it like a Fixture.
- **Walk partition**: a module whose stair turns over itself (out_tower) sets root
  `metadata/nav_partition = 2`; the scaffold copies the smallest such value to the place root.
- **Outdoor module rules**: root `indoor = false`, no `Indoors`; floors are CSG with `use_collision`
  and `metadata/footstep`; masses go 0.3–1 m below their ground contact (a plinth) so relief never
  shows a gap; ≤ 2 lights, unshadowed (they are seen from afar, where every lit pixel costs).
- **Layout lines** (`wander scaffold`):
```toml
environment = "foggy_island"   # assets/shared/environments/<name>.tscn: sky, sun, fog, rain, bed; replaces look/[sun]
                                # PS1: "ps1_dusk_meadow" etc. (assets/ps1/environments/), or any res:// path
[terrain]                      # core/kit/terrain.gd; material/footstep/shape default from the preset
size = 120  shape = "island"  island_radius = 26  water = true  water_level = -0.8   # any Terrain property
[[facade]]                     # core/kit/facade.gd around a rectangular group of modules (yaw multiples of 90)
modules = ["hall", "corridor", "office"]   material = "res://…/WoodSiding009.tres"   roof = "gable"
sign_text = "KEEPER'S HOUSE"   chimney = [0, -9]   windows = [{ wall = "e", at = -1.6, w = 1.0, h = 1.3, sill = 0.9, lit = 0.0 }]
```
  The facade's door cuts are written by the scaffold from the group's sockets on its envelope (joins
  to modules outside the group and caps); recessed sockets are warned about and left uncut.
