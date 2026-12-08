## Switches, pressure doors and the crevasse car

- `assets/shared/props/light_switch.tscn` uses `core/kit/light_switch.gd`. Mount the centre at 1.2 m, with +Z into the room. Assign relative fixture paths, a group, or both. A mixed circuit switches on together. The `click` stream is replaceable. A `Fixture` supports `on`, `toggle()` and `set_on(value)`; set `clickable = true` on a lamp for a separate shade control.
- `assets/shared/props/airlock_door.tscn` uses `core/kit/slide_door.gd`. Put its origin in a 1.37 × 2.29 m opening at floor level. Allow 1.42 m of pocket space along local +X. Set `interlock` to the partner door and `auto_close` to the hold-open time in seconds. The threshold waits for the player to clear. The fixed jamb on the handle side remains operable with the slab open. v2 (2026-12-06): insulated leaf with stainless caps, gaskets, lever handles, window, a printed low-temperature sign (`assets/shared/art/signage/`), hazard-striped jambs, a yellow push-button box on the closing jamb, and a header `StatusLamp` (red = locked or partner open, amber = moving, green = may open). It hisses as the seal releases and thunks at the end stops (`Hiss`, `Thunk` children; swap the streams per instance if needed). The grey face frame reaches x ±0.83 and the drive hood x −0.83..2.06, y 2.42..2.62, so keep 0.85 m of plain wall on the closing side and the hood clear of ceilings.
- `assets/shared/props/rail_car.tscn` uses `core/kit/rail_car.gd`. Put its origin at floor height, with the first landing at +Z and the second at −Z. `travel` is the displacement in parent coordinates. The button runs the same trip back. Optional `landing_a` and `landing_b` paths point to separate sliding doors with `locked = true` and `auto_close = 0`. The car emits `departed` when motion starts and `arrived` when it stops. `progress` runs from 0 at A to 1 at B. v2 (2026-12-06): a red-and-white utilitarian cabin with side glazing (|z| < 1.355, sill 0.60, head 2.11), a walk-on glass floor strip (|x| < 0.335), birch bench, grab rails and poles, a ceiling luminaire, extinguisher, and a control panel (GO, E-stop, DOORS/MOVING lamps) on the +X wall at each end (`Control` at the B end, `ControlA` at the A end). Both end bulkheads are opaque, so the far dock can't be seen through the car. **Car-frame numbers:** floor y 0; rail head y −0.40 under wheels centred x ±0.88 (bogie centres z ±0.98, wheel r 0.105); underframe bottom −0.31; envelope x ±1.215 (rub rails), z ±1.861 (buffers), roof 2.55, roof pod top 2.82, antenna tip 3.16, door leaves at z ±1.691, clear doorway 1.14 × 2.13. Ride sound: `Hum` (the CC0 funicular loop) and `Wheels` (synthesised by `assets/shared/audio/make_car_door_sfx.py`) start on departure with volume and pitch following speed; `StartSound` and `Clunk` play at departure and arrival. A roof beacon and the MOVING lamps light while it moves.
- `assets/shared/props/rail_call_box.tscn` (`core/kit/rail_call_box.gd`): a wall call button for a dock. Mount at 1.15 m, +Z into the room, beside the landing door's closing side. Set `car` and `dock` ("A" or "B"). Pressing sends the empty car to that dock (`rail_car.call_car(to_b)`), or reopens the landing if it is already there; its green lamp stays lit until the car arrives. If the car is busy it is called back once it arrives. The empty trip waits while the player stands in the car.
- For `wander walk`, put a fixed waypoint near the centre of the cabin at the boarding dock. Set its `metadata/ride_car` to the car path relative to that waypoint. Follow it with a waypoint on the destination floor. The harness opens unlocked airlock pairs for the initial bake, rides the physical car with an eight-second crossing, and rebakes at arrival. Override `walk_ride_duration` in a harness job if needed.

Example scene entries, with the three PackedScenes declared as external resources. The complete dock dimensions, guarded landings and boarding waypoint are in `places/kit-interact/place.tscn`.

```ini
[ext_resource type="PackedScene" path="res://assets/shared/props/light_switch.tscn" id="switch"]
[ext_resource type="PackedScene" path="res://assets/shared/props/airlock_door.tscn" id="airlock"]
[ext_resource type="PackedScene" path="res://assets/shared/props/rail_car.tscn" id="car"]
[ext_resource type="PackedScene" path="res://assets/shared/props/rail_call_box.tscn" id="callbox"]

[node name="WallSwitch" parent="." instance=ExtResource("switch")]
position = Vector3(-1.13, 1.2, 2.003)
fixture_group = &"service_lights"

[node name="InnerSeal" parent="." instance=ExtResource("airlock")]
position = Vector3(0, 0, 1.9)
interlock = NodePath("../OuterSeal")
auto_close = 4.5

[node name="OuterSeal" parent="." instance=ExtResource("airlock")]
position = Vector3(0, 0, -0.7)
interlock = NodePath("../InnerSeal")
auto_close = 4.5

[node name="Cabin" parent="." instance=ExtResource("car")]
position = Vector3(0, 0, -8.805)
travel = Vector3(0, 0, -30)
duration = 120.0

[node name="CallA" parent="." instance=ExtResource("callbox")]
position = Vector3(-1.05, 1.15, -6.8)
car = NodePath("../Cabin")
dock = "A"
```

- The [Arctic Station asset inventory](../arctic-prep/ASSETS.md) lists materials, props, sound, licences and placement notes.

