# GAPS
- No hall/room-level "sun patch through window" or dusk shaft: window light reads as a soft glow, not low raking sun.
- `home_hall` coats are chunky coloured slabs close to the camera (the new `coat_rail_*` props would need the hall module copied to replace them; not done).
- `home_hall` + `home_kitchen` side sockets sit near the N end of the hall, so a hall.N stair overlaps a kitchen on hall.E/W: kitchen had to hang off the living room (living.W), which makes the route pass through living.
- Kitchen note / readable text for grandmother's hand not added; `table_setting_one` prop not used (the module's own plate/chair kept, second chair and plate removed).
- Cabinet under the CRT looks slightly floating in the living view (module geometry).
- Minutes lost: ~5 on layout overlap refusals and a duplicate-route scaffold failure (it writes nothing and prints only warnings). 0 downloads.

## Polish pass
- A `DaylightWindow` tuned for dusk (low exposure, dim veil, strong sun/shaft) would be a module option; I had to copy living/kitchen/attic just to set four exports.
- Windows show the neighbouring wood siding facade, not sky or garden; no "window view" backdrop part for north-facing windows.
- No wooden-cased TV module part with the screen off; swapped Television_01 into the living module by hand.
- `home_hall` coats are baked CSG: needed a module copy to use `coat_rail_a`. `stair_half` materials are not parameters either (copied to change treads/walls/lights).
- Kitchen cap doors (`leaf = "fixed"`) are plain slabs; no ajar/panelled leaf option. Not fixed.
- Bookshelf model has no fill prop; hand-placed book stacks only roughly fit its shelves (one clips).
- Perf: spawn 55 ms, hall 48 ms (over 40 ms target; shadowed sun + wood-siding facades).
- Minutes lost: ~3 on a regex that left orphan child nodes when stripping yard props. 0 downloads.
