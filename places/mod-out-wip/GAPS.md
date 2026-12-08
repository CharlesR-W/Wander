# Gaps found while building the outdoor modules (2026-12-07)

1. **out_porch bounds stick out past its S socket.** `bounds_max.z = 0.65`, but SocketS sits at
   z 0.6. Any module joined to `porch.S` whose bounds start at its own socket (out_yard) is refused:
   `bounds overlap: porch … and yard …`. The showroom uses a local copy with 0.6
   (`places/mod-out-wip/out_porch_fixed.tscn`, referenced from layout.toml). Fix: set the porch's
   bounds_max z to 0.6.
2. **`route = [...]` must come before the first `[[module]]`.** In TOML, a `route` line written
   after the module tables (where the MODULES.md example shows it) belongs to the last
   `[[module]]`. I caught this before relying on it, so I have not checked whether the scaffold
   warns. Move the doc's example line up, or make the scaffold reject unknown module keys.
3. **The island is always centred on the origin.** To make a jetty run out to sea, the whole group
   had to be shifted 30 m east with `at = [30, 0, -8.6]`, and `island_radius` (35.5), `shore` (6)
   and `coast_noise` (2) had to be tuned by hand. A terrain `center` option (or the scaffold
   centring the island on the land modules) would make this easier. Also, the jetty's land-end
   ground pad blends over `pad_falloff` (6 m), so a few metres of grass and rock run out under the
   deck before the water starts.
4. After the island radius changed, `walk` printed `Navigation region synchronization had 4 edge
   error(s)`. All legs still passed; I assume the warning comes from the terrain's wade walls or
   cliff cells.
5. Seen from outside, the house (room_square) has plain grey exterior walls. This is the known
   limit; the WIP layout has no `[[facade]]`.
