# Free models for Armillary builders

All are CC0 from Poly Haven, already downloaded. Path: `res://assets/library/models/<id>/<id>.gltf`.

- **None has collision.** Add a `StaticBody3D` + `BoxShape3D` from the size given here.
- Sizes are **width x height x depth in metres**, measured from the mesh. Models face +Z. The origin is at the base centre unless the last column says otherwise.
- **Set** means several variants laid side by side: show one with `[editable path="..."]` and hide the rest, or the whole row appears.
- Triangle counts are given only where they are high (over about 30k). Use those once, not in rows.
- "Modern" means the object does not suit a 1950s-or-earlier expedition without a change of material.

## Best finds

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `chess_set` | board and 32 pieces, each its own node | .55 x .11 x .55 | no, but parts | 77k tris. Pieces near black/white; override materials for boxwood |
| `vintage_microscope` | brass microscope | .11 x .40 x .18 | no | |
| `vintage_radio_transceiver` | field radio with morse key, microphone, antenna, speaker | .62 x .43 x .42 (radio itself .32 x .14 x .26) | parts | military green; 42k tris. The key can be used alone by hiding the rest |
| `vintage_binocular` | black and brass binoculars | .19 x .07 x .20 | no | origin at centre: raise by .03 |
| `pocket_watch` | pocket watch | .06 x .08 x .02 | no | stands upright, origin at centre |
| `seadogs_compass` | lidded brass pocket compass, open | .08 x .09 x .15 | no | |
| `mantel_clock_01` | wooden mantel clock | .34 x .16 x .13 | no | |
| `vintage_grandfather_clock_01` | longcase clock | .63 x 2.19 x .43 | no | |
| `vintage_wooden_drawer_01` | bank of card-index drawers with brass label pulls | 1.72 x 1.09 x 1.01 | parts | drawers oversize: scale about .5 for real index cards |
| `wooden_bucket_02` | half-barrel tub | .62 x .35 x .62 | no | |
| `Camera_01` | 35 mm rangefinder camera with strap | .21 x .08 x .26 (body .15 wide) | parts | |
| `brass_blowtorch` | paraffin blowtorch | .13 x .21 x .26 | no | |
| `round_spectacles` | wire spectacles | .16 x .05 x .15 | no | |

## Furniture

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `Rockingchair_01` | wooden rocking chair | .71 x .99 x .83 | no | **floats: lower by .10** |
| `Ottoman_01` | dark leather footstool | .88 x .62 x .62 | no | tall for a footstool |
| `ArmChair_01` | carved, upholstered armchair | .85 x 1.07 x .77 | no | too ornate for most rooms |
| `SchoolChair_01` | plain chair | .57 x 1.01 x .68 | no | |
| `bar_chair_round_01` | round stool | .48 x .75 x .49 | no | |
| `metal_stool_01` / `metal_stool_02` | tall / low steel stool | .35 x .88 x .35 / .45 x .46 x .47 | no | |
| `wooden_stool_01` | low wooden stool | .43 x .44 x .44 | no | |
| `WoodenTable_02` | small stand or stool | .30 x .42 x .30 | no | a different model from `wooden_table_02` |
| `wooden_table_02` | plain table | 1.13 x .80 x .71 | no | only 196 tris: keep off close views |
| `side_table_01` / `side_table_tall_01` | side tables | .55 x .55 x .45 / .38 x .76 x .38 | no | |
| `small_wooden_table_01` | low table | .92 x .53 x .44 | no | |
| `coffee_table_round_01` | low round table | 1.30 x .49 x 1.30 | no | large |
| `round_wooden_table_01` | round table | 1.40 x 1.01 x 1.40 | no | too tall: scale about .75 |
| `dining_table` | dining table | 2.26 x .88 x 1.39 | no | too tall and low-poly |
| `metal_office_desk` | steel desk | 2.00 x .79 x .95 | parts | |
| `vintage_cabinet_01` | dresser | 2.02 x 2.24 x .67 | parts | 61k tris, ornate |
| `wooden_bookshelf_worn` | bookshelf | 1.37 x 2.06 x .58 | no | shabby for this place |
| `worn_metal_rack` | green steel shelving | .92 x 1.90 x .60 | no | worn |
| `steel_frame_shelves_01` | steel shelving | 11 x 21 x 5 **as imported** | no | not in metres: scale about .09 |

