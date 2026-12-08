# Relics: a past written into the land (2026-12-07)

Large, strange, legible things standing in a landscape that show somebody built here, for a purpose,
and what became of it: a colossal doorway in a lake, stone rings half sunk in a plain, a stair that
climbs to nothing or walks down into water, an avenue of obelisks, a beacon tower, great bells, an
aqueduct with fallen spans, lines of lanterns or instruments, the crane that was lifting the last stone.
Seen from 300 m they are destinations; up close they carry wear, joints, metalwork. Scripts are in
`core/kit/relics/`, prefabs (`rl_*`) in `assets/shared/prefabs/relics/` (`./wander catalog --kind props`),
showroom `places/relics-show` (an overcast moor round a tarn; every piece, and the worked example below).

## The common options (every relic: `core/kit/relics/relic.gd`)
Each relic is a node built at load from its exported parameters; its children are generated and never
saved. Put one in a place with its script (or instance an `rl_*` prefab) and set what you need:
- `stuff` (and `trim` for metalwork): `stone` (grey dressed blocks, large_sandstone_blocks), `sandstone`
  (sandstone_blocks_08), `basalt` (the same blocks near black), `brown` (stone_block_wall), `marble`,
  `rubble` (old_stone_wall), `bronze`, `brass`, `iron` (rusty_metal_04), `timber` (rough_wood), `concrete`.
- `age`: `0` kept (clean, sharp), `1` abandoned (water stains, a little moss, tarnish), `2` ancient
  (streaked, mossy; bronze goes verdigris, iron to rust). The same piece reads as kept, left or old.
- `cover` `0` none, `1` moss, `2` sand, `3` snow, `4` ash, with `cover_amount` 0..1: caps on up-facing
  surfaces and a drift banked at the foot (up to ~1.2 m), in blotches. Match the biome you stand it in.
- `state` where a piece has one (intact / broken / toppled ...), `seed`, `collide`, `detail_range`
  (small parts stop drawing beyond it, default 140 m).

