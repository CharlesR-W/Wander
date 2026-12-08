# Ambient life: slow motion everywhere (2026-12-07)

A still landscape reads as a diorama. These parts add slow motion that costs little: plants moving in
travelling gusts, cloud shadows crossing the land, birds, things in the air, surf, and a slow drift of
the sun. Each part is one node with a few exported properties. Scripts are in `core/kit/ambient/` and
prefabs are in `assets/shared/prefabs/ambient/`; `wander catalog --kind props` lists them. The showroom
is `places/ambient-show`, an island under `vista_clear_day` and `vista_golden_hour` with one marker per
effect.

**Shots can't show motion.** `python3 places/ambient-show/motion.py [effect ...]` renders 4–6 frames from
one view, 0.5–5 s apart, and writes a strip PNG and a looping GIF to `places/ambient-show/_shots/motion/`.
It only passes repeated `--view` arguments with `--settle N` to `wander shots`; the harness runs at a
fixed 30 fps, so N frames are N/30 s of scene time. Copy it for another place. To see where things
moved, compare frames with an amplified difference image (numpy).

## The parts

| prefab (script) | what it does | how |
|---|---|---|
| `wind` (`AmbientWind`) | the place's wind, one per place: `toward_deg` (0 = toward −Z, clockwise), `speed` (m/s at which gusts travel), `strength` (0 calm, 1 breeze, 2 strong), `gust_size` (m) | Each frame it sets the uniforms of every material that has the wind include. It also swaps Terrain grass and Treeline cards (`core/look/foliage.gdshader`) to `grass_wind.gdshader` at runtime (`adopt_grass`). The other parts get direction, velocity and the local gust from it. It uses the Weather's `precip_wind` when that is set (storm looks). |
| `wind_sway` (`WindSway`) | plants sway | Add it as a child at the root of a plant instance. Its StandardMaterial3D surfaces get a `foliage_wind.gdshader` copy (albedo, alpha cut, normal map and roughness are carried over; one copy per source material, shared). Sway is `sway` m at `sway_height`, growing with height². |
| `cloud_shadows` (`CloudShadows`) | soft cloud shadows drift downwind at `cloud_speed` m/s over land, sea and FarLand | One Decal 3 × `tile` (1.6 km) wide that follows the camera. Its texture is a seamless mask tiled 3 × 3 and built at start (FastNoise). `coverage` is a true share of the sky; `strength` is how much albedo is removed. |
| `birds_flock` / `birds_gulls` / `bird_raptor` (`Birds`) | rooks wheeling on a wandering loop; gulls circling loosely and gliding with bursts of flaps; one buzzard soaring | One MultiMesh draw. Every bird is posed in `birds.gdshader` (path, banking, wing flap), with no CPU work per bird. The node is the centre of the path, placed 15–120 m up. |
| `air_motes` / `air_fluff` / `air_leaves` (`AmbientAir`) | dust glinting near the eye; seed fluff riding the wind; leaves tumbling through in gusts | GPUParticles3D boxes that follow the camera, shifted upwind. Fluff and leaves thin out in lulls (`amount_ratio` follows the gust at the camera). They fade out within about 1 m of the eye. |
| `mist_hollow` (`AmbientAir` "mist") | low mist lying in a hollow and creeping downwind | 18 large soft sprites in a box (`extent`) at the hollow floor, with proximity fade on the ground. They are tinted by the look's fog colour. |
| `sea_spray` (`AmbientAir` "spray") | white spray thrown up at rocks or a cliff foot every `period` s | A continuous emitter switched on for 0.7 s per wave, tinted by the fog colour. |
| `shoreline` (`Shoreline`) | surf: breaker lines roll in from 9 m out in broken lengths, foam runs up the waterline, lace is left on the backwash | One alpha strip on the sea. The coast comes from marching rays in to the Terrain's waterline; the sand hides the landward half. |
| `time_drift` (`TimeDrift`) | the sun sinks `elevation_deg` (−3) and swings `azimuth_deg` (3) over `minutes` (10), so shadows creep and a `pano_follow_sun` sky turns with it | It moves Weather's `_Sun` in steps every 4 s, so the sky's radiance map re-renders once per step instead of every frame. `to_state` instead calls `Weather.set_state(to_state, minutes * 60)`, the existing mechanism, which also lerps fog and sky but re-renders the radiance every frame. `WANDER_DRIFT_SCALE=60` speeds it up for checking. |

