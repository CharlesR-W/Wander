# Kit Ice (testbed)

Testbed for the arctic-station ice kit (docs/arctic-prep/COMMON.md): a 40 x 12 x 30 m carved-ice
cavern (IceCave) with formations, five floodlights (two shadowed), haze, a cold zone (breath), and,
250 m south, a 200 m crevasse (IceCrevasse) lit by a layer-2-only sun.
Target: places/arctic-station/concept/r2-ice-cavern-1/2.png.

## Status log
- 2026-12-05/06: built ice shader + materials, IceCave, IceFormation (+5 presets), IceCrevasse,
  floodlight, cavern haze, cold_zone breath. walk ok; shots reviewed against the concept.
- 2026-12-06 (pm): ice shader rewritten (scallops, frost, thickness blue, lenses, wrap light; 9 fetches), cave mesh smooth + scalloped + baked cavity, fixed flipped-triangle slivers and opening-grid bug, EnvZone (no SSAO, depth fog) → cavern 21-26 ms; crevasse frozen on legacy shader, gains north cliff/portals/rim_rect.
