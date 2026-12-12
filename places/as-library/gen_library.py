#!/usr/bin/env python3
"""Writes places/arctic-station/wings/library.tscn (the library wing) and places/as-library/place.tscn
(its dev place) from the numbers in docs/arctic-prep/MASTER_PLAN.md §2.3 / §4.4.

A dev tool, not part of the game: the output is a plain, hand-editable .tscn (data, not a generator
at runtime). The repeated parts (52 + 52 shelf runs, posts, lights) are emitted from the tables below
so the master-plan arithmetic stays in one place. If you hand-edit the .tscn afterwards, this script is
stale: edit the scene directly from then on.

Wing frame: local = master - (79.5, 0, 0). x along the library (west -72 .. east +72), z across
(north -4 .. south +4), y up.
"""
import json
import math
import os
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WING = ROOT / os.environ.get("LIB_WING_OUT", "places/arctic-station/wings/library.tscn")   # LIB_WING_OUT: scratch copy for bisecting
DEV = ROOT / "places/as-library/place.tscn"
OX = 79.5  # wing origin, master x
GODOT = os.environ.get("WANDER_GODOT", str(Path.home() / ".local/opt/godot/Godot_v4.7.2-stable_linux.x86_64"))

# Nave section (user, 2026-12-06: "a bit narrower"): 6.8 m between the glass, galleries |z| 2.1..3.4.
HW = 3.4             # half width (glass at |z| 3.4)
RISE = 2.7           # vault rise above the 5.4 eaves: crown 8.1 (a touch more pointed than 3.0 on 8 m)
CROWN = 5.4 + RISE
GAL_IN = 1.65        # gallery inner edge |z| (v5: was 2.1; deeper gallery over back-to-back cases + a back aisle)
GAL_W = HW - GAL_IN  # gallery depth 1.3

# Snow on the vault (GlassVault snow_*): north ("e" in the rotated vault) is windward.
SNOW = {"height": 3.6, "peak": 7.8, "dune_len": 42.0, "lee": 0.82, "seed": 2}


def dune_heights():
    """Crest height of the drift on each side every 0.5 m along the hall (x -72..72), sampled with
    the kit's own noise by places/as-library/lib_dunes.gd. Returns (north, south) lists of 289."""
    env = dict(os.environ, SEED=str(SNOW["seed"]), DLEN=str(SNOW["dune_len"]), PEAK=str(SNOW["peak"]),
               H0=str(SNOW["height"]), LEE=str(SNOW["lee"]), CROWN=str(CROWN))
    out = subprocess.run([GODOT, "--headless", "--script", str(ROOT / "places/as-library/lib_dunes.gd")],
                         env=env, capture_output=True, text=True, cwd=ROOT).stdout
    line = [l for l in out.splitlines() if l.startswith("[[")][0]
    n, so = json.loads(line)
    return n, so


def daylight_bands():
    """Indoors boxes along the hall: (x0, x1, daylight). Buried stretches get less of the storm's
    light, open ones more, so the walk passes through bands of gloom and pale light."""
    n, so = dune_heights()
    bays = []
    for b in range(32):
        seg = slice(b * 9, b * 9 + 10)
        hn = sum(n[seg]) / len(n[seg])
        hs = sum(so[seg]) / len(so[seg])
        h0, lee = SNOW["height"], SNOW["lee"]
        pk = min(SNOW["peak"], CROWN - 0.3)
        pk_lee = h0 * lee + (pk - h0) * lee * 0.6
        bur = ((hn - h0) + (hs - h0 * lee)) / ((pk - h0) + (pk_lee - h0 * lee))
        bays.append(min(1.0, max(0.0, bur)))
    sm = [(bays[max(0, i - 1)] + 2 * bays[i] + bays[min(31, i + 1)]) / 4 for i in range(32)]
    lo, hi = min(sm), max(sm)
    sm = [(v - lo) / max(hi - lo, 1e-3) for v in sm]   # full range: the most buried bay gets DAY_BURIED
    dl = [round((DAY_OPEN - (DAY_OPEN - DAY_BURIED) * b) / 0.04) * 0.04 for b in sm]
    bands = []
    for i, d in enumerate(dl):
        x0, x1 = -HALF + BAY * i, -HALF + BAY * (i + 1)
        if bands and abs(bands[-1][2] - d) < 1e-6:
            bands[-1] = (bands[-1][0], x1, d)
        else:
            bands.append((x0, x1, d))
    return bands


DAY_OPEN, DAY_BURIED = 0.5, 0.16


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def v3(x, y, z):
    return f"Vector3({f(x)}, {f(y)}, {f(z)})"


class Scene:
    def __init__(self):
        self.ext = []      # (type, path, id)
        self.sub = []      # text blocks
        self.nodes = []    # text blocks

    def ext_res(self, typ, path, rid):
        self.ext.append((typ, path, rid))
        return rid

    def sub_res(self, text):
        self.sub.append(text.strip("\n"))

    def node(self, name, typ=None, parent=".", props=None, instance=None, script=None, groups=None):
        head = f'[node name="{name}"'
        if typ:
            head += f' type="{typ}"'
        if parent is not None:
            head += f' parent="{parent}"'
        if instance:
            head += f' instance=ExtResource("{instance}")'
        if groups:
            head += " groups=[" + ", ".join(f'"{g}"' for g in groups) + "]"
        head += "]"
        lines = [head]
        if script:
            lines.append(f'script = ExtResource("{script}")')
        for k, v in (props or {}).items():
            lines.append(f"{k} = {v}")
        self.nodes.append("\n".join(lines))

    header = []

    def text(self):
        out = ["[gd_scene format=3]", ""] + self.header
        for typ, path, rid in self.ext:
            out.append(f'[ext_resource type="{typ}" path="{path}" id="{rid}"]')
        out.append("")
        for s in self.sub:
            out.append(s)
            out.append("")
        skip = [k for k in os.environ.get("LIB_SKIP", "").split(",") if k]   # bisecting: drop node paths
        for n in self.nodes:
            if skip:
                import re
                m = re.match(r'\[node name="([^"]+)"(?:[^\]]*?parent="([^"]*)")?', n)
                if m and m.group(2) is not None:
                    path = m.group(1) if m.group(2) == "." else m.group(2) + "/" + m.group(1)
                    if any(path == k or path.startswith(k + "/") for k in skip):
                        continue
            out.append(n)
            out.append("")
        return "\n".join(out)


# ----------------------------------------------------------------------------- geometry (§2.3)
HALF = 72.0          # vault interior x -72..72
COL0 = -72.0         # column lines at COL0 + 4.5 k (master 7.5 + 4.5 k)
BAY = 4.5
COLW = 0.28
RUN = 2.85
GAP = 1.37
FACE = 3.08          # shelf faces at |z| 3.08 (backs on the glass at 3.4)
DEPTH = 0.32
GAL_Y = 3.4
# v4 (docs/arctic-prep/LIBRARY_V4.md): ground cases stand under the gallery and carry it.
CASE_F = 1.67        # v5: nave case fronts |z| (just behind the gallery fascia at 1.638)
CASE_D = 0.28        # nave-facing case depth
AISLE_D = 0.22       # aisle-facing case depth (back to back with the nave case)
CASE_B = CASE_F + CASE_D + AISLE_D   # 2.17: aisle face of the double case; the back aisle runs from here
OUT_F = 3.12         # outer low cases (against the glass, every other bay): faces |z|, backs on the glass
OUT_H = 1.25
CASING = 3.08        # walnut casings round the vault columns: faces |z|
SEAT_PAUSE_W = 2.1   # pauses holding a window seat are wider so the seat sits clear of the way through
CASE_H = 3.2         # floor to the gallery's edge-channel underside
PAUSE_W = 1.5        # breaks in the case wall, mid-bay on odd k
# ============================================================================ CENTRE ZONE
# Everything that depends on library_centre's design is here, from docs/arctic-prep/CENTRE_V2.md
# (2026-12-06). Wing-local x (master - 79.5).
CENTRE_SHELF = 6.0         # lower and gallery shelves stop at |x| = 6 (master 73.5 / 85.5)
CENTRE_GAL = 6.0           # gallery decks end at |x| = 6 on the centre's bridge decks (master 73.5 / 85.5)
CENTRE_POST_SKIP = {15, 16, 17}   # gallery posts on column lines k left out (bridge columns carry the ends)
# arm rise 2.7 so its crown (8.1) is not above the narrowed trunk's (kit rule); CENTRE_V2 had 3.0 on 8.4
CENTRE_CROSSING = '[{"at": 0.0, "side": "ew", "width": 12.0, "wall_height": 5.4, "rise": 2.7, "groin": true}]'
# ============================================================================
CENTRE_LO, CENTRE_HI = -CENTRE_SHELF, CENTRE_SHELF


def col(k):
    return COL0 + BAY * k


def pauses():
    """x centres of the pauses in the ground cases (both sides): mid-bay on odd k, west arm and mirrored."""
    out = []
    for k in range(1, 16, 2):
        x = col(k) + BAY / 2
        if x + PAUSE_W / 2 < CENTRE_LO - 0.5:
            out += [x, -x]
    return sorted(out)


def pause_w(x, sz):
    return SEAT_PAUSE_W if any(abs(x - gx) < 0.01 and sz == s2 for gx, s2 in WINDOW_SEATS) else PAUSE_W


def lower_runs(side):
    """(x0, x1, half, i): ground cases on one side ("N"/"S") between the pauses, end walls to |x| = CENTRE_SHELF."""
    sz = -1 if side == "N" else 1
    out = []
    for half, (a, b) in (("W", (-HALF, CENTRE_LO)), ("E", (CENTRE_HI, HALF))):
        cuts = [x for x in pauses() if a < x < b]
        edges = [a] + [e for x in cuts for e in (x - pause_w(x, sz) / 2, x + pause_w(x, sz) / 2)] + [b]
        for i, (u, w) in enumerate(zip(edges[::2], edges[1::2])):
            out.append((u, w, half, i))
    return out


def outer_bays():
    """(x0, x1) of the low cases against the glass in the back aisle: even bays (no pause opposite), between
    the column casings. The odd bays (opposite the pauses) are open glass with the snow strip and frost."""
    out = []
    for k in range(0, 16, 2):
        a, b = col(k) + 0.22, min(col(k + 1) - 0.22, CENTRE_LO)
        if k == 0:
            a = -HALF
        if b - a > 1.0:
            out += [(a, b), (-b, -a)]
    return sorted(out)


