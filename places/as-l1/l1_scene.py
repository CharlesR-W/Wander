#!/usr/bin/env python3
"""Writes the Arctic Station L-1 wing scene, its dev place and its l1_ materials.

Authoring convenience only: the output .tscn files are plain, hand-editable kit scenes.
If you edit places/arctic-station/wings/l1.tscn by hand, stop using this script (or port the
edit here first), because running it overwrites the wing.

    python3 places/as-l1/l1_scene.py

Frame: wing origin = master (0, -6, 0), translation only. L-1 floor is y = 0 here.
Every number marked "plan" comes from docs/arctic-prep/MASTER_PLAN.md (§2.6, §3, §4.1, §4.3).
"""
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WING = os.path.join(ROOT, "places/arctic-station/wings/l1.tscn")
DEV = os.path.join(ROOT, "places/as-l1/place.tscn")
MATDIR = os.path.join(ROOT, "places/arctic-station/materials")


def f(x):
    s = "%.4f" % x
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def V(x, y, z):
    return "Vector3(%s, %s, %s)" % (f(x), f(y), f(z))


def C(r, g, b, a=1.0):
    return "Color(%s, %s, %s, %s)" % (f(r), f(g), f(b), f(a))


# ----------------------------------------------------------------------------------- materials

def tex(lib, name):
    return "res://assets/library/textures/%s/%s" % (lib, name)


def write_mat(fname, comment, props, textures=None):
    textures = textures or {}
    lines = ["[gd_resource type=\"StandardMaterial3D\" load_steps=%d format=3]" % (len(textures) + 1), ""]
    for k, p in textures.items():
        lines.append('[ext_resource type="Texture2D" path="%s" id="%s"]' % (p, k))
    if textures:
        lines.append("")
    lines.append("; " + comment)
    lines.append("[resource]")
    for k, v in props:
        lines.append("%s = %s" % (k, v))
    path = os.path.join(MATDIR, fname)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    os.replace(tmp, path)


def tri(scale, sharp=4.0):
    return [("texture_filter", "5"), ("uv1_triplanar", "true"), ("uv1_world_triplanar", "true"),
            ("uv1_triplanar_sharpness", f(sharp)), ("uv1_scale", V(scale, scale, scale))]


def pbr(albedo=True, normal=True, rough=True, nscale=None):
    out = []
    if albedo: out.append(("albedo_texture", 'ExtResource("albedo")'))
    if normal:
        out += [("normal_enabled", "true"), ("normal_texture", 'ExtResource("normal")')]
        if nscale is not None: out.append(("normal_scale", f(nscale)))
    if rough: out += [("roughness_texture", 'ExtResource("roughness")'), ("roughness_texture_channel", "0")]
    return out


def materials():
    pp = {"albedo": tex("PaintedPlaster017", "PaintedPlaster017_2K-JPG_Color.jpg"),
          "normal": tex("PaintedPlaster017", "PaintedPlaster017_2K-JPG_NormalGL.jpg"),
          "roughness": tex("PaintedPlaster017", "PaintedPlaster017_2K-JPG_Roughness.jpg")}
    for name, col, note in [
        ("l1_paint_sage.tres", (0.72, 0.8, 0.7), "bedroom walls: matt emulsion, muted grey-green"),
        ("l1_paint_clay.tres", (1.0, 0.8, 0.66), "lounge walls: matt emulsion, warm clay"),
        ("l1_paint_well.tres", (1.06, 1.06, 1.05), "light-well reveal: white plaster that catches the daylight"),
    ]:
        write_mat(name, "L-1 %s. ambientCG PaintedPlaster017 (CC0), world triplanar, 2 m tile." % note,
                  tri(0.5) + [("albedo_color", C(*col)), ("metallic_specular", "0.2")] + pbr(nscale=0.3), pp)
    write_mat("l1_oak.tres", "L-1 oak floorboards (bedroom, lounge). ambientCG Wood090A (CC0), world triplanar.",
              tri(0.714285714) + [("albedo_color", C(0.9, 0.86, 0.82))] + pbr(),
              {"albedo": tex("Wood090A", "Wood090A_2K-JPG_Color.jpg"),
               "normal": tex("Wood090A", "Wood090A_2K-JPG_NormalGL.jpg"),
               "roughness": tex("Wood090A", "Wood090A_2K-JPG_Roughness.jpg")})
    write_mat("l1_tile_wall.tres", "L-1 bathroom wall tiles: ambientCG Tiles011 (CC0), 0.2 x 0.1 m brick-bond tiles.",
              tri(1.25, 8.0) + [("albedo_color", C(0.96, 0.97, 0.97))] + pbr(nscale=0.8),
              {"albedo": tex("Tiles011", "Tiles011_2K-JPG_Color.jpg"),
               "normal": tex("Tiles011", "Tiles011_2K-JPG_NormalGL.jpg"),
               "roughness": tex("Tiles011", "Tiles011_2K-JPG_Roughness.jpg")})
    write_mat("l1_tile_floor.tres", "L-1 bathroom floor: ambientCG Tiles002 (CC0) as 0.1 m slate-grey mosaic.",
              tri(2.5, 8.0) + [("albedo_color", C(0.42, 0.44, 0.46))] + pbr(),
              {"albedo": tex("Tiles002", "Tiles002_2K-JPG_Color.jpg"),
               "normal": tex("Tiles002", "Tiles002_2K-JPG_NormalGL.jpg"),
               "roughness": tex("Tiles002", "Tiles002_2K-JPG_Roughness.jpg")})
    write_mat("l1_lino.tres", "L-1 station floor: plain blue-grey sheet linoleum (flat colour; linoleum_brown's "
              "normal and roughness from Poly Haven, CC0).",
              tri(0.5) + [("albedo_color", C(0.33, 0.37, 0.4))] + pbr(albedo=False, nscale=0.25),
              {"normal": "res://assets/library/textures/linoleum_brown/linoleum_brown_nor_gl_2k.jpg",
               "roughness": "res://assets/library/textures/linoleum_brown/linoleum_brown_rough_2k.jpg"})
    write_mat("l1_concrete.tres", "L-1 cast concrete (stair shaft, L-2 stair). ambientCG Concrete048 (CC0), neutral grey.",
              tri(0.42) + [("albedo_color", C(0.92, 0.92, 0.94))] + pbr(nscale=0.7),
              {"albedo": tex("Concrete048", "Concrete048_2K-JPG_Color.jpg"),
               "normal": tex("Concrete048", "Concrete048_2K-JPG_NormalGL.jpg"),
               "roughness": tex("Concrete048", "Concrete048_2K-JPG_Roughness.jpg")})
    write_mat("l1_panel.tres", "L-1 white painted wall panels, 1.2 m wide with a shadow-gap joint (the far room's "
              "generated texture, fr_textures.py), WORLD triplanar so joints stay put wherever the wing sits.",
              tri(0.83333, 8.0) + [("albedo_color", C(0.86, 0.86, 0.85)), ("metallic_specular", "0.25")] + pbr(nscale=0.5),
              {"albedo": "res://places/arctic-station/materials/fr_panel_albedo.png",
               "normal": "res://places/arctic-station/materials/fr_panel_normal.png",
               "roughness": "res://places/arctic-station/materials/fr_panel_rough.png"})
    fab = {"albedo": tex("Fabric034", "Fabric034_1K-JPG_Color.jpg"),
           "normal": tex("Fabric034", "Fabric034_1K-JPG_NormalGL.jpg"),
           "roughness": tex("Fabric034", "Fabric034_1K-JPG_Roughness.jpg")}
    for name, col, sc, note in [
        ("l1_felt.tres", (0.74, 0.76, 0.79), 1.6, "grey acoustic felt panels"),
        ("l1_duvet.tres", (0.86, 0.44, 0.3), 2.5, "rust cotton duvet cover (the bedroom's one colour)"),
        ("l1_linen.tres", (1.45, 1.44, 1.4), 2.5, "white cotton sheets and pillowcases"),
        ("l1_curtain.tres", (1.3, 1.25, 1.12), 1.2, "unbleached linen curtains"),
        ("l1_towel.tres", (0.5, 0.82, 0.8), 3.0, "teal cotton towel"),
        ("l1_sack.tres", (1.25, 1.12, 0.88), 1.5, "jute-coloured food sacks"),
    ]:
        write_mat(name, "L-1 %s. ambientCG Fabric034 (CC0), tinted, world triplanar." % note,
                  tri(sc) + [("albedo_color", C(*col))] + pbr(nscale=0.6), fab)
    write_mat("l1_rug_navy.tres", "L-1 bedroom rug: ambientCG Carpet012 (CC0).", tri(0.8) + pbr(),
              {"albedo": tex("Carpet012", "Carpet012_2K-JPG_Color.jpg"),
               "normal": tex("Carpet012", "Carpet012_2K-JPG_NormalGL.jpg"),
               "roughness": tex("Carpet012", "Carpet012_2K-JPG_Roughness.jpg")})
    write_mat("l1_rug_oat.tres", "L-1 lounge rug: ambientCG Carpet014 (CC0), oatmeal wool.",
              tri(1.8) + [("albedo_color", C(0.8, 0.75, 0.66))] + pbr(),
              {"albedo": tex("Carpet014", "Carpet014_1K-JPG_Color.jpg"),
               "normal": tex("Carpet014", "Carpet014_1K-JPG_NormalGL.jpg"),
               "roughness": tex("Carpet014", "Carpet014_1K-JPG_Roughness.jpg")})
    flat = [
        ("l1_trim.tres", (0.86, 0.85, 0.81), 0.45, 0.0, "white satin paint on timber (skirtings, architraves, window casings)"),
        ("l1_door.tres", (0.84, 0.83, 0.79), 0.42, 0.0, "painted door leaves (flat colour: doors move, so no world texture)"),
        ("l1_ceiling.tres", (0.8, 0.8, 0.78), 0.92, 0.0, "flat white painted ceilings"),
        ("l1_ceramic.tres", (0.9, 0.9, 0.88), 0.12, 0.0, "glazed sanitary ceramic"),
        ("l1_chrome.tres", (0.8, 0.81, 0.82), 0.18, 0.85, "chrome taps, rails and handles"),
        ("l1_mirror.tres", (0.40, 0.44, 0.46), 0.15, 0.0, "mirror: a soft blue-grey pane (the probe reflects little; light highlights off)"),
        ("l1_enamel.tres", (0.88, 0.88, 0.86), 0.35, 0.0, "white enamelled appliance steel (freezer)"),
        ("l1_dark.tres", (0.05, 0.05, 0.055), 0.6, 0.0, "black rubber and plastic (handles, feet, seals)"),
        ("l1_frame.tres", (0.12, 0.12, 0.12), 0.5, 0.0, "thin black picture frame"),
        ("l1_water.tres", (0.75, 0.82, 0.85), 0.05, 0.0, "drinking glass"),
    ]
    for name, col, rough, metal, note in flat:
        extra = [("specular_mode", "2")] if name == "l1_mirror.tres" else []   # no light highlights: reflections only
        write_mat(name, "L-1 " + note + ".", [("albedo_color", C(*col)), ("roughness", f(rough)), ("metallic", f(metal))] + extra)
    write_mat("l1_rubber.tres", "L-1 gym floor: ambientCG Rubber001 (CC0) lifted to a mid charcoal, low specular.",
              tri(1.33333333) + [("albedo_color", C(1.7, 1.75, 1.72)), ("metallic_specular", "0.2")] + pbr(nscale=0.5),
              {"albedo": tex("Rubber001", "Rubber001_1K-JPG_Color.jpg"),
               "normal": tex("Rubber001", "Rubber001_1K-JPG_NormalGL.jpg"),
               "roughness": tex("Rubber001", "Rubber001_1K-JPG_Roughness.jpg")})
    # lantern glass: the shared clear-glass shader, a little milky so the sky reads as light from below;
    # l1_skylight.gd scales its tint with the weather (dark at night)
    glass = open(os.path.join(ROOT, "assets/shared/materials/glass_clear.tres")).read()
    glass = glass.replace('id="glass_clear_shader"', 'id="l1_lantern_glass_shader"').replace(
        'SubResource("glass_clear_shader")', 'SubResource("l1_lantern_glass_shader")')
    glass = re.sub(r"\[resource\][\s\S]*$", "", glass)
    glass += ('[resource]\nshader = SubResource("l1_lantern_glass_shader")\n'
              'shader_parameter/tint = Color(0.64, 0.67, 0.71, 1)\nshader_parameter/base_alpha = 0.3\n'
              'shader_parameter/edge_alpha = 0.5\n'
              # written out so l1_skylight.gd can read and dim them (unset parameters read back as null)
              'shader_parameter/sky_reflect = Color(0.8, 0.83, 0.87, 1)\n'
              'shader_parameter/ground_reflect = Color(0.5, 0.53, 0.57, 1)\n'
              'shader_parameter/edge_tint = Color(0.7, 0.76, 0.78, 1)\n')
    with open(os.path.join(MATDIR, "l1_lantern_glass.tres"), "w") as fh:
        fh.write(glass)
    write_mat("l1_mullion.tres", "L-1 lightbox glazing bars: unshaded mid grey, read as silhouettes against the pale"
              " diffuser (lit, they caught a bright streak from the panel's fill light).",
              [("shading_mode", "0"), ("albedo_color", C(0.4, 0.41, 0.43))])
    write_mat("l1_oak_furn.tres", "L-1 furniture timber: the shared furniture_oak (honeyed oak_veneer_01, CC0) as a"
              " world-triplanar material for CSG furniture (bed, wardrobe, coffee table, shelves), so built pieces match"
              " the shared reading table and chairs.",
              tri(1.4, 4.0) + [("albedo_color", C(1.0, 0.95, 0.88)), ("roughness", "0.45"), ("clearcoat_enabled", "false"),
                               ("clearcoat", "0.15"), ("clearcoat_roughness", "0.5")] + pbr(rough=False, nscale=0.22),
              {"albedo": "res://assets/shared/materials/furniture_oak_diff.jpg",
               "normal": "res://assets/shared/materials/furniture_oak_nor.jpg"})
    steel = open(os.path.join(ROOT, "assets/shared/materials/white_steel.tres")).read()
    steel = steel.replace("albedo_color = Color(0.86, 0.87, 0.86, 1)", "albedo_color = Color(0.93, 0.93, 0.91, 1)")
    steel = steel.replace("roughness = 0.8", "roughness = 0.9").replace("normal_scale = 0.25", "normal_scale = 0.1")
    steel = steel.replace("[resource]", "; L-1 copy of white_steel: lighter and less sparkly (the shared one read grey in the storm).\n[resource]", 1)
    with open(os.path.join(MATDIR, "l1_steel.tres"), "w") as fh:
        fh.write(steel)
    write_mat("l1_diffuser.tres", "L-1 lightbox diffuser: an unshaded pale grey sheet just in front of the kit panel, so the"
              " pane reads as a grey-white panel while the unshadowed light behind it still lights the room.",
              [("shading_mode", "0"), ("albedo_color", C(0.6, 0.63, 0.67))])
    for fname, sc, off in (("l1_window_storm.tres", (0.85, 1.0), (0.075, 0.0)),
                           ("l1_window_storm_wide.tres", (1.0, 0.833), (0.0, 0.167))):
        write_mat(fname, "L-1 lightbox pane: unshaded storm view (art/l1_window_storm.png: whiteout, frost at the edges,"
                  " a drift along the bottom), cropped to the opening. Dimmed at night by l1_skylight.gd `panes`.",
                  [("shading_mode", "0"), ("albedo_color", C(0.74, 0.77, 0.81)),
                   ("albedo_texture", 'ExtResource("albedo")'), ("uv1_scale", V(sc[0], sc[1], 1)),
                   ("uv1_offset", V(off[0], off[1], 0))],
                  {"albedo": "res://places/arctic-station/art/l1_window_storm.png"})
    for fname, flip in (("l1_glass_snow.tres", False), ("l1_glass_snow_n.tres", True)):
        write_mat(fname, "L-1 lantern: snow lying on the roof glass (a drift along the eave, art/l1_glass_snow.png),"
                  " unshaded and two-sided; dimmed with the weather by l1_skylight.gd `panes`.",
                  [("transparency", "2"), ("alpha_scissor_threshold", "0.5"), ("cull_mode", "2"), ("shading_mode", "0"),
                   ("albedo_color", C(0.86, 0.88, 0.92)), ("albedo_texture", 'ExtResource("albedo")')]
                  + ([("uv1_scale", V(1, -1, 1)), ("uv1_offset", V(0, 1, 0))] if flip else []),
                  {"albedo": "res://places/arctic-station/art/l1_glass_snow.png"})
    write_mat("l1_tin.tres", "L-1 pantry tins and packets: printed tinplate, colour from MultiMesh instance colours.",
              [("vertex_color_use_as_albedo", "true"), ("roughness", "0.4"), ("metallic", "0.25")])


