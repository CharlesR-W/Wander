# PS1 environment presets

Same interface as `assets/shared/environments/` (a `Weather` node: sky, sun/moon, fog, ambience bed),
plus a `PS1Style` child that turns on the PS1 render path for the whole place. A place instances ONE
environment scene; swapping `assets/shared/environments/dusk.tscn` for
`assets/ps1/environments/ps1_dusk_meadow.tscn` switches the place between the Source look and the PS1
look. Delete the place's own WorldEnvironment/sun when you add one (Weather takes over an existing one).

| preset | look | shadows |
|---|---|---|
| ps1_dusk_meadow | low warm sun, violet sky, haze 6–30 m, birds and wind | sun only |
| ps1_foggy_overcast | flat grey light, thick fog 3–18 m (Silent Hill), birds and wind | none |
| ps1_night_moon | stars, pale moon, blue fog 8–34 m, crickets | moon only |
| ps1_interior_night | no sky light; the place's fixtures are the only light | every light keeps its own |

Tune the look in `looks/<preset>.tres` (depth fog only: volumetric fog, SSAO and glow are off in PS1).
PS1Style settings (resolution, snap, affine, dither, texture size): see core/style/ps1/ps1_style.gd.
Testbed: places/ps1-presets (the spike cottage with one preset node).
