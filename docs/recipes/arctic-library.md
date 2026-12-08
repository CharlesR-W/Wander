## Arctic Station: library arms (`places/arctic-station/wings/library.tscn`, dev place `places/as-library`, 2026-12-06)
- **Generated, not hand-edited.** `python3 places/as-library/gen_library.py` writes both the wing and the dev place
  (52 lower ShelfRuns, 20 continuous gallery runs, MultiMesh posts/linings/soffits, lights, furniture, markers).
  Edit the generator, not the `.tscn`. The centre-zone numbers (shelf/gallery stop at ±12/±4, skipped posts,
  vault crossing) sit together in its `CENTRE ZONE` block for the CENTRE_V2 rework.
- **"Warm, not quite succeeding" palette:** `materials/lib_oak.tres` (oak_veneer_01 tinted (1, 0.8, 0.6), own
  mipmapped copy), `lib_lino.tres` (albedo-only warm lino, 2 m tiles, no normal map: cheaper and calmer at length),
  `lib_steel.tres` (plain untextured enamel: the brushed white_steel maps speckle on thin ribs at distance),
  `lib_snow.tres` (snow_drift copy, greyer, daylight 0.72). Oak column linings, oak gallery fascias and handrail caps
  hide the white frame at eye level; white steel and glass only show above.
- **Shelves that don't cast shadows:** ShelfRun has no `cast_shadow` option, so parent them under a Node3D with
  `wings/lib_no_shadows.gd` (sets SHADOW_CASTING_SETTING_OFF on every GeometryInstance3D, deferred). Saved ~15 ms
  of sun-shadow cost over 144 m of books.
- **Under-gallery shelf light:** one emissive soffit-strip MultiMesh plus one unshadowed SpotLight3D per run
  (energy 1.6, range 3.8, angle 62) instead of panel Fixtures (2 lights each).
- **Props:** `props/lib_table.tscn` (2.0×0.85 oak top, steel frame, collision), `lib_chair.tscn` (sitter faces −Z),
  `lib_whiteboard.tscn` (A-frame on castors, face `art/lib_whiteboard.png`, looks +Z). Desk-lamp glow: a `bulb`
  Fixture with `cord = 0.01` (0 warns "cannot be normalized") placed inside the desk_lamp_arm_01 head; a `lamp`
  Fixture draws its own floating shade.
- **Walker vs ladders:** `walk` will route down a gallery ladder and stick; give it waypoints via stairs/bridges.


## Arctic Station: library arms, second pass (`wings/library.tscn`, 2026-12-06: nave 6.8 m, crown 8.1)
  - *Bands of storm light*: in a storm there is no sun, so `snow_shadows` alone darkens nothing. The wing has 24
    `Indoors` boxes along its length with `daylight` from 0.16 (buried) to 0.48 (open). The values come from the
    real drift crest: `places/as-library/lib_dunes.gd` re-runs snow_bank.gd's noise headless, and `gen_library.py`
    turns that into the bands. `storm_cast` is fixed at 0.25, so only the ambient steps between bands, not the grade.
  - *Enclosing drift*: snow_height 3.6, peak 7.8, dune_len 42, seed 2, lee 0.82. Seen through the glass, the drift needs
    a darker `lib_snow` (daylight 0.42, deep_color 0.44/0.47/0.52), or it reads as the same white as the sky.
  - *`lib_glass.tres`*: a glass_clear copy with grey tint (0.56, 0.6, 0.63), base_alpha 0.16 and reflect 0.6. It
    turns a white vault into grey glass under a grey sky.
  - *`wings/lib_storm_light.gd`*: scales the unshaded snow `daylight` and the glass `tint`/`reflect_energy` by the
    Weather's current `indoor_light_energy`, so at night_storm the drifts and panes go dark instead of glowing.
    Reusable for any unshaded snow/glass: export both materials.
  - *Timber*: `lib_floor` (dark oiled oak_wood_planks, albedo only), `lib_fascia` (darkened rosewood for
    fascias, parapet panels, rails and posts), `lib_oak` / `lib_oak_dark` (two shelf tones, about 30% dark).
    The runner is a UV-mapped PlaneMesh with `art`-style worn texture `lib_runner_diff.jpg` (uv1_scale.x = length / 1.2).
  - *Props*: `props/lib_catalogue.tscn` (card catalogue: the drawer front is drawn with ImageMagick,
    `art/lib_catalogue_front.jpg`), `lib_trolley.tscn` (a 2-level steel ShelfRun on castors), `lib_ladder.tscn` (a
    leaning oak ladder; the root is an unrotated Node3D, because an instance's transform overrides the root's own).
  - *Narrow galleries (1.3 m, 0.95 clear)*: nothing may stand on them. A chair or floor lamp in a glazed gap cut the
    walk navmesh for the whole gallery, so the reading lamps hang from the eaves (bulb Fixture + enamel shade, deck + 2.0).


