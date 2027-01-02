"""README table and the furniture section of props/INDEX.md, from stats.json. Run after make.py."""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parents[1]; S = json.load(open(H / "gen/stats.json")); BACK = "Back at z = 0, against the wall."
W = dict(
sofa="Deck, library (102.5–167.5°), facing the glass.|", armchair_wing="Deck, library, beside `lamp_tripod` and `side_table`.|", armchair_campaign="Deck library or Helm; light enough to have been moved.|", settle="Deck or a landing.|", bench_plain="Landings, Deck, Long.|", window_seat="Deck, under the outer glass.|A run follows the ring: turn 5° per piece.", stool_drafting="Chart loft, blackboards.|", car_seat="The glazed cars.|Bolted down; faces +Z.", footstool="With `armchair_wing` or the sofa.|", desk_chair="Main desk, on its +Z side, turned 180°.|",
lamp_desk_partners="Any large desk.|Origin under the base: place at desk-top height.", lamp_picture="Over framed sheets.|Wall piece, back at z = 0. Put it at the height of the frame's top, about 2.05 m.", lamp_blackboard="Over any blackboard, wall or easel.|Clamps to the board's top edge: same x, z and yaw as the board, y = its top (2.13 m for `board_skin`).", lamp_standard="Deck library, beside the sofa.|", lamp_tripod="Beside the wing chair.|",
desk_main="Deck, main desk (45–100°).|Sitter at +Z; the return is on their right. Use this or the dressed one.", desk_main_dressed="Deck, main desk (45–100°).|**Once in the ship.** Contains `desk_main`: about 40k in all.",
table_reading_long="Deck, library, along the ring.|Includes two `desk_brass` lamps.", table_reading_drum="Deck, library, or a drum's widest terrace.|Stand clear on all sides.", bookcase_ring_inner="Deck, inner wall, r 35.5.|" + BACK + " One per 5° facet, centred between ribs; neighbours meet.", bookcase_ring_outer="Deck, outer wall, r 40.4, under the glass.|" + BACK + " One per 5° facet.", bookcase_ring_post="Between two `bookcase_ring_inner`, on the rib.|" + BACK, bookcase_revolving="By an armchair.|", lectern="Long room, before the one chair.|Audience at +Z, speaker at −Z.",
display_frame="Anywhere a wide sheet is wanted off the wall.|Hang a wall piece at the same position and yaw.", display_frame_maps="Deck or Chart loft.|Contains `charting/hanging_maps`; don't place both.", display_frame_rejected="Chart loft or Deck.|Contains `charting/rejected_maps_wall`; don't place both.", display_frame_drying="Deck kitchen or Chart loft.|Contains `instruments/drying_line`; don't place both.",
easel_wide="Under `charting/board_two_ranges`.|Same position and yaw as the board.", easel_mid="Under `charting/board_skin`.|Same position and yaw as the board; the third leg needs 0.8 m behind.", easel_small="Under `board_wiped` or `board_house`.|Same position and yaw as the board. Made for `board_wiped`; raise `board_house` by 0.07 m so that it sits on the ledge.",
coat_rail="Helm, terrace 1.|" + BACK, kitchen_dresser="Deck, kitchen (222.5–302.5°).|" + BACK, bed_deck_settle="Deck, under the glass, back to the outer wall.|**Once in the ship.** Contains `personal/telescope`, which aims −Z.", coffee_drip="Long room or Deck kitchen.|The drops fall by script, one a second.", side_table="By any chair.|", folding_screen="Deck, by the bed.|", umbrella_stand="By a landing door or the coat rail.|", supper_trolley="Deck, between the kitchen and the library.|")
assert set(W) == set(S), set(W) ^ set(S)
def light(n):
    t = (H / f"{n}.tscn").read_text(); s = t.count('type="SpotLight3D"'); o = t.count("fixture.gd") and 1 or t.count('type="OmniLight3D"'); L = [f"{k} {q}" for k, q in ((o, "omni"), (s, "spot")) if k]
    L = ", ".join(L) + (" (shadow)" if re.search(r"shadow_enabled = true|^shadows = true", t, re.M) else ""); return {"table_reading_long": "two desk lamps"}.get(n, L or "–")
R, I = [], []
for n in W:
    note, s, tri, _ = S[n]; go, how = W[n].split("|"); tri += S["desk_main"][2] * (n == "desk_main_dressed"); e = "[E] " * ("note.gd" in (H / f"{n}.tscn").read_text()); sz = " × ".join(f"{q:.2f}" for q in (S["desk_main"][1] if n == "desk_main_dressed" else s)); b = f"**{tri/1000:.0f}k**" if tri >= 30000 else f"{max(1, round(tri/1000))}k"
    R.append(f"| `{n}` | {sz} | {tri:,} | {light(n)} | {go} | {note}. | {(e + how).strip() or '–'} |"); I.append(f"| `furniture/{n}` | {note}. | {sz} | +Z | {light(n)} | {b} | {(e + go + ' ' + how).strip()} |")
(H / "README.md").write_text(f"""# Furniture: desks, library, seating, a bed, frames, lamps

{len(W)} scenes, bench `places/arm-props-furniture/` (judged run: `places/arm-props-furniture/_shots/20270101-223157-shots`). All are in `props/INDEX.md` too.

- **Front faces +Z.** Origin is on the floor at the footprint centre, except where the last column says otherwise.
- Sizes are width × depth × height in metres. Triangles leave out scenes placed inside (telescope, maps, book sets).
- **Over 15k triangles on purpose:** the main desk, sofa, dresser, bed, coat rail and wing chair are the ones to look at closely. The drum table, the inner bookcase and the window seat are slightly over.
- **Overlap:** `props/fittings/` also has a lectern, picture, blackboard and standard lamps, `map_frame` and `board_feet`. Choose one set for each room.
- Brass and glass need a `ReflectionProbe` in the room.

| scene | size | triangles | own lights | where it goes | what it is | placement |
|---|---|---|---|---|---|---|
""" + "\n".join(R) + """

## Rebuilding

From the repo root: `gen/make_mats.py` (needs numpy, pillow), `gen/make.py [names]` (numpy, numba), `python3 gen/bench.py [names]`, `gen/docs.py`.
`seating, desks, library, lamps, displays, home` hold the pieces; `fkit.py` holds the joinery, upholstery and wear helpers.
""")
p = H.parent / "INDEX.md"; t = p.read_text(); head = "## Furniture: desks, library, seating, bed, frames, lamps"; old = t.index("\n" + head) if head in t else None
if old is not None: nx = t.find("\n## ", old + 5); t = t[:old] + (t[nx:] if nx > 0 else "")
t = t.rstrip("\n") + f"\n\n{head} ({len(W)})\n\nPlacement in full: [furniture/README.md](furniture/README.md).\n\n| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |\n|---|---|---|---|---|---|---|\n" + "\n".join(I) + "\n"
n = sum(int(k) for k in re.findall(r"^## .*\((\d+)\)$", t, re.M)); t = re.sub(r"^\d+ scenes in \w+ folders", f"{n} scenes in {['seven','eight','nine'][len(re.findall(r'^## .*\((?:\d+)\)$', t, re.M)) - 7]} folders", t, flags=re.M); t = t.replace("`personal` and `fittings` face +Z", "`personal`, `fittings` and `furniture` face +Z"); p.write_text(t)
print(n, "scenes indexed")