# --------------------------------------------------------------------------------- scene writer

class Scene:
    def __init__(self, root, header=""):
        self.root = root
        self.header = header
        self.ext = []
        self.ext_by_path = {}
        self.subs = []
        self.nodes = []
        self.names = set()

    def E(self, path, type_=None):
        if path not in self.ext_by_path:
            if type_ is None:
                type_ = {"tres": "Material", "gd": "Script", "tscn": "PackedScene", "gltf": "PackedScene",
                         "ogg": "AudioStream", "png": "Texture2D", "jpg": "Texture2D"}[path.rsplit(".", 1)[1]]
                if path.endswith(".tres") and "/look" in path: type_ = "Environment"
            base = re.sub(r"[^a-z0-9]+", "_", os.path.basename(path).rsplit(".", 1)[0].lower())[:24]
            id_ = "%d_%s" % (len(self.ext) + 1, base)
            self.ext.append((type_, path, id_))
            self.ext_by_path[path] = id_
        return 'ExtResource("%s")' % self.ext_by_path[path]

    def sub(self, type_, props, id_=None):
        id_ = id_ or "s%d" % (len(self.subs) + 1)
        self.subs.append((type_, id_, props))
        return 'SubResource("%s")' % id_

    def node(self, name, type_=None, parent=".", instance=None, groups=None, props=()):
        path = "<root>" if parent is None else (name if parent == "." else parent + "/" + name)
        assert path not in self.names, path
        self.names.add(path)
        head = '[node name="%s"' % name
        if type_: head += ' type="%s"' % type_
        if parent is not None: head += ' parent="%s"' % parent
        if instance: head += " instance=%s" % instance
        if groups: head += " groups=[%s]" % ", ".join('"%s"' % g for g in groups)
        head += "]"
        lines = [head]
        for k, v in props:
            if v is None: continue
            lines.append("%s = %s" % (k, v))
        self.nodes.append("\n".join(lines))
        return path

    def text(self):
        out = []
        if self.header:
            out += ["; " + l if l else ";" for l in self.header.strip("\n").split("\n")]
        out.append("[gd_scene format=3]")
        out.append("")
        for t, p, i in self.ext:
            out.append('[ext_resource type="%s" path="%s" id="%s"]' % (t, p, i))
        out.append("")
        for t, i, props in self.subs:
            out.append('[sub_resource type="%s" id="%s"]' % (t, i))
            for k, v in props:
                out.append("%s = %s" % (k, v))
            out.append("")
        out.append("\n\n".join(self.nodes))
        return "\n".join(out) + "\n"

    def save(self, path):
        tmp = path + ".tmp"
        with open(tmp, "w") as fh:
            fh.write(self.text())
        os.replace(tmp, path)


# ----------------------------------------------------------------------------------------- wing

S = None
M = {}


def mat(key):
    return S.E(M[key])


def boxr(parent, name, x0, x1, y0, y1, z0, z1, m, coll=False, op=None, rot=None, extra=()):
    return S.node(name, "CSGBox3D", parent, props=[
        ("position", V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)),
        ("rotation_degrees", V(*rot) if rot else None),
        ("operation", op),
        ("use_collision", "true" if coll else None),
        ("size", V(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))),
        ("material", mat(m) if m else None)] + list(extra))


def boxc(parent, name, c, s, m, rot=None, coll=False, op=None):
    return S.node(name, "CSGBox3D", parent, props=[
        ("position", V(*c)), ("rotation_degrees", V(*rot) if rot else None), ("operation", op),
        ("use_collision", "true" if coll else None), ("size", V(*s)), ("material", mat(m) if m else None)])


def cyl(parent, name, c, r, h, m, rot=None, sides=12, coll=False, cone=False):
    return S.node(name, "CSGCylinder3D", parent, props=[
        ("position", V(*c)), ("rotation_degrees", V(*rot) if rot else None),
        ("use_collision", "true" if coll else None),
        ("radius", f(r)), ("height", f(h)), ("sides", str(sides)), ("cone", "true" if cone else None),
        ("material", mat(m) if m else None)])


def group(parent, name, coll=False, pos=None, rot=None):
    return S.node(name, "CSGCombiner3D", parent, props=[
        ("position", V(*pos) if pos else None), ("rotation_degrees", V(*rot) if rot else None),
        ("use_collision", "true" if coll else None)])


def n3d(parent, name, pos=None, rot=None):
    return S.node(name, "Node3D", parent, props=[("position", V(*pos) if pos else None),
                                                   ("rotation_degrees", V(*rot) if rot else None)])


def tube(parent, name, a, b, r, m, sides=10):
    """CSG cylinder from point a to point b."""
    ax, ay, az = a; bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    # rotate +Y onto d: yaw about Y then pitch about X (euler YXZ)
    h = math.sqrt(dx * dx + dz * dz)
    pitch = math.degrees(math.atan2(h, dy))       # angle from +Y
    yaw = math.degrees(math.atan2(-dx, -dz)) if h > 1e-6 else 0.0
    return cyl(parent, name, ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2), r, L, m,
               rot=(-pitch, yaw, 0), sides=sides)


def room(name, pos, size, walls, floor=None, ceiling=None, trim=None, skip="", openings=(),
         footstep="concrete", has_floor=True, has_ceiling=True, t=0.3, bb=0.1, fw=0.07):
    ops = []
    for o in openings:
        d = '{"wall": "%s", "at": %s, "w": %s, "h": %s' % (o[0], f(o[1]), f(o[2]), f(o[3]))
        if len(o) > 4 and o[4]: d += ', "sill": %s' % f(o[4])
        if len(o) > 5 and not o[5]: d += ', "frame": false'
        ops.append(d + "}")
    return S.node(name, "Node3D", ".", props=[
        ("position", V(*pos)), ("script", S.E("res://core/kit/room.gd")), ("size", V(*size)),
        ("thickness", f(t)), ("skip_walls", '"%s"' % skip if skip else None),
        ("has_floor", None if has_floor else "false"), ("has_ceiling", None if has_ceiling else "false"),
        ("openings", "[%s]" % ", ".join(ops) if ops else None),
        ("floor_material", mat(floor) if floor else None), ("wall_material", mat(walls)),
        ("ceiling_material", mat(ceiling) if ceiling else None),
        ("trim_material", mat(trim) if trim else None), ("baseboard_height", f(bb) if trim else None),
        ("frame_width", f(fw) if trim else None), ("footstep", '"%s"' % footstep)])


def frame(parent, name, axis, c, w, h, a0, a1, m, fw=0.06, proud=0.02):
    """Casing round an opening through a wall band a0..a1 (across the wall). axis 'x': wall runs along X."""
    g = group(parent, name)
    d0, d1 = a0 - proud, a1 + proud
    for side, lo, hi in (("JambA", c - w / 2 - fw, c - w / 2 + 0.012), ("JambB", c + w / 2 - 0.012, c + w / 2 + fw)):
        if axis == "x": boxr(g, side, lo, hi, 0, h + fw, d0, d1, m)
        else: boxr(g, side, d0, d1, 0, h + fw, lo, hi, m)
    if axis == "x": boxr(g, "Head", c - w / 2 - fw, c + w / 2 + fw, h - 0.012, h + fw, d0, d1, m)
    else: boxr(g, "Head", d0, d1, h - 0.012, h + fw, c - w / 2 - fw, c + w / 2 + fw, m)
    return g


def threshold(parent, name, axis, c, w, a0, a1, m):
    if axis == "x": boxr(parent, name, c - w / 2, c + w / 2, 0, 0.008, a0, a1, m, coll=False)
    else: boxr(parent, name, a0, a1, 0, 0.008, c - w / 2, c + w / 2, m, coll=False)


def lining(parent, name, x0, x1, y0, y1, z0, z1, m, holes=()):
    g = group(parent, name)
    boxr(g, "Face", x0, x1, y0, y1, z0, z1, m)
    for i, (hx0, hx1, hy0, hy1, hz0, hz1) in enumerate(holes):
        boxr(g, "Hole%d" % i, hx0, hx1, hy0, hy1, hz0, hz1, m, op="2")
    return g


def door(name, hinge, yaw, open_angle, w, h, start_open=True, prompt=None, m="door", locked_text=None):
    """Hinged leaf. hinge = (x, z) on the leaf plane; yaw turns local +X (hinge -> latch) into the room frame."""
    d = S.node(name, "Node3D", ".", props=[
        ("position", V(hinge[0], 0, hinge[1])), ("rotation_degrees", V(0, yaw, 0)),
        ("script", S.E("res://core/kit/door.gd")), ("open_angle", f(open_angle)),
        ("duration", "1.0"), ("start_open", "true" if start_open else None),
        ("locked", "true" if locked_text else None), ("locked_text", '"%s"' % locked_text if locked_text else None),
        ("sound", S.E("res://assets/shared/audio/sfx/arctic_door_latch.ogg"))])
    body = S.node("Body", "AnimatableBody3D", d, props=[("sync_to_physics", "false")])
    shp = S.sub("BoxShape3D", [("size", V(w, h, 0.04))])
    S.node("Shape", "CollisionShape3D", body, props=[("position", V(w / 2, h / 2 + 0.01, 0)), ("shape", shp)])
    leaf = group(body, "Leaf")
    boxc(leaf, "Slab", (w / 2, h / 2 + 0.01, 0), (w, h, 0.04), m)
    # shallow recessed panels on both faces read as an ordinary domestic door
    for zs, nm in ((0.021, "A"), (-0.021, "B")):
        boxc(leaf, "PanelTop" + nm, (w / 2, h * 0.73, zs), (w - 0.24, h * 0.36, 0.006), m, op="2")
        boxc(leaf, "PanelBot" + nm, (w / 2, h * 0.27, zs), (w - 0.24, h * 0.36, 0.006), m, op="2")
    hd = group(body, "Handles")
    for zs, nm in ((1, "A"), (-1, "B")):
        cyl(hd, "Rose" + nm, (w - 0.07, 1.0, zs * 0.025), 0.026, 0.01, "chrome", rot=(90, 0, 0), sides=16)
        cyl(hd, "Stem" + nm, (w - 0.07, 1.0, zs * 0.045), 0.009, 0.04, "chrome", rot=(90, 0, 0), sides=8)
        boxc(hd, "Lever" + nm, (w - 0.13, 1.0, zs * 0.065), (0.13, 0.018, 0.018), "chrome")
    return d


def fixture(parent, name, pos, rot=None, groups=None, **kw):
    props = [("position", V(*pos)), ("rotation_degrees", V(*rot) if rot else None),
             ("script", S.E("res://core/kit/fixture.gd"))]
    for k, v in kw.items():
        if isinstance(v, bool): v = "true" if v else "false"
        elif isinstance(v, (int, float)): v = f(v)
        elif isinstance(v, tuple) and len(v) in (3, 4) and k == "color": v = C(*v)
        elif isinstance(v, tuple) and len(v) == 2: v = "Vector2(%s, %s)" % (f(v[0]), f(v[1]))
        props.append((k, v))
    return S.node(name, "Node3D", parent, groups=groups, props=props)


def switch(name, pos, yaw, grp):
    return S.node(name, None, ".", instance=S.E("res://assets/shared/props/light_switch.tscn"), props=[
        ("position", V(*pos)), ("rotation_degrees", V(0, yaw, 0) if yaw else None),
        ("fixture_group", '&"%s"' % grp)])


def model(parent, name, path, pos, yaw=0.0, scale=None, rot=None):
    r = rot if rot else ((0, yaw, 0) if yaw else None)
    return S.node(name, None, parent, instance=S.E(path), props=[
        ("position", V(*pos)), ("rotation_degrees", V(*r) if r else None),
        ("scale", V(scale, scale, scale) if scale else None)])


def modelw(parent, name, path, pos, yaw=0.0, scale=None, offset=(0, 0, 0)):
    """Model whose pivot is off its centre: a Node3D at pos/yaw, the model at `offset` inside it."""
    w = n3d(parent, name, pos, (0, yaw, 0) if yaw else None)
    return model(w, "Model", path, offset, scale=scale)


def solid(parent, name, center, size, yaw=0.0):
    """Invisible collision box for a model (models have no collision)."""
    b = S.node(name, "StaticBody3D", parent, props=[("position", V(*center)),
                                                    ("rotation_degrees", V(0, yaw, 0) if yaw else None)])
    S.node("Shape", "CollisionShape3D", b, props=[("shape", S.sub("BoxShape3D", [("size", V(*size))]))])
    return b


def marker(name, kind, pos, aim_at=None, order=None, note=None):
    return S.node(name, "Marker3D", ".", props=[
        ("position", V(*pos)), ("script", S.E("res://core/kit/markers.gd")),
        ("kind", '"%s"' % kind if kind != "shot" else None),
        ("aim", "true" if aim_at else None), ("aim_at", V(*aim_at) if aim_at else None),
        ("order", str(order) if order else None), ("note", '"%s"' % note if note else None)])


def indoors(name, pos, size, sky, daylight=0.0, amb=0.16, cast=None, portals=(), pad=0.3, pad_y=0.3,
            exposure=None, saturation=None):
    """Indoors box over an interior, reaching `pad` into the walls (and `pad_y` into the ceiling).
    `portals`: (x0, y0, z0, x1, y1, z1) boxes in the node's local frame over openings that show the sky."""
    sz = (size[0] + 2 * pad, size[1] + pad_y, size[2] + 2 * pad)
    pa = None
    if portals:
        pa = "Array[AABB]([%s])" % ", ".join("AABB(%s, %s, %s, %s, %s, %s)" % tuple(
            f(v) for v in (b[0], b[1], b[2], b[3] - b[0], b[4] - b[1], b[5] - b[2])) for b in portals)
    return S.node(name, "Node3D", ".", props=[
        ("position", V(*pos)), ("script", S.E("res://core/kit/indoors.gd")), ("size", V(*sz)),
        ("sky_visible", "false" if not sky else None), ("daylight", f(daylight)),
        ("base_ambient", C(0.56, 0.56, 0.58)), ("base_ambient_energy", f(amb)),
        ("portals", pa), ("storm_cast", f(cast) if cast is not None else None),
        ("exposure", f(exposure) if exposure is not None else None),
        ("saturation", f(saturation) if saturation is not None else None)])


