## Materials
- **Wall grime that varies with height** (`places/night-office/materials/wall_beige.tres`): a grime
  texture as `detail_albedo` on UV2 world-triplanar, with a per-axis `uv2_scale` (tall on Y), so
  stains run vertically and don't repeat in step with the base texture.
- **Screens, signs and panel faces:** emission defaults to ADD and washes them out. Use multiply
  (`emission_operator = 1`), or `Fixture.source_texture` for a light's visible face
  (`source_glow` sets its brightness).
- **Anything that moves** (doors) needs local, not world, triplanar, or the texture swims.

