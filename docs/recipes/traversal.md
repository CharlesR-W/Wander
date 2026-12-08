# Traversal kit: bridges, boardwalks, steps, ladders, waymarks, gates, levers (2026-12-07)

The things that make a route through big land read as a journey, and as a route somebody built and
kept: spans over gaps, paths over wet or steep ground, a ladder up a sheer band, marks to follow,
a gate, a lever that lowers a bridge. Scripts in `core/kit/traversal/`, prefabs and materials in
`assets/shared/prefabs/traversal/` (`./wander catalog --kind props`). Showroom: `places/traversal-show`
(every piece on one walk; `walk` passes all 29 legs, including the ladder up, the gate, the drawbridge
and both bridges).

## The pieces
| node (script) | what | key properties |
|---|---|---|
| `TrailBridge` (trail_bridge.gd) | span between two points: `style` "rope" (sagging slats on foot ropes, hand ropes, posts with backstays; sways a little, creaks underfoot) or "plank" (stringers, close planks, post-and-rail, stone sills) | `from`, `to` (local; `snap_ends` drops them on the ground), `width` 1.2, `sag` (rope auto 4% of span), `arch` (plank camber), `rails`, `missing`, `repairs` |
| `Boardwalk` (boardwalk.gd) | planks on stringers and posts along a polyline, `clearance` over the ground, smoothed, ramped down at the ends; < 0.2 clearance = duckboards on sleepers. `snap = false` = a level deck at the points' own y (a jetty, a ladder landing) whose posts still reach the ground | `points`, `clearance` 0.35, `deck_floor` (e.g. water + 0.4), `width`, `rails` none/left/right/both, `rail_kind` timber/rope, `missing`, `repairs` |
| `CliffSteps` (cliff_steps.gd) | stone slabs or log-edged gravel steps up a slope along a polyline, cut every `riser` of rise; walked on an invisible ramp like `Stairs` | `points`, `style` stone/timber, `riser` 0.18, `switchback_legs` + `switchback_width` (zig-zag a two-point line, landing pads at the turns) |
| `TrailLadder` (trail_ladder.gd) | climbable pole ladder or iron staples ("rungs"); the climbing is the kit `ladder.gd` inside it, mesh hidden, so the player and `walk` climb it both ways | `height`, `standoff` (landing starts that far behind, -Z), `style` |
| `RopeRail` (rope_rail.gd) | rope or chain handrail on timber posts or iron stanchions along a polyline, snapped to the ground, invisible 1.2 m guard wall | `points`, `kind` rope/chain, `posts` timber/iron, `droop`, `guard` |
| `TrailGate` (trail_gate.gd) | five-bar field gate on [E]; its hinge is a `door.gd`, so `walk` opens it | `width`, `hinge_right`, `swing_back`, `locked`, `toggle()` |
| `Actuator` (actuator.gd) | lever / crank / button on [E]: calls `method` on `target` and/or plays an AnimationPlayer | `kind`, `target`, `method` ("toggle"), `one_shot`, `toggles`; `signal activated`, `deactivated`, `trigger()`, `is_on()` |
| `Drawbridge` (drawbridge.gd) | timber deck hinged at the near lip, raised until `toggle()`/`lower()`; gantry posts with ropes to the tip; starts lowered under `walk` | `length`, `width`, `raised_angle`, `lowered`, `gantry` |
| `Cairn` (cairn.gd) | a pile of rough stones from `seed` | `height`, `radius`, `seed` |

