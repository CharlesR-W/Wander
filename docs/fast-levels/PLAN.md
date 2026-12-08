# Fast levels: plan (2026-12-07)

## Goal
A Wander level from a one-line idea in 1–2 hours of wall-clock and about a tenth of a week's Claude
usage (about what two mid-sized arctic wing-builder sessions cost), built by **one** agent from
pre-made parts, at acknowledged lower polish, and still an ordinary `places/<slug>/place.tscn` that
later sessions can refine. Evidence for the choices below: `docs/fast-levels/RETROSPECTIVE.md`.

## What the user said (verbatim, 2026-12-07)
> I want to have less time to make these so that I can have Claude make levels which are more fun and
> have less emotional or attentional investment. e.g. I can come up with a cute idea for a mist-like
> level and have it make this in an hour or two, with the acknowledgement that it'll be very different
> quality and fit. I imagine the best is to simply prep a lot of pre-made stuff from online, but idk.
> I also want to be able to do this kind of project for far fewer tokens [...] say, 10% of my weekly
> claude usage rather than 150. Open also to making somewhat different kinds of games or aesthetics
> (even n64/ps1 style could be fun. doom/marathon-style pixel-art id like less i think but eh).
> Ideally these also would be things we can refine or build on over time, starting with a mediocre
> low-effort g-mod level and refining it into something more.

Answers to my questions:
- Style: "source-like is my favoiret, with the n64/ps1 low-poly a close second that I could
  definitely come to love if I thought about some good ideas"
- Play: "walk and look, perhaps with light interactivity eg a few buttons or light switches. dont
  need gmod style physics really."
- Involvement: "I think ideally it'd depend and I could specify the level of vision. I could imagine
  asking for one and not wanting to know what it looks, except to see perhaps a piece or two of
  concept art, but I could also imagine wanting to build an overall experience. [...] If there are
  massive 10x wins that would only pay out in use cases reasonably different from this, I'm open to
  taking them too."
- CPU: "youre welcome to use what of my cpu you can get, reserving a bit for normal usage and other
  agents. No need to be too too conservative"

