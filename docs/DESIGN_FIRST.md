# Design first: settle the place before Godot

**Answer each question in the cheapest medium that can answer it.** A layout question costs minutes
on a drawing and hours in a built scene. A look question costs two minutes as a concept image and a
relight pass as a render. The user's taste decides most of these questions, so the user should be in
the loop while they are cheap, and out of it once the place is being produced.

Why this exists: the first arctic station spent an estimated 30–40% of its effort rebuilding wings
after the user saw renders (the library went through six passes; `docs/fast-levels/RETROSPECTIVE.md`).
When two of its wings were rebuilt from settled specs with a render cap, they cost 6–11× less
(`docs/fast-levels/b-trial/README.md`). Most of that gain was simply not redesigning in the engine.

This is how studios work (pillars, concept art, paper maps, blockout, a finished "beautiful corner",
then production). The stage names matter less than the principle. Use judgement: a stage is worth
doing only when its question is still open.

## The questions, and where to answer them

| question | cheapest medium that answers it | tool | a round takes |
|---|---|---|---|
| What is this place for? What must it do and never do? How long is the walk? | a few lines of text | `brief.md` | one exchange |
| What does it look like: palette, materials, light, how warm, how harsh? | concept images; one per space laid out in route order shows how the look changes along the walk | `wander concept` | 2 min per image |
| What spaces, in what order, and what do you see from where? How long is each stretch? | a diagram of spaces along the route with walk times and the moments that matter (first sight of X, the look back) | `wander design` | minutes |
| How big, how high, on what level, where are the doors and sightlines? | a to-scale plan and side sections, with 2–3 alternatives side by side when the choice is real | `wander design` | minutes |
| Does it feel right on foot: scale, distance, the reveal? | untextured boxes walked in the browser | `wander design` (Walk) | minutes |
| Will the real geometry carry the intended look? | a concept image painted over a greybox frame | `wander design --frames`, then `wander concept --ref` | 2 min per image |
| What is in each room: furniture, things to read, light sources, the small stories? | a list per room, read as text | `design.toml`, shown on the design page | one exchange |
| Does the finish hold up: materials, light, density? | one room or corner built to finish before the rest | a normal build of one space | one builder run |

`wander design <slug>` reads `places/<slug>/design.toml` and writes one page,
`places/<slug>/design/index.html`: key art in route order, the route diagram, plan, sections, the
walkable greybox and the room lists. Show the user that page (it is listed under the project in the
laptop's Command Centre) and take their notes in chat. `places/b-commons/design.toml` is a worked
example; the schema is in `docs/DESIGN_FILE.md`. Alternatives are `design-*.toml` files beside it, shown
as tabs on the same page (switching keeps the plan zoom and the Walk camera) rather than side by side.

## How to run it

- **Work down the table roughly in order, and stop asking when a question is settled.** A one-room
  place needs no route diagram. A place copying a known building may need no concept round. A place
  whose whole point is one view should spend its rounds on that view.
- **Offer alternatives while they are cheap.** Two or three plans or looks side by side get a faster,
  better answer than one proposal and a request for comments. Past the plan stage, stop offering them.
- **Make each round fast and small.** Show the picture, say what changed and what you need decided,
  with your recommendation as the default. Do not build anything while a design question is open that
  the build depends on.
- **Write the decisions down as they are made**, in `brief.md` and `design.toml`: these two files are
  what the builders get. If a later stage shows an earlier decision was wrong, go back and change
  it there; that is the process working, and still far cheaper than finding it in a render.
- **Then build once.** Hand `brief.md`, `design.toml` and the chosen concept images to the builders
  (`docs/fast-levels/QUICK.md` for the fast route, `AGENTS.md` for a full build), with a cap on render
  runs. Sizes, levels and doors come from `design.toml`; a builder who needs to change them says so
  and updates the file, so the drawing stays true.
- **Finish one corner before producing the rest** when the place is larger than a few rooms or the
  look is new. It is the first point where materials, light and prop density can be judged together.
- **After that, batch the user's notes.** One walk, one list, one revision round. Notes that reopen
  the layout go back to `design.toml` first.

## What is deliberately not here

No sign-off forms, milestone names, or required documents beyond the two files above. No rule
that every stage must happen or happen once. If the user wants to skip straight to building, build:
the quick route is cheap enough that a built level can itself be the sketch. The thing to avoid is
only the expensive pattern: discovering what the place should be by repeatedly re-rendering a
dressed scene.
