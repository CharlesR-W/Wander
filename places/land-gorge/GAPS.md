# land-gorge: where docs/fast-levels/LANDSCAPES.md failed or was silent

Built 2026-12-07 from LANDSCAPES.md by a fresh agent. Minutes are rough wall-clock estimates.

1. **Landmarks go in `[[prop]]`, not `[[module]]` (~5 min).** LANDSCAPES.md step 2 says "landmarks as
   `[[module]] at = [x, z]` + `yaw`". The landmark prefabs (lm_stone_bridge, lm_fort, lm_shipwreck) are
   `[[prop]] scene = "res://…" pos = [x, y, z]`; only docs/recipes/landmarks.md says so, and it also
   holds the bridge's key numbers (origin = deck at the abutments, banks at y 0 for |x| 21..27, piers 16 m
   down). The guide should link landmarks.md and name `[[prop]]`.
2. **No river (one water level per Terrain) (~15 min to design round).** Terrain has a single
   `water_level` plane, so water can only lie at sea level. Honest version: the sea runs up the gorge as a
   tidal reach to a rock sill (the ford); above it a hand-placed PlaneMesh with core/look/water.tres at
   1.0 m makes a pool (extras.tscn). No sloping or flowing water, no falls you can see (only
   sound_waterfall), no wade walls for the pool. Wished for: a `[[water]]` polyline/area at its own
   level (or a river ribbon that follows a landform channel), and a small visible cascade prefab.
3. **Hand-made nodes vs `scaffold --force` (~5 min).** The guide says hand-edit place.tscn or re-scaffold
   "while nothing is hand-made", but landscapes iterate the layout constantly. Workaround: put every
   hand-made node in a sub-scene and list it as a `[[prop]]` at the origin (extras.tscn, cliffs.tscn),
   so `scaffold --force` keeps them. Worth stating in the guide.
4. **Ground-cover tint is lighting-dependent (~5 min, 1 render).** The pilot's `grass_tint`
   [0.56, 0.62, 0.52] is tuned for golden-hour sun; under `vista_overcast_far` (no directional light)
   the tufts rendered as black blots. [0.95, 1.0, 0.86] fixed it. The guide copies the pilot's numbers
   with no note that they depend on the look.
5. **Heightfield gorge walls read as smooth grey ramps (~20 min, 2 renders).** At `cell = 2` a 45-60 deg
   wall 15 m high is a few big flat triangles; triplanar rock + c_strata gives a uniform grey plane seen
   from the floor. Terracing the walls in the landform (4.5 m steps warped by noise) helped little at
   2 m cells. The guide's "Cliffs" section covers sea cliffs seen from 50-600 m, not walls seen from 5 m.
   Workaround: terrain/cliffs.py lines both walls with cliff_face_a/b from the height map (39 faces).
   The prefab's origin is at the left end of its front base, not centred, and its face leans back ~50
   deg into +Z: the catalog line doesn't say, I learned it from the collider points (first placement
   buried all 39 faces inside the wall). Wished for: a `[[cliffline]]` that follows a contour.
6. **Line of sight to the landmark from the spawn (~10 min, 1 render).** First spawn (south, on the moor)
   could not see the bridge: a bridge at lip level is invisible from the moor unless you stand on the rim
   and look along the gorge. landmarks.md mentions line-of-sight checks but there is no tool; I wrote a
   20-line numpy sightline search over the height map. A `wander landform` option to test
   marker->target visibility would have saved a render.
7. **Paths flatten what they cross (~5 min).** A knoll added under the spawn vanished because the spawn
   sat on a path start and `L.path` benches the ground to its own smoothed profile; and a side valley
   carved by `np.minimum` silently lowered a spawn 40 m away. Neither is wrong, but the guide could say
   "check marker heights with `L.sample` after the paths".
8. **Shared-asset race (~3 min).** `wander check` failed once on out_birds_moor.ogg / out_gulls_far.ogg
   (valid=false imports): another agent was regenerating them. Cleared by itself a few minutes later.
9. **Sound is not mentioned (~5 min).** LANDSCAPES.md says nothing about sound and the pilot has none;
   I found core/kit/soundscape.gd and the ambient sound_* prefabs via `wander catalog`.
10. **Marker heights go stale after `wander landform` (~8 min, 1 render misread).** Scaffold bakes each
    marker's y from the height map; re-running landform without `scaffold --force` leaves Spawn and shots
    at the old heights. One run showed a fine spawn view from a camera 4 m above the new ground; the next
    (after a re-scaffold) showed it was standing on the gorge wall. The guide's step 3 should say "after
    every `wander landform`, `scaffold --force`" (or scaffold could warn when height.r16 is newer).
11. **Bridge banks vs paths (~5 min, 1 walk).** Applying the landmark pad before the paths (as
    landmarks-show does) let the east-lip path's smoothed profile leave the bank ~1 m above the deck;
    `walk` got stuck at the abutment. Fix: re-apply the bridge pad after the paths. The landmarks recipe
    should say pads go last.