The look comes from one shader, `relic_surface.gdshader`: the library texture laid triplanar (world
space; object space on moving parts so they don't swim) plus grime toward the base, streaks running
down the sides, moss, cover and drift, all masked by one tileable noise
(`assets/shared/prefabs/relics/textures/relic_noise.png`, from `generators/make_noise.py`).
`RelicLook.material(stuff, age, cover, amount)` caches one material per combination, so twenty
obelisks of one look share one material. Use it on your own CSG too: `material = RelicLook.material(...)`
from a script, or copy the parameters.

## The pieces
| prefab | script | what | the lines that matter |
|---|---|---|---|
| `rl_doorway`, `rl_doorway_portal`, `rl_doorway_broken` | `RelicDoorway` | colossal free-standing doorway: battered posts, lintel and cornice, stepped plinth you walk up and through, bronze leaves | `opening = Vector2(6, 14)`, `leaves` 0/1, `open_amount` 0..1, `portal = true` (the opening shows another sky: a fog-free sunset card drawn by view direction, `portal_zenith/horizon/sun`), `state = 1` broken. Front = -Z (the leaves swing toward it) |
| `rl_ring`, `rl_ring_broken`, `rl_ring_inlaid` | `RelicRing` | a huge stone ring on edge, half sunk, of dressed voussoirs | `radius`, `width`, `depth`, `sink` (fraction of the diameter buried), `tilt`, `missing` (crown blocks fallen at its foot), `inlay = true` (a bronze band in both faces) |
| `rl_stair_landing`, `rl_stair_to_nothing`, `rl_stair_into_water` | `RelicStair` | a monumental straight flight climbing toward -Z, walkable (an invisible ramp) | `width`, `rise`, `step_rise`/`step_run`, `top` 0 landing / 1 nothing / 2 broken, `below` (steps on down under the origin), `solid` (stepped masonry to `base_y`) or a soffit on `piers`, `cheeks` (side walls; 0 = none) |
| `rl_obelisk`, `rl_obelisk_toppled`, `rl_obelisk_stump`, `rl_monolith` | `RelicObelisk` | dressed obelisk on a stepped pedestal (bronze-capped pyramidion and bands) or a rough monolith | `height`, `base`, `kind` 0/1, `state` 0 standing / 1 leaning (`lean`) / 2 toppled (falls toward -Z in two pieces) / 3 stump, `capped`, `pedestal` |
| `rl_avenue` | `RelicAvenue` | paired obelisks or monoliths along a route, each on the Terrain | `points` (local; x/z), `spacing`, `half_width`, `height`, `grow` (m per pair: rising toward the end), item numbers (0 first left, 1 first right, ...) in `toppled`, `leaning`, `stumps`, `skip` (an empty socket) |
| `rl_lantern_line`, `rl_instrument_line`, `rl_mast_line` | `RelicLine` | posts along a route: timber posts with hung glass lanterns (Lantern_01), brass armillaries on posts (one ring turning), or iron masts with insulators | `points`, `style` 0/1/2, `spacing`, `offset` (+ right of travel), `wire` + `sag`, `lit_count` (-1 all, n = the first n), `glow_color`, `leaning`, `fallen`, `lean_jitter` |
| `rl_winch`, `rl_winch_abandoned` | `RelicWinch` | timber (or iron) shear-legs crane with a hand winch, back stay, sheave, rope and hook | `height`, `reach` (hook hangs that far toward -Z), `hoist` 0..1, `cargo` (NodePath of a Node3D that hangs on the hook), `slack = true` (rope in a coil, hook on the ground: work stopped) |
| `rl_aqueduct` | `RelicAqueduct` | a water channel on round arches along a polyline off a ridge: piers on plinths, impost bands, voussoirs, cornice, coping; a lower tier where it gets tall | `points` (channel top, source first, a gentle fall), `follow_ground`, `span`, `width`, `tier_below`, `fallen_spans` (bay indices: stumps, rubble, broken channel ends), `water`, `falls` (pours out at the first break or the `spout`; water kit's `water_fall`) |
| `rl_beacon_columns`, `rl_beacon_ashlar` | `RelicBeacon` | a tall thin beacon tower with an iron fire basket: a bundle of iron-hooped basalt prisms, or a tapering ashlar shaft with a gallery | `style`, `height` (20-40), `girth`, `lit` 0..1 (flame, coals, a tinted `beacon_halo` seen from a kilometre), `light_energy` (> 0: the kit's one OmniLight), `state = 1` broken (top third fallen) |
| (script) | `RelicBell` | a great cast bell (lip, sound bow, waist, crown, canons, clapper) | `height` 1.5-4, `mount` frame (timber A-frame gantry) / chain (from `anchor`, `drop`) / fallen (tipped, cracked, its broken frame by it), `swing`, `ring(strength)`; age 2 = verdigris |
| (script) | `RelicBellSpan` | a row of graded bells on a sagging chain between two points, over stone pylons or from wall plates | `a`, `b`, `sag`, `count`, `small`/`big`, `grading`, `drop`, `posts`, `ring(i)`, `ring_all()` |
| `rl_colossal_head` | (glTF + `relic_statue.gdshader`) | the Poly Haven marble bust at 40x sunk to the chin, ~8 m; the scan's albedo plus triplanar stone detail, moss and streaks | face toward +Z; box collider |
| `rl_toppled_statue` | (glTF + `RelicPlinth`) | the Poly Haven gothic statue at 8x, 14 m, lying half sunk beside its empty plinth (broken ankles on top) | feet at the origin, lying along +Z |
| `rl_camp` | `RelicCamp` + library models | an abandoned camp: fire ring and old ash, a tarp frame with a torn tarp, a chair facing the view (-Z), a crate and lantern, a tipped stool, ~5 x 4 m | `tarp` 0..1 |

Not here, on purpose: cairns, rope rails and handrails (the traversal kit: `cairn_small`, `rope_rail`,
docs/recipes/traversal.md); the giant walk-in orrery (its own kit, `core/kit/orrery/`); the lighthouse,
shipwreck, stone circle, bridge (landmarks.md: reuse `lm_shipwreck` for a stranded hull); set pieces
whose whole job is to happen (docs/recipes/events.md: `ev_lantern_line` with real moving lights,
`ev_beacon`, `ev_bell`, `ev_stone_door`).

## Placing them
In a landscape, relics that take parameters go in the place's `extras.tscn` (a `[[prop]]` line can't
pass properties yet), by script:
```
[ext_resource type="Script" path="res://core/kit/relics/relic_doorway.gd" id="door"]
[node name="Doorway" type="Node3D" parent="Relics"]
position = Vector3(0, 8.7, -95)        # out in the tarn: the origin 0.3 m under the water
rotation_degrees = Vector3(0, 180, 0)  # front (-Z) toward the approach
script = ExtResource("door")
opening = Vector2(7, 18)
steps = 2
sink = 5.0                             # the footing reaches the lake bed
open_amount = 0.6
portal = true
age = 2
```
or a prefab as a plain `[[prop]] scene = "res://assets/shared/prefabs/relics/rl_ring_broken.tscn"` with
`at`/`yaw` (prefabs with `metadata/pad` get a flat pad). Polyline relics (`RelicAvenue`, `RelicLine`)
put each post on the Terrain under it themselves (the place's `snowfield` group); give them `points` in
the node's own space and leave the node at the origin.
- **Scale for distance.** A 6 x 14 m opening, an 8-10 m obelisk, a 9 m ring read from 250-300 m on an
  overcast moor; anything under ~5 m wants a rise. The doorway's portal stays bright through haze (it
  is fog-free on purpose): from the spawn it is the brightest thing in the view, so point the route at it.
- **A stair into water**: cut the ground under it in the landform (relics-show's `terrain/landform.py`
  carves a cutting 0.45 m under the steps but only 0.08 m under the landing: a deeper cut leaves a
  ledge the player can't step onto), `solid = true` with `base_y` a few metres down, `cheeks = 0`.
  A waypoint on the steps needs its height (`at = [x, y, z]`), or it snaps to the cut ground and has no
  path; keep it on the steps above the water: the lake's wade walls (where the *ground* is over 0.8 m
  deep, i.e. the cutting) stand across the drowned steps and stop the walk (and the player) there, which
  is what you want. The lake shows the ground, not the steps, through the water: drowned steps are
  hidden, so give the stair 6-10 steps above the waterline. A descending stair hides itself from a
  camera standing back from its head: put the shot on the top step, pitched ~17 deg down.
- **Grey stone on grey sky** is the risk: overcast light gives no step shadows, so a long flight reads as
  a ramp beyond ~20 m. The nosing lip helps up close; for far reads rely on the silhouette (piers,
  the edge against the sky), or use `basalt`.

## Moving parts: driving them from the events kit
Every moving part is a property on the relic root, so a Sequence tweens the relic itself and never
needs its generated children:
| relic | property (tween) | methods (Sequence `call`) |
|---|---|---|
| RelicDoorway | `open_amount` 0..1 (leaves swing 0-100 deg; the portal shows while > 0.02) | `open(seconds)`, `close(seconds)`, `toggle()` |
| RelicLine | `lit_count` (int: lanterns lit from the first; `set` steps, or tween 0 -> n) | `light_up(seconds_per_lamp)`, `douse()` |
| RelicWinch | `hoist` 0..1 (the hook and its `cargo` follow) | `hoist_to(v, seconds)` |
| RelicBeacon | `lit` 0..1 (flame, coals, halo; the optional light) | `light(seconds)`, `douse(seconds)` |
| RelicBell | `swing` (degrees) | `ring(strength)` (swing + toll) |
| RelicBellSpan | each bell: `bells()[i].swing` | `ring(i)`, `ring_all()` |
| RelicLine (instruments) | `spin_dps` (the turning rings) | |
A door that opens when you reach the stair foot (in the place's extras, with the events kit):
```
[sub_resource type="Resource" id="open"]
script = ExtResource("step")
kind = "tween"
target = NodePath("../Doorway")
property = "open_amount"
to = 0.9
duration = 12.0
```
plus a `TriggerZone` whose `targets` is the Sequence. Emissive materials are per state, not per piece
(a lantern swaps between a shared lit and a shared dark material), so lighting one lights only it.

## Arranging relics to imply a past (the showroom's worked example)
Nothing in the showroom is explained; the arrangement tells it. Read it from the spawn (`ShotSpawn`):
1. **A route that was kept, then wasn't.** Lantern posts lead from the spawn up the path (`Lanterns`):
   the first four lit, the fifth leaning, the sixth down in the heather, the last dark. Somebody tended
   this way from the near end, less and less.
2. **A purpose with a direction.** The posts hand over to an avenue of obelisks (`Avenue`, `grow` 0.6
   so they rise toward the end) aimed at one thing: the doorway standing in the tarn. A stump and a
   leaner on the way (`stumps`, `leaning`): age, not catastrophe.
3. **Work stopped mid-act.** The avenue's last socket is empty (`skip = [11]`). Its obelisk lies broken
   in two beside it, fallen through the shear-legs that were raising it (`LastObelisk` state toppled,
   `Winch` with `slack = true`: rope in a coil, hook on the ground). One frame, three objects, a story.
4. **The land answered.** The avenue's stair walks down into the water (`StairIntoTarn`, `below` steps
   drowned): the tarn rose over the approach after the work stopped, and the aqueduct off the east ridge
   (spans fallen) is why. The doorway stands in the water, leaves ajar, showing another sky.
5. **Echoes off the path.** Older things nearby in the same stone but older `age` (the half-sunk rings,
   the head in the moor, the beacon on the hill) say this place was built on before.
Rules that fell out of it: one axis from the spawn to the strangest thing; vary `age` along the route to
show time passing (kept near you, ancient far off, or the reverse for a ruin you approach); put each
"interrupted act" (a winch, a cart, a half-cut block) right beside the thing it was acting on; let one
natural change (water, sand, snow: `cover`) explain why it stopped; at most one lit or bright thing per
view to pull the eye.