def open_bays():
    out = []
    for k in range(1, 16, 2):
        a, b = col(k) + 0.22, col(k + 1) - 0.22
        if b < CENTRE_LO:
            out += [(a, b), (-b, -a)]
    return sorted(out)


def casings():
    return sorted([c for k in range(1, 16) for c in (col(k), -col(k)) if abs(col(k)) > CENTRE_SHELF + 0.3])


def gallery_runs():
    """Wall shelves on the galleries: continuous along the glass (in front of the columns), with a
    1.37 m gap every third bay (k % 3 == 1), above the lower gap there, so you see out over the drift."""
    gaps = []
    for k in range(16):
        if k % 3 == 1 and col(k) + BAY - COLW / 2 < CENTRE_LO:
            c = col(k)
            gaps.append((c + BAY / 2 - PAUSE_W / 2, c + BAY / 2 + PAUSE_W / 2))   # v4: mid-bay, over the pauses
    out = []
    x = -HALF
    for i, (g0, g1) in enumerate(gaps + [(CENTRE_LO, None)]):
        out.append((x, g0, "W", i))
        out.append((-g0, -x, "E", i))
        x = g1
    return out


def build_wing():
    s = Scene()
    s.header = [
        "; Arctic Station library wing (MASTER_PLAN §2.3). Wing frame: local = master - (79.5, 0, 0).",
        "; Written by places/as-library/gen_library.py; edit there while it is in use.",
        "; CENTRE ZONE (depends on library_centre; numbers from docs/arctic-prep/CENTRE_V2.md): Vault.crossings,",
        f"; Galleries/Gallery*W end and Gallery*E start at |x| {f(CENTRE_GAL)}, shelves stop at |x| {f(CENTRE_SHELF)},",
        f"; gallery posts skip column lines k {sorted(CENTRE_POST_SKIP)}, Fascia*/Cap* lengths follow the galleries.", ""]
    s.ext_res("Script", "res://core/kit/glass_vault.gd", "vault")
    s.ext_res("Script", "res://core/kit/snow_drift.gd", "drift")
    s.ext_res("Script", "res://core/kit/shelf_run.gd", "shelf")
    s.ext_res("Script", "res://core/kit/walkway.gd", "walkway")
    s.ext_res("Script", "res://core/kit/steel_stairs.gd", "stairs")
    s.ext_res("Script", "res://core/kit/fixture.gd", "fixture")
    s.ext_res("Script", "res://core/kit/indoors.gd", "indoors")
    s.ext_res("Script", "res://core/kit/markers.gd", "marker")
    s.ext_res("Script", "res://places/arctic-station/wings/lib_shelf_merge.gd" if os.environ.get("LIB_MERGE", "1") == "1"
              else "res://places/arctic-station/wings/lib_no_shadows.gd", "noshadow")
    s.ext_res("Script", "res://places/arctic-station/wings/lib_far_cull.gd", "farcull")
    s.ext_res("Script", "res://places/arctic-station/wings/lib_light_mask.gd", "lightmask")   # no shadows + merges the runs' MultiMeshes
    s.ext_res("Script", "res://core/kit/ambient_zone.gd", "ambzone")
    s.ext_res("Script", "res://places/arctic-station/wings/lib_storm_light.gd", "stormlight")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_hall.ogg", "hall")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_ticks.ogg", "ticks")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_glass_ticks_b.ogg", "ticks_b")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_muffled.ogg", "windglass")
    s.ext_res("PackedScene", "res://assets/shared/props/ladder.tscn", "ladder")
    s.ext_res("PackedScene", "res://assets/shared/props/light_switch.tscn", "switch")
    s.ext_res("PackedScene", "res://assets/shared/props/reading_table_walnut.tscn", "table")
    s.ext_res("PackedScene", "res://assets/shared/props/reading_chair_walnut.tscn", "chair")
    s.ext_res("PackedScene", "res://places/arctic-station/props/lib_whiteboard.tscn", "board")
    s.ext_res("PackedScene", "res://assets/shared/props/book_open.tscn", "bopen")
    s.ext_res("PackedScene", "res://assets/shared/props/book_closed.tscn", "bclosed")
    s.ext_res("PackedScene", "res://assets/shared/props/book_face_down.tscn", "bdown")
    s.ext_res("PackedScene", "res://assets/shared/props/book_stack.tscn", "bstack")
    s.ext_res("PackedScene", "res://assets/shared/props/reading_armchair.tscn", "armchair")
    s.ext_res("PackedScene", "res://assets/library/models/desk_lamp_arm_01/desk_lamp_arm_01.gltf", "desklamp")
    s.ext_res("PackedScene", "res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf", "mug")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_glass.tres", "glass")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_steel.tres", "steel")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_steel_warm.tres", "steelwarm")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_carpet_border.tres", "carpetband")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_frost.tres", "frost")
    s.ext_res("Material", "res://assets/shared/materials/birch_tread.tres", "birchtread")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_lino.tres", "lino")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_oak.tres", "oak")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_oak_dark.tres", "oakdark")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_fascia.tres", "fascia")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_floor.tres", "floor")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_carpet.tres", "carpet")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_panel.tres", "panel")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_curtain.tres", "curtain")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_floor_glass.tres", "floorglass")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_snow_trough.tres", "litsnow")
    s.ext_res("PackedScene", "res://assets/library/models/arctic_floor_lamp/arctic_floor_lamp.gltf", "floorlamp")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_snow.tres", "snow")
    s.ext_res("PackedScene", "res://places/arctic-station/props/lib_catalogue.tscn", "catalogue")
    s.ext_res("PackedScene", "res://places/arctic-station/props/lib_trolley.tscn", "trolley")
    s.ext_res("PackedScene", "res://places/arctic-station/props/lib_ladder.tscn", "libladder")
    s.ext_res("PackedScene", "res://assets/library/models/cardboard_box_01/cardboard_box_01.gltf", "box")

    s.sub_res(f'''[sub_resource type="BoxShape3D" id="zone_shape"]
size = {v3(HALF - CENTRE_GAL, 8.1, 6.8)}''')
    s.sub_res('''[sub_resource type="BoxMesh" id="post_mesh"]
size = Vector3(0.09, 3.2, 0.09)''')
    s.sub_res('''[sub_resource type="BoxShape3D" id="post_shape"]
size = Vector3(0.08, 3.2, 0.08)''')
    posts = []
    # v4: no gallery posts; the ground cases carry the deck
    buf = []
    for (x, y, z) in posts:
        buf += [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z]

    sbuf = []
    # v5: no light strips under the gallery edge (they read as fluorescent tubes in front of the fascia)
    s.sub_res('''[sub_resource type="StandardMaterial3D" id="strip_mat"]
albedo_color = Color(1, 0.98, 0.95, 1)
emission_enabled = true
emission = Color(1, 0.76, 0.5, 1)
emission_energy_multiplier = 1.2''')
    s.sub_res('''[sub_resource type="BoxMesh" id="strip_mesh"]
material = SubResource("strip_mat")
size = Vector3(1.6, 0.015, 0.05)''')
    s.sub_res(f'''[sub_resource type="MultiMesh" id="strip_mm"]
transform_format = 1
instance_count = {len(sbuf) // 12}
mesh = SubResource("strip_mesh")
buffer = PackedFloat32Array({", ".join(f(b) for b in sbuf)})''')
    s.sub_res('''[sub_resource type="StandardMaterial3D" id="enamel"]
albedo_color = Color(0.9, 0.9, 0.88, 1)
roughness = 0.35
cull_mode = 2''')
    s.sub_res('''[sub_resource type="CylinderMesh" id="shade_mesh"]
material = SubResource("enamel")
top_radius = 0.06
bottom_radius = 0.24
height = 0.2
radial_segments = 24
rings = 1
cap_bottom = false''')
    s.sub_res('''[sub_resource type="StandardMaterial3D" id="cord_mat"]
albedo_color = Color(0.12, 0.12, 0.12, 1)''')
    s.sub_res('''[sub_resource type="CylinderMesh" id="cord_mesh"]
material = SubResource("cord_mat")
top_radius = 0.004
bottom_radius = 0.004
height = 1.9
radial_segments = 4
rings = 1''')
    # east end wall: the vault's profile (GlassVault.profile, width 8, wall 5.4, rise 3, 16 panels)
    hw, wh, r, panels = HW, 5.4, RISE, 16
    R = (hw * hw + r * r) / (2 * r)
    yc = wh + r - R
    a0 = math.atan2(wh - yc, -hw)
    a1 = math.atan2(wh - yc, hw)
    prof = [(-hw, 0.0), (-hw, wh)]
    for i in range(1, panels):
        a = a0 + (a1 - a0) * i / panels
        prof.append((R * math.cos(a), yc + R * math.sin(a)))
    prof += [(hw, wh), (hw, 0.0)]
    poly = ", ".join(f"{f(px)}, {f(py)}" for px, py in prof)

    s.node("Library", "Node3D", parent=None)

    # ---------------------------------------------------------------- shell
    s.node("Vault", "Node3D", props={
        "rotation_degrees": v3(0, 90, 0),
        "length": "144.0", "width": f(2 * HW), "wall_height": "5.4", "rise": f(RISE),
        "transoms": "PackedFloat32Array(3.3)",
        "sill_size": "Vector2(0.12, 0.03)",   # slim kerb: the walnut dado (|z| 3.355) stands in front of it
        "crossings": CENTRE_CROSSING,
        "rib_spacing": "1.5", "column_every": "3", "column_size": "Vector2(0.28, 0.28)",
        "end_n": '"solid"', "end_s": '"open"', "end_thickness": "0.2",
        "end_doors": '[{"end": "n", "at": 0.0, "w": 1.8, "h": 2.4}]',
        "footstep": '"wood"',
        "glass_material": 'ExtResource("glass")', "frame_material": 'ExtResource("steel")', "frame_shadows": "false",
        "has_floor": "false",  # floor boxes below leave the centre room's sunken pit open (CENTRE_V3.md)
        # v6: the vault's own bank is only the pressed layer seen from inside (lib_snow, low and even,
        # 0.3 m thick); the snow outside is SnowDrift banks over it (build_drifts), lit like the field
        **({"snow_height": f(VAULT_SNOW_H), "snow_spread": "0.3", "snow_drop": "0.05", "snow_relief": "0.0",
            "snow_peak": "0.0"} if os.environ.get("LIB_DRIFTS", "1") == "1" else    # LIB_DRIFTS=0: the v5 bank
           {"snow_height": f(SNOW["height"]), "snow_spread": "3.0", "snow_drop": "0.4", "snow_relief": "0.0",
            "snow_peak": f(SNOW["peak"])}),
        "snow_dune_len": f(SNOW["dune_len"]), "snow_windward": '"e"', "snow_lee": f(SNOW["lee"]),
        "snow_seed": str(SNOW["seed"]), "snow_shadows": "true", "snow_material": 'ExtResource("snow")', "chunk_length": "18.0",
    }, script="vault")
    # Nave floor (top at 0) in two halves: none over |x| < CENTRE_GAL, where library_centre sinks its
    # living room to -0.68 across the nave (docs/arctic-prep/CENTRE_V3.md). Third pass: carpet over
    # |z| < STRIP0, a strip of walk-on glass over a snow trough (STRIP0..STRIP1), boards under the shelves.
    build_floor(s)
    build_drifts(s)
    # East end wall (end_s is "open": the gallery doorway T23 rises above the springing line)
    s.node("EastEndWall", "CSGPolygon3D", props={
        "position": v3(72.0, 0, 0), "rotation_degrees": v3(0, -90, 0),
        "use_collision": "true", "polygon": f"PackedVector2Array({poly})", "depth": "0.2",
        "material": 'ExtResource("steel")',
    })
    # T22 floor door (z -0.5..0.5, y 0..2.2) and T23 gallery door (z -2.525..-1.525, y 3.4..5.6).
    # Children of the rotated polygon: local x = master z, extrusion along local -Z = +X.
    s.node("T22", "CSGBox3D", parent="EastEndWall", props={
        "operation": "2", "position": v3(0, 1.1, -0.1), "size": v3(1.0, 2.2, 0.6)})
    s.node("T23", "CSGBox3D", parent="EastEndWall", props={
        "operation": "2", "position": v3(-2.025, 4.5, -0.1), "size": v3(1.0, 2.2, 0.6)})

    # Indoors in bands along the hall (see daylight_bands): v6: boxes stay 0.15 m inside the glass, 0.1 m inside the
    # end walls and under the crown: a -4 fog volume cancels the fog along any ray that enters it, so boxes reaching
    # past the glass left the frames crisp in the storm from outside. storm_cast fixed so the grade steps only in ambient.
    s.node("Indoors", "Node3D")
    bands = []
    for x0, x1, d in daylight_bands():  # the centre room (|x| < CENTRE_GAL) has its own Indoors boxes
        for a, b in ((x0, min(x1, -CENTRE_GAL)), (max(x0, CENTRE_GAL), x1)):
            if b - a > 0.01: bands.append((a, b, d))
    for i, (x0, x1, d) in enumerate(bands):
        a = x0 + (0.1 if x0 <= -HALF + 0.01 else 0.0)   # v6: inside the end walls and the glass, so the
        b = x1 - (0.1 if x1 >= HALF - 0.01 else 0.0)   # fog-clearing volume never covers the vault's frames
        s.node(f"Band{i:02d}", "Node3D", "Indoors", {
            # from -0.65 so the snow trough under the floor glass is indoors (not fogged)
            "position": v3((a + b) / 2, -0.65, 0), "size": v3(b - a, CROWN + 0.45, 2 * HW - 0.3), "daylight": f(d),
            "storm_cast": "0.18", "saturation": "1.04", "contrast": "1.06",
            "base_ambient": "Color(0.88, 0.76, 0.62, 1)", "base_ambient_energy": "0.13",
            # No probe reflections: on the Intel GPU (the one players use) the 24 band probes' atlas data came
            # back corrupt (Inf/NaN) at random after camera cuts, and the vault glass and snow inside the boxes
            # reflected it as a white/magenta glow blob seen from outside. Ambient override is unaffected.
            "reflections": "false"}, script="indoors")

    s.node("StormLight", "Node", props={"snow_material": 'ExtResource("snow")', "glass_material": 'ExtResource("glass")'},
           script="stormlight")

    # ---------------------------------------------------------------- shelves
    s.node("Shelves", "Node3D", script="noshadow",
           props={"segment": "150.0"} if os.environ.get("LIB_MERGE", "1") == "1" else None)
    rng = random.Random(7)
    seed = 100
    # v5: double cases under the gallery (nave face + aisle face, back to back), low cases on the glass in
    # every other bay of the back aisle, walnut casings round the vault columns
    for side in ("N", "S"):
        sz = -1 if side == "N" else 1
        for (x0, x1, half, k) in lower_runs(side):
            mat = "oakdark" if rng.random() < 0.2 else "oak"
            for nm, zf, facing, d in (("Low", CASE_F, -sz, CASE_D), ("Back", CASE_B, sz, AISLE_D)):
                seed += 1
                props = run_props(x0, x1, 0.0, sz * zf, facing, CASE_H - 0.12, 9, d, seed, rng, mat)
                s.node(f"{nm}{side}{half}{k:02d}", "Node3D", parent="Shelves", props=props, script="shelf")
            case_trims(x0, x1, sz)
        for i, (x0, x1) in enumerate(outer_bays()):
            seed += 1
            props = run_props(x0, x1, 0.0, sz * OUT_F, -sz, OUT_H, 4, HW - OUT_F, seed, rng, "oakdark")
            s.node(f"Out{side}{i:02d}", "Node3D", parent="Shelves", props=props, script="shelf")
            shelf_trims(x0, x1, 0.0, side, OUT_H, face=OUT_F, back=HW)
        for c in casings():
            TRIM.append(box(c, CASE_H / 2, sz * (CASING + HW) / 2, 0.44, CASE_H, HW - CASING))
    for (x0, x1, half, k) in gallery_runs():
        for side in ("N", "S"):
            seed += 1
            props = shelf_props(x0, x1, GAL_Y, side, 1.9, 6, seed, rng, "oakdark")   # v5: darker backs up here
            s.node(f"Up{side}{half}{k:02d}", "Node3D", parent="Shelves", props=props, script="shelf")
            shelf_trims(x0, x1, GAL_Y, side, 1.9, face=FACE, back=HW)
    build_glazing(s)

    # ---------------------------------------------------------------- galleries
    s.node("Galleries", "Node3D")
    # inner-edge railing gaps in absolute wing x: (x centre, width). Bridges at the ends, stair
    # landings (S7), ladders.
    GAL_GAPS = {
        "NW": [(-71.25, 1.5), (54.75 - OX, 0.6)],
        "NE": [(126.9 - OX, 1.2), (71.25, 1.5)],
        "SW": [(-71.25, 1.5), (32.1 - OX, 1.2)],
        "SE": [(104.25 - OX, 0.6), (71.25, 1.5)],
    }
    gz = GAL_IN + GAL_W / 2
    for nm, z, inner, glass in (("N", -gz, "r", "l"), ("S", gz, "l", "r")):
        for half, x0 in (("W", -HALF), ("E", CENTRE_GAL)):
            L = HALF - CENTRE_GAL
            gaps = ", ".join(f'{{"side": "{inner}", "at": {f(x - x0)}, "w": {f(w)}}}' for x, w in GAL_GAPS[nm + half])
            s.node(f"Gallery{nm}{half}", "Node3D", "Galleries", {
                "position": v3(x0, GAL_Y, z), "rotation_degrees": v3(0, -90, 0), "length": f(L), "width": f(GAL_W),
                "deck_material": 'ExtResource("floor")', "steel_material": 'ExtResource("steelwarm")',
                "footstep": '"wood"', "balusters": "false", "mid_rails": "0", "toe_board": "false", "legs": '""',
                f"rail_{'left' if glass == 'l' else 'right'}": "false",
                "brackets": '""', "gaps": f"[{gaps}]"}, script="walkway")   # v4: the cases carry it
            # oak handrail caps on the inner rail and an oak fascia over the edge channel
            cuts = sorted(GAL_GAPS[nm + half])
            cur = x0
            zr = (GAL_IN + 0.03) * (1 if z > 0 else -1)
            segs = []
            for x, w in cuts:
                if x - w / 2 > cur + 0.01:
                    segs.append((cur, x - w / 2))
                cur = max(cur, x + w / 2)
            if cur < x0 + L - 0.01:
                segs.append((cur, x0 + L))
            for i, (a, b) in enumerate(segs):
                WOOD.append((f"Cap{nm}{half}{i}", (a + b) / 2, 4.46, zr, (b - a, 0.04, 0.07), "fascia"))
                WOOD.append((f"Panel{nm}{half}{i}", (a + b) / 2, 3.72, zr, (b - a, 0.6, 0.025), "fascia"))
                WOOD.append((f"Rail{nm}{half}{i}", (a + b) / 2, 4.05, zr, (b - a, 0.05, 0.045), "fascia"))
            fa = max(x0, -70.5)
            fb = min(x0 + L, 70.5)
            WOOD.append((f"Fascia{nm}{half}", (fa + fb) / 2, 3.29, (GAL_IN - 0.012) * (1 if z > 0 else -1), (fb - fa, 0.26, 0.024),
                         "fascia"))
    bridge = {"length": f(2 * GAL_IN), "width": "1.5", "deck_material": 'ExtResource("floor")', "footstep": '"wood"',
              "steel_material": 'ExtResource("steelwarm")', "balusters": "false", "mid_rails": "0", "toe_board": "false",
              "legs": '""'}
    s.node("BridgeW", "Node3D", "Galleries", {
        "position": v3(-71.25, GAL_Y, GAL_IN), **bridge, "rail_left": "false", "brackets": '""'}, script="walkway")
    s.node("BridgeE", "Node3D", "Galleries", {
        "position": v3(71.25, GAL_Y, GAL_IN), **bridge, "rail_right": "false", "brackets": '""'}, script="walkway")
    for nm, x in (("W", -70.53), ("E", 70.53)):
        WOOD.append((f"CapBridge{nm}", x, 4.46, 0, (0.07, 0.04, 2 * GAL_IN - 0.06), "fascia"))
        WOOD.append((f"PanelBridge{nm}", x, 3.72, 0, (0.025, 0.6, 2 * GAL_IN - 0.06), "fascia"))
        WOOD.append((f"RailBridge{nm}", x, 4.05, 0, (0.045, 0.05, 2 * GAL_IN - 0.06), "fascia"))
        WOOD.append((f"FasciaBridge{nm}", x + (0.018 if x < 0 else -0.018), 3.29, 0, (0.024, 0.26, 2 * GAL_IN), "fascia"))
    for (nm, x, y, z, size, mat) in WOOD:   # all walnut: into the one trim MultiMesh
        if os.environ.get("LIB_PANELS", "1") == "0" and ("Panel" in nm or nm.startswith("Rail")):
            continue
        TRIM.append(box(x, y, z, *size))
    # S7 straight stairs (§4.4)
    st = {"rise": "3.4", "run": "5.6", "width": "1.0", "step_height": "0.17", "footstep": '"wood"',
          "tread_material": 'ExtResource("floor")', "steel_material": 'ExtResource("steelwarm")'}
    s.node("StairW", "Node3D", "Galleries", {
        "position": v3(25.9 - OX, 0, 1.05), "rotation_degrees": v3(0, -90, 0), **st}, script="stairs")
    s.node("StairE", "Node3D", "Galleries", {
        "position": v3(133.1 - OX, 0, -1.05), "rotation_degrees": v3(0, 90, 0), **st}, script="stairs")
    land = {"length": "1.2", "width": "1.31", "deck_material": 'ExtResource("floor")', "footstep": '"wood"',
            "steel_material": 'ExtResource("steelwarm")', "balusters": "true", "rail_end": "true"}
    s.node("LandingW", "Node3D", "Galleries", {
        "position": v3(31.5 - OX, GAL_Y, GAL_IN - 0.655), "rotation_degrees": v3(0, -90, 0), **land,
        "rail_right": "false", "legs": '"l"', "leg_height": "3.4", "leg_spacing": "1.0"}, script="walkway")
    s.node("LandingE", "Node3D", "Galleries", {
        "position": v3(127.5 - OX, GAL_Y, -(GAL_IN - 0.655)), "rotation_degrees": v3(0, 90, 0), **land,
        "rail_right": "false", "legs": '"l"', "leg_height": "3.4", "leg_spacing": "1.0"}, script="walkway")
    s.node("LadderN", None, "Galleries", {
        "position": v3(54.75 - OX, 0, -(GAL_IN - 0.18)), "height": "3.4"}, instance="ladder")
    s.node("LadderS", None, "Galleries", {
        "position": v3(104.25 - OX, 0, GAL_IN - 0.18), "rotation_degrees": v3(0, 180, 0), "height": "3.4"},
        instance="ladder")

    # ---------------------------------------------------------------- lights
    s.node("Lights", "Node3D")
    for g in ("Pendants", "Soffits", "Aisle"):   # subgroups so `perf --floor-steps` can price each kind
        s.node(g, "Node3D", "Lights")
    cool = "Color(1, 0.88, 0.72, 1)"   # third pass: the pendants warm too (the library tries to be warm)
    for i, k in enumerate(range(7)):
        for sign in (-1, 1):
            x = sign * (HALF - 2.25 - 9 * k)
            n = f"Pendant{'W' if sign < 0 else 'E'}{k}"
            s.node(n, "Node3D", "Lights/Pendants", {
                "position": v3(x, 6.3, 0), "kind": '"dome"', "dome_diameter": "0.34",
                # v7 light budget: range 10 -> 8.5 (x1.46 energy keeps the floor pool; source_glow keeps the dome)
                "color": cool, "shadows": "false", **({"energy": "4.4", "light_range": "8.5", "source_glow": "0.68",
                                                       "power_children": "true"} if BUDGET
                                                     else {"energy": "3.0", "light_range": "10.0"})},
                script="fixture",
                groups=["lib_pendants"])
            if BUDGET:   # instead of the dome's 6 m fill omni (off, lib_light_mask): a short upward spot for the ribs
                s.node("Up", "SpotLight3D", f"Lights/Pendants/{n}", {
                    "position": v3(0, 0.1, 0), "rotation_degrees": v3(90, 0, 0), "light_color": cool,
                    "light_energy": "1.4", "spot_range": "4.2", "spot_angle": "85.0", "spot_angle_attenuation": "0.4",
                    "light_specular": "0.8", "distance_fade_enabled": "true", "distance_fade_begin": "26.0",
                    "distance_fade_length": "8.0"})
            SHADES.append(box(x, 6.3 + 0.06, 0, 1, 1, 1))   # one MultiMesh for all shades and cords (draws)
            CORDS.append(box(x, 6.3 + 1.11, 0, 1, 1, 1))
    # Under-gallery lights over the lower shelf runs: one emissive strip MultiMesh (one draw) and one
    # plain unshadowed SpotLight3D per run (a Fixture panel per run would be a spot + a fill omni each).
    # v4: one spot per case run under the gallery edge, tipped 20 deg onto the books; one down-light over the
    # back aisle in each pause (lights the seat and the snow under the glass strip)
    if os.environ.get("LIB_SOFFITS", "1") == "1":
        i = 0
        for side, sz in (("N", -1), ("S", 1)):
            for (x0, x1, half, k) in lower_runs(side):
                s.node(f"Soffit{i:02d}", "SpotLight3D", "Lights/Soffits", {
                    "position": v3((x0 + x1) / 2, 3.14, sz * (CASE_F - 0.3)), "rotation_degrees": v3(-90 - sz * 20, 0, 0),
                    "light_color": "Color(1, 0.8, 0.58, 1)", "light_energy": "3.2", "spot_range": "4.6", "spot_angle": "55.0" if BUDGET else "70.0",
                    "spot_angle_attenuation": "0.8", "light_specular": "0.3",
                    **({"distance_fade_enabled": "true", "distance_fade_begin": "26.0", "distance_fade_length": "8.0"}
                       if BUDGET else {})})
                i += 1
        for x in pauses():   # v5: colder, dimmer light in the back aisle (the snowbound side)
            for sz in (-1, 1):
                s.node(f"AisleLight{i:02d}", "SpotLight3D", "Lights/Aisle", {
                    "position": v3(x, 3.14, sz * 2.75), "rotation_degrees": v3(-90, 0, 0),
                    "light_color": "Color(0.92, 0.94, 1, 1)", "light_energy": "1.3", "spot_range": "4.2",
                    "spot_angle": "50.0" if BUDGET else "70.0",
                    "spot_angle_attenuation": "0.8", "light_specular": "0.2",
                    **({"distance_fade_enabled": "true", "distance_fade_begin": "12.0", "distance_fade_length": "4.0"}
                       if BUDGET else {})})
                i += 1

    # ---------------------------------------------------------------- switches
    s.node("SwitchW", None, "Lights", {"position": v3(-71.99, 1.2, 1.4), "rotation_degrees": v3(0, 90, 0),
                                       "fixture_group": "&\"lib_pendants\""}, instance="switch")
    s.node("SwitchE", None, "Lights", {"position": v3(71.99, 1.2, 0.9), "rotation_degrees": v3(0, -90, 0),
                                       "fixture_group": "&\"lib_pendants\""}, instance="switch")

    # ---------------------------------------------------------------- furniture
    s.node("Furniture", "Node3D", script="farcull" if os.environ.get("LIB_CULL", "1") == "1" else None)   # draw distances
    for name, inst, pos, rot, extra in FURNITURE:
        if os.environ.get("LIB_GALPROPS", "1") == "0" and pos[1] > 3:
            continue
        p = {"position": v3(*pos)}
        if rot:
            p["rotation_degrees"] = v3(0, rot, 0)
        p.update(extra)
        s.node(name, None, "Furniture", p, instance=inst)
    # window seats: an armchair and a floor lamp in some glazed gaps (curtains tied back there)
    for i, (gx, sz) in enumerate(WINDOW_SEATS):
        sx = -1 if i % 2 else 1
        cx = gx + sx * (SEAT_PAUSE_W / 2 - 0.5)   # against one end of the pause; 1.2 m clear beside it
        s.node(f"Seat{i}", None, "Furniture", {"position": v3(cx, 0, sz * 1.95), "rotation_degrees": v3(0, 0 if sz < 0 else 180, 0)},
               instance="armchair")
        lx = cx + sx * 0.15   # across the aisle, against the glass, beside the seat's line of sight
        s.node(f"SeatLamp{i}", None, "Furniture", {"position": v3(lx, 0, sz * 3.15)}, instance="floorlamp")
        s.node(f"SeatLampLight{i}", "Node3D", "Furniture", {
            "position": v3(lx, 1.45, sz * 3.15), "scale": "Vector3(1.4, 1.4, 1.4)", "kind": '"lamp"',
            "color": "Color(1, 0.78, 0.52, 1)", "shadows": "false",
            **({"energy": "2.0", "light_range": "3.6"} if BUDGET else {"energy": "1.8", "light_range": "4.5"})}, script="fixture")
    for name, pos, props in TASK_LAMPS:
        s.node(name, "Node3D", "Furniture", {"position": v3(*pos), **props}, script="fixture")
    # gallery reading lamps: small enamel pendants hung from the eaves over the glazed gaps, above head
    # height (the 1.3 m galleries have no room for floor lamps; anything standing there blocks the way)
    for i, (x, z) in enumerate(GAL_LAMPS):
        n = f"GalLamp{i}"
        s.node(n, "Node3D", "Furniture", {
            "position": v3(x, GAL_Y + 2.0, z), "kind": '"bulb"', "cord": "0.01",
            "color": "Color(1, 0.78, 0.52, 1)", "shadows": "false",
            **({"energy": "1.9", "light_range": "3.6"} if BUDGET else {"energy": "1.7", "light_range": "4.5"})},
            script="fixture")
        SHADES.append(box(x, GAL_Y + 2.0 + 0.08, z, 0.7, 0.7, 0.7))
        CORDS.append(box(x, GAL_Y + 2.0 + 0.25, z, 1, 0.13, 1))

    emit_multimeshes(s)

    # ---------------------------------------------------------------- sound
    # Weather already plays the storm, muffled, indoors; the glass vault gets an extra layer of wind on
    # glass (the library is the loudest room, eff -40 LUFS) and the glass-hall bed (eff -44). Both zones are
    # two boxes, one per arm, leaving |x| < CENTRE_GAL to library_centre's own quieter zones (SOUND_PLAN §4).
    s.node("Sound", "Node3D")
    for nm, stream, db in (("RoomTone", "hall", "-21.0"), ("WindOnGlass", "windglass", "-17.0")):
        s.node(nm, "Area3D", "Sound", {"position": v3(0, 4.2, 0), "stream": f'ExtResource("{stream}")',
                                       "volume_db": db}, script="ambzone")
        for i, sx in enumerate((-1, 1)):
            s.node(f"Shape{i}", "CollisionShape3D", f"Sound/{nm}", {
                "position": v3(sx * (HALF + CENTRE_GAL) / 2, 0, 0), "shape": 'SubResource("zone_shape")'})
    # thermal ticks of the glazing, three spread along the vault, just inside the glass at y 6.8 (the arch is at |z| 2.72 there)
    for i, (x, z, stream, pitch) in enumerate(((-50, 2.6, "ticks", 1.0), (14, -2.6, "ticks_b", 1.0),
                                               (55, 2.6, "ticks", 0.88))):
        s.node(f"Ticks{i}", "AudioStreamPlayer3D", "Sound", {
            "position": v3(x, 6.8, z), "stream": f'ExtResource("{stream}")', "volume_db": "-8.0",
            "unit_size": "3.0", "max_distance": "20.0", "pitch_scale": f(pitch), "autoplay": "true"})

    # ---------------------------------------------------------------- markers
    s.node("Markers", "Node3D")
    shots = [
        ("LibShotEntry", (-70.6, 1.62, 0.3), (0, 2.6, 0), "first view in from the commons door: 144 m east"),
        ("LibShotBay", (-42, 1.62, 0.9), (-37.6, 1.4, -3.2), "the north cases and a pause with the snow behind"),
        ("LibShotAisle", (-46.2, 1.62, 2.65), (-30, 1.3, 2.75), "along the south back aisle: shelves both sides, low cases, frost, snow"),
        ("LibShotAisleN", (-58.5, 1.62, -2.55), (-46, 1.1, -3.0), "north back aisle by an open bay: frost, snow strip"),
        ("LibShotGallery", (-62, 5.02, -2.55), (-20, 4.6, -2.4), "north gallery, wall shelves, looking east"),
        ("LibShotUp", (-30, 1.62, 0), (-22, 7.6, 0), "looking up into the vault"),
        ("LibShotEastEnd", (52, 1.62, 0.5), (72, 3.0, -0.5), "east end wall and tower doorways"),
        ("LibShotBack", (66, 5.02, 2.55), (-60, 3.0, 0), "from the east gallery, back west to the platform"),
        ("LibShotLong", (-71.25, 5.02, 0), (60, 4.0, 0), "west cross-bridge: the long axial view"),
        ("LibShotStretch", (-46, 1.62, 1.0), (-30, 1.0, -0.8), "the dressed 20 m stretch (x -45..-25)"),
        ("LibShotNook", (-35.9, 1.62, -0.2), (-38.25, 1.0, -3.3), "window seat in a pause, facing the snow"),
        ("LibShotPause", (-29.25, 1.62, -0.9), (-29.25, 1.3, 3.4), "through a pause to the snow (south)"),
    ]
    for name, p, a, note in shots:
        s.node(name, "Marker3D", "Markers", {
            "position": v3(*p), "aim": "true", "aim_at": v3(*a), "note": f'"{note}"'}, script="marker")
    wps = [
        ("LibWp301", 301, (-70, 0, 0)), ("LibWp302", 302, (-55, 0, 2.9)),
        ("LibWp303", 303, (-47.4, GAL_Y, 1.45)), ("LibWp304", 304, (-60, GAL_Y, 2.6)),
        ("LibWp305", 305, (-71.25, GAL_Y, 0)), ("LibWp306", 306, (-40, GAL_Y, -2.6)),
        ("LibWp307", 307, (-71.25, GAL_Y, -1.0)), ("LibWp308", 308, (-47.4, GAL_Y, 1.45)),
        ("LibWp309", 309, (-30.0, 0, -2.65)),   # v5: down the stair, through a pause, along the north back aisle
        ("LibWp310", 310, (-11, 0, 0)),
        ("LibWp501", 501, (14, 0, 0)), ("LibWp502", 502, (40, 0, -2.9)),
        ("LibWp503", 503, (47.4, GAL_Y, -1.45)), ("LibWp504", 504, (60, GAL_Y, -2.6)),
        ("LibWp505", 505, (71.25, GAL_Y, 0)), ("LibWp506", 506, (71.4, GAL_Y, -2.0)),
        ("LibWp507", 507, (30, GAL_Y, 2.6)),
        ("LibWp508", 508, (71.25, GAL_Y, 1.0)), ("LibWp509", 509, (47.4, GAL_Y, -1.45)),
        ("LibWp510", 510, (55.0, 0, -0.9)), ("LibWp511", 511, (71.0, 0, 0)),
        # across the nave through library_centre's sunken living room (CENTRE_V3.md); without it the
        # path to 701 may take LadderN down from the gallery, which the walk can't climb
        ("LibWp601", 601, (0, -0.68, -1.6)),
        ("LibWp701", 701, (-31, 0, -0.9)), ("LibWp702", 702, (-69, 0, 0.5)),
    ]
    for name, order, p in wps:
        s.node(name, "Marker3D", "Markers", {
            "position": v3(*p), "kind": '"waypoint"', "order": str(order)}, script="marker")
    # pause menu "Go to" destination (core/kit/markers.gd kind teleport; order = the station's route order)
    s.node("TpLibrary", "Marker3D", "Markers", {
        "position": v3(-69.5, 0, 0), "kind": '"teleport"', "aim": "true", "aim_at": v3(0, 0, 0), "order": "5",
        "label": '"Library"', "note": '"west end by the commons door: 144 m east down the nave"'}, script="marker")
    return s


