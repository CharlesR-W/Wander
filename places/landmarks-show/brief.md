# Landmarks Show

## Intent
A showroom, not a level: one moor-and-coast landscape (golden hour, `vista_golden_hour`) with every
prefab in `assets/shared/prefabs/landmarks/` on its own flat pad, to judge each one from ~300 m
(recognisable?), ~40 m (convincing?) and ~5-10 m (grounded?). Shots `Lm<Name>Far/Mid/Near`.

## Layout
Terrain from `terrain/landform.py` (`wander landform`): sea to the south and west, a beach (wreck),
a headland (lighthouse), a glen crossed by the bridge, a knoll (fort), a rise (stone circle), the
northern hills (mast, turbine, windmill), farmland (barn, chapel). Sites and pad sizes are in
`SITES` in landform.py. `place.tscn` is generated from `layout.toml` by `./wander scaffold
landmarks-show --force`: edit the layout, not the scene.

## Status log
- 2026-12-07: built; ten landmarks placed; walk (over the bridge) all ok; near/far switch checked at 140/165 m. perf (Intel, medium): ShotOverview 39.3 ms, LmChapelFar 36.8 ms median.
