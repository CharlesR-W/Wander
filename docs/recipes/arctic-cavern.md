## Arctic Station: cavern wing (`places/arctic-station/wings/cavern.tscn`, dev place `places/as-cavern`, 2026-12-06)
- **IceCave and `Indoors`: make the probe box bigger than the shell.** The shell's recesses push past ±size/2 and the
  crown past `size.y`, and any pixel outside an Indoors box falls back to the sky's ambient: in a storm that lit
  random wall and ceiling patches bright white (it looked like the ice was evenly lit). The cavern uses an
  Indoors at y −3 with size (52, 22, 44) for a (44, 14, 36) cave.
- **A dark cavern:** Indoors `base_ambient_energy` 0.04 (grey-blue), EnvZone depth fog `fog_mode` 0 with a near-black
  `fog_light_color`, and floods aimed *along* walls from close to them (grazing) rather than at them: grazing light
  shows the scallops as white frost with blue in the hollows; head-on light makes a flat stage-spot oval. Floodlight
  `light_range` 12–18 and `spot_angle` 36–48 instead of 30 m / 70°, or five floods light the whole cave.
- **Ice material copy** `places/arctic-station/materials/cv_ice_wall.tres`: `fine_amount` 0 (the fine crack network
  read as water caustics up close), `crack_amount` 0.12 / `crack_scale` 0.04, `lens_amount` 0.06, deeper
  `body_deep`, `core_glow` 0, `vertex_core` 0.6 (the stock terrace front-lit by a flood went saturated blue).
  `cv_ice_floor.tres` drops `fine_amount` too (it drew a tiled web over the dark floor). Pass `material` to the
  formation presets so they match.
- **Airlock end walls flush with an ice wall:** don't use a `Room` for the chamber. Its floor, ceiling and n/s walls
  span the full outer box, so their end faces lie exactly in the ice wall plane and z-fight. Build the chamber
  from CSG and stop everything 1 cm short of the plane. The airlock door's drive hood (0.31 deep, 2.89 long)
  pokes 5 cm out of a 0.2 m wall into the cave as a stray bar; a 7 cm steel cover box on the ice face over it
  reads as a drive housing (`HoodCovers`).
- **`CSGPolygon3D` sloped soffit rendered unlit whichever way it was wound.** Sloped stair soffits are three
  rotated `CSGBox3D` slabs (rotation z = atan(rise/run)) plus flat boxes over the landings.
- **Reverb:** the project has no reverb bus. `wings/cav_reverb.gd` on an Area3D adds one `AudioEffectReverb` bus at
  runtime (once) and routes the area's 3D sounds to it (footsteps are 3D, so they echo in the cavern).
- **Buried wing on layer 20:** `wings/cav_underground.gd` (child of the wing root) moves every mesh of the wing to
  layer 20, the one the Weather sun skips; the IceCave and formations take `visual_layers = 524288` directly.
  The ice kit's "layer 3" advice only works if the place also takes layer 3 out of `sun_cull_mask`; layer 20
  needs nothing.


## Arctic Station: cavern v2 (`wings/cavern.tscn`, 2026-12-06; layout in `docs/arctic-prep/CAVERN_V2.md`, v1 in `wings/_old/cavern_v1.tscn`)
- Built on `IceCavern` (chambers, passages, pillars, shelf, fissure, portals). **Narrow passages:** keep `w` ≥ 3.8 m with
  `floor_relief: 0`. At w 2.8–3.2 the 1 m berm fillets meet in the middle, the navmesh routes over the berm, and `walk` sticks.
  Start a passage at its chamber's floor height (the slot's first point is level with the vestibule), or the smooth union
  leaves a 0.3–0.4 m dip and lip. Ice lips (shelf solids) blend across gaps narrower than about 2 × `blend`: leave ±2.8 m at a bridge.
