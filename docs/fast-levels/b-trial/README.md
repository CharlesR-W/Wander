# Trial B: catalogue rooms + AI-generated set pieces (2026-12-28)

Two wings of the arctic station (commons, library) rebuilt from the existing specs with a coarser,
faster pipeline, to measure how much cheaper a wing gets when small loose objects and render-driven
redesign are cut. Lighting, sound and the join between wings were out of scope.

## The pipeline

1. **Plan** (one Opus session): per-wing brief listing rooms as catalogue modules or kit brushes, and
   furniture as a short list of *set pieces* (a table with its chair and mugs fused in), not loose props.
   `plan/` here holds the briefs used.
2. **Generate set pieces** (`tools/gen3d/`): GPT-image concept → TRELLIS.2 on Modal → GLB, about 27k
   triangles and 2 MB each. Wrapped into a pack with `./wander kit-wrap assets/gen/arctic-b`.
3. **Rooms** (one session per wing): `layout.toml` + modules, at most 4 picture runs and 3 walks.
4. **Furnish** (one session per wing): `tools/quick/place.py` places pieces by relation (against a wall,
   in a corner, beside, in a row) from `placement.toml`, checks overlaps and clear spots without
   rendering, and writes `furniture.tscn`. Same render limits.

## Results

Cost is the session's reported API-price equivalent. "Weighted units" is the retrospective's measure
(tokens weighted by list price relative to fresh input), so the baseline column is comparable.

| | time | cost | weighted units | picture runs + walks | original build |
|---|---|---|---|---|---|
| commons rooms (Sonnet) | 10.6 min | $2.06 | 1.21 M | 4 + 3 (+1 plan) | |
| commons furnishing, generated pieces (Sonnet) | 4.4 min | $0.63 | 0.33 M | 3 + 1 | |
| **commons total** | **15 min** | **$2.69** | **1.5 M** | **8** | 9.7 M units, 70 runs |
| library rooms (Opus) | 27.7 min | $7.34 | 2.25 M | 1 + 3 | |
| library furnishing (Opus) | 12.9 min | $3.10 | 0.88 M | 2 + 3 | |
| **library total** | **41 min** | **$10.44** | **3.1 M** | **9** | 33.7 M units, 263 runs (trunk + centre) |
| control: commons furnished from existing props only (Sonnet) | 8.3 min | $0.81 | 0.43 M | 2 + 3 | |

One-time costs, not per wing: placement tool $2.35 (7.5 min), generated-piece check $0.23, planning
(one Opus session, 17 min), piece generation (two sessions, 40 min; Modal $2.3–2.6 for 33 pieces
including the test set, of which 27 were usable).

Not comparable one for one: the original also paid for design discovery, lighting, sound and
assembly, and the trial reused its finished specs and kits.

## Quality (independent reviewer, 0–10, 6 = acceptable quick level, 8 = close to the original)

- **Commons with generated pieces: 6.5.** Every room reads; pieces bring their own clutter.
- **Commons with existing props (control): 5.** Empty shelves, no electrical panel or hose cabinet.
- **Library: 5.5.** Tunnel and book arms about 7; the centre (pit, north arm, mezzanine) about 3,
  large and nearly empty.

Frame time on the Intel GPU, 1600×900 medium: commons living room 29.7 ms, library west arm 40.0 ms
(measured while the machine was busy, so pessimistic).

## What went wrong, and what it suggests

- **Generated piece sizes are approximate.** Seven of twelve commons pieces needed a hand scale; the
  hose cabinet is still about twice life size. Fix: store a target height per piece in the pack and
  scale at wrap time, so the builder never sees a wrong size.
- **Facing is inconsistent** (generated pieces mostly +Z, some turned 90°; shared props mixed). The
  library builder read mesh files to work it out. Fix: record the front in the pack once.
- **Rooms failed walks for reasons unrelated to furniture**: no ground at the spawn, a closed outside
  door, a 0.15 m step between modules. These used 5 of the 13 walks. Fix: scaffold checks for these
  before any render.
- **Big rooms stay empty.** Thirty-five pieces do not fill a 66 m library centre. Fix: size rooms to
  the furniture budget, or place pieces by density ("one seating group per 20 m²").
- **Two of 23 generated pieces failed twice** (a bench with a coat over it, a plant cluster): thin
  cloth and foliage.
- **Modal's cost was mostly idle and cold-start time**, about $0.03 per piece when warm and $0.09 per
  cold container. Batching everything into one warm run would roughly halve it.
- **Still open in the builds:** commons facade reads as thin frames; library stair B's lower flight
  has a 0.8 m approach; the library back aisle shows untextured shelf backs; one armchair lamp shade
  floats in the commons living room.
