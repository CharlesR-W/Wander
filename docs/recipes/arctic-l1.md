## Arctic Station: L-1 wing (`places/arctic-station/wings/l1.tscn`, dev place `places/as-l1`, 2026-12-06)
- The wing is written by `places/as-l1/l1_scene.py`, which also writes the `l1_` materials and `l1_skylight.gd`. Edit the
  generator and re-run `python3 places/as-l1/l1_scene.py`. Hand edits to the `.tscn` are overwritten.
- **Daylight down a light well:** use `places/arctic-station/props/l1_skylight.gd` on a Node3D whose Light3D children
  are authored for the default storm (`blizzard`). The script scales them per `Weather` state (it listens to
  `state_changed`) and dims by up to `gust_depth` (0.25) with the storm's gusts. It samples the Weather's gust every
  0.25 s, or drifts at random if there is none. Its optional `glass` (a glass_clear-style ShaderMaterial) follows
  the light, tint and reflection colours alike, so the lantern goes dark at night inside and out. Write `sky_reflect`,
  `ground_reflect` and `edge_tint` into the material explicitly: a parameter left at the shader default reads back as
  null, and the script can't dim it.
  - Put the shadowed SpotLight far above the glazing (here 22 m over the lantern, `spot_angle` 4.6°,
    `spot_attenuation` 0.15, energy 6.5, `shadow_blur` 4 for a soft storm pool). If it sits just above the roof, the ridge and rafters 0.2 m below it shade
    the whole cone and the floor gets no pool. From far up they print thin glazing-bar shadows instead.
  - Glass made from CSG casts shadows unless its combiner has `cast_shadow = 0`.
- **Lantern glass:** `l1_lantern_glass.tres` is a milky grey copy of `glass_clear` (tint 0.64/0.67/0.71, base_alpha
  0.3). It reads as storm light from below and doesn't glow from outside.
- **One wall, two finishes:** with the `skip_walls` owner rule, the owner's material shows on both faces. Add a 2–3 cm
  CSG "lining" box with the other room's material on its side of the wall, with holes for the openings. Here the lounge
  S wall, bedroom N/W walls, bath N/W walls and pantry W wall (which also coincides with the tunnel's E wall) are lined.
- The 0.8 m door gotcha noted above (arrival wing) applies to interior doors too: both L-1 bath doors are 0.9 m.
- **Mirrors without SSR:** at medium the Indoors probe reflects almost nothing, and a glossy dark mirror shows a white
  highlight from every light. `l1_mirror.tres` is a soft blue-grey pane (roughness 0.15) with `specular_mode = 2`.
- Unshadowed `Fixture(panel)` lightboxes behind window openings fake windows underground (bedroom, gym). Leave
  shadows off: a shadowed panel grazing the wall makes PCF speckle.
  - **Pale pane, same light:** the kit panel's albedo is its near-white `color`, so lowering `source_glow` doesn't
    grey it, and its fill light 0.3 m out puts a glint on it. Cover it with an *unshaded* CSG sheet
    (`l1_diffuser.tres`, albedo 0.6/0.63/0.67) just in front of the panel box. The panel box is 2 cm deep, on the
    fixture's local −Y, so the sheet goes 2.5–3 cm from the fixture origin. The unshadowed light passes through, so
    the pale reflection on the floor stays.
- **Underground layer:** `places/arctic-station/props/l1_underground.gd` is a copy of `wings/obs_underground.gd` whose
  `below_y` is in the parent's (the wing's) frame. The same value (5.95) then works in the dev place and in the
  assembled station.
- **Concealed rooms with portals:** the whole wing has `sky_visible = false`, except the well itself. The lounge has a
  portal over the well's mouth, and the shaft top one over T5. In the lounge and bedroom, `storm_cast` 0.45–0.6,
  `exposure` 1.1–1.15 and `saturation` 0.85–0.9 carry the pale storm light the user liked. The lounge also needs
  `base_ambient_energy` ~0.16, or the clay walls go dark brown.