def zone(name, pos, size, stream, db):
    z = S.node(name, "Area3D", ".", props=[("position", V(*pos)), ("script", S.E("res://core/kit/ambient_zone.gd")),
                                           ("stream", S.E(stream)), ("volume_db", f(db))])
    S.node("Shape", "CollisionShape3D", z, props=[("shape", S.sub("BoxShape3D", [("size", V(*size))]))])


def point_sound(parent, name, pos, stream, db, unit=1.5, maxd=12.0, cutoff=None):
    return S.node(name, "AudioStreamPlayer3D", parent, props=[
        ("position", V(*pos)), ("stream", S.E(stream)), ("volume_db", f(db)), ("unit_size", f(unit)),
        ("max_distance", f(maxd)), ("autoplay", "true"),
        ("attenuation_filter_cutoff_hz", f(cutoff) if cutoff else None)])


def multimesh(parent, name, mesh_type, mesh_props, items, m):
    """items: list of (x, y, z, yaw_deg, (r, g, b)). One draw call."""
    mesh = S.sub(mesh_type, mesh_props + [("material", mat(m))])
    buf = []
    for x, y, z, yaw, col in items:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        buf += [c, 0, s, x, 0, 1, 0, y, -s, 0, c, z, col[0], col[1], col[2], 1.0]
    mm = S.sub("MultiMesh", [("transform_format", "1"), ("use_colors", "true"),
                             ("instance_count", str(len(items))), ("mesh", mesh),
                             ("buffer", "PackedFloat32Array(%s)" % ", ".join(f(v) for v in buf))])
    return S.node(name, "MultiMeshInstance3D", parent, props=[("multimesh", mm)])


