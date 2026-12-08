#!/usr/bin/env python3
"""Extract standalone furniture props from module scenes (assets/shared/modules/source/*.tscn).

Copies named top-level node subtrees out of a module .tscn, re-roots them at the prop's
base centre (undoing the group's x/z position), turns them so the front faces -Z, pulls in
exactly the ext_resource / sub_resource entries they reference (transitively), and writes
assets/shared/props/furniture/<name>.tscn with root `metadata/summary`.

Nothing in the modules is edited; they are only read.

Run (from anywhere, stdlib only):
    python3 assets/shared/props/generators/extract_module_prop.py            # all props
    python3 assets/shared/props/generators/extract_module_prop.py bed_motel nightstand
    python3 assets/shared/props/generators/extract_module_prop.py --list

Edit the PROPS table below to add or retune a prop.  Fields:
    module   file under assets/shared/modules/source/ (without .tscn)
    nodes    top-level node names to copy (one Node3D group, or a CSG set / furniture set)
    yaw      degrees of extra turn about Y that brings the front to -Z
             (front now -X: -90; +X: 90; +Z: 180; -Z: 0).  Group rotations are kept.
    anchor   (x, z) in module space that becomes the origin; default = position of nodes[0]
    hide     paths (relative to the copied nodes) that get `visible = false` via an
             instance override, e.g. "Tv/Crt/Keyboard"
    summary  root metadata/summary text
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "assets/shared/modules/source"
OUT = ROOT / "assets/shared/props/furniture"

PROPS = {
    # bed_motel, dresser_motel, wardrobe_motel are generated directly by gen_room_furniture.py (2026-12-07)
    # and road_room instances them; extracting them here would make a scene that instances itself.
    "ice_machine": dict(
        module="road_walkway", nodes=["IceMachine"], yaw=180, root="IceMachine",
        summary="Motel ice machine, steel cabinet with lit ICE panel, scoop door, coin slot, 0.94x0.64x1.8 m, from road_walkway IceMachine, collider: CSG"),
    "bed_single_home": dict(
        module="home_bedroom", nodes=["Bed"], yaw=180, root="BedSingleHome",
        summary="Single bed with covers, 1.0x2.11x0.92 m, from home_bedroom Bed (arctic_single_bed), collider: box"),
    "nightstand": dict(
        module="home_bedroom", nodes=["Nightstand"], yaw=180, root="Nightstand",
        summary="Painted wooden nightstand with drawer, 0.5x0.51x0.62 m, from home_bedroom Nightstand, collider: box"),
    "dresser_home": dict(
        module="home_bedroom", nodes=["Dresser"], yaw=180, root="DresserHome",
        summary="Painted wooden dresser, drawers and doors, 1.13x0.59x0.83 m, from home_bedroom Dresser, collider: box"),
    "wardrobe_home": dict(
        module="home_bedroom", nodes=["Wardrobe"], yaw=-90, root="WardrobeHome",
        summary="Panelled walnut wardrobe (generated, gen_homefit.py), two frame-and-panel doors, brass knobs, crown, 1.16x0.63x2.09 m, from home_bedroom Wardrobe, collider: box"),
    "reception_counter": dict(
        module="road_office", nodes=["Counter"], yaw=180, root="ReceptionCounter",
        summary="Motel reception counter with register, bell, ledger, 2.56x0.7x1.2 m, from road_office Counter, collider: CSG"),
    "washer_coin": dict(
        module="road_laundromat", nodes=["Washer1"], yaw=90, root="WasherCoin",
        summary="Coin laundromat front-loading washer, 0.77x0.72x0.95 m, from road_laundromat Washer1, collider: CSG"),
    "fridge_kitchen": dict(
        module="home_kitchen", nodes=["Fridge"], yaw=180, root="FridgeKitchen",
        summary="Kitchen fridge-freezer (generated, gen_homefit.py) with rounded corners, door seam, handles, magnet and note, 0.74x0.75x1.67 m, from home_kitchen Fridge, collider: box"),
    "stove_kitchen": dict(
        module="home_kitchen", nodes=["Stove"], yaw=180, root="StoveKitchen",
        summary="Electric stove with dials and oven door, 0.55x0.6x0.89 m, from home_kitchen Stove (electric_stove), collider: box"),
    "kitchen_table_set": dict(
        module="home_kitchen", nodes=["Table", "Tablecloth", "ChairN1", "ChairN2", "ChairS"], yaw=0, root="KitchenTableSet",
        summary="Dining table with a gingham tablecloth and 3 painted chairs, about 2.4x1.7x0.95 m, from home_kitchen Table set, collider: boxes"),
    "sofa_home": dict(
        module="home_living", nodes=["Sofa"], yaw=90, root="SofaHome",
        summary="Three-seat fabric sofa, 2.3x0.9x0.83 m, from home_living Sofa (arctic_sofa), collider: box"),
    # tv_stand_crt: home_living Tv is now props/home/tv_old_on_table; furniture/tv_stand_crt.tscn is kept as it was
}


def split_blocks(text):
    """Return a list of (header_line, [body_lines]); the first is the gd_scene header."""
    blocks, cur = [], None
    for line in text.splitlines():
        if line.startswith("["):
            cur = (line, [])
            blocks.append(cur)
        elif cur is not None:
            cur[1].append(line)
    for _, body in blocks:
        while body and body[-1] == "":
            body.pop()
    return blocks


def attr(header, key):
    m = re.search(r'\b%s="([^"]*)"' % key, header)
    return m.group(1) if m else None


def ids_in(lines):
    return set(re.findall(r'(?:Ext|Sub)Resource\("([^"]+)"\)', "\n".join(lines)))


def shift_position(body, ax, az):
    out, done = [], False
    for ln in body:
        m = re.match(r"position = Vector3\(([^,]+), ([^,]+), ([^)]+)\)", ln)
        if m and not done:
            x, y, z = (float(g) for g in m.groups())
            ln = "position = Vector3(%s, %s, %s)" % (fmt(x - ax), fmt(y), fmt(z - az))
            done = True
        out.append(ln)
    if not done and (ax or az):
        out.insert(0, "position = Vector3(%s, 0, %s)" % (fmt(-ax), fmt(-az)))
    return out


def fmt(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def extract(name, spec):
    blocks = split_blocks((SRC / (spec["module"] + ".tscn")).read_text())
    ext = {attr(h, "id"): (h, b) for h, b in blocks if h.startswith("[ext_resource")}
    sub = {attr(h, "id"): (h, b) for h, b in blocks if h.startswith("[sub_resource")}
    sub_order = [attr(h, "id") for h, _ in blocks if h.startswith("[sub_resource")]
    ext_order = [attr(h, "id") for h, _ in blocks if h.startswith("[ext_resource")]
    names = spec["nodes"]

    def top_of(parent):
        if parent is None or parent == ".":
            return None
        return parent.split("/")[0]

    # find first node's position as anchor
    first = next(b for h, b in blocks if h.startswith("[node") and attr(h, "name") == names[0]
                 and attr(h, "parent") == ".")
    if "anchor" in spec:
        ax, az = spec["anchor"]
    else:
        pos = next((re.match(r"position = Vector3\(([^,]+), ([^,]+), ([^)]+)\)", ln) for ln in first
                    if ln.startswith("position")), None)
        ax, az = (float(pos.group(1)), float(pos.group(3))) if pos else (0.0, 0.0)

    nodes, editables = [], []
    for h, b in blocks:
        if h.startswith("[node"):
            nm, par = attr(h, "name"), attr(h, "parent")
            if par == "." and nm in names:
                nh = h.replace('parent="."', 'parent="Pivot"')
                nodes.append((nh, shift_position(b, ax, az)))
            elif par not in (None, ".") and top_of(par) in names:
                nodes.append((h.replace('parent="%s"' % par, 'parent="Pivot/%s"' % par), list(b)))
        elif h.startswith("[editable"):
            p = attr(h, "path")
            if p.split("/")[0] in names:
                editables.append('[editable path="Pivot/%s"]' % p)

    # hides via instance overrides
    for path in spec.get("hide", []):
        parent, nm = path.rsplit("/", 1)
        nodes.append(('[node name="%s" parent="Pivot/%s"]' % (nm, parent), ["visible = false"]))
        ed = '[editable path="Pivot/%s"]' % parent
        if ed not in editables:
            editables.append(ed)

    # transitive resource closure
    need = set()
    for _, b in nodes:
        need |= ids_in(b)
    for h, _ in nodes:
        need |= ids_in([h])
    todo = list(need)
    while todo:
        i = todo.pop()
        if i in sub:
            for j in ids_in(sub[i][1]):
                if j not in need:
                    need.add(j)
                    todo.append(j)

    lines = ["[gd_scene format=3]", ""]
    for i in ext_order:
        if i in need:
            lines.append(ext[i][0])
    lines.append("")
    for i in sub_order:
        if i in need:
            lines.append(sub[i][0])
            lines += sub[i][1]
            lines.append("")
    lines.append('[node name="%s" type="Node3D"]' % spec["root"])
    lines.append('metadata/summary = "%s"' % spec["summary"].replace('"', "'"))
    lines.append("")
    lines.append('[node name="Pivot" type="Node3D" parent="."]')
    if spec["yaw"]:
        lines.append("rotation_degrees = Vector3(0, %s, 0)" % fmt(spec["yaw"]))
    lines.append("")
    for h, b in nodes:
        lines.append(h)
        lines += b
        lines.append("")
    lines += editables
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (name + ".tscn")
    path.write_text("\n".join(lines).rstrip("\n") + "\n")
    return path


def main(argv):
    if "--list" in argv:
        for k, v in PROPS.items():
            print("%-20s %s: %s" % (k, v["module"], ", ".join(v["nodes"])))
        return
    want = [a for a in argv if not a.startswith("-")] or list(PROPS)
    for n in want:
        print("wrote", extract(n, PROPS[n]).relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