# Walnut boxes (name, x, y, z, size, mat) collected while building: handrail caps, fascias (go into TRIM).
WOOD = []

# Furniture: (name, ext id, position, yaw, extra props). Mug model is in cm-ish units (scale 0.006).
MUG = {"scale": "Vector3(0.006, 0.006, 0.006)"}
FURNITURE = [
    # the stretch x -45..-25 (bays k = 6..10)
    ("Table1", "table", (-32.0, 0, 0.2), 0, {}),
    ("Chair1a", "chair", (-32.5, 0, 0.95), 0, {}),
    ("Chair1b", "chair", (-31.2, 0, -0.62), 168, {}),
    ("Lamp1", "desklamp", (-32.85, 0.84, -0.12), 200, {}),
    ("Book1", "bopen", (-32.35, 0.7675, 0.35), 0, {}),
    ("Mug1", "mug", (-31.75, 0.7558, 0.42), 0, MUG),
    ("Stack1", "bstack", (-31.2, 0.7675, 0.05), 74, {}),
    ("Book1b", "bclosed", (-30.6, 0.7675, 0.3), -12, {}),
    ("Board1", "board", (-26.4, 0, 1.15), 200, {}),
    ("Book2", "bdown", (-37.6, 0.0, -3.1), 30, {}),
    ("Stack2", "bstack", (-38.95, 0.0, -3.1), 10, {}),
    # near the west door: one table, one chair
    ("Table2", "table", (-61.5, 0, -0.05), 0, {}),
    ("Chair2a", "chair", (-61.0, 0, -0.85), 186, {}),
    ("Book2a", "bclosed", (-61.9, 0.7675, -0.15), 8, {}),
    ("Book2b", "bdown", (-60.9, 0.7675, 0.1), -25, {}),
    # gallery, west half: a chair at the gap looking out over the drift
    ("GalBook1", "bdown", (-52.5, 3.4, -3.2), 70, {}),
    # east half: a table with a lamp, mug and books; a whiteboard; a lone chair facing the snow
    ("Table3", "table", (34.5, 0, -0.25), 0, {}),
    ("Chair3a", "chair", (34.0, 0, -0.85), 180, {}),
    ("Chair3b", "chair", (35.3, 0, 0.62), -8, {}),
    ("Lamp3", "desklamp", (35.35, 0.84, -0.6), 200, {}),
    ("Book3", "bopen", (34.1, 0.7675, -0.45), 180, {}),
    ("Mug3", "mug", (34.65, 0.7558, -0.6), 0, MUG),
    ("Stack3", "bstack", (33.3, 0.7675, -0.25), -80, {}),
    ("Board3", "board", (41.6, 0, -1.15), -25, {}),
    ("Chair4", "chair", (56.25, 0, 3.12), 0, {}),
    ("Stack4", "bstack", (56.85, 0.0, 3.2), 40, {}),
    # second pass: more reading tables down the length, each with a lamp pool
    ("Table4", "table", (-41.0, 0, -0.1), 0, {}),
    ("Chair4a", "chair", (-41.5, 0, 0.65), 0, {}),
    ("Chair4b", "chair", (-40.3, 0, -0.85), 174, {}),
    ("Lamp4", "desklamp", (-41.85, 0.84, -0.4), 200, {}),
    ("Book4", "bopen", (-41.3, 0.7675, 0.1), 10, {}),
    ("Stack4b", "bstack", (-40.2, 0.7675, -0.2), 20, {}),
    ("Table5a", "table", (-16.6, 0, 0), 0, {}),
    ("Table5b", "table", (-14.6, 0, 0), 0, {}),
    ("Chair5a", "chair", (-17.2, 0, 0.75), 4, {}),
    ("Chair5b", "chair", (-15.4, 0, 0.8), -10, {}),
    ("Chair5c", "chair", (-14.1, 0, -0.75), 178, {}),
    ("Chair5d", "chair", (-16.5, 0, -0.75), 184, {}),
    ("Lamp5a", "desklamp", (-17.45, 0.84, -0.3), 200, {}),
    ("Lamp5b", "desklamp", (-13.8, 0.84, 0.3), 20, {}),
    ("Book5a", "bopen", (-16.9, 0.7675, 0.2), 0, {}),
    ("Book5b", "bclosed", (-15.2, 0.7675, 0.25), 30, {}),
    ("Stack5", "bstack", (-14.4, 0.7675, -0.25), 95, {}),
    ("Mug5", "mug", (-13.4, 0.7558, -0.1), 0, MUG),
    ("Table6", "table", (15.5, 0, 0.1), 0, {}),
    ("Chair6a", "chair", (15.0, 0, 0.85), 0, {}),
    ("Chair6b", "chair", (16.1, 0, -0.65), 172, {}),
    ("Lamp6", "desklamp", (16.35, 0.84, -0.2), 200, {}),
    ("Book6", "bopen", (15.3, 0.7675, 0.3), 0, {}),
    ("Mug6", "mug", (16.0, 0.7558, 0.35), 0, MUG),
    ("Table7", "table", (61.5, 0, 0.3), 0, {}),
    ("Chair7a", "chair", (61.0, 0, 0.9), 6, {}),
    ("Lamp7", "desklamp", (62.3, 0.84, 0.0), 200, {}),
    ("Book7", "bclosed", (60.8, 0.7675, 0.4), -20, {}),
    ("Lamp2", "desklamp", (-62.3, 0.84, -0.35), 200, {}),
    # card catalogues in glazed gaps, a leaning ladder each side, trolleys, boxes waiting to be shelved
    ("Catalogue1", "catalogue", (-71.73, 0, -1.25), 90, {}),
    ("Catalogue2", "catalogue", (71.73, 0, 1.15), -90, {}),
    ("Ladder1", "libladder", (-43.0, 0, 1.06), 180, {}),
    ("Ladder2", "libladder", (43.6, 0, -1.06), 0, {}),
    ("Trolley1", "trolley", (-35.6, 0, 1.3), 180, {}),
    ("Trolley2", "trolley", (-22.8, 0, -1.3), 0, {}),
    ("Trolley3", "trolley", (45.0, 0, 1.3), 180, {}),
    ("Box1", "box", (-18.85, 0.18, 3.15), 0, {}),
    ("Box2", "box", (-18.8, 0.52, 3.15), 9, {}),
    ("Box3", "box", (-19.35, 0.18, 3.15), 84, {}),
    ("Box4", "box", (48.85, 0.18, -3.15), 90, {}),
    ("Box5", "box", (48.9, 0.52, -3.15), 84, {}),
    ("Box6", "box", (48.85, 0.86, -3.13), 97, {}),
    # gallery reading spots (with the floor lamps in GAL_LAMPS)
    ("GalStack1", "bstack", (-38.3, 3.4, -3.2), 30, {}),
    ("GalStack2", "bstack", (24.4, 3.4, 3.2), -15, {}),
]
GAL_LAMPS = [(-51.75, -2.95), (-24.75, 2.95), (-65.25, 2.95), (-38.25, -2.95),
             (65.25, 2.95), (38.25, -2.95), (24.75, 2.95), (11.25, -2.95)]   # over the gallery gaps (mid-bay)
