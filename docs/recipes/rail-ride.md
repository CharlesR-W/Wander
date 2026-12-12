# Rail ride: a line across a landscape, and a car to ride it (2026-12-07)

A narrow-gauge line laid along a curve on a Terrain `shape = "map"` landscape (docs/fast-levels/LANDSCAPES.md),
with an open inspection car the player boards and rides between named halts while looking round freely.
Scripts in `core/kit/rail/`, prefabs in `assets/shared/prefabs/rail/` (`wander catalog --kind props`).
Showroom: `places/rail-show` (blue hour; a ledge halt, an 84 m lined tunnel, a tall viaduct over a flooded
inlet, a 160 m low viaduct out across the lake to a halt on piers). Started from the arctic car
(`core/kit/rail_car.gd`, `rail_call_box.gd`), which is untouched: same [E] conventions, same harness contract.

## One source of truth: the landform cuts the bed, the RailLine reads it

`core/kit/rail/railbed.py` runs inside `terrain/landform.py`: it lays out the line, cuts the formation into the
heightfield and writes `terrain/rail_<name>.json`, which the `RailLine` node reads. Move a control point,
run `wander landform <slug>`, and the land, the track, the structures and the halts move together.

```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "core/kit/rail"))
import railbed
# ... shape h first ...
line = railbed.Line(L, [(20, -232), (10, -190), (0, -150), (-4, -110), (0, -70), ...],   # x, z control points
                    heights=[50.5, 50.2, 49.9, 49.6, 49.2, ...], name="main")              # rail head; None = ground
line.halt("Ledge Halt", (17, -218), side=-1)          # side -1 = right of increasing s, +1 left
line.tunnel("spur", 62.0, 146.0)                       # by s (m), or two (x, z) points
line.viaduct("inlet", (2, -62), (9, -8))               # tall: 12.5 m arches, 0.97 m parapets
line.viaduct("lake", (24, 84), (118, 212), span=5.5, parapet=0.35)   # low causeway over water
line.marker("causeway", (24, 84))                      # the car emits passed("causeway") here
line.halt("Lake Halt", (108, 201), side=1, length=10, piers=True)    # a halt standing on piers
h = line.cut(h)
cover = L.cover(...) * line.bare                       # no grass on the ballast or in a tunnel slot
line.save(h)                                           # terrain/rail_main.json + _shots/landform/rail_main.png
L.save(h, ..., cover=cover)
```

`wander landform` prints the length, steepest grade, tightest radius, cut/fill depths, each tunnel's least
cover (warns under 6.2 m) and each viaduct's height. Keep grades under ~4 % and radii over ~60 m.

**Earthworks.** `cut()` holds a shelf `bed` 2.4 m each side, 0.55 m under the rail head, then cuts uphill at
1.6 and fills downhill at 0.75, so a ledge on a slope becomes a cutting plus an embankment. Halts widen the
shelf on their side over the platform and both 6.5 m ramps. Viaduct ranges are left alone (the valley or
the lake stays; the RailLine builds piers down to it).

**Tunnels in a heightfield.** A heightfield can't be hollow, so: (1) `cut()` slots the hill to formation
level, 4.4 m each side, for the tunnel's length, after recording the hill across the slot every 2 m;
(2) the RailLine lines the slot with an arched brick tube (3.9 m bore), puts a rock **cap** back over it that
follows the recorded hill (raised to clear the lining, with collision), and closes the slot ends with
portal faces and wing walls whose tops follow the cutting. Give the hill ~8 m of cover over the rail; less
and the cap shows as a ridge. Inside, an interior ReflectionProbe darkens the ambient, the lining shader
(`lining.gdshader`) takes no sun or moon light (vista looks keep the sun unshadowed, which lit the lining
straight through the hill), and caged wall lamps every `tunnel_lamps` m (20) light it.

## The scene side (extras.tscn, a `[[prop]]` at the origin)

