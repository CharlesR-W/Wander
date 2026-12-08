# Deep forest kit: giant trees, canopy, dapple, fallen-trunk bridge, understory (2026-12-07)

Being inside an ancient broadleaf wood on the Intel budget, leaning fairy-tale (the premise is
`places/adv-forest/concept/dream-forest-*.png`). A few hand-placed giants carry the near view; the
wood beyond is a few cheap MultiMeshes of forking, leaning trunks lost in fog; the roof is two leaf sheets
domed into tree crowns, opening along the crown boundaries, never real leaves overhead; sunlight is faked with cookie spotlights and additive shaft cards.
Showroom: `places/forest-show` (a ravine with a stream and step-fall, the trunk bridge, a giant with a
spiral stair, door and lanterns, a sunlit clearing; `walk` 28/28 legs ok). Stairs, doors and lanterns are
in [forest-dwelling.md](forest-dwelling.md). Prefabs are in `assets/shared/prefabs/forest/`
(listed by `./wander catalog`), scripts in `core/kit/forest/`.

## The pieces
| node / prefab | what | origin and key exports |
|---|---|---|
| `GiantTree` (`giant_tree.gd`) | one giant broadleaf: fluted, burled trunk with buttress fins and surface roots, limbs with sub-branches, leaf-clump cards (lobed, dark at the heart and from below), a top that forks into `leaders` and thins into the canopy (no trunk end shows), mossy bark (moss climbs from the ground and runs down the furrows); trimesh collider, footstep wood, joins `soundscape_trees` | origin = trunk axis at ground; `snap` drops it onto the Terrain (lowest of 9 samples). `height` 30, `radius` 1.8 (0.75-2 m, so 1.5-4 m across), `taper`, `flare`, `buttresses`, `buttress_reach`, `buttress_height`, `roots`, `root_length`, `limbs`, `limb_height` (m above ground), `limb_length`, `limb_rise`, `fork_height` (-1 = a third of the way from the highest limb to `height`), `leaders` 2, `clumps_per_tip` 2, `clump_size`, `clumps_along` 3, `crown_clumps` 6 (leaf cards cost overdraw: ~45 clumps a tree at these defaults, was ~72), `gnarl`, `lean`, `lean_dir_deg`, `keep_clear` (PackedVector2Array of degree ranges with no buttress/root: the door and stair side; angles CCW from +X, 90 = -Z), `limb_avoid`, `limb_collision`, `seed` |
| `ForestCanopy` (`forest_canopy.gd`) | the roof: `layers` leaf sheets (alpha-scissored, one draw), a solid leafy mass (no sky speckle) whose openings follow tree crowns (`textures/canopy_crowns.png`, crowns ~14 m): cracks and holes along crown boundaries ("crown shyness", `gaps`), edges broken into single leaves; sheets domed up under each crown, heavy masses hanging from the lowest sheet, round `clearings` with a curtain of leaves round the rim, sheets drooping to the ground at the edge so the distance is a wall of wood; darkest deep inside the mass and on the lower sheet, light through the leaves only round the gaps when you look up; `underside_at(world)` gives the lowest sheet's height (FarTrunks fork under it). Group `forest_canopy` | origin = centre, `height` above it. `extent`, `layers` (use 2), `layer_gap`, `relief`, `cell` 3, `crown_dome` 2.5 (m up under a crown's heart), `hang` 2 (m the lowest sheet hangs in masses), `gaps` (0.25-0.35), `under_gaps` (0), `edge_width`, `edge_droop`, `clearings` (PackedVector4Array x, z, radius, soft), `clearing_droop` 3, `tint`, `transmit` (tweenable without a rebuild; in game it also drives the shared `leaf_clump.tres`, so at dusk tween it to ~0.1 and every tree's leaves go dark too). Material knobs in `canopy_sheet.tres`: `deep_shade`, `layer_shade`, `underside`, `edge_rag`, `leaf_size` 6, `crown_tile` 84 |
| `FarTrunks` (`far_trunks.gd`) | rank after rank of old trunks in `variants` shapes (one MultiMesh each, ~500 tris a trunk): bowed and leaning, flared and buttressed at the foot, forking into 2-3 leaders and 1-3 limbs that reach up into the canopy; per trunk radius, lean, height, bark tone and moss vary (MultiMesh colours; the bark shader reads COLOR.g as brightness). Each forks 0.5-2.5 m under the ForestCanopy's lowest sheet above it (`fit_canopy`), so no trunk end shows; kept off `paths` and `avoid` circles, only on ground within `height_band` | `extent`, `count`, `radius_range`, `height` (used without a canopy), `variants` 4, `fork` 0.62, `lean_max` 4, `bark_tone_range` (0.6, 1), `moss_range` (0.4, 1), `fit_canopy` true, `canopy` (NodePath; default the first in group `forest_canopy`), `spacing`, `paths` (Array[PackedVector2Array]), `path_margin`, `avoid` (Vector3 x, z, r), `max_slope`, `height_band`, `crown_y` (fallback without a canopy: world height of the canopy underside), `crown_clumps` 0 (optional leaf cards at the fork: alpha overdraw, best left 0), `crown_size`, `crown_depth`, `collision` |
| `SunPatch` (`sun_patch.gd`) | a pool of dappled sun: one SpotLight3D far up the sun's line with a leaf cookie (no shadow by default), plus 2-5 god-ray cards standing on the cookie's bright spots | origin = centre of the patch on the ground. `radius`, `sun_elevation_deg`, `sun_azimuth_deg` (keep it the same for every patch), `distance`, `energy`, `cookie` + `cookie_spots` (dapple_a or clearing_a), `shadows`, `shafts`, `shaft_strength`, `extra_shafts` |
| `TrunkBridge` (`trunk_bridge.gd`), `trunk_bridge_18.tscn` / `_26.tscn` | a fallen mossy giant over a gap, walked on its worn top (smooth collision ribbon, ramping `proud` m down onto each lip's ground), broken crown, branch stubs, hanging moss | origin = deck centre; span along local X. `length` (lip to lip), `radius_root`/`radius_tip`, `overhang` (into each bank), `sag`, `wander`, `walk_width` 1.3, `deck_extend`, `proud` (0.6 in the prefabs), `root_plate`, `stubs`, `hanging_moss` |
| `stone_stag.tscn` (`stone_stag.gd`, `stone_stag/`) | a colossal moss-grown stone stag asleep across a 28 m ravine, walked as a bridge along its back (worn earth track drawn on the moss), legs folded, belly arched ~6 m into the gap, head bowed on the far bank with antlers to ~15.6 m; hanging moss under the belly and antlers. 30k tris, one stone material (`relic_statue.gdshader`), no lights | origin = middle of the walk line at lip ground; span along local -Z, lips at z = +-14, y = 0; hindquarters +Z, head on the -Z bank 1.5-10 m to +X of the walk line (face toward -Z). Invisible 1.6 m deck along x = 0 (2.6 m over the lips at mid-span, ramping to y = 0 4 m past each lip, 0.7 m guards over the gap) + body trimesh 0.35 m inside the stone |
| `env/forest_mist.tscn` | the look: green ambient, pale-green fog (density 0.009), overcast sky in the gaps, no sun (the SunPatches are the sun), bed of birds and wind | `environment = "res://assets/shared/prefabs/forest/env/forest_mist.tscn"` in `layout.toml` |
| `materials/ground_forest.tres` | Terrain ground: forest litter, soil paths, mossy rock on slopes and ledges, wet | `[terrain] material` |
| `materials/giant_bark.tres`, `leaf_clump.tres`, `canopy_sheet.tres` | `forest_bark.gdshader` (UV bark + triplanar moss + canopy shade), `forest_leaves.gdshader` | bark: `moss_cover`, `moss_base_height`, `moss_streaks`, `shade_from`/`shade_to`/`shade_amount` (bark darkens upward into the canopy), `worn_moss` |
| `textures/forest_tuft_sword.dds`, `forest_tuft_lady.dds`, `forest_tuft_sorrel.dds` | Terrain grass cards for the fern floor (2:1, plant fills the card edge to edge): sword-fern rosette, paler lacy lady fern, wood sorrel with young fronds. DDS with coverage-preserving mips (`generators/make_forest_tufts.py` + `alpha_mips.py`; a .dds isn't imported, so the drawn mips are used), so fronds keep their gaps and outline at 5-25 m instead of mipping into dark blobs. The older `forest_tuft_fern.png` / `forest_tuft_herb.png` (plain mips, mostly empty cards) are kept for adv-forest | `grass_textures`, `grass_width = 1.0` |

## The lines a builder writes
`layout.toml`:
```toml
environment = "res://assets/shared/prefabs/forest/env/forest_mist.tscn"
[terrain]
material = "res://assets/shared/prefabs/forest/materials/ground_forest.tres"
grass = 70000             # ~2.3k cards within grass_fade.y (was 115k, ~5k)
grass_textures = ["res://assets/shared/prefabs/forest/textures/forest_tuft_sword.dds", "res://assets/shared/prefabs/forest/textures/forest_tuft_sword.dds", "res://assets/shared/prefabs/forest/textures/forest_tuft_lady.dds", "res://assets/shared/prefabs/forest/textures/forest_tuft_sorrel.dds"]
grass_height = [0.3, 1.0]
grass_width = 1.0
grass_tint = [0.78, 0.84, 0.66, 1.0]
grass_fade = [14.0, 26.0]

[[prop]]                 # fallen trunk over a 26 m ravine, lips at 19.4 m
name = "bridge"
scene = "res://assets/shared/prefabs/forest/trunk_bridge_26.tscn"
at = [0, 0]
yaw = 90                 # local X (the span) along world -Z
level = 19.4             # lip ground; the trunk stands 0.6 m proud of it
```
`extras.tscn` (a `[[prop]]` at the origin; giants and canopy need properties, which `[[prop]]` can't pass):
```
[ext_resource type="Script" path="res://core/kit/forest/giant_tree.gd" id="giant"]
[ext_resource type="Script" path="res://core/kit/forest/forest_canopy.gd" id="canopy"]
[ext_resource type="Script" path="res://core/kit/forest/far_trunks.gd" id="far"]
[ext_resource type="Script" path="res://core/kit/forest/sun_patch.gd" id="sun"]

[node name="Dwelling" type="Node3D" parent="Giants"]
position = Vector3(-16, 0, 34)      # y snaps to the Terrain
script = ExtResource("giant")
radius = 2.3
height = 34.0
keep_clear = PackedVector2Array(15, 190)   # door and stair foot on this side
seed = 3

[node name="Canopy" type="Node3D" parent="."]
position = Vector3(0, 20, 0)        # the plateau's ground height
script = ExtResource("canopy")
extent = Vector2(300, 300)
height = 17.0
layers = 2
layer_gap = 4.0
relief = 4.0
under_gaps = 0.0
edge_width = 60.0
edge_droop = 22.0
tint = Color(0.5, 0.6, 0.34, 1)
clearings = PackedVector4Array(18, -58, 15, 6)

[node name="FarTrunks" type="Node3D" parent="."]
script = ExtResource("far")
extent = Vector2(240, 240)
count = 260
paths = Array[PackedVector2Array]([PackedVector2Array(6, 72, 2, 52, -6, 40, 0, 16, 0, -16, 18, -58)])
path_margin = 9.0
avoid = PackedVector3Array(-16, 34, 8, 18, -58, 22)
height_band = Vector2(17, 40)
# trunks fork just under the Canopy found in group "forest_canopy"; no crown_y or crown_clumps needed

[node name="PatchBridge" type="Node3D" parent="Sun"]
position = Vector3(0, 19.7, -2)
script = ExtResource("sun")
radius = 8.0
sun_azimuth_deg = 135.0
```
Mist, motes, wind and water sound come from the ambient kit (`mist_hollow` with `extent` along a ravine,
`air_motes`, `wind`, `sound_stream`), plus a `Soundscape` node (birds from the `soundscape_trees` group).

## A clearing
Three things at one centre: flatten the ground in `landform.py` (a disc, `L.path` to it); a canopy
`clearings` entry (radius 15, soft 6: the sheets billow down `clearing_droop` m round the edge, a wall of leaves); and a
`SunPatch` with `cookie = clearing_a.png`, `cookie_spots = clearing_a.json`, `radius` 26, `distance` 60,
`energy` 6, `shadows = true` (the one shadowed light: the giants cast onto the sunlit floor). Keep FarTrunks
out with an `avoid` circle a little wider than the clearing, and put one GiantTree at its edge.

## Notes
- Trunks meeting the canopy: FarTrunks fit themselves under the canopy (`fit_canopy`); GiantTrees fork above
  `fork_height` and thin into it. Keep `under_gaps` 0 (a sparse low sheet cuts trunks into floating chunks), and
  leave the bark's canopy shade on. The lowest sheet can reach `height - layer_gap - relief - hang` (and the
  edge and clearing droops): keep that above stair decks and walkways.
- Foliage shaders that force the normal up must set `SPECULAR = 0.0`: under a bright sky the indirect sky
  reflection washed the whole canopy a flat neutral grey from below (forest_leaves.gdshader does; the Terrain
  grass and `nature_foliage.gdshader` fern prefabs, outside the kit, may still show it).
- Dusk: tween the canopy's `transmit` to ~0.1 with the weather (the showroom's `Dusk` sequence does;
  `WANDER_EVENTS=Dusk=done,LightTheForest=done ./wander shots forest-show` previews it).
- A fallen-trunk bridge: put the lips' ground at one `level` in the landform (pads at z = +-L/2), use
  `bank=2.5` on `L.river` (the default 0.7 cuts steep ravine walls into cones), and keep a waypoint 4-5 m
  back from each lip, not under the overhang.
- Waypoints on the stair deck and on the bridge need `[x, y, z]`.
- **Stone stag bridge** (bench `places/stag-bench`): `[[prop]] scene = ".../forest/stone_stag.tscn"`, `at` on
  the gap's centre, `yaw` so -Z points at the head bank, `level` = lip ground (metadata `span_axis = "Z"`,
  `abutments_x = 14`: the scaffold pads 8 x 8 m at z = +-18). The landform wants level lips at z = +-14, a gap
  ~12 m deep, and the banks beyond the lips flat for ~8 m (the rump and shoulders sink into them; the head
  stands on the -Z bank at x 1.5..10, z -22..-31). A waypoint on its back needs `[0, lip + 2.6, 0]`. Approach
  from the head end to see its face (from the rump end you see the back of its head). Rebuild with
  `stone_stag/gen_stone_stag.py` (pose, reshape, deck, path strip, moss; header has the uv command).
- Lanterns light as an event (`WANDER_EVENTS=done ./wander shots ...` previews them lit).

## Cost (Intel UHD 630, 1600x900, medium, off-screen `perf`, lanterns lit)
forest-show `ShotStart` (spawn: 3 giants, stair, ~170 lanterns, ferns, canopy, far trunks) median 39.0 ms,
p95 49.0 ms, 738k prims; `ShotDwelling` median 37.0 ms, p95 45.4 ms. That is over the 35 ms budget.
Not yet priced one by one; the likely savings are Terrain `grass` (115k cards), the FarTrunks crown cards
(alpha overdraw), the scatter `count` and `draw_distance`, and fewer SunPatches in one view.
Since then (not yet re-measured): grass 115k -> 70k with fuller cards; FarTrunks crown cards removed (260 x 4
clumps of 9 m cards -> 0, `crown_clumps`) and GiantTree clumps ~72 -> ~45 a tree (`clumps_per_tip`,
`crown_clumps`); in exchange FarTrunks are ~500 tris a trunk in 4 MultiMeshes (was ~260 in 1 plus the crown
MultiMesh, so about +55k tris and +2 draws at 260 trunks) and the canopy grid is `cell` 3 (was 4: ~40k tris, was ~22k). Knobs to
trade: `count` and `variants` (FarTrunks), `cell`, the GiantTree clump counts.
Priced in adv-forest (2026-12-07, floor-steps at a grove view, 36.0 ms median with 16 giants, 190 far trunks,
~730 lanterns in 4 clouds, 420 scatter, 45k grass): hiding the giants saves 6.0 ms, the FarTrunks 2.9, the
lanterns 3.7, the scatter ~0, one shadowed spot 0.6. The depth pre-pass and opaque pass dominate; lanterns
were 1.3M prims until the lantern mesh was cut to ~730 tris and clouds got `draw_distance` (FarTrunks has one
too). Cheapest wins: fewer far trunks and lanterns in the view, not fewer ferns.

## Understory (assets/shared/prefabs/forest/)
Logs `log_mossy_long|a|b`, stumps `stump_mossy_a|b`, `stump_broken_big`, roots `roots_path_a|b`, `roots_bank`,
ferns `fern_sword|bank|small`, `moss_mound`, `moss_boulder`, `fungi_caps|bracket`, `hanging_moss_a|b`.
Moss comes from `understory/moss_blend.gdshader` (`moss_cover`, `moss_base_height`).
Regenerate with `understory/gen_understory.py` and `gen_meshes.py`. Bench: `places/forest-props`.
- Fern fronds: `understory/textures/fern_frond.dds` (written by `gen_understory.py ferns` next to the .png, with
  coverage-preserving mips; `fern_frond.tres` uses the .dds): darker crown, lighter yellower tips, pale rachis.
- Roots: set -X toward the trunk; walk-over, no collider. Logs and stumps have colliders.
- Brackets: origin on the bark, +Z out. Hanging moss: origin on the underside of a limb.
- `roots_bank` has cut scan edges; set it into a slope.
```toml
[[prop]]
name = "TrailLog"
scene = "res://assets/shared/prefabs/forest/log_mossy_long.tscn"
at = [12, -40]
yaw = 80
[[scatter]]
items = ["res://assets/shared/prefabs/forest/fern_sword.tscn", "res://assets/shared/prefabs/forest/fern_small.tscn", "res://assets/shared/prefabs/forest/moss_mound.tscn", "res://assets/shared/prefabs/forest/fungi_caps.tscn"]
weights = [3, 5, 0.6, 1.5]
count = 400
extent = [60, 60]
clumping = 0.5
```