# Window seats (gap centre x, z sign): armchair facing the glass, floor lamp beside it.
WINDOW_SEATS = [(-65.25, -1), (-38.25, -1), (-29.25, 1), (20.25, -1), (65.25, 1)]   # in pauses (v4)
WARM = {"kind": '"bulb"', "cord": "0.01", "color": "Color(1, 0.78, 0.52, 1)", "energy": "2.0",
        "light_range": "5.0", "shadows": "true"}
WARM_NS = dict(WARM, shadows="false")
if os.environ.get("LIB_BUDGET", "1") == "1":   # v7 light budget: a tighter sphere, the table pool kept by energy
    WARM.update(energy="2.3", light_range="3.8"); WARM_NS.update(energy="2.3", light_range="3.8")


def lamp_head(base, yaw, local=(-0.03, 0.66, -0.16)):
    """World position of the bulb in desk_lamp_arm_01's head (measured from shots)."""
    a = math.radians(yaw)
    lx, ly, lz = local
    return (base[0] + lx * math.cos(a) + lz * math.sin(a), base[1] + ly,
            base[2] + lz * math.cos(a) - lx * math.sin(a))


TASK_LAMPS = [
    ("TaskLamp1", lamp_head((-32.85, 0.84, -0.12), 200), WARM),
    ("TaskLamp3", lamp_head((35.35, 0.84, -0.6), 200), WARM),
    ("TaskLamp4", lamp_head((-41.85, 0.84, -0.4), 200), WARM_NS),
    ("TaskLamp5a", lamp_head((-17.45, 0.84, -0.3), 200), WARM),
    ("TaskLamp5b", lamp_head((-13.8, 0.84, 0.3), 20), WARM_NS),
    ("TaskLamp6", lamp_head((16.35, 0.84, -0.2), 200), WARM_NS),
    ("TaskLamp7", lamp_head((62.3, 0.84, 0.0), 200), WARM_NS),
    ("TaskLamp2", lamp_head((-62.3, 0.84, -0.35), 200), WARM_NS),
]
# Lower runs kept low (a 1.05 m bookcase) so the snow shows above them: (half, k, side).
LOW_RUNS = set()   # v4: none (full-height cases under the gallery)


