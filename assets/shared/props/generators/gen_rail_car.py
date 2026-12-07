"""Emit assets/shared/props/rail_car.tscn. Car frame: origin = cabin floor centre, A end +Z, B end -Z.
Run: python3 gen_rail_car.py  (from the scratchpad)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tscn import CSG, Scene

OUT = "/home/crw/Programming/Wander/assets/shared/props/rail_car.tscn"
s = Scene()

# ---------------------------------------------------------------- resources
rough = s.ext_res("Texture2D", "res://assets/library/textures/Metal032/Metal032_2K-JPG_Roughness.jpg", "paint_rough")
normal = s.ext_res("Texture2D", "res://assets/library/textures/Metal032/Metal032_2K-JPG_NormalGL.jpg", "paint_normal")
script = s.ext_res("Script", "res://core/kit/rail_car.gd", "script")
fixture = s.ext_res("Script", "res://core/kit/fixture.gd", "fixture")
fl_diff = s.ext_res("Texture2D", "res://assets/shared/art/signage/car_floor.png", "floor_diff")
fl_nor = s.ext_res("Texture2D", "res://assets/library/textures/rubber_tiles/rubber_tiles_nor_gl_1k.jpg", "floor_nor")
fl_rough = s.ext_res("Texture2D", "res://assets/library/textures/rubber_tiles/rubber_tiles_rough_1k.jpg", "floor_rough")
dp_diff = s.ext_res("Texture2D", "res://assets/library/textures/DiamondPlate003/DiamondPlate003_2K-JPG_Color.jpg", "dp_diff")
dp_nor = s.ext_res("Texture2D", "res://assets/library/textures/DiamondPlate003/DiamondPlate003_2K-JPG_NormalGL.jpg", "dp_nor")
dp_rough = s.ext_res("Texture2D", "res://assets/library/textures/DiamondPlate003/DiamondPlate003_2K-JPG_Roughness.jpg", "dp_rough")
birch_tex = s.ext_res("Texture2D", "res://assets/shared/materials/birch_ply_diff.jpg", "birch_diff")
panel_tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/car_panel.png", "panel_tex")
plate_tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/car_plate.png", "plate_tex")
hazard_tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/hazard_stripe.png", "hazard_tex")
snd_hum = s.ext_res("AudioStream", "res://assets/shared/audio/ambience/arctic_rail_car_hum.ogg", "snd_hum")
snd_wheels = s.ext_res("AudioStream", "res://assets/shared/audio/ambience/rail_car_wheels.ogg", "snd_wheels")
snd_start = s.ext_res("AudioStream", "res://assets/shared/audio/sfx/arctic_rail_car_start.ogg", "snd_start")
snd_stop = s.ext_res("AudioStream", "res://assets/shared/audio/sfx/arctic_rail_car_stop.ogg", "snd_stop")
extinguisher = s.ext_res("PackedScene", "res://assets/library/models/korean_fire_extinguisher_01/korean_fire_extinguisher_01.gltf", "extinguisher")


def paint(id_, col, rough_v=0.8, extra=""):
    return s.sub_res("StandardMaterial3D", id_, f"""
