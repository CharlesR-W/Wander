"""lm_lighthouse: a tall coastal lighthouse in the Stevenson manner, 27 m to the vane.

A white-rendered round tower tapering from 7.2 m across at the foot to 5.0 m under the gallery (a slightly
concave profile), on a grey stone plinth; a corbelled cornice carrying the gallery deck at 20.9 m with an iron
railing; a dark iron lantern: a low pedestal wall, twelve-sided glazing with astragals (the panes glow
warm: an emissive node drawn at every distance), a black dome, ventilator ball and wind vane. Four small
windows climb round the tower; a shut plank door in a stone surround on +Z, up two 0.15 m risers onto the
plinth; a low lean-to oil store with a slate roof on -X. Two sweeping beams (additive cones, as out_tower's)
and one unshadowed glow light in the lantern. Exterior only. A far mesh (12 sides, no small detail) takes
over at 150 m. Origin: ground at the tower's centre; door faces +Z.
The squat octagonal module-based version (with an interior) is lm_lighthouse_small (gen_lighthouse_small.py).
Run: python3 gen_lighthouse.py
"""
import math

from lmkit import LIB, MOD, RES, Landmark, obox, prism

NAME = "lm_lighthouse"
MATS = {
    "render": f"{RES}/materials/lm_lighthouse_render.tres",
    "stone": LIB("old_stone_wall"),
    "ashlar": LIB("Concrete046"),
    "iron": (0.06, 0.065, 0.07),
    "gallery": (0.13, 0.14, 0.14),
    "door": MOD("stone_door_planks"),
    "pane": (0.05, 0.06, 0.07),
    "slate": f"{RES}/materials/lm_chapel_slate.tres",
    "glass": (1.0, 0.84, 0.55, 1.4),
}
GLASS = MATS["glass"]

PLINTH_R = 4.0
PLINTH_TOP = 0.3
R_FOOT, R_TOP = 3.6, 2.5
TOWER_TOP = 19.9
DECK0, DECK1 = 20.7, 20.95      # gallery deck slab
RAIL_R, RAIL_H = 3.15, 1.05
LANT_R = 1.75
PED_TOP = 21.9                   # lantern pedestal wall
GLASS_TOP = 24.2
DOME0 = 24.4
TOP = 27.0


def tower_r(y):
    """Concave taper: steep near the foot, nearly straight under the cornice."""
    t = min(max((TOWER_TOP - y) / (TOWER_TOP - PLINTH_TOP), 0.0), 1.0)
    return R_TOP + (R_FOOT - R_TOP) * t ** 1.7


def ring_tube(m, mat, r, y, rad, n, sides, phase=0.0):
    path = [(r * math.cos(2 * math.pi * k / n + phase), y, r * math.sin(2 * math.pi * k / n + phase)) for k in range(n + 1)]
    m.tube(mat, path, rad, sides=sides, caps=False)


