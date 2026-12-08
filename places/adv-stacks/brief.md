# Adv Stacks: the Tide Orrery

## Intent
A northern coast where the sea has drawn far back. Out on a sea stack stands an enormous weathered
brass orrery, and you can walk into it: it is its own little world (drum, stair, gallery ring, glass
garden, hub deck, a pewter moon you can sit in). You see it from the first step on the clifftop and it
grows the whole way: down a ledge stair cut in the cliff, through a sea cave, out along a causeway of
wet stone past brass instruments on poles, up the stack, into the machine. The user's words outrank
everything here: "love the orrery - esp if you can make it enormous and walkable-inside, its own little
world".

## What the concepts contain (dream-stacks-1, -2)
- **Palette:** silver-grey sky and wet sand, slate-grey rock, olive-ochre kelp, gold-to-verdigris brass,
  one warm amber lantern glow. Light is a bright overcast with a brighter band low on the horizon; the
  wet stone and pools mirror the sky; brass glints rather than glows.
- **Materials:** wet dark flagstones (big irregular slabs) with kerb blocks; kelp/wrack in heaps; wet
  sand with pools; mossy grey rock with grass on top; weathered brass with verdigris; amber lantern glass.
- **Shapes:** a causeway that runs straight then bends to the stack; brass armillaries on stone plinths
  along it; a steep stack with a stair climbing its face; a colonnaded rotunda on top carrying big
  tilted rings and spheres; a cave mouth at the stack foot with a lantern; a dark cave framing the
  view (dream-2).
- **Not buildable as drawn:** the rotunda-and-rings massing (we have the Orrery prefab: drum, gallery,
  rings; keep its shapes); the photo-real kelp (use dark wrack scatter); reflections in every puddle
  (the sea plane in pools only).

## Locations, in order (X east, Z south; the stack at the origin)
1. **The Headland** (spawn, clifftop ~28 m): the bay, the stack and the machine 250 m off in one view.
2. **The Ledge Stair**: a stair cut along the cliff face, descending east, the machine on the right.
3. **The Cove and the Keepers' Cave**: a cove under the cliff walled by a rock spur; a cave through
   the spur, lantern-lit, with the keepers' boat store (oars, a tide board, a bench).
4. **The Strand**: out of the cave, framed like dream-2: flats, pools, wrack, a stranded skiff, a half
   buried brass planet and a fallen ring segment.
5. **The Causeway**: flagstones on a raised bank, brass instruments on plinths, lanterns.
6. **The Stack**: a stair round its west face, a lantern grotto at its foot.
7. **The Orrery**: drum and its stair, roof, gallery, the glass garden, the hub deck and lever, the
   aligned ring, the moon room.

## Events
1. **The sea draws back.** At the start the tide is in: the flats are sea, the causeway drowned, only
   the instrument poles standing out of the water. In the cave the sea draws back (~25 s), uncovering
   the strand and the causeway.
2. **Lanterns** light one by one along the causeway when the water has gone.
3. **The lever** at the hub: the machine speeds up, the outer ring lowers into a bridge to the moon,
   the sun lights, a bell.
4. **Night comes**: once the ring is down the sky turns to evening and stars.

## The past (for me)
- A small order of tide-keepers built the orrery as a tide engine: the moon's ring drives the tide
  tables; the instruments on the causeway were its gauges.
- The keeper lived in the moon room and logged every tide (ledger, tally marks on the wall).
- The sea withdrew further each year until the causeway stood dry most of the day; the gauges read
  nothing. The last keeper raised the ring (the bridge broke the route to the moon) and left by skiff;
  the skiff lies stranded on the flats.
- Half done: a replacement ring segment, being brought in by barge, lies fallen and half buried on the
  strand beside a slack winch.
- The machine still turns slowly by itself; pull the lever and it remembers what it was for.

## Sound
Sea wash and gulls on the shore; cave drip and a muffled sea in the cave; wind and the machine's tick
and hum on the stack; the grind and bell of the alignment.

## Status log
- 2026-12-07: brief written from dream-stacks-1/-2 and the user's quote; starting landform and route.
- 2026-12-07 (approach builder): headland, ledge stair with chain rail and crags, Keepers' Cave and boat store, strand, flagstone causeway, stack ramp, lantern grotto, near-vertical ribbed stack faces with crags; tide-out Sequence in events.tscn; cave sound. Walk 28/28 ok (304 s). Unverified: sound mix, tide trigger in play, frame time.
- 2026-12-07 (machine): orrery fixes (wider bands, roof walk, hub console/telescope/lamps, lever on the hub retargeted to machine.tscn's Align sequence, broken ring + fallen OrrerySegment, wet glossy brass, weathering 0.78 with grime); night after the lever. Fresh eyes: brass read as flat paint (fixed), stack too low (faces steepened by the approach builder), sparse ground. Perf (before final cuts): Under 33.6, Hub 34.9, Garden 30.2, Gallery 37.6, Drum 41.0 ms median; cuts after that unmeasured.
- 2026-12-07 (frame-time round): drum occluder, deck planks (Wood087). Perf run 4 (after detail/normal/shadow cuts): Drum 37.8, Gallery 34.7. Run 5 (occluder + main mesh in cells): Drum 35.3, Gallery 36.5, Hub 33.0, Under 40.4; cells reverted afterwards (unmeasured). Walk 28/28 ok, 304 s.
- 2026-12-07 (frame-time round 2): main mesh in six parts, occluder floor, detail 40 m / rivets 20 m, sun shadows 12 m. Final measured: Under 32.9, Gallery 35.6, Drum 41.6 ms median. check ok, walk 28/28 (304 s).
