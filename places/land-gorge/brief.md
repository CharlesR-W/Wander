# Land Gorge

A river gorge through high moor under a flat overcast (`vista_overcast_far`), opening on a sea loch.
Somewhere to walk: a three-arch stone bridge over the gorge, a ruined fort on the west lip, a wreck on the
shingle at the gorge mouth, and the river itself: a stream off the northern moor drops 12 m over the gorge's
headwall into a linn, runs down the floor past the ford, over a rapid and under the bridge to the loch; a burn
from a tarn on the east moor tumbles down the side valley (pines and spruce on its north side) to the ford.

Route (~1.2 km, 10-12 min): east rim -> bridge -> fort -> switchback to the shingle and wreck -> up the river
under the bridge's centre arch -> ford (the fall in view up the gorge) -> up the side valley beside the burn
-> the tarn -> over the burn's outlet and the moor to the headland -> back north along the east rim.

Sound: Soundscape (wind, moor birds, sea, gulls), wind, the water kit's stream/fall/lake sources, an
occasional creak in the wreck. Life: gulls over the loch, a buzzard over the moor, mist on the gorge floor
below the bridge, spray and mist at the fall.

Files: `terrain/landform.py` (land, river beds, lakes; prints the cliff-row FOOT lines), `layout.toml`
(everything else), `extras.tscn` (hand-made: soundscape, wind, birds, mist, creak). `GAPS.md` lists where the
kit or the guide fell short.

## Status log
- 2026-12-07: first build from LANDSCAPES.md (sea run up the gorge to a sill, hand-placed pool, cliffs.py faces).
- 2026-12-07 (evening): finish pass. Water kit: tarn on the east moor, burn down the side valley, a stream off the north moor over a 12 m fall into a linn, the river down the gorge (rapid, ford, under the centre arch) to the loch; cliffs.py faces replaced by `[[scatter]] line` rows + `c_ledges` 0.8; tufts retinted (0.6); grey cobbled shingle with berms and more stones; spruce in the wood; gorge mist, wreck creak. Walk 54/54 ok over the deck (548 s); perf ShotStart 23.4 / ShotFall 33.7 ms median.
