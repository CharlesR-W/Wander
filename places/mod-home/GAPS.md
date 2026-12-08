# Gaps found while building the `home_` modules (2026-12-07)

- **Join shots land deep inside the module.** `scaffold` puts `ShotJoin_*` at 0.75 x depth from the socket, 0.35 m off-axis. In the bathroom (socket on the short side, depth 2.7 m) that is over the tub edge, so the bath-side join shot stared into a shower curtain. A module-supplied override (e.g. an `AnchorJoin<Socket>` marker) would fix it; I moved the curtain instead.
- **Window light sits outside the module's `bounds`.** Rooms with a window carry a `Fixture(kind=window)` 2.5-3 m outside the wall (it must be outside to shine in). It is not covered by `bounds_min/max`, so a neighbour placed there can swallow the light, and the overlap check will not notice. The spot's shadow is blocked by any module in front of the window.
- **Light count vs. `lights` metadata.** The window Fixture counts as one of the 3 lights; living and kitchen use all 3 (window, 2 lamps/pendant).
- **A window shows whatever the place has outside** (ground box, plaster of the outer wall face, sky). Glass is the clear shared shader, so it reads best against a dark `look`; in daylight the wall box outside is visible.
- **Library model `arctic_fridge` renders black** (metallic = 1 with no reflection probe in module scenes). Replaced by a CSG fridge. `arctic_kitchen_sink` is also near-black glossy; the sink is CSG. Other `arctic_*` models need hand-found scales (see scales in `home_kitchen.tscn`); `wander info` reports sizes before node transforms for some of them (laundry basket, mug, kettle).
- **`arctic_floor_lamp` shade renders almost black** when lit from inside; the lamp reads as "on" only by the light it throws. Fine, not fixed.
- Fixture `bulb` sphere sits inside lamp shades with `source_glow` 0.3; the table-lamp shades glow faintly, nothing more.
- Door leaves are not part of any module (per MODULES.md); the showroom's joins have no leaves, caps are fixed doors.
