## Arctic Station: tower wing (`places/arctic-station/wings/tower.tscn`, dev place `places/as-tower`, 2026-12-06)
- Concrete shaft (`Room` 5.3 × 15 × 5.3, no ceiling) with nine `SteelStairs` flights (rise 1.7, run 2.8, width 1.1)
  wrapping round a 2.8 m well, 1.25 m `Walkway` corner landings, and a glass lookout `Room` (7 × 3 × 7, `has_floor = false`)
  standing on a CSG slab at +15.3 with a hatch cut for the last flight. Narrow 0.32 × 1.7 slit windows in the shaft
  walls, one per half-turn, give the climb its glimpses out.
- **Doubled posts at stair/landing joins (SteelStairs + Walkway rails)**: turn every kit rail off
  (`rail_left/right = false` on the stairs, no rails on the landings) and run **one continuous `Railing`** whose
  polyline follows the well edge up the whole stair: corners at landing heights, slopes along the flights. One
  polyline means one post per corner. The outer side needs no rail because it is the shaft wall.
- **Navmesh on a spiral stair (watershed partition)**: if a rail's collider *or* its visual mesh sits right on the
  stair's walkable edge, Recast's watershed partition can merge cells from different flights into one polygon,
  and `walk` reports "stuck" halfway up. Keep the rail at least one cell (≥ 0.07 m) inboard of the stringer line
  (here x/z = ±1.33 for treads starting at ±1.4). MONOTONE or LAYERS partition would also fix it (the harness uses watershed).
- **Abutting CSG subtractions leave slivers**: two hole boxes that meet exactly at a face (x = 1.4) leave a
  zero-width wall that blocks headroom on the navmesh. Overlap them by ≥ 0.1 m.
- Lookout dressing: a CSG birch desk, two CSG monitors with matplotlib screens (`art/tw_screen_a/b.png`), a CSG radio
  playing a band-passed Kokoro weather bulletin (`audio/tw_radio.ogg`, a 49 s loop), an open `BookProp` log book
  (`art/tw_logbook.png`), a school chair, and binoculars plus a flask on a side table. Snow banks (`SnowBank`, height 3)
  against the outside of the shaft.
- Weather check: `WANDER_WEATHER=blizzard ./wander shots as-tower --only TwShotDesk,TwShotRoomWest,TwShotSlitW`.
  Known kit limit: the odd precipitation streak renders inside the lookout at +15–18 m (the `Weather` collision
  heightfield doesn't fully cull particles under a high roof right after a teleport).
- **Caged bulkhead from a stock sconce**: under a flipped `Fixture(kind="sconce")` (`rotation_degrees` z = 180), add a
  `Cage` Node3D with `rotation_degrees = Vector3(0, 0, 180)` to undo the flip. Inside it, add CSG boxes with `cast_shadow = 0`:
  a back plate (0.3 × 0.22), a hood, two side cheeks, two front bars, and a galvanised conduit running up the wall.
  Light grating: `places/arctic-station/materials/tw_grating.tres` (shared grating shader, tint 1.3, far_color 0.66).


## Tower, second pass (`wings/tower.tscn`, dev place `places/as-tower`, 2026-12-06)
- **Beacon close up:** `fr_beacon`'s halo is a 2.4 m additive disc with no near limit. On a roof a few metres from glass,
  in the daytime storm, it blew frames out to white and magenta, including through nearby reflection probes.
  `near_fade` (30 m, first in `materials/tw_beacon_halo.gdshader`) fades the halo in from 15 to 30 m, so up close only
  the lens shows. `fr_beacon` has it built in (its old `tw_beacon` copy was deleted 2026-12-07).
- **Lamps that don't light the storm outside the glass:** `wings/tw_no_fog.gd` (a Node with `targets`: NodePaths) sets
  `light_volumetric_fog_energy` = 0 on every Light3D under them, including a Fixture's internal light, and re-applies it
  twice a second (Fixture rebuilds its light). For a plain SpotLight3D, set `light_volumetric_fog_energy = 0.0` in the scene.
- **Frost quads are lit:** a shaded frost layer just inside the glass (`tw_frost`, a copy of `lib_frost` at alpha 0.3)
  catches the lamps, so at alpha 0.6 the lower panes glowed amber at night. Keep frost faint in lamp-lit glass rooms.
- **Snow on the glass from outside:** a steel drip ledge (0.13 deep) under each pane, with a `CSGPolygon3D` wedge of
  `snow.tres` pressed against the glass (0.13 high at the pane, thinning to 1 cm at the ledge edge), extruded along the pane.
- **Glass lookout in the storm:** Indoors `daylight` 0.25, warm `base_ambient` (0.9, 0.78, 0.64) × 0.1, ceiling
  tubes off by default (on the switch), a desk spot (1, 0.76, 0.5) × 3 and a floor lamp (`arctic_floor_lamp` +
  `Fixture(lamp)` × 1.4 at 1.45 m) × 2.4. Shared reading chair and armchair; desk, sill and boards in `tw_oak`
  (fr_oak desaturated to (0.84, 0.81, 0.77)); pale painted ceiling, so there is one wood.
- **Dev place against the real neighbours:** instance the neighbour wings' `.tscn` read-only at their origins
  (wing frame), copy the master Snowfield, and add stand-in beacons at the far wings' beacon positions. Render with
  `--only` your own markers, because the instances bring theirs too.
- **Tower sound and climb detail (third pass):** one `AmbientZone` for wind covers both shaft and lookout (a second
  `CollisionShape3D` over the room) so two wind loops never overlap on the last flight. Painted landing numbers are
  `Label3D` (`shaded`, `alpha_cut` 1, `double_sided` false, dark grey `modulate`, font 80 at pixel 0.005 = about 0.4 m)
  0.006 m off the wall, with the landing height in small type beneath. Handrails in worn grey enamel (`tw_rail`) read against
  white stringers. Grating seen from below read as solar panels until the `tw_grating` tint went warm (1.45, 1.42, 1.36).
  A shared `reading_table` turned 90° makes a solid desk along a window wall, in place of a thin CSG desk that looked as if it floated.

- **Drift round a free-standing tower** (tower wing, 2026-12-06): `SnowDrift` banks taper to nothing at each wall end
  (taper >= 2.2 x height), so three banks on three faces leave a V notch at each corner. Fill each corner with a
  `mound` rotated 45 deg so its `length` runs out along the diagonal, centred far enough out (~1.9 m beyond the
  inner corner) that its edge doesn't show inside the building. Leave `material` empty so the drift blends into the Snowfield.
