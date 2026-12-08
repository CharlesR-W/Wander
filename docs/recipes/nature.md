# Nature set: trees, rocks, cliffs and ground cover

Prefabs live in `assets/shared/prefabs/nature/` (temperate coast, moor and pine). `./wander catalog --kind props`
lists them under `prefabs/nature/` with sizes. `places/nature-set` is the worked example: 360 m terrain, a
300-tree pine stand, an 80-tree spruce grove, oaks, gorse, heather, rocks and a cliff line. Shots are taken
from 2 m, 30 m and 300 m (`ShotSpruce` for the grove), in `overcast_day` (default), and with
`WANDER_WEATHER=dusk`, `vista_clear_day` or `vista_overcast_far`.

## Pieces

| prefab | what | triangles near / far |
|---|---|---|
| `tree_pine_a`, `tree_pine_b` | Scots pine, 15 m (bare to 45%) and 11.5 m (crown from 30%): dense tufted crown of many small needle clouds | 2.2k, 2.4k / ~85 |
| `tree_spruce_a`, `tree_spruce_b` | Norway spruce / fir, 18 m and 11 m: dark narrow cone of drooping whorls to near the ground. For alpine and northern scenes; reads as a dark spired mass from 300 m | 1.1k, 0.6k / 80 |
| `tree_oak_wind`, `tree_oak_wind_b` | wind-bent oak/hawthorn leaning toward +X, 7 m and 5.5 m. Keep their yaw fixed (`random_yaw = false`, small `yaw_jitter`) so the whole moor leans one way | 1.1k–1.5k / ~90 |
| `tree_dead` | bleached snag, 9 m | 1.5k / ~90 |
| `rock_boulder_small/medium/large`, `rock_outcrop`, `rock_outcrop_b` | Poly Haven rock_moss_set_02 with convex colliders | 8k (auto-LOD) / 24k for outcrops |
| `cliff_face_a`, `cliff_face_b` | rock_face_02 at 3.6×, front −Z, about 10 m wide and 9 m tall. Line them up about 5.2 m apart and vary their yaw by ±15° and their scale by 0.85–1.2 | 29.6k (auto-LOD) |
| `cover_heather`, `cover_moor_grass`, `shrub_gorse` | 3 crossed alpha cards each, unshadowed, with their own visibility end | 6 |

## Scattering: `NatureScatter` (`nature_scatter.gd`)

Use one `NatureScatter` node per population. Read its header for every export. The essentials:

- `items`, `weights`, `count`, `extent` (with `disc`), `core` and `edge_density` give a dense core that thins out.
- `clumping` sets the size of groves and patches.
- `spacing` is measured from each prefab's `metadata/radius`.
- `ground` takes a Terrain node path.
- Use a `cell_size` of 16 m for a tree stand and 24 m for sparse items or ground cover.
- `height_band` + `height_fade` (a treeline), `min_slope` / `max_slope`, `face_downhill` + `lean`
  (cliff faces turned down the slope), and `line` (a row along a polyline: cliff faces along a wall
  foot). Examples and pitfalls: docs/fast-levels/LANDSCAPES.md "Scatter rules".

Each cell builds one MultiMesh per prefab part, so draws grow as cells × parts. A part with no visibility end
gets `draw_distance`; outdoor `veg_*` prefabs need it, otherwise they draw to the horizon.

```
[node name="PineStand" type="Node3D" parent="."]
position = Vector3(0, 0, -60)
script = ExtResource("scatter")          ; res://assets/shared/prefabs/nature/nature_scatter.gd
ground = NodePath("../Ground")
items = Array[PackedScene]([ExtResource("pine_a"), ExtResource("pine_b"), ExtResource("dead")])
weights = PackedFloat32Array(1, 1.2, 0.12)
count = 300
extent = Vector2(190, 150)
disc = true
core = 0.4
edge_density = 0.06
cell_size = 16.0
```

For terrain grass that matches the set, give `Terrain` these values: `grass_texture` set to
`res://assets/shared/prefabs/nature/textures/moor_grass.png`, `grass_tint` (0.5, 0.56, 0.36) and
`grass_height` (0.3, 0.55). For ground, use `places/nature-set/materials/ground_moor.tres`: grass_dry tinted
toward tawny.

## Why they look the way they do (2026-12-07 rework)

The first version read as pale stick trunks with flat dark or pale puffs at every distance. The causes,
all fixed at the prefab level:

- **Back faces lit from inside.** The foliage shader is `cull_disabled`, and Godot flips `NORMAL` on back
  faces, so half the cards of every crown (and of heather and gorse) were lit as if facing inward and went
  black. `nature_foliage.gdshader` now un-flips it (`FRONT_FACING`), so both faces use the authored outward,
  up-bent normal (`NORMAL_UP` 0.45 gives the crown a lit and a shaded side).
- **Pale bark.** ambientCG Bark004 is sRGB ~150, so trunks read white in daylight. Pines and spruces use
  Poly Haven `pine_tree_01`'s bark (`textures/pine_bark_*`, sRGB ~60); oak and snag tints were lowered.
