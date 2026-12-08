## Lighting
- Leave a dark far end with one small coloured source (a red EXIT sign) at the end of a corridor. It
  gives the darkness a destination.
- Desaturate slightly and let light fall off between fixtures. Even lighting reads as a prototype.

## Frame time: finding what a view costs
- Measure, don't guess: `wander perf <slug> --only View --profile` lists GPU ms per render pass (opaque,
  depth prepass, transparent, tonemap+FSR, fog, glow, SSAO, cluster bake). Render CPU and physics are
  printed too; so far every place has been GPU-bound (render CPU under 4 ms).
- Then remove things and re-measure in one run: `--floor-steps hide:.:Light3D,hide:.:ReflectionProbe`
  (or per wing/group, `hide:Library:Light3D`), `set:@perf:scaling_3d_scale=0.5`, `set:<Node>:<prop>=<v>`.
  Steps are cumulative. `--draws Wing,Wing/*` (untimed, any lane) shows which node groups add draws.
- Worked example (arctic-station, 2026-12-07, Intel, medium): LibShotEntry 45 ms = opaque 22 + depth
  prepass 6 + tonemap/FSR 6 + fog 3 + glow 2 + SSAO 1. Hiding all lights saved 10–15 ms per view; the
  library's own lights alone 11.5 ms, and 6 ms even seen from the tower 75 m+ away. Shadows ~0,
  probes 1.5–2.5, decals 0, snow particles 1–2. So per-pixel lighting dominated: cut the number of
  lights whose ranges overlap what the camera sees, not their shadows.
- Flat costs in any view at medium: tonemap+FSR ~5 ms, volumetric fog ~3, glow ~2, SSAO ~1.2.

- Long sightlines for nearly nothing: exponential fog (`fog_mode = 0`, density 0.0005–0.0009) with
  `fog_aerial_perspective` ≈ 1 instead of volumetric fog; FarLand (`core/kit/farland.gd`) for land at
  0.5–3.5 km costs about 1 draw per layer and stayed inside the ±2 ms noise (OUTDOORS.md "Vistas").