- **Area3D zones overlapping an airlock door broke `walk`** (the walker's interact ray stops on them). Give
  EnvZone/AmbientZone/ColdZone/reverb areas `collision_layer = 0`, and end them short of the door plane.
- **Cutting a room out of cave-wide zones:** several CollisionShape3D boxes around the hole (EnvZone `_contains` checks every
  shape). Leave the EnvZone's depth fog *continuous* through a glazed room, or the view out loses its depth when you step in.
- **Elevated room on steel (`House` in the scene):** Room kit with `skip_walls = "e"` + white steel posts + a tinted pane
  (`materials/cv_glass.tres`, alpha 0.3, lit), dark timber cladding/soffit (`lc_dark_timber`), slatted birch ceiling as one
  `MultiMesh` (`buffer` = 12 floats per instance: basis rows + origin), birch cove `Fixture(panel)` along the back wall.
  Approach: two in-line `SteelStairs` (birch_tread) with `Walkway` landings. A hinged door in a north (−Z) wall: leaf along
  −X from the hinge, `open_angle = 95` swings it inward (+Z).
- `materials/cv_birch.tres` = shared birch_ply at a 1 m tile (0.5 m reads as woven grass at room scale). The white
  `wall_clock` face reads as a lamp in a warm dim room; leave it out or light the wall evenly.
- **IceCavern shelf segments are separate round-capped slabs.** Where a flat segment meets a sloped one, the flat one's
  cap (radius w/2) overhangs the slope and leaves a lip up to slope × w/2 high, which `walk` can't climb. Make a ramp
  one straight segment and let its end cap be the landing; start stairs on that cap. A shelf's edge can also curl up
  ~0.3 m: a `clear` box with its bottom 0.05 below the top shaves it at a stair head.
- **Switchback stair tower** (pass 3): three `SteelStairs` of 4 m rise, alternating rotation 90/−90 in two rows 1.8 m
  apart, `Walkway` landings spanning both rows (`rail_start = false` on the stair side); the top landing's legs stand
  on the landing below (`leg_skip` for the rest) and plain CSG columns carry its far side.
- **Making a fine room read as fine** (pass 4): birch lining at a 1.67 m tile with `normal_scale` 0.18 (`cv_birch`; at 1 m
  or full normal it read as burlap), sheet joints as one `MultiMesh` of unit boxes in `fr_dark_gap` standing 16 mm proud
  (4–9 mm z-fought into dashes), an oak skirting via Room `trim_material`, a limed-oak floor (`cv_oak_floor`, a paler copy
  of `lc_oak_floor`), 70 mm ceiling slats at 150 mm pitch (45/90 read as corrugated sheet), oak mullion fins inside the
  glass, a built-in seat with an oak top and panelled front, and the shared reading table, chair and armchair.
- Tall catwalk legs (16 m) read as spindly; a braced frame of 250 mm CSG columns with ties and X-braces in one plane,
  plus struts back to the wall, reads as structure (`gen_cave.py: steel()` builds a brace between two points).
- **IceCavern `exclude` around a built room:** take the box at least 0.3 m above the roof. Ice triangles that cross the
  box's top edge hang into the ceiling void and show as a thin blue line through ceiling slats.
- `Fixture(bulb)` with `cord = 0` makes a zero-height cord mesh and a "Vector3 cannot be normalized" warning; use 0.02.
  `arctic_winter_jacket.gltf`'s geometry sits far from its origin and read as a standing figure on a shelf; it was removed.
- **Built things in the ice need their own light.** The ice shader glows by itself; concrete or timber beside it renders
  near-black under the same uplights, and a far floor flood lit flat-on turns it into a tan billboard. What worked (pass 6
  room wall): two small floods bracketed 0.9 m off the wall's foot grazing up it, one dim unshadowed ice-blue omni in
  front as fake bounce, and ice solids (IceCavern shelves) over its roof, ends and foot so it is half swallowed.
  Horizontal lift joints on a big lit slab read as a wooden crate from 20 m.


## Arctic Station: cavern v3, one bright chamber (2026-12-10)

The user's notes: the extra rooms didn't build to anything; the cavern should be bright and
snow-coloured "as if it'd be bright inside by default, the human lights just there for fun"; the
house should be seen from the entrance with a longer walk to it, round a cascade of icicles.

- **One chamber.** The vestibule, the pillar hall, the slot and the squeeze became one nave
  (`center (-33, -3.5, 0)`, `size (80, 17.5, 42)`) that opens through a neck at x ≈ -66 onto the old
  great hall. From the balcony (CavShotReveal) the house sits framed in the neck 150 m away. The
  route still goes the long way: P2 → C4 → north shelf → terrace → basin → bridge → switchback.
- **Bright without many lights.** `InCave` `base_ambient (0.78, 0.85, 0.93)` at 0.45, pale fog
  (`fog_light_color (0.5, 0.58, 0.66)`, density 0.0035), and one shadowless `DirectionalLight3D`
  (`IceGlow`, energy 0.9, steep) with `light_cull_mask = 524288`. The ice is on render layer 20, so
  this light shapes only the ice (light carried through it) and never the rooms or the outdoors.
  This replaced 20-odd floods and uplights; the lamps that are left are small, warm (1, 0.76, 0.5)
  and decorative.
- **Find a cliff edge without rendering.** `IceCavern.air_at(p)` evaluates the field directly. A
  headless script (`godot --headless --path . --script probe.gd`) that copies the Ice node's
  exports onto a fresh `ice_cavern.gd`, calls `_setup_noise()` and walks x until the floor drops
  gives the lip line in seconds. The nave lip railings (`LipRailS`, `LipRailN`) were placed this way.
- **The cascade.** Three thin pillars (`flare` 1.5, not 3: high flare merges neighbours into one
  wall), two ice ledges (blobs at y 4 and -8) and `assets/shared/props/ice/icicle_fringe.gd`
  curtains hanging from the crown and both ledges on both faces, plus spikes at the foot. A
  daylight crack (`CrackSky` unshaded strip + `CrackLight` spot) sits above it. Long thin icicles
  (`thickness` 0.035, lengths up to 9 m, `spread` ≥ 1) read as a frozen fall; short ones in a
  tight row read as a fence.
- **The house.** Clear glass (`cv_glass` alpha 0.08); the bookcase moved off the window. A marble
  hearth and surround on a plain chimney breast, the opening covered with a galvanised sheet and
  the bar heater standing on the slab; oak panelling done for three bays of the west wall, then
  bare grounds and two spare panels leaning. Nothing explains it.
- **Second pass: snow, not blue plastic.** `cv_ice_wall.tres` now runs `frost` 0.72, `frost_up` 0.8,
  `roughness` 0.8, `specular` 0.25, `thickness` 0.15, `body_shallow` near-white and
  `cavity_thickness` 2.6, so blue survives only in baked cavities; `IceGlow` 0.35 (its N·L on the
  crumpled mesh is what makes the uniform facet pattern) and `InCave` ambient 0.46 near-neutral;
  Ice `floor_normal_y` 0.45 puts snow on ledges and pillar feet (material split, no geometry).
  Frost 0.9 with ambient 0.55 went flat white with no blue anywhere: too far.
- **The house from 150 m.** All-glass walls hide any cladding, so the tall pier carries it:
  Falu-red siding (`cv_house_siding.tres`, WoodSiding009 tinted) on pier and end walls, white trim
  (`cv_house_trim.tres`) on fascia, sill, head and corner boards, warm stair and door lamps. Red
  plus a warm window band is what the eye finds from the entrance. A warm `BalconyLantern` and a
  brighter `CaveDoorLamp` mark the entrance from the window; pillar (-79.5, 9.5) removed and
  (-92, 14) moved to (-95, 19) so the window sees the cascade.
- **Third pass: form from light, grandeur from air.** The flatness came from ambient, not fog or
  SSAO (SSAO on in `CaveEnv` changed nothing visible). `InCave` ambient 0.24, slightly blue, plus
  `IceGlow` 1.1 gives the walls shaded form; a weak upward `IceBounce` directional (0.35, ice layer
  only) keeps the ceiling from going murky. The nave grew tall by adding two upper-air chambers
  (bottoms at y 4, tops ~22) over the entrance and nave and raising those pillar tops to 26: the
  floor and every walk leg stay as they were. The Ice mesh and the cascade curtains now cast shadows
  (`ice_cavern.gd` `cast_shadows`, new `icicle_fringe.gd` `cast_shadows` export), lit by two
  shadowed floods (`FloodLip`, `FloodHall`, bronze housings, energy 4.5 and 3) whose
  `distance_fade_shadow` (38 m) drops their shadows before the house window view. `icicle.tres` is
  now a blue core (emission 0.45) with a white rim, so the blue sits in the cascade, not the walls.
  A shadowed spot down the new nave crack changed the picture by 0.16% (image MAE) and was removed;
  the unshaded sky strip is enough. Too far: `wrap` 0.55 with a saturated `scatter_color` = blue plastic.