- **Too little foliage, too bright.** Pines carry 3–4 small needle clouds strung along each branch (more
  silhouette per card area than a few big clouds), crowns start lower, foliage tints are darker (linear
  albedo ~0.04 pine, ~0.03 spruce). A stand now reads as one dark canopy with a ragged top from 300 m.
- **Impostor lit as a flat up-facing sheet.** Far cards set `view_normal`: lit as if facing the camera,
  bent up by the same `NORMAL_UP`, like the visible half of a near crown. `FOLIAGE_GAIN` 0.88 darkens the
  bake a little because near crowns also self-shadow (proxy blobs) in sun and impostors cannot.
- **Spruce foliage** is `textures/spruce_sprays.png`, composed by `generators/make_conifer_sprays.py`
  from real fir sprigs (Poly Haven `fir_tree_01` twig texture, `generators/src/`, gdignored): a 2×2 atlas
  of flat branch sprays, lower layers darker. Poly Haven's full conifer models (8–17 M triangles, 0.5–0.9 GB
  glTF) are far too heavy to ship or bake here; only their textures are used.

Still weak: backlit crowns at 20–80 m go nearly black in the vista looks; a Scots pine at 20 m still shows
separate tufts on bare branches (that is the species, but it reads "bonsai" up close); the per-tree dither
crossfade shows as a stipple on crowns at ~32 m in stills. A stand-level canopy mesh (one shell per wood)
would need `NatureScatter` to build it per stand; not done.

## How the trees stay cheap

- **LOD by dither, not FADE_SELF.** Godot's `visibility_range_fade_mode = SELF` moves the object into the
  transparent pass, and a tree in the fade band looks washed out. The nature shaders cross-fade per tree
  instead, inside a MultiMesh: `lod_role` 1 is the near mesh and 2 is the far mesh, each discarding the
  complementary interleaved-gradient-noise pixels between `lod_fade_begin` and `lod_fade_end` (28–36 m).
  Node visibility ranges are 4 m wider than the fade, so they only bound the cost.
- **The impostors are baked from the near mesh** by `generators/gen_trees.py`, a numpy rasteriser, with the
  same crown AO and linear tint the shader applies. Shader `vec3` tints set as `Vector3` are linear
  multipliers. Baking them as sRGB (`**2.2`) made the impostors visibly greener than the near trees.
  `edge_fade` hides a crossed card as it turns edge-on, which removes the "cypress sliver". The cards are
  trimmed to covered cells to cut alpha-test fill.
- **The shadows come from opaque proxies.** Each tree has a `Shadow` mesh, its bark plus a few k-means crown
  blobs, set to shadows-only. The visible near and far parts cast no shadow. With alpha-card shadows, the
  view inside the stand cost 72 ms (near mesh) or 22 ms (impostor cards) of shadow rendering on the Intel
  GPU. With the proxies it costs 2–3 ms.
- **Overdraw budget.** The near foliage cards' total area is the cost inside a stand. `card_k` in
  `TREES` scales a pine's cards; keep a new tree's leaf area (sum of card areas in its OBJ) near
  pine_a ~680 m², pine_b ~380 m², spruce_a ~760 m², spruce_b ~340 m².
- To change a tree, edit `TREES`/`BARK`/`FOLIAGE` in `gen_trees.py` and re-run
  `python3 -I gen_trees.py [names]`. Never edit its outputs. If a render then fails with "Failed loading
  resource ..._far.png", an import ran while the file was being written and marked it `valid=false`:
  delete that `.png.import` and render again. The foliage card art (`textures/pine_tufts.png`,
  `leaf_sprays.png`, `heather_clump.png`, `moor_grass.png`, `gorse_bush.png`) is GPT-image `--art` on
  magenta, keyed by `generators/key_art.py`, with despill and colour bleed. Heather is desaturated 40%,
  because the raw art was hot pink.

## Measured (Intel UHD 630, 1600×900, medium, dusk)

| view | frame time (p95) | draws | primitives |
|---|---|---|---|
| `ShotMid`, 30 m from the stand (2026-12-07 rework, with the spruce grove in view) | 24.7 ms (28 ms) | 292 | 345k |
| `ShotInside`, in the dense core (2026-12-07 rework) | 42.4 ms (59 ms) | 162 | 462k |
| `ShotMid` / `ShotInside` before the rework | 29.8 (39) / 41.5 (53) ms | 276 / 170 | 343k / 424k |
| `ShotVista`, across 300 m (before the rework) | 28.3 ms | 314 | — |

At `ShotInside` the profile is opaque 22.6 ms, depth prepass 10.8 ms, tonemap 5.7 ms and shadows 2.9 ms.
The cost is alpha-tested foliage overdraw, so it falls with stand density and `NEAR_END`.

The terrain and its grass cost about 18–21 ms in the floor test. Going from 80k grass instances to 0 saved
6–8 ms, because Terrain grass is one MultiMesh over the whole square. Keep `grass` near 30k on a 360 m terrain.
