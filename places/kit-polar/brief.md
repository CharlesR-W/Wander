# Kit: polar exterior (testbed)

Testbed for the arctic-station outdoor kit: `Weather` (sky, sun/moon, fog, snow/hail, wind),
`Snowfield`, `SnowDrift`, `Indoors`, and the `polar_*` looks. Not a place to visit.

A white hut (door, one window, warm lamp inside) half buried in drifts on a rolling snowfield.
Shots: ShotArrival (compare `places/arctic-station/concept/r2-arrival-1.png`), ShotDoor
(compare `r2-arrival-2.png`), ShotInside (out through the window), ShotWide.

Render a state: `WANDER_WEATHER=clear ./wander shots kit-polar` (clear, overcast_hail, blizzard,
night; `blizzard>clear:8` renders a transition in progress).

## Status log
- 2026-12-05: built Weather/Snowfield/SnowDrift/Indoors + four polar looks; shots and perf per state.
- 2026-12-06: clear day reworked (steel sky, low glaring sun, crisp far ridge `FarRidge`, spindrift);
  streaks aligned (turbulence off); precipitation crossfades between two layers (no mid-transition
  blobs); Snowfield `holes` (test hole + `ShotHole`), advance/portals/instant-unseen, sun cull mask.
- 2026-12-06: Snowfield shape (wind-aligned dunes, sastrugi, hollows, far relief) and a wind-aligned ground shader with fake overcast skylight; testbed sets dunes 0.8 / sastrugi 0.12 / hollows 1.0; walk ok; storm perf 20–27 ms.
