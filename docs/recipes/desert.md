# Desert kit: red-rock mesa country, slot canyons, an oasis (2026-12-07)

The ground the dream canyon (`adv-canyon`) stands on: banded red sandstone walls, red sand, cracked
earth, a slot canyon through a mesa into a walled basin with a spring pool, palms and reeds round it,
dry scrub outside, warm hard light with red bounce in the shadows, dust in the air. Showroom:
`places/desert-show` (built with the landscape method, docs/fast-levels/LANDSCAPES.md); plant test bench:
`places/desert-plants`. Monuments (carved faces, bells, the door) are the relics kit's
(`assets/shared/prefabs/relics/`), moving things the events kit's (`core/kit/events/`), carved slot walls
and arches the rock-forms kit's (`assets/shared/prefabs/rock/`): this kit leaves room for them.

## What a builder writes
```
# layout.toml
environment = "vista_desert"            # or "vista_desert_dusk"; both states are in either preset
[terrain]
shape = "map"
material = "res://assets/shared/materials/desert/ground_desert.tres"
height_map = "res://places/<slug>/terrain/height.r16"
size = 320
cell = 1.0                              # 1 m: a slot canyon is only 4-6 m wide
chunk = 64
cast_shadows = true                     # the walls throw the shadows (see Light)
skirt_fine_cell = 6.0
relief = 0.05
grass = 120000                          # cards only where the landform paints cover: the oasis
grass_textures = ["moor_tufts_grass"]
grass_tint = [0.52, 0.62, 0.32, 1.0]
grass_fade = [16.0, 30.0]
[[lake]]
name = "pool"                           # from L.lake in the landform
clarity = 1.6
shallow_color = [0.3, 0.36, 0.22, 1]    # jade over sand; the kit's default brown reads as a hole
deep_color = [0.05, 0.17, 0.14, 1]
land_reflect = 0.6
[[farland]]                             # far mesas: flat tops and cliffs, red
name = "Mesas"
radius = 900
far_radius = 3000
height = [70, 220]
coverage = [0.55, 0.85]
ridged = 0.0
cliff = 0.85
color = [0.52, 0.3, 0.2, 1]
far_color = [0.62, 0.46, 0.4, 1]
rock_color = [0.56, 0.3, 0.2, 1]
```
plus `[[scatter]]` bands of the plants (see "Plants" and `places/desert-show/layout.toml`), and copies
`tools/wander/landforms/mesa_slot.py` to `places/<slug>/terrain/landform.py`. The air and sound are a
sub-scene (`places/desert-show/extras.tscn`, below) listed as a `[[prop]]`.

## Ground and rock skin
All CC0, from `./wander asset get`: Poly Haven `cliff_side`, `red_sand`, `dry_ground_01`,
`red_laterite_soil_stones`, ambientCG `Rock029`.

`assets/shared/materials/desert/ground_desert.tres` (Terrain ShaderMaterial):
| layer | texture | size | tint | what for |
|---|---|---|---|---|
| A ground | red_sand | 3 m, `a_far` 6 | (1.32, 1.12, 0.96) | pale pink-orange sand; the raw texture is a flat brown |
| B paint R | dry_ground_01 | 4 m | (1.15, 0.92, 0.74) | cracked earth: washes, pans, worn tracks (grey mud raw) |
| C rock | cliff_side | 7 m, `c_far` 6 | (1.12, 0.82, 0.76) | horizontally banded cliff sandstone on faces and scree |
| heather tint (paint B) | `heather_color` (0.8, 0.78, 0.6) | | | damp olive ground round the pool; `heather_macro` 0 (patches of it on the open desert looked like mould) |

