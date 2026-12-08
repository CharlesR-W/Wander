# Volcanic highland: black sand, basalt columns, geothermal (2026-12-07)

The ground and furniture for volcanic places (the `adv-caldera` level): a ground material for black sand,
lava rock, rust slopes and moss; a basalt-column generator (organ-pipe walls, walkable causeways, island
tops, towers); dark lava boulders; steam vents, fumaroles, a hot spring, a mud pot, sulphur and sinter crusts;
a turquoise crater-lake setting of the water kit; and a caldera landform recipe. Scripts in
`core/kit/volcanic/`, prefabs in `assets/shared/prefabs/volcanic/`, materials in
`assets/shared/materials/volcanic/`. Showroom: `places/volcanic-show` (a breached caldera under
`vista_overcast_far`). `wander catalog --kind props` lists the prefabs under `prefabs/volcanic/`.

## Ground (Terrain `material`)
`assets/shared/materials/volcanic/ground_volcanic.tres` (core/look/terrain.gdshader, three layers + a tint):

| landform paint | layer | texture | numbers that worked |
|---|---|---|---|
| (default) | A: black sand / ash | Gravel024 | `a_size` 2.0, `a_tint` 0.42 grey, `a_far` 6 |
| B (tint of A) | moss carpet | (tints A) | `heather_color` (1.45, 1.5, 0.82): over 1 on purpose, it multiplies a dark texture |
| R (`L.path`) | B: paths, fine black sand | coast_sand_04 | `b_size` 2.5, `b_tint` 0.3 |
| G + slopes | C: aa lava / basalt rock | Rock014 | `c_size` 4, `c_tint` (0.6, 0.5, 0.47) warm, `c_strata` 0.7, `c_ledges` 0.6, `rock_slope` 0.6 |
| A (cover) | moss cushions | Terrain grass cards `moss_cushion(_grey).png` | below |
| height | snow on the crest | | `snow_line` 58, `snow_fade` 12, `snow_slope` 0.75 |

`ground_volcanic_rust.tres` is the same but the tint is rust-ochre (`heather_color` (1.75, 1.15, 0.85)) for
red scoria slopes and the ground round vents: set `TINT = "rust"` in the caldera recipe (one tint per place).
`ground_lava_field.tres` is the same with A = moss-on-lava (mossy_rock, 4 m, tint (0.62, 0.64, 0.46)) for a
place that is mostly old mossy lava. Sulphur-yellow and white sinter are decals (Geothermal, below): the
shader has no fourth layer (see "Requests").

