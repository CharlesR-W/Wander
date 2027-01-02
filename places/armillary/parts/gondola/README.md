# Gondola: a level car on a great upright ring

`places/arm-gondola/place.tscn` is a working example of everything here.

## Setting one up

1. **Ring**: a `Node3D` with `gondola_ring.gd` at the loop's centre, **unrotated** (the tilt is `axis`).
   Set `axis`, `radius` (middle of the ribbon), `ribbon_thickness`, `ribbon_width`, `station_names`, and
   `station_dirs` (one direction from the centre per station). `draw_ribbon` is a stand-in; leave it off
   when the real loop is there.
2. **Car**: instance `gondola.tscn`, point `ring` at the ring, choose `start_station`. One car per ring.
3. **Landings**: instance `gondola_station.tscn`, set `ring` and `index`; it places itself (`snap_to_ring`).
   `exit` is the wall with the doorway into your room: `back`, `left` or `right`.
   A station with no landing stays on the dial but is never served ("no landing").

| loop | axis | radius | ribbon width | station_dirs |
|---|---|---|---|---|
| Inner | n2 (0.906, -0.395, 0.155) | 70 | 4.5 | +n1 Chart loft, +n3 Stores, -n1 Lens room, -n3 Long room |
| Middle | n3 (0.239, 0.173, -0.956) | 98 | 5 | +n1 Chart loft, +n2 Helm, -n1 Lens room, -n2 Listening room |

n1 = (0.351, 0.902, 0.251).

## Using it

[E] on a landing's call button calls the car. Aboard, [E] on a dial button picks a station and the lever goes
to the next one with a landing. One further request is queued during a ride.

## Parameters

| on | name | meaning |
|---|---|---|
| ring | `door_side` | which side of the ring the door and all landings face: +1 along `axis`, -1 against it |
| ring | `clearance` (3.12) | ribbon's inner face to cabin; smaller values hit the landings |
| car | `quarter_time` (38) | seconds moving for a quarter turn; doors add about 5 s. Peak 4.1 m/s on Inner; 154 m in the same time on Middle is about 1.4 times faster |
| car | `duration` | leave at 0; the `walk` harness sets it to shorten rides |
| car | `door_time`, `sway` | seconds to open or close; amount of swing |
| car | `pose_only`, `parked_at` | a still copy at that many degrees, visible only in `shots`, for mid-ride views |

To make `walk` ride, put `metadata/ride_car = NodePath(...)` on the boarding waypoint inside the car.

## Where landings fall

World position of the landing's origin with the ring centre at the origin. The origin is at floor level, in the
middle of the front edge; +Z points into the landing (2.6 wide, 1.8 deep, 2.4 high inside).

| loop, station | `door_side` -1 | `door_side` +1 |
|---|---|---|
| Inner, yaw | -99.7 | 80.3 |
| Chart loft | 20.63, 58.56, 16.19 | 25.83, 58.56, 17.08 |
| Stores | 13.23, 10.21, -63.78 | 18.43, 10.21, -62.89 |
| Lens room | -25.83, -61.06, -17.08 | -20.63, -61.06, -16.19 |
| Long room | -18.43, -12.71, 62.89 | -13.23, -12.71, 63.78 |
| Middle, yaw | -14.0 | 166.0 |
| Chart loft | 32.62, 83.80, 25.56 | 33.57, 83.80, 21.77 |
| Helm | 84.91, -38.47, 16.50 | 85.85, -38.47, 12.71 |
| Lens room | -33.57, -86.30, -21.77 | -32.62, -86.30, -25.56 |
| Listening room | -85.85, 35.97, -12.71 | -84.91, 35.97, -16.50 |

## For the drum and exterior builders

- **The car runs inside the ribbon.** A drum on the inner side of a loop (Stores and Long room on Inner; Chart loft
  and Lens room on Middle) must stop at radius 63.6 (Inner) or 91.6 (Middle), not at the loop.
- **A drum on the outer side** is beyond the ribbon, so it needs a short passage round the ribbon's edge, at
  least 3.0 m from the ring's plane measured along the axis.
- **The landing faces along the ring's axis, not along the drum.** Use `exit` to turn the corner.
- **Keep floors, roofs and trim within the landing's own outline** on the car's side: the carriage's claws pass close by.
- **The ribbon's faces and edges must be clear** where the carriage runs: no brackets on the inner face, or on
  the edges the claws wrap round.
- The landing has its own floor, walls, colliders, lamp and door, and no room tone.

## Limits

- The car carries only the first node in group `player`. Loose physics props will not ride.
- The ring may not move or rotate while in use.
- Lettering on the dial is small at `medium` quality; the [E] prompt always names the station.

## Checks

- `places/arm-gondola/clearance.gd`: sweeps the car past a landing at all eight stations, both door sides.
- `places/arm-gondola/ride_test.gd`: full-speed rides with the real player: calling, queueing, standing in the door.

Both run with `godot --headless --path . -s <file>`; add `--fixed-fps 120` for the ride test.

## Second integration pass (2027-01-01)

- Cars and landings are painted grey-green, with cream ribs and oak, and their lamps are dimmer. They were stark white.
- The steel buffer pins at the bellows are removed: they poked through the door wall.
- A landing needs an `Indoors` box in the assembled place, or it turns pale blue and lets rain in.
