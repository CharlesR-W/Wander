# design.toml: the file behind `wander design`

`./wander design <slug>` reads `places/<slug>/design.toml` and writes `places/<slug>/design/index.html`
(key art in route order, route diagram, plan, sections, walkable greybox, room lists). Every
`design-*.toml` beside it is drawn as another tab on the same page, keeping the same view; copy the
file, change what differs, and give it a `variant` name. `--frames` also saves a greybox still per space
(standing in its doorway on the route, looking in) and per `[[view]]` into `design/frames/` (`design-b.toml`'s in
`frames/b/`), for `./wander concept <slug> "..." --ref <frame>`. The stills have no scale figures in them.
The page is static: serve the repo over HTTP (the laptop already does; `python3 -m http.server`
works) and open it in a browser. Opened straight from disk with `file://`, the browser blocks the page's script.

Units are metres. Coordinates are Godot's: **x east, z south (north = −z), y up**. A space's
`size = [w, d, h]` is its interior: `w` along x, `d` along z, `h` floor to ceiling. Rooms that are
joined sit `wall` apart (default 0.2 m), which is where the walls go.

The command fails with a message naming the entry for: unknown keys or ids, two spaces overlapping at
heights that meet, a link between spaces that do not share a wall (at most 0.8 m apart), a door that does
not fit its wall or joins floors at different heights, and a route step with no door or open link to
the next one. It warns (top of the page, and in the terminal) when the route walks through a wall or
the side of a stair, the route runs into a block, a sightline is blocked, a stair is steep, or an art file is
missing. A `[[block]]` that sticks out of its space, or stands across a door or open link (it keeps 0.4 m clear of the
mouth), is an error.

**TOML trap:** a plain `key = value` written after a `[[space]]` (or any `[[...]]`) header belongs to
that table. Put `title`, `route` and the other top-level keys above the first `[[...]]`.

## A commented example