# ============================================================================ third pass helpers
# Instances collected while building, emitted as one MultiMesh each by emit_multimeshes (12 floats
# per instance: basis rows + origin). Unit meshes scaled per instance; the materials are world-triplanar
# (fascia, floor, snow) or UV-mapped one-per-quad (panel, curtain).
SHADES = []    # enamel lamp shades (shade_mesh), pendants and gallery lamps
CORDS = []     # their flex (cord_mesh)
TRIM = []      # walnut (lib_fascia): cornices, plinths, end panels, pilasters, rails, fascias (was WOOD boxes)
BOARDS = []    # lib_floor boards across the glass strips
STEEL = []     # lib_steel liners and mullions of the glass strips
PANES = []     # walk-on glass panes
SNOWBED = []   # snow under the glass
DRIFTS = []    # squashed spheres of snow under the glass
PANELS = []    # walnut raised panels (dado in the glazed gaps, frieze above the lower shelves)
CURTAINS = []  # old-gold wool curtains in the glazed gaps
STRIP0, STRIP1 = 2.75, 3.37    # v5: glass strip |z| range at the foot of the glass in the open bays
FROST = []     # frost on the lower panes of the open bays
BAND = []      # darker carpet border band along the case fronts
BACKS = []     # plain dark-oak backs of the ground cases (seen from the back aisle)