def build_wing():
    global S, M
    S = Scene("L1", header="""
Arctic Station, wing `l1` (L-1, the underground living level at master Y -6.0). Generated by
places/as-l1/l1_scene.py (see its header before hand-editing).
Frame: wing origin = master (0, -6, 0), translation only; L-1 floor at y = 0, +X east, -Z north.
Contents (MASTER_PLAN §2.6, §4.1, §4.3): S1 dog-leg shaft from the commons (ShaftLower/ShaftUpper,
y 0..9.2), the spine corridor, bedroom, bathroom, gym, pantry, lounge under a 3 x 3 light well with a
glazed lantern at the surface (y 6..7.2), and the S2 stair enclosure down to L-2 (y -3.5).
Thresholds left for neighbours: T5 (commons N wall, owned by commons: ShaftUpper skips "s"),
T7 (tunnel, spine N wall at x 0), T10 (L-2 hallway E wall, owned by cavern: enclosure skips "w").
Pantry: no west wall of its own (the tunnel's east wall, x 1.2..1.5, stands there), only a 3 cm
panel lining at x 1.50..1.53, so the two wings' walls can never z-fight.
The light-well daylight (SkyLight) follows the Weather state via places/arctic-station/props/l1_skylight.gd.
WA (sky-advance trigger, §5) is a placeholder Area3D without a script until weather_trigger.gd has
its `advance` mode.
""")
    M = {k: "res://places/arctic-station/materials/%s.tres" % k for k in [
        "l1_paint_sage", "l1_paint_clay", "l1_paint_well", "l1_oak", "l1_tile_wall", "l1_tile_floor", "l1_lino",
        "l1_concrete", "l1_panel", "l1_felt", "l1_duvet", "l1_linen", "l1_curtain", "l1_towel", "l1_sack",
        "l1_rug_navy", "l1_rug_oat", "l1_trim", "l1_door", "l1_ceiling", "l1_ceramic", "l1_chrome",
        "l1_mirror", "l1_enamel", "l1_dark", "l1_frame", "l1_water", "l1_tin", "l1_rubber", "l1_lantern_glass", "l1_diffuser", "l1_oak_furn", "l1_steel", "l1_mullion",
        "l1_window_storm", "l1_window_storm_wide", "l1_glass_snow", "l1_glass_snow_n"]}
    M = {k[3:]: v for k, v in M.items()}
    M.update({
        "steel": "res://places/arctic-station/materials/l1_steel.tres",
        "snowlit": "res://assets/shared/materials/snow.tres",
        "oakf": "res://places/arctic-station/materials/l1_oak_furn.tres",
        "grating": "res://assets/shared/materials/steel_grating.tres",
        "glass": "res://assets/shared/materials/glass_clear.tres",
        "birch": "res://assets/shared/materials/birch_ply.tres",
        "galv": "res://places/arctic-station/materials/fr_galv.tres",
        "skirting": "res://places/arctic-station/materials/fr_skirting.tres",
        "greyplastic": "res://places/arctic-station/materials/fr_grey_plastic.tres",
        "paper": "res://assets/shared/materials/paper.tres",
        "snowmat": "res://assets/shared/materials/snow_drift.tres",
    })
    S.node("L1", "Node3D", None)

    # ================================================================== S1 shaft (plan §4.1)
    room("ShaftLower", (5.7, 0, -9.0), (2.6, 6.0, 7.4), "concrete", floor="concrete", has_ceiling=False,
         openings=[("w", 3.05, 1.1, 2.2, 0, False),
                   ("e", -3.05, 0.9, 2.1, 0, False)],   # sealed service door (a future second route east)
         footstep="concrete")
    room("ShaftUpper", (5.7, 6.0, -9.0), (2.6, 3.2, 7.4), "panel", ceiling="ceiling", skip="s",
         has_floor=False, footstep="concrete")
    sh = group(".", "ShaftSlabs", coll=True)
    boxr(sh, "TopLanding", 4.4, 7.0, 5.7, 6.0, -6.6, -5.3, "lino")          # plan: top landing slab 0.3
    boxr(sh, "TopNosing", 4.4, 5.8, 5.96, 6.0, -6.64, -6.6, "galv")
    boxr(sh, "HalfLanding", 4.4, 7.0, 2.75, 3.0, -12.7, -11.36, "concrete")  # plan: half landing at -3.0
    boxr(sh, "HalfNosing", 4.4, 7.0, 2.96, 3.0, -11.36, -11.32, "galv")
    # flights: plan origins, 17 risers of 0.1765, going 0.28
    for nm, pos, yaw in (("FlightA", (6.4, 3.0, -11.36), 180), ("FlightB", (5.0, 0.0, -6.6), 0)):
        S.node(nm, "Node3D", ".", props=[
            ("position", V(*pos)), ("rotation_degrees", V(0, yaw, 0) if yaw else None),
            ("script", S.E("res://core/kit/steel_stairs.gd")), ("rise", "3.0"), ("run", "4.76"),
            ("width", "1.2"), ("step_height", f(3.0 / 17)), ("tread_material", mat("grating")),
            ("steel_material", mat("steel")), ("rail_left", "false")])
    S.node("TopGuard", "Node3D", ".", props=[
        ("position", V(4.42, 6.0, -6.62)), ("rotation_degrees", V(0, -90, 0)),
        ("script", S.E("res://core/kit/railing.gd")), ("length", "1.36"), ("material", mat("steel"))])
    # wall handrails (galvanised tube on brackets) along the outer walls of both flights
    hr = group(".", "ShaftHandrails")
    k = 3.0 / 4.76
    tube(hr, "RailB", (4.46, 0.9 + 3.0 / 17, -6.6), (4.46, 3.9, -11.36), 0.021, "galv")
    tube(hr, "RailA", (6.94, 3.9 + 3.0 / 17, -11.36), (6.94, 6.9, -6.6), 0.021, "galv")
    yb0, yb1 = 0.9 + 3.0 / 17, 3.9
    for i, zz in enumerate((-7.4, -9.0, -10.6)):
        t_ = (-6.6 - zz) / 4.76
        yb = yb0 + (yb1 - yb0) * t_
        boxr(hr, "BrB%d" % i, 4.4, 4.46, yb - 0.08, yb - 0.02, zz - 0.02, zz + 0.02, "galv")
        ya = (3.9 + 3.0 / 17) + (6.9 - 3.9 - 3.0 / 17) * (1 - t_)
        boxr(hr, "BrA%d" % i, 6.94, 7.0, ya - 0.08, ya - 0.02, zz - 0.02, zz + 0.02, "galv")
    # the spine's ceiling slab ends flush with the shaft's west face above T6 and z-fought there (a grey patch
    # in walk frame 06): a 1.5 cm concrete lining over it
    boxr(".", "ShaftLiningW", 4.4, 4.415, 2.3, 3.6, -7.75, -5.3, "concrete")
    frame(".", "T6Frame", "z", -5.95, 1.1, 2.2, 4.1, 4.4, "steel", fw=0.05)
    threshold(".", "T6Plate", "z", -5.95, 1.1, 4.08, 4.42, "galv")
    # a second way out, for later: a locked steel door under the half landing, east toward a service
    # tunnel under the library to its far end. Its own caged lamp and an enamel sign.
    frame(".", "ServiceFrame", "z", -12.05, 0.9, 2.1, 7.0, 7.3, "steel", fw=0.05)
    threshold(".", "ServicePlate", "z", -12.05, 0.9, 6.98, 7.32, "galv")
    door("ServiceDoor", (7.03, -12.48), -90, 90, 0.86, 2.07, start_open=False, m="greyplastic",
         locked_text="Locked. A tag on the handle: SERVICE TUNNEL EAST - CLOSED FOR THE WINTER.")
    S.node("ServiceSign", "MeshInstance3D", ".", props=[
        ("position", V(6.995, 2.33, -12.05)), ("rotation_degrees", V(0, -90, 0)),
        ("mesh", S.sub("QuadMesh", [("size", "Vector2(0.42, 0.28)")])),
        ("material_override", S.sub("StandardMaterial3D", [
            ("albedo_texture", S.E("res://places/arctic-station/art/l1_sign_service.png")), ("roughness", "0.35")]))])
    fixture(".", "ServiceLamp", (6.985, 2.6, -11.55), (0, 90, 180), groups=["l1_shaft"], kind='"sconce"',
            color=(1, 0.96, 0.9), energy=2.0, light_range=3.5, source_glow=0.45, shadows=False)
    # stores under the half landing's west side (clear of the way to the service door)
    model(".", "StoreTote", "res://assets/library/models/plastic_container/plastic_container.gltf",
          (4.85, 0, -12.35), yaw=0)
    model(".", "StoreCrate", "res://assets/library/models/plastic_crate_02/plastic_crate_02.gltf",
          (4.82, 0, -11.85), yaw=5)
    model(".", "StoreCrate2", "res://assets/library/models/plastic_crate_02/plastic_crate_02.gltf",
          (4.84, 0.25, -11.83), yaw=-2)
    solid(".", "StoreSolid", (4.85, 0.25, -12.1), (0.8, 0.5, 1.1))
    # sprayed level stencil on the east wall at the foot, arrow toward T6 (seen by anyone coming down flight B)
    S.node("ShaftStencil", "MeshInstance3D", ".", props=[
        ("position", V(6.994, 1.55, -7.75)), ("rotation_degrees", V(0, -90, 0)),
        ("mesh", S.sub("QuadMesh", [("size", "Vector2(1.3, 0.867)")])), ("cast_shadow", "0"),
        ("material_override", S.sub("StandardMaterial3D", [
            ("transparency", "2"), ("alpha_scissor_threshold", "0.45"),
            ("albedo_texture", S.E("res://places/arctic-station/art/l1_stencil_level_paint.png")),
            ("roughness", "0.85")]))])
    # conduits up the north-east corner (lamp circuit and the service tunnel's feed) with junction boxes
    cd = group(".", "ShaftConduits")
    for i, xx in enumerate((6.72, 6.82)):
        tube(cd, "Conduit%d" % i, (xx, 0.25, -12.68), (xx, 9.0, -12.68), 0.012, "galv", sides=8)
    for i, yy in enumerate((1.25, 4.4, 7.6)):
        boxc(cd, "JBox%d" % i, (6.77, yy, -12.65), (0.2, 0.2, 0.09), "galv")
    tube(cd, "ConduitLamp", (6.82, 5.5, -12.68), (5.85, 5.5, -12.68), 0.012, "galv", sides=8)
    # lights: three caged bulkheads on one circuit, switched at both ends
    for nm, pos, rot, sh_ in (("ShaftLampFoot", (6.985, 2.5, -6.1), (0, 90, 180), False),
                              ("ShaftLampHalf", (5.7, 5.5, -12.685), (0, 180, 180), True),
                              ("ShaftLampTop", (6.985, 8.55, -6.0), (0, 90, 180), False)):
        fixture(".", nm, pos, rot, groups=["l1_shaft"], kind='"sconce"', color=(1, 0.96, 0.9),
                energy=4.0, light_range=7.0, source_glow=0.45, shadows=sh_)
    # bounce off the bulkheads' pools (the sconce spots aim down and leave the concrete walls black)
    for nm, pos in (("ShaftBounceFoot", (5.7, 1.4, -8.6)), ("ShaftBounceHalf", (5.7, 4.3, -11.6))):
        S.node(nm, "OmniLight3D", ".", props=[
            ("position", V(*pos)), ("light_color", C(1.0, 0.95, 0.88)), ("light_energy", "0.8" if nm == "ShaftBounceFoot" else "0.55"),
            ("light_specular", "0"), ("omni_range", "4.5"), ("omni_attenuation", "1.2")])
    switch("ShaftSwitchFoot", (4.75, 1.2, -5.305), 180, "l1_shaft")
    switch("ShaftSwitchTop", (4.75, 7.2, -5.305), 180, "l1_shaft")
    # WA: sky-advance trigger volume (half landing + flight B, master Y -6..-1). Placeholder (no script yet).
    wa = S.node("WeatherTriggerWA", "Area3D", ".", props=[("position", V(5.7, 2.5, -9.65)),
                                                          ("monitorable", "false"), ("monitoring", "false")])
    S.node("Shape", "CollisionShape3D", wa, props=[("shape", S.sub("BoxShape3D", [("size", V(2.6, 5.0, 6.1))]))])

    # ================================================================== spine (station)
    room("Spine", (-3.95, 0, -6.2), (16.1, 3.0, 2.4), "panel", floor="lino", ceiling="ceiling",
         trim="skirting", skip="e", footstep="linoleum", bb=0.1, openings=[
             ("s", 2.95, 0.9, 2.1, 0, False),    # T8a bedroom  x -1.0
             ("s", 7.15, 0.9, 2.1, 0, False),    # T8b bath     x 3.2 (plan 0.8; 0.9 so the navmesh passes)
             ("s", -4.05, 1.2, 2.2, 0, False),   # T8c gym      x -8.0
             ("n", 6.6, 0.9, 2.1, 0, False),     # T8d pantry   x 2.65
             ("n", -1.05, 1.6, 2.4, 0, False),   # T8e lounge   x -5.0
             ("n", 3.95, 2.0, 2.4, 0, False),    # T7 tunnel    x 0
             ("w", 0.0, 1.2, 2.2, 0, False),     # T9 L-2 stair z -6.2
         ])
    sp = group(".", "SpineStructure")
    for i, x in enumerate((-10.0, -6.6, -3.2, 1.6)):
        boxr(sp, "ColN%d" % i, x - 0.07, x + 0.07, 0, 3.0, -7.4, -7.31, "steel")
        boxr(sp, "ColS%d" % i, x - 0.07, x + 0.07, 0, 3.0, -4.79, -4.7, "steel")
        boxr(sp, "Beam%d" % i, x - 0.07, x + 0.07, 2.78, 3.0, -7.31, -4.79, "steel")
        boxr(sp, "Haunch%dN" % i, x - 0.06, x + 0.06, 2.55, 2.78, -7.31, -7.2, "steel")
        boxr(sp, "Haunch%dS" % i, x - 0.06, x + 0.06, 2.55, 2.78, -4.9, -4.79, "steel")
    # galvanised cable tray along the north side, under the beams
    ct = group(".", "CableTray")
    boxr(ct, "Base", -12.0, 4.1, 2.66, 2.672, -7.31, -7.0, "galv")
    boxr(ct, "SideA", -12.0, 4.1, 2.66, 2.72, -7.012, -7.0, "galv")
    boxr(ct, "SideB", -12.0, 4.1, 2.66, 2.72, -7.31, -7.298, "galv")
    for i in range(9):
        x = -11.0 + i * 1.8
        boxr(ct, "Hanger%d" % i, x - 0.015, x + 0.015, 2.66, 3.0, -7.06, -7.03, "galv")
    boxr(ct, "Cables", -12.0, 4.1, 2.672, 2.71, -7.27, -7.1, "dark")
    # felt acoustic panels on blank stretches
    fl = group(".", "SpineFelt")
    for i, (x0, x1, side) in enumerate(((-6.15, -3.65, "s"), (-9.55, -7.05, "n"), (-3.05, -1.25, "n"), (1.85, 2.55, "s"))):
        z0, z1 = (-4.7 - 0.025, -4.7) if side == "s" else (-7.4, -7.375)
        boxr(fl, "Felt%d" % i, x0, x1, 1.1, 2.3, z0, z1, "felt")
    # birch handrails on galvanised brackets along both walls: one warm line down the corridor
    hrs = group(".", "SpineHandrails")
    for side, zr, zw in (("S", -4.79, -4.7), ("N", -7.31, -7.4)):
        doors = [(-8.6, -7.4), (-1.45, -0.55), (2.75, 3.65)] if side == "S" else [(-5.8, -4.2), (-1.0, 1.0), (2.2, 3.1)]
        cols = [-10.0, -6.6, -3.2, 1.6]
        segs, cur = [], -12.0 + 0.25
        for a, b in doors + [(c - 0.07, c + 0.07) for c in cols] + [(4.0, 4.2)]:
            pass
        cuts = sorted([(a - 0.2, b + 0.2) for a, b in doors] + [(c - 0.1, c + 0.1) for c in cols] + [(3.85, 4.2)])
        cur = -11.8
        for a, b in cuts:
            if a - cur > 0.5: segs.append((cur, a))
            cur = max(cur, b)
        for i, (a, b) in enumerate(segs):
            zf = -4.7 if side == "S" else -7.4
            zd = zf - 0.012 if side == "S" else zf + 0.012
            boxr(hrs, "Dado%s%d" % (side, i), a - 0.15, b + 0.15, 0.1, 0.86, min(zf, zd), max(zf, zd), "felt")
            zc = zr + (0.05 if side == "N" else -0.05)
            boxr(hrs, "Rail%s%d" % (side, i), a, b, 0.88, 0.925, zc - 0.022, zc + 0.022, "birch")
            for j, x in enumerate((a + 0.12, b - 0.12)):
                boxr(hrs, "Br%s%d_%d" % (side, i, j), x - 0.012, x + 0.012, 0.86, 0.885,
                     min(zw, zc), max(zw, zc), "galv")
    # vent grilles (the faint wind comes from these)
    vg = group(".", "Vents")
    for i, (x, zf, zs) in enumerate(((-8.3, -7.4, 1), (0.9, -4.7, -1))):
        boxr(vg, "Grille%d" % i, x - 0.25, x + 0.25, 2.3, 2.5, zf, zf + zs * 0.02, "galv")
        for j in range(5):
            yy = 2.33 + j * 0.034
            boxr(vg, "Slot%d_%d" % (i, j), x - 0.22, x + 0.22, yy, yy + 0.016, zf, zf + zs * 0.021, "dark")
    for i, (x, zf) in enumerate(((-8.3, -7.38), (0.9, -4.72))):
        point_sound(".", "VentWind%d" % i, (x, 2.4, zf), "res://assets/shared/audio/ambience/arctic_wind_muffled.ogg",
                    -20, unit=1.2, maxd=9, cutoff=900)
    # door casings and threshold plates on the spine walls
    frame(".", "BedroomFrame", "x", -1.0, 0.9, 2.1, -5.0, -4.68, "trim")
    frame(".", "BathFrame", "x", 3.2, 0.9, 2.1, -5.0, -4.68, "trim")
    frame(".", "GymFrame", "x", -8.0, 1.2, 2.2, -5.0, -4.7, "steel", fw=0.05)
    frame(".", "PantryFrame", "x", 2.65, 0.9, 2.1, -7.7, -7.4, "trim")
    frame(".", "LoungeFrame", "x", -5.0, 1.6, 2.4, -7.72, -7.4, "trim", fw=0.07)
    frame(".", "TunnelFrame", "x", 0.0, 2.0, 2.4, -7.7, -7.4, "steel", fw=0.05)
    frame(".", "T9Frame", "z", -6.2, 1.2, 2.2, -12.3, -12.0, "steel", fw=0.05)
    th = group(".", "Thresholds")
    threshold(th, "Bedroom", "x", -1.0, 0.9, -5.02, -4.66, "oak")
    threshold(th, "Bath", "x", 3.2, 0.9, -5.02, -4.66, "galv")
    threshold(th, "Gym", "x", -8.0, 1.2, -5.02, -4.68, "galv")
    threshold(th, "Pantry", "x", 2.65, 0.9, -7.72, -7.38, "galv")
    threshold(th, "Lounge", "x", -5.0, 1.6, -7.74, -7.38, "oak")
    threshold(th, "Tunnel", "x", 0.0, 2.0, -7.72, -7.38, "galv")
    threshold(th, "T9", "z", -6.2, 1.2, -12.32, -11.98, "galv")
    threshold(th, "BedBath", "z", -3.2, 0.9, 1.98, 2.32, "oak")
    # spine lights: opal domes, pools with darkness between
    for i, x in enumerate((-11.0, -8.3, -1.7, 2.9)):
        fixture(".", "SpineDome%d" % i, (x, 3.0, -6.0), groups=["l1_spine"], kind='"dome"', color=(1, 0.97, 0.92),
                energy=1.5, light_range=4.0, dome_diameter=0.34, shadows=True)
    # outside the lounge door (spill into the lounge at night); unshadowed
    fixture(".", "SpineDome4", (-5.0, 3.0, -6.0), groups=["l1_spine"], kind='"dome"', color=(1, 0.97, 0.92),
            energy=1.2, light_range=4.0, dome_diameter=0.34, shadows=False)
    switch("SpineSwitchE", (3.85, 1.2, -7.395), 0, "l1_spine")
    # lived in: a boot tray and a parka on a hook rail by the way up
    bt_ = group(".", "BootTray")
    boxr(bt_, "Tray", 3.18, 3.76, 0.0, 0.02, -7.38, -7.02, "galv")
    for i, (xx, m) in enumerate(((3.27, "dark"), (3.4, "dark"), (3.56, "frame"), (3.68, "frame"))):
        boxc(bt_, "Sole%d" % i, (xx, 0.04, -7.2), (0.11, 0.04, 0.3), "dark")
        boxc(bt_, "Shaft%d" % i, (xx, 0.17, -7.3), (0.1, 0.22, 0.13), m)
    hk = group(".", "HookRail")
    boxr(hk, "Rail", 3.12, 3.7, 1.62, 1.7, -7.4, -7.38, "oakf")
    for i, xx in enumerate((3.25, 3.42, 3.59)):
        cyl(hk, "Hook%d" % i, (xx, 1.66, -7.33), 0.009, 0.1, "galv", rot=(90, 0, 0), sides=6)
    pk = group(".", "Parka")
    boxr(pk, "Body", 3.19, 3.65, 0.98, 1.6, -7.36, -7.2, "duvet")
    boxr(pk, "Hood", 3.29, 3.55, 1.52, 1.72, -7.37, -7.22, "duvet")
    boxr(pk, "Zip", 3.415, 3.425, 1.0, 1.58, -7.201, -7.198, "dark")
    switch("SpineSwitchW", (-11.65, 1.2, -7.395), 0, "l1_spine")
    model(".", "Extinguisher", "res://assets/library/models/korean_fire_extinguisher_01/korean_fire_extinguisher_01.gltf",
          (-11.55, 0, -4.88), yaw=0)
    solid(".", "ExtinguisherSolid", (-11.55, 0.33, -4.86), (0.3, 0.66, 0.26))

    # ================================================================== lounge (domestic, the light well)
    room("Lounge", (-5.0, 0, -10.7), (6.0, 3.0, 6.0), "paint_clay", floor="oak", trim="trim", skip="s",
         has_ceiling=False, footstep="wood", bb=0.12)
    lining(".", "LoungeLiningS", -8.0, -2.0, 0, 3.0, -7.72, -7.7, "paint_clay",
           holes=[(-5.8, -4.2, -0.1, 2.4, -7.8, -7.6)])
    lb = group(".", "LoungeSkirtingS")
    boxr(lb, "W", -8.0, -5.87, 0, 0.12, -7.738, -7.72, "trim")
    boxr(lb, "E", -4.13, -2.0, 0, 0.12, -7.738, -7.72, "trim")
    ce = group(".", "LoungeCeiling", coll=True)
    boxr(ce, "Slab", -8.3, -1.7, 3.0, 3.3, -14.0, -7.4, "ceiling")
    boxr(ce, "Well", -6.5, -3.5, 2.9, 3.4, -12.2, -9.2, "ceiling", op="2")
    # white steel trimmer beams round the well: the structure showing at the edge
    tb = group(".", "WellTrimmers")
    boxr(tb, "N", -6.7, -3.3, 2.8, 3.0, -12.4, -12.2, "steel")
    boxr(tb, "S", -6.7, -3.3, 2.8, 3.0, -9.2, -9.0, "steel")
    boxr(tb, "W", -6.7, -6.5, 2.8, 3.0, -12.2, -9.2, "steel")
    boxr(tb, "E", -3.5, -3.3, 2.8, 3.0, -12.2, -9.2, "steel")
    # the well: 3 x 3 (plan T28), plaster reveal from the ceiling to the surface, then the kerb
    wl = group(".", "Well", coll=True)
    boxr(wl, "N", -6.7, -3.3, 3.0, 6.0, -12.4, -12.2, "paint_well")
    boxr(wl, "S", -6.7, -3.3, 3.0, 6.0, -9.2, -9.0, "paint_well")
    boxr(wl, "W", -6.7, -6.5, 3.0, 6.0, -12.2, -9.2, "paint_well")
    boxr(wl, "E", -3.5, -3.3, 3.0, 6.0, -12.2, -9.2, "paint_well")
    kb = group(".", "Kerb", coll=True)            # 0.5 m solid kerb above the snow (plan §1 holes)
    boxr(kb, "N", -6.7, -3.3, 6.0, 6.5, -12.4, -12.2, "steel")
    boxr(kb, "S", -6.7, -3.3, 6.0, 6.5, -9.2, -9.0, "steel")
    boxr(kb, "W", -6.7, -6.5, 6.0, 6.5, -12.2, -9.2, "steel")
    boxr(kb, "E", -3.5, -3.3, 6.0, 6.5, -12.2, -9.2, "steel")
    boxr(kb, "Cap", -6.74, -3.26, 6.5, 6.53, -12.44, -8.96, "steel")
    boxr(kb, "CapHole", -6.5, -3.5, 6.4, 6.6, -12.2, -9.2, "steel", op="2")
    # glazed lantern: vertical glazing 6.53..6.95, low gable roof to the ridge at +1.2 (7.2)
    ln = group(".", "LanternFrame")
    x0, x1, z0, z1 = -6.62, -3.38, -12.32, -9.08
    for i, (cx, cz) in enumerate(((x0, z0), (x1, z0), (x0, z1), (x1, z1))):
        boxc(ln, "Post%d" % i, (cx, 6.74, cz), (0.06, 0.42, 0.06), "steel")
    for i, xx in enumerate((-5.54, -4.46)):
        boxc(ln, "MullN%d" % i, (xx, 6.74, z0), (0.04, 0.42, 0.05), "steel")
        boxc(ln, "MullS%d" % i, (xx, 6.74, z1), (0.04, 0.42, 0.05), "steel")
    for i, zz in enumerate((-11.24, -10.16)):
        boxc(ln, "MullW%d" % i, (x0, 6.74, zz), (0.05, 0.42, 0.04), "steel")
        boxc(ln, "MullE%d" % i, (x1, 6.74, zz), (0.05, 0.42, 0.04), "steel")
    boxr(ln, "EaveN", x0 - 0.04, x1 + 0.04, 6.93, 6.98, z0 - 0.04, z0 + 0.04, "steel")
    boxr(ln, "EaveS", x0 - 0.04, x1 + 0.04, 6.93, 6.98, z1 - 0.04, z1 + 0.04, "steel")
    boxr(ln, "EaveW", x0 - 0.04, x0 + 0.04, 6.93, 6.98, z0, z1, "steel")
    boxr(ln, "EaveE", x1 - 0.04, x1 + 0.04, 6.93, 6.98, z0, z1, "steel")
    boxr(ln, "Ridge", x0 - 0.04, x1 + 0.04, 7.15, 7.22, -10.74, -10.66, "steel")
    rise, half = 0.22, (z1 - z0) / 2
    pitch = math.degrees(math.atan2(rise, half))
    slope = math.hypot(rise, half)
    for i, xx in enumerate((x0, -5.54, -4.46, x1)):
        for side, zc, sg in (("N", (z0 + -10.7) / 2, -1), ("S", (z1 + -10.7) / 2, 1)):
            boxc(ln, "Rafter%s%d" % (side, i), (xx, 6.96 + rise / 2 + 0.02, zc), (0.045, 0.05, slope),
                 "steel", rot=(sg * pitch, 0, 0))
    gl = S.node("LanternGlass", "CSGCombiner3D", ".", props=[("cast_shadow", "0")])
    GLASS = "lantern_glass"
    boxr(gl, "N", x0, x1, 6.53, 6.95, z0 - 0.005, z0 + 0.005, GLASS)
    boxr(gl, "S", x0, x1, 6.53, 6.95, z1 - 0.005, z1 + 0.005, GLASS)
    boxr(gl, "W", x0 - 0.005, x0 + 0.005, 6.53, 6.95, z0, z1, GLASS)
    boxr(gl, "E", x1 - 0.005, x1 + 0.005, 6.53, 6.95, z0, z1, GLASS)
    boxc(gl, "RoofN", (-5.0, 6.96 + rise / 2 + 0.045, (z0 + -10.7) / 2), (x1 - x0, 0.01, slope), GLASS, rot=(-pitch, 0, 0))
    boxc(gl, "RoofS", (-5.0, 6.96 + rise / 2 + 0.045, (z1 + -10.7) / 2), (x1 - x0, 0.01, slope), GLASS, rot=(pitch, 0, 0))
    for nm, zc, rx, m in (("SnowN", (z0 + -10.7) / 2, -pitch, "glass_snow_n"), ("SnowS", (z1 + -10.7) / 2, pitch, "glass_snow")):
        S.node("LanternSnow" + nm[-1], "MeshInstance3D", ".", props=[
            ("position", V(-5.0, 6.96 + rise / 2 + 0.045 + 0.008, zc)), ("rotation_degrees", V(rx, 0, 0)),
            ("cast_shadow", "0"), ("mesh", S.sub("PlaneMesh", [("size", "Vector2(%s, %s)" % (f(x1 - x0), f(slope)))])),
            ("material_override", mat(m))])
    for nm, xx in (("GableW", x0), ("GableE", x1)):
        S.node(nm, "CSGPolygon3D", gl, props=[
            ("position", V(xx - 0.005, 0, 0)), ("rotation_degrees", V(0, -90, 0)),
            ("polygon", "PackedVector2Array(%s)" % ", ".join(f(v) for v in (
                z0, 6.95, z1, 6.95, -10.7, 6.95 + rise + 0.03))),
            ("depth", "0.01"), ("material", mat(GLASS))])
    # obstruction beacon on the wing's highest point: the shaft-top enclosure's north-east roof corner
    # (roof top y 9.5 = master +3.5; the lantern ridge is only +1.2)
    S.node("ShaftBeacon", None, ".", instance=S.E("res://places/arctic-station/props/fr_beacon.tscn"),
           props=[("position", V(7.12, 9.62, -12.82))])
    # a lip of snow lying on the kerb cap's north side (drift settles against it)
    boxr(".", "KerbSnow", -6.78, -3.22, 6.53, 6.58, -12.5, -12.36, "snowlit")
    # daylight down the well: follows the Weather (l1_skylight.gd). Shadowed, so the well walls and
    # the lantern frame shape the pool on the lounge floor.
    skl = S.node("SkyLight", "Node3D", ".", props=[("position", V(-5.0, 7.4, -10.7)),
                                                  ("script", S.E("res://places/arctic-station/props/l1_skylight.gd")),
                                                  ("glass", mat("lantern_glass")),
                                                  ("panes", "[%s, %s, %s, %s]" % (mat("window_storm"), mat("window_storm_wide"),
                                                                                  mat("glass_snow"), mat("glass_snow_n")))])
    # night only (metadata `night`: energy follows 1 - daylight): the lamp-lit room's glow rising up the well,
    # so the lantern frame and the snow on it still read from outside and below at night
    S.node("NightGlow", "OmniLight3D", skl, props=[
        ("position", V(0, -0.85, 0)), ("light_color", C(1.0, 0.82, 0.62)), ("light_energy", "0.35"),
        ("light_specular", "0"), ("omni_range", "2.6"), ("omni_attenuation", "1.0"), ("metadata/night", "true")])
    S.node("Down", "SpotLight3D", skl, props=[
        # far above (y 30), for the storm's sky (soft: blur 4): a light just over the lantern lets its ridge and rafters
        # shade the whole cone; from 22 m up they cast thin glazing-bar shadows instead.
        ("position", V(0, 22.6, 0)),
        ("rotation_degrees", V(-90, 0, 0)), ("light_color", C(0.84, 0.87, 0.93)), ("light_energy", "6.5"),
        ("shadow_enabled", "true"), ("shadow_blur", "4.0"), ("shadow_bias", "0.04"),
        ("light_specular", "0.25"), ("light_volumetric_fog_energy", "0.5"), ("spot_range", "36.0"),
        ("spot_attenuation", "0.15"), ("spot_angle", "4.6"), ("spot_angle_attenuation", "0.5")])
    S.node("WellBounce", "OmniLight3D", skl, props=[
        ("position", V(0, -5.6, 0)), ("light_color", C(0.82, 0.86, 0.94)), ("light_energy", "0.12"),
        ("light_specular", "0"), ("omni_range", "5.0"), ("omni_attenuation", "1.2")])
    S.node("ShaftGlow", "OmniLight3D", skl, props=[
        ("position", V(0, -2.6, 0)), ("light_color", C(0.86, 0.9, 1.0)), ("light_energy", "0.7"),
        ("light_specular", "0"), ("omni_range", "2.6"), ("omni_attenuation", "1.0")])
    # furniture: one sitting group on the rug under the well (sofa facing east, armchair facing it,
    # low table between), a tall bookcase on the west wall behind the sofa, a desk corner by the door
    boxr(".", "Rug", -6.5, -3.5, 0, 0.012, -12.0, -9.5, "rug_oat")
    model(".", "Sofa", "res://assets/library/models/arctic_sofa/arctic_sofa.gltf", (-6.6, 0.4, -10.75),
          yaw=90, scale=2.3)
    S.node("SofaShadow", "Decal", ".", props=[("position", V(-6.6, 0.1, -10.75)), ("size", V(1.1, 0.3, 2.4)),
           ("texture_albedo", S.E("res://places/arctic-station/art/l1_contact_shadow.png")),
           ("upper_fade", "0.3"), ("lower_fade", "0.3")])
    solid(".", "SofaSolid", (-6.6, 0.41, -10.75), (0.9, 0.82, 2.3))
    S.node("Armchair", None, ".", instance=S.E("res://assets/shared/props/reading_armchair.tscn"),
           props=[("position", V(-3.3, 0, -11.2)), ("rotation_degrees", V(0, 100, 0))])
    model(".", "SideTable", "res://assets/library/models/side_table_01/side_table_01.gltf", (-3.3, 0, -12.2))
    solid(".", "SideTableSolid", (-3.3, 0.27, -12.2), (0.55, 0.55, 0.45))
    S.node("Mug", None, ".", instance=S.E("res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf"),
           props=[("position", V(-3.18, 0.553 - 0.282 * 0.006, -12.1)), ("scale", V(0.006, 0.006, 0.006))])
    S.node("ChairBook", None, ".", instance=S.E("res://assets/shared/props/book_face_down.tscn"),
           props=[("position", V(-3.38, 0.553, -12.28)), ("rotation_degrees", V(0, 20, 0))])
    ct = group(".", "CoffeeTable", coll=True)
    boxc(ct, "Top", (-4.95, 0.415, -10.75), (0.62, 0.05, 1.08), "oakf")
    for i, (dx, dz) in enumerate(((-0.25, -0.48), (0.25, -0.48), (-0.25, 0.48), (0.25, 0.48))):
        boxc(ct, "Leg%d" % i, (-4.95 + dx, 0.195, -10.75 + dz), (0.075, 0.39, 0.075), "oakf")
    boxc(ct, "Shelf", (-4.95, 0.1, -10.75), (0.5, 0.03, 0.9), "oakf")
    boxc(ct, "ApronN", (-4.95, 0.365, -11.25), (0.45, 0.06, 0.03), "oakf")
    boxc(ct, "ApronS", (-4.95, 0.365, -10.25), (0.45, 0.06, 0.03), "oakf")
    S.node("TableBook", None, ".", instance=S.E("res://assets/shared/props/book_face_down.tscn"),
           props=[("position", V(-4.98, 0.44, -10.95)), ("rotation_degrees", V(0, 78, 0))])
    S.node("TableMug", None, ".", instance=S.E("res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf"),
           props=[("position", V(-4.84, 0.44 - 0.282 * 0.006, -10.4)), ("scale", V(0.006, 0.006, 0.006))])
    # lived in: yesterday's paper on the table, magazines and a box game on the shelf below, a throw on
    # the sofa, slippers kicked off by it, a stack of books by the armchair
    boxc(".", "Paper", (-5.05, 0.443, -10.48), (0.3, 0.004, 0.42), "paper", rot=(0, 14, 0))
    for i, (yy, dz, rr, m) in enumerate(((0.12, -0.2, 6, "rug_navy"), (0.128, -0.17, -9, "paper"), (0.136, 0.25, 3, "curtain"))):
        boxc(".", "UnderShelf%d" % i, (-4.95, yy, -10.75 + dz), (0.24, 0.008, 0.32), m, rot=(0, rr, 0))
    model(".", "Throw", "res://assets/library/models/arctic_folded_textile/arctic_folded_textile.gltf",
          (-6.45, 0.47, -11.5), yaw=12, scale=1.8)
    for i, (xx, zz, yw) in enumerate(((-5.92, -11.95, 20), (-5.78, -12.08, 38))):
        sl = group(".", "Slipper%d" % i)
        boxc(sl, "Sole", (xx, 0.025, zz), (0.1, 0.03, 0.27), "dark", rot=(0, yw, 0))
        boxc(sl, "Upper", (xx, 0.06, zz), (0.095, 0.05, 0.2), "felt", rot=(0, yw, 0))
    for i, (yy, yw, b) in enumerate(((0.0, 8, "book_closed"), (0.04, -14, "book_closed"), (0.08, 3, "book_closed"))):
        S.node("FloorBook%d" % i, None, ".", instance=S.E("res://assets/shared/props/%s.tscn" % b),
               props=[("position", V(-2.62, 0.013 + yy, -10.55)), ("rotation_degrees", V(0, yw, 0))])
    # reading lamp at the sofa's north end
    fl_ = group(".", "FloorLamp", coll=True)
    cyl(fl_, "Base", (-6.75, 0.012, -12.4), 0.16, 0.024, "dark", sides=20)
    cyl(fl_, "Pole", (-6.75, 0.7, -12.4), 0.011, 1.36, "galv", sides=8)
    fixture(".", "FloorLampLight", (-6.75, 1.48, -12.4), groups=["l1_lounge"], kind='"lamp"',
            color=(1.0, 0.82, 0.62), energy=2.4, light_range=4.2, source_glow=0.5, shadows=False)
    # tall bookcase on the west wall (books face +X into the room)
    S.node("LoungeBookcase", "Node3D", ".", props=[
        ("position", V(-7.68, 0, -9.25)), ("rotation_degrees", V(0, 90, 0)),
        ("script", S.E("res://core/kit/shelf_run.gd")), ("length", "2.85"),
        ("height", "2.0"), ("levels", "5"), ("seed", "57"), ("fill", "0.75"), ("extras_chance", "0.35"),
        ("frame_material", mat("oakf")), ("side_edge_material", mat("oakf")), ("shelf_material", mat("oakf")),
        ("edge_material", mat("oakf"))])
    # low shelf on the north wall, two small pictures above it, plants either side
    S.node("LoungeShelf", "Node3D", ".", props=[
        ("position", V(-5.95, 0, -13.36)), ("script", S.E("res://core/kit/shelf_run.gd")), ("length", "1.9"),
        ("height", "0.86"), ("levels", "2"), ("seed", "41"), ("fill", "0.7"), ("extras_chance", "0.3"),
        ("frame_material", mat("oakf")), ("side_edge_material", mat("oakf")), ("shelf_material", mat("oakf")),
        ("edge_material", mat("oakf"))])
    for nm, xx, art in (("PicCoast", -5.45, "l1_pic_coast.png"), ("PicFern", -4.6, "l1_pic_fern.png")):
        g_ = group(".", nm)
        boxr(g_, "Frame", xx - 0.21, xx + 0.21, 1.2, 1.72, -13.7, -13.675, "frame")
        S.node(nm + "Picture", "MeshInstance3D", ".", props=[
            ("position", V(xx, 1.46, -13.672)),
            ("mesh", S.sub("QuadMesh", [("size", "Vector2(0.34, 0.44)")])),
            ("material_override", S.sub("StandardMaterial3D", [
                ("albedo_texture", S.E("res://places/arctic-station/art/" + art)), ("roughness", "0.75")]))])
    model(".", "PlantTall", "res://assets/library/models/potted_plant_01/potted_plant_01.gltf", (-2.5, 0, -13.2))
    cyl(".", "PlantTallSaucer", (-2.5, 0.012, -13.2), 0.27, 0.024, "dark", sides=20)
    solid(".", "PlantTallSolid", (-2.5, 0.4, -13.2), (0.6, 0.8, 0.6))
    pst = group(".", "PlantStand", coll=True)
    boxc(pst, "Block", (-6.55, 0.2275, -13.3), (0.4, 0.455, 0.4), "oakf")
    model(".", "PlantLow", "res://assets/library/models/potted_plant_02/potted_plant_02.gltf", (-6.55, 0.455, -13.3))
    # desk corner by the door (east wall): desk, chair, lamp, pinboard
    S.node("Desk", None, ".", instance=S.E("res://assets/shared/props/reading_table.tscn"),
           props=[("position", V(-2.5, 0, -9.05)), ("rotation_degrees", V(0, 90, 0))])
    S.node("DeskChair", None, ".", instance=S.E("res://assets/shared/props/reading_chair.tscn"),
           props=[("position", V(-3.2, 0, -9.0)), ("rotation_degrees", V(0, -95, 0))])
    modelw(".", "DeskLamp", "res://assets/library/models/arctic_table_lamp/arctic_table_lamp.gltf",
           (-2.3, 0.75, -9.75), offset=(-14.46, -2.20, -5.79))
    fixture(".", "DeskLight", (-2.3, 1.177, -9.75), groups=["l1_lounge"], kind='"lamp"',
            color=(1.0, 0.82, 0.62), energy=1.5, light_range=2.6, source_glow=0.5, shadows=False)
    S.node("DeskBook", None, ".", instance=S.E("res://assets/shared/props/book_closed.tscn"),
           props=[("position", V(-2.3, 0.75, -8.4)), ("rotation_degrees", V(0, 8, 0))])
    # work in progress: an open notebook, loose sheets, a pen, a mug
    dw = group(".", "DeskWork")
    boxc(dw, "NotebookL", (-2.62, 0.756, -9.13), (0.2, 0.012, 0.15), "paper", rot=(0, -6, 2))
    boxc(dw, "NotebookR", (-2.62, 0.756, -8.98), (0.2, 0.012, 0.15), "paper", rot=(0, -6, -2))
    boxc(dw, "NotebookSpine", (-2.62, 0.751, -9.055), (0.2, 0.004, 0.012), "dark", rot=(0, -6, 0))
    boxc(dw, "SheetA", (-2.36, 0.752, -9.25), (0.297, 0.003, 0.21), "paper", rot=(0, 9, 0))
    boxc(dw, "SheetB", (-2.34, 0.755, -9.2), (0.297, 0.003, 0.21), "paper", rot=(0, -4, 0))
    cyl(dw, "Pen", (-2.55, 0.759, -8.86), 0.0045, 0.14, "dark", rot=(90, 30, 0), sides=6)
    S.node("DeskMug", None, ".", instance=S.E("res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf"),
           props=[("position", V(-2.25, 0.75 - 0.282 * 0.006, -8.75)), ("scale", V(0.006, 0.006, 0.006))])
    pb = group(".", "Pinboard")
    boxr(pb, "Frame", -2.03, -2.0, 1.15, 1.85, -9.45, -8.4, "birch")
    boxr(pb, "Felt", -2.04, -2.03, 1.18, 1.82, -9.42, -8.43, "felt")
    for k, (zc, yc, w, h, rr) in enumerate(((-9.2, 1.62, 0.21, 0.28, 3), (-8.85, 1.66, 0.15, 0.21, -4),
                                             (-8.7, 1.36, 0.21, 0.15, 2), (-9.15, 1.32, 0.18, 0.18, -2))):
        boxc(pb, "Note%d" % k, (-2.044, yc, zc), (0.002, h, w), "paper", rot=(rr, 0, 0))
    # a slim convector heater on the south wall, west of the door
    ht = group(".", "Heater")
    boxr(ht, "Body", -7.4, -6.2, 0.15, 0.7, -7.8, -7.72, "steel")
    boxr(ht, "Grille", -7.36, -6.24, 0.7, 0.705, -7.79, -7.73, "dark")
    # the print on the east wall
    pr = group(".", "Print")
    boxr(pr, "Frame", -2.025, -2.0, 1.0, 2.2, -11.18, -10.22, "frame")
    S.node("Picture", "MeshInstance3D", ".", props=[
        ("position", V(-2.0265, 1.6, -10.7)), ("rotation_degrees", V(0, -90, 0)),
        ("mesh", S.sub("QuadMesh", [("size", "Vector2(0.88, 1.1)")])),
        ("material_override", S.sub("StandardMaterial3D", [
            ("albedo_texture", S.E("res://places/arctic-station/art/l1_print_meadow.png")), ("roughness", "0.7")]))])
    # lounge wall lights: two plain uplighters, on the circuit with the floor lamp
    for nm, pos, yaw in (("UplightW", (-7.985, 2.15, -8.55), -90), ("UplightE", (-2.015, 2.15, -12.6), 90)):
        fixture(".", nm, pos, (0, yaw, 0), groups=["l1_lounge"], kind='"sconce"', color=(1.0, 0.94, 0.88),
                energy=0.45, light_range=4.0, source_glow=0.5, shadows=False)
    switch("LoungeSwitch", (-3.65, 1.2, -7.725), 180, "l1_lounge")
    point_sound(".", "LanternWind", (-5.0, 5.5, -10.7), "res://assets/shared/audio/ambience/arctic_wind_muffled.ogg",
                -18, unit=2.0, maxd=12)

    # ================================================================== bedroom (domestic)
    room("Bedroom", (-1.0, 0, -2.2), (6.0, 3.0, 5.0), "paint_sage", floor="oak", ceiling="ceiling", trim="trim",
         skip="nw", footstep="wood", bb=0.12, openings=[
             ("e", -1.0, 0.9, 2.1),              # T8f (plan 0.8) to the bath (z -3.2), cased by the Room
             ("s", 0.6, 1.3, 1.45, 0.9),          # the lightbox "window" (x -0.4)
         ])
    lining(".", "BedroomLiningN", -4.0, 2.0, 0, 3.0, -4.7, -4.68, "paint_sage",
           holes=[(-1.45, -0.55, -0.1, 2.1, -4.8, -4.6)])
    lining(".", "BedroomLiningW", -4.0, -3.98, 0, 3.0, -4.68, 0.3, "paint_sage")
    bs = group(".", "BedroomSkirting")
    boxr(bs, "NW", -3.98, -1.51, 0, 0.12, -4.68, -4.662, "trim")
    boxr(bs, "NE", -0.49, 2.0, 0, 0.12, -4.68, -4.662, "trim")
    boxr(bs, "W", -3.98, -3.962, 0, 0.12, -4.662, 0.3, "trim")
    door("BedroomDoor", (-1.43, -4.73), 0, -90, 0.86, 2.07)
    door("BedBathDoor", (2.15, -3.635), -90, -100, 0.86, 2.07, start_open=False)
    # bed: birch frame, white sheets, rust duvet; one side slept in
    bed = group(".", "Bed", coll=False)
    boxr(bed, "Base", -3.95, -1.9, 0.1, 0.32, -2.5, -1.1, "oakf")
    for i, (xx, zz) in enumerate(((-3.89, -2.44), (-1.96, -2.44), (-3.89, -1.16), (-1.96, -1.16))):
        boxc(bed, "Leg%d" % i, (xx, 0.05, zz), (0.1, 0.1, 0.1), "oakf")
    boxr(bed, "Headboard", -3.98, -3.91, 0.0, 1.05, -2.58, -1.02, "oakf")
    boxr(bed, "HeadboardCap", -3.99, -3.9, 1.05, 1.09, -2.6, -1.0, "oakf")
    boxr(bed, "Mattress", -3.9, -1.93, 0.32, 0.54, -2.47, -1.13, "linen")
    boxr(bed, "Duvet", -3.3, -1.92, 0.54, 0.575, -2.5, -1.1, "duvet")
    cyl(bed, "DuvetFootRoll", (-1.92, 0.545, -1.8), 0.03, 1.4, "duvet", rot=(90, 0, 0), sides=10)
    cyl(bed, "DuvetTopRoll", (-3.3, 0.56, -1.8), 0.035, 1.4, "linen", rot=(90, 0, 0), sides=10)
    boxr(bed, "DuvetTurned", -3.3, -2.75, 0.575, 0.6, -1.72, -1.1, "duvet", rot=(0, 0, -3))
    boxr(bed, "SideDrop", -3.3, -1.92, 0.3, 0.56, -2.515, -2.495, "duvet")
    boxr(bed, "SideDropS", -3.3, -1.92, 0.3, 0.56, -1.105, -1.085, "duvet")
    solid(".", "BedSolid", (-2.93, 0.3, -1.8), (2.06, 0.6, 1.5))
    model(".", "PillowUsed", "res://assets/library/models/arctic_pillow/arctic_pillow.gltf", (-3.66, 0.54, -1.47),
          rot=(0, 97, 0), scale=0.5)
    model(".", "PillowNeat", "res://assets/library/models/arctic_pillow/arctic_pillow.gltf", (-3.68, 0.54, -2.15),
          rot=(0, 90, 0), scale=0.5)
    for nm, zz in (("BedsideN", -2.85), ("BedsideS", -0.75)):
        model(".", nm, "res://assets/library/models/side_table_01/side_table_01.gltf", (-3.68, 0, zz))
        solid(".", nm + "Solid", (-3.68, 0.27, zz), (0.5, 0.55, 0.5))
    modelw(".", "BedsideLamp", "res://assets/library/models/arctic_table_lamp/arctic_table_lamp.gltf",
           (-3.72, 0.553, -0.62), offset=(-14.46, -2.20, -5.79))
    fixture(".", "BedsideLight", (-3.72, 0.98, -0.62), groups=["l1_bedroom_lamp"], kind='"lamp"',
            color=(1.0, 0.76, 0.52), energy=0.7, light_range=3.0, source_glow=0.5, shadows=False, clickable=True)
    S.node("BedsideBook", None, ".", instance=S.E("res://assets/shared/props/book_closed.tscn"),
           props=[("position", V(-3.6, 0.553, -0.9)), ("rotation_degrees", V(0, 74, 0))])
    cyl(".", "WaterGlass", (-3.5, 0.6, -0.72), 0.033, 0.095, "water", sides=14)
    boxr(".", "BedRug", -3.3, -1.7, 0, 0.012, -0.98, 0.02, "rug_navy")
    # wardrobe: birch carcass, painted doors, on the east wall
    wd = group(".", "Wardrobe", coll=True)
    boxr(wd, "Carcass", 1.42, 2.0, 0.0, 2.2, -2.35, -0.65, "oakf")
    boxr(wd, "DoorA", 1.405, 1.42, 0.08, 2.17, -2.33, -1.505, "door")
    boxr(wd, "DoorB", 1.405, 1.42, 0.08, 2.17, -1.495, -0.67, "door")
    boxr(wd, "PullA", 1.385, 1.405, 0.95, 1.35, -1.56, -1.54, "dark")
    boxr(wd, "PullB", 1.385, 1.405, 0.95, 1.35, -1.46, -1.44, "dark")
    # lightbox window: a diffuser panel in a real reveal, casing by the Room, a curtain each side
    fixture(".", "Lightbox", (-0.4, 1.625, 0.42), (90, 0, 0), groups=["l1_bedroom"], kind='"panel"',
            panel_size=(1.3, 1.45), color=(0.88, 0.93, 1.0), energy=1.0, light_range=6.5, source_glow=0.07,
            shadows=False)
    S.node("LightboxDiffuser", "MeshInstance3D", ".", props=[("position", V(-0.4, 1.625, 0.3925)),
           ("rotation_degrees", V(0, 180, 0)), ("cast_shadow", "0"),
           ("mesh", S.sub("QuadMesh", [("size", "Vector2(1.3, 1.45)")])), ("material_override", mat("window_storm"))])
    lw = group(".", "LightboxBars")
    boxr(lw, "Mullion", -0.425, -0.375, 0.9, 2.35, 0.36, 0.39, "mullion")
    boxr(lw, "Transom", -1.05, 0.25, 1.88, 1.92, 0.36, 0.39, "mullion")
    cu = group(".", "Curtains")
    tube(cu, "Rod", (-1.55, 2.5, 0.22), (0.75, 2.5, 0.22), 0.012, "dark")
    boxr(cu, "Left", -1.55, -1.12, 0.62, 2.48, 0.17, 0.27, "curtain")
    boxr(cu, "Right", 0.32, 0.75, 0.62, 2.48, 0.17, 0.27, "curtain")
    for i, xx in enumerate((-1.45, -1.25, 0.42, 0.62)):
        cyl(cu, "Fold%d" % i, (xx, 1.55, 0.17), 0.05, 1.86, "curtain", sides=8)
    S.node("WindowChair", None, ".", instance=S.E("res://assets/shared/props/reading_armchair.tscn"),
           props=[("position", V(0.9, 0, -0.42)), ("rotation_degrees", V(0, 35, 0))])
    model(".", "Jumper", "res://assets/library/models/arctic_folded_textile/arctic_folded_textile.gltf",
          (0.92, 0.47, -0.4), yaw=50, scale=1.6)
    # lived in: slippers on the rug, a stack of books on the floor by the bed
    for i, (xx, zz, yw) in enumerate(((-2.55, -0.55, -70), (-2.4, -0.42, -95))):
        sl = group(".", "BedSlipper%d" % i)
        boxc(sl, "Sole", (xx, 0.037, zz), (0.1, 0.03, 0.27), "dark", rot=(0, yw, 0))
        boxc(sl, "Upper", (xx, 0.072, zz), (0.095, 0.05, 0.2), "felt", rot=(0, yw, 0))
    for i, (yy, yw) in enumerate(((0.0, 4), (0.04, -11), (0.08, 17), (0.12, -3))):
        S.node("BedFloorBook%d" % i, None, ".", instance=S.E("res://assets/shared/props/book_closed.tscn"),
               props=[("position", V(-3.72, yy, -3.4)), ("rotation_degrees", V(0, yw, 0))])
    fixture(".", "BedroomCeiling", (-1.0, 3.0, -2.2), groups=["l1_bedroom"], kind='"dome"', color=(1.0, 0.92, 0.82),
            energy=1.3, light_range=6.0, dome_diameter=0.38, shadows=True)
    switch("BedroomSwitch", (-0.25, 1.2, -4.675), 0, "l1_bedroom")

    # ================================================================== bathroom (domestic, tiled)
    room("Bath", (3.2, 0, -2.7), (1.8, 2.6, 4.0), "tile_wall", floor="tile_floor", ceiling="ceiling", skip="nw",
         footstep="tile")
    lining(".", "BathLiningN", 2.3, 4.1, 0, 2.6, -4.7, -4.68, "tile_wall", holes=[(2.75, 3.65, -0.1, 2.1, -4.8, -4.6)])
    lining(".", "BathLiningW", 2.3, 2.32, 0, 2.6, -4.68, -0.7, "tile_wall", holes=[(2.2, 2.4, -0.1, 2.1, -3.65, -2.75)])
    door("BathDoor", (2.765, -4.73), 0, -100, 0.86, 2.07)
    bt = group(".", "BathFittings", coll=True)
    # basin + mirror cabinet (east wall)
    boxr(bt, "Basin", 3.66, 4.1, 0.7, 0.86, -3.55, -3.05, "ceramic")
    boxr(bt, "Bowl", 3.72, 4.02, 0.74, 0.9, -3.48, -3.12, "ceramic", op="2")
    boxr(bt, "Cabinet", 3.96, 4.1, 1.25, 1.95, -3.6, -3.0, "trim")
    boxr(bt, "Mirror", 3.955, 3.962, 1.28, 1.92, -3.57, -3.03, "mirror")
    cyl(bt, "Tap", (4.03, 0.93, -3.3), 0.014, 0.12, "chrome", sides=10)
    boxr(bt, "Spout", 3.94, 4.04, 0.97, 0.99, -3.31, -3.29, "chrome")
    # WC
    boxr(bt, "Cistern", 3.92, 4.1, 0.38, 0.86, -2.56, -2.08, "ceramic")
    boxr(bt, "Pan", 3.45, 3.95, 0.0, 0.4, -2.5, -2.14, "ceramic")
    boxr(bt, "Seat", 3.42, 3.95, 0.4, 0.43, -2.52, -2.12, "ceramic")
    boxr(bt, "Flush", 4.0, 4.06, 0.86, 0.875, -2.36, -2.28, "chrome")
    # shower at the far (south) end
    boxr(bt, "Tray", 2.32, 4.1, 0.0, 0.04, -1.9, -0.7, "ceramic")
    boxr(bt, "Riser", 3.17, 3.2, 1.0, 2.05, -0.73, -0.7, "chrome")
    boxr(bt, "Mixer", 3.12, 3.28, 1.0, 1.12, -0.76, -0.7, "chrome")
    boxr(bt, "Shelf", 2.32, 2.5, 1.3, 1.32, -1.4, -0.9, "chrome")
    sg = group(".", "ShowerScreen", coll=True)
    boxr(sg, "Glass", 2.32, 3.32, 0.04, 2.04, -1.905, -1.895, "glass")
    boxr(sg, "Rail", 2.32, 3.32, 2.04, 2.06, -1.91, -1.89, "chrome")
    boxr(sg, "Edge", 3.31, 3.33, 0.04, 2.06, -1.91, -1.89, "chrome")
    cyl(".", "ShowerHead", (3.185, 2.06, -0.82), 0.06, 0.02, "chrome", sides=16)
    cyl(".", "BottleA", (2.37, 1.42, -1.25), 0.03, 0.2, "towel", sides=10)
    cyl(".", "BottleB", (2.37, 1.39, -1.05), 0.028, 0.14, "ceramic", sides=10)
    tw = group(".", "TowelRail")
    tube(tw, "Bar", (2.38, 1.12, -2.65), (2.38, 1.12, -1.95), 0.011, "chrome")
    boxr(tw, "BracketA", 2.32, 2.38, 1.11, 1.13, -2.67, -2.63, "chrome")
    boxr(tw, "BracketB", 2.32, 2.38, 1.11, 1.13, -1.97, -1.93, "chrome")
    boxr(tw, "Towel", 2.355, 2.405, 0.55, 1.135, -2.6, -2.02, "towel")
    boxr(".", "BathMat", 2.5, 3.3, 0, 0.012, -2.5, -2.0, "linen")
    fixture(".", "BathCeiling", (3.2, 2.6, -2.8), groups=["l1_bath"], kind='"dome"', color=(1.0, 0.95, 0.9),
            energy=1.0, light_range=4.0, dome_diameter=0.3, shadows=True)
    switch("BathSwitch", (3.85, 1.2, -4.675), 0, "l1_bath")

    # ================================================================== gym (station)
    room("Gym", (-8.15, 0, -1.7), (7.7, 3.2, 6.0), "panel", floor="rubber", ceiling="ceiling", trim="skirting",
         skip="n", footstep="carpet", openings=[("s", -0.65, 1.6, 1.0, 1.25, False)])   # lightbox x -8.8, y 1.25..2.25
    # birch-ply wall protection to 1.15 m (gym walls take knocks; it also stops the room being all white)
    gp = group(".", "GymPly")
    boxr(gp, "S", -12.0, -4.3, 0.0, 1.15, 1.282, 1.3, "birch")
    boxr(gp, "W", -12.0, -11.982, 0.0, 1.15, -4.7, 1.3, "birch")
    lining(gp, "N", -12.0, -4.3, 0.0, 1.15, -4.7, -4.682, "birch", holes=[(-8.6, -7.4, -0.1, 1.3, -4.8, -4.6)])
    boxr(gp, "CapS", -12.0, -4.3, 1.15, 1.17, 1.27, 1.3, "trim")
    boxr(gp, "CapW", -12.0, -11.97, 1.15, 1.17, -4.7, 1.3, "trim")
    gf = group(".", "GymFelt")
    boxr(gf, "E", -4.325, -4.3, 0.4, 2.6, -3.9, -0.4, "felt")
    boxr(gf, "W", -12.0, -11.975, 0.4, 2.6, 0.0, 1.1, "felt")
    lb2 = group(".", "GymLightboxFrame")
    boxr(lb2, "Face", -9.66, -7.94, 1.19, 2.31, 1.26, 1.31, "steel")
    boxr(lb2, "FaceHole", -9.6, -8.0, 1.25, 2.25, 1.2, 1.4, "steel", op="2")
    boxr(lb2, "RevealW", -9.6, -9.585, 1.25, 2.25, 1.3, 1.46, "steel")
    boxr(lb2, "RevealE", -8.015, -8.0, 1.25, 2.25, 1.3, 1.46, "steel")
    boxr(lb2, "RevealHead", -9.6, -8.0, 2.235, 2.25, 1.3, 1.46, "steel")
    boxr(lb2, "RevealSill", -9.6, -8.0, 1.25, 1.265, 1.3, 1.46, "steel")
    boxr(lb2, "Mullion", -8.82, -8.78, 1.25, 2.25, 1.4, 1.432, "mullion")
    fixture(".", "GymLightbox", (-8.8, 1.75, 1.46), (90, 0, 0), groups=["l1_gym"], kind='"panel"',
            panel_size=(1.6, 1.0), color=(0.88, 0.93, 1.0), energy=1.0, light_range=7.0, source_glow=0.07, shadows=False)
    S.node("GymLightboxDiffuser", "MeshInstance3D", ".", props=[("position", V(-8.8, 1.75, 1.4355)),
           ("rotation_degrees", V(0, 180, 0)), ("cast_shadow", "0"),
           ("mesh", S.sub("QuadMesh", [("size", "Vector2(1.6, 1.0)")])), ("material_override", mat("window_storm_wide"))])
    modelw(".", "Treadmill", "res://assets/library/models/arctic_treadmill/arctic_treadmill.gltf",
           (-9.9, 0.0, -0.3), yaw=180, scale=0.009, offset=(3.15, 0, -16.51))
    solid(".", "TreadmillSolid", (-9.9, 0.65, -0.3), (0.9, 1.3, 2.1))
    model(".", "Bike", "res://assets/library/models/arctic_exercise_bike/arctic_exercise_bike.gltf",
          (-7.5, 0.0, 0.0), yaw=90, scale=40.0)
    solid(".", "BikeSolid", (-7.5, 0.55, 0.0), (0.6, 1.1, 1.1))
    modelw(".", "Bench", "res://assets/library/models/arctic_gym_bench/arctic_gym_bench.gltf", (-10.8, 0, -2.6),
           offset=(9.34, 0, 1.93))
    solid(".", "BenchSolid", (-10.8, 0.25, -2.6), (0.5, 0.5, 1.3))
    for i, (zz, sc) in enumerate(((-4.2, 0.05), (-3.85, 0.045), (-3.55, 0.04))):
        model(".", "Kettlebell%d" % i, "res://assets/library/models/arctic_kettlebell/arctic_kettlebell.gltf",
              (-11.72, 0, zz), yaw=10 * i, scale=sc)
    model(".", "YogaMat", "res://assets/library/models/arctic_yoga_mat/arctic_yoga_mat.gltf", (-5.3, 0, -1.6),
          scale=0.024)
    mi = group(".", "GymMirror")
    boxr(mi, "Frame", -11.982, -11.965, 0.28, 2.12, -3.0, -1.0, "steel")
    boxr(mi, "Glass", -11.965, -11.958, 0.3, 2.1, -2.98, -1.02, "mirror")
    for i, x in enumerate((-10.3, -6.2)):
        fixture(".", "GymPanel%d" % i, (x, 3.2, -1.7), groups=["l1_gym"], kind='"panel"', panel_size=(0.6, 1.2),
                color=(1.0, 0.98, 0.95), energy=1.1, light_range=6.0, source_glow=0.3, shadows=(i == 0))
    S.node("GymPoster", "MeshInstance3D", ".", props=[
        ("position", V(-6.1, 1.62, 1.292)), ("rotation_degrees", V(0, 180, 0)),
        ("mesh", S.sub("QuadMesh", [("size", "Vector2(0.42, 0.63)")])),
        ("material_override", S.sub("StandardMaterial3D", [
            ("albedo_texture", S.E("res://places/arctic-station/art/l1_poster_stretch.png")), ("roughness", "0.45")]))])
    switch("GymSwitch", (-7.15, 1.2, -4.695), 0, "l1_gym")

    # ================================================================== pantry / stores (station)
    room("Pantry", (2.65, 0, -9.2), (2.3, 2.6, 3.0), "panel", floor="lino", ceiling="ceiling", trim="skirting",
         skip="sw", footstep="linoleum")
    boxr(".", "PantryLiningW", 1.5, 1.53, 0, 2.6, -11.0, -7.7, "panel", coll=True)
    door("PantryDoor", (3.08, -7.67), 180, -90, 0.86, 2.07)
    shelves = group(".", "PantryShelving", coll=True)
    boards = (0.14, 0.55, 0.96, 1.37, 1.78)
    tins, packs = [], []
    import random
    rnd = random.Random(7)
    palette = [(0.62, 0.16, 0.12), (0.85, 0.7, 0.25), (0.25, 0.42, 0.3), (0.86, 0.85, 0.8), (0.2, 0.3, 0.5),
               (0.7, 0.35, 0.15), (0.55, 0.55, 0.52)]
    for side, xf, xb in (("W", 1.53, 1.98), ("E", 3.8, 3.35)):
        for u, (za, zb) in enumerate(((-10.02, -8.94), (-8.92, -7.84))):
            nm = "%s%d" % (side, u)
            for j, (pz0, pz1) in enumerate(((za, za + 0.025), (zb - 0.025, zb))):
                for k2, (px0, px1) in enumerate(((min(xf, xb), min(xf, xb) + 0.025), (max(xf, xb) - 0.025, max(xf, xb)))):
                    boxr(shelves, "Post%s_%d%d" % (nm, j, k2), px0, px1, 0, 1.95, pz0, pz1, "galv")
            for bi, by in enumerate(boards):
                boxr(shelves, "Board%s_%d" % (nm, bi), min(xf, xb), max(xf, xb), by - 0.02, by, za, zb, "galv")
            # contents
            for bi, by in enumerate(boards[1:4]):
                if rnd.random() < 0.15: continue
                kind = rnd.choice(("tins", "tins", "packs"))
                z = za + 0.06
                while z < zb - 0.08:
                    col = rnd.choice(palette)
                    if kind == "tins":
                        for dx in (0.1, 0.2):
                            x = xf + (dx if side == "W" else -dx)
                            if rnd.random() < 0.85:
                                tins.append((x, by + 0.055, z, rnd.uniform(0, 360), col))
                                if rnd.random() < 0.3:
                                    tins.append((x, by + 0.165, z, rnd.uniform(0, 360), col))
                        z += 0.092
                    else:
                        x = xf + (0.17 if side == "W" else -0.17)
                        packs.append((x, by + 0.12, z + 0.04, 90 + rnd.uniform(-4, 4), col))
                        z += 0.1
                    if rnd.random() < 0.08: z += 0.15
            # sacks on the bottom board, boxes on top
            if u == 0:
                boxr(".", "Sack%s" % nm, min(xf, xb) + 0.03, max(xf, xb) - 0.03, 0.14, 0.4, za + 0.1, za + 0.62,
                     "sack", rot=(0, 3, 0))
                boxr(".", "Sack%sB" % nm, min(xf, xb) + 0.05, max(xf, xb) - 0.05, 0.14, 0.36, za + 0.66, zb - 0.12,
                     "sack", rot=(0, -4, 0))
            else:
                model(".", "Crate%s" % nm, "res://assets/library/models/plastic_crate_02/plastic_crate_02.gltf",
                      ((xf + xb) / 2, 0.14, (za + zb) / 2), yaw=90)
            model(".", "Box%s" % nm, "res://assets/library/models/cardboard_box_01/cardboard_box_01.gltf",
                  ((xf + xb) / 2, 1.78, (za + zb) / 2 + rnd.uniform(-0.15, 0.15)), yaw=90 + rnd.uniform(-6, 6))
    multimesh(".", "Tins", "CylinderMesh", [("top_radius", "0.042"), ("bottom_radius", "0.042"), ("height", "0.11"),
                                            ("radial_segments", "12"), ("rings", "1")], tins, "tin")
    multimesh(".", "Packets", "BoxMesh", [("size", V(0.07, 0.24, 0.16))], packs, "tin")
    fz = group(".", "Freezer", coll=True)
    boxr(fz, "Body", 2.1, 3.2, 0.06, 0.84, -10.69, -10.06, "enamel")
    boxr(fz, "Lid", 2.09, 3.21, 0.84, 0.9, -10.7, -10.05, "enamel")
    boxr(fz, "Handle", 2.4, 2.9, 0.82, 0.86, -10.07, -10.04, "dark")
    boxr(fz, "Plinth", 2.12, 3.18, 0.0, 0.06, -10.66, -10.1, "dark")
    point_sound(".", "FreezerHum", (2.65, 0.4, -10.4), "res://assets/shared/audio/ambience/arctic_fridge_hum.ogg",
                -20, unit=1.0, maxd=8)
    fixture(".", "PantryDome", (2.65, 2.6, -9.2), groups=["l1_pantry"], kind='"dome"', color=(1.0, 0.97, 0.93),
            energy=1.2, light_range=4.5, dome_diameter=0.3, shadows=True)
    switch("PantrySwitch", (1.85, 1.2, -7.705), 180, "l1_pantry")

    # ================================================================== L-1 -> L-2 stair (S2, plan §4.3)
    room("StairL2", (-15.1, -3.5, -6.2), (5.6, 6.5, 1.2), "concrete", floor="concrete", ceiling="concrete",
         skip="ew", footstep="concrete")
    S.node("StairS2", "Node3D", ".", props=[
        ("position", V(-17.9, -3.5, -6.2)), ("rotation_degrees", V(0, -90, 0)),
        ("script", S.E("res://core/kit/stairs.gd")), ("rise", "3.5"), ("run", "5.6"), ("width", "1.2"),
        ("step_height", "0.175"), ("material", mat("concrete")), ("footstep", '"concrete"')])
    # closes the enclosure's west end above the L-2 hallway's ceiling slab (master -6.4 .. -3.0 + slab)
    boxr(".", "StairWestCloser", -18.2, -17.9, -0.4, 3.3, -7.1, -5.3, "concrete", coll=True)
    s2 = group(".", "StairNosings")
    for i in range(20):
        x = -17.9 + 0.28 * i
        y = -3.5 + 0.175 * (i + 1)
        boxr(s2, "N%d" % i, x, x + 0.04, y - 0.004, y + 0.003, -6.8, -5.6, "galv")
    hr2 = group(".", "StairHandrails")
    for nm, zz, zw in (("N", -6.74, -6.8), ("S", -5.66, -5.6)):
        tube(hr2, "Rail" + nm, (-17.9, -3.5 + 0.9, zz), (-12.3, 0.9, zz), 0.021, "galv")
        for i, x in enumerate((-17.0, -15.1, -13.2)):
            y = -3.5 + (x + 17.9) / 5.6 * 3.5 + 0.9
            boxr(hr2, "Br%s%d" % (nm, i), x - 0.02, x + 0.02, y - 0.08, y - 0.02, min(zz, zw), max(zz, zw), "galv")
    for nm, x, y in (("StairLampHigh", -14.0, 1.15), ("StairLampLow", -17.2, -0.95)):
        fixture(".", nm, (x, y, -6.785), (0, 180, 180), groups=["l1_stair"], kind='"sconce"', color=(1, 0.96, 0.9),
                energy=3.0, light_range=6.0, source_glow=0.45, shadows=(nm == "StairLampHigh"))
    switch("StairSwitch", (-11.995, 1.2, -5.3), 90, "l1_stair")

    # ================================================================== Indoors (weather), sound
    # every room is buried and windowless (sky_visible false: Weather drops fog, sun and snow there),
    # except the light well. The shaft top and the lounge see the sky only through portals: T5 onto the
    # commons, and the well's mouth in the lounge ceiling. storm_cast: a hint of the storm's pale grade.
    indoors("InShaftLow", (5.7, 0, -9.0), (2.6, 5.0, 7.4), False, pad_y=0)
    indoors("InShaftTop", (5.7, 5.0, -9.0), (2.6, 4.2, 7.4), False, cast=0.3,
            portals=[(-1.3, 0.7, 3.4, 1.3, 4.2, 4.0)])
    indoors("InSpine", (-3.95, 0, -6.2), (16.1, 3.0, 2.4), False, amb=0.06, cast=0.25)
    indoors("InBedroom", (-1.0, 0, -2.2), (6.0, 3.0, 5.0), False, cast=0.45, exposure=1.1, saturation=0.9)
    indoors("InBath", (3.2, 0, -2.7), (1.8, 2.6, 4.0), False)
    indoors("InGym", (-8.15, 0, -1.7), (7.7, 3.2, 6.0), False, cast=0.3)
    indoors("InPantry", (2.65, 0, -9.2), (2.3, 2.6, 3.0), False)
    indoors("InStairL2", (-15.1, -3.5, -6.2), (5.6, 6.5, 1.2), False)
    indoors("InLounge", (-5.0, 0, -10.7), (6.0, 3.0, 6.0), False, 0.0, amb=0.11, cast=0.2, pad_y=0, exposure=1.15, saturation=0.85,
            portals=[(-1.5, 2.7, -1.5, 1.5, 3.1, 1.5)])
    indoors("InWell", (-5.0, 3.0, -10.7), (3.0, 3.9, 3.0), True, 0.8, pad=0.15, pad_y=0)
    # buried meshes onto render layer 20 so the Weather sun skips them (lantern and kerb stay)
    S.node("Underground", "Node3D", ".", props=[("script", S.E("res://places/arctic-station/props/l1_underground.gd")),
                                                 ("below_y", "5.95")])
    T = "res://assets/shared/audio/ambience/"
    zone("ToneSpine", (-3.95, 1.5, -6.2), (16.1, 3.0, 2.4), T + "arctic_plant_thrum.ogg", -22)
    zone("ToneShaft", (5.7, 4.6, -9.0), (2.6, 9.2, 7.4), T + "room_tone.ogg", -23)
    zone("ToneBedroom", (-1.0, 1.5, -2.2), (6.0, 3.0, 5.0), T + "arctic_room_quiet.ogg", -22)
    zone("ToneBath", (3.2, 1.3, -2.7), (1.8, 2.6, 4.0), T + "room_tone.ogg", -22)
    zone("ToneGym", (-8.15, 1.6, -1.7), (7.7, 3.2, 6.0), T + "arctic_hvac_soft.ogg", -20)
    zone("TonePantry", (2.65, 1.3, -9.2), (2.3, 2.6, 3.0), T + "room_tone.ogg", -22)
    zone("ToneLounge", (-5.0, 1.5, -10.7), (6.0, 3.0, 6.0), T + "arctic_room_quiet.ogg", -22)
    zone("ToneStair", (-15.1, -0.25, -6.2), (5.6, 6.5, 1.2), T + "arctic_plant_thrum.ogg", -23)

    # ================================================================== markers (wing frame)
    shots = [
        ("L1ShotArrive", (4.3, 1.62, -5.95), (-11.0, 1.2, -6.5), "foot of S1: the spine west, lit doorways, lounge daylight on the right"),
        ("L1ShotSpineEast", (-11.4, 1.62, -6.1), (4.0, 1.3, -6.3), "spine from the L-2 stair end, looking back east"),
        ("L1ShotLounge", (-5.0, 1.62, -7.85), (-5.5, 0.7, -12.5), "lounge from its doorway: the daylight pool"),
        ("L1ShotLoungeUp", (-3.9, 1.62, -12.2), (-5.0, 7.2, -10.4), "looking up the light well to the lantern"),
        ("L1ShotLoungeCorner", (-2.45, 1.62, -13.3), (-6.6, 0.9, -8.7), "lounge corner: sofa, pool, doorway to the spine"),
        ("L1ShotBedroom", (-1.25, 1.62, -4.0), (-1.9, 0.8, 0.4), "bedroom from the door: bed and lightbox window"),
        ("L1ShotBedroomBack", (1.3, 1.62, -0.05), (-3.6, 1.0, -3.6), "bedroom from the window corner"),
        ("L1ShotBath", (3.2, 1.62, -4.45), (3.35, 0.9, -0.8), "bathroom from the spine door"),
        ("L1ShotGym", (-8.0, 1.62, -4.4), (-9.3, 1.1, 1.25), "gym from its doorway: treadmill facing the lightbox"),
        ("L1ShotPantry", (2.65, 1.62, -7.9), (2.65, 0.9, -10.6), "pantry from the door"),
        ("L1ShotService", (5.85, 1.62, -9.6), (7.0, 1.15, -12.05), "shaft foot: the sealed service door east"),
        ("L1ShotShaftDown", (4.95, 7.62, -5.6), (5.6, 3.2, -12.2), "top landing of S1 looking down"),
        ("L1ShotShaftUp", (5.0, 1.62, -5.7), (5.1, 4.4, -12.2), "foot of flight B looking up the shaft"),
        ("L1ShotStairL2", (-11.2, 1.62, -6.2), (-18.0, -2.4, -6.2), "spine west end, down the stair to L-2"),
        ("L1ShotLantern", (-9.6, 7.62, -15.8), (-5.0, 6.7, -10.7), "outside: the lantern in the snow"),
    ]
    for nm, pos, aim, note in shots:
        marker(nm, "shot", pos, aim, note=note)
    wps = [
        ("L1WpTopLanding", (5.0, 6.0, -5.95), 801), ("L1WpHalfLanding", (5.7, 3.0, -12.05), 802),
        ("L1WpShaftFoot", (5.6, 0, -5.95), 803), ("L1WpSpineEast", (2.0, 0, -6.2), 804),
        ("L1WpPantry", (2.65, 0, -9.4), 805), ("L1WpBath", (3.0, 0, -3.3), 806),
        ("L1WpBedroom", (0.2, 0, -1.6), 807), ("L1WpSpineMid", (-2.6, 0, -6.2), 808),
        ("L1WpLounge", (-4.3, 0, -9.0), 809), ("L1WpGym", (-8.6, 0, -2.6), 810),
        ("L1WpSpineWest", (-11.2, 0, -6.2), 811), ("L1WpStairTop", (-11.7, 0, -6.2), 1401),
    ]
    for nm, pos, o in wps:
        marker(nm, "waypoint", pos, order=o)
    S.save(WING)


