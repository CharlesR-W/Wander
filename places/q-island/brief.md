# Q Island (quick level)
Idea: Myst-like small foggy island, overcast daylight, quiet and slightly mysterious.
Spaces (1-4 min walk): (1) jetty 2.4x9 m + island lawn 28x34 m; (2) stone keeper's cottage, one study 6x2.7x5 m on a
1.5 m terrace; (3) round tower, outer r3.4 / inner r3.0, interior stair to an open deck at +2.8 m with parapet.
Route: spawn at jetty end -> gravel path -> 9 steps up to terrace -> porch -> study (desk with brass instrument, note)
-> out and across the terrace to the tower door -> stairs -> deck, look out over the fog.
Light: overcast sky + fog (look.tres, denser); window fixtures x3 in study, desk lamp + table lamp (warm), jetty lantern,
porch sconce, tower stair lamp.
Materials: old_stone_wall (cottage, tower), Grass001 (ground), oak_wood_planks (jetty, floor), Concrete046 (path),
walnut furniture, slate roof (local), brass (local), rug (local).
Sound: wind_light bed; room_tone in the study; wind_muffled swell on the tower deck. Footsteps: grass, wood, gravel.

## Result
Built: jetty + lawn, gravel path and stairs to a terrace, stone study with desk, brass instrument, note and two walls of books, and a round tower with an interior stair to an open deck over the fog. Everything is CSG/kit/shared props; 2 CC0 textures downloaded (Grass001, old_stone_wall).
Render runs: 6 of 15 (walk, shots draft, shots full, walk, walk, perf); perf median 22 ms entry, 30 ms study.
With another hour: terrain/shoreline and trees in the fog, plaster interior walls, a boat at the jetty, things to see from the deck (distant light), a second small room (bedroom/kitchen), a reaction when the instrument is touched.

## Improvement pass (render runs: 6 more of 10: shots draft, shots, walk, walk, shots, perf)
Done: stone terrace wall with grass cap, stone steps, gravel path with posts, sand strips and 11 boulders on the shore, darker sea, thinner cool fog + more ambient, lit jetty lantern, tower parapet lowered to 1 m with stone interior, brass telescope on a tripod (stray binoculars removed), plank floor and ajar door leaf at the tower, carpet rug, ceiling beams, dimmer windows, bench and barrel.
Perf: slowest ShotStudy median 30.0 ms (p95 35.0), ShotPath median 22.2 (p95 26.1).
