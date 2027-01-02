# Personal things and story beats

26 props for Armillary. Scenes: `res://places/armillary/props/personal/<scene>.tscn`.
Bench: `places/arm-props-personal/`. Judged sheet: `places/arm-props-personal/_shots/20270101-213900-shots/sheet.png` (kept).
Free downloaded models for every builder: [`../CC0.md`](../CC0.md).

## Placing them

- **Floor and table props:** origin at the base centre. Furniture with a back has it at -Z and faces +Z.
- **Wall props** (marked *wall*): origin on the wall plane, facing +Z. Hang at the height given.
- Floor pieces have collision boxes. Small table things do not need them.
- **Brass, glass and the mirror need a `ReflectionProbe`** in the room: `interior = true`, `box_projection = true`, `ambient_mode = 0`.
- Rooms are suggestions. Spread them out: one or two per space, not a row.

Sizes are width x height x depth in metres. "[E]" means it can be read.

## Ensembles

| scene | size | suits | what is particular |
|---|---|---|---|
| `chess_table` | 1.04 x .89 x .68 | Deck library, Listening room | Correspondence chess. White (+Z side) is to move and the g2 pawn is pinned. A travelling set stands one move behind; radiograms on a spike; a pad of candidate moves. Includes its chair. 142k triangles: use once |
| `lemon_tree` | 1.70 x 2.05 x .93 | Deck, Long room | Four lemons, a ruler with its height surveyed monthly, herbs, leaves swept into a dustpan and one missed. Tag: "1 is for the first visitor". Brings its own lamp: one spot, one omni |
| `jigsaw_table` | 1.12 x .96 x .80 | Long room, Deck | Edge and town done; 99 sky pieces sorted by shape into rows; one piece kept apart on a saucer |
| `music_corner` | 1.65 x 1.32 x .48 | Listening room, Long room | Violin in its open case; "Slow air for a tilting floor", unfinished |
| `gramophone` | .64 x 1.26 x .68 | Listening room, Deck | Lid up, sleeves against the leg. `playing = true` on the `Record` node spins it (no sound attached) |
| `telescope` | .78 x 1.54 x 1.07 | Helm, Deck gallery | Aims -Z and 22 degrees up; lens cap hangs on a string |

## Dressing for dinner, alone

| scene | size | suits | what is particular |
|---|---|---|---|
| `shirt_rail` | 1.24 x 1.54 x .49 | Long room, bedroll corner | Six pressed shirts evenly spaced, tomorrow's turned to face the room with its tie |
| `ironing_board` | 1.31 x 1.08 x .42 | beside the rail | Iron on its heel, a shirt half done |
| `wash_stand` | .67 x 1.35 x .44 | Long room, a corner | Enamel basin and jug, shaving mirror, razor, towel |
| `shoes_newspaper` | .54 x .11 x .72 | by a chair | Polished shoes on "The Evening Tide", with tin, brush and rag |
| `tie_chair` | .48 x .92 x .54 | bedroll corner | Tie over the back, folded jersey on the seat |
| `rug` | 1.25 x .01 x 2.00 | under the chess table or an armchair | Worn red, fringed ends |

## Time and distance

| scene | size | suits | what is particular |
|---|---|---|---|
| `clocks` | 1.03 x .39 x .06, *wall*, 1.9 | Deck main desk, Helm | Ship, home and the stars, all running; the stars' is a 24-hour sidereal dial. Exports `start_hours`, `home_offset`, `star_offset` |
| `calendar` | .50 x .74 x .02, *wall*, 1.5 | Deck kitchen | The winter on one sheet, crossed off to 31 December; its pencil hangs beside it on a string |
| `letter_rack` | .37 x .25 x .25, *desk or wall* | Deck main desk | Five letters written and not sent [E] |
| `postcard` | .15 x .10, *wall*, 1.5 | beside a window | Somewhere warm, pinned up; the back can be read [E] |
| `photo_summit` | .42 x .30, *wall*, 1.6 | Chart loft, Deck library | Theodolite on a summit with a coat hung on it. Nobody in it |
| `binoculars_sill` | .80 x .04 x .22 | any long window slot | Binoculars and a tally of what has been seen [E] |
| `oilskin_door` | .84 x 1.83 x .39, *wall, origin at the floor* | Listening room outer door, Chart loft coats | Oilskin, sou'wester, boots on a drip tray |

## Small finds (for someone who looks closely)

| scene | size | suits | what is particular |
|---|---|---|---|
| `find_mountain_bottle` | .35 x .15 x .13 | Chart loft | A summit of card contour layers in a bottle, red pin on top |
| `find_coffee_rings` | .39 x .09 x .20 | any desk | Mug rings worked up into Johnson's three-circles theorem (it is true) |
| `find_tilt_bob` | .34 x .54 x .35 | Helm, Sun gallery | Plumb bob over a plate dotted with everywhere "down" has been. It hangs true if the floor tilts |
| `find_darts` | .95 x .08 x .30 | Chart loft paper store | Darts folded from spoiled charts, parked by distance, with the record sheet |
| `find_pencils` | .37 x .02 x .25 | Chart loft drawing board | Eight pencils in the order they were used up, each dated |
| `find_stones` | .40 x .06 x .15 | Lens room, a sill | Five stones labelled only by latitude, going south |
| `find_darning` | .30 x .10 x .26 | by an armchair | Navy sock darned in red, needle still in it |

## Known weak points

- Pressed shirts and the oilskin sleeves look slightly inflated up close.
- The lemon leaves are a little large.
- The shaving mirror shows a flat grey, not a true reflection.
- `wander walk` was not run on the bench.

## Changing them

Meshes and scenes are generated; edit the generator, not the `.tscn`. From the repo root:

```
P=places/armillary/props/personal
uv run -q --with numpy --with pillow python $P/gen/build2.py [name ...]   # meshes + scenes (all, or the named ones)
uv run -q --with numpy --with pillow python $P/gen/textures.py            # drawn art
python3 $P/gen/mats.py                                                    # materials
python3 $P/gen/bench.py                                                   # the bench place.tscn
```