def box(x, y, z, sx, sy, sz):
    return [sx, 0, 0, x, 0, sy, 0, y, 0, 0, sz, z]


def quad(x, y, z, w, h, flip):
    """QuadMesh 1x1 facing +Z (flip: rotated 180 about Y, facing -Z)."""
    return [-w if flip else w, 0, 0, x, 0, h, 0, y, 0, 0, -1 if flip else 1, z]


def lower_gaps(sz):
    """(x0, x1) of each pause in the ground cases on one side."""
    return [(x - pause_w(x, sz) / 2, x + pause_w(x, sz) / 2) for x in pauses()]


def gallery_gaps():
    runs = gallery_runs()
    out = []
    for half in ("W", "E"):
        rs = sorted([(a, b) for (a, b, h, i) in runs if h == half])
        for (a0, b0), (a1, b1) in zip(rs, rs[1:]):
            if a1 - b0 > 0.5:
                out.append((b0, a1))
    return out


def furnished(g0, g1, sz):
    items = [pos for (_, _, pos, _, _) in FURNITURE if pos[1] < 1 and abs(pos[2]) > CASE_B]
    items += [(gx, 0, sz2 * 2.6) for gx, sz2 in WINDOW_SEATS]
    return any(g0 - 0.05 <= x <= g1 + 0.05 and z * sz > 0 for (x, _, z) in items)


def shelf_trims(x0, x1, y, side, h, face=FACE, back=HW):
    """Walnut joinery around an oak ShelfRun (front at |z| face, back at |z| back): stepped cornice, plinth
    face, end panels, pilasters."""
    sz = -1 if side == "N" else 1
    L, cx = x1 - x0, (x0 + x1) / 2
    d = back - face + 0.02
    zc = sz * (back - d / 2)
    TRIM.append(box(cx, y + h + 0.015, zc, L + 0.04, 0.03, d))
    d2 = back - face + 0.05
    TRIM.append(box(cx, y + h + 0.055, sz * (back - d2 / 2), L + 0.1, 0.05, d2))
    TRIM.append(box(cx, y + 0.045, sz * (face + 0.01), L, 0.09, 0.02))
    for x in (x0 - 0.02, x1 + 0.02):
        TRIM.append(box(x, y + h / 2, zc, 0.04, h, d))
    n = max(1, round(L / 0.95))
    for i in range(1, n):
        TRIM.append(box(x0 + i * L / n, y + (0.09 + h) / 2, sz * (face - 0.006), 0.045, h - 0.09, 0.012))


def case_trims(x0, x1, sz):
    """Walnut joinery round a double case (nave face at CASE_F, aisle face at CASE_B): one cornice into the
    gallery underside, plinth faces both sides, end panels, pilasters on both faces."""
    L, cx, d = x1 - x0, (x0 + x1) / 2, CASE_B - CASE_F
    zc = sz * (CASE_F + CASE_B) / 2
    h = CASE_H - 0.12
    TRIM.append(box(cx, h + 0.06, zc, L + 0.04, 0.12, d + 0.04))
    for z in (CASE_F + 0.01, CASE_B - 0.01):
        TRIM.append(box(cx, 0.045, sz * z, L, 0.09, 0.02))
    for x in (x0 - 0.02, x1 + 0.02):
        TRIM.append(box(x, h / 2, zc, 0.04, h, d + 0.02))
    n = max(1, round(L / 0.95))
    for i in range(1, n):
        for z in (CASE_F - 0.006, CASE_B + 0.006):
            TRIM.append(box(x0 + i * L / n, (0.09 + h) / 2, sz * z, 0.045, h - 0.09, 0.012))


BUDGET = os.environ.get("LIB_BUDGET", "1") == "1"   # v7 lighting budget (LIB_BUDGET=0: the v6 lights, for A/B)
VAULT_SNOW_H = 3.0   # the vault's pressed inner layer (lib_snow), seen through the glass from inside


