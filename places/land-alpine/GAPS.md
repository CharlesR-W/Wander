# GAPS: building land-alpine from docs/fast-levels/LANDSCAPES.md (render runs used: 12 + 1 perf)

1. **Scaffold writes once.** `scaffold` refuses to overwrite place.tscn, so every layout edit needs `--force`;
   I lost a draft run (~3 min) judging unchanged output. Guide says "change the layout and `scaffold --force`"
   only in passing; say it loudly.
2. **Valley-scale terrain recipe is missing.** The guide's example is a coast. No recipe for a U-valley
   (walls via tanh of axis distance, floor profile via np.interp, lake as an ellipse depression, outflow gorge).
   First two walls were far too tall (520 m at 240 m out: sky hidden). ~15 min. A "heights relative to the walkable
   square" rule of thumb (walls <= ~130 m at the edge, 25-30 deg skyline) would have saved it.
3. **Ground shader's `rock_slope` default 0.86 (30 deg)** turns every alpine wall to grey rock; the guide
   does not mention it. Setting 0.6 in my material copy gave meadow on slopes (biggest single visual gain). ~10 min.
4. **No height band for NatureScatter** ("pines thinning with height" needs `min_y/max_y` or a slope/height curve).
   I used several rectangles + max_slope. Trees line up along contour feet.
5. **No snow on Terrain.** FarLand has `snow_line`, the walkable ground has no snow layer; high rock stays grey.
   FarLand at ridged 0.95 gives needle spikes; 0.45 is okay. Peaks barely read as snow in the haze.
6. **Landmarks over water/gorge:** `[[prop]]` y must match the deck; terrain `relief` noise leaves 0.1-0.3 m steps at
   abutments, and `walk` got stuck (step > 0.15 m). Waypoints `[x, z]` snap to the ground below the bridge (y -3): give
   `[x, y, z]`. ~15 min across 3 walk runs. A `[[prop]] pad_level` helper that flattens the terrain would help.
7. The landmark chapel is a large parish church (27 m) with a 22x34 pad: needed a floor-edge site, not a "knoll".
   A small chapel/hut landmark is missing (barn_silo is also big and a 38x26 pad).
8. `avoid` for scatter takes [x,z,w,d] rects, undocumented in LANDSCAPES.md (found in scaffold.py). Props only clear 2.4 m.
9. Terrain grass tufts' yellow/dark clumps look like large blobs on a bright meadow; wanted an alpine-meadow tuft set.
10. Lake is small and glassy at distance; no shore treatment (reeds, wet edge).

## Second pass (2026-12-07)
11. **Terrain `water = true` z-fights a `WaterLake` at the same level** (hard-edged white patches over the lake). Set `water = false` when the place has no sea; the guide's water section does not say so.
12. A lake whose level equals the floor beside it is hidden from a start eye at 3-4 m by the floor's own rise: lower the floor round the lake's far end (the start view shows only a dark strip of it).
13. No alpine flower tuft texture: meadow still reads as green with yellow-green clumps. A flower-tuft set (white, yellow, violet) is missing.
14. No cheap cliff line at the wall foot: `cliff_face_a/b` cost about 30k triangles each; skipped. The step behind the fall is heightfield rock with `c_ledges` only.
15. `walk` waypoints inside a river channel fail with no_nav_path; keep them on the banks.
