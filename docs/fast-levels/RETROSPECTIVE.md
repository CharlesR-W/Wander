# Arctic station: a measured retrospective

Written 2026-12-07 by a read-only research agent. Sources: the 30 Claude Code sessions in
`~/.claude/projects/-home-crw-Programming-Wander/` that built `places/arctic-station`, plus their
74 subagent sidechains, 80 Codex sessions on this repo (12-06 and 12-07), `docs/arctic-prep/`,
`docs/RECIPES.md`, `places/arctic-station/brief.md`, the `_shots/` run folders and `git status`.
Times are UTC. The scripts are in this session's scratchpad. Anything marked *est.* is a judgement
and was not measured.

**How cost is measured.** Token counts come from the `usage` field of each API response.
"Cost-weighted units" use list-price ratios relative to fresh input: cache read ×0.1, cache write
×1.25, output ×5. That is the right scale for comparing activities against each other. It is not a
dollar figure and it is not the subscription meter. Claude Code's own `cost-state` records add up to
$753 of API-equivalent spend. That is a lower bound, because those records appear to reset when a
session compacts.

## The five findings that matter most

1. **The cost is long sessions with very large contexts, not the writing.** Cache reads were 1.49
   billion tokens, about 68% of the cost-weighted total. Output was only 7.8 M tokens. A wing
   builder made 300–670 API calls at a mean context of 200–230k tokens, and about 60k of every call
   was fixed harness overhead before any Wander docs were read. Writing scenes and kit code through
   Edit/Write was under 3% of cost.
2. **The render, look and fix loop is the main activity.** Agents ran 1,230 foreground
   `shots/walk/check/perf` commands and opened 1,637 images. Each dev place took about 100 render
   runs (57 to 228), and the assembly took 198 more. Renders, image reads and checks were about 34%
   of cost-weighted tokens. Agents spent 43.5 h blocked on render commands, which is 49% of all
   active agent time. Most of that was queueing on the two lanes: median `shots` took 78 s against
   10–40 s when the lanes are idle.
3. **Design was discovered by building, so most wings were built several times.** 44 of the 129
   orchestrator follow-ups relay user design feedback (34%), and 5 more correct the orchestrator's
   own misreadings. Five wings went through 4–6 versions (far room, library arms, library centre,
   observatory, cavern) and the rail line was built twice. Wings the user redirected cost 100–228
   runs; wings built once cost 57–82. Redesign is *est.* 30–40% of the effort.
4. **Splitting into 11 parallel wings plus an orchestrator and an assembly created a coordination
   tax of about a third.** That covers the orchestrator (6.5% of cost), assembly (7.2%), shared-kit
   changes pushed to running wings (*est.* 8–10%), interface mismatches between wings (*est.* 6–8%),
   and lighting retunes because dev places used a different look from the master place (*est.*
   6–8%). There were also 25 near-duplicate broadcast briefs and at least 14 wrong or contradictory
   relayed instructions.
5. **Little was reused, and much new kit was built that little used.** The 11 wings were generated
   by 11 separate Python scripts with no shared helper, producing 40,149 lines of `.tscn`. The
   wings carry 192 local materials against 38 shared ones. Doors, glazing walls, kitchens, beds,
   pipes and signage were hand-built in each wing. Separately, 26 new kit scripts (7,447 lines) were
   written, and about half of those lines serve one or two wings (`ice_formation.gd`: none).
   `RECIPES.md` grew from 2.9 KB to 127 KB (about 32k tokens) and most of it is wing-specific
   history.

