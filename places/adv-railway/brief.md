# The Line to the Door (adv-railway)

## Intent
Ride a small open inspection car down a narrow-gauge mountain line, getting off at halts to walk, from
the builders' camp in a high valley to a still lake, out across the water on a low stone causeway and
through a colossal free-standing doorway whose open leaves show a different sky. The door is visible,
tiny and glowing, from the very first view down the valley; everything on the way says who built the line
and why.

## What the concept images contain (concept/dream-railway-1.png, -2.png)
- **Palette**: (1) blue dusk all round, deep orange/pink sunset only inside the door and its reflection;
  (2) clear golden afternoon, snowy grey-green ranges, a deep red-purple sunset inside the door.
- **Key materials**: weathered grey dressed stone (door, causeway, platform), rusted rails and timber
  sleepers, verdigris/bronze door leaves, timber shelter boards, wet flagstones, mirror-still water.
- **Light**: the door's portal is the brightest thing; warm lamps on the halt (2700 K); cool ambient.
- **Defining shapes**: a dead-straight low causeway (1) or a curving arcaded viaduct (2) running at the
  door; the door 2:1 tall, battered posts, heavy lintel and cornice, leaves open ~70°; a tiny halt on the
  water with shelter, lamp post, bench; mountains reflected.
- **Buildable**: everything but the mirror (the Terrain sea is a rippled water shader). Built with the
  rail kit (line, causeway, halts), the relics kit (RelicDoorway, footings), events kit, CSG quarry; the sky in the
  door and its reflection are this place's own shader (materials/door_sky.gdshader: photographed panoramas by
  view direction, sunset from the front, afternoon from beyond, mirrored on a card over the lake).

## Locations, in order (the line is 984 m; rail head 68 m at the camp to 42.5 m on the lake)
1. **Camp Halt** (s 26): the builders' camp on the high valley floor, a fire ring, tarp, crates and
   barrels; survey poles run down the valley aimed at the door, which shows as a bright slit 700 m off.
2. **Overlook Halt** (s 256): a cliff shelf; a short path to a lookout knob with a bench and cairn over
   the lake: the whole causeway and the door, small and strange.
3. **The spur tunnel** (73 m, lined, lamps) opening straight onto **the ravine viaduct** (62 m, 15 m over
   a stream).
4. **Quarry Halt** (s 513): the benched quarry the door's stone came from: trenched blocks on the bench,
   blocks half drawn from the face, a door-post-sized block lying on rollers never taken, a crane still
   holding a block.
5. **The shore** (s 638): the line drops to a gravel spit where birds feed, then out onto the causeway.
6. **Lake Halt** (s 820): a deck on piers on the water with lamp and shelter, 60 m short of the door.
7. **The Doorway** (s 880): 14 x 28 m opening (about 36 m to the cornice), astride the causeway on two footings in
   the lake, its bronze leaves half open toward you; the sunset inside it lies mirrored on the water.
8. **Far Halt** (s 966): on an islet beyond the door, under the sunset: the builders' luggage on the
   platform, a bench facing the sun, the buffer stop. Looking back, the door now shows the afternoon.

## Events
- Leaving Camp Halt: the home signal drops (RailTrigger departed -> Sequence on a pivoted signal copy).
- Reaching the shore: the flock on the spit goes up (RailTrigger passed "shore", or walking onto it).
- Onto the causeway: lanterns standing in the water light one after another ahead of the car; the light
  turns golden over 45 s and the door leaves grind open from 50 to 85 degrees (RailTrigger passed "causeway").
- Under the lintel: a chime, the sky turns to the red sunset that was in the door (5 s); looking back, the
  door shows the afternoon sky left behind.

## The past (for my own use)
Someone found where the door had to stand and surveyed a line to it from a camp in the high valley. They
cut its stone from the hill beside the line and hauled it down by rail, raised it in the lake, and laid
the causeway through it. The last block was never lifted. They took the car through, left their luggage on
the far platform and went on; the camp fire is long cold. The door stays open.

## Sound
Soundscape (wind, lake lap), the car's own loops; ravine stream; event sounds (signal creak, wings,
lantern catches, door rumble and grind, chime). No music, no narration.

## Status log
- 2026-12-07: landform (valley, shelf, spur, ravine, quarry pit, lake basin, islet) and the 984 m line with
  5 halts; RailLine, car, doorway on footings, quarry CSG, camp/lookout/far-halt props, events
  (signal, flock, lanterns, door + golden shift, sunset beyond the lintel). Looks: afternoon ->
  golden -> sunset (materials/look_*.tres).
- 2026-12-07: lookout path fixed (ground raised to the east ramp foot); doorway enlarged to 14 x 28 with the leaves
  at 50 deg, own sky/mirror shader in the opening, golden and sunset skies deepened, camp rope and lantern.
  walk all ok (65 s on foot + 4 rides); perf Overlook 26.0/28.5 ms, Lake Halt 29.9/39.0 ms (median/p95).
- 2026-12-07 (polish): woods along the line and round the halts (NatureScatter stands with height bands, a
  sightline corridor kept open from the camp), boulders, cliff faces, heather/gorse cover, a treeline round the
  far shores, rushes; shore sign fixed (the lake fin), far ring reshaped into ridges that fall before the map
  edge, FarLand `backlit` off (the floating dark ranges); late-afternoon look (sun 14 deg, haze); quarry face
  cuts, spalls, rowing boat at Lake Halt. walk all ok (65 s); perf Overlook 28.3, Lake Halt 28.9, spawn 31.7 ms.