## Arctic Station: library arms, third pass (`wings/library.tscn`, 2026-12-06: warmer, snow hidden at eye level)

- **Palette** (all `places/arctic-station/materials/`): honeyed oak shelving (`lib_oak`, oak_veneer_01 re-graded, albedo
  near white), walnut joinery (`lib_fascia` = walnut_veneer_02 darkened, uv 1.0), claret carpet with a small ochre lattice
  (`lib_carpet`, recoloured Carpet012 pile, 1.2 m tile), warm dark boards (`lib_floor`). One warm timber for the cases and
  one dark one for every frame reads as furniture; mixing three or four mid-browns read as plywood.
- **Shelf joinery without touching ShelfRun:** walnut cornice (two stepped boxes), plinth face, end panels and a 45 mm
  pilaster over each bay divider, all instances of one unit `BoxMesh` in a single `MultiMesh` (scale in the basis; world
  triplanar materials don't care). `board_jitter` 0.15 for calmer bays. `gen_library.py: shelf_trims()`.
- **Hiding snow behind glass but leaving it there:** walnut raised-panel dado in every glazed gap (`lib_panel.tres`,
  one UV-mapped QuadMesh per panel, 1.4 × 0.96 m texture), a panelled frieze on the glass above the lower shelves, and
  curtains (`lib_curtain.tres`: QuadMesh with `subdivide_width` 24, pleats displaced in the vertex shader, pleat count
  per quad so narrow = gathered). Drawn / half-drawn / tied back at random; tied back where something stands in the gap.
  The snow then shows above the cases, in slits and at the vault. GlassVault's `sill_size.y` is the kerb's inward depth:
  set it to 0.03 or the white kerb shows in front of panels (and as white teeth under a pleated hem).
- **Glass floor strip over snow:** carpet box, then a walk-on strip (one invisible `BoxShape3D` collider, footstep
  "tile"), panes of `lib_floor_glass.tres` (obs_glass_floor copy, darker tint, base_alpha 0.24), boards across at column
  lines and under furnished gaps, timber liners down to −0.6, a snow bed at −0.55 and squashed `SphereMesh` drifts
  (`lib_snow_trough.tres` = shared snow dimmed blue-grey; full-white snow under a spot reads as a white plastic strip).
  The Indoors boxes start at −0.65 so the trough isn't fogged. Snowfields under such a floor need `holes`.
- Warmth: Indoors `storm_cast` 0.12, saturation 1.12, contrast 1.06, `base_ambient` (0.92, 0.7, 0.48) × 0.14; pendants
  (1, 0.88, 0.72), soffit spots (1, 0.8, 0.56) × 3.0, task lamps (1, 0.78, 0.52) × 2.0. In the daytime storm the nave
  reads amber against a grey vault.

## Arctic Station: library arms, fourth pass (`wings/library.tscn`, 2026-12-06; section in `docs/arctic-prep/LIBRARY_V4.md`)

- **Bookcases that carry the gallery:** ShelfRun fronts at the gallery's inner edge (|z| 2.12, just behind the
  fascia), full height to the edge-channel underside (3.2 under a 3.4 deck; `Walkway.beam_depth` 0.2), 9 shelves.
  Posts and knee brackets go; the nave becomes a 4.2 m canyon of books. Breaks ("pauses", 1.5 m, mid-bay so you look at
  a pane, not a column) let the snow through, framed by the glass mullions and a pair of tied-back curtains.
  Gallery gaps above sit over the same pauses. Plain `lib_oak_dark` backs, one MultiMesh, for the back aisle.
- **Back aisle behind cases in a GlassVault:** the vault's columns sit *inside* the glass line (inner face = glass −
  `column_size.y`), so a 0.96 m aisle pinches to 0.68 at each column. `walk` passes, but anything left in it closes it:
  give imported chairs a `StaticBody3D` box so the walker and player agree.
- Plain carpet that reads as wool, not grass: Carpet012 colour → grey, blur 0.6, `-level -60%,160%` (flatten the pile),
  multiply by the colour (`lib_carpet_diff.jpg`, moss green); a darker band at the case fronts (`lib_carpet_border.tres`).
- `lib_steel_warm.tres` (cream enamel) for furniture, stairs and walkways next to walnut; the vault frame keeps `lib_steel`.


## Arctic Station: library arms, fifth pass (`wings/library.tscn`, 2026-12-06; section in `docs/arctic-prep/LIBRARY_V4.md` § v5)

