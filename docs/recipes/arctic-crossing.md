## Arctic Station: the short crossing (47 m over the crevasse, 2026-12-06; retired 2026-12-10)

- **Retired.** The station now has only the long line (next section), which took over `wings/crossing.tscn`.
  The short wing, its generator `places/as-crossing/author_crossing.py` and dev place are in git ref
  `refs/backup/pre-fold-2026-12-10`. The lessons below still apply to the long line. Its near end hung off one
  number, `NEAR_DOCK_FACE`; heights off `CAR_Y` (car floor, +0.8824 since observatory v2); the long line kept both.
- **Dim cabin inside a moving, thin-walled car:** `Indoors` blends its ambient out over 0.25 m, so sized to the
  cabin it barely reaches the walls (the cabin stays as bright as the snow), and oversized it blacks out the
  car's outside. Add a second `ReflectionProbe` child with `blend_distance` 0, `interior` true, box just inside
  the shell's inner faces, `ambient_mode` 2 (colour) at low energy. Both move with the car; Weather's cull boxes
  follow a moving `Indoors` (they refresh from `global_transform`).
- **Shots from inside a moving car:** a dev-place node that reads `CROSS_P` and sets the car's `progress`,
  `position = _origin + travel * p` and `_set_gate(0)`, synchronously in `_ready` (an await lets the harness
  read the marker transforms before the car moves). See `places/arctic-station/car_pose.gd` (the station's `CarPose` node).
- **Rim/snowfield seam (white line where the crevasse rim meets the snow):** the rim's outer edge is at y 0
  and the snowfield rolls and sinks below it, so you see under the rim. Add a Snowfield `flat_areas` rect 3 m
  larger than `rim_rect()` all round, plus a skirt of thin tilted snow boxes under the rim edges (`RimApron`).
- **Crevasse pinched ends show a white slit** (kit gap): plug each end with an ice box above y −8 and a dark
  box below (`EndPlugs`). A cap in `ice_crevasse.gd` would be better.
- **Frost on glass:** an alpha quad just inside each pane, texture from `materials/cr_textures.py` (frost grows
  in from the edges, heavier at the sill). Lit, cull disabled, so it catches the cabin light.
- Ride sound and light (`wings/crossing_ride.gd`): wind and hail follow `pow(sin(pi*progress), 0.6)` with
  noise gusts; cabin light sags via the Fixture's `_set_power` (setting `energy` rebuilds the fixture).
- Materials: `cr_girder.tres` (albedo 0.44: lighter girders vanish in the storm), `cr_concrete`, `cr_rail`,
  `cr_galv` (all used by the long line), and `cr_marker_lamp`, `cr_frost`, `cr_grime` (decal), unused since the fold.


- **Crossing addendum (2026-12-06): `walk` after a rail-car ride.** The harness re-bakes the navmesh after each
  ride but waits two frames; Godot 4.7's async navigation iterations need ~10–14, so the next leg is planned on
  the old mesh (car still at the other dock) and fails `no_nav_path`. Until the harness waits for the
  iteration id, put `places/as-crossing-v2/nav_sync.gd` in your dev place (turns async iterations off).


## Rail line along the crevasse (`wings/crossing.tscn` via `places/as-crossing-v2/author_crossing_v2.py`, 2026-12-06)
- Built as "v2" (`wings/crossing_v2.tscn`, station `arctic-station-v2`) beside the short crossing; since 2026-12-10
  it is the only line and writes `wings/crossing.tscn`. The ride-sound nodes (task M) that were added to the wing
  by hand are now written by the script too, so re-running it is safe.
- **A long curved crevasse:** `places/arctic-station/wings/cr_rift.gd` (@tool) takes control points (x, z, width) on a
  Hermite centreline in z, plus `bands` (Rect2s). It builds smooth-normal ice walls (normals computed over the whole wall
  before it is split into 30 m `section`s, so the culled sections show no seams), broken lips, lobed cornices and snow
  rims that fill each band out to its straight edges, set onto the Snowfield's real ground there (`ground_at`, so
  the horizon sink outside flat areas is followed), with aprons under every end row no neighbouring band continues. The place's
  Snowfield `holes` must equal the bands. The generator writes them to `rift.json`, growing the narrower band 0.1 m into
  its neighbour so that no two holes share a grid line.
- **Ice that keeps its depth in a storm:** `cr_ice_rift.gdshader` writes its own `FOG`. `cr_rift.gd` copies the live
  Environment's fog settings (depth, height and volumetric) into uniforms every frame, so gusts follow, and the part of
  each ray below the lip uses thinner, bluer "chasm air". A FogVolume with negative density can't do this: it lowers
  extinction but never removes in-scattered light. Depth also darkens the ice through `AO`/`AO_LIGHT_AFFECT`, driven by
  vertex `COLOR.g`.
- **Lights that read at 150–300 m in storm and at night:** (since 2026-12-07 `props/fr_beacon.tscn` itself uses it, cool
  cyan (0.15, 0.8, 1), energy 4, ring_dark 0.4, min_angle 0.02, fade 500 m; `StationBeacons` in the master adds three on
  the library vault) `materials/cr_far_halo.gdshader` is `fr_beacon_halo`
  plus `min_angle`. Beyond the distance where the quad would subtend less than `min_angle` (radians), it grows to keep
  that angular size. Set `quad_size` to the mesh size. It blends premultiplied, so the glow adds while `ring_dark`
  (with `ring_inner`/`ring_outer`) darkens a ring around it. An additive blue-white glow alone vanishes against a pale
  daytime storm, but a dark ring around a saturated cool core still reads there. Base beacons: cyan (0.15, 0.8, 1),
  energy 4, ring 0.4, angle 0.02, quad 2.4, fade 500, near_fade 30. They are faint in lull, readable in storm, and
  clear at night. The real ones are the shared `props/fr_beacon.tscn` (these numbers) and the master place's
  `StationBeacons`; as-crossing-v2's `BeaconStudy` nodes are dev stand-ins only. Guideway lamps: blue-white (0.78, 0.9, 1), energy 0.5, no ring, angle 0.008, quad 1.2, near_fade
  14, every 24 m.
- **A lull on cue without touching the Weather kit:** `wings/cr_ride_lull.gd` lowers the top of `Weather.gust_range`
  toward 0.12 once the car passes progress 0.55 on the way out. It holds while docked and eases back on the return. It
  changes no state, so `change_only_when_unseen` doesn't gate it, and it does nothing while `gust_pin` is set (shots).
- **Night through faint glass:** an unshaded pane at alpha 0.07 with a pale albedo adds a fixed ~0.1 linear grey,
  invisible by day but ~95/255 against a black night: the whole window reads as a grey card. Keep the albedo dark
  (≈0.06) at that alpha. The rail car prop's `Laminated_glass` now uses (0.06, 0.07, 0.07, 0.07).
- **Window views from a rail car:** the car's side sill (+0.60) hides ground nearer than about 4 m from a standing eye,
  and the end bulkheads are opaque. Keep the rim 3.5–5.5 m off the line where the chasm should fill a side window, and
  put lamp heads inside the window band (car floor +1.5..+2.9). Use MultiMeshInstance3D for ties, ribs, snow poles and
  fence slats (a `buffer` of 12 floats per instance, written from Python): one draw call per kind.
