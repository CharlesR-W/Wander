# The ship from outside

Three black ferrite loops with charge moving on them, the Sun's globe, the Deck ring, six plain drum hulls.

## Use
Instance `exterior.tscn` at the ship's centre, unrotated (x toward the wind, y up), beside `parts/storm/storm.tscn`.
It finds the storm through the group `storm` and connects to its `strike(world_position, strength)` signal.

- **Real drums:** hide or delete the matching node under `Drums` (stand-ins, not walkable).
- **Real Sun and Deck interiors:** `Sun.fake_inside = false` removes the painted machine hall. `Deck` has the exports `ring` and `gangways`.
- **Gondolas** are not included. The ribbons' inner faces and edges are clear for the carriage.
- No collision anywhere. Nothing here can be stood on.

## Geometry (v8)
| loop | radius | width | normal |
|---|---|---|---|
| Inner | 77.4 | 4.5 | (0.906, -0.395, 0.155) |
| Middle | 115.4 | 5.0 | (0.239, 0.173, -0.956) |
| Halo | 144 (ribbon 141-147) | 6.0 | (0.351, 0.902, 0.251) |

`radius`, `width` and `thickness` are exports on each loop. The starting state in `data/charge.tres` was baked for
these radii: after changing one, run `gen/bake_charge.mjs` (Node) again with the new numbers.
The Halo turns on a collar (bore 4.3 m, hull 4.0 m) round the outer 6 m of the Helm and the Listening room. The
drums stay still, because the collar's axis is theirs.

## Settings
| on | export | default | |
|---|---|---|---|
| Exterior | `brightness` | 1 | all the charge's light |
| | `calm_brightness` | 1.7 | the always-there part; lower it first if a window distracts |
| | `aura`, `spray`, `lamps` | 1 | glow in the air, lit rain blown off, real light near the junctions |
| | `halo_swing`, `halo_period` | 14 deg, 190 s | the slow turn; `halo_follow` adds a lean to the field below, 25 deg at most |
| | `sheen` | 0.35 | night sky on the black edges: what draws the silhouette |
| | `sun_light` | 1 | gold light on the ship |
| Charge | `pace` | 0.55 | speed of everything. At 1 the colours swap rims about once a second, which blinks |
| | `wave_speed`, `cross_speed` | 30, 6 m/s | along and across, before `pace` |
| | `bolt`, `kick` | 16, 28 | charge a strike leaves, current it drives; `kick` 60 bleaches whole loops |

`strike(world_position, strength)`: above 0.8 it goes through the ship, in at the Halo and out at the foot of the
Middle Loop. Weaker ones only stir the currents. `charge_near(loop, cell)` gives (negative, positive), for sound or needles.

## Looking out at it from rooms
- The best windows have a loop crossing at 20-80 m with sky behind. Nearer than 10 m it is a dark wall with sparks.
- The outside meshes are on layers 1 and 11. The charge's and the Sun's lamps light layer 11 only, so they do not
  reach into rooms. For a red flicker inside, add a small lamp driven by `charge_near` and `colour_of`.

## Cost
Arc B390, ultra, 1920x1200, storm included: 7.1-7.5 ms median. With the exterior hidden: 5.3-6.2 ms, so it costs
about 1-2 ms. One run; the steps between varied by up to 2 ms, so per-loop costs are not known.

## Limits
- The simulation needs the main RenderingDevice (Forward+ or Mobile), not Compatibility.
- The port matched the prototype to about 5% or better over 4 s without rain, at `pace` 1.
- The drums' and the Deck's undersides are almost pure black. They read as silhouettes only.
- The red skin and its beads look flat where charge is strong and close (the `Collar` view).
- From the Deck's roof a small white dot shows on the Sun's glass; cause not looked into.
- The strike's entry point stays lit for more than 8 s.

## Bench
`./wander shots arm-exterior`. `EXT="calm_brightness=1 aura=0.5"` and `STORM="haze=0.5"` try settings unedited.
Motion: `--only Seq01,...,Seq10 --settle 15` gives ten frames half a second apart after a strike; `CALM=1` without one.
The bench holds the Halo still so its views repeat.

## Second integration pass (2027-01-01)

- From far off the Sun is a cream-gold glass globe (`sun_glass.gdshader`) with lamps, gallery and racks inside; `inside_energy` is 2.4.
- Lit drum windows default to a warm colour (`lit_room.gdshader`).
- The assembled place sets `calm_brightness = 1.6`, so the loops read against the sky.
