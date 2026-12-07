#!/usr/bin/env python3
"""Writes places/arctic-station/wings/crossing_v2.tscn (rail line v2: along the crevasse) and
places/as-crossing-v2/rift.json (the rift's rim bands in master XZ, for the place's Snowfield holes).

See docs/arctic-prep/RAIL_V2.md. Wing frame = master - (0, 0, WING_Z), translation only.
Stage: blockout (terrain + crevasse + line, undressed).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from v2_numbers import *   # noqa: F401,F403

OUT = os.path.join(ROOT, "places/arctic-station/wings/crossing_v2.tscn")
RIFT_JSON = os.path.join(HERE, "rift.json")
WZ = WING_Z

# ---- the crevasse (master x, z, top width), south tip to north tip ----------------------------------
# composed for the ride (dressing pass): rift close on the east window (lip ~4-5 m off the line) from the dome,
# first crossing, the rift on the west window with a spur beyond it and a side crack on the east, second
# crossing, then it swings away east and the far room is ahead over open snow
MAIN = [(17, -97, 2), (10, -110, 9), (8, -124, 10), (2, -148, 24), (-8, -170, 12), (-10, -190, 11),
        (-2, -214, 22), (6, -234, 16), (16, -250, 10), (22, -268, 8), (24, -290, 5), (22, -308, 2)]
SPURS = {
    "SpurW": [(-26, -168, 2), (-34, -182, 8), (-48, -198, 2)],
    "SpurE": [(15, -170, 2), (22, -184, 6), (32, -197, 2)],
}
TAPER = 14.0
WOBBLE = 0.75 + 0.3      # half the width noise, plus fluting slack at the lip
RIM = 3.0                # least rim beyond the lips
BAND = 18.0              # band length in z (shorter = closer fit, more snowfield grid lines)


def hermite(pts, z):
    """Mirror of cr_rift.gd eval(): centreline x and width at z (pts in the rift's own frame)."""
    n = len(pts)
    z = min(max(z, pts[-1][1]), pts[0][1])
    i = 0
    while i < n - 2 and z < pts[i + 1][1]:
        i += 1
    p0, p1 = pts[i], pts[i + 1]
    dz = p1[1] - p0[1]
    u = (z - p0[1]) / dz

    def slope(k):
        a, b = pts[max(k - 1, 0)], pts[min(k + 1, n - 1)]
        d = b[1] - a[1]
        return ((b[0] - a[0]) / d, (b[2] - a[2]) / d)

    m0, m1 = slope(i), slope(i + 1)
    h00 = 2 * u**3 - 3 * u**2 + 1
    h10 = u**3 - 2 * u**2 + u
    h01 = -2 * u**3 + 3 * u**2
    h11 = u**3 - u**2
    x = p0[0] * h00 + m0[0] * dz * h10 + p1[0] * h01 + m1[0] * dz * h11
    w = p0[2] * h00 + m0[1] * dz * h10 + p1[2] * h01 + m1[1] * dz * h11
    return x, w


def lips(pts, z):
    x, w = hermite(pts, z)
    end = min(pts[0][1] - z, z - pts[-1][1])
    t = min(max(end / TAPER, 0.0), 1.0)
    hw = max(w * 0.5 * t * t * (3 - 2 * t), 0.05)
    return x - hw, x + hw


def make_bands(pts, length=BAND):
    zs, zn = pts[0][1] + RIM, pts[-1][1] - RIM
    nb = max(1, round((zs - zn) / length))
    out = []
    edges = [round(zs - (zs - zn) * b / nb, 3) for b in range(nb + 1)]   # each shared z edge computed once
    for b in range(nb):
        za, zb = edges[b], edges[b + 1]
        lo, hi = 1e9, -1e9
        z = za
        while z >= zb - 1e-6:
            l, r = lips(pts, z)
            lo, hi = min(lo, l - WOBBLE), max(hi, r + WOBBLE)
            z -= 0.5
        x0, x1 = math.floor(lo - RIM) - 0.13 * (b % 3), math.ceil(hi + RIM) + 0.11 * (b % 3)   # no two bands share an x edge
        out.append((x0, zb, x1 - x0, za - zb))
    return out


def overlap(a, b):
    e = 1e-3
    return a[0] < b[0] + b[2] - e and b[0] < a[0] + a[2] - e and a[1] < b[1] + b[3] - e and b[1] < a[1] + a[3] - e


main_bands = make_bands(MAIN)
spur_bands = {k: make_bands(v, 40.0) for k, v in SPURS.items()}
all_bands = main_bands + [b for v in spur_bands.values() for b in v]
for i, a in enumerate(all_bands):
    for b in all_bands[i + 1:]:
        if overlap(a, b):
            sys.exit(f"bands overlap: {a} {b}")

# where the line (x 0, girders |x| <= 1.08) is over the void, with 1.5 m of bearing beyond each lip
spans = []
z = NEAR_DOCK_FACE - 1.0
inside = False
while z > FAR_Z:
    l, r = lips(MAIN, z)
    over = l < 1.6 and r > -1.6
    if over and not inside:
        z0 = z
    if not over and inside:
        spans.append((z0 + 0.5, z - 0.5))
    inside = over
    z -= 0.25
if inside:
    spans.append((z0, z))

# ---- scene writing -----------------------------------------------------------------------------------
lines, ext, subs = [], [], []


def E(kind, path, id_):
    ext.append(f'[ext_resource type="{kind}" path="{path}" id="{id_}"]')


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def V(*a):
    return "Vector3(" + ", ".join(f(x) for x in a) + ")"


def node(name, type_=None, parent=".", inst=None, **props):
    head = f'[node name="{name}"'
    if type_:
        head += f' type="{type_}"'
    if parent is not None:
        head += f' parent="{parent}"'
    if inst:
        head += f' instance=ExtResource("{inst}")'
    lines.append(head + "]\n" + "".join(f"{k} = {v}\n" for k, v in props.items()))


def box(name, parent, pos, size, mat, rot=None):
    props = {"position": V(*pos), "size": V(*size), "material": f'ExtResource("{mat}")'}
    if rot:
        props["rotation_degrees"] = V(*rot)
    node(name, "CSGBox3D", parent, **props)


def w(z):   # master z -> wing z
    return z - WZ


E("Script", "res://places/arctic-station/wings/cr_rift.gd", "rift")
E("Material", "res://places/arctic-station/materials/cr_ice_rift.tres", "icecrev")
E("Material", "res://assets/shared/materials/snowfield.tres", "snow")   # the Snowfield's own ground shader, so rims match
E("Material", "res://places/arctic-station/materials/cr_concrete.tres", "concrete")
E("Material", "res://places/arctic-station/materials/cr_girder.tres", "girder")
E("Material", "res://places/arctic-station/materials/cr_rail.tres", "rail")
E("PackedScene", "res://assets/shared/props/rail_car.tscn", "car")

node("CrossingV2", "Node3D", parent=None)


def rift(name, pts, bands, **extra):
    loc = [(x, w(z), wd) for x, z, wd in pts]
    node(name, "Node3D", script='ExtResource("rift")',
         points="PackedVector3Array(" + ", ".join(f"{f(x)}, {f(z)}, {f(wd)}" for x, z, wd in loc) + ")",
         bands="Array[Rect2]([" + ", ".join(f"Rect2({f(b[0])}, {f(w(b[1]))}, {f(b[2])}, {f(b[3])})" for b in bands) + "])",
         taper=f(TAPER), wall_material='ExtResource("icecrev")', rim_material='ExtResource("snow")', **extra)


import os as _os
# rift walls cast no shadows by default: in the storm (the only weather now) they buy nothing visible and cost ~1 ms (perf 2026-12-07)
_RS = {} if _os.environ.get("CR_RIFT_SHADOWS", "0") == "1" else {"wall_shadows": "false"}
rift("Rift", MAIN, main_bands, seed="3", **_RS)
for k, v in SPURS.items():
    rift(k, v, spur_bands[k], seed=str(len(k) + 5), depth="18.0", **_RS)

# depth demo (stage 2): snow-capped box ledges and CSG icicles on z -138..-170 were tried and dropped;
# box ledges read as floating slabs and the icicles hid under the cornice. Depth comes from cr_ice_rift.
# ---- the line (blockout) ------------------------------------------------------------------------------
G_IN, G_OUT = 0.68, 1.08
G_TOP = RAIL_TOP - 0.16
node("Line", "CSGCombiner3D", use_collision="true")
# on the snow: a shallow box girder whose foot is buried; over the void: 1.4 m girders + fish-belly truss
segs = []
prev = NEAR_DOCK_FACE - 0.05
for a, b in spans:
    segs.append(("snow", prev, a + 2.0))
    segs.append(("void", a + 2.0, b - 2.0))
    prev = b - 2.0
segs.append(("snow", prev, FAR_Z))
for i, (kind, za, zb) in enumerate(segs):
    L = za - zb
    zc = w((za + zb) / 2)
    bot = -0.35 if kind == "snow" else G_TOP - 1.4
    for s, sx in (("W", -1), ("E", 1)):
        box(f"G{i}{s}", "Line", (sx * (G_IN + G_OUT) / 2, (G_TOP + bot) / 2, zc), (G_OUT - G_IN, G_TOP - bot, L), "girder")
        box(f"R{i}{s}", "Line", (sx * 0.88, RAIL_TOP - 0.07, zc), (0.08, 0.14, L), "rail")
    if kind == "void":
        # abutments on the snow at each end, and a fish-belly bottom chord under each girder
        for e, ze in (("N", zb), ("S", za)):
            box(f"Abut{i}{e}", "Line", (0, -1.5, w(ze) + (-1.5 if e == "N" else 1.5)), (3.0, 3.6, 3.0), "concrete")
        npnl = max(4, round(L / 6))
        for s, sx in (("W", -1), ("E", 1)):
            x = sx * (G_IN + G_OUT) / 2
            pts = []
            for k in range(npnl + 1):
                u = k / npnl
                pts.append((w(za - L * u), bot - 1.2 - 3.0 * 4 * u * (1 - u)))
            for k in range(npnl):
                (z0, y0), (z1, y1) = pts[k], pts[k + 1]
                ln = math.hypot(z1 - z0, y1 - y0)
                ang = math.degrees(math.atan2(y1 - y0, -(z1 - z0)))
                box(f"Ch{i}{s}{k}", "Line", (x, (y0 + y1) / 2, (z0 + z1) / 2), (0.22, 0.22, ln), "girder", rot=(ang, 0, 0))
                box(f"Po{i}{s}{k}", "Line", (x, (bot + y0) / 2, z0), (0.16, bot - y0, 0.16), "girder")
# ---- dressing: speed and scale along the line (MultiMeshes: one draw call per kind, no collision) -------
E("Material", "res://places/arctic-station/materials/cr_galv.tres", "galv")
E("Shader", "res://places/arctic-station/materials/cr_far_halo.gdshader", "farhalo")


def sub(type_, id_, **props):
    subs.append(f'[sub_resource type="{type_}" id="{id_}"]\n' + "".join(f"{k} = {v}\n" for k, v in props.items()))


def mmesh(name, mesh_id, xforms, parent="Dress"):
    """xforms: list of (x, y, z) master positions, or (x, y, z, yaw_deg)."""
    buf = []
    for t in xforms:
        x, y, z = t[0], t[1], w(t[2])
        c, sn = (math.cos(math.radians(t[3])), math.sin(math.radians(t[3]))) if len(t) > 3 else (1.0, 0.0)
        buf += [c, 0, sn, x, 0, 1, 0, y, -sn, 0, c, z]
    sub("MultiMesh", "mm_" + name, transform_format="1", instance_count=str(len(xforms)),
        mesh=f'SubResource("{mesh_id}")', buffer="PackedFloat32Array(" + ", ".join(f(v) for v in buf) + ")")
    node(name, "MultiMeshInstance3D", parent, multimesh=f'SubResource("mm_{name}")', cast_shadow="0")


def boxmesh(id_, size, mat):
    sub("BoxMesh", id_, size=V(*size), material=mat)


def on_void(z, pad=0.0):
    return any(a + pad >= z >= b - pad for a, b in spans)


sub("StandardMaterial3D", "m_pole_w", albedo_color="Color(0.86, 0.86, 0.84, 1)", roughness="0.6")
sub("StandardMaterial3D", "m_pole_r", albedo_color="Color(0.62, 0.07, 0.05, 1)", roughness="0.5")
sub("StandardMaterial3D", "m_dark", albedo_color="Color(0.16, 0.17, 0.18, 1)", roughness="0.55", metallic="0.3")
sub("StandardMaterial3D", "m_lens", albedo_color="Color(0, 0, 0, 1)", emission_enabled="true",
    emission="Color(0.8, 0.92, 1, 1)", emission_energy_multiplier="18.0")
LAMP_RGB = "Color(0.78, 0.9, 1, 1)"   # cool: the user wants no warm light outside (brief, 2026-12-06)
LAMP_HALO_E, LAMP_RING = "0.5", "0.0"
sub("ShaderMaterial", "m_lamp_halo", shader='ExtResource("farhalo")', **{
    "shader_parameter/color": LAMP_RGB, "shader_parameter/energy": LAMP_HALO_E, "shader_parameter/sharpness": "7.0", "shader_parameter/ring_dark": LAMP_RING,
    "shader_parameter/fade_distance": "320.0", "shader_parameter/near_fade": "14.0",
    "shader_parameter/min_angle": "0.008", "shader_parameter/quad_size": "1.2"})
sub("QuadMesh", "q_lamp_halo", size="Vector2(1.2, 1.2)", material='SubResource("m_lamp_halo")')
node("Dress", "Node3D")

# cross ties between the girders, every 1.2 m: the floor glass shows them stream past (and the chasm between)
TIE_Y = RAIL_TOP - 0.18
boxmesh("b_tie", (2 * G_IN, 0.08, 0.14), 'SubResource("m_dark")')
mmesh("Ties", "b_tie", [(0, TIE_Y, z) for z in [NEAR_DOCK_FACE - 1.0 - 1.2 * k for k in range(140)] if z > FAR_Z + 0.5])
# stiffener ribs on the girders' outer faces every 2 m: the girders' rhythm in the side and forward views
GH_SNOW, GH_VOID = G_TOP + 0.35, 1.4
boxmesh("b_rib_s", (0.05, GH_SNOW, 0.1), 'ExtResource("girder")')
boxmesh("b_rib_v", (0.05, GH_VOID, 0.1), 'ExtResource("girder")')
ribs_s, ribs_v = [], []
z = NEAR_DOCK_FACE - 2.0
while z > FAR_Z + 1.0:
    for sx in (-1, 1):
        x = sx * (G_OUT + 0.025)
        if on_void(z, -2.0):
            ribs_v.append((x, G_TOP - GH_VOID / 2, z))
        else:
            ribs_s.append((x, G_TOP - GH_SNOW / 2, z))
    z -= 2.0
mmesh("RibsSnow", "b_rib_s", ribs_s)
mmesh("RibsVoid", "b_rib_v", ribs_v)

# snow poles (delineators) on the east side every 6 m where the line is on snow: white, red cap, 1.5 m
boxmesh("b_pole", (0.045, 1.2, 0.045), 'SubResource("m_pole_w")')
boxmesh("b_cap", (0.05, 0.3, 0.05), 'SubResource("m_pole_r")')
poles = []
for z in [NEAR_DOCK_FACE - 6.0 - 6.0 * k for k in range(30)]:
    if z < FAR_Z + 3:
        continue
    l, r = lips(MAIN, z)
    for x in (-4.5, 4.5):   # far enough out to show over the sill; only on open snow
        if not (l - 2.5 < x < r + 2.5):
            poles.append((x, z))
mmesh("Poles", "b_pole", [(x, 0.5, z) for x, z in poles])
mmesh("PoleCaps", "b_cap", [(x, 1.25, z) for x, z in poles])

# line lamps: a galvanised post on the west side every 24 m, a dark head with a cool lens facing the track, a
# small unshadowed light on the track and a faint distance-growing halo (cr_far_halo): a working guideway's
# markers, dim enough not to become a string of lights.
LAMP_X, HEAD_Y = -1.5, CAR_Y + 1.8   # head in the window band (sill +0.60, head +2.11): it passes the glass
boxmesh("b_post", (0.09, 1.0, 0.09), 'ExtResource("galv")')
boxmesh("b_head", (0.34, 0.12, 0.2), 'SubResource("m_dark")')
sub("SphereMesh", "s_lens", radius="0.05", height="0.1", radial_segments="8", rings="4", material='SubResource("m_lens")')
lamps = [NEAR_DOCK_FACE - 6.0 - 24.0 * k for k in range(8)]
lamps = [z for z in lamps if z > FAR_Z + 4.0]
post_x = []
for i, z in enumerate(lamps):
    foot = (G_TOP - 1.4) if on_void(z, 1.0) else -0.4
    hgt = HEAD_Y - foot
    node(f"LampPost{i}", "MeshInstance3D", "Dress", position=V(LAMP_X, foot + hgt / 2, w(z)), scale=V(1, hgt, 1),
         mesh='SubResource("b_post")', cast_shadow="0")
    if on_void(z, 1.0):   # bracket from the girder to the post
        node(f"LampBracket{i}", "MeshInstance3D", "Dress", position=V((LAMP_X - G_OUT) / 2, G_TOP - 0.5, w(z)),
             scale=V(abs(LAMP_X + G_OUT) / 0.09, 0.12, 1), mesh='SubResource("b_post")', cast_shadow="0")
    node(f"LampHead{i}", "MeshInstance3D", "Dress", position=V(LAMP_X + 0.12, HEAD_Y + 0.06, w(z)),
         mesh='SubResource("b_head")', cast_shadow="0")
    node(f"LampLens{i}", "MeshInstance3D", "Dress", position=V(LAMP_X + 0.22, HEAD_Y - 0.01, w(z)),
         mesh='SubResource("s_lens")', cast_shadow="0")
    node(f"LampHalo{i}", "MeshInstance3D", "Dress", position=V(LAMP_X + 0.25, HEAD_Y - 0.03, w(z)),
         mesh='SubResource("q_lamp_halo")', cast_shadow="0")
    if True:
        node(f"LampLight{i}", "OmniLight3D", "Dress", position=V(LAMP_X + 0.3, HEAD_Y - 0.15, w(z)),
             light_color=LAMP_RGB, light_energy="1.1", omni_range="7.0", omni_attenuation="1.4",
             light_volumetric_fog_energy="0.0", shadow_enabled="false")

# rift floods: four cool floodlights on lamp posts, aimed down the ice walls at the ride's key stretches, so
# the chasm reads in storm and at night and the ride has a lit set piece every ~30 s (motivated: a flood head)
sub("StandardMaterial3D", "m_flood_lens", albedo_color="Color(0, 0, 0, 1)", emission_enabled="true",
    emission="Color(0.86, 0.93, 1, 1)", emission_energy_multiplier="25.0")
boxmesh("b_flood", (0.28, 0.2, 0.18), 'SubResource("m_dark")')
sub("QuadMesh", "q_flood_lens", size="Vector2(0.22, 0.14)", material='SubResource("m_flood_lens")')
for k, (z, tgt) in enumerate(((-120.0, (14.0, -9.0, -124.0)), (-144.0, (-8.0, -5.0, -150.0)),
                              (-192.0, (-10.0, -2.5, -188.0)), (-216.0, (9.0, -15.0, -221.0)))):
    pos = (LAMP_X, HEAD_Y + 0.35, z)
    dx, dy, dz = tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]
    yaw = math.degrees(math.atan2(-dx, -dz))
    pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    rot = V(pitch, yaw, 0)
    node(f"FloodHead{k}", "MeshInstance3D", "Dress", position=V(pos[0], pos[1], w(z)), rotation_degrees=rot,
         mesh='SubResource("b_flood")', cast_shadow="0")
    fx, fy, fz = dx / math.sqrt(dx * dx + dy * dy + dz * dz), dy / math.sqrt(dx * dx + dy * dy + dz * dz), dz / math.sqrt(dx * dx + dy * dy + dz * dz)
    node(f"FloodLens{k}", "MeshInstance3D", "Dress", position=V(pos[0] + fx * 0.1, pos[1] + fy * 0.1, w(z) + fz * 0.1),
         rotation_degrees=V(-pitch, yaw + 180, 0),
         mesh='SubResource("q_flood_lens")', cast_shadow="0")
    node(f"Flood{k}", "SpotLight3D", "Dress", position=V(pos[0], pos[1], w(z)), rotation_degrees=rot,
         light_color="Color(0.86, 0.93, 1, 1)", light_energy="7.0", spot_range="42.0", spot_angle="24.0",
         spot_attenuation="0.8", light_volumetric_fog_energy="0.15", shadow_enabled="false")

