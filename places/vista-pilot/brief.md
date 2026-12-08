# Vista Pilot

## Intent
A landscape pilot (docs/fast-levels/LANDSCAPES.md): somewhere to walk for ten minutes and stand and
look. A coastal headland at golden hour. The land is the product; buildings are silhouettes.

## Mood & references
`vista_golden_hour` preset (sun low in the WSW, over the sea behind the headland), FarLand ranges to
the north and isles to the south-west. Moorland: heather, moor-grass, gorse, lichen rocks, a
a wood (pines, oak edge) in the shelter of the valley's west side, a pine stand in a hollow of
the hills behind.

## Spaces
- The shoulder (spawn, 41 m): moor above a valley; the path leads to the lighthouse 440 m away.
- The valley and cove: path down to a shingle beach and a jetty (out_jetty).
- The headland: cliff-top path to the lighthouse (out_tower) at the tip, 33 m above the sea.
- The ridge: the way home along the west side of the valley, looking over the whole headland.
- The east cliffs: a spur from the valley out to a stone chapel (stone_chapel + facade).

## Route
Spawn, down the valley to the beach, back to the fork, the coast path to the neck and out to the
lighthouse, back to the neck, the ridge path home, then down again and out along the spur to the
chapel. `walk`: 29 legs all ok, 586 s at walking speed.

## Sound
The preset's bed only (no point sources yet).

## Status log
- 2026-12-07: terrain spike (ours vs Terrain3D), landform tool, Terrain shape "map", scaffold
  landscape keys; pilot built and measured: Intel 1600x900 medium median 25-28 ms, p95 31-40 ms.
- 2026-12-07 (round 2): moorland ground (landform RGBA paint: peat, scree/outcrops, heather tint,
  cover density; mossy ground + a_far + heather macro in ground_moor.tres), 300k low tuft cards in
  the ground's palette instead of the NatureScatter cover clumps, scatter kept off paths
  (scatter_ok), the trees gathered into a wood and a hill stand, far-cliff stripes fixed (c_far,
  c_strata, 6 m far cells, varied coast noise). Intel median 27-31 ms, p95 34-40 ms.
- 2026-12-07 (round 3): lm_lighthouse (lit lamp) on the headland tip, lm_chapel_spire on the east spur, lm_shipwreck
  in the cove, a stream down the valley to the cove (landform `L.river`, `[[river]]`), shingle band + shore boulders,
  `c_ledges` 0.6 on cliffs, small pale-free peat, darker/greener moor tint, extras.tscn (Soundscape, wind, cloud
  shadows, rooks, gulls, motes, cove-only surf, cliff-foot spray). See GAPS.md.