def build_drifts(s):
    """Snow banked against both sides of the vault, outside: SnowDrift banks in overlapping segments
    per arm side (default snow material, so they shade and darken with the field and sit on its
    rolling ground). Each segment's height follows the hall's dune profile (dune_heights(), which also
    sets the indoor daylight bands), capped below the springing line; overlaps keep the tapered ends
    above the vault's own 3.0 m pressed layer. Their caps stand 0.12 m out from the glass, behind
    that layer, so from inside the pressed face shows up to 3.0 m (the pause glass is 3.2) and the drift's face above it."""
    if os.environ.get("LIB_DRIFTS", "1") != "1":
        return
    n, so = dune_heights()
    s.node("Drifts", "Node3D")
    seed = 300
    for side, sz, prof in (("N", -1, n), ("S", 1, so)):
        for arm, (a, b) in (("W", (-HALF + 0.6, -CENTRE_GAL - 0.6)), ("E", (CENTRE_GAL + 0.6, HALF - 0.6))):
            L, seg = b - a, 34.0
            k = math.ceil((L - seg) / 20.0) + 1
            step = (L - seg) / (k - 1)
            for i in range(k):
                x0 = a + i * step
                hs = [prof[j] for j in range(len(prof)) if x0 <= -HALF + 0.5 * j <= x0 + seg]
                h = min(5.0, max(3.4, 0.6 * sum(hs) / len(hs) + 0.4 * max(hs)))
                seed += 1
                s.node(f"Drift{side}{arm}{i}", "Node3D", "Drifts", {
                    "position": v3(x0 + seg / 2, 0, sz * (HW + 0.12)), "rotation_degrees": v3(0, 0 if sz > 0 else 180, 0),
                    "length": f(seg), "reach": f(round(h * 2.4, 2)), "height": f(round(h, 2)),
                    "taper": f(round(max(2.2 * h, 7.0), 2)), "roughness": "0.22", "seed": str(seed),
                    "collision": "false"}, script="drift")
    s.node("DriftLight", "Node", props={"drifts": 'Array[NodePath]([NodePath("../Drifts")])',
                                       "lights": 'Array[NodePath]([NodePath("../Lights"), NodePath("../Furniture")])',
                                       **({"no_fill": 'Array[NodePath]([NodePath("../Lights/Pendants")])',
                                           "fade": 'Array[NodePath]([NodePath("../Furniture")])',
                                           "fade_begin": "15.0", "fade_length": "5.0",
                                           "far": 'Array[NodePath]([NodePath("../Lights/Pendants")])',
                                           "far_begin": "55.0", "far_length": "20.0"} if BUDGET else {})},
           script="lightmask")


def build_floor(s):
    rng = random.Random(23)
    zc, zw = (STRIP0 + STRIP1) / 2, STRIP1 - STRIP0
    for half, (a, b) in (("W", (-HALF, -CENTRE_GAL)), ("E", (CENTRE_GAL, HALF))):
        cx, L = (a + b) / 2, b - a
        s.node(f"Carpet{half}", "CSGBox3D", props={
            "position": v3(cx, -0.1, 0), "size": v3(L, 0.2, 2 * CASE_B),
            "material": 'ExtResource("carpet")', "use_collision": "true", "metadata/footstep": '"carpet"'})
        for sz in (-1, 1):
            BAND.append(box(cx, 0.002, sz * (CASE_F - 0.13), L, 0.004, 0.2))
        cols = [c for c in (col(k) if half == "W" else -col(k) for k in range(1, 17)) if a + 0.2 < c < b - 0.2]
        for nm, sz in (("N", -1), ("S", 1)):
            for j, (z0, z1) in enumerate(((CASE_B, STRIP0), (STRIP1, HW))):
                s.node(f"Border{nm}{half}{j}", "CSGBox3D", props={
                    "position": v3(cx, -0.1, sz * (z0 + z1) / 2), "size": v3(L, 0.2, z1 - z0),
                    "material": 'ExtResource("floor")', "use_collision": "true", "metadata/footstep": '"wood"'})
            # boards across the strip at the ends, the column casings and under the low outer cases: glass only
            # in the open bays opposite the pauses
            solid = [(a, a + 0.15), (b - 0.15, b)] + [(c - 0.22, c + 0.22) for c in cols]
            solid += [(u, w) for (u, w) in outer_bays() if a - 0.01 <= u and w <= b + 0.01]
            solid.sort()
            merged = []
            for u, w in solid:
                if merged and u <= merged[-1][1] + 0.01:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], w))
                else:
                    merged.append((u, w))
            for u, w in merged:
                BOARDS.append(box((u + w) / 2, -0.1, sz * zc, w - u, 0.2, zw))
            # invisible colliders under the strip, one body per surface so footsteps match: wood on the
            # boards, glass on the panes (one StaticBody3D each, a CollisionShape3D per interval)
            gaps = [(merged[i][1], merged[i + 1][0]) for i in range(len(merged) - 1)
                    if merged[i + 1][0] - merged[i][1] >= 0.05]
            for kind, ivs in (("wood", merged), ("glass", gaps)):
                body = f"Strip{nm}{half}{kind.capitalize()}"
                s.node(body, "StaticBody3D", props={"metadata/footstep": f'"{kind}"'})
                for i, (u, w) in enumerate(ivs):
                    sid = f"strip_{nm}{half}_{kind}{i}"
                    s.sub_res(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v3(w - u, 0.2, zw)}')
                    s.node(f"Shape{i}", "CollisionShape3D", body, {
                        "position": v3((u + w) / 2, -0.1, sz * zc), "shape": f'SubResource("{sid}")'})
            for i in range(len(merged) - 1):
                g0, g1 = merged[i][1], merged[i + 1][0]
                if g1 - g0 < 0.05:
                    continue
                n = math.ceil((g1 - g0) / 2.3)
                pw = (g1 - g0) / n
                for j in range(n):
                    PANES.append(box(g0 + (j + 0.5) * pw, -0.015, sz * zc, pw, 0.03, zw))
                    if j:
                        STEEL.append(box(g0 + j * pw, -0.03, sz * zc, 0.04, 0.05, zw))
                x = g0 + rng.uniform(0.2, 0.8)
                while x < g1:
                    sx, sy, sd = rng.uniform(0.7, 2.2), rng.uniform(0.25, 0.75), rng.uniform(0.45, 0.9)
                    yaw = math.radians(rng.uniform(-25, 25))
                    c_, s_ = math.cos(yaw), math.sin(yaw)
                    DRIFTS.append([c_ * sx, 0, s_ * sd, x, 0, sy, 0, -0.5, -s_ * sx, 0, c_ * sd,
                                   sz * (zc + rng.uniform(-0.15, 0.15))])
                    x += rng.uniform(0.5, 1.3)
            for z in (STRIP0 + 0.01, STRIP1 - 0.01):
                BOARDS.append(box(cx, -0.32, sz * z, L, 0.58, 0.02))   # dark timber liners
            for x in (a + 0.01, b - 0.01):
                BOARDS.append(box(x, -0.32, sz * zc, 0.02, 0.58, zw))
            SNOWBED.append(box(cx, -0.55, sz * zc, L, 0.2, zw + 0.02))
        for (u, w) in open_bays():
            if a <= u and w <= b:
                for sz in (-1, 1):
                    FROST.append(quad((u + w) / 2, 0.95, sz * 3.36, w - u, 1.9, sz > 0))


def build_glazing(s):
    """v4: no panelling. Opposite each pause, on the glass across the back aisle, a pair of old-gold curtains:
    tied back mostly, half drawn now and then (the library trying to shut the snow out and not managing)."""
    rng = random.Random(11)
    for sz in (-1, 1):
        for (g0, g1) in lower_gaps(sz):
            w, gx = PAUSE_W, (g0 + g1) / 2
            TRIM.append(box(gx, 3.0, sz * 3.3, w + 0.4, 0.025, 0.025))   # curtain rod
            r = rng.random()
            kind_w, off = (0.46, w / 2 - 0.2) if r < 0.3 else (0.28, w / 2 - 0.12)
            for sx in (-1, 1):
                CURTAINS.append(quad(gx + sx * off, 1.5, sz * 3.3, kind_w, 2.96, sz > 0))


def emit_multimeshes(s):
    s.sub_res('[sub_resource type="BoxMesh" id="unit_box"]')
    s.sub_res('[sub_resource type="QuadMesh" id="unit_quad"]')
    s.sub_res('[sub_resource type="QuadMesh" id="curtain_quad"]\nsubdivide_width = 24')
    s.sub_res('[sub_resource type="SphereMesh" id="drift_sphere"]\nradius = 0.5\nheight = 1.0\nradial_segments = 16\nrings = 6')
    s.node("Joinery", "Node3D")
    for nm, buf, mesh, mat in (
            ("Trim", TRIM, "unit_box", "fascia"), ("Boards", BOARDS, "unit_box", "floor"),
            ("StripSteel", STEEL, "unit_box", "steel"), ("SnowBed", SNOWBED, "unit_box", "litsnow"),
            ("Drifts", DRIFTS, "drift_sphere", "litsnow"), ("Panels", PANELS, "unit_quad", "panel"),
            ("Curtains", CURTAINS, "curtain_quad", "curtain"), ("Panes", PANES, "unit_box", "floorglass"),
            ("CarpetBand", BAND, "unit_box", "carpetband"), ("CaseBacks", BACKS, "unit_box", "oakdark"),
            ("Frost", FROST, "unit_quad", "frost"), ("Shades", SHADES, "shade_mesh", None),
            ("Cords", CORDS, "cord_mesh", None)):
        if not buf:
            continue
        flat = [v for inst in buf for v in inst]
        s.sub_res(f'[sub_resource type="MultiMesh" id="mm_{nm}"]\ntransform_format = 1\n'
                  f'instance_count = {len(buf)}\nmesh = SubResource("{mesh}")\n'
                  f'buffer = PackedFloat32Array({", ".join(f(b) for b in flat)})')
        s.node(nm, "MultiMeshInstance3D", "Joinery", {
            "multimesh": f'SubResource("mm_{nm}")', "cast_shadow": "0",
            **({"material_override": f'ExtResource("{mat}")'} if mat else {})})


def run_props(x0, x1, y, zf, facing, h, levels, depth, seed, rng, mat="oak"):
    """ShelfRun props for a run whose front is at z = zf, books facing +Z (facing > 0) or -Z."""
    p = {"position": v3(x0, y, zf)} if facing > 0 else {"position": v3(x1, y, zf), "rotation_degrees": v3(0, 180, 0)}
    p.update({
        "length": f(x1 - x0), "height": f(h), "depth": f(depth), "levels": str(levels), "seed": str(seed),
        "fill": f(round(rng.uniform(0.72, 0.93), 2)), "board_jitter": "0.15", "near_chunk_bays": "4",
        "frame_material": f'ExtResource("{mat}")', "side_edge_material": f'ExtResource("{mat}")',
        "shelf_material": f'ExtResource("{mat}")', "edge_material": f'ExtResource("{mat}")',
    })
    return p


