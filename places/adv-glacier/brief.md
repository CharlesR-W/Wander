# The Ship in the Ice (adv-glacier)

## Intent
A glacier valley at blue hour. From the outwash at the valley foot you see, far above at the head of the
valley, a 41 m ice step with a whole three-masted ship frozen in it, a row of warm lights in the blue.
You climb toward it on a moraine path lit pole by pole, pass a refuge hut and the camp of the people who
were digging toward the ship, cross the ice on their marked line and a rope bridge over a crevasse, and go
in through their tunnel under the hull to a hall where the hull stands out of the ice; their gangway climbs
the hull to its deck, and from the bow, out on the cliff face, dawn comes up over the valley.

## What the concept images contain (dream-glacier-1, -2)
- Palette: cold blue-violet dusk sky, pink alpenglow on far peaks, saturated cyan-blue ice, warm amber
  lantern and window light (the only warm things), grey rock and snow patches, dark weathered timber.
- Materials: glassy fractured blue ice (cliff), grey moraine gravel and lichen boulders, old snow, grey
  weathered planks (poles, hull), iron lantern hoops.
- Light: blue-hour skylight, no sun; warm points: lanterns on tall timber poles along the path, the ship's
  stern and side windows lit from inside, the cave mouth glowing warm from inside (timber shoring, a stair).
- Defining shapes: a vertical ice wall filling half the frame; the ship broadside high in it, masts and
  rigging rising toward its top (in 1 the masts stand above the lip); an arched mouth at the wall's foot
  under the hull; the path curving to the mouth between poles; snowy peaks and a valley with a braided river.
- Props: lantern poles (iron bracket, rope lashings), boulders, timber frames inside the mouth.
- Not buildable as drawn: true refraction through ice (the kit's glacier_window darkens and tints what is
  within 14 m behind the face instead), icicles, the figurehead detail.

## Locations, in order
1. **The outwash** (spawn, z 285): braided meltwater, the snout of the tongue, the ice step 340 m away.
2. **The moraine path**: lantern poles up the west lateral moraine crest, the crevassed tongue beside it.
3. **The refuge hut** on a shoulder off the west wall (lm_refuge_hut, windows lit).
4. **The diggers' camp** where the path drops to the ice: torn tarp, chair facing the ship, the bell.
5. **The marked line** north up the ice into the rock gate; **the crevasse** gate to gate, rope bridge.
6. **The forecourt and the mouth**: winch, sledge with cut ice blocks, stores; timber-shored mouth.
7. **The hall against the hull**: the ship's side standing out of the ice wall, lit ports; a gangway up it.
8. **The bow**: the ship's forecastle, out on the cliff face above the valley.

## Events
1. A few steps up the outwash: lanterns light pole by pole up the moraine ahead (TriggerZone -> LanternLine).
2. The bell at the camp: a muffled bell answers from inside the ice, the ship's lights come up, the lanterns
   light on across the ice, over the bridge and into the mouth (EventBell -> Sequence -> LanternLines).
3. Entering the hall: the gangway lanterns light up the hull (TriggerZone).
4. At the bow: dawn breaks (weather to golden hour).

## The past (for me)
- A ship came up the fjord when the valley was sea; the ice took it and carried it up into the step.
- A century later, men saw its lights (or thought they did) and came: they built the hut, the lantern poles,
  marked the line, bridged the crevasse, and cut a tunnel under the hull and a gangway up its side.
- They rang the bell when they went in. Something answered. They left in a hurry: the chair still faces
  the ship, the winch rope lies slack, cut blocks still on the sledge.
- The lanterns still light, the bell still rings, the ship's lights still come up.

## Sound
Wind over the ice, stones, no birds; ice-cave tone and creaks inside; the bell and its answer; creaks of
the hull when it wakes.

## Status log
- 2026-12-07: landform (journey version of the glacier recipe: 600 m walkable, 41 m ice step, gate to z -24,
  crevasse in the cave region), layout, cave copy, events (moraine lanterns, bell -> ship wakes -> ice
  lanterns), extras (bridge, forecourt). Tall ship being generated in props/ by a helper.
- 2026-12-07: tall ship generated (props/gen_tallship.py, by a helper agent), placed keel at cave-local y 9.5, yaw -18 (bow out of the face); hall (chamber) against the port side, deck cavity, bow gallery opening the face; gangway (Boardwalks) up the hull to a widened entry port; crevasse darkened; walk passes spawn -> bow.
- 2026-12-07: fresh-eyes review (approach long and empty, ship small from below, ice reads plastic-like); within budget: far "glints" (beacon_halo copies) in front of the face on the lines to the lit ports so the start shows a warm row, brighter moraine lantern pools, ShotMoraine moved off a pole. Walk ok spawn -> bow, 211 s; perf ShotFace 34.5 / p95 44.9 ms, ShotBowOutside 34.2 / 45.5 ms. Not done: shorter approach, faceted ice, gate cliffs.
- 2026-12-07: polish round. Cave ice: place copy of the glacier ice shader (materials/cave_ice.*): cells all but gone inside, glow dim and fading to the floor, dirty layers and bubbles, darker bluer body. Valley: ship's boat and banded spar on the outwash, first camp, four rag-marked poles, broken sledge, ice-core rack, PathBoulders scatter, snow patches (ground snow_line 28, ledges 0.35), a warm bloom round the far glints. Dawn: own look (materials/dawn_look.tres, sun 9 deg ESE raking peaks and face); ShotFaceDawn, ShotBoat, ShotRack added. Walk ok 212 s; perf ShotFace 34.1/40.3, BowOutside 34.4/39.4, Hall 33.2/40.4, Start 33.0/37.2 ms.