- Materials: `l1_paint_clay/sage/well` (tinted PaintedPlaster017), `l1_oak` (Wood090A), `l1_lino` (flat blue-grey
  plus linoleum normal), `l1_rubber` (matte gym floor), `l1_tile_wall/floor`, `l1_felt` and other Fabric034 tints,
  `l1_rug_navy/oat`, and `l1_tin` (vertex-coloured, for MultiMesh pantry tins and packets).
- **Perf with a `Weather` in the dev place** (before the storm rework): as-l1 measured 53–90 ms median on Intel at
  medium with `Weather` (clear) and 16–30 ms with it removed.
- **Lamp pools in the daytime storm** (third pass): with the lounge's `daylight` 0.2 and ambient 0.11, warm lamps
  (1.0/0.82/0.62) at energy 1.1–1.5 still make their own pools beside the well's storm-light pool. Set the skylight's
  `night_storm` energy to 0 (`l1_skylight.gd` `states`), so at night only the lamps light the room.
- **Lightbox mullions without streaks:** make the glazing bars in front of a lightbox *unshaded* (`l1_mullion.tres`,
  0.4/0.41/0.43). Shaded thin bars catch a bright streak from the panel's fill light.
- **Sturdy furniture, one wood:** the shared `reading_table`, `reading_chair` and `reading_armchair` set the
  furniture timber. `l1_oak_furn.tres` (their `furniture_oak` textures, clearcoat, normal 0.22) is used for the
  L-1 builds (bed, wardrobe, bookcase, coffee table) so they match. Paint copies need `metallic_specular` ~0.2 and
  normal ≤0.3, or plaster glitters under lamps.
- **A closed second route:** `door(..., locked_text=...)` in the generator sets `door.gd`'s `locked`. The L-1 shaft
  foot has a locked grey service door east, with an enamel sign (`art/l1_sign_service.png`) and its own caged lamp,
  as a later link toward the library and tower.
- **Sprayed stencil on concrete:** build an alpha mask from a `--art` image with
  `magick in.png -colorspace gray -level 24%,58% -negate mask.png` and composite it onto a flat dark colour
  (`art/l1_stencil_level_paint.png`). Put it on a quad with `transparency = 2` (alpha scissor 0.45). Use percent
  levels, because plain numbers are in the 16-bit quantum range.
- **Stair shafts:** caged `sconce` fixtures aim their spot down, so tall concrete walls stay black. Add one or two
  unshadowed warm omnis (energy ~0.55, range 4.5, `light_specular = 0`) per flight for the bounce.
- **A lightbox that looks onto the storm:** a `--art` whiteout image (`art/l1_window_storm.png`: frost at the edges,
  a drift along the bottom) on an unshaded `QuadMesh` pane in front of the panel (`l1_window_storm.tres`; `_wide`
  crops it for the gym). Use a quad, not a CSG box, so the UVs run 0..1. Crop with `uv1_scale`/`uv1_offset`.
  List the pane materials in `l1_skylight.gd`'s `panes`, and they dim with the weather to `pane_floor` (0.4) at night.
- **Contact shadow under a model:** a `Decal` (`size` = footprint + 10 cm, 0.3 tall, fades 0.3) with
  `art/l1_contact_shadow.png` (a blurred black rounded rectangle, alpha ≤ 0.75). Sink the model 1–2 cm into a rug.
- **Sound** (SOUND_PLAN §4 L-1): the spine and the L-2 stair use `arctic_plant_thrum` (−22/−23); the bedroom and
  lounge use `arctic_room_quiet` (−22); the spine and pantry floors use the `linoleum` footstep.
- **`skip_walls` z-fight:** the skipping room's ceiling slab still runs to the far face of the shared wall, so its end face
  z-fights with the neighbour's wall there (a grey patch above the L-1 T6 door). Cover it with a 1.5 cm lining box.
- **A skylight at night that isn't a hole:** `l1_skylight.gd` keeps the glass at least `glass_floor` (0.12) bright.
  Light3D children with `metadata/night = true` run inverted (energy × (1 − daylight)): here a warm `NightGlow` omni
  in the lantern, as if the lamp-lit room were glowing up the well, so the frame reads from outside. Snow lying on the
  roof glass (`l1_glass_snow*.tres`, alpha-scissor quads, unshaded and two-sided, in `panes`) gives the night pane a
  texture from below.