- **A walkable book aisle behind the nave:** double cases (two ShelfRuns back to back: 0.28 deep facing the nave, 0.22
  facing the aisle) under a 1.75 m gallery; low oak cases (1.25) on the glass in every other bay, walnut casings round
  the vault columns, open glass bays opposite the pauses. `gen_library.py: run_props()` places a ShelfRun by its front
  plane and facing; `case_trims()` dresses a double case. The aisle is 0.91 clear at its pinch (player needs 0.6).
- **Window seat that doesn't block a route:** widen that pause (2.1 m), put the armchair at one end facing out through
  the aisle to the glass (1.2 m clear beside it), and its floor lamp across the aisle against the glass.
- **Frost on panes:** `materials/lib_frost.tres` + `lib_frost.png` (ImageMagick: a gradient^2 haze × blurred noise blobs,
  lightened with a thresholded speckle; RGB pale blue-white, alpha from that), one QuadMesh per bay just inside the glass.
- **Snowbound vs warm:** the aisle gets one cold, dim spot per open bay (0.92, 0.94, 1.0) × 1.3 while the nave cases get
  warm spots; the snow pressed on the glass does the rest.


- **Glow blob (white/magenta) on glass seen from outside, Intel only** (library, 2026-12-06): many `Indoors` boxes in a
  row (the library had 24 bands, 24 ReflectionProbes) made the Intel GPU return corrupt (Inf/NaN) probe reflections at
  random, usually after a camera cut. The vault glass and the snow against it, both inside the boxes, reflected that
  as a blown blob that glow spread, seen from outside and from far down the hall inside. NVIDIA renders were clean, and
  bisecting by node group only moved the blob around. Fix: `reflections = false` on the Indoors boxes (the ambient
  override still works; at medium the probes added little). Check with `WANDER_GPU=intel` and at least two `--view`s,
  because the first view after load was often clean.

## Library, sixth pass: draw calls, outside snow, fog (2026-12-06)
- **Many short ShelfRuns cost draws, not length:** each run draws ~8 MultiMeshes whatever its length, and the
  library had 120 runs (the pauses cut the cases): ~1,500 draws. `wings/lib_shelf_merge.gd` on the parent merges their
  always-drawn MultiMeshes into one per kind and material per `segment` (back shader keyed by its params; near books
  left as built). Picture unchanged. The library's nave views went from 2,044 to 914 draws assembled (plus the cuts below).
- **Distance-cull instanced props:** `wings/lib_far_cull.gd` sets `visibility_range_end` by name prefix on everything
  inside a prop instance (books 14 m, chairs 20, tables 28) and turns small clutter's shadows off. Merge repeated small
  meshes you own (lamp shades, cords) into one MultiMesh each.
- **Counting draws without `perf`:** a headless `SceneTree` script that instances a wing and sums mesh surfaces per
  node group (and a frustum + visibility-range test per view) finds who owns the draws in seconds, without blocking the lanes.
- **Snow against glass, seen from both sides:** keep the GlassVault's own bank as a low pressed layer (`lib_snow`,
  `snow_height` 3.0, `snow_spread` 0.3, no dunes) for the view from inside, and cover it outside with overlapping
  `SnowDrift` banks (34 m, ≥14 m overlap, height from the dune profile, caps 0.12 m out from the glass). The drifts go
  on visual layer 2 and the hall's lights drop layer 2 (`wings/lib_light_mask.gd`), or reading lamps light their
  caps through the glass and the windows turn white at night.
- **Indoors boxes must stay inside the glass:** the -4 density fog volume doesn't only clear its box. It cancels the
  fog along any view ray that enters it, so a box reaching past the glass left the vault frames crisp in the storm from
  outside. Keep boxes 0.15 m inside glass and end walls.


- **Light budget in a long hall** (library v7, 2026-12-07; `LIB_BUDGET=0` regenerates the old lights for A/B): the
  library's lights cost 12–15 ms per nave view on the Intel GPU; now 6–9 ms (opaque pass −4.5 to −5.8 ms). What
  paid, by measured cost: (1) the dome Fixtures' 0.6×range fill omnis switched off (`lib_light_mask.gd` `no_fill`),
  with a short unshadowed up-spot child (`power_children`) for the vault ribs instead: 85°, range 4.2, specular 0.8;
  (2) `distance_fade` on everything decorative, set by role: furniture lamps 15+5 m, back-aisle spots 12+4,
  soffits 26+8, up-spots 26+8, pendant pools 55+20 (`far`, for lights the kit makes internally); far pools in
  haze don't read but every one still costs pixels in the vanishing-point tiles; (3) tighter ranges and cones with
  energy raised to keep the near pool: desk bulbs 5→3.8 m (×1.15), floor and gallery lamps 4.5→3.6 (×1.1),
  pendants 10→8.5 (×1.46), soffits 70°→55°, aisle 70°→50°. A wide hemisphere up-light with no fade cost more than
  the fill it replaced in views up the vault. Storm shots barely change; check night, where lost fills show first.

