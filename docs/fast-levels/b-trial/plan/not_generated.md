# Not generated (glass-heavy, thin, wire-like, flat, or kit-owned): cheap alternatives

_Written for the whole station; it still applies to the commons and library builds. Rows for deferred wings can be ignored._

| item | where | alternative |
|---|---|---|
| Whiteboards (maths; far room's empty one), cork notice board, pinboard | library, observatory reading room, commons, far room, cavern room | flat card: thin quad + `--art` image on a CSG frame 0.03 m proud (avoid z-fight: 2 cm gap) |
| Latin/Greek quotes, poems, signs, labels, notes, posters, sign-out sheet | everywhere | `quote_card`, `station_label`, `hand_note` (catalogue) or `--art` cards |
| Mobile whiteboard on legs | library | omit; wall card only |
| Clothes drying rack | laundry | omit (laundry shelf piece carries the story) |
| Weather mast, antennas, radio whips | instrument hut roof, tower roof | CSG cylinders 0.05–0.1 m + `beacon_halo` on top |
| Guide rope and posts | arrival | existing CSGPolygon rope + MultiMesh posts (`waymark_post`) |
| Railings, handrails, balustrades | library, centre mezzanine, tower, observatory, cavern | kit `railing` |
| Ladders | library, cavern | catalogue `ladder` |
| Shower enclosure (glass) | L-1 bath | CSG tiled stall + catalogue `shower_curtain` |
| Gym mirror | L-1 gym | flat quad, rough metal material, or omit |
| Pendants, floor lamps standing alone, sconces, the timber canopy | all wings | `Fixture` (`bulb`/`lamp`/`sconce`/`panel`) + CSG canopy boards; lamps beside chairs are fused into the armchair pieces |
| Rugs, runners | centre pit, L-1 spine (red runner), observatory, cavern room | CSG box 0.01 m with fabric material (rugs under armchair pieces are already fused) |
| Curtains | commons, bedroom, cavern room bay | catalogue `curtains_home_*`, or CSG panel |
| Glass-fronted cabinets, vitrines, wine glasses, vases, glass jars as a feature | — | omit |
| Telescope on tripod, music stand, coat stand, standing easel | observatory, centre | omit |
| Venetian blinds | tower, L-1 | CSG slab or card |
| Shelving runs, bookcases that carry the galleries, back-aisle cases, observatory maze | library, centre, observatory | kit `shelf_run` / existing case meshes (architecture, not set pieces) |
| Icicles, ice crystals, ice formations | cavern | kit `icicle_fringe`, `ice_formation`; catalogue `crystal_cluster_*`, `hex_columns_*` |
| Pipes, cable trays, ducts along corridors | L-2 hall, tunnel, S1/S2 | CSG cylinders/boxes with galvanised material |
| Chimney breast, hearth, panelling, window seat, rim bench, alcove bench | cavern room, observatory, tunnel | CSG with timber/marble materials |
| Kitchen wall runs (base, upper, hood, sink, fridge, stove) | commons, centre, observatory, far room | catalogue `kitchen_*`, `stove_kitchen`, `fridge_kitchen` (see reuse.json) |
| Rail car, docks, crevasse, ride lamps | crossing | existing `wings/crossing.tscn` |
