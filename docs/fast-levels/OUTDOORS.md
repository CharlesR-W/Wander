# Outdoors for quick levels (2026-12-07)

A quick builder gets a whole outdoors from about 25 layout lines: an environment preset, a terrain
(an island with sea, beach, grass and boulders, or rolling fields into fog), a tree line, outdoor
modules joined by `open` sockets, and a facade around the indoor modules. Showroom:
`places/mod-out` (its `layout.toml` is the worked example; shots in `_shots/presets/`). The join
rules are in MODULES.md, "Addition (2026-12-07): outdoors".

## Environment presets: `assets/shared/environments/<name>.tscn`
Each is one `Weather` node (core/kit/weather.gd) with one look (`looks/<name>.tres`, polar_sky shader
plus Weather metadata) and one ambience bed (low-passed and ducked inside `Indoors`). Layout:
`environment = "<name>"`; the scaffold instances it as `Environment` and writes no WorldEnvironment.
Root metadata: `summary`, `shadow_policy`, `ground_material`, `ground_footstep`, `ground_shape`, `frame_ms`.

| preset | look | light and shadows | bed | showroom ms (Intel, 1600×900, medium) |
|---|---|---|---|---|
| `foggy_island` | grey-green overcast, depth fog 4–150 m | no directional light | env_sea | 19–31 |
| `night_rain` | dark low cloud, rain streaks (Weather particles; lamp-lit), volumetric haze | no moon; Fixtures only | env_rain | 19–31 |
| `dusk` | low warm sun, violet zenith, warm haze | sun shadows, 2 splits, 30 m | env_birds_wind | 31–40; up to 44 looking out of a door (known limit, below) |
| `overcast_day` | bright flat sky, light haze | no directional light | env_birds_wind | 22–32 |
| `night_stars` | stars, pale moon | moon shadows, 25 m | env_crickets | 30–36; 40–42 looking out of a door |
| `blizzard` | the polar blizzard, unchanged | no sun; volumetric fog | arctic_blizzard_field | 15–34 |

What was switched off to get there: volumetric fog everywhere except `night_rain` and `blizzard`
(depth fog does the distance); no directional light in overcast and rain presets (an unshadowed sun
would light the interiors); precipitation machinery off in dry presets; dusk/night shadow distance
cut to 30/25 m (saved 3–5 ms outdoors). Lamps in modules are unshadowed.
- **Known limit: looking out of a door from inside** (dusk, night_stars): 39–44 ms median, p95 48.
  `perf --profile`: opaque pass 17 ms, depth pre-pass 8, tonemap 5, sun shadows only 2.5. The cost
  is the room plus the whole lit outdoors behind it (alpha-tested grass and tree cards, terrain), so
  shadow settings don't help. Levers if a level needs it: fewer `grass`, a lower `Treeline.count`,
  or a door that faces the water rather than the land.
- `Weather.indoor_fog` (new, default 0 = old behaviour): share of outdoor depth fog kept indoors.
  Presets set 1 (0.6 blizzard), so the view out of a door stays fogged; fog begins beyond room size.
- Measuring all presets in one `perf` run: give the place's `Environment` every look
  (`places/mod-out/place.tscn`) and step `--floor-steps 'set:Environment:transition_time=0.0,set:Environment:state="dusk",…'`.
  Single preset shots: `WANDER_WEATHER=<preset> ./wander shots <slug>`.

## Ground, water, edges
- **`Terrain`** (`core/kit/terrain.gd`, extends Snowfield without changing it): `[terrain]` in the
  layout, any property. `shape = "island"` (`island_radius`, `shore`, `sea_depth`, `coast_noise`) or
  `"field"` (`rim` = hills beyond the walkable square, `edge_walls`). `center = [x, z]` moves the
  island/field. `water = true` + `water_level`: a render-only sea plane (`core/look/water.gdshader`:
  opaque, two scrolling noise normals) and invisible `wade_walls` where the ground drops under water.
  `pads` (from the modules' ground contacts) hold the ground under every module; `clear` (module
  bounds) keeps scatter off them. `grass = N`: alpha grass cards (one MultiMesh, fade by 45 m);
  `rocks = N`: lichen boulders (boulder_01, auto-LOD, box colliders) along the shore or the outer field.
  `shape = "map"`: heights from a height map made by `wander landform` (landscapes of 300–500 m with
  land beyond: docs/fast-levels/LANDSCAPES.md).
