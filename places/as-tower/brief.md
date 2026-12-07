# As Tower (dev place)

Dev place for `places/arctic-station/wings/tower.tscn` (master plan §2.5, §4.6, T22/T23/T29).
Frame = wing frame (master x − 154.6). Stand-ins only: the library's last 22.5 m (GlassVault per §2.3),
its authored east end wall with T22/T23, both galleries' east ends and the east cross-bridge, Weather, Snowfield.
`WANDER_WEATHER=clear|blizzard ./wander shots as-tower`.

Concepts: `concept/shaft-*.png`, `concept/room-*.png` (room-1 is the target: plain, grey floor, birch desk, steel-legged side table).

## Status log
- 2026-12-06: built shaft, nine-flight stair, corner landings, continuous well rail, lookout with desk/radio/monitors/log book/side table, roof mast, snow banks, sound. walk fixed (rail inboard of the stringer line; slab hole overlap).
- 2026-12-06 (later): hatch rail split so the dead strips by the glass are enclosed; caged bulkhead housings and conduit on the four shaft sconces; lighter galvanised grating (`tw_grating`). Fresh-eyes review asked for warm amber everywhere, which was declined: COMMON says base lights are neutral and warm light comes only from personal lamps, so the desk lamp stays the one warm source. The bright strip on the shaft's east wall near the SE corner is low sun through T23, clipped by the stair.
- 2026-12-06 (second pass): dev place now instances the real library wing (library_centre left out: it renders a NaN blob in the daytime storm) plus stand-in far beacons. Lookout: reading chair and armchair, floor lamp, oak desk, sill and boards, pale ceiling, ceiling tubes off by default, daylight 0.25, frost, sill snow, glass and snow copies that dim at night (StormLight), `tw_beacon` on the mast. Shaft: Indoors 0.3 m into the walls, four more caged sconces (one per landing), weaker fills.
- 2026-12-06 (sound pass): ShaftWind -19 dB and extended over the lookout; glass ticks in the lookout. Desk is now the shared reading table; reading corner (book on the armchair arm, re-aimed TwShotArmchair); landing numbers 1-8 with heights; SE conduit riser with boxes; grey enamel handrails; warmer grating; rougher floor.
- 2026-12-06 (assembled fixes): SnowBank slabs at the foot replaced by SnowDrift banks (E/S/N) plus two corner mounds (NE/SE) on the master flat area; Lookout/Beacon back on the shared fr_beacon (near_fade now built in; tw_beacon.tscn and tw_beacon_halo.gdshader unused); lookout ceiling is a warm off-white paint (tw_ceiling.tres) instead of white steel.
