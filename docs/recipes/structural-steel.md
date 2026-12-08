## Structural white steel: galleries, catwalks, stairs, ladders (kit-steel, 2026-12-05)
Testbed: `places/kit-steel/` (hall with gallery, straight stair, 180° U stair, catwalk on legs, ladder).
All nodes build ONE mesh (one draw call per material) from `core/kit/steel_mesh.gd`, write UVs in
metres, and give railings a thin invisible 1.2 m collision wall. 300 m of gallery + railing +
legs costs ~0 ms on the UHD 630 (+4 draws, +22k prims).
- Materials: `assets/shared/materials/white_steel.tres` (white enamel, world triplanar, fine for CSG
  too); `steel_grating.tres` (galvanised bar grating shader, UV-mapped: see-through alpha-scissor
  holes up close, fades to opaque grey with distance/grazing angle so it never moirés;
  `see_through = false` for the cheap opaque fake); `birch_tread.tres` (birch_ply textures, UV-mapped
  so grain follows each curved tread). Grating and birch_tread need the kit's UVs: not for CSG.
- `core/kit/walkway.gd`: deck + channel frame. Origin = centre of START edge at deck top, runs -Z.
  Sides l(-X) r(+X) s(start) e(end). `gaps` = [{"side":"r","at":<m from start>,"w":1.1}] (s/e: `at`
  = offset along X). `legs = "lr"` + `leg_height`; `leg_skip` ranges; `brackets = "l"` for wall knee
  brackets. `balusters = true` for vertical bars (library look) instead of mid rails. footstep "metal".
- `core/kit/steel_stairs.gd`: open-riser straight stair, same convention as `Stairs` (origin = centre
  of bottom edge of first step, climbs -Z, last tread flush with the landing at z = -run).
- `core/kit/curved_stairs.gd`: helical stair. Origin = arc centre on the lower floor; first step on
  +X axis, climbs toward -Z turning left through `sweep`°. 180° = a U (ends heading back). `mirror`
  turns right; two mirrored 90° sweeps = the horseshoe pair. Keep inner slope < ~40° (see header).
- `core/kit/railing.gd`: free-standing balustrade, straight `length` toward -Z or a local `points` polyline.
- `assets/shared/props/ladder.tscn` (`core/kit/ladder.gd`): climb face +Z, landing `standoff` behind
  it at `height`. Climbable: the player mounts only when walking into the climb face (within 50°)
  or stepping down onto it from the landing, so walking past does nothing; jump dismounts.
  `wander walk` can route over a ladder. (Revised 2026-12-06.)
```
[node name="Gallery" type="Node3D" parent="."]
position = Vector3(-11.9, 3.2, -8.1)
rotation_degrees = Vector3(0, -90, 0)     ; now runs +X; local -X (left) = -Z wall side
script = ExtResource("walkway")           ; res://core/kit/walkway.gd
length = 23.8
width = 1.8
deck_material = ExtResource("birch")      ; or steel_grating.tres
steel_material = ExtResource("steel")     ; white_steel.tres
rail_left = false
gaps = [{"side": "r", "at": 17.9, "w": 1.1}]
legs = "r"
leg_height = 3.2
brackets = "l"
balusters = true

[node name="Stair" type="Node3D" parent="."]
position = Vector3(6, 0, -2.52)           ; top lands on the gallery's front edge (z = -7.2)
script = ExtResource("steel_stairs")
rise = 3.2
run = 4.68
tread_material = ExtResource("grating")
steel_material = ExtResource("steel")
```
Gotchas: stair walking ramps run 3 cm under the nosing line; if a ramp sits lower (sh/2 like
`Stairs`), open-riser treads poke through and `walk`'s navmesh disconnects the stair foot. Keep
ladder goosenecks and posts out of the walking width or the navmesh pinches shut on 1 m catwalks.

