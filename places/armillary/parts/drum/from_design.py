"""Writes the six drum scenes (drum_<id>.tscn) from places/armillary/design.toml, each rooted at the drum's start end with
the right turn, lean, slot, floors and stairs. Instance one at the position printed here and leave its rotation alone.
Run from the repo root:  python3 places/armillary/parts/drum/from_design.py
If the design moved a doorway, first run it with --doors (drums only), then places/arm-drum/tools/measure.gd, then it again."""
import json, math, pathlib, sys, tomllib
sys.path[:0] = ["tools", str(pathlib.Path(__file__).parent)]
from wander import design_shells as shl
import links
H = pathlib.Path(__file__).parent
T = tomllib.load(open("places/armillary/design.toml", "rb"))
SLOT_W = 60
# the agent's choices: floor finish, sleeping berths, doorways (stations and Deck stairs as in gen_design.py)
FIN = {"stores": ["lino", "cork", "boards"], "long": ["boards", "cork", "cork"], "helm": ["lino", "cork", "cork", "cork", "boards"],
       "listen": ["boards", "cork", "cork", "cork", "boards"]}
BERTH = {"stores": [(1, -1.1, 0.95)], "long": [(1, -1.9, 0.1)], "helm": [(1, -1.7, 0.4)], "listen": [(3, -0.7, 1.3)]}
DECK = {"stores": 0, "long": 0}                      # the floor with a plain south doorway to the Deck's stair
COLLAR = {"helm": (1, 0), "listen": (1, 0)}          # Helm and Listening room: the exterior builder makes the outer collar
RINGS = {"stores": ["inner"], "long": ["inner"], "helm": ["middle"], "listen": ["middle"], "chart": ["inner", "middle"], "lens": ["inner", "middle"]}
MEASURED = "--doors" not in sys.argv
M = json.load(open("places/arm-drum/tools/measure.json"))          # where each doorway meets the outside: see README, "If the design moves"
STOPS = {}
def scene(s):
    i = s["id"]; p, q = s["from"], s["to"]
    c = shl.cylinder(p, q, 4, s["slot"], SLOT_W, 24)
    L = math.degrees(math.asin(c["sin"])); hx, hz = c["axis"][0] / c["cos"], c["axis"][2] / c["cos"]
    yaw = math.degrees(math.atan2(-hx, -hz))
    right = (-hz, 0, hx); n = (-c["sin"] * hx, c["cos"], -c["sin"] * hz); e = c["e1"]
    ang = math.degrees(math.atan2(sum(a * b for a, b in zip(e, n)), sum(a * b for a, b in zip(e, right))))
    sp = [x for x in T["space"] if x.get("shell") == i]
    fl = [x for x in sp if x.get("kind") != "stair"]; st = [x for x in sp if x.get("kind") == "stair"]
    tower = len(fl) > 5
    F = []
    for k, x in enumerate(fl):
        d = {"level": round(x["level"] - p[1], 3), "finish": FIN.get(i, ["boards"] * 8)[k] if not tower else ("cork" if k % 2 else "boards")}
        if "run" in x: d["run"] = x["run"]
        if "notch" in x: d["notch"] = [x["notch"][0], round(x["notch"][1] - 0.45, 2), *x["notch"][2:]]   # longer, for 2.1 m over the lower steps
        F.append(d)
    S = [{"run": x["run"], "level": round(x["level"] - p[1], 3), "top": round(x["top"] - p[1], 3), "across": x["across"], "width": max(1.0, x["width"]), "open": tower} for x in st]
    D = []
    if i in DECK: D.append({"floor": DECK[i], "side": "S", "at": 0})
    ways = [(ring, links.from_design(T, i, ring)) for ring in RINGS[i]]
    for _, w in ways: D.append({"floor": w["floor"], "side": w["side"], "at": w["at"], "leaf": False})      # open into its passage
    B = [{"edge": a, "across": [b, c2]} for a, b, c2 in BERTH.get(i, [])]
    cs, ce = COLLAR.get(i, (1, 1))
    j = json.dumps
    out = f'''[gd_scene format=3]

; Written by from_design.py. Put it at {tuple(round(v, 2) for v in links.origin(i))} in the ship; the turn is already in it.
[ext_resource type="Script" path="res://places/armillary/parts/drum/drum.gd" id="d"]

[node name="Drum{i.capitalize()}" type="Node3D"]
rotation_degrees = Vector3(0, {yaw:.3f}, 0)
script = ExtResource("d")
lean = {L:.2f}
length = {c["len"]:.2f}
slot_angle = {ang:.1f}
slot_width = {SLOT_W}.0
glass_end = "{'start' if s['glass'] == 'from' else 'end'}"
floors = {j(F)}
stairs = {j(S)}
doors = {j(D)}
berths = {j(B)}
collar_start = {str(bool(cs)).lower()}
collar_end = {str(bool(ce)).lower()}
'''
    out = out.replace('id="d"]\n', 'id="d"]\n[ext_resource type="Script" path="res://places/armillary/parts/drum/drum_link.gd" id="l"]\n', 1)
    for k, (ring, w) in enumerate(ways if MEASURED else [], len(D) - len(ways)):
        q = M[i]["doors"][k]; land = w["land"]
        ln = (links.tower if w["stair"] else links.gallery)(i, ring, (q[0], F[w["floor"]]["level"], -q[2]), w)
        links.glaze(ln["rooms"], ln.get("flights", []), ln["openings"], i, L)
        links.check(f"{i}/{ring}", i, ln, L)
        ln = json.loads(json.dumps(ln), parse_float=lambda v: round(float(v), 4))
        out += f'\n[node name="To{ring.capitalize()}Car" type="Node3D" parent="."]\nscript = ExtResource("l")\n' + "".join(f"{a} = {j(b)}\n" for a, b in ln.items())
        STOPS[f"{i}/{ring}"] = {"landing": [round(v, 3) for v in land["o"]], "z": [round(v, 4) for v in land["z"]], "station_dir": [round(v, 4) for v in land["dir"]], "door": D[k], "ribbon": links.ribbon(i, ring, land["dir"]), "flight": ln.get("flights", [None])[0]}
    (H / f"drum_{i}.tscn").write_text(out)
    p = [round(v, 2) for v in links.origin(i)]
    print(f"{i:7} at {p} yaw {yaw:.1f} lean {L:.1f} slot {ang:.0f} floors {len(F)}")
for s in T["shell"]:
    if s["id"] != "sun": scene(s)
if MEASURED: (H / "stops.json").write_text(json.dumps(STOPS, indent=1))