Context: the user asked for this scale ("go nuts with the subagents", a base that "takes a good while
to get around"), so part of the spend was a deliberate choice, not waste. A quick level per
AGENTS.md (2–5 spaces) is already 3–5× smaller in scope before any of the changes below.

---

## 1. Tokens and wall-clock

Totals across 30 top-level sessions: cache read 1,487 M, cache write 25.2 M, output 7.8 M, fresh
input under 0.1 M. Cost-weighted total: 219 M units. The 74 Claude subagent sidechains, mostly
image reviews and critique wrappers, add 64 M cache read and 0.65 M output, about 3%. The 80 Codex
sessions (separate quota) used 64 M input (60 M of it cached) and 0.28 M output.

Wall-clock: the concept session started 12-06 06:02 and the orchestrator's last message was 12-07
17:14, about 35 h. That includes a 7.9 h stretch (08:06 to 15:58 on 12-06) when the laptop was
asleep overnight and nothing ran. Summed across sessions, agents were active for 88.7 h (gaps over
15 min excluded) over 242 h of session wall time.

### By role

| group | sessions | cost-weighted share | active h |
|---|---|---|---|
| wing builders (11 wings incl. 4 far-room passes) | 13 | **64.1%** | 53 |
| kit builders (first pass + second pass + IceCavern) | 10 | 16.2% | 15 |
| assembly | 1 | 7.2% | 8.4 |
| orchestrator (Fable 5.2, compacted 4×) | 1 | 6.5% | 8.4 |
| concept + master plan | 2 | 2.7% | 1.2 |
| render-throughput harness fix | 1 | 1.9% | 1.6 |
| sound audit + music pilot | 2 | 1.5% | 1.5 |

The most expensive single sessions were tunnel + observatory (10.1%), L-2/airlocks/cavern (9.2%),
library trunk (8.4%), assembly (7.2%), library centre (7.0%), orchestrator (6.5%) and crossing (6.2%).
The five largest each ran 450–670 API calls and compacted 3–5 times.

### By activity

Each API response is attributed to the tool calls it made, split evenly across them.

| activity | cost-weighted share | notes |
|---|---|---|
| other Bash: grep/cat/ls over scenes and code, inline Python | 34.8% | 1,475 greps (365 over 2–7k-line generated scenes, 222 over kit code); 375 inline-Python scene rewrites; 223 generator-script runs; 113 PIL image measurements |
| reading images (`Read *.png`) | 13.6% | 1,637 image reads |
| `wander shots/walk/plan` | 9.4% | |
| reading docs (AGENTS, RECIPES, briefs, plans) | 8.3% | about 200k characters of docs read per wing builder, re-read after compactions |
| `wander check` | 7.8% | |
| engine/harness debugging (logs, Godot, report.json) | 5.7% | |
| text-only turns (planning, reports) | 5.7% | |
| orchestration (thread sends, waits) | 3.6% | |
| `wander perf` | 3.1% | each run also takes every render lane |
| asset search/get/info | 2.1% | |
| subagent critique and review | 1.1% | plus about 3% in their own sidechains; cheap |
| Edit/Write of scenes, kit and docs | 3.0% | the actual authoring |

Grouped: the render and look loop (renders, checks, perf, image reads) is about **34%**. Navigating
large generated scenes and code with grep/cat/Python is about **30%** *est.* (most of "other Bash").
Docs are 8%, debugging 6%, orchestration 4%, critique 1–4%.

### Render lanes

1,230 foreground render commands blocked agents for **43.5 h** in total.

| command | n | median | p90 | total |
|---|---|---|---|---|
| shots | 314 | 78 s | 243 s | 9.5 h |
| perf | 162 | 117 s | 391 s | 9.6 h |
| check | 227 | 35 s | 170 s | 4.6 h |
| shots --draft | 175 | 28 s | 212 s | 5.7 h |
| check+shots | 104 | 112 s | 346 s | 4.8 h |
| walk | 93 | 81 s | 261 s | 2.9 h |

Nominal times with idle lanes (AGENTS.md: shots 10–40 s, draft about 5 s) put the unqueued total
near 9 h, so **about three quarters of render time was waiting in the queue** (*est.*). The worst hour
(12-06 17:00, 13 builders) had a median of 261 s per command. Waiting costs no tokens, since a
blocked call makes no API requests, but it costs wall-clock time and causes idle turns and pings.

Outcomes: walk failed 46 of 179 times (26%), mostly `no_nav_path` legs and two harness regressions.
`check` errored about 4% of the time, and `shots` 3%.

## 2. Recurring failure classes

Counted from all 129 orchestrator follow-ups and 34 delegations (`failures.md` in the scratchpad has
indices and timestamps). Shares of effort are *est.* and overlap.

| class | rounds (messages / re-dos) | wings hit | share of effort (*est.*) |
|---|---|---|---|
| User taste found by looking at renders (design redirects) | 44 msgs, 6 redesign docs (CENTRE_V2/V3, OBSERVATORY_V2, CAVERN_V2, LIBRARY_V4, RAIL_V2), 3 far-room rebuild tasks | far room ×4, library ×5–6, centre ×5, observatory ×6, cavern ×5 + 5 room concepts, rail ×2 | **30–40%** |
| Intel GPU / harness / engine quirks | 21 msgs + a dedicated throughput task. Clearcoat NaN "blob" (first blamed on reflection probes, which were then turned off in the library on a wrong theory); Vulkan surface lost in the presenting lane, so **every perf number was 10–22 ms too high until hour 26**; Forward+ cluster limit; probe capture order; Recast overflow on a 400 m snowfield | all | 12–15% |
| Frame time over budget, found late | 23 msgs; four different perf rules sent within 50 min; 72 perf runs in assembly; region hiding built and measured at about 0 gain | assembly, library, weather | 8–10% |
| Shared-kit changes after wings started | weather-kit adoption broadcast to 6 wings; kit second passes ran in parallel with wing builds | 6+ | 8–10% |
| Interfaces between wings and the master plan | 18 msgs. Rail heights rebased −2.1176 m 30 min after "they stay"; nave 8.0 → 6.8 → 3.34 m, re-matched across three wings; override hacks at assembly | crossing, library, centre, tower, far room | 6–8% |
| Lighting retunes | 27 msgs, in two bursts: the weather look (18:57–19:06) and assembled-place differences (06:13–06:42) | all | 6–8% |
| Orchestrator-initiated quality passes | 17 msgs ("second pass, all wings"); one overridden by the user 13 min later | all | 5–7% |
| Late-added scope (sound, sturdier furniture) | 9 sound briefs + 2 tasks, with stale coordinates; armless chairs replaced in 6 wings | all | 4–6% |
| Walk / navmesh | 9 msgs; mostly harness faults (a concurrent `harness.gd` edit broke another builder's walks) | cavern, crossing-v2 | 3–4% |
| Builders ending turns early or not reporting | 4 nudges, 3 missing reports | — | ~1% |
| Wrong or contradictory relays | 14 listed, e.g. a misread of the library-centre direction; "end the ride in a clear spell with warm lights" against the brief; three cavern-room directions in 25 min; 7 unverified builder diagnoses passed on | — | 3–5% |

## 3. Built repeatedly that a prefab would have covered

| component | shared node existed? | wings that built their own |
|---|---|---|
| Window wall / glazing bay | only `glass_vault` (library and centre) | **7** (commons `cm_storm_glass.gd`, L-1 skylight, far room, arrival, cavern, observatory, tower) |
| Hinged door with frame | `door.gd` + `door_slab` | about 118 door-named nodes against about 11 `door.gd` uses: **most wings** |
| Kitchen counter, sink, kettle station | no | **4** (commons, far room, arrival, library centre) |
| Bed / bunk | no | **3** (L-1, library centre, far room) |
| Pipes / vents / conduit | no (only Room trim) | **4** (cavern, L-1, commons, tower) |
| Signs / posters | partly (`art/signage`) | **4** (commons 31 nodes, tower, arrival, L-1) |
| Chairs / tables / sofas | yes, from mid-12-06 | commons made 4 local props (built before the set existed); library made 2 that nothing uses; 5 wings use 8 different seat sources |
| Bookshelves | yes, `shelf_run` | 3 of 9 book-holding wings rolled their own (commons, far room, tower) |
| Exterior beacons | `fr_beacon` (from the far room) | crossing-v2 built its own rig; beacons redone twice in assembly |
| Ice props | yes (large) | 4 wings hand-built frost/ice props; `ice_formation.gd` is used by none |
| Station hull / cladding | no | every wing built its own envelope from CSG (2,000+ boxes) |
| Materials | 38 shared | **192 wing-local `.tres`**, including 7 concretes, 7 steels, 7 snows, 13 oaks, 14 glasses |

Reused well: `fixture` (about 220 uses), `snow_drift` (about 96), `steel_stairs` / `railing` /
`walkway`, and `shelf_run` (library 120, observatory 27). These existed before the wings started.
Where a prefab was ready first, wings used it. Where it arrived later, they built their own.

## 4. Fixed context overhead

| measure | value |
|---|---|
| context on a builder's first call (system prompt, tools, global CLAUDE.md, AGENTS.md) | **about 61k tokens**, every session |
| context after the initial doc reads (median of 30 sessions) | about 155k (range 63–351k) |
| mean context per call, wing builders | 200–230k |
| context ceiling reached before compaction | about 366k, hit by 14 sessions (3–5 compactions each in the big wings) |
| doc characters read per wing builder over its life | 170–235k (≈45–60k tokens; RECIPES re-read after compactions) |
| `RECIPES.md` | 127 KB, about 32k tokens, 1,382 lines, 41 headings; was 2.9 KB at the last commit. The largest sections are wing logs (ice kit 12 KB, observatory 12 KB, polar 9 KB, L-1 8 KB) |
| `AGENTS.md` | 19 KB (was 15 KB) |
| arctic-prep docs a wing builder was pointed at | COMMON 6 KB + WING_BRIEF 10 KB + MASTER_PLAN 73 KB + brief.md 32 KB |

*Est.*: about 60k of harness baseline plus 40–70k of Wander docs comes to 100–130k of a 210k mean
context. That makes **roughly half of every call's cache read fixed overhead rather than work**, or
about a third of the total cost-weighted spend. The harness baseline (T3 + MCP tool schemas + global
instructions) is larger than all of Wander's docs combined.

## 5. Iterations per space, and which stage took longest

| place | runs (shots/draft/walk/perf) | redesigns |
|---|---|---|
| as-tower | 57 | 3 passes, no user redirect |
| as-commons | 70 | 2 rounds |
| as-arrival | 79 | 1 pass + polish |
| as-l1 | 82 | 2 relights |
| as-library-centre | 100 | 4 rebuilds |
| as-far-room (+ v2) | 116 | 5 versions |
| as-cavern | 109 | 2 + room concepts |
| as-observatory | 133 | 5–6 versions |
| as-library | 163 | 6 passes |
| as-crossing + v2 | 56 + 228 | rail rebuilt |
| arctic-station (assembly) | 198 (72 of them perf) | — |

Median about **100 runs per dev place**, roughly one every 7–10 min of that place's wall time.
Wings built once took 57–82. Blockout (runs before the first perf, or to the second good walk) was
about 4–28 runs, typically about 9. The run folders carry no stage labels, so the split is *est.*:
blockout 10–15%, **light + dress 35–45%**, perf and fixes 10–15%, **user-directed rebuild and
polish 30–35%**. Light + dress was the longest stage in a single pass. Across the whole build,
rebuilds were the largest single block.

## 6. Ten changes for a quick, low-polish level, ranked by expected saving

The baseline is this build's cost profile. The savings overlap, so they don't add up. The target,
"a tenth of a week", is about 22 M cost-weighted units, about what **two mid-sized wing-builder
sessions** cost here (L-1 was 10 M, commons 9.7 M).

1. **One builder, one place, 2–4 spaces: no orchestrator, no parallel wings, no assembly.**
   Evidence: the coordination tax (orchestrator 6.5%, assembly 7.2%, kit adoption, interfaces,
   cross-place relighting, 25 broadcasts, 14 bad relays) totals *est.* 30–35%. Saving: about a third
   of cost, and most of the queueing. Evidence strength: strong for the shares that were measured;
   the per-class figures are estimates.
2. **Settle the design before building, with cheap pictures and one feedback round.** Show 3–4
   concepts plus a top-down plan sketch, take the user's notes once, then build once. Later notes
   become a short polish list, not rebuilds. Evidence: 34–38% of follow-ups were redirects; redirected
   wings cost 1.5–3× the runs. Saving: *est.* 25–35%. Caveat: the user said they discover taste by
   looking, so some of this is irreducible. A quick mode should say up front that it gives one
   feedback round.
3. **Short sessions with a small context.** Give quick mode a ≤10 KB guide in place of RECIPES (an
   index of prefabs and looks, not history). Start a fresh session per space or per stage, with a
   one-page handoff, and don't let sessions grow to 200–360k. Launch builders with a minimal tool
   set, since the 61k baseline is mostly harness. Evidence: cache reads are 68% of cost; mean
   context is 210k; overhead is about half of it. Saving: halving mean context saves *est.* 30% of
   cost on its own.
4. **A prefab library for the things every wing rebuilt, plus a shared material palette per look.**
   Glazing bay, door + frame + leaf, kitchen/kettle station, bed, pipe run, sign quad, beacon rig,
   hull/cladding panel. One palette of about 12 materials per look instead of 192 local ones.
   Evidence: §3; reuse was high wherever a prefab existed in time. Saving: most of "dress" (35–45%
   of runs). *Est.* 15–25%, plus quality consistency.
5. **A render budget and a batched look loop.** Batch several changes per render, use `--draft` by
   default, look at `sheet.png` and the A/B (one image), open full-size frames only at milestones,
   and cap about 15 runs per space. Evidence: about 100 runs per place, 1,637 image reads, 34% of
   cost in the loop, PIL measurement scripts on top. Saving: *est.* 15–20%.
6. **No new kit code in quick mode.** Build only from existing kit, prefabs and CC0 assets. Kit work
   is a separate, deliberate project. Evidence: kit builders were 16% of cost; 7,447 new kit lines,
   about half used by one or two wings, one script unused; kit second passes ran while wings were
   building. Saving: *est.* 10–16%.
7. **Look presets that include weather, fog, exposure and room tone, chosen at `wander new` and never
   changed mid-build.** Evidence: the clear-day → blizzard switch hit 6 wings; dev-place vs
   master-place look differences caused the 06:13–06:42 relight burst; sound bolted on afterwards
   with stale positions. Saving: *est.* 6–10%.
8. **Perf: one trusted measurement at the end, plus a static light-count rule while building.** Have
   `check` warn when more than N lights reach a view, since per-pixel light count was the measured
   cost. Evidence: perf numbers were 10–22 ms wrong until hour 26; 162 perf runs plus 72 in assembly;
   four perf policies in 50 min; final views still 43–46 ms against about 33. Saving: *est.* 5–8% of
   cost, plus whole-lane stalls. (The lane bug is now fixed per AGENTS.md, so part of this is already
   banked.)
9. **One small shared scene-authoring helper, kept in the repo, or hand-authored `.tscn` from
   prefabs.** Today it is 11 private generators that emit 2–7k-line scenes agents then grep and patch.
   Evidence: 1,475 greps (365 over generated scenes), 375 inline-Python scene rewrites, three
   generators lost in scratchpads, 40k scene lines. Saving: *est.* 5–10% (part of the 35% "other
   Bash" bucket). Evidence strength: medium. The bucket is large, but which part is avoidable is a
   judgement.
10. **Keep the render queue out of the way: at most 2 concurrent builders, or fix lanes before
    fanning out.** Evidence: 43.5 h blocked, about ¾ of it queueing; the worst hour had a 261 s
    median. Saving: mostly wall-clock (*est.* 30–50% of a build's elapsed time), little token cost.
    With change 1 this largely disappears.

Not worth cutting: cross-model critique and fresh-eyes image reviews. Together they were about 1% of
the builders' spend plus about 3% in sidechains, and they caught real problems. Concept art was 2.7%.

## 7. What I could not measure

- **Usage-meter share.** The subscription's weekly meter isn't in the transcripts. Cost-weighted
  units and the $753 `cost-state` figure (a lower bound) are proxies. Fable 5.2 (orchestrator, render
  fix) and Opus 5.5 are mixed in the same units with no price difference applied.
- **Codex side.** 80 Codex sessions on this repo were counted (64 M input, mostly cached; 0.28 M
  output), but they were not attributed to tasks. The T3 delegations' own Codex children may not all
  be in `~/.codex/sessions`.
- **Activity attribution is by tool call.** Thinking and text in the same response are charged to
  its tools. "Other Bash" mixes navigation, generator runs and measurement.
- **Failure-class shares** are estimates from the orchestrator's message record, not from builder
  time. Builders also hit and fixed problems the orchestrator never heard about.
- **Stage split** is an estimate: run folders have no stage labels, and `brief.md` logs carry dates
  without times.
- **Queue wait** is inferred from command latency against nominal times. The harness doesn't log time
  spent waiting for a lane.
- **The 7.9 h gap on 12-06 morning** lines up with the user closing the laptop lid (08:42 "laptop
  slept") and is excluded from active time. One analysis called it an API stall. The evidence favours
  sleep.