## Kitchen and table

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `brass_pot_01` / `brass_pot_02` | brass pots | .30 x .29 x .30 / .37 x .11 x .30 | no | |
| `brass_pan_01` | frying pan | .19 x .05 x .45 | no | |
| `pot_enamel_01` | enamel pot | .26 x .18 x .18 | parts | |
| `metal_jug` | small churn | .20 x .29 x .20 | no | |
| `ceramic_pot` | casserole | .66 x .37 x .50 | no | oversize: scale about .5 |
| `tea_set_01` | tea set | .92 x .16 x .48 laid out | **set of 10** | 40k tris in all |
| `arctic_moka_pot` | moka pot | 2.05 x 2.75 x 1.27 **as imported** | parts | not in metres: scale about .08 |
| `arctic_white_mug` | white mug | 23 x 15 x 23 **as imported** | no | centimetres in effect: scale about .006 |
| `arctic_soup_bowl` | soup bowl | .30 x .06 x .18 | no | |
| `wooden_bowl_02`, `wooden_spoon`, `wooden_cutting_board` | treen | .13 x .07 x .12, .09 x .03 x .28, .45 x .04 x .25 | no | spoon origin is off-centre |
| `vintage_electric_kettle` | electric kettle | .32 x .30 x .25 | no | |
| `modified_thermos` | green flask | .14 x .31 x .10 | no | |
| `wine_bottles_01` | wine bottles | each about .08 x .32 | **set of 4** | modern labels: turn them away |
| `CheeseBox_01` | round-cornered cheese box | .24 x .07 x .11 | parts | printed label |
| `food_apple_01`, `lemon`, `yellow_onion`, `sweet_potato` | single items | .10, .07 x .10, .07 x .09, .06 x .10 | no | lemon and sweet potato have centre origins |
| `food_pears_asian_01` | pile of 5 pears | .16 x .11 x .18 | parts | sits .03 below its origin |
| `food_ginger_01` | ginger root | .24 x .57 x .15 | no | far oversize: scale about .25 |
| `wicker_basket_01` / `wicker_basket_02` | open / lidded basket | .38 x .12 x .30 / .37 x .22 x .27 | 02 parts | 02 is off-centre in x |

## Workshop, stores and science

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `bench_vice_01` | vice | .20 x .29 x .40 | parts | hangs .09 below its origin |
| `drill_press_01` | bench drill | .37 x .90 x .60 | parts | 58k tris |
| `vintage_hand_drill` | hand drill | .13 x .49 x .13 | parts | origin at centre, upright |
| `hand_plane_no4`, `handsaw_wood`, `wooden_hammer_01`, `pipe_wrench` | hand tools | .33 x .20 x .08, .04 x .17 x .63, .11 x .28 x .02, .08 x .40 x .03 | no | saw, hammer and wrench stand upright about their centres: good for hanging |
| `small_oil_can_01` / `oil_tin` | oilers | .27 x .24 x .10 / .11 x .21 x .15 | no | first is bright red |
| `metal_toolbox` | grey-green toolbox, open | .40 x .35 x .29 | parts | |
| `tool_cart`, `hand_truck` | trolley, sack truck | 1.27 x .96 x .75, .59 x 1.40 x .69 | no | bright green, red; both scuffed |
| `industrial_storage_cart` | cage trolley | 1.60 x 1.38 x 1.10 | no | bulky |
| `wooden_ladder`, `wooden_broom`, `dustpan` | | .96 x 1.33 x .50, .49 x 1.45 x .11, .33 x .10 x .37 | no | broom sits .12 below its origin |
| `wooden_crate_01` / `wooden_crate_02` | crates | .83 x .35 x .41 / .53 x .46 x 1.17 | parts | |
| `wooden_military_crate` | long lidded crate | 1.24 x .46 x .52 | parts | |
| `old_military_crate` | crates, one shut, one open | each .80 x .30 x .50 | **set of 2** | |
| `wine_barrel_01`, `wooden_bucket_01` | barrel, pail | .74 x .87 x .76, .37 x .55 x .34 | parts | |
| `medical_box` | green case | .53 x .10 x .35 | parts | |
| `chemistry_set` | glassware, bottles, stands, burner | 1.08 x .43 x .35 laid out | **set of 50** | bottle contents, stoppers and labels are separate and lie apart from their bottles |
| `bunsen_burner` | burner and stand | .14 x .17 x .14 | parts | bright blue |
| `industrial_microscope` | inspection microscope | .21 x .46 x .50 | parts | later than the period |
| `retro_multimeter` | test meter | .22 x .28 x .20 | parts | 1960s–70s |
| `vintage_spacecraft_instrument` | pale-green panel with round scope | .41 x .27 x .20 | no | 1960s; origin at centre |
| `filmstrip_projector_8mm` | 8 mm projector | .25 x .35 x .60 | parts | 33k tris |
| `vintage_video_camera` | cine camera | .07 x .14 x .13 | no | |
| `signal_flashlight` | right-angle torch | .07 x .15 x .04 | parts | military |
| `magnifying_glass_01`, `clipboard` | | .13 x .27 x .03, .23 x .04 x .34 | no | glass stands upright |
| `stationery_supplies` | pencils (4), pens (3), cup, eraser | pencils .09–.19 long | **set of 9** | modern colours; each floats at its own height |

