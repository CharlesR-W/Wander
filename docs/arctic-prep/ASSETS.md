# Arctic Station asset inventory

Materials, props and sound for the library, boot room, living quarters, gym, galley, rail
crossing and exterior. The glTF files retain their source pivots, units and materials. Adjust
the scene instances using the placement notes below.

Author, licence and source URL are in [assets/LICENSES.csv](../../assets/LICENSES.csv). Carry
the credited author, source URL and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
notice into distributed credits for any CC BY asset used. Indicate adaptations if applicable.
All Poly Haven, ambientCG and Freesound assets below are CC0.
[Poly Haven licence](https://polyhaven.com/license) · [ambientCG licence](https://docs.ambientcg.com/license/)

## Textures

Materials are world-triplanar. The repeat is the reciprocal of the material's `uv1_scale`.
Estimated repeats apply where the source supplied no physical dimensions. On moving props, use a
local material copy with `uv1_world_triplanar = false`.

| Use | Source ID | Godot resource | Repeat | Licence | Placement |
|---|---|---|---:|---|---|
| Wall paint | [ambientcg:PaintedPlaster017](https://ambientcg.com/a/PaintedPlaster017) | `res://assets/library/textures/PaintedPlaster017/PaintedPlaster017.tres` | 2.00 m est. | CC0 | White paint with low-contrast irregularities for interior wall panels. |
| Wall plaster | [ambientcg:Plaster001](https://ambientcg.com/a/Plaster001) | `res://assets/library/textures/Plaster001/Plaster001.tres` | 2.00 m est. | CC0 | Pale matte plaster with visible grain for utility or secondary walls. |
| Sheet flooring | [ambientcg:Plastic013A](https://ambientcg.com/a/Plastic013A) | `res://assets/library/textures/Plastic013A/Plastic013A.tres` | 2.00 m est. | CC0 | Pale unseamed plastic set to satin roughness for sheet vinyl. |
| Linoleum | [polyhaven:linoleum_brown](https://polyhaven.com/a/linoleum_brown) | `res://assets/library/textures/linoleum_brown/linoleum_brown.tres` | 2.00 m | CC0 | Plain linoleum with warm brown albedo for warmer rooms. |
| Birch surface | [ambientcg:Wood090B](https://ambientcg.com/a/Wood090B) | `res://assets/library/textures/Wood090B/Wood090B.tres` | 1.40 m | CC0 | Pale clean birch with subtle grain for cabinetry and furniture. |
| Felt upholstery | [ambientcg:Fabric034](https://ambientcg.com/a/Fabric034) | `res://assets/library/textures/Fabric034/Fabric034.tres` | 0.60 m est. | CC0 | Light grey felt grain at an estimated 0.60 m repeat. |
| Carpet | [ambientcg:Carpet001](https://ambientcg.com/a/Carpet001) | `res://assets/library/textures/Carpet001/Carpet001.tres` | 2.00 m est. | CC0 | Grey carpet with subtle longitudinal bands. |
| Carpet alternative | [ambientcg:Carpet014](https://ambientcg.com/a/Carpet014) | `res://assets/library/textures/Carpet014/Carpet014.tres` | 0.65 m est. | CC0 | Pale low-pile weave at an estimated 0.65 m repeat. |
| Pale concrete | [ambientcg:Concrete046](https://ambientcg.com/a/Concrete046) | `res://assets/library/textures/Concrete046/Concrete046.tres` | 2.40 m | CC0 | Smooth light grey concrete for sealed or cast floors. |
| Utility rubber | [ambientcg:Rubber001](https://ambientcg.com/a/Rubber001) | `res://assets/library/textures/Rubber001/Rubber001.tres` | 0.75 m | CC0 | Dark fine-flecked gym or boot-room rubber. |
| Rubber tiles | [polyhaven:rubber_tiles](https://polyhaven.com/a/rubber_tiles) | `res://assets/library/textures/rubber_tiles/rubber_tiles.tres` | 2.00 m | CC0 | Dark interlocking utility or exercise floor tiles. |
| Brushed steel | [ambientcg:Metal011](https://ambientcg.com/a/Metal011) | `res://assets/library/textures/Metal011/Metal011.tres` | 2.00 m est. | CC0 | Fine brushing for counters or appliances. Metallic response enabled. |
| White square tile | [ambientcg:Tiles002](https://ambientcg.com/a/Tiles002) | `res://assets/library/textures/Tiles002/Tiles002.tres` | 2.00 m est. | CC0 | Light grey square tile and subdued grout. Each tile is about 0.50 m. |
| White wall tile | [ambientcg:Tiles011](https://ambientcg.com/a/Tiles011) | `res://assets/library/textures/Tiles011/Tiles011.tres` | 2.00 m est. | CC0 | Staggered rectangles with pale marbling for kitchen or bath. |
| Painted ribbed panel | [ambientcg:CorrugatedSteel007A](https://ambientcg.com/a/CorrugatedSteel007A) | `res://assets/library/textures/CorrugatedSteel007A/CorrugatedSteel007A.tres` | 2.00 m est. | CC0 | Icy-blue paint and regular fasteners for exterior accents. |
| Ribbed metal | [ambientcg:CorrugatedSteel009](https://ambientcg.com/a/CorrugatedSteel009) | `res://assets/library/textures/CorrugatedSteel009/CorrugatedSteel009.tres` | 2.00 m est. | CC0 | Tight dark-grey corrugation for service enclosures or as a normal map for pale paint. |
| Smooth snow | [ambientcg:Snow001](https://ambientcg.com/a/Snow001) | `res://assets/library/textures/Snow001/Snow001.tres` | 2.00 m est. | CC0 | Clean white undulations for untouched drifts. |
| Packed snow | [ambientcg:Snow006](https://ambientcg.com/a/Snow006) | `res://assets/library/textures/Snow006/Snow006.tres` | 2.50 m | CC0 | Fine granular relief for trodden or wind-packed areas. |
| Fractured ice | [ambientcg:Ice004](https://ambientcg.com/a/Ice004) | `res://assets/library/textures/Ice004/Ice004.tres` | 2.00 m est. | CC0 | Green-grey cells and white crack edges. Use selectively as a crack-map source. |

Shared materials for the same palette

- White acoustic ceiling `res://assets/library/textures/OfficeCeiling001/OfficeCeiling001.tres`. This CC0 ceiling material already has a 3.85 m repeat and takes separately placed fixtures.
- White painted steel `res://assets/shared/materials/white_steel.tres`. The concurrent steel kit uses CC0 ambientCG Metal032 maps for paint, enamel, mullions and trim.
- Birch plywood `res://assets/shared/materials/birch_ply.tres`. The concurrent books kit added this after Wood090B was fetched as a face-material option.
- The concurrent weather and ice kits own the station-ready snow and ice materials. The library maps above are candidates for those kits.

## Models

Dimensions are in **imported X × Y × Z metres**. `./wander info` reported several nested glTF
models at local-node scale or orientation. The table uses Godot mesh bounds after scene-tree
entry. Base Y is the lowest point before placement. Apply the suggested scale and facing
to the instance, then place its lowest point on the supporting surface. A set contains distinct
objects or alternatives. Add collision in the scene where needed. Use simple models for dense
repetition on the UHD 630.

| Model / source | Godot resource | Imported X × Y × Z | Base Y | Parts / set | Licence | Placement |
|---|---|---:|---:|---|---|---|
| [Lounge Chair - Agave Ethimo](https://sketchfab.com/3d-models/lounge-chair-agave-ethimo-1c26ee4a529d44b6abf86f66a852d537) | `res://assets/library/models/arctic_plywood_chair/arctic_plywood_chair.gltf` | 0.65 × 0.68 × 0.65 m | -0.017 m | One chair, seat and frame · 6,352 tris | CC BY 4.0 | Pale molded seat and plain slender legs for a reading table. |
| [Armchair low poly](https://sketchfab.com/3d-models/armchair-low-poly-e0c098c5d32a42f997cb61aee8555add) | `res://assets/library/models/arctic_reading_armchair/arctic_reading_armchair.gltf` | 0.73 × 0.75 × 0.66 m | 0 m | 1 mesh · 2,682 tris | CC BY 4.0 | Neutral fabric reading seat. A close visual fit for the library. |
| [Coffee Table Round 01](https://polyhaven.com/a/coffee_table_round_01) | `res://assets/library/models/coffee_table_round_01/coffee_table_round_01.gltf` | 1.30 × 0.49 × 1.30 m | -0.001 m | 1 mesh | CC0 | White circular table for library seating clusters. |
| [Side Table 01](https://polyhaven.com/a/side_table_01) | `res://assets/library/models/side_table_01/side_table_01.gltf` | 0.55 × 0.55 × 0.45 m | -0.002 m | 1 mesh | CC0 | Simple wooden bedside or reading table. |
| [Ikea looking Desk](https://sketchfab.com/3d-models/ikea-looking-desk-5fd5071cdac246d891f8909daba23b36) | `res://assets/library/models/arctic_worktable/arctic_worktable.gltf` | 2.78 × 3.24 × 6.75 m | -3.150 m | One desk with legs · 1,004 tris | CC BY 4.0 | Simple pale desk for a work surface or reading station. Try scale 0.22 for about 0.61 × 0.71 × 1.49 m. The long side runs along Z. |
| [Ceramic White Mug](https://sketchfab.com/3d-models/ceramic-white-mug-fdf735d1f8f6469d892a989b509cd245) | `res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf` | 19.26 × 15.36 × 14.07 m | 0.282 m | 1 mesh · 2,112 tris | CC BY 4.0 | Plain ceramic for coffee tables and the kitchenette. Try scale 0.006 for about 0.09 m tall. |
| [Electric Kettle](https://sketchfab.com/3d-models/electric-kettle-d3258646c9884e66a77aab21049af932) | `res://assets/library/models/arctic_electric_kettle/arctic_electric_kettle.gltf` | 10.55 × 17.09 × 15.59 m | 0.701 m | One kettle and base · 1,821 tris | CC BY 4.0 | Simple electric kettle with a dark handle. Try scale 0.016 for a 0.27 m tall kettle. |
| [Moka Coffee Pot](https://sketchfab.com/3d-models/moka-coffee-pot-404286b90ecf492fac5a3213586b16ec) | `res://assets/library/models/arctic_moka_pot/arctic_moka_pot.gltf` | 2.05 × 2.75 × 1.27 m | 0 m | One coffee pot, separate parts · 2,001 tris | CC BY 4.0 | Small stovetop coffee maker for the galley. Try scale 0.07 for about 0.19 m height. |
| [CC0 - Plate](https://sketchfab.com/3d-models/cc0-plate-7965e92e55174bfbb3ad92eed25d863b) | `res://assets/library/models/arctic_white_plate/arctic_white_plate.gltf` | 0.21 × 0.02 × 0.21 m | -0.009 m | 1 mesh · 2,336 tris | CC BY 4.0 | Plain white ceramic. Sketchfab specifies CC BY 4.0 in its licence field. |
| [Ceramic_bowl_and_plate](https://sketchfab.com/3d-models/ceramic-bowl-and-plate-0ddd47bcb3b84cef95f13677f97211b2) | `res://assets/library/models/arctic_soup_bowl/arctic_soup_bowl.gltf` | 0.30 × 0.06 × 0.18 m | 0 m | Bowl and plate in one mesh · 11,152 tris | CC BY 4.0 | White ceramic for kitchen storage and place settings. |
| [Simple cutlery set](https://sketchfab.com/3d-models/simple-cutlery-set-4b7c5f0ce7bf475bac9b2108bcd4531f) | `res://assets/library/models/arctic_cutlery/arctic_cutlery.gltf` | 7.70 × 0.54 × 5.74 m | -0.337 m | Set of six utensils · 1,204 tris | CC BY 4.0 | Grouped knife, fork and spoon. Try scale 0.037 for roughly 0.20 m utensils. Pick individual meshes for place settings. |
| [Potted Plant 04](https://polyhaven.com/a/potted_plant_04) | `res://assets/library/models/potted_plant_04/potted_plant_04.gltf` | 0.17 × 0.27 × 0.18 m | 0 m | 4 meshes, one prop | CC0 | Compact upright plant in a grey-white pot. |
| [Wooden Floor Lamp](https://sketchfab.com/3d-models/wooden-floor-lamp-4766a03aa796440598426f8d5e975fec) | `res://assets/library/models/arctic_floor_lamp/arctic_floor_lamp.gltf` | 0.53 × 1.66 × 0.53 m | 0.001 m | 1 mesh · 3,700 tris | CC BY 4.0 | Shaded floor lamp for a warm reading pool. Add a Fixture light near the shade. |
| [Bedroom Table Lamp](https://sketchfab.com/3d-models/bedroom-table-lamp-730f64ae79a342178afee77475269623) | `res://assets/library/models/arctic_table_lamp/arctic_table_lamp.gltf` | 0.35 × 0.59 × 0.45 m | 2.197 m | One lamp and shade · 440 tris | CC BY 4.0 | Simple shaded bedside lamp. Add a Fixture light. Approximately 0.59 m tall. At source scale use a local offset near `Vector3(-14.46, -2.20, -5.79)` to center and ground it. |
| [Pillow02](https://sketchfab.com/3d-models/pillow02-df8913309a8449c899c2057a9db90d79) | `res://assets/library/models/arctic_pillow/arctic_pillow.gltf` | 0.82 × 0.35 × 0.97 m | 0.001 m | 1 mesh · 29,052 tris | CC BY 4.0 | Plain loose bedding pillow for the alcove and reading seats. Try scale 0.58 for roughly 0.47 × 0.20 × 0.56 m. |
| [Toalla Doblada 2 (Materiales Editables)](https://sketchfab.com/3d-models/toalla-doblada-2-materiales-editables-d1908c15834249a5883639baf15e132e) | `res://assets/library/models/arctic_folded_textile/arctic_folded_textile.gltf` | 0.20 × 0.06 × 0.22 m | 0 m | 1 mesh · 10,160 tris | CC BY 4.0 | Folded textile sold as a towel. Works as a small folded throw or laundry prop. Approximately 0.20 × 0.06 × 0.22 m. Scale to about 1.5 for a wider folded throw. |
| [Sleeping bag](https://sketchfab.com/3d-models/sleeping-bag-8098c046310445b6b15c0f1466509e35) | `res://assets/library/models/arctic_sleeping_bag/arctic_sleeping_bag.gltf` | 1.00 × 0.14 × 2.00 m | -0.070 m | 1 mesh · 378 tris | CC BY 4.0 | Low polygon sleeping bag for the library alcove. Lift 0.07 m for floor placement. |
| [Bed - Sample](https://sketchfab.com/3d-models/bed-sample-b547d81073b64d3e97200fd3ae9a74af) | `res://assets/library/models/arctic_single_bed/arctic_single_bed.gltf` | 1.00 × 0.92 × 2.11 m | 0 m | One bed, frame and bedding meshes · 6,304 tris | CC BY 4.0 | Plain single bed with basic mattress for quarters. |
| [Scandinavian Corner Sofa](https://sketchfab.com/3d-models/scandinavian-corner-sofa-e106818c22574e16aebbd7d2ce4d2599) | `res://assets/library/models/arctic_sofa/arctic_sofa.gltf` | 1.00 × 0.36 × 0.39 m | -0.178 m | 1 mesh, integrated cushions · 29,902 tris | CC0 | Neutral contemporary fabric sofa for living quarters. Try scale 2.3 for approximately 2.31 × 0.82 × 0.89 m. |
| [Open Book](https://sketchfab.com/3d-models/open-book-7a4b9e1743714d6dab410e22e5884bf1) | `res://assets/library/models/arctic_open_book/arctic_open_book.gltf` | 21.15 × 2.99 × 17.05 m | -0.280 m | 1 mesh · 1,216 tris | CC BY 4.0 | Open book silhouette for tabletops. Blank pages can take page art. Try scale 0.015 for a spread about 0.32 m wide. |
| [Variety of Books](https://sketchfab.com/3d-models/variety-of-books-9ecd80af3b7e4cd59efb4c141511a55b) | `res://assets/library/models/arctic_book_row/arctic_book_row.gltf` | 1.46 × 2.46 × 4.09 m | -0.003 m | One row, several books · 780 tris | CC BY 4.0 | Lightweight row of books for repeated library dressing. Try scale 0.12 for a 0.49 m run with 0.30 m tall books. The row runs along Z. |
| [cooking pot](https://sketchfab.com/3d-models/cooking-pot-d7029881366d4749bfd34e8eec2996d0) | `res://assets/library/models/arctic_cooking_pot/arctic_cooking_pot.gltf` | 2.61 × 1.26 × 2.04 m | -0.018 m | One pot and lid · 1,390 tris | CC BY 4.0 | Lidded galley pot. Try scale 0.12 for a 0.31 m wide pot. |
| [frying pan](https://sketchfab.com/3d-models/frying-pan-117847fe1b1e45989a7b8fde031eabc3) | `res://assets/library/models/arctic_frying_pan/arctic_frying_pan.gltf` | 3.36 × 0.31 × 2.04 m | 0.026 m | 1 mesh · 775 tris | CC BY 4.0 | Plain dark skillet. Try scale 0.12 for about 0.40 m including the handle. |
| [Electric Stove](https://polyhaven.com/a/electric_stove) | `res://assets/library/models/electric_stove/electric_stove.gltf` | 0.50 × 0.86 × 0.65 m | 0 m | 19 meshes, one prop | CC0 | White freestanding electric range for the galley. |
| [Refrigerator - Grey Polished Metal](https://sketchfab.com/3d-models/refrigerator-grey-polished-metal-2071bda681b642218b6829b82e4fd93b) | `res://assets/library/models/arctic_fridge/arctic_fridge.gltf` | 3.96 × 7.95 × 3.42 m | 0.006 m | 1 mesh · 2,096 tris | CC BY 4.0 | Tall contemporary refrigerator with grey doors. |
| [KOHLER Undermount Double-Bowl Kitchen Sink](https://sketchfab.com/3d-models/kohler-undermount-double-bowl-kitchen-sink-8bc381a229e34834bd8e20ca6011e82f) | `res://assets/library/models/arctic_kitchen_sink/arctic_kitchen_sink.gltf` | 35.13 × 10.49 × 20.13 m | -5.246 m | One double-bowl sink · 7,854 tris | CC BY 4.0 | Stainless kitchen sink. Mount the rim at the worktop. Try scale 0.024 for an 0.84 m wide sink. |
| [Steel Frame Shelves 01](https://polyhaven.com/a/steel_frame_shelves_01) | `res://assets/library/models/steel_frame_shelves_01/steel_frame_shelves_01.gltf` | 10.97 × 21.41 × 5.02 m | -0.011 m | 1 mesh | CC0 | Utility rack with wood boards on a black frame. Try scale 0.10 for a roughly 1.10 × 2.14 × 0.50 m shelf. |
| [Plastic Container](https://polyhaven.com/a/plastic_container) | `res://assets/library/models/plastic_container/plastic_container.gltf` | 0.90 × 0.43 × 0.63 m | 0 m | 1 mesh | CC0 | Dark tote with a red lid for a sparse color accent. |
| [Plastic Crate 02](https://polyhaven.com/a/plastic_crate_02) | `res://assets/library/models/plastic_crate_02/plastic_crate_02.gltf` | 0.51 × 0.25 × 0.41 m | 0 m | 1 mesh | CC0 | Yellow vented utility crate. |
| [20 Lbs Dumbbells](https://sketchfab.com/3d-models/20-lbs-dumbbells-9f1520a479b34af7bc2c2fbcc2f362f5) | `res://assets/library/models/arctic_dumbbell/arctic_dumbbell.gltf` | 110.68 × 110.68 × 332.76 m | -55.338 m | One weight, two parts · 544 tris | CC BY 4.0 | Compact dark exercise weight. Try scale 0.001 for a 0.33 m long dumbbell. |
| [Little Gym Stuff - Kettlebell](https://sketchfab.com/3d-models/little-gym-stuff-kettlebell-925d98d9ba764e2186980b0d3da65fa2) | `res://assets/library/models/arctic_kettlebell/arctic_kettlebell.gltf` | 4.81 × 5.04 × 3.63 m | 0 m | 1 mesh · 336 tris | CC BY 4.0 | Plain dark cast-iron weight. Try scale 0.045 for about 0.23 m height. |
| [Gym Bench Chair](https://sketchfab.com/3d-models/gym-bench-chair-6d2809949c9149d990995ebc40d4109f) | `res://assets/library/models/arctic_gym_bench/arctic_gym_bench.gltf` | 0.82 × 1.00 × 1.30 m | 0 m | One bench, two parts · 1,580 tris | CC BY 4.0 | Simple adjustable training bench. Approximately 1.30 m long in source scale, with a lateral pivot offset. At source scale use a local offset near `Vector3(9.34, 0, 1.93)` to center and ground it. |
| [Treadmill 3D Model](https://sketchfab.com/3d-models/treadmill-3d-model-1346f077ce5a473ea9715230244907f9) | `res://assets/library/models/arctic_treadmill/arctic_treadmill.gltf` | 99.39 × 147.87 × 231.15 m | 0.024 m | One treadmill · 856 tris | CC BY 4.0 | Realistic cardio equipment for the exercise room. Try scale 0.009 for approximately 0.89 × 1.33 × 2.08 m. At that scale use a local offset near `Vector3(3.15, 0, -16.51)` to center it. |
| [Exercise Cycle](https://sketchfab.com/3d-models/exercise-cycle-d467b8f60cad4a40a5578b6cae8d4551) | `res://assets/library/models/arctic_exercise_bike/arctic_exercise_bike.gltf` | 0.03 × 0.03 × 0.02 m | 0.005 m | One bike, separate parts · 2,112 tris | CC BY 4.0 | Neutral upright alternative to the treadmill. The source is miniature. Try scale 40 for about 1.20 m height. Confirm the footprint after choosing its facing. |
| [Yoga Mat & blocks](https://sketchfab.com/3d-models/yoga-mat-blocks-bd0d51f3d92e4a1c9998efa495a16376) | `res://assets/library/models/arctic_yoga_mat/arctic_yoga_mat.gltf` | 31.50 × 5.59 × 72.05 m | 0 m | Mat and separate blocks · 1,984 tris | CC BY 4.0 | Exercise mat for open floor or storage. Try scale 0.024 for a 1.73 m mat. Hide blocks for a clear floor. |
| [Washer Dryer Machine](https://sketchfab.com/3d-models/washer-dryer-machine-8358b47f171d43e98f473083ce55b36e) | `res://assets/library/models/arctic_washing_machine/arctic_washing_machine.gltf` | 9.15 × 11.52 × 8.81 m | 0 m | One front-load unit · 3,001 tris | CC BY 4.0 | Front-loader for the laundry room. Try scale 0.073 for roughly 0.67 × 0.84 × 0.64 m. |
| [Modern Clothes Dryer](https://sketchfab.com/3d-models/modern-clothes-dryer-ea0080f2433b41578145944a3d0b350c) | `res://assets/library/models/arctic_dryer/arctic_dryer.gltf` | 556.96 × 763.86 × 593.33 m | 0 m | 1 mesh · 1,670 tris | CC BY 4.0 | White front-loading dryer with a simple fascia. Try scale 0.0011 for roughly 0.61 × 0.84 × 0.65 m. The door faces sideways in source space. |
| [Plastic Laundry Basket Free](https://sketchfab.com/3d-models/plastic-laundry-basket-free-e898ce6b3c7d4b5e885060deb740dbee) | `res://assets/library/models/arctic_laundry_basket/arctic_laundry_basket.gltf` | 1.20 × 0.47 × 0.71 m | -0.002 m | 1 mesh · 16,082 tris | CC BY 4.0 | Perforated plastic laundry prop. Try scale 0.50 for a 0.60 m wide basket. |
| [Puffer Scan MEDPOLY](https://sketchfab.com/3d-models/puffer-scan-medpoly-77d793c0c9a340f79947cfb291b9bd03) | `res://assets/library/models/arctic_winter_jacket/arctic_winter_jacket.gltf` | 1.34 × 0.76 × 0.37 m | -0.689 m | 1 mesh · 7,570 tris | CC BY 4.0 | Puffer scan for the boot room. The sleeves remain posed. The source is approximately 1.34 m across the posed sleeves, with a lateral pivot offset. |
| [Coat Hat Rack](https://sketchfab.com/3d-models/coat-hat-rack-b53aa4a6c9274284b0b35a229adcaae7) | `res://assets/library/models/arctic_coat_hooks/arctic_coat_hooks.gltf` | 1.14 × 0.26 × 0.15 m | 0.112 m | One rack, hooks are separate meshes · 9,122 tris | CC BY 4.0 | Wall-mounted hook rack. About 1.15 m wide. The mesh center lies 0.45 m to the left of its pivot. |
| [Rubber Boots](https://polyhaven.com/a/rubber_boots) | `res://assets/library/models/rubber_boots/rubber_boots.gltf` | 0.89 × 0.37 × 0.27 m | 0 m | Set of two pairs | CC0 | Green wellingtons for the boot room. Clean and dirty left/right variants share the scene. Use one pair. The full set is about 56,000 triangles. |
| [Snow Boots](https://sketchfab.com/3d-models/snow-boots-34552b94eea54ad4a1acbd50a16284ba) | `res://assets/library/models/arctic_snow_boots/arctic_snow_boots.gltf` | 0.27 × 0.16 × 0.19 m | 0 m | One boot · 19,836 tris | CC BY 4.0 | Winter boot scan for the boot room. Approximately 0.27 m long. Place two instances if you need a pair. |
| [Walkie Talkie](https://sketchfab.com/3d-models/walkie-talkie-5d57f97915a844f584157cb86a474eba) | `res://assets/library/models/arctic_handheld_radio/arctic_handheld_radio.gltf` | 168.49 × 456.79 × 135.38 m | -231.910 m | One radio, separate parts · 6,800 tris | CC BY 4.0 | Portable dual-band radio for the tower or boot room. Try scale 0.0005 for about 0.23 m including antenna. |
| [Realistic Flat-Screen Monitor Model](https://sketchfab.com/3d-models/realistic-flat-screen-monitor-model-78401f01d3f4439eb251335ae9ec073c) | `res://assets/library/models/arctic_flat_monitor/arctic_flat_monitor.gltf` | 0.90 × 2.43 × 2.79 m | -1.433 m | One screen and stand · 1,076 tris | CC BY 4.0 | Flat-panel display. Add custom screen graphics if needed. Try scale 0.20 for a 0.56 m wide screen. Turn it to face the desk. |
| [Low-Poly Modern Laptop with Closing Animation](https://sketchfab.com/3d-models/low-poly-modern-laptop-with-closing-animation-c2a2194462be4f119eff2f1355d03fb1) | `res://assets/library/models/arctic_laptop/arctic_laptop.gltf` | 1.38 × 0.91 × 1.17 m | -0.003 m | One laptop with hinge animation · 880 tris | CC BY 4.0 | Contemporary clamshell for the tower and desks. Try scale 0.24 for about 0.33 m width. Use the stationary open pose. |
| [Whiteboard](https://sketchfab.com/3d-models/whiteboard-eff6059c0f654aa3a5ba5e10eb59591e) | `res://assets/library/models/arctic_whiteboard/arctic_whiteboard.gltf` | 286.71 × 176.31 × 97.66 m | -88.156 m | One wall board · 948 tris | CC BY 4.0 | Blank board for placing custom math graphics. Try scale 0.0052 for a roughly 1.5 m wide display. Square it to the wall. |

Available stock

- `res://assets/library/models/potted_plant_02/potted_plant_02.gltf` and `res://assets/library/models/calathea_orbifolia_01/calathea_orbifolia_01.gltf` supplement the white-pot plant. Calathea is a spread of variants.
- `res://assets/library/models/metal_office_desk/metal_office_desk.gltf` is an existing utilitarian desk. `res://assets/library/models/SchoolChair_01/SchoolChair_01.gltf` is an existing plastic chair.
- `res://assets/library/models/korean_fire_extinguisher_01/korean_fire_extinguisher_01.gltf` already covers the extinguisher.

## Audio

All output is 44.1 kHz Ogg Vorbis. Continuous beds were trimmed, crossfaded at their ends and
measured at roughly −23 LUFS. Set the balance in the scene. Enable looping on the continuous
kettle and fridge sources if used through a plain `AudioStreamPlayer3D`. The rail car uses its
67 s loop through the two-minute ride, with separate start and stop cues. For footsteps use
`footstep = "snow"` or `footstep = "metal"`. Each folder has 12 stereo samples matching the existing
naming and format. The files use Freesound's high-quality Ogg previews. Export checks covered
decoding, loudness and loop boundary levels. [Freesound API](https://freesound.org/docs/api/resources_apiv2.html)

| Sound | Type | Godot resource | Duration | Freesound source | Licence | Placement |
|---|---|---|---:|---|---|---|
| Blizzard field | Loop | `res://assets/shared/audio/ambience/arctic_blizzard_field.ogg` | 78 s | [35480](https://freesound.org/people/martypinso/sounds/35480/) | CC0 | Field recording of wind and snow skimming the ground. |
| Blizzard howl | Loop | `res://assets/shared/audio/ambience/arctic_blizzard_howl.ogg` | 65 s | [441244](https://freesound.org/people/enricoviets/sounds/441244/) | CC0 | Designed arctic howl with a distinct gust profile. |
| Wind light | Loop | `res://assets/shared/audio/ambience/arctic_wind_light.ogg` | 62 s | [450142](https://freesound.org/people/kyles/sounds/450142/) | CC0 | Light outdoor wind recorded in Nunavik. Faint distant water is part of the source. |
| Wind muffled | Loop | `res://assets/shared/audio/ambience/arctic_wind_muffled.ogg` | 64 s | [840120](https://freesound.org/people/JORDI77RS/sounds/840120/) | CC0 | Interior window recording, further low-pass filtered for wind through glazing and walls. |
| Hail on glass | Loop | `res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg` | 68.1 s | [155611](https://freesound.org/people/StaryTlustyKocour/sounds/155611/) | CC0 | Hail recorded from inside against glass. |
| Hvac soft | Loop | `res://assets/shared/audio/ambience/arctic_hvac_soft.ogg` | 79 s | [715606](https://freesound.org/people/TRP/sounds/715606/) | CC0 | Quiet small-room HVAC air bed. |
| Hvac large | Loop | `res://assets/shared/audio/ambience/arctic_hvac_large.ogg` | 60 s | [453542](https://freesound.org/people/kyles/sounds/453542/) | CC0 | Distant broad ventilation tone for a larger service space. |
| Ice cavern | Loop | `res://assets/shared/audio/ambience/arctic_ice_cavern.ogg` | 74 s | [636106](https://freesound.org/people/fonografico/sounds/636106/) + [737896](https://freesound.org/people/Vrymaa/sounds/737896/) | CC0 | Low cavern bed mixed with filtered frozen-lake creaks and staggered echo. |
| Rail car hum | Loop | `res://assets/shared/audio/ambience/arctic_rail_car_hum.ogg` | 67 s | [434382](https://freesound.org/people/felix.blume/sounds/434382/) | CC0 | Muffled funicular cable recording for the crossing car. Loop under the full ride. |
| Fridge hum | Loop | `res://assets/shared/audio/ambience/arctic_fridge_hum.ogg` | 50 s | [573932](https://freesound.org/people/TRP/sounds/573932/) | CC0 | Steady refrigerator recording for a spatial point source. |
| Kettle boil | Loop | `res://assets/shared/audio/sfx/arctic_kettle_boil.ogg` | 36 s | [645976](https://freesound.org/people/Morphic__/sounds/645976/) | CC0 | Close kettle simmer/boil recording. Loop only while the kettle is active. |
| Rail car start | One-shot | `res://assets/shared/audio/sfx/arctic_rail_car_start.ogg` | 1.64 s | [438497](https://freesound.org/people/craigsmith/sounds/438497/) | CC0 | Relay and motor engagement for departure. |
| Rail car stop | One-shot | `res://assets/shared/audio/sfx/arctic_rail_car_stop.ogg` | 0.97 s | [439431](https://freesound.org/people/maxmaxmaxmaxmaxmaxmax/sounds/439431/) | CC0 | Short motor cutoff/clunk for docking. |
| Light switch | One-shot | `res://assets/shared/audio/sfx/arctic_light_switch.ogg` | 0.42 s | [440498](https://freesound.org/people/ChrisTutorials/sounds/440498/) | CC0 | Single wall-switch click. |
| Door latch | One-shot | `res://assets/shared/audio/sfx/arctic_door_latch.ogg` | 1.22 s | [407318](https://freesound.org/people/kyles/sounds/407318/) | CC0 | Close recording of a heavy metal latch and impact. |
| Sliding door open | One-shot | `res://assets/shared/audio/sfx/arctic_sliding_door_open.ogg` | 5.1 s | [341188](https://freesound.org/people/Yoyodaman234/sounds/341188/) | CC0 | Motorized elevator-door slide and end stop. |
| Sliding door close | One-shot | `res://assets/shared/audio/sfx/arctic_sliding_door_close.ogg` | 6.2 s | [341185](https://freesound.org/people/Yoyodaman234/sounds/341185/) | CC0 | Matching motorized elevator-door closing. |
| Snow steps | 12 singles | `res://core/audio/footsteps/snow/footstep_snow_000.ogg` through `footstep_snow_011.ogg` | 0.55–0.68 s each | [613849](https://freesound.org/people/Nox_Sound/sounds/613849/) | CC0 | Single mountain-boot step on snow. |
| Metal steps | 12 singles | `res://core/audio/footsteps/metal/footstep_metal_000.ogg` through `footstep_metal_011.ogg` | 0.52 s each | [398937](https://freesound.org/people/SoftDistortionFX/sounds/398937/) | CC0 | Single hard-soled step recorded on actual metal grating. |

Godot loaded all 106 new resources. The project-wide `./wander check` also passed.

## Gaps and choices for the build

- The pale sheet flooring is a visual substitute. The sourced plain linoleum is brown. Compare
  Plastic013A and Concrete046 beside birch in the first library bay before choosing the main floor.
- Carpet001 is cooler and Carpet014 has a tighter cream weave. The square tile seams would need to
  come from the floor layout.
- The folded textile is sized as a towel and serves as a small folded throw. The puffer's sleeves
  are posed away from its body, so it works better on a hook seen obliquely.
- The hail source was recorded inside against a glass window. Place it over the glazed roof and
  tune the level in the library. Listen to the weather, utility and crossing loops in context.
- Poly Haven's decorative book row had no glTF download. The imported 780-triangle row fills
  that role. Compare it with the concurrent shelves-and-books kit for the long runs.
- Several Sketchfab candidates exceeded the archive limit or had unusable texture dependencies.
  The API temporarily returned HTTP 429. Retries recovered the chosen props. The pillow and sofa
  are close to the 30,000-triangle ceiling, so reserve them for foreground use.

## Contact sheets

Local PNGs in `assets/library/_cache/`.

- Textures. [walls](../../assets/library/_cache/search-white-plaster.png), [birch](../../assets/library/_cache/search-birch.png), [felt](../../assets/library/_cache/search-felt.png), [carpet](../../assets/library/_cache/search-carpet.png), [concrete](../../assets/library/_cache/search-plain-concrete.png), [linoleum](../../assets/library/_cache/search-linoleum.png), [pale plastic](../../assets/library/_cache/search-white-plastic.png), [rubber](../../assets/library/_cache/search-rubber.png), [brushed metal](../../assets/library/_cache/search-brushed-metal.png), [white tile](../../assets/library/_cache/search-white-tiles.png), [ceiling](../../assets/library/_cache/search-ceiling.png), [painted ribs](../../assets/library/_cache/search-corrugated.png), [bare ribs](../../assets/library/_cache/search-ribbed-metal.png), [snow](../../assets/library/_cache/search-snow.png), [ice](../../assets/library/_cache/search-ice.png).
- Poly Haven props. [tables](../../assets/library/_cache/search-table.png), [plants](../../assets/library/_cache/search-plant.png), [shelves](../../assets/library/_cache/search-shelf.png), [totes](../../assets/library/_cache/search-crate.png), [stoves](../../assets/library/_cache/search-stove.png), [boots](../../assets/library/_cache/search-boot.png).
- Sketchfab seating and lamps. [plywood chair](../../assets/library/_cache/arctic-sketchfab-chair.png), [armchairs](../../assets/library/_cache/arctic-sketchfab-armchair.png), [sofas](../../assets/library/_cache/arctic-sketchfab-sofa.png), [floor lamps](../../assets/library/_cache/arctic-sketchfab-floorlamp.png), [table lamps](../../assets/library/_cache/arctic-sketchfab-tablelamp.png).
- Sketchfab living and library. [desks](../../assets/library/_cache/arctic-sketchfab-worktable.png), [bedding](../../assets/library/_cache/arctic-sketchfab-bed.png), [cushions](../../assets/library/_cache/arctic-sketchfab-cushion.png), [folded textiles](../../assets/library/_cache/arctic-sketchfab-throw.png), [open books](../../assets/library/_cache/arctic-sketchfab-books.png), [book rows](../../assets/library/_cache/arctic-sketchfab-stack.png), [whiteboards](../../assets/library/_cache/arctic-sketchfab-whiteboard.png).
- Sketchfab kitchen and utility. [mugs](../../assets/library/_cache/arctic-sketchfab-mug.png), [kettles](../../assets/library/_cache/arctic-sketchfab-kettle.png), [dishware](../../assets/library/_cache/arctic-sketchfab-dish.png), [pots and pans](../../assets/library/_cache/arctic-sketchfab-cookware.png), [appliances](../../assets/library/_cache/arctic-sketchfab-appliance.png), [gym](../../assets/library/_cache/arctic-sketchfab-gym.png), [washers](../../assets/library/_cache/arctic-sketchfab-washer.png), [dryers](../../assets/library/_cache/arctic-sketchfab-dryer.png), [baskets](../../assets/library/_cache/arctic-sketchfab-laundry.png), [coats](../../assets/library/_cache/arctic-sketchfab-jacket.png), [boot room](../../assets/library/_cache/arctic-sketchfab-bootroom.png), [electronics](../../assets/library/_cache/arctic-sketchfab-devices.png).