```toml
title = "Polar station: commons"
variant = "A"            # tab name (default: "Main" for design.toml, else the part after design-)
walk_speed = 2.4         # m/s (default 2.4; the walk clock and all route times use it)
eye = 1.62               # eye height (default 1.62)
ground = 0.0             # optional snow/ground level: drawn in sections and as a snow field in the walk
wall = 0.3               # gap left between joined spaces (default 0.2)

# The order the player walks the spaces. Revisits are fine. A step can be a table:
#   { space = "arm", via = [[x, z], ...] }  walk through these points (inside that space) on the way
#   { space = "gallery", stop = [x, z] }    walk to this point and back out (a dead end), or end here
route = ["approach", "boot", "hall", "mess", "hall", { space = "hall2", stop = [14.9, 0.6] }]

[[space]]
id = "boot"                      # letters, digits, - and _
label = "Boot room"              # default: from the id
kind = "room"                    # room | corridor | outdoor | stair | ramp | deck (gallery, mezzanine, landing)
size = [4.4, 3.4, 2.6]           # w, d, h; h may be left out (room 2.6, corridor 2.5, stair 2.4 above its top)
at = [-2.2, -1.7]                # absolute: the north-west corner [x, z]   (or centre = [x, z])
level = 0.0                      # floor height (default: the space it is joined to, else 0; outdoor: ground)
purpose = "Out of the wind."     # one line: shown on hover, on the HUD and in the room list
art = "concept/arrival.png"      # key art, a path under places/<slug>/
furniture = ["bench with boots (W wall)", "lockers (S wall)"]
read = ["label BOOT ROOM over the hall door"]   # things to read
lights = ["ceiling panel"]
notes = ["outside door leaf swung open"]
# stop = [x, z]                  # where the route walk pauses in this space if it is a dead end (default: centre)
# walls = "full"                 # full | rail (1 m balustrade) | none; default by kind (outdoor: none; deck: rail)
# figure = false                 # no 1.75 m scale figure in this space

[[space]]
id = "hall"
kind = "corridor"
size = [6.4, 2.0, 2.5]
join = "boot E"                  # against boot's east side, `wall` apart, centred on that side...
along = 0.6                      # ...then slid 0.6 m along it (+ = east on N/S sides, + = south on E/W sides)
# align = "N"                    # or line up an edge: N/S on an E/W side, W/E on an N/S side (`along` still adds)
# gap = 0                        # override `wall` for this join (0 for a stair flight continuing a corridor)

[[space]]
id = "flight"
kind = "stair"                   # a stair or ramp is a space whose floor slopes
size = [2.0, 2.8]
join = "hall N"
level = 0.0                      # bottom
top = 1.7                        # top
rise = "N"                       # which way is up (worked out from the join when it can be)

[[space]]
id = "gallery"
kind = "deck"
size = [66.0, 1.65]
inside = "arm N"                 # nested inside "arm", against its north side (or inside = "arm" + at/centre)
level = 3.4                      # a nested space may overlap its parent; sides on the parent's wall get no rail

# ---- links: how spaces connect. A link needs a shared wall (or a nested space and its parent).
[[link]]
between = ["boot", "hall"]
kind = "door"                    # door (default) | open | window (see through, cannot walk through)
width = 1.0                      # default: door 1.0, window 1.2, open = the whole shared wall
at = 0.6                         # where its middle is, as an absolute x or z along the wall...
# along = 0.0                    # ...or as an offset from the middle of the shared stretch
# height = 2.1                   # door head (default 2.1)

[[link]]
space = "living"                 # an opening to the outside: one space and a side
side = "N"
kind = "window"
width = 1.5
sill = 0.8                       # window sill and head heights above the floor (defaults 0.9 and 2.1)
head = 2.1

[[link]]
between = ["arm", "gstair"]      # a nested stair opens into its parent at its bottom or top end, found from
kind = "open"                    # the levels; for anything else nested, say `side = "S"` (the child's side)

# ---- blocks: solid boxes standing on a space's floor (shelf rows, a counter, a sofa, a partition that is not a room wall)
[[block]]
id = "galley"                    # optional (default block1, block2...); label is optional too and is drawn lightly on the plan
label = "Galley run"
space = "mess"                   # the space it stands in; it must lie wholly inside it
size = [3.5, 0.64, 0.9]          # w (x), d (z), h
at = [3.46, 5.86]                # position, one of: at = [x, z] (north-west corner) | centre = [x, z] |
# side = "S"                     #   side = "N|E|S|W": against that side of the space, then optionally
# along = 0.5                    #   `along` (offset from the middle of that side; + = east on N/S, + = south on E/W),
# align = "W"                    #   `align` (line up an edge instead of centring; `along` still adds) and
# inset = 0.1                    #   `inset` (stand this far off the wall)
# count = 4                      # repeat it in a row: `count` copies, `spacing` m apart (start to start,
# spacing = 3.0                  #   default = its own length, so touching), along `dir` ("x" or "z";
# dir = "x"                      #   default: along the chosen side, else x)
# gaps = [[58.35, 1.2], [67.35, 2.1]]   # cut the block (or each copy) at these [centre, width] stretches along `dir`
                                 #   (absolute x or z): a shelf row with pauses becomes one entry. Pieces are named id.1, id.2...

# ---- moments, views, drawings
[[beat]]                         # a short note pinned to the route, numbered on the route diagram and plan
space = "mess"                   # when the route first enters this space...
text = "First warmth: the bulb over the table"
# at = [8.3, 0.6]                # ...or at the route's nearest point to [x, z]...
# step = 4                       # ...or at the 4th route step (for revisits)

[[landmark]]                     # a named tall thing seen from afar: shape box (size = [w, d, h]) or cylinder
id = "mast"
label = "Weather mast"
shape = "cylinder"
at = [-1.2, -3.2]                # centre
radius = 0.15
height = 7.0
# level = 0.0                    # its base (default: ground)

[[sightline]]                    # drawn on the plan; checked against walls (windows and open links are clear)
from = [1.2, 9.5]                # [x, z] at eye height over the floor there, [x, y, z], or a space id
to = "mast"                      # a landmark id, a space id, [x, z] or [x, y, z]
label = "the mast over the roof"

[[section]]                      # an elevation cut: z = ... (west to east), x = ... (north to south), or from/to
name = "A"
z = 0.6
label = "along the spine"
# from = [x, z]  to = [x, z]

[[view]]                         # an extra camera for the Walk's jump buttons and for --frames
name = "lookback"                # becomes frames/lookback.png and ?view=lookback
label = "Look back from hall 2"
at = [8.3, 0.6]                  # [x, z] (eye height over the floor there) or [x, y, z] with y = eye
look = [1.5, 1.4, 0.6]           # [x, z], [x, y, z], a space id or a landmark id
```