# ---- set pieces for the middle of the ride: one per stretch, lit by the floods at night ---------------
node("SetPieces", "Node3D", "Dress")
SP = "Dress/SetPieces"


def bar(name, a, b_, t, mat):
    """A square bar of side t from point a to point b (master coords)."""
    dx, dy, dz = b_[0] - a[0], b_[1] - a[1], b_[2] - a[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    yaw = math.degrees(math.atan2(-dx, -dz))
    pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    node(name, "MeshInstance3D", SP, position=V((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, w((a[2] + b_[2]) / 2)),
         rotation_degrees=V(pitch, yaw, 0), scale=V(t / 0.09, t / 0.09, L), mesh='SubResource("b_unit")', cast_shadow="0")


sub("BoxMesh", "b_unit", size=V(0.09, 0.09, 1.0), material='ExtResource("galv")')
sub("StandardMaterial3D", "m_rope", albedo_color="Color(0.2, 0.32, 0.5, 1)", roughness="0.8")
boxmesh("b_rung", (0.42, 0.04, 0.04), 'SubResource("m_dark")')

# 1. crossing 1 (z -150): a survey jib on the west rim, its boom out over the chasm and a rope ladder
#    hanging free from it into the dark (free-hanging, so it never depends on where the ice wall is)
JX, JZ = -13.6, -150.0          # jib foot, 2.9 m back from the nominal lip (-10.7)
TIP = (-7.6, 2.6, JZ)           # boom tip, 3.1 m out over the chasm
node("JibBase", "MeshInstance3D", SP, position=V(JX, 0.1, w(JZ)), mesh='SubResource("b_flood")', scale=V(4, 1, 6))
bar("JibMast", (JX, 0.0, JZ), (JX, 3.0, JZ), 0.16, "galv")
bar("JibBoom", (JX, 2.7, JZ), TIP, 0.13, "galv")
bar("JibStay", (JX, 3.0, JZ), (JX + 3.2, 2.75, JZ), 0.04, "galv")
bar("JibBack", (JX, 3.0, JZ), (JX - 2.2, 0.0, JZ + 0.6), 0.04, "galv")
bar("JibBack2", (JX, 3.0, JZ), (JX - 2.2, 0.0, JZ - 0.6), 0.04, "galv")
node("JibWinch", "MeshInstance3D", SP, position=V(JX + 0.35, 0.6, w(JZ)), mesh='SubResource("b_flood")', scale=V(1.6, 2.2, 2.4))
LAD_TOP, LAD_BOT = TIP[1] - 0.1, -8.5
for s_, dz_ in (("A", -0.21), ("B", 0.21)):
    node(f"LadRope{s_}", "MeshInstance3D", SP, position=V(TIP[0], (LAD_TOP + LAD_BOT) / 2, w(JZ + dz_)),
         scale=V(0.025 / 0.09, 0.025 / 0.09, LAD_TOP - LAD_BOT), mesh='SubResource("b_unit")', cast_shadow="0",
         rotation_degrees=V(90, 0, 0))
mmesh("LadRungs", "b_rung", [(TIP[0], y, JZ, 90) for y in [LAD_TOP - 0.35 * k for k in range(1, 31)] if y > LAD_BOT + 0.1], parent=SP)

# 2. the west stretch (z -188): a sagging snow bridge across the rift, ends sunk in the rims, an icy core
#    under a snow crust (CSGPolygon3D extruded along -Z, 3.4 m wide)
BXA, BXB, BZ, BW = -18.2, -2.9, -186.3, 3.4
LA, LB = -15.5, -4.9            # nominal lips
top, bot = [], []
n = 24
for k in range(n + 1):
    x = BXA + (BXB - BXA) * k / n
    u = min(max((x - LA) / (LB - LA), 0.0), 1.0)
    sag = math.sin(math.pi * u) ** 1.4
    out = max(LA - x, x - LB, 0.0)          # beyond a lip: dive under the rim snow
    yt = 0.12 - 1.25 * sag + 0.08 * math.sin(k * 1.7) * (1.0 if out == 0 else 0.0) - 0.3 * out
    top.append((x, yt))
    bot.append((x, yt - 0.35 - (0.9 + 0.7 * sag) * (0.25 + 0.75 * min(1.0, 4 * u * (1 - u) + 0.2))))
crust = top + [(x, y - 0.35) for x, y in reversed(top)]
core = [(x, y - 0.34) for x, y in top] + list(reversed(bot))
for nm, poly, mat in (("BridgeCrust", crust, 'ExtResource("snow")'), ("BridgeCore", core, 'ExtResource("icecrev")')):
    node(nm, "CSGPolygon3D", SP, position=V(0, 0, w(BZ)), depth=f(BW), material=mat,
         polygon="PackedVector2Array(" + ", ".join(f"{f(x)}, {f(y)}" for x, y in poly) + ")")

# 3. crossing 2 (z -229): an instrument mast on the east rim: lattice of three legs, cross-arm with sensors,
#    guy wires, and a small cool marker lamp on top
MX, MZ, MH = 16.8, -229.5, 9.0
legs = [(MX + 0.35 * math.cos(a), MZ + 0.35 * math.sin(a)) for a in (0.0, 2.094, 4.189)]
for i, (lx, lz) in enumerate(legs):
    bar(f"MastLeg{i}", (lx, -0.3, lz), (MX + 0.08 * math.cos(i * 2.094), MH, MZ + 0.08 * math.sin(i * 2.094)), 0.05, "galv")
for k in range(1, 7):
    y = k * 1.4
    sh = 1.0 - 0.75 * y / MH
    for i in range(3):
        a0, a1 = legs[i], legs[(i + 1) % 3]
        bar(f"MastRing{k}{i}", (MX + (a0[0] - MX) * sh, y, MZ + (a0[1] - MZ) * sh),
            (MX + (a1[0] - MX) * sh, y, MZ + (a1[1] - MZ) * sh), 0.03, "galv")
bar("MastArm", (MX - 1.1, MH - 1.2, MZ), (MX + 1.1, MH - 1.2, MZ), 0.05, "galv")
for i, dx_ in enumerate((-1.05, 1.05)):
    node(f"MastSensor{i}", "MeshInstance3D", SP, position=V(MX + dx_, MH - 1.05, w(MZ)), mesh='SubResource("b_flood")',
         scale=V(0.6, 1.2, 0.9))
for i, (ax, az) in enumerate(((MX + 6.0, MZ - 3.5), (MX + 0.5, MZ + 7.0), (MX + 4.5, MZ - 5.5))):
    bar(f"MastGuy{i}", (MX, MH * 0.8, MZ), (ax, 0.0, az), 0.015, "galv")
node("MastLens", "MeshInstance3D", SP, position=V(MX, MH + 0.12, w(MZ)), mesh='SubResource("s_lens")', cast_shadow="0")
node("MastHalo", "MeshInstance3D", SP, position=V(MX, MH + 0.12, w(MZ)), mesh='SubResource("q_lamp_halo")', cast_shadow="0")
node("MastLight", "OmniLight3D", SP, position=V(MX, MH - 0.3, w(MZ)), light_color=LAMP_RGB, light_energy="1.5",
     omni_range="9.0", light_volumetric_fog_energy="0.0", shadow_enabled="false")

# drift fences on the windward (west) side of the open-snow stretches: galvanised slatted panels on posts,
# the lower 0.35 m buried; they give the open snow a scale and the wind a direction
boxmesh("b_fpost", (0.08, 2.2, 0.08), 'ExtResource("galv")')
boxmesh("b_slat", (0.02, 0.11, 2.5), 'ExtResource("galv")')
fposts, slats = [], []
for x0, za, zb in ((-13.0, -99.0, -127.0), (-12.0, -242.0, -257.0), (-21.0, -140.0, -160.0)):
    nz = int((za - zb) / 2.5)
    for k in range(nz + 1):
        zz = za - 2.5 * k
        xx = x0 + 0.6 * math.sin(zz * 0.21)
        fposts.append((xx, 0.75, zz))
        if k < nz:
            xm = x0 + 0.6 * math.sin((zz - 1.25) * 0.21)
            for r in range(5):
                slats.append((xm, 0.05 + 0.3 * r, zz - 1.25, math.degrees(math.atan2(0.6 * 0.21 * math.cos((zz - 1.25) * 0.21) * -1, 1)) * 0))
mmesh("FencePosts", "b_fpost", fposts)
mmesh("FenceSlats", "b_slat", slats)

# ---- the car --------------------------------------------------------------------------------------------
node("RailCar", None, inst="car", position=V(0, CAR_Y, w(CAR_A)), travel=V(0, 0, TRAVEL), duration="130.0",
     landing_a='NodePath("../../Observatory/ObsLandingA")')

# the ride out settles into a lull as it nears the far room (cr_ride_lull.gd: Weather.gust_range only)
E("Script", "res://places/arctic-station/wings/cr_ride_lull.gd", "ridelull")
node("RideLull", "Node", script='ExtResource("ridelull")', car='NodePath("../RailCar")')

# the cabin light warmer and a little stronger (it was flat cold-white), and four small marker lamps on the
# roof corners (cr_far_halo) so the car reads from the dome in storm and at night
E("Script", "res://places/arctic-station/wings/tw_no_fog.gd", "nofog")
# at night the cabin light lit the storm just outside the glass into a grey wall: no fog scatter for it
node("CabinNoFog", "Node", "RailCar", script='ExtResource("nofog")', targets='Array[NodePath]([NodePath("../CabinLight")])')
node("CabinLight", None, parent="RailCar", color="Color(1, 0.88, 0.72, 1)", energy="1.15", light_range="4.5")
sub("ShaderMaterial", "m_car_halo", shader='ExtResource("farhalo")', **{
    "shader_parameter/color": "Color(0.85, 0.93, 1, 1)", "shader_parameter/energy": "0.7",
    "shader_parameter/sharpness": "7.0", "shader_parameter/fade_distance": "320.0",
    "shader_parameter/near_fade": "10.0", "shader_parameter/min_angle": "0.011", "shader_parameter/quad_size": "1.0"})
sub("QuadMesh", "q_car_halo", size="Vector2(1, 1)", material='SubResource("m_car_halo")')
for k, (cx, cz) in enumerate(((-1.05, 1.75), (1.05, 1.75), (-1.05, -1.75), (1.05, -1.75))):
    node(f"CarMarkLens{k}", "MeshInstance3D", "RailCar", position=V(cx, 2.6, cz), mesh='SubResource("s_lens")', cast_shadow="0")
    node(f"CarMarkHalo{k}", "MeshInstance3D", "RailCar", position=V(cx, 2.6, cz + (0.06 if cz > 0 else -0.06)),
         mesh='SubResource("q_car_halo")', cast_shadow="0")

E("Script", "res://core/kit/markers.gd", "marker")
for name, pos, rot, note in [
    ("V2CarFloor", (0.0, 1.62, 0.7), (-68, 0, 0), "from the car: down through the floor glass"),
    ("V2CarWest", (-0.5, 1.62, -0.65), (-24, 90, 0), "from the car: standing at the west glass, looking out and down"),
    ("V2CarEast", (0.5, 1.62, 0.65), (-24, -90, 0), "from the car: standing at the east glass, looking out and down"),
    ("V2CarFwdW", (0.3, 1.62, 0.6), (-10, 66, 0), "from the car: ahead along the west glass"),
    ("V2CarFwdE", (-0.3, 1.62, 0.6), (-10, -66, 0), "from the car: ahead along the east glass"),
]:
    node(name, "Marker3D", "RailCar", position=V(*pos), rotation_degrees=V(*rot), script='ExtResource("marker")',
         note=f'"{note}"')

# ---- call box B (far room's free south-wall strip, RAIL_V2 interface) and the walk route ----------
E("PackedScene", "res://assets/shared/props/rail_call_box.tscn", "callbox")
node("CallB", None, inst="callbox", position=V(-1.06, CAR_Y + 1.15, w(FAR_Z - 0.3)), rotation_degrees=V(0, 180, 0),
     car='NodePath("../RailCar")', dock='"B"')
# Navigation-only links over the dock seams (the walk navmesh doesn't join the docked car's floor, +0.88, to the
# observatory porch at A or to the far room's floor, +0.98, at B). The walk still drives the real controller across.
FAR_FLOOR_Y = 0.98
for name, a, b in [("DockALink", (0, CAR_Y, NEAR_DOCK_FACE + 0.7), (0, CAR_Y, CAR_A + 0.5)),
                   ("DockBLink", (0, FAR_FLOOR_Y, FAR_Z - 0.6), (0, CAR_Y, CAR_B))]:
    node(name, "NavigationLink3D", start_position=V(a[0], a[1], w(a[2])), end_position=V(b[0], b[1], w(b[2])))
for name, pos, order, ride in [
    ("CrossWp1000Board", (0, CAR_Y, CAR_A + 0.15), 1000, True),
    ("CrossWp1001Arrive", (0.3, CAR_Y, FAR_Z - 0.7), 1001, False),
    ("CrossWp1200Board", (0, CAR_Y, CAR_B - 0.15), 1200, True),
    ("CrossWp1201Arrive", (0.6, CAR_Y, NEAR_DOCK_FACE + 1.3), 1201, False),
]:
    props = {"position": V(pos[0], pos[1], w(pos[2])), "script": 'ExtResource("marker")', "kind": '"waypoint"',
             "order": str(order)}
    if ride:
        props["metadata/ride_car"] = 'NodePath("../RailCar")'
    node(name, "Marker3D", **props)

text = ("; Crossing v2 wing (rail line along the crevasse), BLOCKOUT. Written by\n"
        "; places/as-crossing-v2/author_crossing_v2.py: edit that and re-run it. Frame: master - (0, 0, %g).\n" % WZ
        + "; Void spans (master z): " + ", ".join(f"{a:.1f}..{b:.1f}" for a, b in spans) + "\n"
        + "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + ("\n\n" if subs else "")
        + "\n".join(lines))
tmp = OUT + ".tmp"
open(tmp, "w").write(text)
os.replace(tmp, OUT)
# Snowfield holes = the bands, except that where two bands share a z edge the narrower one is grown 0.1 m
# into the wider (which covers that strip with its rim), so no two holes share a grid line (the Snowfield
# keeps duplicate cut lines and makes zero-width cells) and no strip is left uncovered
def _contains(a, b):   # a's x range contains b's
    return a[0] <= b[0] + 1e-6 and a[0] + a[2] >= b[0] + b[2] - 1e-6


holes = []
for b in all_bands:
    z0, z1 = b[1], b[1] + b[3]
    for o in all_bands:
        if o is b or o[0] >= b[0] + b[2] or b[0] >= o[0] + o[2]:
            continue
        if abs(o[1] + o[3] - b[1]) < 1e-6:          # o lies north of b, sharing b's north edge
            if _contains(o, b): z0 -= 0.1
            elif not _contains(b, o): print("warning: bands share an edge without containment", b, o)
        if abs(o[1] - (b[1] + b[3])) < 1e-6:        # o lies south of b
            if _contains(o, b): z1 += 0.1
            elif not _contains(b, o): print("warning: bands share an edge without containment", b, o)
    holes.append((b[0], z0, b[2], z1 - z0))
json.dump({"bands": all_bands, "holes": holes, "spans": spans}, open(RIFT_JSON, "w"), indent=1)
print("wrote", OUT, "nodes:", len(lines))
print("void spans (master z):", [(round(a, 1), round(b, 1)) for a, b in spans])
print("bands:", len(all_bands))
