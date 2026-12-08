# Forest dwelling kit: trunk stairs, trunk doors, hanging lanterns (2026-12-07)

The built pieces of the fairy-tale deep forest (`places/adv-forest/concept/dream-forest-*.png`): a timber
spiral stair round a giant trunk up to a ring platform, a round-topped door at a trunk's foot, and
hundreds of round glass lanterns on long cords from the branches that can light as an event. The giant
trees, canopy and understory are the deep-forest kit's (`core/kit/forest/giant_tree.gd`,
`docs/recipes/deep-forest.md`). Bench: `places/forest-dwell` (a stand-in CSG trunk, the three pieces, a
`Dusk` Sequence; `walk` goes up the stair, round the deck and back down).

## The pieces
| node / prefab | what | origin and key exports |
|---|---|---|
| `TrunkStair` (`core/kit/forest/trunk_stair.gd`) | timber spiral stair: two-board wedge treads (0.17-0.18 m risers) in curved closed stringers, outer post-and-rail with balusters, bearers and knee struts into the trunk, a ring deck on joists with rim, ledger, braces and its own rail; walked on a smooth invisible helical ramp | origin = trunk axis at ground. `trunk_radius` (treads start 2 cm outside), `width` 1.1, `rise` (deck height), `turns` (0 = from `max_slope`, 32° at the tread middle), `start_angle_deg` (0 = +X, 90 = -Z, as GiantTree), `clockwise`, `platform`, `platform_width` 1.6, `platform_arc` 360, `headroom`, `rails`, `balusters`, `brackets`, `bracket_spacing`, `inner_guard`, `openings` (pairs of deck-rail gaps: angle_deg, width_m, for a rope bridge or plank walk to leave the deck; gate posts at the edges), materials |
| `trunk_door.tscn` (`dwelling/trunk_door.gd`) | arched plank door in a dark reveal and a thick log surround, strap hinges, ring pull, little round window, log sill, stone step, iron bracket lantern (Lantern_01) beside it; the leaf swings open inward onto a small dark inner room with a faint warm glow (no light); box collider over door and surround that stays when open, so the doorway is never walkable | origin = threshold centre on the ground, faces +Z. `door_width` 1.0, `door_height` 1.9, `window`, `window_glow`, `lantern`, `lantern_side` (+1 right / -1 left), `lantern_lit` (tweenable), `light` (one unshadowed OmniLight, off by default; drifts into the doorway as it opens), `open_amount` 0 (0..1, tweenable), `open_angle_deg` 100, `hinge_side` -1 (left seen from outside / +1 right), `interior_depth` 1.25, `interior_glow` 0.5, `open_light` 1.5 (light energy x `light_energy` when open), `casing_depth` |
| `lantern_hanging.tscn` (`HangingLantern`) | one globe lantern (0.30 m glass, brass cap and finial) on a cord | origin = the hang point. `cord_length`, `lit` 0..1 (tweenable), `glow`, `glow_color`, `flicker`, `sway`, `lantern_scale`, `halo_size`, `halo_energy`, `halo_fade`, `phase` |
| `LanternCloud` (`core/kit/forest/lantern_cloud.gd`) | `count` of the same lanterns hung at random as three MultiMeshes | `extent` (x, z box centred on the origin), `hang_from` (cord tops, the branches), `float_height` (the lanterns), `follow_ground`, `min_spacing`, `trunks` (Vector3 = (x, z, radius) columns kept clear), `avoid` (AABBs), `keep_clear` + `keep_clear_radius` (a path), `lit`, `wave_origin`, `wave_soft`, look as HangingLantern, `draw_distance` (m; 0 = always; cull the whole cloud beyond it, it is one MultiMesh so it is all or nothing), `seed` |