## Rings, turned rooms, cars and structure

For places that are not all boxes on the grid. Bearings are compass bearings on the plan: degrees clockwise from north
(0 N, 90 E, 180 S, 270 W).

```toml
[[space]]                        # an ARC ROOM: a level stretch of a ring. Rooms on one ring share centre, radius and width
id = "library"
centre = [0, 0]                  # the ring's centre
radius = 13.5                    # to the middle of the room
arc = [45, 135]                  # from bearing, to bearing, clockwise (2 to 350 degrees; a full ring = several arc rooms)
width = 5
height = 3
level = 6
# facet = 6                      # degrees per flat piece; larger = wider flats, for wider windows and doors to the outside

[[space]]                        # a TURNED BOX: `heading` is the bearing its own N side faces; N/E/S/W below are its own sides
id = "hub"
centre = [0, 0]
heading = 90
size = [6, 6, 4]                 # across, along the heading, height

[[space]]                        # joined to a ring radially: its S side is against the ring, N faces away
id = "catwalk"
kind = "stair"                   # stairs and ramps can be turned too
join = "library outer"           # or inner
bearing = 120
size = [1.4, 9, 2.4]             # across, length away from the ring, height
top = 10
walls = "rail"                   # then join = "catwalk N" continues from its far end at the same heading

[[space]]                        # a PASSAGE BETWEEN TWO RINGS: heading, length and both floor levels are worked out
id = "climb"
join = "library outer"
to = "study_west outer"          # runs along the line between the two ring centres
width = 2.2                      # (rings with one centre: also give `bearing`)
height = 2.5                     # kind: corridor when level, ramp up to 1:8, else stair

[[link]]                         # links work as usual: arc to next arc, arc to passage, turned box to turned box.
between = ["library", "climb"]   # Move one with `along` (+ = to the right, walking from the first to the second), not `at`
[[link]]
space = "library"                # opening to the outside: side = inner | outer (also start | end)
side = "outer"
kind = "window"                  # no width and no bearing = glass along the whole side; or give `bearing` and `width`

[[link]]                         # a CAR between two spots however far apart; the route may use it, and in the Walk E rides it
kind = "car"
between = ["library", "sky"]
spots = [[13.5, 0], [0, 13.5]]   # one [x, z] in each (default: their middles)
time = 20                        # seconds, shown dashed on the route diagram
label = "car"

[[structure]]                    # seen, not walked: in plan, sections and Walk. It does not block the walker or sightlines
id = "great"
shape = "ring"                   # ring | disc | boom | sphere
centre = [0, 18, 0]              # [x, y, z]
radius = 26
thickness = 1.2                  # of the tube (disc: its depth; boom: its diameter; a sphere has none)
heading = 60                     # the bearing its plane runs along
tilt = 90                        # from level: 90 upright (ring default), 0 flat (disc default); the side to the right of
                                 #   `heading` is the raised one
# arc = [0, 90]                  # part of a ring: degrees from the `heading` side up over the top (0..90 = a quarter circle)
# hole = 3                       # disc only: radius of the hole
# shape = "boom" takes from = [x, y, z], to = [x, y, z] and thickness
# normal = [x, y, z]             # ring: tilt it by the direction its axis points, instead of heading and tilt
# section = [1.2, 4.5]           # ring: a flat band, [radial, axial] metres, instead of a tube
# gaps = [[x, y, z], ...]        # ring: part it round these points, `gap` metres wide each
# gap = 10
```