12. **Far tree impostors read as a pale camouflage blob under overcast** (seen at ~220 m, ShotHome).
    The pines are fine close up; their baked far cards look washed out in `vista_overcast_far`. Not
    fixable inside the place (shared prefab); left as is.
13. **Cliff-face tops.** Seen from the rim above, the cliff_face prefabs' flat mossy tops show as slabs in
    front of the smooth upper terrain wall (spawn view, right). A second tier or a taller, steeper face
    would hide it; I left it.
14. **`walk_sheet.png` is unreadable for a long route.** 646 frames in one column (1600 x 41 239 px);
    for a 1.1 km walk it is useless as a "what lies between the hero views" check. `report.json`
    `walk.route` did the job: I checked the deck crossing there (77 points at y 15.0, x -19.8..19.9).
15. **Dark card shreds remain** on the east wall below the bridge in ShotLip (black alpha-card fragments
    seen against the water). Dropping `moor_tufts_heath` and taking ground cover off slopes over ~0.3 didn't
    remove them; I didn't find their source.
16. **`wander landform` makes `_shots/` without `.gdignore`** so Godot imports preview.png/paint.png
    (harmless, noted).

## Result (2026-12-07)
- About 45 min: 13 render runs (5 drafts, 5 full or `--only` shots runs, 3 walks), then one perf.
- Final walk: 54 of 54 legs ok, 550 s at walking speed (~9 min, 10-12 with stops); the trace crosses the deck
  and later passes under the centre arch.
- Perf (Intel UHD 630, 1600x900, medium): ShotStart median 25.4 ms / p95 37.5; ShotGorge 26.0 / 35.1.
- Files: terrain/landform.py (land), terrain/cliffs.py -> cliffs.tscn (60 cliff faces + 42 shelf boulders,
  re-run after every landform), extras.tscn (pool, soundscape, wind, birds, water sounds), layout.toml.

## Finish pass (2026-12-07, evening): water kit, cliff rows, life
Resolved from the list above: 2 (a real river now: L.river/L.lake + [[river]]/[[lake]]/[[fall]]), 4 (grass_tint
back to 0.6-0.66 since the kit lights cards both sides), 5 (c_ledges 0.8 + cliff rows by [[scatter]] line),
13 and 15 (terrain/cliffs.py and cliffs.tscn are gone: their buried faces were the dark shreds in ShotLip).
New:
17. **`L.river`'s default `bank` 0.7 cuts a gorge's walls back to 35 deg** out to 24 m from the water (its
    `reach`): the spawn on the rim dropped 3 m and every wall above ~9 m was shaved. A river in a gorge needs
    `bank` at least the wall slope (2.5 here). The guide and water.md should say so.
18. **The default river surface (0.3 m under the ground) hides a river on a flat floor** from anyone a few
    metres back: it read as a dark slot. `profile=` floor - depth - 0.15 brings it up to the floor.
19. **A gorge river reads black** (`land_reflect` 1: the walls are the skyline on every bearing) and its foam
    streaks line up like road markings on a slow reach: `land_reflect` 0.8, `foam_amount` 0.5 here.
20. **Gravel bars painted on layer B keep every ordinary scatter off the river banks** (`scatter_ok` refuses
    paint R > 0.25), so no boulders along the water. Workaround: a `line` scatter on the river course
    (line mode ignores the ground's exclusions) with `line_jitter` 3 and `avoid` rects for the ford and piers.
21. **`[[scatter]] line` cliff rows: first try made fins.** `line_offset` 2.8 + `lean` 18 (the old script's
    numbers) stand each face free of a ~56 deg wall, so from along the gorge every piece shows its end as a
    thin fin. `line_offset` 0.8, `lean` 10, `line_step` 6.5 (less than a piece's width, so they overlap)
    hug the wall. The guide's example could give numbers for a wall seen along its length.
22. **`wander check` waited ~15 min silently** for a lane while four agents rendered: a "waiting for lane"
    line would save a second guess.
23. **A cliff row seen from above shows slivers.** A `line` row on the west wall north of the bridge, seen
    from the rim spawn 30-40 m away, left one face half buried and dark slivers of others: removed (the
    start view keeps the c_ledges wall). Rows only where people look at them from the floor.
24. **`shore_tint`/`beach` do nothing on a map Terrain's shingle** (the beach band needs ground under
    water_level + beach; the strip sits at 0.5-1.4 m, and the setting had no visible effect). Grey shingle came
    from painting layer C (rock) at 0.2-0.64 mottled over the strip instead.

Result of the finish pass: 10 render runs + 1 perf. Walk 54/54 ok, 548 s, crosses the deck (y 15, x -19.5..19.6)
and passes under the centre arch. Perf (Intel, 1600x900, medium; four agents rendering): ShotStart median 23.4 ms
(p95 29.0), ShotFall 33.7 (p95 36.4).