The sea (`core/look/water.gdshader`) already moves: it scrolls two noise normal maps with TIME.

## Cost (Intel UHD 630, 1600 × 900, medium, one `perf --floor-steps` run, ±0.5 ms noise)
Views are `places/ambient-show` Vista (grass, island, range, birds) and Coast (surf, spray, gulls).
With everything on they took 23.4 and 23.0 ms; with every part hidden, 21.2 and 20.1 ms. The whole kit
therefore costs 2.2–2.9 ms.
- Cloud shadows: 0.6 (Coast) to 1.3 ms (Vista). The decal is sampled on every pixel of land and sea.
- Birds: 0 ms (one draw, about 200 triangles).
- Air (motes, fluff, leaves, mist): 0 (Coast) to 1.2 ms (Vista, with the mist sprites at the edge of the view).
- Shoreline: 2.3 ms in Coast, where the surf fills the foreground, and 0 in Vista. It has since dropped
  specular (untimed). If that matters, narrow `width` or leave the strip out of places where nobody
  stands on the beach.
- Wind on grass: not separable (the shader stays swapped); it adds a few ALU ops per vertex.
- TimeDrift: one sky-radiance re-render every 4 s.

## Adding it to a place (scene text)
```
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/ambient/wind.tscn" id="a_wind"]
[node name="Wind" parent="." instance=ExtResource("a_wind")]
toward_deg = 60.0
[node name="Clouds" parent="." instance=ExtResource("a_clouds")]          # sunny looks only
[node name="Flock" parent="." instance=ExtResource("a_flock")]
position = Vector3(-20, 32, -45)
[node name="Sway" parent="Shrub" instance=ExtResource("a_sway")]         # one per plant instance
sway = 0.14
sway_height = 1.6
```
Put the parts under one `Ambient` node so that `perf --floor-steps 'hide:Ambient/Clouds,…'` can price each one.

## Gotchas found building it
- **DirectionalLight3D ignores `light_projector`.** Only omni and spot lights take one, so cloud shadows
  are a decal. A decal darkens albedo, not just sunlight, so shade under trees gets a little darker
  too. That doesn't show at strength 0.6.
- **Abutting decals show seams.** At a distance the decal atlas's mipmaps bleed at each texture's edge,
  and four tiles side by side left pale crosses on the land. Use one decal three tiles wide.
- **A decal mask belongs in alpha:** give it a white texture and `modulate` the colour. A texture
  generated with black RGB and the mask in alpha drew nothing.
- **NoiseTexture2D made in code samples as black** for a while, because it is generated on a thread.
  Build the image synchronously with `FastNoiseLite.get_seamless_image()` and wrap it in an
  ImageTexture.
- **`cull_disabled` strips seen from above are back faces,** and Godot flips their normal, so the surf
  rendered dark. Set `NORMAL` to world up in the fragment shader.
- **GPUParticles `one_shot` + `restart()` emitted nothing** in the harness. Switch `emitting` on and off
  instead.
- **Varyings can't be written inside shader include functions.** `wind_offset()` returns the gust
  through an `out` parameter.
- Additive motes under 2 cm don't show at 1600 × 900. 3 cm with a hard core reads as dust in low sun.

## Hooks for other owners
- **Terrain** (`core/kit/terrain.gd` `_scatter`): `mat.shader = preload("res://core/kit/ambient/grass_wind.gdshader")`
  in place of `FOLIAGE`. It takes the same uniforms; `sway` there means metres at the card top in a full
  gust (default 0.12). AmbientWind already does this at runtime, so the line is only needed if grass
  should sway without a Wind node.
- **Nature set** (`nature_foliage.gdshader`, `nature_bark.gdshader`): replace the two `sin(TIME…)` sway lines with
  `#include "res://core/kit/ambient/wind.gdshaderinc"` and
  `float g; VERTEX += wind_offset(origin + (wv - origin) * 0.15, k * k, MODEL_MATRIX, g);` (`k` = height / sway_height,
  `wv` = world vertex). Drop their own `sway` uniform, since the include declares it. Bark and leaves must
  use the same call, or leaves slide off branches.
- **Weather**: a public `wind_vector()` (horizontal m/s with the storm veer and gust) and `gust` would
  replace AmbientWind's read of the private `_cur["precip_wind"]`. The vista looks have no wind;
  `metadata/wind = Vector3(...)` there would let presets set it.
