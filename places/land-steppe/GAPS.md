# GAPS: where LANDSCAPES.md failed or was silent (land-steppe, 2026-12-07)
Total build about 30 min wall, 8 render runs (4 draft shots, 1 walk, 1 full shots, 1 perf, 1 draft check).

1. Landmarks placement (~8 min). Step 2 says landmarks are `[[module]] at= yaw=`; the new prefab landmarks
   (lm_barn_silo, lm_radio_mast, ...) are `[[prop]]` with `pos = [x,y,z]` (docs/recipes/landmarks.md, landmarks-show layout).
   The guide never says where the y comes from: I printed LEVEL lines from landform.py and hand-copied them, minus 0.4.
   Wish: landform.py `L.site(name, x, z, r)` that flattens a pad and writes the level, and `[[prop]] at=[x,z]` that stands on the map.
2. `[[prop]]` needs `pos` even for non-spatial prefabs (ambient/wind.tscn): scaffold crashed with KeyError 'pos' (~3 min).
3. Moon look: `vista_moonlit` has the moon behind the default view and sun_energy 0.2, so the ground read near-black away
   from the moon (~10 min, 3 draft runs). The guide has no recipe for "make this look brighter/turn the moon". I made a place
   copy of looks/vista_moonlit.tres (sun_energy 0.55, ambient 1.7, exposure 2.3, sun_rotation yaw 150 so the moon is ahead)
   and hand-patched place.tscn (`looks = {...}`). Wish: layout keys `look_override` / `moon_yaw`. Also this forces hand-editing place.tscn,
   after which `scaffold --force` is no longer safe: later layout changes (grass counts) had to be made twice.
4. The guide's pilot is coastal: no recipe for flat plains. A flat plain with ground cover that fades at 26 m reads as a
   bare plane beyond 30 m (ShotStart). Wanted: a far ground-cover tint/noise (a_far exists but only tiles layer A) or a
   mid-distance "grass patch" card. Escarpment from `smooth(...)` of a wobbling line reads as dunes, not a scarp: no helper for
   a stepped/stratified edge (`c_strata` only on rock paint).
5. Perf: median 46.8 ms on ShotStart (target 40), 33.6 on ShotEscarpment. The guide's budget list says the ground shader binds, but
   offers no cheaper variant for a view that is all ground; I cut grass tries 250k -> 150k and fade 18-32 -> 14-26 afterwards,
   unmeasured (one perf allowed).
6. Landmark far-view: the red beacon of lm_radio_mast and the lit window show nothing in static shots from far (blink phase?).
   Mast hut base is unlit black. No note in landmarks.md on how to see a blinker in a still.
7. Minor: `landform` needs `water=None` for no sea but this is not stated; walk/shots logs showed errors from other places
   (land-alpine png, a missing out_birds_moor.ogg from the wind prefab) that are not mine; `walk` 616 s route is 10 min as hoped.
8. Turbines: 80 m hub at 400 m looks huge; ended at 520-620 m on the plateau beyond the walk square (map holds ±768). The guide gives
   no scale advice for "skyline" objects.

## Finish pass (2026-12-07 evening)
9. No layout key for Weather `sun_azimuth`, so turning the moon needs a place-local copy of the look (now a fresh copy of the shared one with only sun_rotation changed). Wish: `[environment] sun_azimuth = 170`.
10. Moon behind the barn (moon ahead of the viewer) leaves it a silhouette; a dim unshadowed OmniLight in extras.tscn stands in for rim light.
11. Water kit's pond shows no moon glint at 150 m: a dark strip only.
12. NatureScatter `avoid` rects had to be added by hand to keep boulders off the stones' approach; scatter has no "keep off the route" mode beyond landform paths. A walk "stuck" in the mast gap came from my rolls noise on the scarp slope, fixed by masking rolls to the plain.
