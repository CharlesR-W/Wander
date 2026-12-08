## Arctic Station: arrival wing (`places/arctic-station/wings/arrival.tscn`, dev place `places/as-arrival`, 2026-12-06)

- **Storm door with a closer**: `places/arctic-station/props/arr_storm_door.gd` extends `door.gd`. It swings shut
  `auto_close` s after the player is `clear_distance` m from `doorway_offset` (the doorway centre in the hinge frame,
  measured from the *closed* basis). It fades an optional `draught` AudioStreamPlayer3D in and out with the leaf, and
  plays `open_sound` and `close_sound`. Leave `door.gd`'s `sound` empty.
- **Weather-keyed wind zone**: `places/arctic-station/props/arr_wind_zone.gd` is an Area3D whose `streams` and
  `volumes` dicts are keyed by Weather state, with `"default"` as the fallback. It reacts to `state_changed` and
  crossfades over `fade_time`. Cover the outdoors with box shapes that leave the buildings out. Inside, a muffled copy
  of the same wind at about −17 dB makes the outside → inside step loud.
- **A lamp you can see through a blizzard**: Light3D fog contribution and emissive FogVolumes do not survive volumetric
  fog at 20 m or more. What reads is an emissive lens: a small sphere (r 0.085) on the fixture with emission energy
  about 30, plus a frosted window pane (`arr_frost`: transparent, backlit, emission 0.8) lit from behind by an
  unshadowed lamp.
- **Footprints**: decals 0.5 × 1.4 × 1.5 with a print albedo of (0.58, 0.64, 0.76) and alpha × 0.85
  (`arr_prints_*`, made by `places/arctic-station/materials/arr_textures.py`). Prints any closer to the snow's colour
  disappear in the haze.
- **Guide rope**: `CSGPolygon3D` in path mode with `path_node = NodePath("../GuideRopeLinePath")`. The path is *relative to the
  polygon*; a sibling name without `../` renders nothing, and no error is printed.
- **Doors in the snow**: the snowfield sits a few cm below a Room floor, so the lip plus a 2.4 cm threshold plate
  (about 9 cm) meets the capsule's rounded bottom at more than 45° and acts as a wall. The navmesh still links it, and
  `walk` reports "stuck". Put a collision-only ramp (StaticBody3D + BoxShape3D, about 11°) outside the threshold. A
  0.8 m doorway with an inward leaf is also too narrow for the walk navmesh (agent r 0.3): use 0.9.
- **Warm focal point through the storm**: an amber lens (emission (1, 0.7, 0.4) × 18; white lenses clip) plus a
  separate unshadowed `SpotLight3D` aimed down and out, with `light_volumetric_fog_energy` 4. That casts a visible cone
  and a warm pool on the doorstep. Also a warm-tinted frosted pane (`arr_frost`: albedo alpha 0.5, emission × 0.32)
  and, for the clear pane, `arr_glass_warm.tres`: a copy of glass_clear with a warm tint at alpha 0.22. Seen from
  outside, the interior gets the storm's cool grade, so a lamplit room behind plain glass reads grey.
- **Warm lamp glow from far off** (`places/arctic-station/materials/arr_halo.gdshader`): a warm version of
  `fr_beacon_halo` with a near fade (6 m → 18 m), so it shows only where the real light can't (the spawn at 54 m), plus
  `quad_scale`. **The `walk` navmesh is baked from visual meshes**, so a 2 m halo quad by a door was a wall, and walk
  quietly routed 130 m round through another building. Author the QuadMesh at 1 cm, scale it in the shader, and set
  `extra_cull_margin`.
- **Indoors box at a wall that holds a door** (second pass): the Indoors probe blends over the last 0.25 m (plus
  0.05). A box stopping at the inner wall face leaves that face sky-lit (cool and pale), and a box reaching the outer face
  lights the door leaf's outside warm-brown. Put the leaf toward the outside face (hinge 0.1 m out, leaf in the outer
  half of the wall), and end the box about 0.2 m into the wall. Both faces then read right.
- **Door closer vs `walk`**: `arr_storm_door` counts down only after the player has been in the doorway since the door
  opened, so doors that `walk` opens from afar stay open.
- **Wind that follows the gusts**: `arr_wind_zone` `gust_db` / `gust_pitch` (lull, gust) read Weather's gust value, so
  the zone's loop swells and whips with the fog. Outdoors (−4, +3) dB, inside (−3, +2).
- **Outline beacon**: the hut mast top (+6.06 m, the wing's highest point) carries `props/fr_beacon.tscn`. The
  first pass's corner-lens MultiMesh was removed; the commons owns its own roof and mast.
- **A glowing window that doesn't glow indoors**: an emissive frosted pane shows from both sides. Use two one-sided
  quads: the outer one `arr_frost` (emissive, `cull_mode` back), the inner one `arr_frost_in` (plain translucent
  frost, no emission), 12 mm apart.
- **Night route without killing the dark**: one OmniLight3D high over the approach, `omni_attenuation` 0 (flat inside
  its 52 m range), cool, energy 0.022, no shadows, `light_volumetric_fog_energy` 0. Add white, fairly smooth
  reflective tape (`arr_reflect`) round the rope-post tops. At night_storm the dune shapes, posts and rope then read
  faintly; by day it is lost.
- **Windows that go dark at night**: the shared `glass_clear` is unshaded, so its grazing "sky" reflection stays pale
  in night_storm and an unlit window reads as a pale square. `arr_glass_lit.tres` is a shaded transparent
  StandardMaterial (dark albedo, alpha 0.35, roughness 0.06): grey in the storm, near black at night, a highlight
  from a nearby lamp, and the lit room behind it shows through.
- **Sound (SOUND_PLAN §4)**: the howl is the global Weather's. `OutdoorWind` only adds drift hiss
  (`arctic_blizzard_field`, −10 dB, follows the gusts). Boot room: hvac at −23, muffled wind at −17, linoleum steps.
  Hut: wind at −15, plus `HutScreen` (screen rattle at −18, max 18 m) outside its lee wall.
- **Boundary poles**: bamboo poles and red flags as two MultiMeshes, sagging ropes as path CSG, and a 10 m-tall
  StaticBody wall of boxes behind them.

