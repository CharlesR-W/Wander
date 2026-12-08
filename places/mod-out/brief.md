# Mod: Outdoors (showroom)
Outdoor modules, environment presets, Terrain/Treeline and a Facade, scaffolded from `layout.toml`
(see docs/fast-levels/OUTDOORS.md). The Environment instance carries every preset look so
`WANDER_WEATHER=<preset>` or a perf `set:Environment:state=` step can switch them.

## Log
- 2026-12-07: built; walk all ok (7 modules, 26 s); preset shots in `_shots/presets/`; perf over 5 views
  x 6 presets: all <= 40 ms except dusk / night_stars from inside the hall looking out (40-44 ms).