**Moss** is the tint (a carpet) plus the Terrain's ground cover as an accent, drawn by `assets/shared/prefabs/volcanic/textures/make_moss_cushions.py`
(solid lumpy pillows, so they survive mipmapping). In `[terrain]`:
```
grass = 220000
grass_textures = ["res://assets/shared/prefabs/volcanic/textures/moss_cushion.png", "res://assets/shared/prefabs/volcanic/textures/moss_cushion.png", "res://assets/shared/prefabs/volcanic/textures/moss_cushion_grey.png"]
grass_height = [0.1, 0.22]
grass_width = 2.4
grass_tint = [0.9, 0.9, 0.85, 1.0]
grass_fade = [18.0, 32.0]
grass_thin = 0.6
grass_far = 0.85      # beyond the cards the ground turns moss-green where the cover paint is: the lava field reads from the rim
```
The landform's cover paint (A) decides where cushions grow. Cards alone read as green stars seen from a
slope (crossed quads from above) and the black sand showed between them: the tint carpet under them is what
makes moss. Keep the cards dark (the generator's palette) and low (`grass_height` 0.1-0.22, `grass_width` 2.4).

**Lava boulders**: `lava_boulder_small/medium/large`, `lava_outcrop` are the nature set's rocks with
`materials/volcanic/lava_rock.tres` (Rock012, darkened). Scatter them with full paths (the scaffold only
looks up short names in nature/ and outdoor/):
```
[[scatter]]
name = "Boulders"
items = ["res://assets/shared/prefabs/volcanic/lava_boulder_small.tscn", "res://assets/shared/prefabs/volcanic/lava_boulder_medium.tscn", "res://assets/shared/prefabs/volcanic/lava_boulder_large.tscn"]
weights = [4, 2, 0.4]
count = 260
extent = [400, 400]
clumping = 0.7
```
A small-boulder scatter over the path's corridor (`PathStones` in the showroom) lines the path the way
concept 1 does: NatureScatter keeps off the painted track by itself.

## Landform: `tools/wander/landforms/caldera.py`
A rim ring (crest radii `RX`, `RZ`) round a flat floor with `L.lake` "crater" and an island in it; a breach (a
straight gap out from the floor at bearing `BREACH`, its east wall near-vertical for the columns, west wall
scree); a low saddle at bearing `SADDLE` the rim path crosses; a raised lumpy lava field with a 7 m flow front
outside; a mound and a hollow for the geothermal field and the hot spring. Paint: rock on faces and between the
moss on the lava; the tint is moss (lava field, patches) or rust (height bands on the rim slopes, round the
vents) by `TINT`; moss-cushion cover. Two paths (`breach`,
`rim`). Copy it to `places/<slug>/terrain/landform.py`, move the constants at the top, `./wander landform <slug>`.
- The inner wall is a scree apron (0.35 of the height from `wall0` to 0.88 of the radius) under a cliff band (0.86-0.97):
  a single smooth ramp read as a bowl of hills.
- The outer flank must fall within ~0.6 of the radius (`smooth(1.0, 1.6, r) ** 1.6`); a 2.1 flank turned the whole
  walkable square into mountainside and left no black plain.
- Lake: `L.lake` only cuts; the island is raised after it with `np.maximum` (the water fills round it). Keep moss
  paint off the lake (`* (1 - L.wet)`): it showed through as green islands.
- `[[lake]] name = "crater"` with the geothermal colours (below) gives the turquoise.

## Basalt columns (`BasaltColumns`, core/kit/volcanic/basalt_columns.gd)
Hexagonal prisms on one lattice, built at load into one mesh (one draw) and one collision shape; the
shader (`basalt.gdshader`, material `basalt_columns.tres`) draws the cross joints, paler arrises, lichen and
moss on the tops, so the mesh stays one prism per column. Bottoms stand on the Terrain (`height_at`) sunk
`sink` m. `rubble` fallen blocks lie at the foot (visual only).

| prefab | mode | use |
|---|---|---|
| `basalt_wall` | wall | organ-pipe cliff: `points` = the FOOT line (local), `rows` deep behind it (`flip` for the other side), `height` (min, max) above the foot varying every `height_scale` m, `row_rise`, `relief` (front columns proud by up to this), `hang` (share of front columns broken off above the ground) |
| `basalt_causeway` | field | walkable stepped columns in `extent` (ellipse) or `outline`: tops = node y + `top` + `dome`(1 - d²) + `tilt` · (x, z) + noise, quantised to `step` |
| `basalt_stack` | stack | a tower: tallest (`height.y`) at the centre of `extent.x`, falling to `height.x` (`stack_shape` > 1 = a spire with a skirt) |

**Walking on a field.** The collision is an invisible ramp through the hex corners wherever neighbours differ
by at most `ramp_max` (0.5): steps up to that walk like a slope (feet float up to a step over the lower column,
as on Source stairs). Bigger differences, and the field's edge, get walls; `edge_ramp = true` lays a ramp from
the edge down to the ground instead (a causeway you walk onto from the shore).

Scene text (places/volcanic-show/basalt.tscn):
```
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/volcanic/basalt_wall.tscn" id="wall"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/volcanic/basalt_causeway.tscn" id="causeway"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/volcanic/basalt_stack.tscn" id="stack"]
[node name="OrganWall" parent="." instance=ExtResource("wall")]
points = PackedVector3Array(59.9, 0, -48.3, 67.4, 0, -27.7, 74.9, 0, -7, 82.5, 0, 13.7)
flip = true
radius = 0.65
height = Vector2(9, 18)
row_rise = 2.0
rubble = 90
[node name="Causeway" parent="." instance=ExtResource("causeway")]
position = Vector3(31, 24.2, -113)
extent = Vector2(9, 7)
dome = 1.0
tilt = Vector2(0.05, 0.08)
edge_ramp = true
[node name="Island" parent="." instance=ExtResource("causeway")]
position = Vector3(-10, 23.2, -165)     # y = the lake level
extent = Vector2(14, 11)
top = 3.0
dome = 5.0
top_noise = 1.0
step = 0.3
[node name="Tower" parent="." instance=ExtResource("stack")]
position = Vector3(-10, 30.5, -165)
on_ground = false
extent = Vector2(3.4, 3.4)
radius = 0.6
height = Vector2(3, 30)
stack_shape = 1.3
top_jitter = 2.0
```
Put the wall's foot line 2-3 m out from the foot of a steep landform face (the caldera recipe's breach
wall, `half` + 0 to -2.5 m): closer, the noisy heightfield face pokes between the columns as dark teeth.
`under_crest` (6 m) keeps every top under the ground that far behind, so the ledged rock continues above
the columns and the wall never stands up as a free block where the slope runs out (it did from the start
view). Triangle winding matters twice: Godot's front faces are clockwise, and the navmesh only walks
upward faces wound that way (the first build was inside out: it rendered with explicit normals but the
causeway had no navmesh). Debug:
`WANDER_BASALT_DEBUG=1` prints each node's column and triangle counts.

