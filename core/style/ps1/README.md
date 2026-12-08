# PS1 render path (opt-in)

Add a `PS1Style` node to a place, or instance a PS1 environment preset (`assets/ps1/environments/`, which
carries one). Nothing changes for places without it. Settings are documented in `ps1_style.gd`.

Defaults (tuned on places/spike-ps1, ps1-home, ps1-inst): 270 lines, nearest upscale, snap 0.5, full affine
on UV-mapped props, none on brushes (Room/CSG walls), per-pixel lambert, sun shadows only
(`light_shadows = true` for lamp-lit interiors), tiling textures shrunk to 128 px, no dither.
Cost on the Intel UHD 630 at 1600x900: 6–9 ms against 25–42 ms for the same scenes in medium.

## Writing modules that work in both looks (Source and PS1)
- Use world-triplanar library materials for brushes as usual: they are shrunk to 128 px and stay straight.
- Keep pictures, signs and labels as flat meshes (< 1 cm thick) or thin CSG boxes (< 5 cm): those are not
  snapped and are drawn 1.5 cm nearer, so they don't vanish into the wall behind them.
- A `Label3D` gets no such help: put it at least 10 cm in front of its board or sign, or the board's
  snapped depth hides it (q2-house-ps1).
- Text must be big: at 270 lines a letter needs about 12 cm at 3 m to be read. Small print (door labels,
  warning stickers) becomes a coloured patch.
- Light from Fixtures and shadows works; per-pixel lighting keeps pools of light. Mood that depends on
  lamp shadows needs `light_shadows = true` (+1–2 ms).
- Avoid: alpha-blended materials with opaque colour that rely on soft texture alpha (they become cut-outs:
  ragged curtain hems), emission textures for screen content (kept unconverted, so they look modern),
  materials changed at runtime other than by Fixture (the converted copy won't follow).
- Volumetric fog, SSAO and glow are off in PS1; depth fog does the work, so set fog in the look.