## Lamps

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `wooden_lantern_01` / `Lantern_01` | lanterns | .22 x .53 x .23 / .12 x .29 x .10 | parts | `Lantern_01` is 34k tris |
| `vintage_oil_lamp` | oil lamp | .22 x .80 x .22 | parts | floral glass; open flame |
| `hanging_industrial_lamp` | pale green pendant | .55 x 1.36 x .55 | no | **origin at the ceiling**. Prefer `parts/lamps/pendant_green` |
| `desk_lamp_arm_01` | sprung desk lamp | .20 x .89 x .61 | no | clamps .09 below its origin |
| `industrial_caged_sconce` | caged wall lamps | 1.21 x .91 x .39 laid out | **set** | use `parts/lamps/bulkhead_caged` |
| `lightbulb_01` | bulb | .06 x .10 x .06 | no | |
| `industrial_pipe_lamp` | lamp made of pipe | .18 x .36 x .26 | parts | **avoid**: steampunk |

## Plants

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `shrub_sorrel_01` | tiny sprigs, good as seedlings | each .02–.07 wide, .02–.06 tall | **set of 11** | |
| `potted_plant_04` | small potted plant | .17 x .27 x .18 | parts | |
| `potted_plant_01` / `potted_plant_02` | large potted plants | .59 x 1.35 x .63 / .70 x .84 x .66 | parts | **176k** / 70k tris |
| `pachira_aquatica_01` | money trees, no pots | heights 1.3, .7, 1.1, 1.9 | **set of 4**, 6.9 m apart | 77k tris in all |
| `fern_02` / `calathea_orbifolia_01` | fern / broad-leaved plant, no pots | about .43 tall | **sets of 4 / 5** | |
| `anthurium_botany_01` | broad-leaved plant, no pots | .14–.50 tall | **set of 6** | 67k tris in all |
| `othonna_cerarioides` | succulent shrub | 3.97 x 1.97 x 1.80 laid out | **set** | 118k tris |
| `planter_box_01`, `planter_pot_clay` | trough, clay pot | .91 x .42 x .41, .27 x .22 x .26 | no | |
| `seeding_tray_01` | seed tray | .22 x .06 x .22 | no | black plastic: modern |
| `watering_can_metal_01`, `trowel_01` | | .19 x .20 x .45, .10 x .10 x .35 | no | trowel origin at centre |

## Personal and decorative

| id | what it is | size | set? | what is wrong with it |
|---|---|---|---|---|
| `Ukulele_01` | ukulele, upright | .18 x .53 x .05 | no | |
| `book_encyclopedia_set_01` | 20 matching volumes | .55 x .24 x .16 | parts | 67k tris: once only. Origin at the left end |
| `alarm_clock_01`, `wall_clock` | | .13 x .17 x .07, .32 across x .05 | parts | wall clock origin at centre of its back |
| `lambis_shell` | spider conch | .14 x .05 x .07 | no | |
| `antique_ceramic_vase_01`, `ceramic_vase_02`, `brass_vase_01` | vases | .26 x .44, .22 x .31, .23 x .69 | no | |
| `vintage_suitcase` | suitcases | each .69 x .57 x .24 | **set of 2** | one is covered in travel stickers naming real places |
| `standing_picture_frame_01` / `_02` | small frames | .10 x .25 x .20 / .10 x .27 x .22 | no | contain a photograph (01: a canal town); check yours shows no person |
| `hanging_picture_frame_01` | wall frame | .59 x .84 x .02 | no | origin at centre of its back |
| `postcard_set_01` | postcards | each .17 x .11, flat | **set of 20** | **real landmarks**; no thickness; .22 in front of their origin |
| `dartboard` | dartboard | .45 across x .04 | no | origin at centre of its back |
| `rubber_boots` | rubber boots, clean pair and dirty pair | each boot .09 x .37 x .27 | **set of 4** | |
| `binoculars` | binoculars with strap | .17 x .08 x .29 | no | `vintage_binocular` suits the period better |
| `arctic_dumbbell`, `arctic_kettlebell` | weights | 155 x 155 x 333, 6.4 x 5.0 x 5.8 **as imported** | | not in metres: scale about .001 and .045 |
| `wooden_candlestick` | candlestick | .10 x .22 x .10 | no | **avoid: 213k tris** |

## Not available in either free library

No rug, newspaper, gramophone, violin, telescope, clothing, iron, music stand, calendar or sextant. The `props/personal/` builder is making the personal ones. For tartan or plaid cloth, search ambientCG for `Fabric050` to `Fabric057` (not downloaded).
