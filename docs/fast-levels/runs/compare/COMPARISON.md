# Quick levels: baseline (v0) against round 2 (modules + QUICK.md v1), 2026-12-07

Sheets: `motel.png`, `island.png`, `house.png` in this folder (`make_compare.sh` rebuilds them).
Per-level stage tables: `docs/fast-levels/runs/<slug>/summary.md`.

**Result.** With modules and the v1 guide, one cheap Sonnet build ($0.40–1.27, 10–24 min) scores
6/10 with a fresh Opus reviewer. The baselines got 4–5/10 even after two polish passes ($2.00–2.26).
Further review-and-polish passes on round-2 levels did not move the score: 6 → 6 on all three Source
levels, and 6 → 5 on the PS1 one. They cost $0.6–1.2 and 10–30 min each.

## Cost table

| level | stage | wall-clock | API $ | weighted units | render runs | score | final walk |
|---|---|---|---|---|---|---|---|
| q-motel (v0) | build | 7.3 min | 0.48 | 0.23 M | 6 | 4 | ok |
| q-motel (v0) | + 2 polish passes | 25 min | 2.26 | 0.96 M | 19 | 5 | ok |
| **q2-motel** | build | 9.6 min | 0.40 | 0.19 M | 9 | 6 | |
| **q2-motel** | + 2 passes + final review | 30.5 min | 2.08 | 0.88 M | 19 | 6 | 2/2 ok |
| q-island (v0) | build | 9.6 min | 0.75 | 0.38 M | 7 | 5 | ok |
| q-island (v0) | + 2 polish passes | ~30 min | 2.00 | 0.86 M | 17 | 5 | ok |
| **q2-island** | build | 24.1 min | 1.13 | 0.71 M | 16 | 6 | |
| **q2-island** | + 2 passes + final review | 35.6 min | 2.89 | 1.45 M | 25 | 6 | 7/7 ok |
| **q2-house** (new idea) | build | 18.9 min | 1.27 | 0.78 M | 16 | 6 | |
| **q2-house** | + 2 passes + final review | 50.5 min | 3.43 | 1.80 M | 33 | 6 | **3/6: porch stuck, stair + attic no path** |
| **q2-house-ps1** (same idea, PS1) | build | 14.1 min | 0.65 | 0.36 M | 9 | 6 | |
| **q2-house-ps1** | + 2 passes + final review | 39.5 min | 2.77 | 1.29 M | 25 | 5 | 6/6 ok |

- **Score:** a fresh Opus reviewer that sees only the idea and the images (sheet, walk sheet, plan,
  up to 3 full frames) rates "would a person enjoy ten minutes here", out of 10. The build score is
  the pass-1 reviewer's. Baseline scores came from the same prompt (`ratings/`, $0.22–0.37 each, not
  in the table). One rating per state: a one-point difference is within reviewer noise.
- **Dollars** are Claude Code's own API-equivalent `total_cost_usd`. **Weighted units** use the
  retrospective's weights (input + 1.25 cache write + 0.1 cache read + 5 output) and carry no model
  price, so an Opus review unit costs more money than a Sonnet unit.
- **Render runs** count `wander shots|walk|perf` commands, including failed ones. Two builds used 16
  against a cap of 15.
- **Kit state:** the motel and island builds saw 32 modules; both house builds saw 40 (the
  `cur_*`, `road_*` and outdoor round-2 sets were landing during the runs; see each `settings.txt`).
  The motel and island ideas were also the briefs for the `road_*` and outdoor module sets, so
  those two comparisons favour round 2; `q2-house` is the fairer test.

## Frame time (Intel UHD 630, 1600×900, medium, off-screen `perf`, last run of each level)
| level | environment | views (median / p95 ms) |
|---|---|---|
| q2-motel | night_rain | spawn 28.3 / 31.8; room 31.8 / 38.4 |
| q2-island | foggy_island | spawn 29.0 / 33.7; study 33.5 / 43.9 |
| q2-house | dusk | spawn 39.1 / 43.3; hall looking out 49.9 / 61.0 (over the 40 ms budget) |
| q2-house-ps1 | ps1_dusk_meadow | hall 15.0 / 16.3; living room 7.1 / 8.3 |
These are not settled: the showrooms measured 40–55 ms under `interior_night` against 29–31 ms
under `night_rain`, and the cause is still being looked for. Dusk's sun shadows looking out of a
door are the known expensive case (OUTDOORS.md).

## Reading
- **Where the money goes.** The kit, not passes. Modules plus the outdoor kit turned a $0.40–1.27
  Sonnet build into something better than $2+ of polish on a hand-built level. Every round-2 reviewer
  complaint after pass 1 is about parts the kit lacks: box cars and cone trees at the motel's lot
  edge, coats and dust sheets made of CSG, no low sun through house windows, a plain tower top.
  Builders can't make these well from CSG in a polish pass, so the passes add fixes without lifting
  the whole.
- **Passes.** One pass is worth having: it fixes what is plainly broken (a black void, a jetty with
  no water, a facade-less exterior) for about $0.6–1.0. A second pass bought no measurable gain in
  any level, and in q2-house it spent 17 min on a walk failure it could not fix. Default is now
  `--passes 1` (plus the final review, about $0.25).
- **Builder model.** Only Sonnet was tested as builder. Each build cost $0.40–1.27; an Opus
  builder at a few times the price is the untested lever. It is worth one trial on `q2-house`, where
  the failures (stair navigation, a reading of "sun at dusk") are judgement and debugging, not missing
  parts.
- **Modules against custom work.** Builders used 3–7 modules and copied 3–5 of them into the place to
  restyle. Custom CSG work went into the touches the idea named (signs, cars, coats, sheets), and that
  is what reviewers marked down. More, better props beat more guide text.
- **PS1.** I rebuilt the house idea from scratch with `--look ps1` rather than swapping one preset
  line on q2-house. The swap is a one-line edit that tests nothing about building. A fresh build
  tests the guide's PS1 path end to end and gives a same-idea pair. It built cheaper ($0.65 against
  $1.27, 9 renders against 16) and runs at 7–15 ms against 39–50 ms. It scored the same at build (6)
  and 5 after polish. It also walked cleanly, because it joined the stair at `hall.W` where q2-house
  used `living.W`. The PS1 builder skipped the facade, and pass 1 added hand-laid siding instead.

## Recommended defaults
`tools/quick/make.sh <slug> "<idea>"`: Sonnet builder, Opus reviewer, `--passes 1`, final review,
`--vision surprise`, `--look source` (or `ps1` when frame time or a lo-fi mood matters).
Expect about 25–35 min and $1.3–2.5 per level.

## What "10% of a week" affords
The usage meter is not in the logs, so two conversions:
- **Weighted units:** the plan's target is 22 M units for a tenth of a week. A recommended run is
  about 0.9–1.3 M units (build plus one pass plus review), so about **17–24 levels**.
- **Dollars:** the arctic build logged at least $753 API-equivalent, and the user put it at about 150%
  of a week, so a week is about $500 and 10% is about $50. At $1.3–2.5 per level that is about
  **20–35 levels**, or about 40–120 build-only levels.
Both say the same thing: cost is no longer the constraint. Render-lane time (two lanes, shared) and
the user's attention are. Spending the budget on one level would mean Opus building and Opus
reviewing a level several times larger, or kit work (the props above) that every later level reuses.
