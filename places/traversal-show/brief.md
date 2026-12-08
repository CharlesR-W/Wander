# Traversal Show

## Intent
Showroom for the traversal kit (docs/recipes/traversal.md): one short overcast walk that crosses,
climbs and follows every piece, on land shaped by `terrain/landform.py`. Not a level.

## Route
Meadow → boardwalk round the mere's marsh → plank footbridge over the brook → field gate in a dry-stone
wall → rope bridge over the 22 m gorge (a worn 36 m span further west) → timber steps to the cliff
band → pole ladder to a timber landing → drawbridge over a cleft (lever west, crank east) → knoll cairn
→ back west along the chain-railed lip past marker poles → down the stone switchback. ~3 min.

## Sound
Soundscape, wind, rooks, streams in the brook and gorge, the brook's fall; bridge creaks underfoot.

## Status log
- 2026-12-07: built; `walk` 29/29 legs ok (ladder, gate, drawbridge, both bridges); perf ShotOnBridge
  19.3 ms, ShotLadder 18.4 ms median (Intel, busy machine). extras.tscn was generated once from the
  height map (positions of walls, gate, cairns); edit it by hand from here.