A `[[section]]` can take `height = [lowest, highest]` to crop a very tall one. Structure and arc or turned rooms beyond a cut
are drawn pale; structure in front of it is left out. Structure is hollowed out where it would come through a room.
`inside`, `align` and `at` do not work in arc and turned spaces. Blocks in them are placed with `local = [run, across]`
(turned boxes and shell floors: metres along the heading, then to its right) or `polar = [bearing, radius]` (arc rooms; the
block turns with the ring), plus an optional `turn` in degrees.

A car travels straight by default. `around = [x, y, z]` curves it about that centre (a ride along a loop); add
`over = [x, y, z]`, a point it passes, when the ends are opposite each other or it should go the long way round.

## Shells: floors inside a tilted cylinder or a globe

```toml
[[shell]]                        # the skin: drawn in plan, sections and Walk, not walked. A CYLINDER:
id = "helm"
label = "Helm"
from = [90, -38, 15]             # centres of its two ends
to = [117, -50, 20]
radius = 4
slot = [0, -0.2, -1]             # direction a glazed slot faces (leave out: none), slot_width in degrees, slot_length in m
slot_width = 70
slot_length = 24
glass = "to"                     # which end is glass: from | to

[[shell]]                        # or a GLOBE, a glazed lattice
id = "sun"
centre = [0, 0, 0]
radius = 13
heading = 0                      # which way `run` is measured

[[space]]                        # a level floor cut to the shell's inside; it stops where a 1.8 m person would touch it
id = "pilot"
shell = "helm"
level = -50.5
run = [20, 27]                   # from, to, in metres along the plan heading (cylinder: from its `from` end; globe: its middle)
# across = [-2, 2]               # only this strip, metres to the right of the heading
# notch = ["E", 20, 23, 2.2]     # leave the strip beyond 2.2 m on that side open over this run (a stair comes up there)
```

N is then the floor's far end, S its near end, E right, W left. Openings in the skin appear where a link joins a space
inside to one outside. `walls = "glass"` on any space draws its walls as glazing.

## Blocks, the grid and edges

Blocks show in the plan as filled outlines (labelled when the text fits), in every section that cuts them, and in the
Walk as plain tan boxes. The walker cannot pass through one (any block taller than 0.3 m above the feet), and a sightline is
blocked when it crosses a block lower than the block's top at the crossing (the eye line has to clear it). The route
check warns, naming the block, when the route line passes within 0.25 m of one; nudge it with `via`. A block cannot
stand in a stair or ramp; on a deck it stands on the deck.

In the Walk (and the `--frames` stills) floors carry a quiet measuring grid: a 1 m line, a stronger one every 5 m,
one pixel wide and faded with distance and at grazing angles so it does not shimmer, and every wall, ceiling and block
edge, door and window opening has a thin dark line. Stair treads have no grid; their steps give the scale.

## The page's URL

`index.html?alt=1` opens the second tab. `?view=space:mess` (or a `[[view]]` name) puts the Walk camera
there; `?cam=x,y,z,yaw,pitch` puts it anywhere (y is eye height; degrees; yaw 0 looks north, 90 west).
Add `&frame=1&w=1600&h=900` for the 3D view alone at that size, which is what `--frames` captures.

## Worked examples

- `places/b-commons/design.toml` (+ `design-b.toml`): a one-level wing of joined rooms, doors at given
  positions, windows, an outdoor approach, a landmark, two sections, three blocks (galley run, fridge, sofa;
  `design-b.toml` has none).
- `places/armillary/design.toml`: six tilted drums and a globe (`[[shell]]`), a level ring of arc rooms, flat-band loops that part at the
  drums, and cars that ride round the loops.
- `places/b-library/design.toml`: levels, nested galleries and landings, stairs, a 49 m tunnel, a 2 min
  14 s route with via points, sightlines and three sections; shelf rows with gaps at the pauses as `gaps` blocks,
  a sofa and a kitchen island.