albedo_color = Color({col})
roughness = {rough_v}
roughness_texture = {rough}
normal_enabled = true
normal_scale = 0.25
normal_texture = {normal}
uv1_triplanar = true
uv1_scale = Vector3(0.5, 0.5, 0.5)
metallic_specular = 0.2
{extra}""")


ENAMEL = paint("Enamel", "0.86, 0.87, 0.86, 1")
SIGNAL = paint("Signal_red", "0.6, 0.13, 0.075, 1", 0.62)
CHASSIS = paint("Chassis", "0.2, 0.215, 0.225, 1", 0.65, "metallic = 0.45")
LEAFPAINT = paint("Leaf_grey", "0.56, 0.59, 0.6, 1", 0.6)
RUBBER = s.sub_res("StandardMaterial3D", "Rubber", "albedo_color = Color(0.05, 0.056, 0.06, 1)\nroughness = 0.85")
STEEL = s.sub_res("StandardMaterial3D", "Stainless", f"""
albedo_color = Color(0.66, 0.68, 0.68, 1)
metallic = 0.85
roughness = 0.34
normal_enabled = true
normal_scale = 0.15
normal_texture = {normal}
uv1_triplanar = true
uv1_scale = Vector3(2, 2, 2)""")
FLOOR = s.sub_res("StandardMaterial3D", "Floor_rubber", f"""
albedo_color = Color(1, 1, 1, 1)
albedo_texture = {fl_diff}
roughness_texture = {fl_rough}
normal_enabled = true
normal_scale = 0.6
normal_texture = {fl_nor}
uv1_triplanar = true
uv1_scale = Vector3(1.4, 1.4, 1.4)""")
DIAMOND = s.sub_res("StandardMaterial3D", "Diamond_plate", f"""
albedo_color = Color(0.8, 0.82, 0.82, 1)
albedo_texture = {dp_diff}
metallic = 0.8
roughness_texture = {dp_rough}
normal_enabled = true
normal_texture = {dp_nor}
uv1_triplanar = true
uv1_scale = Vector3(1.6, 1.6, 1.6)""")
BIRCH = s.sub_res("StandardMaterial3D", "Birch", f"""
albedo_color = Color(0.95, 0.9, 0.82, 1)
albedo_texture = {birch_tex}
roughness = 0.62
uv1_triplanar = true
uv1_scale = Vector3(0.9, 0.9, 0.9)""")
GLASS = s.sub_res("StandardMaterial3D", "Laminated_glass", """
transparency = 1
cull_mode = 2
albedo_color = Color(0.06, 0.07, 0.07, 0.07)
shading_mode = 0""")
GO = s.sub_res("StandardMaterial3D", "Go_green", "albedo_color = Color(0.1, 0.5, 0.25, 1)\nroughness = 0.3\nemission_enabled = true\nemission = Color(0.1, 0.8, 0.35, 1)\nemission_energy_multiplier = 0.6")
ESTOP = s.sub_res("StandardMaterial3D", "Estop_red", "albedo_color = Color(0.72, 0.05, 0.035, 1)\nroughness = 0.35")
PANELM = s.sub_res("StandardMaterial3D", "Panel_face", f"albedo_texture = {panel_tex}\nroughness = 0.45\nmetallic = 0.5\ntexture_filter = 5")
PLATEM = s.sub_res("StandardMaterial3D", "Capacity_plate", f"albedo_texture = {plate_tex}\nroughness = 0.4\nmetallic = 0.6\ntexture_filter = 5")
HAZ = s.sub_res("StandardMaterial3D", "Hazard", f"albedo_texture = {hazard_tex}\nroughness = 0.7\ntexture_filter = 5\nuv1_triplanar = true\nuv1_scale = Vector3(4, 4, 4)")
MARKER = s.sub_res("StandardMaterial3D", "Marker_red", "albedo_color = Color(0.5, 0.04, 0.03, 1)\nroughness = 0.2\nemission_enabled = true\nemission = Color(1, 0.08, 0.04, 1)\nemission_energy_multiplier = 1.5")
LAMP_MOVING = s.sub_res("StandardMaterial3D", "Lamp_moving", """
resource_local_to_scene = true
albedo_color = Color(0.55, 0.32, 0.05, 1)
roughness = 0.25
emission_enabled = true
emission = Color(1, 0.55, 0.08, 1)
emission_energy_multiplier = 0.0""")
LAMP_DOORS = s.sub_res("StandardMaterial3D", "Lamp_doors", """
resource_local_to_scene = true
albedo_color = Color(0.85, 0.85, 0.8, 1)
roughness = 0.25
emission_enabled = true
emission = Color(1, 0.95, 0.85, 1)
emission_energy_multiplier = 2.2""")

# ---------------------------------------------------------------- dimensions
X_IN, X_OUT = 1.095, 1.185      # side wall inner / outer face
Z_END = 1.841                   # outer face of end walls (pockets)
Z_POCKET_IN = 1.737
Y_SILL, Y_HEAD = 0.60, 2.11     # window opening (frame)
Z_WIN = 1.355                   # glazing runs |z| < Z_WIN
Y_CEIL, Y_ROOF = 2.41, 2.55
RAIL_HEAD = -0.40               # rail top in car frame (wheel contact), rails at x = +/-0.88
WHEEL_R = 0.105

s.node("RailCar", "AnimatableBody3D", None, script=script, sync_to_physics=True, metadata__footstep='"metal"')

# ---------------------------------------------------------------- collision (unchanged interface)
s.node("Floor", "CollisionShape3D", ".", position=(0, -0.08, 0), shape=s.shape_box((2.36, 0.16, 3.61)))
s.node("Ceiling", "CollisionShape3D", ".", position=(0, 2.49, 0), shape=s.shape_box((2.36, 0.16, 3.63)))
for i, sx in enumerate((-1, 1)):
    s.node(f"WindowWall{i}", "CollisionShape3D", ".", position=(sx * 1.14, 1.2, 0), shape=s.shape_box((0.09, 2.4, 3.6)))
for e, tag in ((1, "A"), (-1, "B")):
    for i, sx in enumerate((-1, 1)):
        s.node(f"Pocket{tag}{i}", "CollisionShape3D", ".", position=(sx * 0.86, 1.07, e * 1.789), shape=s.shape_box((0.58, 2.14, 0.104)))
s.node("Bench", "CollisionShape3D", ".", position=(-0.86, 0.253, 0), shape=s.shape_box((0.46, 0.506, 1.7)))

# ---------------------------------------------------------------- shell (one CSG combiner)
s.node("Shell", "CSGCombiner3D", ".")
c = CSG(s, "Shell")

# floor deck with a cut-out for the floor glazing
c.box(CHASSIS, (-X_OUT, -0.16, -Z_END), (X_OUT, -0.05, Z_END))
c.box(CHASSIS, (-0.335, -0.3, -1.59), (0.335, 0.1, 1.59), sub=True)
# rubber floor either side of the glazing, diamond plate thresholds at the doors
for sx in (-1, 1):
    lo, hi = sorted((sx * 0.36, sx * X_IN))
    c.box(FLOOR, (lo, -0.05, -1.59), (hi, 0.0, 1.59))
for e in (-1, 1):
    lo, hi = sorted((e * 1.59, e * Z_END))
    c.box(DIAMOND, (-X_IN, -0.05, lo), (X_IN, 0.0, hi))
# glazing frame: stainless angles proud by 4 mm, bearers under the glass
for sx in (-1, 1):
    lo, hi = sorted((sx * 0.335, sx * 0.362))
    c.box(STEEL, (lo, -0.07, -1.59), (hi, 0.004, 1.59))
for z in (-1.575, 1.575):
    c.box(STEEL, (-0.362, -0.07, z - 0.015), (0.362, 0.004, z + 0.015))
for z in (-0.53, 0.53):
    c.box(STEEL, (-0.335, -0.13, z - 0.02), (0.335, -0.035, z + 0.02))

# anti-slip frit strips on the walk-on glass
for k in range(-7, 8):
    z = k * 0.2
    if abs(abs(z) - 0.53) > 0.05:
        c.box(RUBBER, (-0.335, -0.0062, z - 0.012), (0.335, -0.0045, z + 0.012))

# underframe: sole bars, end beams, sills
for sx in (-1, 1):
    lo, hi = sorted((sx * 0.42, sx * 0.58))
    c.box(CHASSIS, (lo, -0.31, -1.75), (hi, -0.16, 1.75))
for e in (-1, 1):
    lo, hi = sorted((e * 1.68, e * Z_END))
    c.box(CHASSIS, (-1.05, -0.26, lo), (1.05, -0.16, hi))
# bogies: wheels sit on the rail head at y = RAIL_HEAD, centred on x = +/-0.88, z = +/-0.98
for sx in (-1, 1):
    for bz in (-0.98, 0.98):
        x = sx * 0.88
        for pz in (-0.18, 0.18):
            c.cyl(CHASSIS, (x, RAIL_HEAD + WHEEL_R, bz + pz), WHEEL_R, 0.06, axis="x", sides=16)
            c.boxc(CHASSIS, (x + sx * 0.1, RAIL_HEAD + WHEEL_R, bz + pz), (0.05, 0.085, 0.1))  # axle box
            c.cyl(STEEL, (x, RAIL_HEAD + WHEEL_R, bz + pz), 0.025, 0.2, axis="x", sides=8)
        for px in (-0.075, 0.075):
            c.boxc(CHASSIS, (x + px, RAIL_HEAD + WHEEL_R + 0.01, bz), (0.022, 0.13, 0.6))
        c.boxc(CHASSIS, (x, -0.19, bz), (0.24, 0.06, 0.22))   # bolster
        c.cyl(STEEL, (x - 0.06, -0.24, bz), 0.035, 0.07, sides=10)  # springs
        c.cyl(STEEL, (x + 0.06, -0.24, bz), 0.035, 0.07, sides=10)

# side walls
for sx in (-1, 1):
    def X(a, b):
        return tuple(sorted((sx * a, sx * b)))
    xi, xo = X(X_IN, X_OUT)
    c.box(ENAMEL, (xi, -0.05, -Z_END), (xo, Y_SILL, Z_END))                       # lower wall
    c.box(ENAMEL, (xi, Y_HEAD, -Z_END), (xo, Y_CEIL, Z_END))                      # head
    for e in (-1, 1):
        lo, hi = sorted((e * Z_WIN, e * Z_END))
        c.box(ENAMEL, (xi, Y_SILL, lo), (xo, Y_HEAD, hi))                          # end piers
    c.box(ENAMEL, (xi, Y_SILL, -0.045), (xo, Y_HEAD, 0.045))                       # mullion
    # rubber glazing gaskets round both lights (inside and outside faces)
    gi, go = X(X_IN - 0.012, X_OUT + 0.006)
    c.box(RUBBER, (gi, Y_SILL, -Z_WIN), (go, Y_SILL + 0.035, Z_WIN))
    c.box(RUBBER, (gi, Y_HEAD - 0.035, -Z_WIN), (go, Y_HEAD, Z_WIN))
    for z0 in (-Z_WIN, 0.045, -0.045 - 0.03, Z_WIN - 0.03):
        c.box(RUBBER, (gi, Y_SILL, z0), (go, Y_HEAD, z0 + 0.03))
    # exterior: red lower body and valance, stainless belt rail, rub rail, roof gutter
    ro, rs = X(X_OUT, X_OUT + 0.008)
    c.box(SIGNAL, (ro, -0.26, -Z_END - 0.004), (rs, Y_SILL - 0.03, Z_END + 0.004))
    bo, bs = X(X_OUT, X_OUT + 0.02)
    c.box(STEEL, (bo, Y_SILL - 0.03, -Z_END), (bs, Y_SILL + 0.005, Z_END))
    ko, ks = X(X_OUT + 0.008, X_OUT + 0.03)
    c.box(RUBBER, (ko, 0.24, -1.78), (ks, 0.30, 1.78))
    go_, gs = X(X_OUT, X_OUT + 0.025)
    c.box(STEEL, (go_, Y_ROOF - 0.04, -Z_END - 0.01), (gs, Y_ROOF + 0.015, Z_END + 0.01))
    c.box(ENAMEL, (go_, Y_HEAD + 0.03, -1.4), (gs, Y_HEAD + 0.05, 1.4))          # drip rail
    sl, sh_ = X(X_OUT, X_OUT + 0.011)
    for z in (-0.9, 0.9):
        c.box(CHASSIS, (sl, -0.25, z - 0.004), (sh_, Y_SILL - 0.035, z + 0.004))
    for z in (-Z_WIN - 0.03, Z_WIN + 0.03):
        c.box(CHASSIS, (sl, Y_HEAD + 0.06, z - 0.004), (sh_, Y_ROOF - 0.04, z + 0.004))
    # interior handrail on standoffs
    c.cyl(STEEL, (sx * 1.03, 0.95, 0), 0.019, 2.6, axis="z", sides=12)
    for z in (-1.2, 0, 1.2):
        c.cyl(STEEL, (sx * 1.065, 0.95, z), 0.011, 0.07, axis="x", sides=8)
    # ceiling grab rail
    c.cyl(STEEL, (sx * 0.62, 2.12, 0), 0.016, 2.5, axis="z", sides=12)
    for z in (-1.1, 0, 1.1):
        c.cyl(STEEL, (sx * 0.62, 2.265, z), 0.009, 0.29, sides=8)
    # vertical poles by the doors
    for e in (-1, 1):
        c.cyl(STEEL, (sx * 0.98, 1.205, e * 1.25), 0.019, 2.41, sides=12)
        c.cyl(STEEL, (sx * 0.98, 0.01, e * 1.25), 0.035, 0.02, sides=12)
        c.cyl(STEEL, (sx * 0.98, Y_CEIL - 0.01, e * 1.25), 0.035, 0.02, sides=12)

# ends: wall panels either side of the doorway (the door pockets), header, seals, buffer beam
for e in (-1, 1):
    zi, zo = sorted((e * Z_POCKET_IN, e * Z_END))
    for sx in (-1, 1):
        lo, hi = sorted((sx * 0.57, sx * X_OUT))
        c.box(ENAMEL, (lo, -0.05, zi), (hi, 2.14, zo))
        jl, jh = sorted((sx * 0.565, sx * 0.592))
        sl, sh = sorted((e * 1.729, e * Z_END + 0.006))
        c.box(RUBBER, (jl, 0.0, sl), (jh, 2.14, sh))                             # jamb seal
    hl, hh = sorted((e * 1.679, e * Z_END))
    c.box(ENAMEL, (-X_OUT, 2.14, hl), (X_OUT, Y_CEIL, hh))                       # header
    rl, rh = sorted((e * 1.729, e * 1.745))
    c.box(RUBBER, (-0.6, 2.125, rl), (0.6, 2.145, rh))                            # head seal
    bl, bh = sorted((e * 1.70, e * (Z_END + 0.004)))
    c.box(CHASSIS, (-1.1, -0.27, bl), (1.1, -0.12, bh))                          # buffer beam
    for bx in (-0.75, 0.75):
        ql, qh = sorted((e * Z_END, e * (Z_END + 0.02)))
        c.box(RUBBER, (bx - 0.09, -0.25, ql), (bx + 0.09, -0.14, qh))            # buffers

# exterior end dressing: door surround, corner angles, marker lamps
for e in (-1, 1):
    zl, zh = sorted((e * Z_END, e * (Z_END + 0.014)))
    for sx in (-1, 1):
        lo, hi = sorted((sx * 0.592, sx * 0.68))
        c.box(CHASSIS, (lo, -0.05, zl), (hi, 2.24, zh))
        cl, ch = sorted((sx * 1.16, sx * 1.205))
        kl, kh = sorted((e * 1.80, e * (Z_END + 0.02)))
        c.box(CHASSIS, (cl, -0.26, kl), (ch, Y_ROOF + 0.01, kh))
        c.cyl(MARKER, (sx * 0.93, 2.3, e * (Z_END + 0.02)), 0.035, 0.03, axis="z", sides=14)
        c.cyl(CHASSIS, (sx * 0.93, 2.3, e * (Z_END + 0.008)), 0.05, 0.016, axis="z", sides=14)
    c.box(CHASSIS, (-0.68, 2.16, zl), (0.68, 2.24, zh))
for sx in (-1, 1):
    c.cyl(ENAMEL, (sx * 1.15, Y_ROOF - 0.005, 0), 0.05, 2 * Z_END, axis="z", sides=12)

# roof: slab, equipment pod with louvres, conduit, beacon base, antenna
c.box(ENAMEL, (-X_OUT, Y_CEIL, -Z_END), (X_OUT, Y_ROOF, Z_END))
c.box(ENAMEL, (-0.55, Y_ROOF, -0.95), (0.55, Y_ROOF + 0.24, 0.75))
c.box(CHASSIS, (-0.57, Y_ROOF, -0.97), (0.57, Y_ROOF + 0.03, 0.77))
for sx in (-1, 1):
    for k in range(5):
        y = Y_ROOF + 0.06 + k * 0.034
        lo, hi = sorted((sx * 0.55, sx * 0.565))
        c.box(CHASSIS, (lo, y, -0.6), (hi, y + 0.016, 0.4))
c.box(CHASSIS, (-0.3, Y_ROOF + 0.24, -0.7), (0.3, Y_ROOF + 0.26, 0.5))           # fan grille plate
c.cyl(RUBBER, (0, Y_ROOF + 0.265, -0.1), 0.22, 0.012, sides=20)
c.cyl(CHASSIS, (0.8, Y_ROOF + 0.03, 0.15), 0.028, 3.2, axis="z", sides=8)        # conduit
c.cyl(CHASSIS, (0.8, Y_ROOF + 0.02, -1.45), 0.07, 0.04, sides=12)                # beacon base
c.cyl(RUBBER, (-0.8, Y_ROOF + 0.31, 1.45), 0.006, 0.6, sides=6)                  # antenna
c.cyl(CHASSIS, (-0.8, Y_ROOF + 0.02, 1.45), 0.03, 0.04, sides=8)

# ceiling luminaire housing
c.box(STEEL, (-0.135, Y_CEIL - 0.05, -1.32), (0.135, Y_CEIL, 1.32))

# bench (birch slats on a white steel plinth) on the -X side
c.box(ENAMEL, (-1.08, 0.0, -0.78), (-0.72, 0.40, 0.78))
c.box(CHASSIS, (-1.06, 0.0, -0.76), (-0.70, 0.06, 0.76))                         # kick recess
for k in range(4):
    x0 = -1.085 + k * 0.11
    c.box(BIRCH, (x0, 0.405, -0.85), (x0 + 0.098, 0.45, 0.85))
c.box(STEEL, (-1.09, 0.40, -0.85), (-0.64, 0.408, -0.83))
c.box(STEEL, (-1.09, 0.40, 0.83), (-0.64, 0.408, 0.85))
for y0 in (0.62, 0.75):
    c.box(BIRCH, (-1.072, y0, -0.85), (-1.045, y0 + 0.1, 0.85))
for z in (-0.6, 0.6):
    c.box(ENAMEL, (-1.095, 0.45, z - 0.015), (-1.072, 0.86, z + 0.015))

# ---------------------------------------------------------------- glass
for i, sx in enumerate((-1, 1)):
    s.node(f"SideGlass{i}", "MeshInstance3D", ".", position=(sx * 1.14, (Y_SILL + Y_HEAD) / 2, 0),
           mesh=s.mesh_box((0.014, Y_HEAD - Y_SILL - 0.02, 2 * Z_WIN)), material_override=GLASS, cast_shadow=0)
s.node("FloorGlazing", "MeshInstance3D", ".", position=(0, -0.022, 0), mesh=s.mesh_box((0.67, 0.032, 3.18)),
       material_override=GLASS, cast_shadow=0)

# ---------------------------------------------------------------- door leaves (move in X; keep names)
for e, tag in ((1, "A"), (-1, "B")):
    for side, sx in (("Left", -1), ("Right", 1)):
        name = f"{tag}{side}"
        s.node(name, "CollisionShape3D", ".", position=(sx * 0.29, 1.065, e * 1.691), shape=s.shape_box((0.578, 2.13, 0.075)))
        s.node("Leaf", "CSGCombiner3D", name)
        lc = CSG(s, f"{name}/Leaf")
        lc.boxc(LEAFPAINT, (0, 0, 0), (0.578, 2.13, 0.075))
        lc.boxc(STEEL, (0, -0.86, 0), (0.56, 0.36, 0.083))                          # kick plate
        lc.boxc(RUBBER, (-sx * 0.282, 0, 0), (0.022, 2.13, 0.095))                  # meeting-edge seal
        lc.boxc(STEEL, (0, 1.05, 0), (0.578, 0.02, 0.08))                           # top guide

# ---------------------------------------------------------------- control panels (B end and A end, +X wall)
for cname, z in (("Control", -1.52), ("ControlA", 1.52)):
    s.node(cname, "Area3D", ".", position=(X_IN, 1.2, z), rotation_degrees=(0, -90, 0),
           collision_layer=1, collision_mask=0, monitoring=False)
    s.node("Hit", "CollisionShape3D", cname, position=(0, 0, 0.038), shape=s.shape_box((0.204, 0.32, 0.1)))
    s.node("Box", "CSGCombiner3D", cname)
    pc = CSG(s, f"{cname}/Box")
    pc.boxc(CHASSIS, (0, 0, 0.012), (0.2, 0.32, 0.024))
    pc.cyl(RUBBER, (0, -0.004, 0.03), 0.033, 0.012, axis="z", sides=20)
    pc.cyl(GO, (0, -0.004, 0.044), 0.026, 0.022, axis="z", sides=20)
    pc.cyl(STEEL, (0, -0.088, 0.032), 0.012, 0.016, axis="z", sides=12)
    pc.cyl(ESTOP, (0, -0.088, 0.05), 0.022, 0.022, axis="z", sides=20)
    s.node("Face", "MeshInstance3D", cname, position=(0, 0, 0.0245), mesh=s.quad(0.18, 0.3),
           material_override=PANELM, cast_shadow=0)
    for lname, lx, mat in (("DoorsLamp", -0.04, LAMP_DOORS), ("MovingLamp", 0.04, LAMP_MOVING)):
        s.node(lname, "MeshInstance3D", cname, position=(lx, 0.065, 0.03), rotation_degrees=(90, 0, 0),
               mesh=s.cyl(0.009, 0.012, 12), material_override=mat, cast_shadow=0)

# capacity plate over the B door (inside), hazard strips on the floor at both doorways
s.node("CapacityPlate", "MeshInstance3D", ".", position=(0, 2.28, -1.6775), mesh=s.quad(0.3, 0.1),
       material_override=PLATEM, cast_shadow=0)
for e, tag in ((1, "A"), (-1, "B")):
    s.node(f"Threshold{tag}", "MeshInstance3D", ".", position=(0, 0.002, e * 1.785),
           rotation_degrees=(-90, 0, 0), mesh=s.quad(1.14, 0.1), material_override=HAZ, cast_shadow=0)
    s.node(f"BufferStripe{tag}", "MeshInstance3D", ".", position=(0, -0.195, e * (Z_END + 0.0055)),
           rotation_degrees=(0, 0 if e > 0 else 180, 0), mesh=s.quad(1.3, 0.14), material_override=HAZ, cast_shadow=0)

# roof beacon (lit while moving; shares the panel lamp material)
s.node("Beacon", "MeshInstance3D", ".", position=(0.8, Y_ROOF + 0.08, -1.45), mesh=s.cyl(0.05, 0.08, 16),
       material_override=LAMP_MOVING, cast_shadow=0)

# fire extinguisher on the A-end pier, -X side
s.node("Extinguisher", None, ".", instance=extinguisher, position=(-0.93, 0.02, 1.5), rotation_degrees=(0, 90, 0))

# ---------------------------------------------------------------- light
s.node("CabinLight", "Node3D", ".", position=(0, Y_CEIL - 0.05, 0), script=fixture, kind='"panel"',
       color="Color(0.97, 0.98, 1, 1)", energy=0.8, source_glow=0.45, shadows=False,
       panel_size="Vector2(0.2, 2.5)", light_range=4.0)

# ---------------------------------------------------------------- sound
s.node("Hum", "AudioStreamPlayer3D", ".", position=(0, 2.7, 0), stream=snd_hum, volume_db=-16.0, unit_size=3.0, max_distance=45.0)
s.node("Wheels", "AudioStreamPlayer3D", ".", position=(0, -0.3, 0), stream=snd_wheels, volume_db=-40.0, unit_size=3.0, max_distance=45.0)
s.node("StartSound", "AudioStreamPlayer3D", ".", position=(0, 2.6, 0), stream=snd_start, volume_db=-8.0, unit_size=3.0, max_distance=30.0)
s.node("Clunk", "AudioStreamPlayer3D", ".", position=(0, -0.2, -1.6), stream=snd_stop, volume_db=-2.0, unit_size=3.0, max_distance=30.0)

open(OUT, "w").write(s.text())
print("wrote", OUT, len(s.nodes), "nodes")