Mesa and canyon walls: `rock_slope` 0.72, `c_strata` 0.7, `c_ledges` 0.7, `c_ledge_size` 5,
`normal_strength` 0.8, `macro_size` 120 / `macro_strength` 0.3. The strata and ledges read as Wingate /
Navajo cliffs from 20 m to 500 m; up close in the slot the cliff_side bands at 7 m look like layered
rock, not smooth flowing sandstone (the rock-forms kit's wall pieces give that). The strata only change
brightness, not hue: the cream and deep-red bands of the dream images would need a `c_strata_color` in
the terrain shader (a request to its owner).

Rock and sand materials for pieces (StandardMaterial3D, world triplanar, tinted to match the ground):
`sandstone_banded` (cliff_side 7 m: mesa walls, cliff pieces, boulders), `sandstone_flow` (Rock029 4 m:
smooth slot walls, arches), `sand_red`, `earth_cracked`, `scree_red` (red gravel). Pass one to a
rock-forms piece's `material`.

## The landform (`tools/wander/landforms/mesa_slot.py`)
- **Plain**: sand falling 1.2 % south, low swells, a dry wash (painted B).
- **Mesas**: `wall(sd, H, face, base)` gives a talus apron, a face H/5 wide (~80°) cut into 7 m benches
  (`terrace()`), a flat top (benches faded out near the top: a benched top steps under a path). Buttes on
  the plain are the same function on discs. Heightfields can't overhang: accepted.
- **Slot**: a `min()` trench along a polyline that is itself wiggled (`wiggle()`, two sines along it), so
  the walls curve and a path laid on the line stays on the floor. Floor 4–6 m (3 m failed `walk`), walls
  8:1, a 1.2 m rounded foot. With noise added to the distance instead of to the line, the walls also
  curved but the path ran up the walls.
- **The straight reach** (`REACH`, the last ~44 m of the slot): line straight, floor 6 m, walls planar,
  aimed across the pool at the basin's **straight north wall** (`DOOR_Z`, ~50 m of planar cliff with level
  sand at its foot, no talus). This is dream-canyon-1's view: bells across the gap, faces in the walls, the
  door in the far cliff. The script prints both: `reach: (-0.9, -27.0) -> (1.0, -68.0), floor 2.1 ->
  2.5 m, 6 m wide, walls 44 m` and `door wall: z = -155 (face foot about z = -151), x -18..30, sand at its
  foot 3.6 m, top 47 m`. Keep scatter off the door foot (`avoid`).
- **Basin**: an ellipse of walls (`BC`, `BR`), floor dished 1.2 m toward the pool, small talus (0.12 H).
  `L.lake` after the paths; keep the floor at the rim above the level (the lake warns).
- **Gully**: a ramp cut to the mesa top (28 % at worst) for an overlook on the rim.
- Paths: `paint=0` on sand floors (slot, pool loop), so only the plain's tracks show cracked earth.
- Paint: rock where the gradient > ~1, scree on the talus, cracked earth in the wash and pans, the oasis
  tint and all Terrain grass within ~2.6 pool radii (one card set, one tint: green there, so none on the
  open desert, where scrub is NatureScatter).