# ------------------------------------------------------------------------------------ dev place

def build_dev():
    global S, M
    S = Scene("AsL1", header="""
Dev place for the Arctic Station L-1 wing. Holds only what the assembled place provides
globally (Weather, Spawn) plus stand-ins for the neighbours: a stub of the commons beyond T5, a stub
of the tunnel beyond T7, a stub of the L-2 hallway beyond T10, and flat snow with holes over the
shaft and light well. Generated by places/as-l1/l1_scene.py.
""")
    M = {"panel": "res://places/arctic-station/materials/l1_panel.tres",
         "lino": "res://places/arctic-station/materials/l1_lino.tres",
         "ceiling": "res://places/arctic-station/materials/l1_ceiling.tres",
         "oak": "res://places/arctic-station/materials/l1_oak.tres",
         "concrete": "res://places/arctic-station/materials/l1_concrete.tres",
         "snow": "res://assets/shared/materials/snow.tres",
         "plaster": "res://assets/library/textures/plastered_wall/plastered_wall.tres"}
    S.node("AsL1", "Node3D", None, props=[("script", S.E("res://core/place.gd")),
                                          ("title", '"Arctic Station: L-1 (dev)"')])
    S.node("Weather", "Node3D", ".", props=[
        ("script", S.E("res://core/kit/weather.gd")), ("state", '"blizzard"'),
        ("sound_clear", S.E("res://assets/shared/audio/ambience/arctic_wind_light.ogg")),
        ("sound_overcast_hail", S.E("res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg")),
        ("sound_blizzard", S.E("res://assets/shared/audio/ambience/arctic_blizzard_howl.ogg")),
        ("sound_night", S.E("res://assets/shared/audio/ambience/arctic_wind_light.ogg"))])
    S.node("L1", None, ".", instance=S.E("res://places/arctic-station/wings/l1.tscn"))
    S.node("Spawn", "Marker3D", ".", props=[("position", V(5.7, 6.0, -2.4)), ("script", S.E("res://core/kit/markers.gd")),
                                            ("kind", '"spawn"'), ("aim", "true"), ("aim_at", V(5.7, 6.0, -9.0))])
    # commons stub (owns the wall with T5 at x 5.7)
    room("StubCommons", (5.2, 6.0, -2.5), (4.0, 3.2, 5.0), "plaster", floor="oak", ceiling="ceiling",
         openings=[("n", 0.5, 1.1, 2.1)], footstep="wood")
    fixture(".", "StubCommonsLight", (5.2, 9.2, -2.5), kind='"dome"', energy=1.5, light_range=6.0, shadows=False)
    indoors("StubCommonsIn", (5.2, 6.0, -2.5), (4.0, 3.2, 5.0), True, 0.4)
    # tunnel stub (tunnel x -1.2..1.2, skips "s": the spine owns that wall)
    room("StubTunnel", (0.0, 0, -13.7), (2.4, 2.8, 12.0), "panel", floor="lino", ceiling="ceiling", skip="s",
         footstep="tile")
    for i, z in enumerate((-10.7, -16.7)):
        fixture(".", "StubTunnelLight%d" % i, (0, 2.8, z), kind='"panel"', panel_size=(0.3, 1.2), energy=0.8,
                light_range=5.0, shadows=False)
    indoors("StubTunnelIn", (0.0, 0, -13.7), (2.4, 2.8, 12.0), False)
    # L-2 hallway stub (cavern owns its east wall with T10 at z -6.2)
    room("StubHallL2", (-23.2, -3.5, -6.2), (10.0, 2.8, 2.0), "concrete", floor="lino", ceiling="ceiling",
         openings=[("e", 0.0, 1.2, 2.4)], footstep="tile")
    fixture(".", "StubHallLight", (-21.0, -0.7, -6.2), kind='"panel"', panel_size=(0.3, 1.2), energy=0.8,
            light_range=5.0, shadows=False)
    indoors("StubHallIn", (-23.2, -3.5, -6.2), (10.0, 2.8, 2.0), False)
    # flat snow over everything, holed for the shaft interior and the light well (Snowfield stand-in)
    g = S.node("StubSnow", "CSGCombiner3D", ".", props=[("use_collision", "true")])
    boxr(g, "Ground", -30, 30, 5.6, 5.97, -35, 15, "snow")
    boxr(g, "HoleShaft", 4.4, 7.0, 5.5, 6.1, -12.7, -5.3, "snow", op="2")
    boxr(g, "HoleWell", -6.6, -3.4, 5.5, 6.1, -12.3, -9.1, "snow", op="2")
    marker("DevWpL2", "waypoint", (-20.5, -3.5, -6.2), order=1402)
    S.save(DEV)


