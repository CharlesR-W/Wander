# Adventure levels: brief shared by all level builders (2026-12-07)

## What the user asked for (verbatim, in order)
- "I'd like you to try your hand at creating some more adventure-y levels that I'd actually want to
  play. Probably try gpt for some concept art. I have in mind things like myst or syberia but dont
  index too hard on them pls - i just mean fun places to explore, id prefer more on the environment
  side than on the knick knacks and buildings etc from myst"
- After seeing realistic nature concepts: "theyre beautiful landscapes but I think I want something
  with adventure or story, not just ambience - things happening, locations to see etc. Something
  dreamlike and imaginative like myst"
- "(not really "a story", but places where there is a narrative past written into the world)"
- On the orrery: "love the orrery - esp if you can make it enormous and walkable-inside, its own
  little world"

Orchestrator's reading (yours to improve on, the quotes outrank it): a place you want to walk
*into*. From the first view you see a strange destination and want to reach it. The route passes
4–7 distinct named locations, each with something to look at that somebody made and left. Two to
four times the player does something simple ([E] on a lever, a bell, a crank; or just arrives, or
looks) and the world answers visibly: a bridge rises, lanterns light down the path, a door grinds
open, water drains, the sky turns. The past is shown by things, not text: what was built, what for,
what became of it. No puzzles to be stuck on, no narrator, at most one or two short notes. The
land is the stage and should be big and shaped; no furnished interiors.

## Your level
Your task message names the slug and premise. The concept images are
`places/<slug>/concept/dream-*.png` (ignore un-prefixed images there). Look at them first and write
into `places/<slug>/brief.md`: what the images contain (palette, key materials, light, defining
shapes), the locations in order, the events, and what the place's past was (five lines, for your own
use: it decides what you put where). Where the image can't be built, change the plan, not reality.

## What to build with (read before building; reuse, don't rebuild)
- Method: `docs/fast-levels/LANDSCAPES.md` (landform script → layout.toml → scaffold; hand nodes in
  `extras.tscn`; the "Layout additions" at the end: `[[prop]] set = {…}`, `nav_cell`, names resolve
  from every prefab folder). AGENTS.md for the CLI.
- `./wander catalog` lists every prefab. Kit recipes, all in `docs/recipes/`: `rock-forms.md`
  (caves, arches, stacks, slot walls), `traversal.md` (rope/plank bridges, boardwalks, cliff steps,
  ladders, gates, Actuator lever/crank, drawbridge, cairns), `events.md` (TriggerZone, GazeTrigger,
  Sequence, rising stones, lantern line, stone door, beacon, bell, water drain, time-of-day shift,
  startled flock; shot markers take `metadata/events` for before/after frames), `relics.md`
  (monuments, bells and bell spans, colossal head, doorway, rings, works and remains, camp),
  `desert.md`, `water.md`, `nature.md`, `landmarks.md`, `ambient-life.md`, `sound.md`, and as they
  land `volcanic.md`, `deep-forest.md`, `glacier.md`, `rail-ride.md`, `orrery.md`. Each kit has a
  showroom place (`rock-show`, `traversal-show`, `events-show`, `relics-show`, `desert-show`, …) whose
  layout and `extras.tscn` are worked examples to copy from.
- If a kit is missing a piece you need, build the smallest version in your place's folder and say
  so in your report; don't edit kit files, `core/`, `tools/` or other places.

## What the first four levels were all sent back for (check these yourself, on full-size frames)
- **Flat midday light.** Choose the light with the premise, at the start: low sun, storm light,
  blue hour. A cheerful summer noon was wrong every time.
- **Bare land between the landmarks.** The route is most of the walk: grass, rock, trees at real
  density, and traces of people spaced along it, not only at the destination.
- **Shapes that read as errors.** Hills that float or end in a cut face, knife-edge fins, props
  that don't meet the ground or the cliff they belong to (set them in: recess, brow, drift).
- **One pattern everywhere.** A kit surface (ice cells, rock bands, column joints) repeated across
  the whole screen reads as plastic; vary it or tone it down in a place-local copy.
- **Frame time found late.** Take one draft of the heaviest view early; transparent sprites
  (haze, steam, cards) overlapping the screen and two-split sun shadows were the measured costs.

## How to work
- Order: landform and route first (walk passes), then the destination and locations, then events,
  then dressing, light, air and sound. Make the first view and the destination right before the rest.
- Look at full-size frames at eye height after every batch of changes; compare with the concept.
  `--draft --only` while iterating. Budget about 25 render runs and **one** `./wander perf`
  (`--only` two heaviest views) at the end: it blocks every lane for everyone. Give renders a
  600000 ms timeout, run them in the foreground; a run may wait a long time for a lane.
- Frame budget: Intel UHD 630, 1600×900 medium, median ≤ 35 ms. Few real lights (emissive
  instead); fewer long-range lights beat many small ones.
- `./wander walk <slug>` must pass the whole route, including across anything an event creates
  (walk runs with events finished). Shot markers: the first view, each location, each event before
  and after, the destination close and from afar, a look-back.
- Once, at about two-thirds done, get fresh eyes: a subagent that has not seen your reasoning gets
  the concept images, your sheet and walk sheet, and the user's quotes above, and is asked what
  the three biggest gaps are and which one change would close the most. Don't lead it.
- No commits. Never `./wander play`. **No Codex.** Never print `.env.local`; don't send the user's
  or project's name to outside services. Nothing over a few MB under `/tmp`; use
  `~/.cache/wander-scratch/<slug>/` and delete it when done. `squeeze -- <cmd>` for noisy output.
- You may use up to 2 subagents at your discretion; be kind to them and tell them they may do
  likewise. More concept or `--art` images are fine (`./wander concept <slug> "…"`).
- Keep a dated status line at the bottom of `brief.md`.

## Report (plain prose, at most 400 words)
The place in two sentences; the locations and events in order; sheet path and the 4 best frames
(absolute paths), with the concept image each answers; walk result and total walk time; frame time
(median, p95); what you built outside the kits and why; what still looks weak, honestly; what is
unverified and needs the user in play (sound, interaction, motion).

## Builder models: one comparison (2026-12-07, same premise, brief and kits, no subagents)
| builder | place | wall-clock | render runs | walk | frame time | orchestrator's read of the sheet |
|---|---|---|---|---|---|---|
| Codex (GPT, medium) | `adv-aqueduct-g` | 32 min | 9 | 13/13 | not measured (perf died) | reads as a place at once; dense grass; plain noon light despite the checklist; smooth mound mesas; plain tower |
| Sonnet 5.5 | `adv-aqueduct-s` | 42 min | 16 | all ok, 194 s | 24–27 ms | three events with before/after views, a sluice that fills the channel; orange ground, small aqueduct at spawn, a glitchy fall at the pool; did address light at the end only |
| Opus 5.5 (six levels, with helpers and review) | `adv-*` | 75–130 min + a 30–45 min polish round | 25+ | all ok | 28–37 ms | far more invention (a ship to board, a door that shows another sky, the orrery); every one still needed the polish round |
One sample each, judged by one viewer from sheets: a hint, not a measurement. Reading: a cheap
builder reaches "walkable, dressed, events wired" in about a third of the time; Opus adds the
ideas and the finish. Next time try: Codex or Sonnet first build (time-boxed 40 min), then an Opus
round working from a fresh-eyes review.