Prefabs (`res://assets/shared/prefabs/traversal/<name>.tscn`): `bridge_rope` (20 m), `bridge_plank` (6 m),
`ladder_pole` (4 m), `ladder_rungs` (5 m), `gate_field`, `lever_post`, `crank_post`, `drawbridge` (4 m),
`cairn_small`, `cairn_tall`, `waymark_post` (post, red band, arrow), `marker_pole` (2.1 m pole, red top).
Materials (`…/traversal/materials/`): `trail_timber` (Poly Haven rough_wood, UV-mapped: the kit writes
UVs with V along every piece, so grain follows planks and moving parts don't swim), `trail_timber_dark`,
`trail_timber_new` (repairs), `trail_timber_tri` (triplanar, for CSG), `trail_rope`, `trail_iron`,
`trail_stone` (Rock013 at a 1 m tile), `trail_paint`. Sound: rope bridges creak with `sfx/out_creak_a/b`;
footstep "wood" on decks, "stone" on steps.

## How a builder places them
Polylines and spans can't be `[[prop]]` lines (the scaffold passes no properties), so put them in the
place's `extras.tscn` (a `[[prop]] scene = "./extras.tscn"` at the origin, as land-gorge does). Give x and z
only: with a Terrain in the scene they find it themselves (or `ground = NodePath(...)`) and stand on it.
```
[ext_resource type="Script" path="res://core/kit/traversal/trail_bridge.gd" id="bridge"]
[ext_resource type="Material" path="res://assets/shared/prefabs/traversal/materials/trail_timber.tres" id="timber"]
...
[node name="RopeBridge" type="Node3D" parent="."]
script = ExtResource("bridge")
from = Vector3(0, 0, -7.6)        ; the two lips (y comes from the ground)
to = Vector3(0, 0, -31.4)
missing = 0.03                    ; a few slats gone, a few new: somebody keeps it
repairs = 0.08
plank_material = ExtResource("timber")
new_plank_material = ExtResource("new")
post_material = ExtResource("dark")
rope_material = ExtResource("rope")

[node name="MarshBoardwalk" type="Node3D" parent="."]
script = ExtResource("boardwalk")
points = PackedVector3Array(5, 0, 87, 1, 0, 80, -5, 0, 73, -11, 0, 65, -14.5, 0, 56)
clearance = 0.4
deck_floor = 19.8                 ; water at 19.35

[node name="Switchback" type="Node3D" parent="."]
script = ExtResource("steps")
points = PackedVector3Array(-40, 0, -55, -40, 0, -70)
switchback_legs = 3
switchback_width = 10.0

[node name="Ladder" type="Node3D" parent="."]
script = ExtResource("ladder")
position = Vector3(10, 22.73, -60)    ; foot on the ground, climb face +Z
height = 6.13
standoff = 0.25

[node name="Drawbridge" parent="." instance=ExtResource("drawbridge")]
position = Vector3(26, 28.8, -80)
rotation_degrees = Vector3(0, -90, 0)   ; deck runs +X

[node name="Lever" parent="." instance=ExtResource("lever")]
position = Vector3(24.6, 28.8, -77.9)
rotation_degrees = Vector3(0, -90, 0)   ; operated from its +Z side
target = NodePath("../Drawbridge")
```
The full worked set is `places/traversal-show/extras.tscn`. Ready-made spans as one-liners:
`[[prop]] scene = "res://assets/shared/prefabs/traversal/bridge_rope.tscn"`, `at` = the near lip,
`yaw` so local -Z points across (20 m; edit `to` in a sub-scene for other spans).

## What mattered
- **Shape the land for the piece.** In `landform.py`: a gorge's lips level where the bridge lands; a
  sheer band (face ~1 m wide) where a ladder goes; a bench (`L.path` with `smooth_m=4`, `paint=0`)
  along each switchback leg, on the same zig-zag `CliffSteps.route()` makes, or the steps tilt across
  the slope; both lips of a drawbridge held at one height (blend to a level before carving the cleft);
  carve clefts *after* the paths (a path's falloff fills them).
- **A ladder needs a landing at exactly `height`.** On a heightfield the lip is fuzzy; a short
  `Boardwalk` with `snap = false` and rails both sides, from the ladder's top (`z - standoff`) back
  over the lip, is the landing (traversal-show `LadderLanding`).
- **Narrow decks and `walk`.** Landscapes bake the walk navmesh at 0.25 m cells; with the 0.3 m agent
  radius (ceiled to 0.5) and Recast's ledge filter a 1.1-1.3 m deck gets no navmesh. The kit's decks
  lower the place root's `metadata/nav_cell` while the harness runs (0.2 for walled bridges, 0.15 for
  open boardwalks; `TimberMesh.nav_hint`). Keep rope bridges >= 1.2 m wide. Put waypoints on a deck with
  an explicit `[x, y, z]` (the deck height), or `walk` routes along the ground beside it.
- **Long spans (20-40 m)**: the auto sag (4%) reads right from the side at 24 m and 36 m
  (traversal-show `RopeBridge`, `RopeBridgeLong`); end slopes stay ~9 degrees.
- **Wear tells the past**: `missing` (slats gone or snapped; visual only, the deck stays walkable) and
  `repairs` (fresh pale planks among grey ones) on bridges and boardwalks.
- Cost: nothing measurable. traversal-show (all pieces, 100k tufts, gorge walls filling the view):
  ShotOnBridge 19.3 ms median (p95 21.7), ShotLadder 18.4 (21.2), Intel UHD 630, busy machine.
- `cliff_face_a/b` along a 6 m band: scale them under the band's height (0.45-0.55), or their backs
  poke up through the plateau as black slivers.
