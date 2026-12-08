# GAPS: curious modules (2026-12-07)

- **No round/octagonal room in the kit.** `cur_tower` builds its octagon from `CSGCylinder3D` (`sides = 8`, rotated
  22.5° so the flats face N/E/S/W, `smooth_faces = false`): a `CSGCombiner3D` ring (outer cylinder minus inner
  cylinder minus window/door boxes), plus floor and ceiling slabs as separate cylinders. Works and walks, but the
  window/door cut positions are by hand (`n = (-sin ψ, 0, -cos ψ)` for a flat of yaw ψ). A kit `PolyRoom` (n-gon with
  openings per side, trim, `Indoors`) would remove ~150 lines per module. Worth a paragraph in MODULES.md
  ("non-rectangular rooms").
- **`Indoors` is a box.** The octagon's `Indoors` is a 3.6 m square (largest that stays inside the diagonal flats), so
  the four window bays are outside it. Invisible in practice; a cross of two boxes would cover more.
- **Gabled roofs and ledges need CSG prisms.** `cur_attic`'s sloped roof is two `CSGPolygon3D` wedges (extruded
  toward −Z from `position.z`), with collision; headroom under the slope is physical, so doors must sit where the
  slope is above 2.25 m (|x| < 1.15 for a 45° roof 0.9 m at the knee). MODULES.md could say so.
- **Raised socket + low room needs a taller stair shaft.** `cur_cellar` (2.2 m ceiling) reaches its raised socket
  through a second `Room` (1.4 x 3.4 x 3.9, `skip_walls = "s"`) joined to the cellar by a full-width opening in the
  cellar's N wall, plus a CSG plug above the low ceiling. Same L-room technique as the institutional corridors; has
  two `Indoors` nodes (one per interior).
- **Moonlight `Fixture(window)` sits outside the module's bounds** (study, workshop, tower, attic place it 2–3 m
  beyond a window wall). Windows must therefore be on walls with no socket, or a neighbour's bounds contain the
  light. All five modules respect this, but the convention should say it: a window wall must not carry a socket.
- **`lights` metadata:** counted as real `Light3D` nodes (a `lamp`/`bulb`/`window` Fixture is 1, a `panel`/`dome` is 2).
  Study 3, workshop 3, tower 3, attic 2, cellar 3. The glowing-core `OmniLight3D` (study) and stove glow
  (workshop) are plain `OmniLight3D` nodes whose visible source is an emissive CSG mesh next to them.
- **Join-time nav chokepoints are invisible in the module.** A prop within ~0.3 m of the walkable band narrows the
  agent (radius 0.3). In the workshop a stool and a tool chest 0.6 m apart disconnected the room in `walk`. A
  `wander modcheck` that bakes each module's navmesh from its Anchor waypoints to every socket would catch this
  before assembly.
- **`Barrel_02`, `industrial_*` are blue/industrial; they do not fit a curious theme.** I built kegs from CSG
  instead. A tinted wooden-barrel prop in `assets/shared/props/` would be useful.
- **Harmless warning:** every `wander check` of this place prints "Vector3 cannot be normalized" (from some node's
  zero vector); I did not find the source in the time available.
- **`walk` cannot climb 0.18 m risers when they miss its 0.05 m height grid.** The cellar stair (rise 1.62 over 2.24 m)
  with the default `Stairs.step_height` (0.18, 9 steps) stopped the walk half-way up; with `step_height = 0.147`
  (11 steps, 0.20 m treads) the walk climbs it both ways. The harness bakes with `agent_max_climb` 0.15 and
  `cell_height` 0.05, so a riser of 0.18 is 3 or 4 cells depending on the absolute y of the stair (here the lower
  storey sits at world y −1.62). `stair_half` and `inst_stair_full` pass by luck of their heights. Either the harness
  should use a larger `agent_max_climb` for `Stairs` (the real player rides the invisible ramp), or MODULES.md should
  say "stair risers ≤ 0.15 if a `walk` has to cross them".
- **Hanging fixtures count as ceiling for the walk (and for the player's head).** A `bulb` hung 1.5 m above the stair
  landing disconnected the whole stair in `walk` (agent height 1.75). A raised socket's landing is at y = socket
  height, so a fixture placed "3 m up" in the module is only 1.5 m above it. Keep bulbs ≥ 1.85 m above any floor,
  landings included.
- **`AnchorWaypoint2`/`3` order** is Waypoint, then 2, then 3 (observed); a module with extra waypoints makes the
  walk detour through them.
