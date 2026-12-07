#!/usr/bin/env python3
"""Generate places/arctic-station-v2/place.tscn (rail line v2) from the v1 master.

v1 (places/arctic-station/place.tscn) stays the single source for every wing, override and setting; this
script only applies the rail-v2 differences, so the two places can't drift. Re-run it after any edit to the
v1 master:  python3 places/arctic-station-v2/make_v2.py   then   ./wander check arctic-station-v2

Differences (docs/arctic-prep/RAIL_V2.md):
  - Crossing instance -> wings/crossing_v2.tscn (same position, z -116); FarRoom -> (0, 0.8824, -262).
  - Master nodes the v2 wing makes redundant are dropped: DockAGapPlate, DockALink, DockBLink (the wing carries
    its own dock links) and the CallB position override (the wing already puts call box B at x -1.06).
  - Snowfield re-centred to (60, -100), size 400, so it reaches z -300: v1's rects are shifted into the new
    local frame, v1's crossing/far-room rects are replaced by the v2 crossing's (from places/as-crossing-v2)
    plus the v2 far-room flat area (master x -14..9.5, z -278..-258).
  - A few shot markers for the v2 views, and CarPose (inert unless CROSS_P is set) for mid-ride shots.
Kept from v1 and still needed: CallBoxA car path, DockStub hidden, far-room waypoints 1101..1105, SkyAdvanceWB.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "places/arctic-station/place.tscn"
DST = ROOT / "places/arctic-station-v2/place.tscn"

text = SRC.read_text()

# ---- split into blocks: each [header] with its body; ';' comment lines attach to the following block
head, blocks, cur, pending = [], [], None, []
for line in text.splitlines():
    if line.startswith("["):
        cur = pending + [line]
        pending = []
        blocks.append(cur)
    elif line.startswith(";"):
        pending.append(line)
    elif cur is None:
        head.append(line)
    else:
        cur.append(line)
if pending:
    blocks.append(pending)


def hdr(b):
    return next((l for l in b if l.startswith("[")), "")


def is_node(b, name, parent="."):
    h = hdr(b)
    return h.startswith(f'[node name="{name}"') and f'parent="{parent}"' in h


DROP = [("DockAGapPlate", "."), ("Shape", "DockAGapPlate"), ("DockALink", "."), ("DockBLink", "."),
        ("CallB", "Crossing")]
found = set()
out = []
for b in blocks:
    h = hdr(b)
    d = next(((n, p) for n, p in DROP if is_node(b, n, p)), None)
    if d:
        found.add(d)
        continue
    if h.startswith('[sub_resource type="BoxShape3D" id="dock_a_gap"]'):
        continue
    out.append(b)
missing = set(DROP) - found
assert not missing, f"v1 master changed; not found: {missing}"


def edit(name, parent, fn):
    for b in out:
        if is_node(b, name, parent):
            b[:] = fn(b)
            return
    raise SystemExit(f"node {name} (parent {parent}) not in v1 master")


def setprop(b, key, value):
    for i, l in enumerate(b):
        if l.startswith(key + " = "):
            b[i] = f"{key} = {value}"
            return b
    # new properties go at the end: Godot drops a script property set before the `script =` line
    while b and b[-1] == "":
        b.pop()
    b.append(f"{key} = {value}")
    b.append("")
    return b


# ---- ext_resources
for b in out:
    if hdr(b).startswith("[ext_resource") and 'id="crossing"' in hdr(b):
        b[b.index(hdr(b))] = hdr(b).replace("wings/crossing.tscn", "wings/crossing_v2.tscn")
EXTRA_EXT = ['[ext_resource type="Script" path="res://places/as-crossing/car_pose.gd" id="v2pose"]']
last_ext = max(i for i, b in enumerate(out) if hdr(b).startswith("[ext_resource"))
out.insert(last_ext + 1, EXTRA_EXT)

# ---- root
root = next(b for b in out if hdr(b).startswith('[node name="ArcticStation"'))
root[root.index(hdr(root))] = '[node name="ArcticStationV2" type="Node3D"]'
setprop(root, "title", '"Arctic Station (rail v2)"')
setprop(root, "blurb", '"A research station in a blizzard: boot room, commons, a 144 m glass library, a tower, L-1, '
        'an observatory, a 170 m rail ride over a crevasse to a far room in the storm, and an ice cavern."')

# ---- far room
edit("FarRoom", ".", lambda b: setprop(b, "position", "Vector3(0, 0.882353, -262)"))
for b in out:
    if b and b[0].startswith("; ---") and "RAIL LINE (v1)" in b[0]:
        b[0] = b[0].replace("RAIL LINE (v1)", "RAIL LINE (v2: wings/crossing_v2.tscn, far room at z -262)")

# ---- snowfield
def rects(s):
    return [tuple(float(x) for x in m.split(",")) for m in re.findall(r"Rect2\(([^)]*)\)", s)]


def fmt(rs):
    def n(v):
        return ("%.3f" % v).rstrip("0").rstrip(".")
    return "Array[Rect2]([" + ", ".join("Rect2(%s)" % ", ".join(n(v) for v in r) for r in rs) + "])"


V1_C, V2_C = (60.0, -10.0), (60.0, -100.0)
DZ = V1_C[1] - V2_C[1]   # +90: v1-local z -> v2-local z
# v1 rects of the v1 crossing and far room (dropped; replaced by the v2 crossing's below)
V1_RAIL_FLAT = [(-218, -175, 316, 102), (-66.5, -139.7, 13, 10.7)]
V1_RAIL_HOLES = [(-215, -172, 310, 96), (-64.5, -137.7, 9, 6.7)]
dev = (ROOT / "places/as-crossing-v2/place.tscn").read_text()
dev_flat = rects(re.search(r"^flat_areas = (.*)$", dev, re.M).group(1))
dev_holes = rects(re.search(r"^holes = (.*)$", dev, re.M).group(1))
# the dev place's base rects are v1's shifted (it has no L-1/hut extras); take only its rail rects:
# the first 7 flat rects and the observatory hole are base, and its far-room flat (-67.4, -171.6) is superseded.
DEV_BASE_FLAT = 7
dev_rail_flat = [r for r in dev_flat[DEV_BASE_FLAT:] if r[:2] not in [(-70, 82), (-67.4, -171.6)]]
dev_rail_holes = [r for r in dev_holes if r[:2] != (-65.2, 8.4)]
FAR_V2 = (-14 - V2_C[0], -278 - V2_C[1], 23.5, 20)   # master x -14..9.5, z -278..-258


def snow(b):
    for i, l in enumerate(b):
        if l.startswith("flat_areas = "):
            v1 = [r for r in rects(l) if r not in V1_RAIL_FLAT]
            assert len(v1) == len(rects(l)) - len(V1_RAIL_FLAT), "v1 snowfield rail rects changed"
            b[i] = "flat_areas = " + fmt([(x, z + DZ, w, h) for x, z, w, h in v1] + dev_rail_flat + [FAR_V2])
        elif l.startswith("holes = "):
            v1 = [r for r in rects(l) if r not in V1_RAIL_HOLES]
            assert len(v1) == len(rects(l)) - len(V1_RAIL_HOLES), "v1 snowfield rail holes changed"
            b[i] = "holes = " + fmt([(x, z + DZ, w, h) for x, z, w, h in v1] + dev_rail_holes)
    setprop(b, "position", "Vector3(%g, 0, %g)" % V2_C)
    setprop(b, "size", "400.0")
    # keep v1's dunes: noise sampled at v1-local coordinates
    setprop(b, "noise_offset", "Vector2(%g, %g)" % (V2_C[0] - V1_C[0], V2_C[1] - V1_C[1]))
    return b


edit("Snowfield", ".", snow)
for b in out:
    if is_node(b, "Snowfield"):
        b[:] = ["; Snowfield (v2): v1's rects shifted to centre (60, -100) (local z +90); rail rects from "
                "places/as-crossing-v2; far room v2 flat x -14..9.5, z -278..-258 (master). Generated by make_v2.py."] + \
               [l for l in b if not l.startswith(";")]

# ---- extra nodes (appended at the end)
EXTRA = '''
; ---------------------------------------------------------------- v2 additions (make_v2.py)
; CROSS_P=0..1 parks the car at that fraction of the ride for shots (inert otherwise).
[node name="CarPose" type="Node" parent="."]
script = ExtResource("v2pose")
car = NodePath("../Crossing/RailCar")

[node name="V2DomeSouth" type="Marker3D" parent="."]
position = Vector3(1.6, 4.3, -78.5)
script = ExtResource("marker")
aim = true
aim_at = Vector3(40, 3, 0)
note = "v2: from the dome, looking south at the base"

[node name="V2FarArrive" type="Marker3D" parent="."]
position = Vector3(0.3, 2.5, -259.6)
script = ExtResource("marker")
aim = true
aim_at = Vector3(-1, 1.6, -270)
note = "v2: stepping out of the docked car into the far room"

[node name="V2FarSeatBack" type="Marker3D" parent="."]
position = Vector3(2.0, 2.0824, -264.75)
script = ExtResource("marker")
aim = true
aim_at = Vector3(70, 7, -30)
note = "v2: seated at the far-room table, east window, looking back at the base"
'''

body = "\n".join("\n".join(b) for b in out)
DST.parent.mkdir(parents=True, exist_ok=True)
gen = "; GENERATED by places/arctic-station-v2/make_v2.py from places/arctic-station/place.tscn. Do not edit; re-run it.\n"
txt = "\n".join(head) + ("\n" if head else "") + body.rstrip() + "\n" + EXTRA
# header comment after the [gd_scene] line
first, rest = txt.split("\n", 1)
DST.write_text(first + "\n" + gen + rest)
print("wrote", DST.relative_to(ROOT))