## Light (`vista_desert`, `vista_desert_dusk`)
`assets/shared/environments/vista_desert.tscn` (look `looks/vista_desert.tres`): the clear-day cumulus
sky, sun 34° up from the south-west (`sun_rotation` (-34, -42, 0), colour (1, 0.84, 0.64), energy 2.9),
ambient 0.6 of which 40 % is terracotta (`ambient_light_color` (0.92, 0.6, 0.44),
`ambient_light_sky_contribution` 0.6): the red bounce in the shadows. Warm dust fog 0.00045.
`sun_shadow_distance` 150 (not 40): a 44 m wall throws a 65 m shadow. `vista_desert_dusk`: the
golden-hour sunset deck, sun 13° up, lavender ambient (0.7, 0.56, 0.74). Both presets carry both states,
so `WANDER_WEATHER=vista_desert_dusk` works and an event can call
`Environment.set_state("vista_desert_dusk", 60)` to bring the evening on.
- **Terrain `cast_shadows = true`** is what makes a canyon: without it the walls cast nothing and the
  basin floor and slot are as bright as the plain. Only the walkable square casts (the skirt doesn't).
- Measured in the showroom (one draft with ambient 0.05): the lit floor is all sun, the shaded walls
  mostly fog, so the contrast dial is sun energy against `ambient_light_energy`.

## Air and sound (`places/desert-show/extras.tscn`)
Existing parts only (docs/recipes/ambient-life.md, sound.md), under one `Ambient` node:
`wind` (toward_deg 50, strength 0.8), `air_motes` as dust (amount 90, colour (1, 0.86, 0.68, 0.4)),
`mist_hollow` as warm haze in the slot's reach (extent 3.5 × 3 × 20, amount 8, alpha 0.22) and over the
basin (40 × 3 × 30, amount 10, alpha 0.16), `bird_raptor` 75 m over the basin. There is no heat-shimmer
effect in the kit; the haze and fog stand in. Sound: one `Soundscape` (wind 0.45, `layer_db`
{"birds_day": -10, "gulls"/"sea_far"/"sea_shore": -60}, `event_weights` {"dog": 0, "sheep": 0,
"bell": 0, "rocks": 2, "gust": 1.5}); shelter quietens the wind in the slot by itself, and the pool's
WaterLake gives the lap. Bed `out_wind_soft`. No new loops were needed; nobody has listened yet.

## Plants

Prefabs in `assets/shared/prefabs/desert/` for an oasis in a sandstone canyon and the dry ground around it.
Every one has `metadata/radius` for `NatureScatter` spacing, a visibility end, its base at y = 0 and real
metric size. Colliders are only on what the player should not walk through (`+col`). The test bench is
`places/desert-plants`: shots at 3 m, 30 m and 150 m, golden hour by default and
`WANDER_WEATHER=vista_clear_day` for midday.

| prefab | what | size (w x d x h m) | triangles |
|---|---|---|---|
| `palm_date_a` +col | Date palm, mature: straight rough trunk, dense crown of arching fronds, dead fronds hanging below | 9.1 x 9.7 x 13.9 | 1.5k near (190 m² of frond cards) / 84 impostor / 564 shadow proxy |
| `palm_date_b` +col | Date palm, tall (16.9 m) and gently curved, crown high up | 8.5 x 9.0 x 16.9 | 1.4k (157 m²) / 82 / 528 |
| `palm_date_c` +col | Young date palm: short thick trunk, crown from head height | 7.2 x 7.6 x 5.3 | 1.3k (90 m²) / 90 / 496 |
| `reeds_plume` | Common reed clump: tall stems under pale buff plumes. 3 crossed cards, no shadow, visible to 78 m | 1.5 x 2.3 tall | 6 |
| `reeds_green` | Rush / young reed clump, no flowers, for the water's edge. Visible to 63 m | 1.2 x 1.25 tall | 6 |
| `shrub_oasis` | Lush oleander-like bush for under the palms. Cards, visible to 118 m | 2.0 x 1.9 tall | 6 |
| `shrub_desert_a` +col | Searsia lucida scan: open twiggy dry bush | 1.5 x 1.2 x 1.6 | 5.7k |
| `shrub_desert_b` | Saltbush mound, grey-olive. Cards | 1.5 x 0.95 tall | 6 |
| `succulent_rosette` | Cheiridopsis: low grey-green finger-leaf clump, visible to 40 m | 0.4 x 0.45 x 0.34 | 3.9k |
| `succulent_shrub` | Othonna cerarioides: fat grey stems with leaf tufts | 0.56 x 0.46 x 0.96 | 3.8k |
| `grass_desert_tuft` | Sparse wiry straw-and-green tuft, 2 cards, visible to 35 m | 1.1 x 0.42 tall | 4 |
| `tree_quiver_a` +col | Quiver tree (scan x1.9): forked pale trunk, small rosettes | 2.2 x 1.8 x 5.2 | 9.0k |
| `tree_quiver_b` +col | Young tree aloe (scan x2.2): stout trunk, one big rosette | 1.9 x 1.9 x 3.2 | 8.6k |
| `deadwood_snag` +col | Bleached dead tree: `nature/tree_dead` at 0.62x (wrapper scene) | 2.9 x 3.1 x 5.6 | 1.5k / 96 |
| `deadwood_stump` +col | Dead quiver trunk, a pale fibrous post | 0.43 x 0.38 x 2.8 | 3.6k |
| `deadwood_log` +col | Thin grey log lying on the ground | 3.05 x 0.28 x 0.29 | 4.1k |
| `deadwood_log_big` +col | Big fallen trunk, about 1 m thick | 4.05 x 1.05 x 1.05 | 4.4k |
| `deadwood_debris` | Bark slabs and sticks on the ground, no shadow | 1.2 x 0.7 x 0.1 | 5.7k |
| `boulder_sandstone_a/b` +col | Large rounded / blocky boulders (Namaqualand scans 04 / 03, tinted toward sandstone), convex colliders | 2.5 x 2.5 x 1.9 / 2.4 x 3.1 x 1.5 | 7.4k / 6.5k |
| `boulder_sandstone_c/d` +col | Low flat slab / small rock | 1.4 x 0.75 x 0.5 / 0.7 x 1.2 x 0.65 | 7.4k / 4.4k |

The scan triangle counts are LOD0. Godot's import auto-LOD reduces them with distance.

### How they are made (re-run the generators; never edit their outputs)

- **Palms**: `generators/gen_palms.py` imports the nature set's `gen_trees.py` and redirects its outputs
  here. So the palms use the same near mesh, trimmed crossed impostor (32 m dither crossfade), opaque
  shadow proxy, and `nature_bark` / `nature_foliage` shaders as the pines, and mix with them. Each frond
  is a curved rachis with its two leaflet halves as 6-segment ribbons in a shallow V. Fronds go from steep
  young spears at the top to drooping old ones, with dead fronds hanging under the crown. The shadow proxy
  uses a narrow solid ribbon per frond, so a palm casts a star-shaped shadow rather than blobs. The bark
  is Poly Haven `palm_bark`. Edit `PALMS` (seed, trunk height, `bend`, `n_green`, `n_dead`, `Lmax`,
  `crown_k`, tint) and re-run. The card prefabs (`COVER`: reeds, `shrub_oasis`, `shrub_desert_b`,
  grass tuft) are built in the same script.
- **Card art** is GPT-image `--art` on magenta (`places/desert-plants/art/`), keyed by
  `generators/key_desert_art.py`, which wraps the nature keyer. It adds a hue clamp for magenta fringes
  on fine blades and plumes, and lays the fronds out as a 1 x 4 atlas (`textures/palm_fronds.png`, rachis
  on each row's centre line, row 3 dead).
- **Scans**: `generators/decimate_models.py` runs gltfpack (`npx gltfpack`, meshoptimizer) on the library
  models into `mesh/*_lo.gltf`, with their image URIs pointing back at the library textures.
  `generators/gen_scans.py` writes the prefabs: one variant shown, footprint centred, `sink` m bedded
  into the ground, convex / cylinder / box collider, visibility end. Boulder materials get
  `SANDSTONE_TINT`.
- After regenerating a palm, an import can run while the `_far.png` is being written and mark it
  invalid (render error "referenced non-existent resource ..._far.png"). Delete that `.png.import` and
  render again.

### Oasis scatter (layout.toml)

`scaffold.py` looks up scatter item names only in `prefabs/nature` and `prefabs/outdoor`, so give desert
prefabs as `res://` paths (or as plain names once `desert` is added to that lookup). The heights below
assume a lake at water level 0. Reeds sit on the shoreline band, palms and bushes just above it, and dry
scrub on the slopes.

```toml
[[scatter]]
name = "OasisPalms"
center = [0, -40]
items = ["res://assets/shared/prefabs/desert/palm_date_a.tscn", "res://assets/shared/prefabs/desert/palm_date_b.tscn",
         "res://assets/shared/prefabs/desert/palm_date_c.tscn"]
weights = [1, 0.8, 0.6]
count = 60
extent = [84, 60]
disc = true
core = 0.45
edge_density = 0.12
spacing = 1.0
clumping = 0.25
tilt = 3.0
height_band = [0.3, 5]      # just above the water, thinning to none 2 m up the banks
height_fade = 2.0
max_slope = 0.4
cell_size = 16.0
seed = 2

[[scatter]]
name = "OasisUnder"         # bushes, ferns and rushes under the palms
center = [0, -40]
items = ["res://assets/shared/prefabs/desert/shrub_oasis.tscn", "veg_shrub_wide", "veg_fern_clump",
         "res://assets/shared/prefabs/desert/reeds_green.tscn"]
weights = [1.4, 0.5, 0.6, 0.8]
count = 110
extent = [76, 54]
disc = true
core = 0.5
edge_density = 0.1
spacing = 1.2
clumping = 0.45
height_band = [0.2, 4]
height_fade = 1.5
draw_distance = 90.0        # the outdoor veg_* prefabs have no visibility end of their own
cell_size = 16.0
seed = 5

[[scatter]]
name = "Reeds"              # dense fringe on the shoreline band
center = [0, -40]
items = ["res://assets/shared/prefabs/desert/reeds_plume.tscn", "res://assets/shared/prefabs/desert/reeds_green.tscn"]
weights = [1, 0.6]
count = 400
extent = [70, 50]
height_band = [-0.15, 0.6]
height_fade = 0.2
spacing = 0.9
clumping = 0.3
scale_range = [0.8, 1.2]
cell_size = 16.0
seed = 7

[[scatter]]
name = "DryScrub"           # the canyon's sloping sides
items = ["res://assets/shared/prefabs/desert/shrub_desert_a.tscn", "res://assets/shared/prefabs/desert/shrub_desert_b.tscn",
         "res://assets/shared/prefabs/desert/succulent_rosette.tscn", "res://assets/shared/prefabs/desert/succulent_shrub.tscn",
         "res://assets/shared/prefabs/desert/grass_desert_tuft.tscn", "res://assets/shared/prefabs/desert/deadwood_debris.tscn",
         "res://assets/shared/prefabs/desert/deadwood_log.tscn", "res://assets/shared/prefabs/desert/tree_quiver_b.tscn"]
weights = [0.8, 1.6, 1.2, 0.6, 2, 0.5, 0.25, 0.15]
count = 300
extent = [300, 300]
clumping = 0.5
spacing = 1.4
height_band = [3, 200]
height_fade = 3.0
min_slope = 0.1
max_slope = 0.8
cell_size = 24.0
seed = 11

[[scatter]]
name = "Boulders"           # rockfall at wall feet and along the path
items = ["res://assets/shared/prefabs/desert/boulder_sandstone_a.tscn", "res://assets/shared/prefabs/desert/boulder_sandstone_b.tscn",
         "res://assets/shared/prefabs/desert/boulder_sandstone_c.tscn", "res://assets/shared/prefabs/desert/boulder_sandstone_d.tscn"]
weights = [0.6, 0.6, 1, 1.6]
count = 120
extent = [300, 300]
clumping = 0.6
max_slope = 1.2
tilt = 12.0
cell_size = 24.0
seed = 12
```

For a hand-placed pool with no terrain lake, set the reeds along its outline instead of using a height
band: `line = [[x, z], ...]` (the polygon, closed), `line_step = 0.55`, `line_jitter = 0.7`. That is
what the bench does.

### Cost (Intel UHD 630, 1600x900, medium, golden hour; one `perf` run, 2026-12-07)

| view (places/desert-plants) | median (p95) | draws | primitives |
|---|---|---|---|
| `ShotInside`: in the grove, 60 palms, 110 bushes, about 180 reeds | 27.3 ms (40.6) | 273 | 233k |
| `ShotOasis30`: 30 m across the grove | 25.6 ms (36.9) | 197 | 199k |

A palm's frond area is half to a quarter of a pine's (pine_b is 380 m²), so a grove costs less than a
pine stand. The reeds are the overdraw to watch: they are 2.3 m cards, so keep a shoreline band to a few
hundred of them.

### What still looks weak

- In low sun the palm impostors (beyond 32 m) read a little yellower than the near crowns.
- The palm trunk is a smooth tapered tube. It has no diamond leaf-base pattern, and no frond bases where
  the crown meets the trunk.
- `shrub_desert_a` came out sparse after decimation. `tree_quiver_a` has small rosettes. `succulent_rosette`
  is small: scale it up in the scatter.
- Close up, the crossed-card prefabs (reeds, `shrub_oasis`) show their flat card bases.
- The boulder scans are granite-like and still orange in golden light. Tune `SANDSTONE_TINT` in
  `gen_scans.py`, or replace the boulders with the kit's own sandstone rock.
- `textures/oasis_grass.png` as Terrain `grass_texture` read as orange flecks at 0.2–0.4 m and was
  dropped from the bench. Use the `grass_desert_tuft` prefab sparsely instead.
- Bench only: there are no canyon walls. The reeds and pond sit in a shallow pad hollow.
