# The storm outside

Instance `storm.tscn` at the origin, unrotated. That is the whole outside world: sky, cloud, looping mountains, rain,
lightning, thunder, outdoor sound, ambient light. Delete any other `WorldEnvironment` or `Weather` in the place.
Frame: the ship flies toward **+x**; wind and rain come from +x; ground and cloud slide toward −x. Bench: `places/arm-sky`.

## What builders must do
- **Every enclosed room needs an `Indoors` box** (`core/kit`). It keeps rain out, swaps the blue outside ambient for the
  room's own, and muffles the outdoor sound. Without it rain falls inside and the room glows blue.
- Rooms that are not boxes (drums, globes, the ring's tunnel): add a `StormShelter` (`storm_shelter.gd`) for the rain.
  It does not change ambient or sound, so keep an `Indoors` box as well. The 24 nearest volumes count.
- **Windows:** put `rain_glass.tres` on the pane (drops and runners, lit by the lightning). One pane thickness, no clearcoat.
- **Fog:** do not turn on volumetric or depth fog in `look.tres`; the cloud pass is the air outside. Local haze in a room: `FogVolume`.
- **Nothing solid of the ship beyond 1000 m** from the eye: farther depths are read as ground.
- **Transparent things are drawn over the cloud**, not in it. Fine within ~150 m; far glass or glow sprites look too crisp.
- The flash lamp is a shadowed directional light: walls must be closed and cast shadows or flashes leak in.
- Keep MSAA off (it is, project-wide): the cloud pass writes to the resolved picture.

## Lightning
`signal strike(world_position, strength)`: strength 1 = the ship is hit, less with distance.
`strike_ship(at)` hits the ship now · `strike_at(pos, energy, channel)` anywhere · `distant_strike()` · `flash` = brightness now, 0..1.
Loops: either listen for `strike` with strength 1, or set `ship_every = Vector2(0, 0)` and call `strike_ship()` yourselves.
Thunder follows at distance / 343 m/s. It is silent in harness runs.

## Tunables (on the Storm node)
| | default | |
|---|---|---|
| `speed` | 110 m/s | ground speed (em/SPEC.md assumes 80) |
| `altitude` | 750 m | above the highest summit; valleys are ~1800 m lower |
| `rain` | 0.7 | amount |
| `rain_speed`, `rain_fall` | 26, 22 m/s | across and down: together they set the slant. Streak length and opacity are in the `RAIN` table in `storm.gd` |
| `cloud_below / around / above` | 0.28 / 0.38 / 0.78 | share covered; more `below` hides the mountains |
| `haze` | 1 | valley mist |
| `distant_every`, `ship_every` | 5–13 s, 40–70 s | gaps between strikes |
| `moonlight`, `ambient`, `flash_ambient` | 1, 2, 6 | night brightness; light on the hull, calm and in a flash |
| `cloud_steps` | 96 | quality; 40 saves ~1 ms |

`ground_height(x, z)` gives the ground under a world position now. `travelled` is metres flown.
Try values without editing: `STORM="rain=0.3 cloud_below=0.4" ./wander shots arm-sky --draft`.

## Sound (`audio/`, synthesized or mixed from the kit's loops by `gen/make_sounds.py`)
| file | loudness | where |
|---|---|---|
| `storm_outside` | −20 LUFS | already wired; muffled by `Indoors` |
| `inside_windward` | −22 | `AmbientZone` in rooms with glass or hull facing +x |
| `inside_lee` | −28 | `AmbientZone` in rooms on the −x side |
| `inside_core` | −32 | `AmbientZone` deep inside, no windows: hull rumble |
| `thunder_*` | | played by the storm |

## Cost
Whole bench frame on the laptop's Arc GPU, median, other agents' renders running:
**6.5–8 ms at ultra 1920×1200, 2.6 ms at medium 1600×900.** At ultra the cloud is about 4 ms (half-size compute pass,
`clouds_march.glsl`), ground 1–1.5, rain up to 1. Repeat with the `TIMES=1` line in `places/arm-sky/bench.gd`. The ground is 680k triangles in one draw.

## Known limits
- The land repeats every 16.4 km (2.5 min at 110 m/s), turned so the same peaks do not pass the same window in a row.
- Reflection probes see sky and ground but no cloud.
- Pale snow flecks on rock look spotty close up in a flash. The ship casts no shadow on cloud.
- Rain is culled by shelter volumes, not by geometry: it passes through anything without one.
- Sound levels were measured, not listened to.

Terrain and cloud data: `gen/make_terrain.py`, `gen/make_clouds.py` (numpy, scipy) write `tex/`.

## Second integration pass (2027-01-01)

- Moon and flash shadows reach 110 m (`shadow_distance`), which sharpened the blocky light on drum walls.
- Rain is steeper, shorter and fainter: level streaks read as scratches on the picture.
