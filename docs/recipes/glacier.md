## Glacier: ice tongue, ice step with a cave, a ship in the ice, refuge hut (2026-12-07)
Showroom: `places/glacier-show` (blue hour; `vista_clear_day` works too). Kit: `core/kit/glacier/`,
prefabs `assets/shared/prefabs/glacier/`, landform recipe `tools/wander/landforms/glacier.py`.
Built on the ice kit (`IceCavern`, ice scallop/crack textures, `ice` footsteps, `arctic_ice_*` loops),
the landmarks kit (`lm_shipwreck`) and the landscape method (docs/fast-levels/LANDSCAPES.md).

### Pieces
- **`GlacierSurface`** (`glacier_surface.tscn`, `core/kit/glacier/glacier_surface.gd`): the ice as an
  overlay heightfield over a map Terrain, read from `terrain/glacier.r16` + `glacier.json` +
  `glacier_paint.rgba8` (written by the recipe; found beside the Terrain's `height_map`). Crevasses are
  made per vertex across the flow (chevron, pinch, a crossing "blocky" family for seracs), blue walls, dark
  bottoms; ogive dirt arcs and debris streaks follow the flow axis; old snow above `firn_line`. LOD chunks
  (near 0.5 m to 80 m, mid 1.5 m, far 4 m with skirts), a 1 m `HeightMapShape3D` with walls along
  crevasses deeper than 1 m (you can't step in), and no crevasses within `route_width` of the marked
  `route` in the json. Cached in `user://glacier_cache/`. 583k/69k/27k tris near/mid/far.
- **`GlacierCave`** (`glacier_cave.tscn`, `glacier_cave.gd`, extends `IceCavern`): the ice step. The
  glacier above its top (G from glacier.r16) is one more void of the cavern, so the cliff, the mouth,
  the passages, the chamber and the glacier top are one scalloped surface. `region` must match the
  recipe's `REGION` and its sides must be buried in rock (the recipe's gate). `windows` (local AABBs):
  faces inside get `glacier_window.tres`, see-through ice. Per-vertex `interior` shuts the sun and sky
  out deep inside, `glow` lights thin ice blue (the cave needs no lights). The prefab carries the
  ship (lm_shipwreck x1.25, broadside to the cliff, turned 180 deg so its planked side faces out), five warm
  portholes, a warm glow quad among its bare ribs, a lamp, a CSG mast through the glacier top, the
  `CaveTone` AmbientZone (`arctic_ice_cavern`) and two creak SoundPoints (chamber; at the ship).
- **`lm_refuge_hut`**: stone refuge 11 x 11 m with terrace, two lit windows; door and terrace -Z.
  Generator `generators/gen_lm_refuge_hut.py`.
- Materials: `glacier_surface.tres` (mode 0), `glacier_massif.tres` (mode 1, the cave), `glacier_window.tres`,
  `ground_glacier.tres` (terrain: grey gravel moraine, rock, old snow from 118 m).

### The thing seen inside the ice (glacier_window)
The window pass reads the screen and depth: what is behind is darkened (`behind_light` 0.3: objects
in ice get only scattered light), tinted by `absorb` per metre (red first) and veiled by `scatter`;
past `max_depth` (14 m) only deep ice shows. The deep ice is **albedo** (lit like the cliff), so a
window has no box in any light; only what is seen through it is emission. So a hull reads as a dark
silhouette and its lit portholes glow. Rules that mattered:
- Put the hull 2-5 m behind the face. Window faces cast shadows too (no sun on the hull), but past the
  look's shadow distance the hull is sunlit and reads pale by day: the read is strongest at blue hour
  / dusk / night (warm portholes against blue ice) and weaker by day beyond ~100 m.
- Make the window cover the whole cliff (here x -40..40, y 3..37): a small window shows as a panel.
  Feather 3 m at its bottom. Keep its bottom above the mouth's arch.
- The terrain under the massif's ice must be carved below the cave floor (the recipe does it under the
  whole region): buried terrain shows through the window as grey slabs.
- Light inside the ice: emissive quads (portholes, a glow behind ribs) beat an OmniLight; the screen
  copy keeps HDR, so emission 2.5 survives `behind_light`.

### Landform recipe (`tools/wander/landforms/glacier.py`)
U-valley, a glacier tongue flowing +Z with a rounded broken snout and an outwash plain with a braided
melt stream, lateral moraines with the path on the west crest, a shelf for the hut beside the path, and
an ice step at the head (`FACE_Z`) spanning between gate rock. It writes height/paint plus the glacier
files and prints the cave `[[prop]]` pos and the ice heights along `ROUTE` (the marked line from the
moraine to the mouth). About 80 s. The path's last leg ramps down to the ice (the moraine stands 2-3 m
above it). The cave floor = the forecourt ice (`cave_y`), so the mouth has no step.

### Worked snippet (layout.toml)
```toml
environment = "vista_blue_hour"          # or vista_clear_day (weaker hull read by day)
[terrain]
shape = "map"
material = "res://assets/shared/prefabs/glacier/materials/ground_glacier.tres"
height_map = "res://places/<slug>/terrain/height.r16"
footstep = "gravel"
[[prop]]
name = "Glacier"
scene = "res://assets/shared/prefabs/glacier/glacier_surface.tscn"
pos = [0, 0, 0]
[[prop]]
name = "Cave"                            # pos printed by `wander landform`
scene = "res://assets/shared/prefabs/glacier/glacier_cave.tscn"
pos = [34.0, 41.54, -62.0]
[[prop]]
name = "Hut"
scene = "res://assets/shared/prefabs/glacier/lm_refuge_hut.tscn"
at = [-45, -10]
yaw = -90
# markers on the ice need [x, y, z] (the terrain is 4 m under it); use the printed ROUTE heights
waypoint = [ { at = [2, 39.5, -44] }, { at = [30, 41.7, -55] }, { at = [34, 41.8, -75] } ]
```
Sound: `places/glacier-show/extras.tscn` (a `[[prop]] scene = "./extras.tscn"`): one Soundscape with
`wind = 0.6`, birds/insects/gulls at -60 dB and bird/owl/dog/sheep/bell events off, rocks and gusts x1.5.
The cave brings its own tone and creaks. Spindrift: no glacier-specific effect yet; the polar `clear`
look (weather-and-polar.md) has ground drift but its own sky.

### Measured (2026-12-07)
Intel UHD 630, 1600x900, medium, blue hour: ShotMoraine 32.7 ms median / 40.1 p95, ShotFace 32.5 / 40.4.
`walk glacier-show`: spawn -> moraine -> hut -> onto the ice -> forecourt -> passage -> chamber, all ok.

### Weak / open
- The chamber is one uniform blue honeycomb (IceCavern scallops); it wants a feature or an event.
- Gate rock reads as smooth grey slabs from the ice; cliff prefabs (rock-forms, nature) along it would help.
- `ShotBack` (looking down-valley) shows a grey far wall with a vertical seam (FarLand/horizon).
- The hut's shelf is low by the path: on the valley wall it hid behind its own shoulder and `L.path`
  could not climb the wall (zigzag legs fight over the pixels between them).