## Geothermal (scripts `core/kit/volcanic/geo_*.gd`; header comments list every knob)
| prefab (script) | what it is | knobs |
|---|---|---|
| `steam_vent` / `fumarole` (`GeoSteam`) | a white plume rising, spreading and bending downwind (AmbientWind), one particle draw (vent 28-44 puffs, fumarole 40-60), a stain decal under it, a looped hiss (vent to ~30 m, fumarole roar to ~60 m); reads as a steam column from 200 m | `kind` vent/fumarole/surface, `height` (9 / 22 m), `amount`, `radius`, `density`, `drift` (wind bend; turn down in a strong wind), `pulse`, `stain` none/sulphur/sinter/ochre, `stain_size`, `hiss`, `hiss_db` |
| `hot_spring` (`GeoHotSpring`) | a water-kit `water_pool` made milky pale turquoise, ~15 low steam puffs, a boiling spot, a sinter/sulphur rim decal, a bubbling sound | `fill_basin` (flood the hollow) or `polygon`, `max_radius`, `shallow_color` / `deep_color` / `clarity`, `steam`, `boil_radius`, `boil_offset`, `rim_width`, `sound_db` |
| `mud_pot` (`GeoMudPot`) | grey-brown mud with slow bubbles (shader on a 2k-triangle disc), blub sound; no collision (walkable) | `radius`, `mud`, `speed`, `steam`, `stain` |
| `geo_lake_steam` | sparse steam drifting over water (12 puffs over 14 m) | as GeoSteam "surface" |
| `geo_crust_sulphur` / `_sinter` / `_ochre` | ground-stain Decals to scatter by hand (resize with `size`, yaw freely) | |

All snap to the Terrain at load (y can be 0), except `hot_spring`, whose y is the water level. No lights
anywhere. Layout lines (a `[[prop]]` passes no extra keys; tune in a sub-scene):
```
[[prop]]
name = "vent1"
scene = "res://assets/shared/prefabs/volcanic/steam_vent.tscn"
pos = [58, 0, -60]
[[prop]]
name = "spring"
scene = "res://assets/shared/prefabs/volcanic/hot_spring.tscn"
pos = [36, 24.65, -80]      # y = the water level
```
**Crater lake**: the water kit's own lake with turquoise colours, straight from the layout:
```
[[lake]]
name = "crater"
deep_color = [0.10, 0.50, 0.52, 1.0]
shallow_color = [0.30, 0.58, 0.55, 1.0]
clarity = 2.5
```
The showroom's placements are in `places/volcanic-show/geothermal.tscn` (a field of vents round the hot
spring, a fumarole, a mud pot, crusts, vents high on the inner wall and on the lava field). Sounds:
`volc_steam_hiss` (synthesized), `volc_fumarole_roar`, `volc_hot_spring`, `volc_mud_pot` (Freesound CC0
recordings, rows in assets/LICENSES.csv), all at -23 LUFS.
Gotchas: the hot spring's pool surface is on render layer 20 (`GeoSteam.NO_DECAL`) so the rim decals don't
paint the water; with `fill_basin` the basin fill can spill out of a shallow hollow (the showroom uses
`fill_basin = false` and a polygon).

## Cost (Intel UHD 630, 1600 x 900, medium, one `perf --only`, vista_overcast_far)
ShotBreach (organ wall, rubble, boulders, plumes, tower): median **21.3 ms**, p95 25.7; ShotGeo (five vents,
fumarole, hot spring, mud pot, crusts, crater lake, island and tower): median **21.4 ms**, p95 22.8. 339-372k
primitives, 100-119 draws. The four BasaltColumns nodes are 908 columns, ~74k vertices, four draws.

## Air and sound
Reused: `wind` (toward the breach), `bird_raptor`, Soundscape (wind bed by exposure, lake lap from the crater
lake). No lights anywhere in the kit: frame cost is per-pixel lighting.

## Requests (for the terrain / scaffold owners)
- scaffold.py: add `volcanic` to `PREFAB_DIRS` and to the `[[scatter]]` item search, so builders can write
  `lava_boulder_small` instead of the res:// path.
- water kit: a `layers` export on the lake/pool meshes (GeoHotSpring sets render layer 20 itself so decals skip it).
- harness: a changed image can be left `valid=false` by `--import` and abort runs (the geothermal builder had to delete the stale `.import`).
- terrain.gdshader: a fourth layer (or a second tint) driven by a fifth paint channel, for sulphur crust /
  scoria as real ground rather than decals.
