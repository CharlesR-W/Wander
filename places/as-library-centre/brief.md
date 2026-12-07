# as-library-centre (dev place)

Dev place for `places/arctic-station/wings/library_centre.tscn` (master plan §2.4, §4.5). Everything
outside the wing instance is a stand-in: the main vault per §2.3 (no shelves), short gallery decks at the
platform corners, a vault `Indoors` (daylight 1.6 to approximate the library's own lighting), a lit commons box.

## Status log
- 2026-12-06: wing built (platform, plinth, arm, horseshoe, warm room, sleeping corner, sound); walk all ok;
  fresh-eyes review applied (makeshift screen round the bed, warm pools, darker arm daylight).
- 2026-12-06 (v2): redesign per docs/arctic-prep/CENTRE_V2.md: 12 m arm sunk 0.68 below the library (4 steps),
  wide horseshoe (1.6 m flights, r 2.2..3.8) to a mezzanine, low room under it, decks/bridges for the galleries,
  mid/dark oak; nave narrowed to 6.8 (stand-in updated, rise 2.55 assumed). v1 in wings/_old. Walk 9/9.
- 2026-12-06 (v3): room moved across the nave per docs/arctic-prep/CENTRE_V3.md: steps down both sides into a sunken
  living room under a timber mezzanine where the galleries cross; 15 m stem with the horseshoe turned round; trunk
  timber matched (lib_floor/lib_fascia/lib_oak), panelling over buried glass; trunk floor split and bands clipped.
- 2026-12-06 (v3.1): the cross: south arm (dining, kitchen, music corner, stove), mezzanine canopy, walnut woods and
  madder carpet, real sofa and round table, warm stair soffits; trunk crossing "ew". Walks: mine 11/11, trunk ok.
- 2026-12-06 v5: mezzanine edge at |z| 1.65 to meet the deeper galleries; Mission furniture throughout; browner carpet and cooler panelling; one shadowed light, merged panelling. Walk 11/11; perf 26–42 ms.
- 2026-12-06 sound + bug: one centre tone and one glass-wind zone (each −21) replace HallTone/LowTone; fridge max 10 m; carpet footsteps. Fixed an Intel-only NaN blowout (furniture clearcoat) with local no-clearcoat copies. Walk 11/11.
