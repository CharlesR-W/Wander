# Gaps (mod-road builder, 2026-12-07)

- **Modules are rooms behind a wall, so a window onto the walkway/lot is impossible.** Back-to-back walls join with a
  0.30 m reveal; there is no "window" socket kind, so every room that hangs off the walkway has its windows on side or
  back walls. A real motel's front window (the neon seen from the office) had to move to the N wall. A `window` socket
  (glazed opening that lines up with an outdoor module, sky-portal included) would fix this.
- **Joins flip nothing, but socket x-offsets mirror the neighbours' layout.** A room joined at a walkway door sits at the
  walkway socket's x; an off-centre door socket moves the whole room sideways and its AABB can then overlap its
  neighbour (rooms 4+ m wide at 4.4 m socket spacing). No tool reports this before scaffolding.
- **Light budget counts hidden lights.** `Fixture` kinds `panel` and `dome` add a fill `OmniLight3D` (2 Light3D each);
  the CRT prop carries its own `Glow` OmniLight3D. Both are easy to miss when counting to 3.
- **No emissive-only light "fixture".** To show a lit sign, tube or machine panel without paying a light I place
  emissive CSG by hand and a bare `OmniLight3D` for the glow. A `Fixture(kind="glow")` (emissive face plus optional light)
  would remove the repeated hand work.
- **No round-door appliance prop.** Washers/dryers are ~5 CSG nodes each (body, top, panel, ring, glass); a prop with a
  parametric count would help.
- **No static/TV-noise material in the library**; `assets/shared/props/crt.tscn` is a desk monitor with a keyboard
  (the keyboard has to be hidden via an `[editable]` override). I generated `road_static.png` for the guest-room CRT.
- **Library models come in unpredictable raw scales and as variant sets.** `arctic_electric_kettle` and
  `arctic_white_mug` are 10-23 m wide unscaled (the home modules scale them 0.016 / 0.005), `arctic_cutlery` 7.7 m
  (needs 0.03), `arctic_laundry_basket` 1.2 m; `metal_trash_can` is a spread-out set of rust/clean variants. Instancing
  the kettle/mug unscaled swallowed the whole room, and the only symptom was `walk` reporting `no_nav_path` for every
  leg with a navmesh of roof tops only (bake bounds 18 m tall); it cost me about 25 minutes. A `wander asset list`
  column with the true size and a `check` warning for any instanced mesh larger than ~3 m inside a module would have
  caught it at once. (I found it with a throw-away headless script printing oversized mesh AABBs.)
- **Scaffold writes anchors into place.tscn once.** Editing a module's `Anchor*` after scaffolding changes nothing in
  shots until `scaffold --force` is re-run; easy to forget.
