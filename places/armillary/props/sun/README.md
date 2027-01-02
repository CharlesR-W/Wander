# Machines of the Sun hall

Judged sheet: `places/arm-props-sun/_shots/20270101-214133-shots/sheet.png` (kept). Bench: `places/arm-props-sun/`.

Every scene has its origin on the floor at its base centre, its front facing -Z, and a collision box where the player should not walk.
Sizes are width x height x depth in metres. Scenes are in this folder.

| scene | size | what is particular about it |
|---|---|---|
| `rank_of_nine.tscn` | 9 bays on an 8.5 m radius | a ready-made rank; four of the nine bays cast light |
| `bay_arithmetic.tscn` | .84 x 2.48 x .64 | six tiers of shouldered valves behind a glazed door |
| `bay_arithmetic_open.tscn` | .84 x 2.48 x 1.04 | door open with its circuit diagram hung inside, one chassis out on runners and tipped to show the wiring |
| `bay_register.tscn` | .84 x 2.48 x .64 | twelve tiers of small valves |
| `bay_patch.tscn` | .84 x 2.48 x .71 | plugboard with hanging cloth cords, valves above and below |
| `bay_focus.tscn` | .84 x 2.48 x .65 | a field of small dials over a row of large valves |
| `bay_power.tscn` | .84 x 2.48 x .90 | slate board with knife switches; a mercury-arc rectifier glowing blue. The one cold light: use it once |
| `console.tscn` | 3.02 x 1.22 x 1.32 | three scopes, one per loop; depth-of-focus dial; Halo handwheel marked SLOWLY; log, reading glasses, cup, slide rule |
| `operator_chair.tscn` | .55 x .81 x .56 | oak and leather swivel chair |
| `plotting_tables.tscn` | about 3.5 x 1.15 x 1.4 | optical and magnetic maps of the same ground, half drawn. The same ring is on both: "nothing here" and "800 m, at least" |
| `core_memory.tscn` | .96 x 2.06 x .62 | 32 x 32 real cores on copper wires, with the sense wire on the diagonal |
| `tape_unit.tscn` | .82 x 1.98 x .70 | reels run 7 s, wait 3 s; tape loops in the columns |
| `drum_store.tscn` | 1.06 x 1.41 x .72 | copper-coloured drum turning under a row of heads in a glass case |
| `teleprinter.tscn` | .65 x 1.32 x .98 | readable printout running over the back into a basket |
| `spare_valves.tscn` | 1.20 x 1.94 x .38 | boxed and loose valves; the bottom row are dead ones kept with handwritten labels |
| `still_point.tscn` | ring 2.6 across, 1.53 high | needle on a fibre under a bell jar, lamp and scale, a card of zeros. The brass ring in the floor marks where iron must stop |
| `iron_tray_stand.tscn` | .39 x .76 x .42 | where keys, watch and knife are left; stand it outside the ring |
| `ship_model.tscn` | .54 x .56 x .56 | the ship at 1:512, current radii (Inner 77.4, Middle 115.4, Halo 144) |
| `model_pedestal.tscn` | .44 x .93 x .44 | put the ship at y = .928 |
| `loop_recorder.tscn` | .66 x 1.47 x .58 | four pens on moving paper |
| `comparator.tscn` | 1.16 x 1.52 x .62 | WHAT IS THERE beside THE GHOST, with a BLINK lever |

## Script parameters (on each scene's root)

| scene | parameters |
|---|---|
| bays, `core_memory` | `level` 0..2 warms or cools the valves; `lit` switches the light it throws; `door_angle` 0..150 if it has a door; `random_seed` changes which valves are bright or dead |
| `console` | `alive`, `level`, `halo_turn` -25..25; `set_reading("Inner" / "Middle" / "Halo", 0..1)` |
| `plotting_tables` | `progress` 0..1, `minutes` per sheet (0 stops it) |
| `tape_unit`, `drum_store` | `rpm`, `run_time`, `wait_time` |
| `ship_model` | `halo_angle` -25..25 |
| `comparator` | `blink` swaps the two maps |

## Using them

- Long ranks: mix the bay types, give each its own `random_seed`, and set `lit` on every second or third bay only. The glow is emissive; only the `lit` ones cost a light.
- The brass and steel need a `ReflectionProbe` nearby, and green enamel goes nearly black away from a lamp.
- The small engraving is for close reading; from across the room it breaks up at medium quality.

## Rebuilding

The scenes and meshes come from `gen/`: `uv run --with pillow gen/all.py`. This overwrites hand edits to the `.tscn` files.
`gen/art.py` (maps, traces, printout) and `gen/logbook.py` (log, circuit) are run separately. The legend atlas `art/faces.png` is nearly full.