Materials: `assets/shared/prefabs/forest/dwelling/materials/` `dwell_timber` (warm, treads and deck),
`dwell_timber_dark` (stringers, rails, brackets, surround), `dwell_door`, `dwell_recess` (all Poly Haven
rough_wood, UV-mapped like the traversal kit's `trail_timber`: grain runs along every piece).

## The lines a builder writes (an `extras.tscn`)
```
[ext_resource type="Script" path="res://core/kit/forest/trunk_stair.gd" id="stair"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/forest/trunk_door.tscn" id="door"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/forest/lantern_hanging.tscn" id="lantern"]
[ext_resource type="Script" path="res://core/kit/forest/lantern_cloud.gd" id="cloud"]
[ext_resource type="Script" path="res://core/kit/events/sequence.gd" id="seq"]
[ext_resource type="Script" path="res://core/kit/events/seq_step.gd" id="step"]

[sub_resource type="Resource" id="light_forest"]
script = ExtResource("step")
target = NodePath("../Lanterns")
property = "lit"
to = 1.0
duration = 15.0
trans = 0                                ; linear: the wave front moves at a steady pace

[sub_resource type="Resource" id="open_door"]
script = ExtResource("step")
target = NodePath("../Door")
property = "open_amount"
to = 1.0
duration = 3.0

[node name="Stair" type="Node3D" parent="."]     ; round a GiantTree at (30, 12, -40), radius <= 2.2
script = ExtResource("stair")
position = Vector3(30, 12, -40)
trunk_radius = 2.3
rise = 10.0
start_angle_deg = -55.0                  ; first tread on the trunk's +Z/+X side, climbing counter-clockwise

[node name="Door" parent="." instance=ExtResource("door")]
position = Vector3(30, 12, -37.7)        ; trunk axis + (radius + 0.05) toward the door's +Z
lantern_side = -1.0                      ; lantern on the side away from the stair's foot
light = true                             ; one dim unshadowed light; leave off for doors seen only from afar

[node name="OpenDoor" type="Node3D" parent="."]   ; trigger it (or add the step to another Sequence)
script = ExtResource("seq")
steps = Array[ExtResource("step")]([SubResource("open_door")])

[node name="Lantern" parent="." instance=ExtResource("lantern")]
position = Vector3(33.9, 21.7, -40)      ; under the deck's rim (rise - 0.28, trunk_radius + platform_width + 0.02)
cord_length = 1.6

[node name="Lanterns" type="Node3D" parent="."]
script = ExtResource("cloud")
position = Vector3(30, 0, -40)
count = 180
extent = Vector2(70, 70)
hang_from = Vector2(14, 22)
float_height = Vector2(3, 15)
trunks = PackedVector3Array(0, 0, 4.6, 18, -12, 3.5)   ; every giant tree and stair ring (x, z, radius)
keep_clear = PackedVector3Array(-30, 0, 20, 0, 0, 4)   ; the main path
wave_origin = Vector3(0, 0, 0)

[node name="LightTheForest" type="Node3D" parent="."]
script = ExtResource("seq")
steps = Array[ExtResource("step")]([SubResource("light_forest")])
```
Then point a lever, bell or TriggerZone at `LightTheForest` (`method = &"trigger"`, docs/recipes/events.md).
Add steps for single lanterns (`property = "lit"`) and doors (`property = "lantern_lit"`; `"open_amount"` opens one). A view of the
lit forest: a shot marker with `metadata/events = {"LightTheForest": "done"}`; mid-wave:
`{"LightTheForest": 7.0}`. The bench's `Dusk` also turns the Weather to a dark look (a `weather` step).

## What mattered
- **The stair is walked on its ramp, not its treads.** The visual mesh is in group `nav_skip`, so
  `wander walk`'s navmesh comes from the ramp, deck and guards whatever the place's `nav_parse`. While
  the harness runs the stair asks for a 0.15 m nav cell and layered partitioning (it overlaps itself in
  plan). Waypoints on the stair or deck need their real height (`[x, rise, z]` on the deck).
- **Keep visual-only clutter out from under the stair** in places that parse meshes for the navmesh:
  a fern bank under the first turn, or the door's lantern halo quad beside the foot, closed the stair
  off from the navmesh. The door prefab and the lanterns put their visuals in `nav_skip`; understory
  prefabs do not.
- **The ramp must meet the deck flush**: the deck's collision starts where the ramp reaches `rise`
  (3 cm past the last nosing); an 8 cm lip there stopped the player.
- **Trunks.** A tree must stay within `trunk_radius - 0.1` over the stair's height. GiantTree's
  `keep_clear` (angle ranges) keeps buttresses and roots out from under the stair's foot and the door.
  The stair's angles use the same convention.
- **Door on a round trunk**: put its origin about 0.05 m outside the bark on its centre line; the
  surround's sides sink into the curve and the 0.6 m dark casing fills the gap behind.
- **An open door on a trunk**: the bark crosses the opening a few cm behind the face, so a plain box
  room behind it is hidden by bark. The leaf and room use `dwelling/materials/trunk_door_inner.gdshader`:
  fragments seen through the opening write a depth just behind the face plane (beating the bark), and
  the room is discarded everywhere else, so it never shows through the trunk. Works on any trunk mesh
  as long as the bark is at least 3 cm behind the door face. The leaf and room cast no shadows.
- **Lanterns**: no lights at all. A lantern's brightness is computed in the shaders from `lit`, its rank
  (plan distance from `wave_origin`) and `wave_soft`, so tweening `lit` sets three instance uniforms per
  frame however many lanterns there are. Unlit they are dark glossy glass with brass (they read as
  glass against a bright sky). The cord is widened with distance in the shader (about a pixel) so it
  draws as a line, not dashes. Close up (under 2 m) a lit globe blooms to a blob: hang them above head
  height or out of reach of the path.
- **Doors at night need light**: with emission only, the door is black at dusk; `light = true` gives the
  warm pool on the planks the concept has. Budget it like any other light.
