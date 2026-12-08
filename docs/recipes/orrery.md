# The Orrery

An enormous brass-and-stone orrery that you walk into, about 100 m across and 44 m to the sun's
finial. Showroom: `places/orrery-show`, where it stands on a sea stack reached by a causeway.
Kit: `core/kit/orrery/` (`orrery.gd`, `orrery_mesh.gd`, `brass.gdshader`). Prefab:
`assets/shared/prefabs/orrery/orrery.tscn`.

## Placing it (one line)

```toml
[[prop]]
scene = "res://assets/shared/prefabs/orrery/orrery.tscn"
at = [0, 0]          # on the height map; the root's metadata/pad = [36, 36] flattens the floor
level = 20.0         # optional: pad height (the showroom's stack top)
yaw = 0              # the drum's front door faces -Z
```

The origin is the ground at the centre of the stone floor. All columns (gallery legs, garden and
moon columns, trunnion pylons, spur strut) run down `pylon_depth` (60 m by default), so they reach
the ground or the sea wherever the prefab stands. Keep about 56 m clear around the origin.

## Exports

| export | default | what it does |
|---|---|---|
| `radius` | 44 | outer ring radius, 30–60. Radial distances scale with radius / 44; heights stay fixed |
| `rings` | 3 | decorative armillary rings round the sun (0–5), each carrying a planet |
| `planets` | 4 | planets on arms from the spindle (0–4) |
| `weathering` | 0.55 | 0 is polished brass, 1 is green with verdigris (a shader instance uniform, so changing it costs nothing) |
| `running`, `speed` | true, 1 | decorative motion: rings precess, arms orbit, the sun and gears turn |
| `aligned` | false | start with the outer ring already lowered into a bridge |
| `walk_aligned` | true | under `wander walk`, start aligned (walk can't pull levers) |
| `sun_lit` | false | start with the sun lit |
| `bridge_tilt` | 12 | how many degrees the outer ring rests out of the gallery plane |
| `align_seconds` | 16 | how long the event takes |
| `interiors`, `lights`, `sounds`, `cast_shadows` | true | furnish the garden and moon room; drum and moon-room lights; audio |
| `then` | [] | nodes whose `trigger()` runs once the ring has settled |
| `lever_target`, `lever_method` | empty, `trigger` | what the hub lever drives: empty = `align()` here; or an events Sequence (adv-stacks `machine.tscn`: `call align` with `reverse_method = "reset_align"`, `call finish_align` at 16.6 s, then a `weather` step to night) |
| `broken_ring`, `broken_arc` | -1, (200, 226) | leave a gap (degrees, ring-local) in one decorative ring (0 = innermost). Pair with a fallen `OrrerySegment` |

## Layout and route

- **Ground (y 0):** a 16 m paved floor with a zodiac ring, and the stone drum (r 7) with doors at
  −Z and +Z. Inside are the turning drive shaft behind a rail and a 240° stair up inside the wall.
- **Drum roof (y 8):** a 2.2 m roof walk (an oak-decked balcony ring on bronze brackets, r 7–9.2) round
  the stair hole, then three spokes out to the gallery, a 3 m walkway ring at r 26. The two wall gears
  turn just outside the roof walk.
  - The glass garden sphere sits on the gallery at 200°, and the gallery runs through it.
  - A spur leaves the gallery at 330° toward the outer ring.
- **Hub tower:** a 270° stair winds round it up to the hub deck (y 18, r 8). The deck has an
  inlaid rose floor (bright brass lines in a dark bronze field), the lever on a fluted brass console with a
  tilted dial, the keeper's telescope on a fork mount trained on the moon, and four lamp standards whose
  globes light with the sun. Above it are the spindle, the planet arms and the sun (y 36.5).
- **Moon room:** a pewter sphere outside the outer ring at 20°. You can only reach it along the
  lowered ring. It has a porthole window to the sea.
- **Rings:** the decorative bands are 1.25 m wide plus 0.15 m per ring, 0.4 m thick (`Orrery.ring_band`,
  a static function shared with the segment), so they still read as bands from the headland 250 m off.

## A fallen ring segment

`OrrerySegment` (`core/kit/orrery/orrery_segment.gd`, prefab
`assets/shared/prefabs/orrery/orrery_segment.tscn`, a StaticBody3D with trimesh collision): one length
of band with the rings' profile, beads, joint plates and rivets, more weathered. Exports `radius`,
`half_width`, `arc` (degrees) and `weathering`. The origin is the middle of the band; it lies flat,
bowing toward -Z. Tip, sink or lean it as the place needs. adv-stacks lies one half buried on the
strand beside a slack winch, matching `broken_ring = 0` (radius 31, 26 degrees).

## The event

The lever (an `Actuator` from `core/kit/traversal/actuator.gd`, `method = "align"`, one-shot)
starts `align()`:

1. The outer ring, an `AnimatableBody3D` with `sync_to_physics` on only while it moves, eases
   from its tilt into the gallery plane.
2. The machine speeds up while the ring moves, grinds, and lights the sun.
3. When the ring settles, a bell rings, the stop bar at the end of the spur lowers and its
   collider turns off, and `aligned_done` fires.

The ring has two rest states and is never walked on while it moves. `is_aligned()` and `toggle()`
`finish_align()` (jump to the aligned state: a Sequence's `call` step after `align`, so a Sequence jumped
to its end, as `shots` and `walk` do, shows the bridge made) and `reset_align()` (back to the raised
ring at once: the align step's `reverse_method`) also exist. Other scenes can connect to `aligned_done` to drive a Sequence from the events kit.

## Things learned

- **Spiral stairs and the landscape navmesh.** `walk` bakes landscapes at 0.25 m cells with a
  0.15 m climb. A CurvedStairs whose slope on the walking line is above about 0.55 has neighbouring
  cells more than 0.15 m apart, so the stair breaks into islands. Keep rise / (sweep_rad × (inner_radius + 0.5)) under
  0.5. This is why the drum stair sweeps 240° and not 180°. Leave the deck hole open where the
  headroom under it drops below about 3 m.
- **Stairs stacked in plan.** Two stairs stacked in plan (the drum stair under the hub stair) break
  Recast's default watershed regions, even though each stair bakes fine on its own. The orrery sets
  `nav_partition = 2` (layers) on its owner at runtime (`_ready`), and its root carries
  `metadata/nav_partition = 2`. The scaffold copies that value only from modules for now.
- **Openings in a sphere.** A hole cut out of a lat-long sphere has stepped edges. Cover them
  with a collar and a glass cap revolved round the opening's own axis (`_porthole` in
  `orrery.gd`).
- **Shared glass shaders.** The pane-edge band in the glass shaders is driven by UV2. On a sphere
  (UV2 = lat/long) it makes stray bright bands, so the orrery's garden glass (`glass_old.tres`) sets
  `edge_alpha_add = 0`.
- **Brass that moves.** Brass on moving parts uses object-space triplanar (`brass.gdshader`), so
  it doesn't swim. Where one projection dominates the shader reads one tap, which covers most
  pixels on decks and walls.

## Frame time (adv-stacks, 2026-12-07)

`perf --floor-steps` on the views under the rings (ShotUnder) and along the gallery (ShotGallery), before
the changes below: 47.2 / 44.4 ms median under adv-stacks' low sun. Of that, the sun's shadows took 7 / 13,
the old `_Detail` mesh (rails and rivets, only 31k triangles) 15 / 7, the rest of the machine 11 / 7.5,
the ground 2.6 / 5.4, and the fixed post chain 11.4. Thin geometry seen at a distance is expensive:
sub-pixel triangles each shade whole 2 x 2 pixel quads, here with the full brass shader.
- **Small parts draw only near the camera.** Rails, studs and gear teeth are committed in 14 m cells
  (`OM.commit_cells`), each MeshInstance3D placed at its contents' centre with `visibility_range_end`
  40 m; every rivet goes to its own builder (`rivet_sink`) in 10 m cells drawn within 20 m. None cast shadows.
- **Rails** are `OM.rail`: 6-sided tubes, posts every 2 m, no base plates, slot `rail` drawn with
  `brass_plain.tres` (a plain StandardMaterial3D: thin parts need no texture).
- **The brass shader reads three texture families, not five**: roughness from the grain's luminance,
  the verdigris colour from the patina mask scan, the normal map only within `normal_far` (30 m);
  Lambert diffuse. A `wet` film (0.5) makes upward bare faces glossy, so the brass glints.
- **Shadows**: the drum stair and the drive (inside the drum) cast none; adv-stacks cuts the sun's
  shadow distance to 12 m in its own environment scene.
- **Measured with the finished shore** (perf, Intel, medium): ShotUnder 33.6 / p95 38.8, ShotHub 34.9 / 41.1,
  ShotGarden 30.2 / 40.1, ShotGallery 37.6 / 45.3, inside the drum (ShotDrum) 41.0 / 49.0 ms. After that run
  `_Detail` cells were cut to 50 m, `normal_far` to 16 m and the sun's shadows to 20 m: Drum 37.8, Gallery 34.7.
- **The drum occluder** (`_DrumOccluder`, an ArrayOccluder3D inside the wall, roof and floor, openings left
  clear) culls ground chunks from inside the drum (477k to 436k triangles). The main mesh is committed in six
  parts (`OM.commit_parts`: drum, hub tower, four outer sectors) so the occluder could hide them whole, but
  the parts were not culled (436k either way); 20 m grid cells instead culled to 422k (Drum 35.3) at the cost
  of 66 draws and a slower ShotUnder (40.4). Final (adv-stacks, sun shadows 12 m): Under 32.9 / p95 38.9,
  Gallery 35.6 / 42.6, Drum 41.6 / 48.6 ms. Inside the drum the depth pre-pass (~10 ms) and opaque pass
  (~15 ms) dominate (perf --profile); the drum is still the worst view.
- **Decks** use ambientCG Wood087 planks (`deck_oak.tres`, uv 0.08): the old parquet read as flat brown.
- **Weathering**: adv-stacks sets `weathering = 0.78`; the shader darkens metre-scale patches (grime from the
  patina scan) so long bands are not one even mustard; thin rails (`brass_plain`) are darker to match.

## Assets

- **Textures:** CC0 ambientCG Metal047B (grain), Metal058B and Metal058C (patina), oak planks, and
  the library stone walls.
- **Engraving and the sun mask:** generated by `textures/make_orrery_textures.py` with Noto Serif
  and Noto Sans Symbols (SIL OFL), rendered into the images.
- **Sounds:** tick, hum, grind and clunk, synthesized by `audio/make_orrery_sound.py`, which reuses
  the helpers in `assets/shared/audio/make_arctic_sound.py`.
- **Interiors:** `garden_interior.tscn` and `moon_interior.tscn`, with art in `interiors/`.
