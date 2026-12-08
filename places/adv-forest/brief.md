# The Lantern Wood (adv-forest)

## Intent
An ancient wood of enormous trees at dusk turning to night. People lived in the trees once: round doors
in the trunks, spiral stairs to ring decks, rope bridges between them, and hundreds of glass lanterns
hung from the branches. Most are dark now. A few are lit, and they lead you in, over a stone stag that
sleeps across a ravine, to the clearing where the keepers rang their bell, and out onto their lookout
above the misty lower wood, where the lanterns light across the valley below you.

## What the concepts contain (dream-forest-1 = dusk shafts, dream-forest-2 = blue night; we go 1 -> 2)
- Palette: deep blue-green mist and shadow; moss greens; grey-green lichened stone; warm amber
  lantern glass (2000 K) as the only warm thing; pale cool shafts (moon/dusk sky) through the canopy.
- Materials: furrowed mossy bark, worn dark timber (stairs, rails, deck planks, wet boardwalk),
  rope, brass and clear glass (lanterns), pale weathered stone with moss (the stag), forest litter
  and ferns, wet rock and white water in the ravine.
- Light: lanterns (emissive, a handful of real lights at doors), cool sky through canopy holes,
  fog that glows a little where the lanterns are dense.
- Shapes: huge buttressed trunks with doors at their feet and spiral stairs; ring decks; lanterns
  hanging on long cords at every height; the stag's arched back and antlers; a gazebo/dome deeper in.
- Buildable: all from the forest kit, traversal kit, relics/events kits; the stag is a CC0 scan
  turned to stone (or the kit's trunk bridge with a carved head if no model exists).

## Locations (route north, -Z)
1. **The Edge** (z 120 -> 95): open heath at dusk behind you, the wall of giants ahead, one lantern
   lit at the mouth of a worn path. Entering, lanterns light in a wave ahead into the wood.
2. **The Door Grove** (z 85 -> 30): three door-trees. The first's door opens as you approach (warm
   light inside, nobody home). The stair-tree: climb its spiral stair to a ring deck, cross a rope
   bridge to the next trunk's deck, look out over the grove, descend.
3. **The Ravine Lip** (z 20): the ravine opens: stream and falls in the mist below, and the stag.
4. **The Stag Bridge** (z 14 -> -14): walk along the sleeping stone stag's back; its head rests
   beside you on the far bank.
5. **The Keepers' Clearing** (z -40 -> -60): ring of standing stones round a great bell on a timber
   frame, a still pool, crates of unlit lantern globes, a ladder left against a tree. Ring the bell:
   bells answer far off in the wood and a cluster of distant lanterns lights.
6. **The Lookout** (z -88): a timber deck out over the escarpment edge, the lower wood in mist below,
   hundreds of dark lanterns hanging over it. Stepping out, they light in a wave across the valley.

## Events
- Edge: TriggerZone -> lantern cloud wave into the wood; the sky starts turning from dusk to night.
- Grove: TriggerZone -> a trunk door swings open, its lantern and window warm up.
- Clearing: [E] on the bell -> answering bells far off -> far lanterns light.
- Clearing pool: startled flock/fireflies lift as you arrive.
- Lookout: TriggerZone -> the valley's lanterns light in a wave outward from the deck.

## The past (for me)
- The keepers lived in the trees and lit the lanterns every dusk so the wood was never dark.
- The stag was here before them: they found it asleep across the ravine and made it their road.
- The bell called them home at nightfall; the lookout was where they watched the lower wood light.
- They dwindled and left; the lanterns went dark branch by branch (fallen ones, cut cords, crates of
  spare globes never hung).
- Someone still comes: the few lit lanterns mark one path, fresh, to the bell and the lookout.

## Status log
- 2026-12-07: brief written from the dream-forest concepts; stag and kit look pass delegated; landform next.
- 2026-12-07 21:45: route built and walked (22 legs ok, 153 s); stag (CC-BY elk scan turned to stone) placed head-south; kit pass in (canopy, forks, far trunks, ferns, door opens); lantern mesh lightened, clouds/low wood get draw distances; perf --profile 36.9 / 35.0 ms before the cuts.
- 2026-12-07 22:05: after fresh eyes: ravine deepened, moonlight on the stag (unshadowed: its antler shadows striped the back), antler and rim lanterns, far beacon, shafts off at nightfall. Perf (3rd run) 36.0 / 34.5 ms median, p95 44.2 / 46.2; then grove lanterns 210->140, far trunks 190->140, moon shadow off: ~33.5 ms predicted from the floor-step deltas, not re-measured. Walk 22 legs ok, 152 s.
- 2026-12-07 22:20: final round: stag darkened to trunk value (stone 0.36, rough, strong rock grain, grime low, heavy moss) and dressed (stag_dressing.tscn: ferns, moss mounds, saplings on the back and neck, boulders and moss rocks where it meets the walls); moon dimmer and less blue; dusk warmer (horizon, fog, ambient, warm edge shaft); ClearingGlow lamp brightens with the bell's answer. Walk 22 ok, 152 s. Perf 44.2 / 42.7 ms median (p95 50.8 / 48.8): +8 ms at both views although ShotLip's prims are unchanged (707k), so probably machine state (load 4.0 before the run); needs a rerun on a quiet machine.