UNDERGROUND = '''extends Node3D
## L-1 wing helper (after wings/obs_underground.gd): once the kit nodes have built, puts every mesh of
## the wing (this node's parent) whose box lies wholly below `below_y` onto render layer 20 only, which
## the Weather sun leaves out (core/kit/weather.gd `sun_cull_mask`). `below_y` is in the PARENT's frame,
## so the same value works in the dev place and in the assembled station. Fixture lights still reach
## layer 20. No per-frame cost.

@export var below_y := 5.95
const UNDERGROUND := 1 << 19

func _ready() -> void:
	if Engine.is_editor_hint(): return
	await get_tree().process_frame
	await get_tree().process_frame
	var p := get_parent() as Node3D
	_walk(p, p.to_global(Vector3(0, below_y, 0)).y)

func _walk(n: Node, limit: float) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			var g := c as GeometryInstance3D
			var box: AABB = g.global_transform * g.get_aabb()
			if box.size != Vector3.ZERO and box.end.y < limit:
				g.layers = UNDERGROUND
		_walk(c, limit)
'''


SKYLIGHT = '''extends Node3D
## Daylight that follows the place's Weather (core/kit/weather.gd), e.g. down the L-1 light well.
## Author Light3D children for the default storm ("blizzard"); `states` scales them per weather state as
## Color(r, g, b, energy multiplier). State changes ease over `seconds`; unknown states keep the last value.
## Gusts: the light dims by up to `gust_depth` as the storm gusts. It follows the Weather's own gust
## value (sampled every 0.25 s) when the Weather has one, else drifts at random, one ease every
## gust_seconds.x..y. No per-frame script work.
@export var states: Dictionary = {
	"blizzard": Color(1.0, 1.0, 1.0, 1.0),
	"overcast_hail": Color(1.0, 1.0, 1.0, 1.35),
	"storm_dusk": Color(0.95, 0.95, 1.0, 0.55),
	"night_storm": Color(0.6, 0.72, 1.0, 0.0),
	"night": Color(0.6, 0.72, 1.0, 0.1),
	"clear": Color(1.08, 1.06, 1.02, 2.2),
}
@export var seconds := 4.0
@export_range(0.0, 0.9) var gust_depth := 0.25
@export var gust_seconds := Vector2(3.0, 10.0)
## Optional ShaderMaterial (glass_clear-style) whose tint and reflection colours follow the same colour x
## energy, so the lantern goes dark at night from inside and out (the shader is unshaded).
@export var glass: ShaderMaterial
## The glass never goes darker than this fraction (at night it still reads as a pane, not a hole).
@export var glass_floor := 0.12
## Optional unshaded StandardMaterials (lightbox storm views) whose albedo follows the energy, down to `pane_floor`.
@export var panes: Array = []
@export var pane_floor := 0.4

var _base := {}
var _k := Color(1, 1, 1, 1)
var _g := 1.0
var _tween: Tween
var _gust: Tween
var _weather: Node


func _sample_gust() -> void:
	var g = _weather.get("_gust")
	if g != null:
		_set_gust(1.0 - gust_depth * clampf(float(g), 0.0, 1.0))


func _ready() -> void:
	for c in get_children():
		if c is Light3D:
			_base[c] = [c.light_color, c.light_energy]
	_hook.call_deferred()


func _hook() -> void:
	var w := get_tree().get_first_node_in_group("weather")
	if w != null:
		w.state_changed.connect(_on_state)
		_apply(states.get(String(w.state), _k))
	else:
		_apply(_k)
	if gust_depth > 0.0:
		if w != null and w.get("_gust") != null:
			_weather = w
			var t := Timer.new()
			t.wait_time = 0.25
			t.timeout.connect(_sample_gust)
			add_child(t)
			t.start()
		else:
			_next_gust()


func _on_state(s: String) -> void:
	if not states.has(s):
		return
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_method(_apply, _k, states[s], seconds)


func _next_gust() -> void:
	_gust = create_tween()
	_gust.tween_method(_set_gust, _g, randf_range(1.0 - gust_depth, 1.0),
			randf_range(gust_seconds.x, gust_seconds.y)).set_trans(Tween.TRANS_SINE)
	_gust.finished.connect(_next_gust)


func _set_gust(g: float) -> void:
	_g = g
	_apply(_k)


func _apply(k: Color) -> void:
	_k = k
	for l: Light3D in _base:
		var b: Array = _base[l]
		var c: Color = b[0]
		if l.has_meta("night"):
			l.light_energy = float(b[1]) * clampf(1.0 - k.a, 0.0, 1.0)
			l.visible = l.light_energy > 0.002
			continue
		l.light_color = Color(c.r * k.r, c.g * k.g, c.b * k.b)
		l.light_energy = float(b[1]) * k.a * _g
		l.visible = l.light_energy > 0.002
	for m in panes:
		var sm := m as StandardMaterial3D
		if sm == null:
			continue
		if not sm.has_meta("_l1_base"):
			sm.set_meta("_l1_base", sm.albedo_color)
		var bc: Color = sm.get_meta("_l1_base")
		var e := clampf(k.a * (0.85 + 0.15 * _g), pane_floor, 1.0)
		sm.albedo_color = Color(bc.r * e, bc.g * e, bc.b * e, bc.a)
	if glass:
		var g := clampf(k.a * (0.6 + 0.4 * _g), glass_floor, 1.0)
		for pname: String in ["tint", "sky_reflect", "ground_reflect", "edge_tint"]:
			var key: String = "_glass_" + pname
			if not has_meta(key):
				var v = glass.get_shader_parameter(pname)
				if v == null:
					continue
				set_meta(key, v)
			var t: Color = get_meta(key)
			glass.set_shader_parameter(pname, Color(t.r * k.r * g, t.g * k.g * g, t.b * k.b * g, t.a))
'''


if __name__ == "__main__":
    materials()
    p = os.path.join(ROOT, "places/arctic-station/props/l1_skylight.gd")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        fh.write(SKYLIGHT)
    with open(os.path.join(ROOT, "places/arctic-station/props/l1_underground.gd"), "w") as fh:
        fh.write(UNDERGROUND)
    build_wing()
    build_dev()
    print("wrote", WING, DEV)