- **Ground materials** (`assets/shared/environments/ground/`, shader `core/look/terrain.gdshader`):
  grass / sand below `water_level + beach` / rock on slopes and in patches, `wet` for rain.
  `grass_shore`, `grass_wet`, `grass_dry`, `lot_wet` (wet asphalt + gravel). Snow: leave `material`
  empty (Snowfield's snow).
- **Per-area ground:** the material's second layer (sand/dirt/gravel) and third (rock) can be painted
  in rectangles. `[terrain] worn = 0.6` paints the second layer at every outdoor module's socket
  (gates, path ends, jetty head), grown by that much; `patches_b = [[x, z, w, d], …]` (a path, a yard,
  a beach band) and `patches_c` (bare rock) add world rectangles, up to 16 each, soft edges 1.2 m.
  `beach` (m above `water_level`, `grass_shore` 0.4) sets the sand line.
- **`Treeline`** (`core/kit/treeline.gd`, `[[treeline]]`, repeatable): the world's edge in three
  layers, one draw each, unshadowed. `bank = true`: a continuous low landmass across the water
  (`bank_height`, `bank_relief` rolling crest, ends of an `arc` slope into the sea over `taper_m`).
  `bands = 2`: continuous forest-edge ribbons (`art/forest_band.png`, undergrowth at the foot, so
  no gaps and no trunks). `scrub_height`: a heath ribbon at the waterline. `count`: single tree
  cards rooted in the bank breaking the skyline (keep `height` near `band_height`, or they read
  as spikes). Islet: a second `[[treeline]]` with `arc` ~14, small `depth`, `taper_m` ~7.
  Dark hill line for night: `bands = 0`, `count = 0`, `bank_height` 11, `bank_relief` 5,
  `bank_color = [0.07, 0.08, 0.07, 1]` (4 numbers = Color); reads in `night_stars`, `night_rain`
  and as grey hills in fog (`places/mod-out-tower`).
  mod-out's layout has the tuned values (shore at 80 m, fogged to a silhouette in `foggy_island`).
  Edges available: sea to the horizon, rolling fog field, `rim` hills, a wooded far shore, islets.

## Plants and props: `assets/shared/prefabs/outdoor/` (26 prefabs, showroom `places/mod-out-props`)
Each is a scene with root metadata `radius`, `scatter`, `summary`, `tris`; colliders where solid.
`veg_*`: shrubs (tall/wide/small, sparse twiggy), fern / fern_clump, weeds, grass_tuft, stump (41k tris).
`prop_*`: rock_moss a–d, driftwood(_pile), rowing_boat (origin at keel: y = water_level − 0.16),
buoy (origin at waterline; blinking red lamp, one small light), bollard, rope_coil, bench, signpost,
stone_wall (2 m, tiles end to end), barrel_wood/plastic, crate_wood/stack. Poly Haven has no
budget-friendly 3D tree, dense bush or grass clump: trees stay cards on the `Treeline`.
- **Scatter:** `[terrain] props = ["veg_fern_clump", "prop_rock_moss_a", …]`, `props_count`, `props_near`
  (m from module edges): placed on dry, flattish land, off modules and each other. `grass_margin`
  (default 0.6) keeps grass cards that far off modules; mod-out uses 1.2 with 140 props (98 fit).
- **Hand-placed:** `[[prop]]` tables, `scene` (prefab name or res:// path), `pos = [x, y, z]` world,
  `yaw`. Scatter keeps 1.2 m off them.
- Footstep kinds now include `stone` (Freesound 409610, CC0).
- `walk` treats grass cards and plants without colliders as obstacles: keep routes on modules or
  `clear` a strip.

## Outdoor modules (`assets/shared/modules/source/out_*`)
`out_porch` (stoop + canopy + sconce; `door` N to a building, `open` S), `out_yard` (8×8 cottage
garden, `open` N/E/S), `out_jetty` (2.4×10 m on posts, side colliders, lantern; `open` at the land
end), `out_path_slope` (rises 1.5 m in two flights; `open` at y 0 and 1.5), `out_lookout` (terrace
1.2 m up with railing, bench, telescope; `open` at the foot). One unshadowed light each.
`out_tower`: octagonal rubble lighthouse/keeper's tower, 6.4 m across: plinth, corbelled cornice
under the parapet, flat ashlar door fronts (a porch canopy sits flush); ground floor with door
sockets S and N (N: back door under the stair), upper room (y 3.4) by a spiral stair, lookout deck
(y 6.8), lantern with two slowly sweeping beams (`light_volume`; hide `Lantern/Beam` for a plain
tower). Indoor, 3 unshadowed lights, `nav_partition = 2`. Best shots: `places/mod-out-tower/_shots/best/`.
Faint vertical lines remain on the round inner wall in daylight (facet creases).

## Facades (`core/kit/facade.gd`, `[[facade]]`)
Cladding 1 cm outside the modules' outer bounds, stone plinth, gable/flat roof with eaves, corner
boards, chimney, sign (Label3D on a board), fake windows (glass at the module wall behind a real
reveal; `lit` glows). Door cuts come from the scaffold. One mesh, about 5 draws, no collision.
Rectangular groups at multiples of 90° only. Under day and dusk presets the scaffold cuts an `open`
window (no glass) over each module `DaylightWindow` on the envelope, so the sun and the view come
through (MODULES.md "Windows"); under night presets module windows stay covered (fake ones go on top).
One facade per rectangular mass: a window recessed behind another module's facade wall gets no cut.

## Vistas: sky and far land (2026-12-07, revised the same day)
For sweeping views: a sky that sets the mood and gives the light a direction, and land out to the
horizon. Two drop-in parts: a `vista_*` environment preset and a `FarLand` node. Showroom:
`places/vista-sky` (island, tower and lookout for scale; markers N/E/S/W/Shore). Sheets per preset
and before/after pairs from the four landscapes: `places/vista-sky/_shots/compare2/`.

| preset | sky | light | fog (exponential) | wind (m/s) | ms N / S (Intel) |
|---|---|---|---|---|---|
| `vista_clear_day` | photographed cumulus (`kloofendal_48d_partly_cloudy_puresky`) | sun 48° up, shadows 40 m | 0.0003, blue | 3.4 | 21.0 / 19.2 |
| `vista_golden_hour` | photographed sunset deck (`belfast_sunset_puresky`) | sun 6° up, warm, shadows 30 m | 0.0006, mauve | 1.7 | 20.4 / 21.4 |
| `vista_overcast_far` | photographed grey cumulus (`overcast_soil_puresky`) | none (sky ambient only) | 0.0005, grey | 4.9 | 16.9 / 15.3 |
| `vista_moonlit` | procedural: moon, stars, moonlit cloud streaks | moon 20° up, 0.6, shadows 25 m; blue ambient | 0.0006, night blue | 1.3 | 20.0 / 21.2 |
| `vista_blue_hour` | procedural: deep blue dome, warm afterglow band in the west, first stars | faint unshadowed light 3° up | 0.0005, dusk blue | 1.1 | 19.1 / 16.2 |
| `vista_storm_light` | the overcast photo darkened to slate | low warm sun (16° up, 2.4) under the deck, shadows 40 m | 0.00045, slate | 7.6, gusty | 20.1 / 18.8 |
| `vista_haze_noon` | the cumulus photo washed pale | sun 68° up, shadows 40 m | 0.0009, warm white | 0.9 | 20.3 / 19.5 |

Frame times: medians, Intel UHD 630, 1600×900, medium, off-screen, N and S views of vista-sky, one
`perf` run stepping the states (`--floor-steps 'set:Environment:transition_time=0.0,set:Environment:state="vista_clear_day",…'`
from `WANDER_WEATHER=overcast_day`). `overcast_day` there: 16.8 / 15.4. `vista_overcast_far`, which
has everything here (FarLand, photographed sky, drift layer) except a sun, costs the same as
`overcast_day`; the 2.5–6 ms of the others is the shadowed directional light.

**Using them.** Layout `environment = "vista_golden_hour"` (the scaffold instances it like any preset).
Turn the sun to suit the place with the Weather's `sun_azimuth` (a place override); don't copy the
look to brighten it (the moonlit preset now reads everywhere: silvered ground toward the moon, dark
blue-grey but legible away from it). Far land is one node per range (`[[farland]]` in a layout):
```
[ext_resource type="Script" path="res://core/kit/farland.gd" id="farland"]
[node name="Ranges" type="Node3D" parent="."]
script = ExtResource("farland")
radius = 900.0          # nearest layer (m); layers step geometrically out to far_radius
far_radius = 3200.0     # keep under ~3500: the camera's far plane is 4000 m (bands end by 3800)
layers = 3
height = Vector2(90, 560)   # ceiling of the crests, nearest / farthest layer (most crests reach 50-80 %)
arc = 210.0             # degrees; arc_center 0 = -Z, clockwise from above (as Treeline)
coverage = Vector2(0.6, 1)  # share of the arc that is land: < 1 breaks it into massifs and islands
ridged = 0.7            # 0 rolling downs .. 1 alpine ridges; cliff = 0.7 for sea cliffs/headlands
snow_line = 240.0       # optional snow caps (world y); bare rock in the rock_band (260 m) below
```
Colours: `color`/`far_color` (albedo, near and far layer), `rock_color` (steep faces and the band
under the snow). In a layout give colours as 4 numbers (`[0.32, 0.34, 0.3, 1]`): 3 numbers become a
Vector3 and the node silently keeps its default colour. One draw per layer, unshadowed, about
20–30k vertices per layer for a full ring.

**Shapes.** A layer's face toward the centre runs `front_run` (1.4) × its height, about 35°
on average (less with `cliff`, which keeps its steep face): bands too shallow for their height grow
inward (never nearer than 0.4 × radius), and tall layers get broader features along the arc and
broader massifs, so 1000–1500 m ranges read as massifs rather than needles. No face along the arc
is steeper than about 55° (massif ends, ridged spikes). Normals are taken over about one row's
depth across the arc, which removed the vertical streaks; the shader adds gullies across the fall
line and broad spurs, forest/meadow patches below the treeline and rock streaked by the gullies.

**How the distance works.** Exponential fog (`fog_mode = 0`) with `fog_aerial_perspective` 0.6–1:
distant things fade toward the sky colour *in their direction*, which reads as aerial perspective and
hides every seam with the sky. At density 0.0005, ground at 300 m is 14% fogged, at 2 km 63%.
`fog_sky_affect = 0` keeps the clouds crisp. FarLand corrects Godot's fog in two ways (both in the
vertex shader, by shortening the distance the fog sees while the picture's depth stays true):
`haze_height` (1100 m) thins the haze with altitude, so peaks and snow stand clear above hazy valleys,
and `backlit` (0.9) clears it toward a low sun or moon (FarLand finds the scene's DirectionalLight3D
itself and follows it), so ranges toward the glare stand as layered dark silhouettes instead of
fading pale. Set either to 0 for the plain fog. No volumetric fog in these presets. The older
presets keep depth fog ending at 150–900 m, so under them FarLand dissolves to a faint silhouette.
The sea: Terrain's water plane runs to its `horizon` (3 km); FarLand's foot (`base` −45 m) sits under it.

**The sky** (`core/look/vista_sky.gdshader`, usable in any look). `pano_mix = 1` shows an
equirectangular HDR, turned so its sun sits behind the DirectionalLight (`pano_sun_u` = the sun's
column / width in the image; with `pano_follow_sun` a look's `sun_rotation` or the place's
`Weather.sun_azimuth` turn the sky with it). Set the look's sun elevation to the photo's. Below the
horizon the image is replaced by its horizon row fading to `ground_color`. `pano_clamp` caps the
brightest value with its hue kept; `pano_saturation` and `pano_tint` re-grade a photo (storm light and
hazy noon reuse the overcast and cumulus photos). With `pano_mix = 0` it is a procedural dome:
`clouds` (lit, self-shadowed, silver edges toward the light; `cloud_stretch` for streaks), `moon`,
`stars`, `sun_horizon_glow` with `sun_horizon_tint` (blue hour's afterglow). No TIME, so the radiance
map renders once. New photographed sky: `wander asset get polyhaven:<id>_puresky --res 4k`, set its
`.hdr.import` to `compress/mode=2` + mipmaps, find the sun column.

**Drift.** A photographed sky is a still, so the vista presets carry `Environment/Drift`
(`assets/shared/environments/vista_drift.tscn`): a slow, faint second cloud layer (high wisps; slate
scud under storm light) on a dome around the camera at 3.9 km, behind all land. Its settings are the
current look's `metadata/drift` dictionary (opacity, coverage, colours, energy, scale, stretch,
`wind_deg`, `speed` in deck heights per minute); a look without it hides the layer, so transitions
and the showroom's state switching are safe. It is a mesh, not part of the sky shader, because TIME
in a sky shader makes Godot re-render the radiance cubemap every frame; as a mesh it is one
alpha-blended draw (inside the measurement noise). Turning the photo itself (with the sun) is
`time_drift` in the ambient kit: it keeps the light and the photographed sun together, but at a
rate that keeps shadows plausible (3° in 10 min) the clouds barely move, which is why the layer exists.

**Wind.** Each vista look sets `metadata/precip_wind` (m/s, horizontal; no precipitation is
involved: the presets have `precipitation = false`) and storm light `storm = 0.4`. Read it with
`Weather.wind_vector()` (the current, transition-lerped wind times any storm gust multiplier) and
`Weather.gust()` (0..1); AmbientWind still reads the private `_cur["precip_wind"]` and should switch.
Places with an `AmbientWind` under a vista preset now take its direction from the preset unless the
wind node has `follow_weather = false`.

**Still wrong.** Faces of the nearest FarLand layer seen from ~1 km are smoother than real rock (one
noise normal, no texture); golden-hour ranges 30–60° off the sun are still hazy-pale (only the
directly backlit ones go dark); the drift layer is a soft-edged noise, convincing as thin cirrus and
scud but not as cumulus; blue hour's near ground is very dark (lamps carry it).

## Ambient life: slow motion (2026-12-07)
A still landscape reads as a diorama, so give every outdoor place some slow motion. Instance
`assets/shared/prefabs/ambient/wind.tscn` once. It makes Terrain grass and Treeline cards sway in
gusts that travel across the field, with no layout change. Then add whatever suits the place:
`cloud_shadows` (sunny looks), `birds_flock` / `birds_gulls` / `bird_raptor` (node 15–120 m up),
`air_motes` / `air_fluff` / `air_leaves` (these follow the camera), `mist_hollow`, `sea_spray`,
`shoreline` (surf on a Terrain coast), `time_drift` (the sun sinks 3° over 10 minutes and a
photographed sky turns with it), and `wind_sway` as a child of any plant instance. Everything on in
`places/ambient-show` adds 2.2–2.9 ms on Intel at 1600×900, medium: 23.0–23.4 ms in all, against
20.1–21.2 ms with the kit hidden. Details, per-part costs and motion strips (stills can't show motion):
docs/recipes/ambient-life.md.
