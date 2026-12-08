# GAPS: q2-house-ps1
- Wished for: a home module set with real sun-through-window (windows are painted panes; I recoloured the MoonLight fixtures warm orange in two copied modules instead).
- Wished for: a dust-sheeted-furniture prop for the attic (cur_attic already has a few sheets; I added none) and a note/letter prop for the kitchen table.
- `out_porch` step to stoop (0.12 m) left `walk` stuck at the foot from a yard spawn; fixed with a hand-added 1.35 m ramp (Touches/StoopRamp). The module could ship a ramp.
- stair_half climbs only 1.4 m, so the "attic" is a half-storey up, with no landing window.
- Minutes lost: ~6 (porch walk-stuck debugging, sign text hidden behind its board: Label3D needs >= 10 cm offset under PS1 depth snapping).
- Downloads: 0.

## Polish pass
- Wished for: exterior siding/roof/window skin on a module group (walls are one mauve material both sides; I laid thin siding boxes and flat warm window quads over the outside by hand), plus a real sheet-draped furniture prop and a coat prop.
- Wished for: a window-shaped sun-patch light (SpotLight3D cone only approximates it).
- `walk` navmesh: a gable roof prism over the hall (y 2.76) and shrub instances along the front blocked the hall route (`no_nav_path`); both dropped. Visible roof meshes near ceilings are not safe.
- Minutes lost: ~10 (walk bisect). Downloads: 0. Render runs: 10 (3 draft shots, 2 full shots, 4 walk, 1 perf).

## Polish pass 2
- Wished for: a window module option (frame + mullion + dark glass + curtain) for the outside skin; I laid mullion/curtain boxes by hand over the flat quads.
- Wished for: a real sun-patch decal/light; SpotLight3D patches barely show on PS1 floors, so I added an opaque warm floor quad on the living rug and kitchen floor.
- Fixture `bulb` cord is 4 mm wide and invisible under PS1 snapping; I added a CSG cord in the attic module. The fixture could draw a thicker cord.
- Minutes lost: ~3 (attic cord placed in world space while the attic module is rotated). Downloads: 0. Render runs: 5 (3 shots, 1 walk, 1 perf).
