# Readables: quotes, handwritten notes, labels

`assets/shared/props/readables/` turns typed text into props. The text is set in real fonts by
`Label3D` and never painted into a generated image, so it stays sharp under zoom and is easy to
edit. Demo wall: `places/kit-readables/`.

## Placing one

The origin is the centre of the back face, flat on the wall, and local +Z faces the room.
Push the node 2–4 mm off the wall surface, and rotate it to face the room as you would a picture.

```
[ext_resource type="PackedScene" path="res://assets/shared/props/readables/hand_note.tscn" id="rd_note"]

[node name="RopeCard" parent="." instance=ExtResource("rd_note")]
position = Vector3(1.502, 1.5, 8.45)
rotation_degrees = Vector3(0, 90, 0)
writing = "Rope re-spliced at post 6.
Check the post 9 anchor
after any wind over 20 kn."
```

- **`quote_card.tscn`** shows a line from `quotes.json`, set by `quote = "<id>"`. There are 14
  verified Latin and Greek lines, each with a translation and a source URL. `style` is `framed`
  (glass and frame), `pinned`, `taped` or `plate` (a brass plate over a door). [E] shows the
  English gloss and the source. `gloss_label = true` adds a small printed gloss under the card.
  Greek is set in Gentium Book Plus, Latin in EB Garamond. You can override with
  `original`/`source`/`gloss` for a line that isn't in the JSON. Verify it first, and add it to
  the JSON with a URL.
- **`hand_note.tscn`** shows the resident's handwriting (Caveat). `paper` is `index_card`,
  `lined_sheet`, `sticky`, `tape`, `log_sheet` or `plain`. `pen` is `pencil`, `biro`, `black`,
  `marker` or `red`. `mount` is `pinned`, `taped` or `none`. [E] shows the writing.
  - A `log_sheet` is a printed form: `header`, `column_titles = "A|B|C"`, and `columns`
    (the left edges, as fractions of the width). Write its rows as `cell|cell|cell` lines.
- **`station_label.tscn`** shows printed signage (IBM Plex Sans Condensed). `kind` is
  `door_plate`, `engraved` (switch or valve plate), `shelf` or `dymo`, with a `scheme` of colours.
  The plate sizes itself to the text.
- **Routed Gothic** (`assets/shared/fonts/routed-gothic*.ttf`) is the lettering of engraved panels,
  meter faces and drawing-office title blocks, about 1930-1970. No prop uses it by default.

## Legibility (medium quality, FSR at 0.6)

At 1.5 m without zoom you get about 3 px per cm of wall.

| prop | `em` (m) | readable how |
|---|---|---|
| quote card or framed text | about 0.024 | zoom (right mouse) at 1.5 m |
| handwriting (Caveat) | 0.017 or more | zoom at about 1 m |
| handwriting at real size | about 0.01 | [E] only |
| log-sheet rows | 0.02 | zoom at 1.5 m |
| door plate | 0.03 | without zoom |
| engraved or switch label | 0.016 | zoom |

Labels at 9–11 mm only show that a label exists. Real-size handwriting is meant to be found and
then read with [E]. Size it up only where you want it read from the path. The text is
`shaded`, so the room's light falls on it: a note in a dark corner can't be read, which is right.

## What goes where

- **Quotes are rare.** Use one per room at most, and leave many rooms without one. A room should
  never read like a quotation calendar. Put a quote where a person living alone would put one: on
  the inside of the outer door, or over the desk. Never put one on every wall.
- **The resident's own notes carry most of the load.** Use practical things in one hand: a
  pencilled reminder about the rope, a log kept day by day, tape on a spare reel. Every
  handwritten thing is in Caveat. Nothing should imply a second person: no other names or
  handwriting, no "back at 3, J".
- The far room's whiteboard stays empty.
- Tie each note to something the player can walk to, such as the rope line or the instrument hut.
  A note is worth about ten seconds of looking if it connects to something.
