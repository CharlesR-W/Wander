# GAPS: station modules (2026-12-07)

- **No floor cut-outs in `Room`.** A grated floor section over a pit can't be cut into the Room's floor slab (its
  children regenerate, and a subtractive CSG child can't reach the generated slab). `stn_corridor` fakes it: a black pit
  box on the floor and a `walkway.gd` deck (bar grating, 9 cm above the floor, no rails) over it. The step is 9 cm, under
  the 15 cm limit, but a real trench would need a Room option such as `floor_holes`.
- **A big room hung on a corridor's side runs past the corridor end unless the sockets are staggered the right way.**
  Placement is yaw-only, so the room's centre always lands on one fixed side of the corridor socket, whatever its
  socket is. With `E` socket at z +1.2 and `W` at z −1.2 the rooms stay inside the 6.4 m length; the opposite stagger
  collided with the room at the corridor's S end (scaffold refused: bounds overlap). MODULES.md could say: put
  side sockets so the hung room's centre is toward the corridor middle, and note that the scaffold's pick of which of
  a room's two sockets to join decides that.
- **`route` can't visit a module twice** (the scaffold says so and asks for hand-made waypoints), and `route` must sit
  above the first `[[module]]` in the TOML (the error message is right but easy to hit: the MODULES.md layout block
  shows `route` after the modules).
- **`lights` metadata counts Fixtures, not `Light3D`s.** Real counts here: airlock 3, bunk room 3, radio room 3 (panel with
  `ceiling_fill = false`, a lamp, one bare `OmniLight3D` for the screens), mess 3 (pendant bulb, batten, window spot),
  corridor 3. `ceiling_fill = false` on `panel`/`dome` fixtures drops the hidden fill omni; the `Fixture` header doesn't
  mention it, and it's the easiest way to stay under three.
- **`Fixture(kind=window)` is outside the module bounds.** `stn_mess` has one at z −3.5 behind its N wall (cool storm light
  through a 0.8 × 0.7 m opening). Nothing in the scaffold keeps another module out of that space; the summary says so.
  A small square window opening in a module wall also shows the void in a place with no environment.
- **Library models with 100× raw scales.** `arctic_*` models report sizes in cm or mm (mug 23 m, kettle 17 m, radio 457 m,
  fridge 7.9 m) and some have off-origin geometry (jacket 5 m from the origin). `wander info` reports raw mesh sizes, so
  the true scale has to be found by probing the loaded scene. Scales used here: mug 0.0042, kettle 0.016, handheld radio
  0.0005, fridge 0.25, cooking pot 0.09–0.1, steel rack 0.1.
