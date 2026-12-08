## Arctic Station: commons wing (`places/arctic-station/wings/commons.tscn`, 2026-12-06)
- The station's shared room (14 × 10 × 3.2) and the laundry, at master origin; dev place `places/as-commons/`
  (Weather, Snowfield, GlassVault stand-in per §2.3, boot-room and shaft stand-ins). Materials `cm_*` in
  `places/arctic-station/materials/`; reusable dining chair `places/arctic-station/props/cm_dining_chair.tscn`
  (CSG, origin under the seat, sitter faces +Z, one collision box).
- **Domestic room inside the polar look:** turn the `Indoors` probe off (`reflections = false`; the probe baked a
  blue cast into every glossy surface) AND add an `EnvZone` over the room with
  `{"reflected_light_source": 1}` only (round 3 dropped the fog override: the brief bans zones that only undo
  milkiness). Without the zone, every surface reflects the bright blizzard sky and the room washes out to mint
  and salmon; with it, the room looks the same in every weather. Keep `base_ambient_energy` ~0.12 so fixtures make pools.
- **Curtains:** `CSGPolygon3D` with a sine-wave strip polygon (0.42 m gathered width, 3 cm amplitude,
  1.2 cm thick), `rotation_degrees = (90, 0, 0)` so the depth extrudes upward (`depth` = drop). Linen
  `cm_curtain.tres` (cull off, a little backlight). See `WindowSW/Curtain*` in the wing.
- **Pendant over a table:** use a `Fixture(kind=dome)` (a downward spot plus a soft unshadowed fill) at the
  bottom of your own shade mesh, with `shadows = true`, and set the shade's `cast_shadow = 0`. An omni `lamp`
  with shadows paints the beams' and the shade's shadows onto the ceiling as dithered blobs at night, and its
  own white shade mesh pokes out of a smaller shade. For lamps inside a model's shade (desk, table, wall
  lamps), use `kind=bulb`, `cord = 0.01`, low `source_glow`.
- **Room next to a room with `skip_walls`:** the kit's ceiling (and floor) slab spans the skipped wall, so
  its end face lies flush with the neighbour's inner wall face and z-fights there (a white stripe above the
  doorway, easily mistaken for a light leak). Set `has_ceiling = false` on the room that skips the wall
  and add its own slab that stops 2 mm short (see `LaundryCeiling` in the commons wing).
- **Glitter on steel under close lights** came from the Metal011 roughness map (and a gloss-0.3 enamel):
  `cm_steel.tres` uses a constant roughness 0.55 instead. Plaster normal maps on a ceiling read as a dotted
  moiré at night; `cm_ceiling.tres` is flat paint.
- **Pale oak floor:** `cm_oak_floor.tres` is ambientCG Wood090A (strips east-west), slightly cooled. It is
  much less orange than Poly Haven `oak_wood_planks`.
- An under-cabinet `Fixture(panel)` close to glossy tiles glitters badly after FSR; I left it out.
- **Storm glass that goes dark at night:** `fr_glass.gdshader` draws the quad's FRONT face as the outside, so
  the pane quad must face OUT of the room (`rotation_degrees = (0, 180, 0)` on a south pane whose kit default
  faces in); facing in, it shows a flat grey-blue slab at night. Give every pane `instance_shader_parameters/
  pane_size`, and add a `Node` with `wings/lib_storm_light.gd` and `glass_material` = your glass so tint and
  reflection scale with the Weather's indoor light (`cm_glass.tres`, `StormGlass` in the commons).
  Seen from outside, fr_glass's front face is a fixed pale grey: in `cm_glass` set `outside_alpha` 0.28 and let
  `wings/cm_storm_glass.gd` darken `outside_color` with the weather, so at night the panes are dark glass with the
  lit room behind. Don't drive the shader's `light` with `fr_storm_light.gd` in the assembled place: there it
  left a black patch over part of the commons at night (cause not found).
- **Sturdy furniture with a wing's own wood:** `props/cm_table.tscn`, `cm_chair.tscn`, `cm_armchair.tscn` reuse
  the shared `reading_*` OBJ meshes with `cm_furniture_wood` (pale birch, surface 0) and `cm_upholstery`
  (surface 1); collision boxes copied from the shared scenes. Scale the table for coffee or low tables
  (`(0.55, 0.58, 0.68)`); the top scales with y, so put items at 0.75 × y_scale.
- **Prop bases washed white in the daytime storm:** the `Indoors` box stopped at the floor, so the lower few
  cm of props fell outside it and took the storm light. Start the box 0.3 m below the floor
  (`position.y = -0.3`, `size.y` + 0.6).
- **Lamp pools in both weathers:** `daylight` 0.12, `base_ambient_energy` 0.08, a shadowed `dome` pendant at 3.0
  as the main light, a floor `lamp` at only 1.3 (range 4: an unshadowed omni at 2.0 lit every wall evenly),
  worktop downlights 0.24 and hall domes 0.2. Pools read in `storm` and the room falls into shade between them at
  `night_storm`.
- **White plates on a shelf read as holes** at night. Give them a dark rim (a slightly larger `cm_enamel_rim`
  disc behind a white well) and paint the rack back dark (`cm_dresser_back`); see `Dresser/DPlate*` in the commons.