def shelf_props(x0, x1, y, side, h, levels, seed, rng, mat="oak", face=FACE):
    L = x1 - x0
    if side == "N":   # books face +Z; origin at the run's west (left) front corner
        pos, rot = v3(x0, y, -face), None
    else:             # books face -Z; left front corner is the east end
        pos, rot = v3(x1, y, face), v3(0, 180, 0)
    p = {"position": pos}
    if rot:
        p["rotation_degrees"] = rot
    p.update({
        "length": f(L), "height": f(h), "depth": f(DEPTH), "levels": str(levels), "seed": str(seed),
        "fill": f(round(rng.uniform(0.72, 0.93), 2)), "board_jitter": "0.15", "near_chunk_bays": "4",
        "frame_material": f'ExtResource("{mat}")', "side_edge_material": f'ExtResource("{mat}")',
        "shelf_material": f'ExtResource("{mat}")', "edge_material": f'ExtResource("{mat}")',
    })
    return p


def build_dev():
    s = Scene()
    s.ext_res("Script", "res://core/place.gd", "place")
    s.ext_res("Script", "res://core/kit/markers.gd", "marker")
    s.ext_res("Script", "res://core/kit/weather.gd", "weather")
    s.ext_res("Script", "res://core/kit/snowfield.gd", "snowfield")
    s.ext_res("Script", "res://core/kit/room.gd", "room")
    s.ext_res("Script", "res://core/kit/fixture.gd", "fixture")
    s.ext_res("Script", "res://core/kit/indoors.gd", "indoors")
    s.ext_res("Script", "res://core/kit/glass_vault.gd", "vault")
    s.ext_res("Script", "res://core/kit/snow_drift.gd", "drift")
    s.ext_res("Script", "res://core/kit/steel_stairs.gd", "stairs")
    s.ext_res("PackedScene", "res://" + str(WING.relative_to(ROOT)), "wing")
    s.ext_res("Material", "res://assets/shared/materials/glass_clear.tres", "glass")
    s.ext_res("Material", "res://assets/shared/materials/white_steel.tres", "steel")
    s.ext_res("Material", "res://assets/shared/materials/birch_ply.tres", "birch")
    s.ext_res("Material", "res://assets/shared/materials/birch_tread.tres", "birchtread")
    s.ext_res("Material", "res://places/arctic-station/materials/lib_snow.tres", "snow")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_light.ogg", "wind_light")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg", "hail")
    s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_blizzard_howl.ogg", "howl")
    s.sub_res('''[sub_resource type="StandardMaterial3D" id="stub_wall"]
albedo_color = Color(0.78, 0.77, 0.74, 1)
roughness = 0.9''')
    s.node("AsLibrary", "Node3D", parent=None, props={
        "title": '"Arctic Station: Library (dev)"',
        "blurb": '"Dev place for the library wing: the wing at its origin, weather, snowfield, stand-ins for the commons, tower and library_centre."'},
        script="place")
    s.node("Weather", "Node3D", props={
        "state": '"blizzard"', "sound_clear": 'ExtResource("wind_light")',
        "sound_overcast_hail": 'ExtResource("hail")', "sound_blizzard": 'ExtResource("howl")',
        "sound_night": 'ExtResource("wind_light")'}, script="weather")
    # Snowfield as in the master plan: origin master (60, 0, -10) -> local (-19.5, 0, -10)
    s.node("Snowfield", "Node3D", props={
        "position": v3(60 - OX, 0, -10), "size": "220.0", "cell": "2.0",
        "flat_areas": "Array[Rect2]([Rect2(-55.5, 3, 150, 14), Rect2(9.5, -18, 20, 24), "
                      "Rect2(-70, 2, 20, 16), Rect2(89, 4, 12.5, 12)])",
        # the centre room's sunken pit and both arms (CENTRE_V3.md): master x 73.3..85.7, z -15.2..12.2
        # + the two floor-glass snow troughs (|z| 2.75..3.37 under the whole hall, v5)
        "holes": "Array[Rect2]([Rect2(13.3, -5.2, 12.4, 27.4), Rect2(-52.5, 6.5, 144, 1.0), Rect2(-52.5, 12.5, 144, 1.0)])"},
        script="snowfield")
    s.node("Library", None, instance="wing")
    s.node("Spawn", "Marker3D", props={
        "position": v3(-70.5, 0, 0), "kind": '"spawn"', "aim": "true", "aim_at": v3(0, 0, 0)}, script="marker")

    # ---- stand-ins (dev only) ----
    s.node("StandIns", "Node3D")
    # commons: its east end (interior master x 1..7 here), east wall with T4
    s.node("CommonsStub", "Node3D", "StandIns", {
        "position": v3(-75.5, 0, 0), "size": v3(6, 3.2, 6), "thickness": "0.3",
        "openings": '[{"wall": "e", "at": 0.0, "w": 1.8, "h": 2.4, "frame": false}]',
        "floor_material": 'ExtResource("birch")', "wall_material": 'SubResource("stub_wall")',
        "ceiling_material": 'SubResource("stub_wall")'}, script="room")
    s.node("CommonsLight", "Node3D", "StandIns", {
        "position": v3(-75.5, 3.19, 0), "kind": '"dome"', "energy": "1.5", "color": "Color(1, 0.93, 0.82, 1)",
        "light_range": "7.0"}, script="fixture")
    s.node("CommonsIndoors", "Node3D", "StandIns", {
        "position": v3(-75.5, 0, 0), "size": v3(6.6, 3.5, 6.6), "daylight": "0.0", "sky_visible": "false"},
        script="indoors")
    # tower shaft: interior master x 151.95..157.25, z -2.65..2.65 (stub 7 m tall)
    s.node("TowerStub", "Node3D", "StandIns", {
        "position": v3(154.6 - OX, 0, 0), "size": v3(5.3, 7, 5.3), "thickness": "0.25",
        "openings": '[{"wall": "w", "at": 0.0, "w": 1.0, "h": 2.2, "frame": false}, '
                    '{"wall": "w", "at": -2.025, "w": 1.0, "h": 2.2, "sill": 3.4, "frame": false}]',
        "floor_material": 'ExtResource("steel")', "wall_material": 'SubResource("stub_wall")',
        "ceiling_material": 'SubResource("stub_wall")'}, script="room")
    s.node("TowerC2", "CSGBox3D", "StandIns", {
        "position": v3(152.7 - OX, 3.3, -2.025), "size": v3(2.4, 0.2, 1.25), "use_collision": "true",
        "material": 'ExtResource("steel")'})
    s.node("TowerLight", "Node3D", "StandIns", {
        "position": v3(154.6 - OX, 6.99, 0), "kind": '"dome"', "energy": "1.2", "color": "Color(1, 0.97, 0.92, 1)",
        "light_range": "8.0"}, script="fixture")
    s.node("TowerIndoors", "Node3D", "StandIns", {
        "position": v3(154.6 - OX, 0, 0), "size": v3(5.9, 7.3, 5.9), "daylight": "0.0", "sky_visible": "false"},
        script="indoors")
    # library_centre v3 (CENTRE_V3.md): steps down across the nave into a sunken pit under a mezzanine at
    # +3.4 over the crossing; a 15 m stem north with the stair (not stood in here)
    s.node("CentreArm", "Node3D", "StandIns", {
        "position": v3(0, -0.68, -7.5), "length": "15.0", "width": "12.0", "wall_height": "6.08", "rise": "2.7",
        "end_s": '"open"', "end_n": '"glazed"', "has_floor": "true",
        "crossings": f'[{{"at": 7.5, "side": "ew", "width": {f(2 * HW)}, "wall_height": 6.08, "rise": {f(RISE)}, "groin": false}}]',
        "glass_material": 'ExtResource("glass")', "frame_material": 'ExtResource("steel")',
        "floor_material": 'ExtResource("birch")',
        "snow_height": "3.68", "snow_ends": '"n"', "snow_relief": "0.0", "snow_material": 'ExtResource("snow")'},
        script="vault")
    s.node("CentreArmSouth", "Node3D", "StandIns", {
        "position": v3(0, -0.68, 6), "length": "12.0", "width": "12.0", "wall_height": "6.08", "rise": "2.7",
        "end_n": '"open"', "end_s": '"glazed"', "has_floor": "true",
        "crossings": f'[{{"at": -6.0, "side": "ew", "width": {f(2 * HW)}, "wall_height": 6.08, "rise": {f(RISE)}, "groin": false}}]',
        "glass_material": 'ExtResource("glass")', "frame_material": 'ExtResource("steel")',
        "floor_material": 'ExtResource("birch")',
        "snow_height": "3.68", "snow_ends": '"s"', "snow_relief": "0.0", "snow_material": 'ExtResource("snow")'},
        script="vault")
    s.node("CentrePit", "CSGBox3D", "StandIns", {
        "position": v3(0, -0.78, 0), "size": v3(12, 0.2, 2 * HW), "use_collision": "true",
        "material": 'ExtResource("birch")'})
    for sx, nm in ((-1, "W"), (1, "E")):
        # steps down from the nave floor at |x| = 6 to the pit (-0.68) at |x| = 4.2, stood in by a ramp
        # (the real wing uses the Stairs kit, whose invisible ramp the walk navmesh can climb)
        ang = math.degrees(math.atan2(0.68, 1.8))
        s.node(f"CentreRamp{nm}", "CSGBox3D", "StandIns", {
            "position": v3(sx * 5.1, -0.34 - 0.053, 0), "rotation_degrees": v3(0, 0, sx * ang),
            "size": v3(math.hypot(1.8, 0.68), 0.1, 2 * HW), "use_collision": "true",
            "material": 'ExtResource("birch")'})
    s.node("CentreMezzanine", "CSGBox3D", "StandIns", {
        "position": v3(0, 3.2, 0), "size": v3(12, 0.4, 2 * HW), "use_collision": "true",
        "material": 'ExtResource("birch")'})
    s.node("CentreLamp", "Node3D", "StandIns", {
        "position": v3(0, 2.2, 0), "kind": '"bulb"', "cord": "0.6", "energy": "2.0",
        "color": "Color(1, 0.86, 0.68, 1)", "light_range": "9.0", "shadows": "false"}, script="fixture")
    s.node("CentreIndoors", "Node3D", "StandIns", {
        "position": v3(0, -0.68, -1.5), "size": v3(12.0, 9.4, 27.0), "daylight": "0.3"}, script="indoors")
    return s


if __name__ == "__main__":
    WING.write_text(build_wing().text())
    DEV.write_text(build_dev().text())
    print("wrote", WING.relative_to(ROOT), "and", DEV.relative_to(ROOT))