```
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/rail/rail_line.tscn" id="line"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/rail/inspection_car.tscn" id="car"]
[ext_resource type="Script" path="res://core/kit/rail/rail_marker.gd" id="rmark"]
[ext_resource type="Script" path="res://core/kit/rail/rail_trigger.gd" id="rtrig"]

[node name="Railway" parent="." instance=ExtResource("line")]
line_file = "res://places/rail-show/terrain/rail_main.json"
signals = PackedVector3Array(40, 1, 1, 300, 1, -1)     ; semaphores: s, side, facing

[node name="Car" parent="." instance=ExtResource("car")]
line = NodePath("../Railway")
start_halt = "Ledge Halt"

[node name="WpBoard1" type="Marker3D" parent="Route"]   ; walk: board here and ride to the next halt
script = ExtResource("rmark")
kind = "waypoint"
order = 2
line = NodePath("../../Railway")
halt = "Ledge Halt"
spot = "deck"                                           ; or "platform", "platform_end", "foot"
car = NodePath("../../Car")

[node name="LightLanterns" type="Node" parent="."]     ; the events kit's trigger contract
script = ExtResource("rtrig")
car = NodePath("../Car")
on = "passed"                                           ; "arrived", "departed" or "passed"
at = "causeway"
target = NodePath("../LakeLanterns")                    ; any Sequence / LanternLine / Bell: calls trigger()
```

The RailLine builds everything from the json at load: ballast (collision, gravel footsteps), rails with
bright heads, sleepers (one MultiMesh), fishplates, both viaduct kinds (voussoir arches, piers to the ground or
lake bed, parapets, a gap in the parapet beside a piers halt), tunnels, halts (`halt.tscn`: platform with ramps, or a
timber deck on stone piers; boarded shelter, name board, lamp, call post), buffer stops at both ends,
telegraph poles with sagging wires (`poles_side`, skipped on structures and halts) and semaphores. Without a
json, set `points`/`halts`/`tunnels`/`viaducts` by hand and `terrain` for heights.

## The ride (line_car.gd on inspection_car.tscn)

- Levers at both ends: [E] "Ride on to Inlet Halt" / "Ride back to ...", or "Send the car to ..." from the
  platform. Call posts at every halt: "Call the car" / "Send the car on to ..." (a bell). Side gates open
  toward the platform at a halt ("Board" / "Step off" also teleport-steps you over); both close before it
  moves and it waits while anyone stands in the gateway.
- Motion: cruise 6.5 m/s, eased start (accel 0.45 m/s²), braking curve to each halt (0.75 m/s²), 65 % over
  viaducts, 80 % in tunnels; springy roll/pitch at joints every 9 m and lean on curves (the rider's head
  rolls with it); rolling loop and engine pitch follow speed, clacks per axle, brake squeal; head, tail and
  cab lamps come on near tunnels. A person on the track ahead stops it.
- The rider is carried by moving them with the car before the player moves (physics priority -20), so you
  look round freely and walk about the deck while it runs.
- Signals for the events kit: `arrived(halt_name)`, `departed(halt_name)`, `passed(marker_name)` (markers,
  and halts it runs through, in either direction). `RailTrigger` filters them by name; `rider_only` (default)
  ignores a car sent on alone. `has_rider()` is public.

## Harness

`wander walk` rides: a waypoint with `metadata/ride_car` (RailMarker `spot = "deck"` + `car`) makes the
harness pull the lever and ride to the next halt (it sets `duration` 8 s, a sine-eased trip), checking the
rider stays on the floor, never slips, and can walk in the car. The navmesh is baked once, so the car keeps
itself out of the bake (`nav_skip` group) and the RailLine leaves a `NavDeck_<halt>` at every halt: a
collider on layer 20 with mask 0 that only the navmesh parse sees (the player, rays and the car pass
through it). The side gates are 1.6 m wide because the landscape navmesh erodes 0.5 m from each wall.

## Cost (Intel UHD 630, 1600 × 900, medium, vista_blue_hour)
rail-show on the lake viaduct: median 24.2 ms, p95 30.0 (83 draws); from Inlet Halt over the lake:
23.6 / 28.6 (157 draws). The track is a handful of draws per 64 m chunk (ballast, rail sides, rail heads, sleepers, plates);
a tunnel adds an unshadowed light per wall lamp, a halt one for its lamp. Nothing streams: Terrain chunks and grass tiles are built at load and culled by visibility range,
so ride speed does not matter to them.

## Gotchas
- player.gd reads an interactable's prompt only when its focus changes; the car drops the focus when its
  state changes so "Board" becomes "Step off". A request to the player owner: re-read `prompt` every frame.
- Railbed side convention: +1 = left of increasing s (x east, z south). The car's +Z points toward
  decreasing s; its gate R is on the right of increasing s.
- A shot marker inside the hill sees through the terrain (back faces): check marker heights against
  `terrain/height.r16` or `wander plan` before blaming the geometry.
- Sound of a heavy car (rumble, joints, creaks, strain, wind outside the shell) and the `max_db` clamp aboard: recipes/sound.md "A heavy car".
