## Library shelving and books (kit-books, 2026-12-06)
Testbed: `places/kit-books/` (75 m aisle, shelving both sides on two levels, a table of loose books).
- **`ShelfRun`** (`core/kit/shelf_run.gd`): a wall run of bookshelf bays full of books. Origin = floor at
  the run's LEFT FRONT corner; runs along +X for `length`, books face +Z. Rotate the node to place it
  (`rotation_degrees = Vector3(0, 90, 0)` faces +X and runs toward -Z). Default look: warm birch-ply
  carcass with visible ply edges (`assets/shared/materials/birch_ply*.tres`); white steel is just
  `frame_material` + `side_edge_material` (see `assets/shared/props/bookshelf_bay_white.tscn`).
  Boards sit a slot (3.2 cm) higher/lower from bay to bay (`board_jitter`), which stops the long view
  turning into a comb. One `StaticBody3D` box per run. Same `seed` = same books; give each run its own.
  ```
  [ext_resource type="Script" path="res://core/kit/shelf_run.gd" id="shelf"]
  [node name="ShelvesWest" type="Node3D" parent="."]
  position = Vector3(-1.53, 0, 38)
  rotation_degrees = Vector3(0, 90, 0)
  script = ExtResource("shelf")
  length = 76.0
  seed = 11
  ```
  Useful knobs: `height` 2.3, `depth` 0.32, `levels` 7, `fill` 0.9, `extras_chance`, `near_range` 7,
  `books = false` for empty shelving.
- **How it stays cheap:** MultiMeshes per 8-bay chunk (sides, plinth, back, boards, cards, extras)
  plus per-2-bay groups of per-book boxes that exist only within `near_range` (visibility range).
  Beyond that each shelf is ONE alpha-tested quad showing the *same* strip of the spine atlas, placed
  1.8 cm behind the spine faces, so it hides inside the near books and shows the same books when they
  go. Book layouts: `assets/shared/props/books/spines.png` + `spines.json` (12 strips x ~4 m, ~1700
  books, made by `make_spines.py`; per-shelf random window + mirroring, so no visible repeats).
  The back panel shader bakes occlusion under each board and beside each side (the bays read as
  recesses under flat light). `cheap_materials` (default on) redraws the carcass's StandardMaterials
  with `books/carcass.gdshader` (one box-projected albedo fetch, grain along each board): world
  triplanar textured materials cost ~4 ms full-screen on the UHD 630. Draw calls (115 vs 400) made
  no measurable difference; per-pixel material cost did. Cost: the 75 m two-level double-sided
  aisle view adds ~4.5 ms at medium (empty hall 35.9 ms -> 40.4 ms; noisy +-1-2 ms on the iGPU).