My reading (not the user's words): Source-like first, PS1/N64 second; walk-and-look with switches and
buttons, no physics sandbox; the amount of check-in is a per-level parameter ("vision level").

## Design

### 1. Level = modules + environment + touches
- **Module**: a finished small scene in `assets/shared/modules/<style>/<name>.tscn`: geometry, materials
  from the style palette, fixtures (within a light budget), dressing from prefabs, room tone
  (`AmbientZone`), footstep surface, `Indoors` volume, two shot markers and one waypoint per socket.
  Authored once with care; measured once (`perf`, recorded in its catalogue entry).
- **Socket convention** (fixed here so module and tool builders agree):
  - Module root at its own origin, floor at y = 0, all positions on a 0.5 m grid.
  - A socket is a `Marker3D` child named `Socket<Name>` placed on the centre of the doorway's
    **outer** wall face at floor level, with −Z pointing **out** of the module, and metadata
    `socket_kind`: `door` (opening 1.0 × 2.1), `wide` (1.8 × 2.1), `open` (full-width, for corridors
    and outdoor pads; `socket_width` gives the width), `stair_up` / `stair_down` (floor level differs
    by the module's stated rise).
  - Each module owns its own walls and opening; two connected sockets coincide (positions equal,
    −Z opposed), so the wall between rooms is two module walls back to back. An unconnected socket is
    closed by a `SocketCap` prefab (a blank door or wall plug) that the assembler adds.
  - Root metadata: `footprint` (AABB), `style`, `tags`, `lights` (count), `frame_ms` (measured alone).
- **Environment preset**: one resource bundling look, sky/weather, fog, exposure, outdoor ambience and
  default footsteps; chosen when the level is created and not changed mid-build.
- **Touches**: the level's own additions on top (a note, a sign, concept-specific props, one custom
  space built with the ordinary kit if the idea needs it).

### 2. Tooling (`tools/wander/`)
- `wander catalog [--style s]`: prints the compact catalogue (modules, prefabs, props, environments:
  name, size, sockets, tags, one line each) and writes thumbnail contact sheets. The catalogue file
  is generated, never hand-edited, and is what a quick builder reads in place of RECIPES.
- `wander scaffold <slug> <layout file>`: reads a short layout (modules, which socket joins which,
  environment, title), solves transforms, refuses overlaps and mismatched sockets, and **writes
  `place.tscn` once** with module instances, caps, Spawn, waypoints and shot markers. After that the
  scene is hand-edited as usual (golden rule 8 holds: data in the scene; the tool is a one-time
  scaffold, re-runnable only with `--force`).
- `wander lint <slug>`: static checks without rendering where possible: socket gaps, overlapping
  footprints, lights reaching each shot view against a budget, props without colliders on the route,
  markers off the floor; plus one cheap render pass for too-dark / blown-out views (histogram).
- Lane wait is logged per run so queueing can be seen.

### 3. Prefabs and palettes
`assets/shared/prefabs/<style>/`: the parts every arctic wing rebuilt (RETROSPECTIVE §3): glazing
bay, door + frame + leaf, kitchen run, bed/bunk, pipe/vent/conduit runs, sign/poster quad, beacon,
cladding panel, desk and seating sets, lamps; harvested from the arctic wings and night-office where a
good one exists, otherwise built. One palette of about 12 materials per style in
`assets/shared/palettes/<style>/`, replacing ad-hoc local copies for quick levels.

### 4. Styles
- **source** (first): the current look and kit. Modules harvested from night-office and the arctic
  wings where they generalise (office, corridor, boot room, bunk room, kitchen/commons, library bay,
  plant room, stairwell, cave passage, hut, outdoor pad), plus new generic ones.
- **ps1** (second): a render mode (low internal resolution, nearest filtering, vertex snapping, affine
  textures, dither, vertex or unshadowed lighting, distance fog, no SSAO/volumetrics) switched by the
  environment preset, and a module set built from CC0 low-poly packs chosen by
  `docs/fast-levels/ASSET_SURVEY.md`. Module, socket and tool conventions are shared with `source`.

### 5. Light interactivity
Extend what `places/kit-interact` already has only where missing: light switch driving named
`Fixture`s, button/lever firing a target (door, lift, sound, light group), key + locked door, note.
Each as a prefab with a one-line catalogue entry. No physics props.

### 6. The quick-build recipe (`docs/fast-levels/QUICK.md`, ≤ 10 KB)
- One builder, one place, 2–6 modules plus touches; no orchestrator, no parallel wings.
- "Vision level" set by the user per level: `surprise` (no check-ins; one or two concept images are
  made and shown at the end with the level), `pick` (3–4 concepts and a plan sketch, one feedback
  round, then build once), `directed` (the existing AGENTS.md workflow).
- Reads only QUICK.md and `wander catalog` output; never RECIPES.md or AGENTS.md in full.
- Fixed order: idea → (concepts) → layout file → `scaffold` → `lint` + `walk` → touches → one
  `shots` → fix list → final `shots`, `walk`, one `perf`. Budget: about 15 render runs in total,
  `--draft` by default, read `sheet.png` and `ab.png`, open full-size frames only at the end.
- No new kit code, no new generators, no local material copies. If something is missing, note it in
  `docs/fast-levels/GAPS.md` and work around it.
- Sessions stay small: a lean launch (minimal tools, no MCP servers) to cut the 61k baseline; the
  recipe says when to hand off to a fresh session.
- Refinement later is ordinary work on the same `place.tscn`: replace a module instance with a
  bespoke room, add touches.

### 7. Keeping RECIPES useful
`docs/RECIPES.md` (127 KB) is split into a short index plus topic files under `docs/recipes/`; wing
build logs move to `docs/recipes/arctic-*.md`. AGENTS.md points at the index. Content is moved, not rewritten.

## Work packages and ownership (no package edits another's paths; nobody edits `places/arctic-station*` or `places/as-*`)
| # | package | owns | depends on |
|---|---|---|---|
| A | Tooling: catalog, scaffold, lint, lane-wait log | `tools/wander/`, `core/harness/` | socket convention above |
| B | Source prefabs + palette | `assets/shared/prefabs/source/`, `assets/shared/palettes/source/` | — |
| C | Source modules (two builders, split interior / exterior+underground) | `assets/shared/modules/source/` | B for dressing (start with what `assets/shared/` has), convention |
| D | Environment presets | `assets/shared/environments/`, `core/look/` additions | — |
| E | Interaction prefabs | `assets/shared/prefabs/interact/`, `core/kit/` additions for it | — |
| F | QUICK.md, RECIPES split, lean launcher | `docs/`, `tools/quick/` | A's command names |
| G | PS1 render mode + packs + modules | `core/style/ps1/`, `assets/ps1/`, `assets/shared/modules/ps1/` | asset survey; convention |
| H | Proof levels: three fresh quick builders, one idea each (two source, one ps1), each measured (tokens, wall-clock, render runs) and each writing its gaps | `places/<new slugs>/`, `docs/fast-levels/GAPS.md` | A–G |
| I | Gap round: fix what H found, then a second trio of proof levels | as above | H |

Concurrency: at most four builders rendering at once (two render lanes; the user's CPU is shared).
Packages B–E render thumbnails and a few shots each, not perf; `perf` only once per module, batched
by one agent at the end of C.

## Success measures
- A proof level is walkable (`walk` all ok), has no lint errors, and holds its frame-time budget.
- Measured cost per proof level: cost-weighted tokens (same weights as the retrospective), wall-clock,
  render runs; target ≤ 22 M units and ≤ 2 h; report the actual figures whatever they are.
- A fresh-eyes reviewer (no context) rates each proof level's sheet against "would a person enjoy ten
  minutes here?" and lists the three worst things; those feed package I.

## Risks I see
- Modules that look samey when recombined; mitigated by palette/environment variation and touches.
- Socket convention flaws discovered after modules exist (convention fixed above; A builds the
  solver first with two stub modules and reports problems before C produces many).
- The whole working tree is uncommitted (the user asked for no commits during the arctic build); a
  checkpoint commit before this work would make mistakes recoverable. Needs the user's say-so.
- PS1 mode touching shared rendering settings and changing the look of existing places.

## Revision after Codex critique (round 1, 2026-12-07)
Codex would not start the plan as written; its main point: prove the cheap path first, then build
only what the proof shows is missing. Accepted, with the user's wish to use tonight's budget:

**Order now**
0. **Baseline proofs first (running):** two lean single-builder levels (Sonnet, `tools/quick/launch.sh`,
   `QUICK.md` v0, existing parts only, hand-authored scene, 15 render runs), fully timed and costed.
   Preparation cost and per-level cost are recorded separately.
1. **Spike, one builder, before any module production:** one baseline environment; three modules
   (framed-door room, corridor, outdoor pad) plus a stair landing; prove a framed join, a rotated
   repeat of the same module, a cap, an elevated socket, and one mixed indoor/outdoor assembly with
   an assembled-sightline `perf`. The join spec comes out of this spike, not from this document:
   exact authored socket transforms (no forced 0.5 m grid), who owns casing/leaf/cap, clear passage
   size, tolerance. Stairs are ordinary sockets at another height.
2. Only then: modules, prefabs and tooling, sized by what the baseline proofs' GAPS files show.
3. PS1 is deferred until one source round-trip (proof → gaps → kit → second proof) has been measured;
   asset research and downloads for it may proceed since they cost little.

**Design corrections**
- Module scenes have a plain `Node3D` root (never `Place`), carry no WorldEnvironment/Weather, and
  `Indoors` only where they are indoors. The place owns environment and weather.
- Module markers are **inert anchors** (`kind = anchor`, or plain Marker3D with metadata). The scaffold
  writes the place's own uniquely named shot markers and one ordered route with waypoints inside
  rooms; capped exits get none.
- After scaffolding, `place.tscn` is the only authority; caps and anchors are children of their
  instance. The layout file is kept for reference only. One refinement trial is part of the proof:
  copy a shared module into the place, repoint one instance, change it, keep route and views valid.
- Lint shrinks to what is cheap and certain: socket compatibility, conservative bounds overlap,
  broken references, duplicate marker names; everything else advisory. `walk` and `shots` remain the
  physical and visual evidence. No histogram render, no "lint clean" gate.
- Frame time: budget stated as Intel UHD 630, 1600×900, medium, off-screen `perf`, ≤ 40 ms on the two
  worst views of the assembled level. Per-module timings are reference notes, not a budget.
- Cost: 22 M weighted units is a provisional proxy, not the subscription meter. Each proof records
  tokens by type, API calls, wall-clock including queueing, and render runs; the user's meter reading
  before and after a proof is the real check when they can give it.
- Interactivity starts with ungated exploration: switches and buttons wired by relative path inside
  a module (shared groups would cross instances). Keys and locked doors wait until `walk` can verify them.
- Proof review reads the walkthrough frames as well as the sheet, and asks whether the place
  delivers its idea, not a fixed duration.
- QUICK.md is an explicit exception recorded in AGENTS.md (one paragraph), allows targeted recipe
  lookups and bounded local material copies. Measured lean launch: 17–20k tokens against 57k.
