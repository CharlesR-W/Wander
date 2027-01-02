# Armillary palette and lamps

**Match this:** `sheet/contact.jpg` (room views) and `sheet/swatches.png` (every material), from
`places/arm-mat/_shots/20270101-211745-shots/`. Bench scene: `places/arm-mat/place.tscn`, which shows each part in use.

## Three rules

1. **Use `<name>_local.tres` on anything that moves, or sits under a tilted or turned parent** (drums, turned Deck
   segments). The plain file is world-triplanar and is only for level, static, unrotated brushwork.
   The ferrites, glasses and lamps need no `_local`.
2. **Brass and `steel_bright` need a `ReflectionProbe`** in the room, or they go dark.
3. **Change colours in `make_palette.py`, not in the `.tres`**: it overwrites them, for everyone. For a one-off tint, copy
   the `.tres` into your own folder. Run from the repo root:
   `uv run --with numpy --with pillow places/armillary/materials/make_palette.py [--no-tex]`

Proportions that work: cream above, grey-green below, dark ribs between, oak where hands go. Brass only in small pieces.

## Materials

Each has a `_local` copy unless marked †. "Generated" means a texture drawn by `make_palette.py` into `tex/`.

| file | for | from | quirk |
|---|---|---|---|
| `oak_boards_x`, `oak_boards_z` | floors; boards run along X / Z | library `oak_wood_planks`, darkened and desaturated | straight boards suit straight rooms; use cork or lino on the curved Deck |
| `oak_joinery_v`, `oak_joinery_h` | panelling, doors, desks, shelves; upright / level grain | library `oak_veneer_01` | choose by the face you see; seen in the bench on desk and panelling |
| `cork` | quiet floors | `Cork004`, greyed down | the warmest large surface; break it up with lino |
| `lino` | walkways, lab floors | generated | shows lamp reflections |
| `steel_cream` | walls, ceilings, window frames | generated brushed paint | |
| `steel_greygreen` | cabinets, drawers, dado | same | |
| `steel_rib` | ribs, skirting, door frames | same | |
| `steel_lattice` | heavy window lattice | same | nearly black at night |
| `enamel_cream`, `enamel_green` | instrument faces / cases | same, glossier | `enamel_green` is very dark away from a lamp |
| `bakelite` | knobs, switch plates, sockets | flat colour | |
| `brass` | fittings, lamp stems, label frames | flat colour, metal | needs a probe |
| `steel_bright` | handrails, catches | flat colour, metal | needs a probe |
| `leather` | chair seats, straps, bindings | shared `furniture_leather`, veins softened | |
| `wool_oat`, `wool_navy` | bedrolls, blankets, cushions | `Fabric034` | |
| `felt_green` | table tops, case linings | `Fabric034` | |
| `slate` | blackboards | generated, wiped chalk | put writing on as a texture; `Label3D` chalk breaks up at a distance |
| `paper` | sheets, notes | generated | bleaches close under a strong lamp |
| `paper_chart` | recorder and squared paper | generated | 5 mm squares, heavier every 50 mm |
| `glass_thick` † | the slanted windows | `glass_thick.gdshader` | one quad or thin slab per pane; do not stack |
| `glass_edge` † | the exposed green edge of a pane | flat colour | thin strips only |
| `ferrite` † | exterior loops, drums | `ferrite.gdshader` | silver lines run around the object's own `axis` (default Y); no UVs needed |
| `ferrite_uv` † | swept or extruded parts | same | line position comes from UV.y, **in metres** |
| `ferrite_plain` † | exterior without inlay | same | |

Ferrite settings: `pitch` .5 m between groups, `lines` 2, `line_gap` .045, `line_width` .008, `glint` .03. `glint` is a
slight self-light on the silver so the lines can be found at night; raise it if the loops vanish. For a different `axis`
or `pitch`, copy the `.tres`.

## Lamps (`places/armillary/parts/lamps/`)

Instance the scene and set values on its root: `on`, `energy`, `light_range`, `color`, `spill`, `shadows`, `drop`.
`toggle()` and `set_on()` work for switches.

| scene | origin and facing | energy | range | shadow |
|---|---|---|---|---|
| `pendant_green` | ceiling; hangs `drop` (.9 m) | 2.2 | 7 | yes |
| `bulkhead_caged` | on the wall, faces −Z | .9 | 5 | yes |
| `desk_brass` | under its base, arm reaches −Z | .42 | 4 | yes |
| `chart_light` | on the wall, faces −Z, .6 m wide | 2.6 | 3.5 | no |

- **Colour is `(1, .85, .69)` for all four.** Real tungsten is more orange, and turned the cream walls khaki. Keep this
  value and let the oak and cork supply the warmth.
- The pendant, desk and chart lamps light with a downward spot plus a faint unshadowed spill, so ceilings stay dim.
- About one pendant per 3–4 m. Leave the corners dark.
- `chart_light` makes a hot spot on whatever is right below it. Mount it clear of the panelling, or lower its energy.
- The green shade keeps a faint glow when the lamp is off.

## Look

`look_interior.tres` is the environment the palette was judged in: AgX, exposure 1.15, neutral ambient
(.62, .62, .64) at .22, SSAO + SSIL, glow .45 above 1.3, fog .008, saturation .95. Changing exposure or ambient shifts
every colour here. Its night sky is a stand-in. `places/armillary/look.tres` was not touched.

The storm light on the bench's ferrite loop is not part of the palette; the real exterior needs its own light.