- **Loose books** (`core/kit/book_prop.gd`, `BookProp`, a MeshInstance3D): `pose` closed / open /
  face_down, `seed` or `book` picks a spine from the same atlas (cover = cloth detail tinted with that
  book's colour), `size` overrides (x cover width, y thickness, z height). Origin = centre of the
  footprint on the table; the head points -Z (reader at +Z). Ready scenes in `assets/shared/props/`:
  `book_closed.tscn`, `book_open.tscn` (maths spread `books/page_spread.png`, or set `pages_texture`),
  `book_face_down.tscn`, `book_stack.tscn` (4 books). ~100-250 triangles, 3-4 draw calls each.
- **Gotchas:** regenerate the atlas with `python3 assets/shared/props/books/make_spines.py` (it also
  rewrites `spines.png.import`: Godot sometimes marks the re-generated 4096^2 atlas `valid=false`,
  and a fresh .import fixes it on the next `wander check`). Shelves tighter than ~0.21 m clear fall
  back to the shortest strip and drop too-tall books. Library textures from `wander asset get` are
  imported without mipmaps, so they sparkle at distance; the birch materials use their own copies
  with mipmapped .import files.


## Library furniture set: reading table, side chair, armchair (2026-12-06; testbed `places/furniture-test/`)

- **Scenes** (each a `StaticBody3D` root + one `MeshInstance3D` + one `BoxShape3D` = the mesh bounds; instance and place):
  `assets/shared/props/reading_table.tscn` (1.90 × 0.88 m, top at 0.75, long axis X, origin = floor under the centre),
  `reading_chair.tscn` (0.48 × 0.54 m, 0.91 tall, seat 0.45), `reading_armchair.tscn` (0.80 × 0.81 m, 0.91 tall, cushion
  top about 0.44, arms 0.625). Chairs: origin = floor under the seat centre, the sitter faces **−Z** (back at +Z), so a
  chair at a table's +Z side uses rotation 0, at its −Z side 180. `*_walnut.tscn` = the same meshes in dark walnut.
- Style: Arts-and-Crafts / Mission, chunky on purpose (the user found earlier furniture spindly). Table: 46 mm top with
  a chamfer and a stepped lip, 85 mm legs on foot pads, aprons, H-stretcher with through-tenons. Chair: 44 mm legs,
  slatted back raked 11°, domed leather drop-in seat. Armchair (Morris type): 65 mm legs, 125 mm flat arms, slatted sides,
  back raked 16°, rounded leather seat and back cushions.
- **Built, not downloaded.** Poly Haven had no fitting library table or chair (`WoodenTable_01` is 0.55 m high, the
  chairs are gothic, painted or mid-century). `assets/shared/props/generators/gen_furniture.py` writes one OBJ per prop
  (`assets/shared/props/furniture/*.obj`) from chamfered boxes (edges catch a highlight) and rounded smooth-normal
  cushions, with **UVs in metres and u along each part's grain**, so grain runs along every leg, rail and arm whatever
  its direction. Triplanar can't do this: a horizontal board along Z gets cross grain on top. Edit dimensions there
  and re-run it, never the OBJ. Surfaces are material slots (`oak`, `leather`), set as overrides in the `.tscn`.
- Materials (`assets/shared/materials/`, UV-mapped, not triplanar): `furniture_oak` (the library's honeyed oak, Poly Haven
  oak_veneer_01, CC0, image turned so the grain runs along U, light clearcoat), `furniture_walnut` (walnut_veneer_02,
  CC0, darkened), `furniture_leather` (ambientCG Leather007, CC0, shifted toward oxblood, uv 4 = a 0.25 m tile; at
  1.6 its crackle read as mud). Any UV-mapped material with grain along U can stand in for the oak.
- Use them with `generate_lods` on (the importer's default). The armchair is about 5k triangles, mostly cushion.


## Props pack for quick levels (2026-12-07)
Every builder complaint in the q2-* reviews was a part the kit lacked (box cars, cone trees, CSG coats and
dust sheets). These are finished parts; `./wander catalog --kind props` lists each with its summary.
Conventions: origin at base centre, metric, **front faces -Z** (rotate 180 to face a north wall);
wall pieces (photos, clock, coat rails) have their back on the wall plane. Poly Haven models face +Z
natively, so every wrapper here turns them. Showrooms: `places/showroom-home/`, `places/showroom-street/`.
- **Home** (`assets/shared/props/home/`): dust-sheeted armchair/sofa/table/chest and `blanket_on_chair`
  (numpy cloth sim, `generators/gen_cloth.py`), `coat_rail_a/b/c`, photos (`photo_oval_wall`,
  `photo_standing`, `painting_landscape`), `wall_clock`, `mantel_clock`, `tv_old_on_table`,
  `boots_pair(_muddy)`, `moving_box`, `moving_box_open`, `moving_boxes_stack`, `table_setting_one`,
  `tea_set`, `books_and_mug`, `letter_stack`, `letters_loose` (`generators/gen_home.py`; envelope art in
  `home/art/envelopes.png` from `wander concept --art`).
- **Standalone furniture** (`assets/shared/props/furniture/`): beds, nightstand, dressers, wardrobes,
  reception counter, coin washer, fridge, stove, kitchen table set, sofa, CRT on stand, ice machine, all
  copied out of the modules by `generators/extract_module_prop.py` (a `PROPS` table: module, nodes, yaw,
  anchor, hide). Re-run it after a module's furniture changes: `python3 -I …/extract_module_prop.py [names]`.
- **Curios** (`assets/shared/props/curio/`, `generators/gen_curio.py`): orrery, armillary sphere,
  sextant, dial box (one emissive lamp, no light), rotary phone (black, cream), Poly Haven lantern lit/unlit.
- **Street at night** (`assets/shared/prefabs/outdoor/`): `car_sedan`, `car_pickup` (`generators/gen_car.py`:
  lofted bodies; copy `sedan()` and change the `Body(...)` numbers for a new car), `car_covered`,
  `street_light_cobra` (the only prop with a real light: one shadowed sodium SpotLight3D, range 18),
  `street_lamp_victorian` (one unshadowed OmniLight3D), `utility_pole` (its `Span` child runs 30 m to +X
  and lands on the next pole placed 30 m along +X; hide `Span` on the last pole; `utility_wire_span` for
  the first gap), `lot_bay`, `lot_bays_4` (lines + wheel stops), `road_verge` (4 m kerb + grass, road on -Z),
  `puddle_a/b/c`, `payphone_post`, `fire_hydrant`, `fence_chainlink_6m`, `tree_conifer_a/b/c`,
  `lot_edge_conifers`, `horizon_glow` (`generators/gen_street.py`, with `meshkit.py` for lathes/tubes/lofts).
- **Night tree line:** the core `Treeline` is black-on-black at night (checked in showroom-street,
  `ShotTreeline`). Use `lot_edge_conifers` 15-30 m out **plus** `horizon_glow` behind it: an unfogged warm
  light-pollution gradient card that the jagged conifer silhouettes read against.
- **Puddles that don't mirror black:** there is no SSR at any quality, so a glossy puddle reflects only
  the black night sky. `prefabs/outdoor/materials/puddle.gdshader` fakes the sky reflection (Fresnel x a
  horizon/zenith gradient as emission) and keeps real specular for lamp highlights. For day scenes, copy
  `puddle_water.tres` and set `sky_low` pale grey.


## Module furniture that doesn't read as boxes (2026-12-07 module polish)
Reviewers marked every quick level down for CSG-box furniture, bare walls, blown lamps and black night windows,
all inherited from the modules. What fixed them, for reuse:
- **`generators/gen_room_furniture.py`** writes OBJ + wrapper scenes into `assets/shared/props/furniture/`
  (meshes in `furniture/mesh/`): `bed_motel` (divan, padded vinyl headboard on the wall plane z=+1.035, a
  simulated bedspread pinned at the head so it can't slide off, a runner, soft pillows), `dresser_motel` (six
  proud drawer fronts, brass bar pulls), `wardrobe_motel` (frame-and-panel doors), `suitcase_stand`,
  `mirror_motel`, `lamp_base_jar` (Fixture lamp centre 0.30 m above it), `curtains_motel_drawn`,
  `curtains_home_living`, `curtains_home_bedroom` (analytic pleats: depth = (λ/π)·sqrt(fullness−1), two skins;
  `curtain_panel()` takes a tie-back `gather`), and `wall_switch` / `wall_outlet` / `wall_thermostat`.
  Edit the numbers there and re-run; materials are the module palettes, so meshes need no UVs. These three motel
  props are no longer in `extract_module_prop.py` (road_room instances them; extracting would self-instance).
- **Draped cloth on a bed**: pin the head row (`pins=lambda u, v: v > sd/2 - 0.03`) and keep `press=0`, or the
  overhang at the foot pulls the whole sheet off the mattress.
- **Night windows**: `materials/road_night_pane_rain.tres` (rain-streaked glass, blurred lot neon) and
  `home_night_pane_garden.tres` (moonlit garden) are unshaded photo panes for the `WindowPane` quad; DaylightWindow
  still swaps them for clear glass by day. `road_window_lit.tres` is drawn curtains lit from inside, for a room
  window seen from outside (the walkway).
- **Lamps without a white blob**: Fixture `lamp` at energy 1.2–1.4, `source_glow` ~0.4–0.5, the shade ≥ 0.3 m
  from the wall and its centre ~0.25 m above the surface; no metal right under the omni (a brass neck 4 cm below
  it glowed white).
- **Curtains over a framed window** sit ≥ 5 cm off the wall (the frame/sill pokes through pleats otherwise).

## CC0 household, workshop and laboratory models (2027-01-01, Armillary)

- About 90 Poly Haven models were added to `assets/library/models/`: kitchen brass and pots, lamps, tools, chemistry and
  microscopes, clocks, a chess set, seating, plants, fruit. **`places/armillary/props/CC0.md` lists them with measured
  size, which are sets of variants, and what is wrong with each**, so check it before searching or downloading.
- Personal props built for that place (gramophone, telescope, wash stand, shirts on a rail, jigsaw, wall clocks that
  run, lemon tree) are in `places/armillary/props/personal/`; its README has sizes and origins.
- Brass, glass and mirrors look black or flat without a `ReflectionProbe`. In a closed room use `interior = true`,
  `box_projection = true` and `ambient_mode = 0`.

## Instrument fittings: fake floor port, many dials, a dogged door (2027-01-01; bench `places/arm-props-fittings/`)

- **A hole in the floor without cutting the floor.** `places/armillary/props/fittings/floor_glass.tscn` is a flat disc
  whose shader follows the view ray down a cylinder: wall rings first, then moving cloud far below. It shifts
  correctly as the player walks round it. A lamp directly above still mirrors in the glass.
- **Forty moving needles in one draw.** `forty_dials.tscn` keeps every needle in one mesh, stores each needle's pivot in
  the vertex data, and turns it in the vertex shader. No script runs per dial.
- **A door that unlocks before it opens.** `weather_door.gd` turns the handwheel, draws the dogs, then swings the leaf.
- **Hung coats:** cloth folds need a low `normal_scale` (about 0.2). At 0.7 oilskin looks like hammered leather.
- **Pieces against a wall:** if the origin is the footprint centre, say how far out it stands. The sink's taps
  vanished inside the wall until that was written down.

## Large furniture: local wear, ring bookcases, strip lamps (2027-01-01; bench `places/arm-props-furniture/`)

Sofa, wing chair, desks, bookcases, dresser, frames and easels: `places/armillary/props/furniture/README.md`.

- **Wear where hands go, without a texture per piece.** Godot's OBJ importer reads vertex colours (`v x y z r g b`).
  `furniture/materials/leather_worn.gdshader` and `wood_worn.gdshader` blend to a pale, smoother surface where red is
  below 1. `fkit.py`'s `m.wear(centre, radii, strength)` paints it. A plain box has no vertices to paint, so give it a
  finely cut front edge (`nosing()`).
- **Straight bookcases on a curved wall.** Build one case per wall facet and turn its sides by half the facet angle;
  neighbours then meet without a wedge-shaped gap. A narrow pilaster covers the rib.
- **A bulb inside a slim shade.** `Fixture(kind=bulb)` has a full-size globe that pokes through a strip lamp. Scale the
  node to 0.2 and put the real light in a `SpotLight3D` child.
- **Stands share the origin of what they carry.** An easel then needs the board's own position and yaw, nothing measured.