def build_into(m, far):
    S = 12 if far else 32
    # plinth: stone drum with a weathered top course
    m.lathe("stone", [(PLINTH_R + 0.05, -0.6), (PLINTH_R, PLINTH_TOP - 0.08), (PLINTH_R - 0.08, PLINTH_TOP)], sides=S)
    # tower shaft
    rows = 4 if far else 12
    prof = [(R_FOOT + 0.12, PLINTH_TOP - 0.02), (R_FOOT + 0.12, PLINTH_TOP + 0.35), (R_FOOT, PLINTH_TOP + 0.45)]
    for j in range(1, rows + 1):
        y = PLINTH_TOP + 0.45 + (TOWER_TOP - PLINTH_TOP - 0.45) * j / rows
        prof.append((tower_r(y), y))
    m.lathe("render", prof, sides=S, cap_top=False)
    # corbelled cornice: a pale ashlar course, then the dark-painted corbel and deck
    corb = [(R_TOP, TOWER_TOP), (R_TOP + 0.15, TOWER_TOP + 0.25), (R_TOP + 0.45, TOWER_TOP + 0.45),
            (RAIL_R + 0.05, DECK0 - 0.05), (RAIL_R + 0.15, DECK0)]
    m.lathe("ashlar", corb[:3] if not far else [corb[0], corb[2]], sides=S, cap_top=False)
    m.lathe("gallery", corb[2:], sides=S, cap_top=False)
    m.lathe("gallery", [(RAIL_R + 0.15, DECK0), (RAIL_R + 0.15, DECK1)], sides=S, cap_top=True)
    # railing
    if far:
        m.lathe("iron", [(RAIL_R, DECK1 + RAIL_H - 0.12), (RAIL_R, DECK1 + RAIL_H)], sides=S, cap_top=False)
        m.lathe("iron", [(RAIL_R - 0.03, DECK1 + RAIL_H), (RAIL_R - 0.03, DECK1 + RAIL_H - 0.12)], sides=S, cap_top=False)
    else:
        n = 36
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = RAIL_R * math.cos(a), RAIL_R * math.sin(a)
            m.tube("iron", [(x, DECK1, z), (x, DECK1 + RAIL_H, z)], 0.022 if k % 3 else 0.035, sides=5, caps=False)
        ring_tube(m, "iron", RAIL_R, DECK1 + RAIL_H, 0.035, 48, 6)
        ring_tube(m, "iron", RAIL_R, DECK1 + 0.55, 0.018, 48, 4)
        ring_tube(m, "iron", RAIL_R, DECK1 + 0.12, 0.015, 48, 4)
    # lantern pedestal (iron-sheeted), glazing frame, dome
    m.lathe("iron", [(LANT_R + 0.05, DECK1), (LANT_R, DECK1 + 0.1), (LANT_R, PED_TOP), (LANT_R + 0.08, PED_TOP),
                     (LANT_R + 0.08, PED_TOP + 0.08)], sides=S, cap_top=False)
    nl = 12
    lr = (LANT_R - 0.06) / math.cos(math.pi / nl) + 0.01   # the glazing's corner radius (lantern_glass)
    if not far:
        # astragals (glazing bars on the pane corners) and three horizontal bars; the glass is a separate lit part
        for k in range(nl):
            a = 2 * math.pi * k / nl + math.pi / nl
            m.tube("iron", [(lr * math.cos(a), PED_TOP, lr * math.sin(a)), (lr * math.cos(a), GLASS_TOP, lr * math.sin(a))],
                   0.035, sides=4, caps=False)
        for y in (PED_TOP + 0.05, PED_TOP + (GLASS_TOP - PED_TOP) * 0.5, GLASS_TOP - 0.03):
            ring_tube(m, "iron", lr, y, 0.03, nl, 4, phase=math.pi / nl)
    # cornice, dome, ventilator ball, vane
    m.lathe("iron", [(LANT_R + 0.02, GLASS_TOP), (LANT_R + 0.18, GLASS_TOP + 0.08), (LANT_R + 0.18, DOME0),
                     (LANT_R + 0.02, DOME0)], sides=S, cap_top=False)
    dome = [(LANT_R + 0.02, DOME0)]
    nd = 3 if far else 7
    for j in range(1, nd + 1):
        th = (math.pi / 2) * j / nd
        dome.append((0.22 + (LANT_R - 0.2) * math.cos(th), DOME0 + 1.25 * math.sin(th)))
    m.lathe("iron", dome, sides=S if not far else 10)
    m.lathe("iron", [(0.12, DOME0 + 1.2), (0.12, DOME0 + 1.45)], sides=8 if not far else 5, cap_top=False)
    ball = [(0.001, DOME0 + 1.4)] + [(0.34 * math.sin(math.pi * j / 6), DOME0 + 1.74 - 0.34 * math.cos(math.pi * j / 6))
                                     for j in range(1, 6)] + [(0.001, DOME0 + 2.08)]
    m.lathe("iron", ball, sides=12 if not far else 6, cap_top=False)
    m.tube("iron", [(0, DOME0 + 2.05, 0), (0, TOP, 0)], 0.035 if not far else 0.06, sides=5 if not far else 3)
    if not far:
        obox(m, "iron", (0.05, TOP - 0.45, 0), (0.75, 0.16, 0.02))        # vane
        obox(m, "iron", (-0.32, TOP - 0.45, 0), (0.12, 0.34, 0.03))
        for a in (0, 90):                                                  # compass arms
            obox(m, "iron", (0, TOP - 0.85, 0), (0.6, 0.025, 0.025), yaw=a)
    # small windows spiralling up (dark panes in stone surrounds), and the door surround on +Z
    if not far:
        for y, a in ((5.2, 120), (9.6, 250), (13.6, 30), (17.2, 160), (10.8, 75)):
            r = tower_r(y)
            yr = math.radians(a)
            dx, dz = math.sin(yr), math.cos(yr)
            obox(m, "ashlar", (dx * (r - 0.02), y, dz * (r - 0.02)), (0.78, 1.25, 0.16), yaw=a)
            obox(m, "pane", (dx * (r + 0.04), y - 0.02, dz * (r + 0.04)), (0.5, 0.92, 0.06), yaw=a)
            obox(m, "ashlar", (dx * (r + 0.08), y - 0.55, dz * (r + 0.08)), (0.86, 0.08, 0.2), yaw=a)   # sill
    # door: stone surround (jambs, lintel, small pediment), recessed plank door, two steps
    zf = R_FOOT + 0.12
    for sx in (-1, 1):
        obox(m, "ashlar", (sx * 0.78, PLINTH_TOP + 1.25, zf), (0.36, 2.5, 0.42))
    obox(m, "ashlar", (0, PLINTH_TOP + 2.65, zf + 0.02), (1.95, 0.36, 0.46))
    if not far:
        obox(m, "ashlar", (0, PLINTH_TOP + 2.92, zf + 0.04), (2.1, 0.12, 0.5))
        obox(m, "door", (0, PLINTH_TOP + 1.12, zf - 0.08), (1.2, 2.3, 0.08))
        for xb in (-0.4, 0.0, 0.4):
            obox(m, "door", (xb, PLINTH_TOP + 1.12, zf - 0.03), (0.07, 2.1, 0.03))
        obox(m, "iron", (0.42, PLINTH_TOP + 1.05, zf - 0.0), (0.04, 0.16, 0.04))
        obox(m, "ashlar", (0, -0.225, PLINTH_R + 0.25), (2.0, 0.75, 0.6))   # bottom step (top y 0.15)
    else:
        obox(m, "door", (0, PLINTH_TOP + 1.12, zf + 0.0), (1.2, 2.3, 0.2))
    # lean-to oil store on -X: rubble walls, slate mono-pitch roof falling away from the tower
    x0, x1, z0, z1 = -5.9, -2.4, -1.9, 1.9
    m.box("render", (x0, -0.5, z0), (x1, 2.6, z1))
    roof = [(x0 - 0.25, 2.55), (x1, 3.55)]
    q = lambda x, y, z: (x, y, z)
    for (xa, ya), (xb, yb) in [roof]:
        m.quad("slate", (q(xa, ya, z0 - 0.25), q(xa, ya, z1 + 0.25), q(xb, yb, z1 + 0.25), q(xb, yb, z0 - 0.25)))
        m.quad("slate", (q(xa, ya - 0.08, z1 + 0.25), q(xa, ya - 0.08, z0 - 0.25), q(xb, yb - 0.08, z0 - 0.25), q(xb, yb - 0.08, z1 + 0.25)))
    for zs in (z0, z1):   # gable cheeks under the roof
        pts = [(x0, 2.6, zs), (x1, 2.6, zs), (x1, 3.5, zs)]
        m.raw("render", pts if zs == z1 else pts[::-1], [(0, 1, 2)], smooth=False)
    if not far:
        m.box("stone", (x0 - 0.04, -0.5, z0 - 0.04), (x1, 0.35, z1 + 0.04))         # rubble footing course
        obox(m, "door", (x0 - 0.03, 1.05, 0.2), (0.06, 2.0, 0.95))                  # store door, end wall
        obox(m, "ashlar", (x0 - 0.05, 2.12, 0.2), (0.1, 0.14, 1.15))
        obox(m, "pane", (-4.6, 1.6, z1 + 0.03), (0.6, 0.6, 0.05))                   # small window, +Z wall
        obox(m, "ashlar", (-4.6, 1.26, z1 + 0.06), (0.75, 0.07, 0.12))


