# Arctic Station prep: common brief for kit-building agents (2026-12-05)

You are one of ~7 agents working in parallel in the same checkout (`~/Programming/Wander`, a Godot
4.7 project) preparing reusable kit for a large place, `places/arctic-station/`. Another agent is
finishing that place's brief and layout; you are NOT building the place. You are building one
reusable, finished-looking piece of kit that the place will be assembled from. Nobody can answer
questions while you work: proceed on stated, reversible assumptions and list open questions in your
final report. Please be kind and respectful to any subagents you use, and pass that on.

## Read first
- `AGENTS.md` (repo root): the rules, the CLI (`./wander …`, run from repo root), kit, scale, perf budget, gotchas.
- `docs/RECIPES.md`, `core/kit/*.gd` headers, and `places/night-office/place.tscn` as a worked example.
- `places/arctic-station/brief.md` and `style.md` (read-only for you; may change under you), and the
  round-2 concept images `places/arctic-station/concept/r2-*.png` (look at them: they are the target look).

## The look (from the user, who is the final judge)
A contemporary polar research station, well engineered and well kept, lived in by one person.
White painted steel, matte white panels, pale birch plywood, grey felt, linoleum, clear crystalline
glass with thin mullions. Mostly white and pale; colour sparse and concentrated in a few objects.
Ordered, not cluttered. NOT cosy-cabin, vintage, steampunk or Myst: no brass, leather armchairs,
CRTs, oriental rugs. Not sterile either. Base-building lights are neutral white; warm light only
from a few personal lamps. Outside: white snow drifted high against walls and glass (the library's
lower glass is buried to above head height), white milky ice with blue only deep in cracks, a huge
pale sky, wind. Source-engine-era rendering: believable materials, modest polygon counts.

**Later corrections from the user (2026-12-06), which override the above and the concept art where they differ:**
less cosy (few lamps and throws, no pastel sunset glow); not all-white ("a bit of white is good, it makes the
inside feel like a continuation of the hostile outside, but it doesn't need to look like a UFO"): white
structure broken by ordinary materials with their own colour (natural wood, linoleum, concrete, felt,
galvanised steel); the library has WOODEN shelves along its walls (no perpendicular bays); snow is pressed
flat against the glass, compacted, enclosing and grey; the clear polar day is desolate and a little
oppressive, never picturesque; living quarters (bedroom, bathroom, lounge, kitchen/commons) may use
domestic materials and colours so they feel like the inside of a house. See `places/arctic-station/brief.md` "User corrections".

**Design latitude:** the user has said they are happy for agents to bring their own aesthetic and design
judgement and not hew too closely to their descriptions ("if there's a big problem we can fix it later").
Make confident choices where the brief is silent, and say what you chose. Their explicit corrections still hold.

## Hard constraints
- **Frame budget.** Target machine is an Intel UHD 630 at quality `medium` (~30–40 ms/frame is the
  norm; see AGENTS.md). The finished place is big (a ~150 m two-storey glass library and ~15 other
  spaces), so your kit must be cheap: few draw calls, few transparent layers, few shadowed lights,
  no per-instance scripts running every frame. Measure with `./wander perf <slug>` (and `--sweep`)
  in a testbed stressed to the scale stated in your task, and report the numbers.
- **Look at your pictures.** After each visual change run `./wander shots <slug>` and open the PNGs
  at full size. A command that ran proves nothing about the picture. Iterate until it looks like the
  concept art's version of this thing, with real materials on it (never grey boxes).
- **Kit, not generators.** Reusable parametric `@tool` kit nodes in `core/kit/` (like `room.gd`) and
  prop scenes in `assets/shared/props/` are welcome. Places stay hand-authored `.tscn` built from them.
- **Stay in your lane.** Only create/edit the files your task names, plus your own testbed place
  `places/<your-testbed-slug>/` (make it with `./wander new <slug> --look …`). Do not edit
  `places/arctic-station/`, other agents' testbeds, or existing kit scripts' behaviour (adding an
  optional, default-off property to an existing kit script is OK if your task needs it; say so in
  your report). Do not `git commit`, `git stash`, `git checkout` or otherwise touch git state.
- **Godot runs are serialized** by a lock across all agents, so `./wander` commands may wait a
  minute or two for their turn. That is normal; don't kill them. Never run `./wander play` (it takes
  the user's screen). `./wander asset get` for CC0 materials/models you need is fine; check
  `./wander asset list` first because other agents are downloading too.
- No test suites, menus, save systems or docs beyond what is asked.

## When done
1. `./wander check <your-testbed-slug>` passes and your final `shots` look right.
2. Append a short section for your kit to its topic file under `docs/recipes/` (linked from `docs/RECIPES.md`) with a single append
   at the very end of your work (other agents append too, so never rewrite the file): what exists,
   file paths, how to use it in a `.tscn` (a copy-pasteable node snippet), and gotchas.
3. Final report (self-contained): files created/changed; how to use it; perf numbers; the paths of
   2–4 final shot PNGs that best show it; anything that blocked you or failed; decisions you made
   without guidance; known flaws and what you'd do next.

## Update 2026-12-06 (later)

The user has changed the weather and the far room: read the section "User direction, 2026-12-06 (later)" in `places/arctic-station/brief.md`. In short, a grey-white storm of varying intensity is the default weather everywhere (no clear day), and distant views of the base show only cool outline lights.
