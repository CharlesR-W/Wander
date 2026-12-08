## Landmarks: exterior-only destinations for big landscapes (2026-12-07)
Prefabs in `assets/shared/prefabs/landmarks/` (`./wander catalog --kind props` lists them with size and
summary). Each is something you see from 300-400 m, walk to, and walk round: no interiors. Showroom:
`places/landmarks-show` (one landscape, every landmark on its pad, shots `Lm<Name>Far/Mid/Near` from
~300 m, ~40 m and ~5 m). Placing one: `[[prop]] scene = "res://assets/shared/prefabs/landmarks/<name>.tscn"`,
`pos = [x, y, z]` at the flat ground, `yaw`; give the terrain a flat pad of the root's `metadata/pad`
(w x d m; in a landform script: blend `h` to a level within that radius, see the showroom's
`terrain/landform.py` SITES) and keep scatter off it (`[[scatter]] avoid`). Bases go ~0.5 m below y 0.

**How they're built.** One generator per landmark (`generators/gen_<name>.py`) on `generators/lmkit.py`
(meshkit underneath): the same build function makes the near mesh (library world-triplanar materials,
one surface per material) and a far mesh (fewer segments, no small detail) that lmkit merges into ONE
surface with a tiny palette texture of each material's mean albedo (`far_tint` per key to match the lit
near look), so far = one draw. Colliders, extra parts (`L.add_part`, e.g. spinning sails) and nodes
(`L.add_node`) are added before `L.write(summary, pad)`. Re-run the generator after editing it, never the
OBJ. Root metadata: summary, size, pad, tris, tris_far, draws, radius.
- **Near/far switch** (`landmark.gd` on every root): `Far` is the visibility-range parent (HLOD) of
  everything under `Near`, so both switch on one distance (`near_end`, default 150 m, 20 m dithered
  margin) and never leave a gap; `FarExtra*` children (moving far parts) get Far's range; subtrees with
  metadata `light_volume`/`lm_always` (out_tower's beams) stay at every distance. Works on instanced
  modules and glTF sets too (lm_lighthouse_small, lm_fort). Checked with 140/165 m view pairs: no visible pop.
  The distance is to Far's AABB centre, so a lopsided landmark switches a little early on one side.
- **Spinning parts:** a pivot Node3D whose local Y is the axle, a child with
  `assets/shared/modules/source/out_tower_beam.gd` (`degrees_per_second`), near copy under `Near`, far copy
  under a `FarExtra*` root child at the same speed (they stay in phase). Moving parts must not use
  world-triplanar materials. Blinking beacons: `prefabs/outdoor/blink.gd` with `lamp` only (emissive); declare
  `node_paths=PackedStringArray("lamp")` on the node or `lamp` stays null and nothing blinks.
- **Beacon halo** (`landmarks/beacon_halo.tscn`, shader `beacon_halo.gdshader`): a camera-facing additive
  glow quad for a small lamp, ~1 m across close up and never under 0.015 rad (~13 px of a 900 px view; the
  bright core ~4 px) far away, so a red beacon still reads as a dot from 500 m at night. Instance it as a child
  of the blink.gd node and it pulses with the lamp (`beacon_halo.gd` reads the lamp's emission; blink.gd
  unchanged); elsewhere it glows steadily. No light, one tiny transparent draw; fog-disabled (fog on an
  additive quad adds a grey square), dimmed by `fade_dist` instead. In daylight it shows as a soft red dot,
  not a blow-out. Used on lm_radio_mast and lm_wind_turbine; change `tint` for other colours.
- **Reusing a glTF set** (lm_fort): one instance of the set per piece, all other pieces hidden with
  `[editable]` overrides, moved/turned so the piece's footprint lands where wanted (`place()` in
  gen_fort.py reads the set's node offsets and bounds from the .gltf).

| prefab | what | source | tris near / far | pad (m) | finder |
|---|---|---|---|---|---|
| `lm_lighthouse` | tall coastal lighthouse, 27 m to the vane: white-rendered tapering round tower on a stone plinth, dark corbelled gallery + railing, iron lantern with black dome, small windows, door shut, lean-to oil store on -X | generated (PaintedPlaster017 tinted, old_stone_wall, Concrete046, chapel slate) | 5.1k / 0.76k | 12 x 12 | lit glazing (emissive, drawn at every distance) + two sweeping beams + 1 unshadowed glow light |
| `lm_lighthouse_small` | the old squat octagonal rubble lighthouse 6.9 x 10.3 m (out_tower module; instance out_tower.tscn itself for its interior) | out_tower module (+ generated doors, far mesh) | module + 120 / 184 | 12 x 12 | lantern glow (1 unshadowed light) + sweeping beams |
| `lm_fort` | old coastal fort: round gun tower 15.8 x 13.5 m + two 15 m curtain walls, rubble | Poly Haven modular_fort_01 (CC0, downloaded) + generated rubble/far | 15.0k / 0.85k | 36 x 36 | none |
| `lm_standing_stones` | stone circle, 13 grey slabs 3-7 m on a 13 m ring (6.4 + 7.0 m entrance pair, a 5.2 m stone opposite), 5.2 m outlier, fallen stones; far slabs 20-35 % fatter so they don't break up at 300 m | generated (rock_face_02, tinted grey) | 4.0k / 0.84k | 32 x 48 | none |
| `lm_stone_bridge` | three-arch rubble road bridge, 54 m, walkable gravel deck; origin = deck at the abutments | generated (old_stone_wall, stone_ashlar_dark, gravel) | 1.0k / 0.26k | two 8 x 8 at x +-25, y 0 | none |
| `lm_shipwreck` | 22 m wooden schooner hull heeled on a beach, keel 0.75 m in the sand; bare frames aft: floor timbers + keelson, bent tapering double futtocks following the hull section, snapped at different heights (lower toward the transom), a few broken stringers; mast stump | generated (Wood090A, UV-mapped along the strakes) | 7.3k / 0.81k | 26 x 12 | none |
| `lm_windmill` | English tower mill, tarred brick, white cap, turning lattice sails (22 m) | generated (brick_wall_001, WoodSiding009, ...) | 5.7k / 1.6k | 24 x 24 | one lit window (emissive) |
| `lm_wind_turbine` | 3-blade turbine, 80 m hub, 90 m rotor turning at 12 rpm | generated (flat colours, Concrete046) | 7.0k / 1.2k | 30 x 30 | blinking red nacelle lamp (emissive) + beacon halo |
| `lm_radio_mast` | guyed red/white lattice mast 55 m, guys to 32 m, equipment hut | generated (Concrete046/048, flat paint) | 7.5k / 0.37k | 20 x 12 (anchors on the slope) | red top beacon (unshadowed emissive, on 2.4 s of every 3) + beacon halo (reads from 550 m at night); two lit hut windows (-X, +Z) + door lamp |
| `lm_barn_silo` | timber barn 22 x 11 m + 17 m concrete silo, apron | generated (WoodSiding009 rotated, CorrugatedSteel009, Concrete048) | 8.1k / 0.68k | 38 x 26 | one lit window (emissive) |
| `lm_chapel_spire` | stone parish church 27.6 x 22 m, west tower + octagonal spire to 25 m, chancel, headstones; front (-Z) = tower door | generated (old_stone_wall, RoofingTiles013B, stone_ashlar) | 5.3k / 0.68k | 22 x 34 | one lit nave window on +X (emissive) |

**Gotchas.** A blinking lamp is caught dark in some stills (the harness clock runs on through the shots):
give a beacon a long on-time if a still must show it. A 10 m lighthouse or a 6 m standing stone is a few pixels at 300 m, and into a golden-hour
sun everything low dissolves: put small landmarks on rises, and choose far views with the sun behind
the camera (from the west in `vista_golden_hour`). A lit window reads as a blown white square in
daylight: keep emission energy under ~2. Shots need line-of-sight checks over the height map: a glen or
a cliff hides a landmark that the plan says is 300 m away (the showroom's bridge is only seen from
~230 m, the glen's longest sightline).