def lantern_glass():
    """The glazing: a 12-sided band, emissive (always drawn, so the lit lantern reads at any distance)."""
    from lmkit import Mesh
    g = Mesh(["glass"])
    nl = 12
    r = (LANT_R - 0.06) / math.cos(math.pi / nl)
    g.lathe("glass", [(r, PED_TOP), (r, GLASS_TOP)], sides=nl, phase=math.pi / nl, cap_top=True, smooth=False)
    return g


BEAM_SHADER = '''[sub_resource type="Shader" id="beamShader"]
code = "shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A soft additive light beam along a CylinderMesh (narrow end = +Y = the lens); as out_tower's.
uniform vec4 tint : source_color = vec4(1.0, 0.86, 0.62, 1.0);
uniform float strength = 0.12;
uniform float half_length = 30.0;
uniform float far_fade = 160.0;
varying float along;
void vertex() {
	along = clamp((half_length - VERTEX.y) / (2.0 * half_length), 0.0, 1.0);
}
void fragment() {
	float edge = pow(clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0), 2.0);
	float fade = pow(1.0 - along, 1.6);
	float d = length(VERTEX);
	float near = smoothstep(0.6, 4.0, d);
	float far = exp(-d / far_fade);
	ALBEDO = tint.rgb * strength * edge * fade * near * far;
}
"
'''


def build():
    L = Landmark(NAME, MATS, far_tint={"render": 0.95, "stone": 0.9, "iron": 1.0})
    build_into(L.near, False)
    build_into(L.far, True)
    # lit glazing (always drawn), lamp glow light, sweeping beams (always drawn)
    g = lantern_glass()
    path = f"mesh/{NAME}_glass.obj"
    from lmkit import LM
    g.write(str(LM / path))
    L.part_tris += g.tris()
    L.part_surfaces += 1
    L.ext_extra.append(f'[ext_resource type="ArrayMesh" path="{RES}/{path}" id="glassmesh"]')
    L.ext_extra.append('[ext_resource type="Script" path="res://assets/shared/modules/source/out_tower_beam.gd" id="beamspin"]')
    L.add_node('[node name="Lantern" type="MeshInstance3D" parent="."]\ncast_shadow = 0\nmesh = ExtResource("glassmesh")\n'
               f'surface_material_override/0 = {L._mat_ref("glass")}\n')
    L.add_node(f'[node name="Glow" type="OmniLight3D" parent="."]\nposition = Vector3(0, {(PED_TOP + GLASS_TOP) / 2:.2f}, 0)\n'
               'light_color = Color(1, 0.8, 0.52, 1)\nlight_energy = 1.4\nomni_range = 5.5\nomni_attenuation = 1.4\n')
    L.sub_extra.append(BEAM_SHADER)
    L.sub_extra.append('[sub_resource type="ShaderMaterial" id="beamMat"]\nrender_priority = 0\nshader = SubResource("beamShader")\n')
    L.sub_extra.append('[sub_resource type="CylinderMesh" id="beamMesh"]\ntop_radius = 0.4\nbottom_radius = 4.5\nheight = 60.0\n'
                       'radial_segments = 16\nrings = 1\ncap_top = false\ncap_bottom = false\n')
    y = (PED_TOP + GLASS_TOP) / 2
    L.add_node(f'[node name="Beam" type="Node3D" parent="."]\nposition = Vector3(0, {y:.2f}, 0)\nscript = ExtResource("beamspin")\n'
               'degrees_per_second = 20.0\nmetadata/light_volume = true\n')
    for nm, sx in (("A", -1), ("B", 1)):
        L.add_node(f'[node name="{nm}" type="MeshInstance3D" parent="Beam"]\nposition = Vector3({sx * 30.4}, 0, 0)\n'
                   f'rotation_degrees = Vector3(0, 0, {sx * 90})\ncast_shadow = 0\nmesh = SubResource("beamMesh")\n'
                   'surface_material_override/0 = SubResource("beamMat")\n')
    # colliders: plinth, tower, store, step
    L.cyl_collider((0, -0.15, 0), PLINTH_R, 0.9, name="Plinth")
    L.cyl_collider((0, 10.0, 0), R_FOOT + 0.1, 20.0, name="Tower")
    L.box_collider((-4.4, 1.5, 0), (3.2, 4.0, 3.9), name="Store")
    L.box_collider((0, -0.225, PLINTH_R + 0.25), (2.0, 0.75, 0.6), name="Step")
    L.box_collider((0, 1.5, R_FOOT + 0.2), (1.95, 3.0, 0.5), name="DoorSurround")
    L.write(
        summary=("Tall coastal lighthouse, 27 m to the vane: white-rendered round tower tapering 7.2 -> 5.0 m on a stone "
                 "plinth, corbelled gallery at 20.9 m with iron railing, dark iron lantern (glowing glazing drawn at every "
                 "distance, black dome, vane), two sweeping beams, one unshadowed glow light; shut door on +Z up two "
                 "0.15 m steps, small windows, lean-to oil store on -X; exterior only, far mesh from 150 m. "
                 "Origin = ground at the tower centre"),
        pad=(12.0, 12.0), size=(9.9, TOP, 8.0),
        root_meta={"radius": 6.0, "lights": 1, "door": "+Z"})


if __name__ == "__main__":
    build()
