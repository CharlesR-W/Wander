"""Lived-in domestic props for assets/shared/props/home/ (GAPS.md R7: photos, letters, a set table, boxes...).

Mostly wrapped models (Poly Haven CC0 and the already-credited library set) composed into ready scenes, plus
two generated pieces (open moving box, letter stack; meshkit.py OBJ in props/home/mesh/).
Poly Haven models face +Z; every scene here faces -Z (rotated 180), origin at base centre. Wall pieces:
origin at the centre of the piece ON the wall plane, the piece sticking out toward -Z (hang at y about 1.5).

Run: python3 assets/shared/props/generators/gen_home.py   (then ./wander check showroom-home)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tscn import Scene, v3, f  # noqa: E402
from meshkit import Mesh  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "shared", "props", "home")
MESH = os.path.join(OUT, "mesh")
MATD = os.path.join(OUT, "materials")
RES = "res://assets/shared/props/home"
LIB = "res://assets/library/models"


def save(name, s):
    eds = [n for n in s.nodes if n.startswith("[editable")]
    s.nodes = [n for n in s.nodes if not n.startswith("[editable")] + eds
    open(os.path.join(OUT, f"{name}.tscn"), "w").write(s.text())
    print("wrote", name)


def root(s, name, summary):
    s.node(name, "Node3D", None, metadata__summary=f'"{summary}"')


def model(s, mid, id_=None):
    return s.ext_res("PackedScene", f"{LIB}/{mid}/{mid}.gltf", id_ or mid)


def inst(s, name, ext, pos=(0, 0, 0), rot=None, scale=None, hide=(), parent="."):
    kw = dict(instance=ext, position=pos)
    if rot is not None:
        kw["rotation_degrees"] = rot
    if scale is not None:
        kw["scale"] = (scale, scale, scale)
    s.node(name, None, parent, **kw)
    path = name if parent == "." else f"{parent}/{name}"
    for h in hide:
        s.node(h.rsplit("/", 1)[-1], None, f"{path}/{h.rsplit('/', 1)[0]}" if "/" in h else path, visible=False)
    if hide:
        s.nodes.append(f'[editable path="{path}"]\n')


def box_collider(s, size, pos):
    sh = s.sub_res("BoxShape3D", "col", f"size = {v3(size)}")
    s.node("Body", "StaticBody3D", ".")
    s.node("Shape", "CollisionShape3D", "Body", position=pos, shape=sh)


def mat(name, body, ext=None):
    ext = ext or {}
    head = f'[gd_resource type="StandardMaterial3D" load_steps={len(ext) + 1} format=3]\n\n'
    head += "".join(f'[ext_resource type="Texture2D" path="{p}" id="{k}"]\n' for k, p in ext.items())
    open(os.path.join(MATD, f"{name}.tres"), "w").write(head + f'\n[resource]\nresource_name = "{name}"\n' + body.strip() + "\n")
    return f"{RES}/materials/{name}.tres"


# ------------------------------------------------------------------ wall and shelf pieces

def frames():
    s = Scene(); m = model(s, "hanging_picture_frame_03")
    root(s, "PhotoOvalWall", "Oval carved-wood frame with an old sepia photograph, wall-hung, 0.39 x 0.5 m, 2 cm deep "
         "(Poly Haven hanging_picture_frame_03). Origin on the wall plane; hang at y 1.5")
    inst(s, "Model", m, rot=(0, 180, 0))
    save("photo_oval_wall", s)

    s = Scene(); m = model(s, "fancy_picture_frame_01")
    root(s, "PaintingLandscape", "Gilt-framed oil landscape (cottage, river), wall-hung, 0.6 x 0.46 m "
         "(Poly Haven fancy_picture_frame_01). Origin on the wall plane; hang at y 1.5-1.6")
    inst(s, "Model", m, rot=(0, 180, 0))
    save("painting_landscape", s)

    s = Scene(); m = model(s, "standing_picture_frame_02")
    root(s, "PhotoStanding", "Standing white-wood photo frame (coast photograph) for a shelf or dresser, 0.22 x 0.1 x 0.27 m "
         "(Poly Haven standing_picture_frame_02). No collider")
    inst(s, "Model", m, pos=(0, 0, 0), rot=(0, 90, 0))
    save("photo_standing", s)

    s = Scene(); m = model(s, "wall_clock")
    root(s, "WallClock", "Round wall clock, white face, 0.32 m across, 5 cm deep (Poly Haven wall_clock). Origin on the wall "
         "plane; hang at y 1.9-2.1. Pair with clock_tick.ogg on an AudioStreamPlayer3D")
    inst(s, "Model", m, rot=(0, 180, 0))
    save("wall_clock", s)

    s = Scene(); m = model(s, "mantel_clock_01")
    root(s, "MantelClock", "Wooden mantel clock for a mantelpiece or dresser, 0.34 x 0.13 x 0.16 m (Poly Haven mantel_clock_01). No collider")
    inst(s, "Model", m, rot=(0, 180, 0))
    save("mantel_clock", s)


def tv():
    s = Scene(); m = model(s, "Television_01"); t = model(s, "side_table_01")
    root(s, "TvOldOnTable", "Old wood-cased television (screen off) on a small side table, 0.6 x 0.55 x 0.91 m "
         "(Poly Haven Television_01 + side_table_01); box collider")
    inst(s, "Table", t, rot=(0, 180, 0))
    inst(s, "Tv", m, pos=(0, 0.45, 0.02), rot=(0, 180, 0))
    box_collider(s, (0.6, 0.91, 0.55), (0, 0.455, 0))
    save("tv_old_on_table", s)


def boots():
    s = Scene(); m = model(s, "rubber_boots")
    root(s, "BootsPair", "Pair of green rubber wellingtons standing by a door, 0.3 x 0.27 x 0.37 m (Poly Haven rubber_boots, clean pair). No collider")
    inst(s, "Model", m, pos=(0.3, 0, 0), rot=None, hide=("rubber_boots_dirty_l", "rubber_boots_dirt_r"))
    save("boots_pair", s)
    s = Scene(); m = model(s, "rubber_boots")
    root(s, "BootsPairMuddy", "Pair of muddy rubber wellingtons, one slightly toppled, 0.35 x 0.3 x 0.37 m (Poly Haven rubber_boots, dirty pair). No collider")
    inst(s, "Model", m, pos=(-0.3, 0, 0), hide=("rubber_boots_l", "rubber_boots_r"))
    save("boots_pair_muddy", s)


# ------------------------------------------------------------------ moving boxes

def boxes():
    s = Scene(); m = model(s, "cardboard_box_01")
    root(s, "MovingBoxesStack", "Moving boxes: two taped cardboard boxes stacked plus a bigger one beside, 1.0 x 0.6 x 0.68 m "
         "(Poly Haven cardboard_box_01 x3); box collider")
    inst(s, "Box1", m, pos=(-0.2, 0, 0), rot=(0, 4, 0))
    inst(s, "Box2", m, pos=(-0.17, 0.34, 0.02), rot=(0, -9, 0), scale=0.92)
    inst(s, "Box3", m, pos=(0.33, 0, 0.04), rot=(0, 86, 0), scale=1.15)
    box_collider(s, (1.0, 0.66, 0.6), (0.05, 0.33, 0.02))
    save("moving_boxes_stack", s)

    s = Scene(); m = model(s, "cardboard_box_01")
    root(s, "MovingBox", "One taped cardboard moving box, 0.39 x 0.52 x 0.34 m (Poly Haven cardboard_box_01); box collider")
    inst(s, "Box", m)
    box_collider(s, (0.39, 0.34, 0.52), (0, 0.17, 0))
    save("moving_box", s)

    # open box with flaps (generated), a few books inside
    card = mat("cardboard", """
albedo_color = Color(0.6, 0.45, 0.29, 1)
roughness = 0.88
cull_mode = 2
""")
    inner = mat("cardboard_inner", """
albedo_color = Color(0.42, 0.31, 0.2, 1)
roughness = 0.92
cull_mode = 2
""")
    mm = Mesh(["card", "inner"])
    W, D, H, t = 0.46, 0.36, 0.34, 0.006
    # outer walls and floor
    mm.box("card", (-W / 2, 0, -D / 2), (W / 2, t, D / 2))
    mm.box("card", (-W / 2, 0, -D / 2), (W / 2, H, -D / 2 + t))
    mm.box("card", (-W / 2, 0, D / 2 - t), (W / 2, H, D / 2))
    mm.box("card", (-W / 2, 0, -D / 2), (-W / 2 + t, H, D / 2))
    mm.box("card", (W / 2 - t, 0, -D / 2), (W / 2, H, D / 2))
    # dark inner liner just inside the walls
    e = t + 0.001
    mm.quad("inner", ((-W / 2 + e, e, -D / 2 + e), (W / 2 - e, e, -D / 2 + e), (W / 2 - e, H, -D / 2 + e), (-W / 2 + e, H, -D / 2 + e)))
    mm.quad("inner", ((W / 2 - e, e, D / 2 - e), (-W / 2 + e, e, D / 2 - e), (-W / 2 + e, H, D / 2 - e), (W / 2 - e, H, D / 2 - e)))
    mm.quad("inner", ((-W / 2 + e, e, D / 2 - e), (-W / 2 + e, e, -D / 2 + e), (-W / 2 + e, H, -D / 2 + e), (-W / 2 + e, H, D / 2 - e)))
    mm.quad("inner", ((W / 2 - e, e, -D / 2 + e), (W / 2 - e, e, D / 2 - e), (W / 2 - e, H, D / 2 - e), (W / 2 - e, H, -D / 2 + e)))
    # flaps: long flaps (on the ±Z edges) half the depth, short flaps (±X edges) half the width; flopped open
    def flap(hinge_a, hinge_b, out, length, ang, sag):
        # hinge along a->b at the rim; the flap swings outward/down by ang degrees from vertical
        rows = []
        for k in range(5):
            u = k / 4
            a = math.radians(ang) * (0.8 + 0.2 * u)
            d = length * u
            off = (out[0] * d * math.sin(a), d * math.cos(a) - sag * u * u, out[2] * d * math.sin(a))
            rows.append([(hinge_a[0] + off[0], hinge_a[1] + off[1], hinge_a[2] + off[2]),
                         (hinge_b[0] + off[0], hinge_b[1] + off[1], hinge_b[2] + off[2])])
        mm.grid("card", [list(r) for r in zip(*rows)])
    flap((-W / 2, H, -D / 2), (W / 2, H, -D / 2), (0, 0, -1), D / 2, 118, 0.02)
    flap((W / 2, H, D / 2), (-W / 2, H, D / 2), (0, 0, 1), D / 2, 96, 0.0)
    flap((-W / 2, H, D / 2), (-W / 2, H, -D / 2), (-1, 0, 0), W / 2 - 0.01, 128, 0.03)
    flap((W / 2, H, -D / 2), (W / 2, H, D / 2), (1, 0, 0), W / 2 - 0.01, 104, 0.0)
    mm.write(os.path.join(MESH, "moving_box_open.obj"))
    s = Scene()
    mesh = s.ext_res("ArrayMesh", f"{RES}/mesh/moving_box_open.obj", "mesh")
    cm = s.ext_res("Material", card, "card"); im = s.ext_res("Material", inner, "inner")
    books = s.ext_res("PackedScene", "res://assets/shared/props/book_stack.tscn", "books")
    root(s, "MovingBoxOpen", "Open cardboard moving box, flaps flopped out, books inside, 0.46 x 0.36 x 0.34 m "
         f"(0.8 x 0.7 m with flaps) (generated, {mm.tris()} tris); box collider")
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh, surface_material_override__0=cm, surface_material_override__1=im)
    s.node("Books", None, ".", instance=books, position=(-0.08, 0.2, 0.0), rotation_degrees=(0, 95, 0))
    s.node("Books2", None, ".", instance=books, position=(0.12, 0.007, 0.0), rotation_degrees=(0, 80, 0))
    box_collider(s, (0.46, 0.34, 0.36), (0, 0.17, 0))
    save("moving_box_open", s)


# ------------------------------------------------------------------ tabletop sets

CUT = "Sketchfab_model/root/GLTF_SceneRootNode"
CUT_ALL = ["Fork1_low_3", "Fork2_low_0", "Spoon1_low_1", "Spoon2_low_2", "Knife1_low_5", "Knife2_low_4"]
CUT_C = {"Fork1_low_3": (-0.91, 1.87), "Knife1_low_5": (4.32, 1.78), "Spoon1_low_1": (1.28, 1.84)}
TEA_ALL = ["tea_set_01_plate_large_square_01", "tea_set_01_cup_small_01", "tea_set_01_saucer_circular_03",
           "tea_set_01_plate_large_circular_03", "tea_set_01_sugar_cup_01", "tea_set_01_teapot_01", "tea_set_01_cup_small_02",
           "tea_set_01_saucer_circular_04", "tea_set_01_sugar_cup_01_lid", "tea_set_01_teapot_01_lid"]
TEA_POS = {n: p for n, p in [("tea_set_01_cup_small_01", (0.1534, 0.0613)), ("tea_set_01_saucer_circular_04", (0.1534, -0.1887)),
                             ("tea_set_01_teapot_01", (-0.3466, 0.0613)), ("tea_set_01_teapot_01_lid", (-0.3466, 0.0613)),
                             ("tea_set_01_plate_large_circular_03", (-0.0966, -0.1887))]}


def utensil(s, name, ext, keep, at, yaw=0.0):
    sc = 0.037
    cx, cz = CUT_C[keep]
    # rotate the utensil's own offset with the yaw (instance rotates about its origin)
    a = math.radians(yaw)
    ox, oz = cx * sc, cz * sc
    rx, rz = ox * math.cos(a) + oz * math.sin(a), -ox * math.sin(a) + oz * math.cos(a)
    inst(s, name, ext, pos=(at[0] - rx, at[1] + 0.004, at[2] - rz), rot=(0, yaw, 0), scale=sc,
         hide=[f"{CUT}/{n}" for n in CUT_ALL if n != keep])


def tea_piece(s, name, ext, keep, at, extra_keep=()):
    px, pz = TEA_POS[keep]
    inst(s, name, ext, pos=(at[0] - px, at[1], at[2] - pz), hide=[n for n in TEA_ALL if n != keep and n not in extra_keep])


def table_setting():
    s = Scene()
    plate = model(s, "arctic_white_plate"); cut = model(s, "arctic_cutlery"); tea = model(s, "tea_set_01")
    root(s, "TableSettingOne", "Place setting for one on a table top: white plate, fork left, knife and spoon right, "
         "cup on saucer at top right; 0.55 x 0.35 m. Origin at the plate centre on the table surface (sitter at +Z). No collider")
    inst(s, "Plate", plate, pos=(0, 0.009, 0), scale=1.15)
    utensil(s, "Fork", cut, "Fork1_low_3", (-0.18, 0, 0.0))
    utensil(s, "Knife", cut, "Knife1_low_5", (0.175, 0, 0.0))
    utensil(s, "Spoon", cut, "Spoon1_low_1", (0.215, 0, 0.0))
    tea_piece(s, "Saucer", tea, "tea_set_01_saucer_circular_04", (0.2, 0, -0.17))
    tea_piece(s, "Cup", tea, "tea_set_01_cup_small_01", (0.2, 0.012, -0.17))
    save("table_setting_one", s)

    s = Scene(); tea2 = model(s, "tea_set_01")
    root(s, "TeaSet", "Porcelain tea set on a table: teapot, cup and saucer, sugar bowl, plate; 0.8 x 0.45 m "
         "(Poly Haven tea_set_01, laid out as shipped). No collider")
    inst(s, "Model", tea2, pos=(0.0, 0, 0.06), rot=(0, 180, 0), hide=["tea_set_01_saucer_circular_03", "tea_set_01_cup_small_02", "tea_set_01_plate_large_square_01"])
    save("tea_set", s)


def books_mug():
    s = Scene()
    books = s.ext_res("PackedScene", "res://assets/shared/props/book_stack.tscn", "books")
    openb = s.ext_res("PackedScene", "res://assets/shared/props/book_open.tscn", "open")
    mug = model(s, "arctic_white_mug")
    root(s, "BooksAndMug", "Desk still life: a stack of worn books, an open book face up and a white mug; 0.6 x 0.35 m. "
         "Origin on the table surface. No collider")
    s.node("Stack", None, ".", instance=books, position=(-0.17, 0, 0), rotation_degrees=(0, 8, 0))
    s.node("Open", None, ".", instance=openb, position=(0.12, 0, 0.04), rotation_degrees=(0, -12, 0))
    inst(s, "Mug", mug, pos=(0.0096 * 1.0 + 0.0, -0.0017, -0.13), scale=0.006)
    save("books_and_mug", s)


# ------------------------------------------------------------------ letters

def letters():
    tex = f"{RES}/art/envelopes.png"
    env = mat("envelopes", """
albedo_texture = ExtResource("t")
roughness = 0.9
""", {"t": tex})
    edge = mat("envelope_edge", """
albedo_color = Color(0.82, 0.78, 0.68, 1)
roughness = 0.9
""")
    twine = mat("twine", """
albedo_color = Color(0.55, 0.42, 0.28, 1)
roughness = 0.95
""")
    rnd = random.Random(12)
    mm = Mesh(["env", "edge", "twine"])
    W, D, T = 0.165, 0.115, 0.0024
    y = 0.0
    tops = []
    for i in range(8):
        cell = rnd.randrange(6)
        cu, cv = (cell % 3) / 3, (cell // 3) / 2
        a = math.radians(rnd.uniform(-9, 9))
        ox, oz = rnd.uniform(-0.012, 0.012), rnd.uniform(-0.01, 0.01)
        def P(x, z, yy):
            return (ox + x * math.cos(a) + z * math.sin(a), yy, oz - x * math.sin(a) + z * math.cos(a))
        c = [P(-W / 2, D / 2, y + T), P(W / 2, D / 2, y + T), P(W / 2, -D / 2, y + T), P(-W / 2, -D / 2, y + T)]
        uv = [(cu + 0.005, cv + 0.42), (cu + 0.328, cv + 0.42), (cu + 0.328, cv + 0.04), (cu + 0.005, cv + 0.04)]
        mm.raw("env", c, [(0, 1, 2), (0, 2, 3)], U=uv, smooth=False)
        lo = [P(-W / 2, D / 2, y), P(W / 2, D / 2, y), P(W / 2, -D / 2, y), P(-W / 2, -D / 2, y)]
        for k in range(4):
            k2 = (k + 1) % 4
            mm.quad("edge", (lo[k], lo[k2], c[k2], c[k]))
        y += T + 0.0004
    # twine: a loop around the bundle across X and one across Z
    Hh = y + 0.002
    for axis in (0, 1):
        path = []
        for k in range(25):
            th = 2 * math.pi * k / 24
            if axis == 0:
                path.append((0.0 + 0.004 * math.sin(3 * th), Hh / 2 + (Hh / 2 + 0.001) * math.sin(th), (D / 2 + 0.003) * math.cos(th)))
            else:
                path.append(((W / 2 + 0.003) * math.cos(th), Hh / 2 + (Hh / 2 + 0.001) * math.sin(th), 0.004 * math.sin(3 * th)))
        mm.tube("twine", path, 0.0016, sides=5, caps=False)
    mm.write(os.path.join(MESH, "letter_stack.obj"))
    s = Scene()
    mesh = s.ext_res("ArrayMesh", f"{RES}/mesh/letter_stack.obj", "mesh")
    ids = [s.ext_res("Material", p, k) for k, p in (("env", env), ("edge", edge), ("twine", twine))]
    root(s, "LetterStack", f"Bundle of 8 old envelopes (stamps, handwritten addresses) tied with twine, 0.17 x 0.12 x 0.025 m "
         f"(generated, art from wander concept --art). Origin on the surface. No collider")
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh, **{f"surface_material_override/{i}": m for i, m in enumerate(ids)})
    save("letter_stack", s)

    # a few loose letters fanned out (one envelope each)
    mm = Mesh(["env", "edge"])
    for i, (x, z, rot, cell) in enumerate(((-0.08, 0.02, 14, 1), (0.03, -0.03, -6, 3), (0.12, 0.05, 31, 5))):
        a = math.radians(rot); cu, cv = (cell % 3) / 3, (cell // 3) / 2
        yy = 0.0024 + i * 0.0026
        def P(px, pz, h):
            return (x + px * math.cos(a) + pz * math.sin(a), h, z - px * math.sin(a) + pz * math.cos(a))
        c = [P(-W / 2, D / 2, yy), P(W / 2, D / 2, yy), P(W / 2, -D / 2, yy), P(-W / 2, -D / 2, yy)]
        mm.raw("env", c, [(0, 1, 2), (0, 2, 3)], U=[(cu + 0.005, cv + 0.42), (cu + 0.328, cv + 0.42), (cu + 0.328, cv + 0.04), (cu + 0.005, cv + 0.04)], smooth=False)
        lo = [(p[0], yy - 0.0024, p[2]) for p in c]
        for k in range(4):
            mm.quad("edge", (lo[k], lo[(k + 1) % 4], c[(k + 1) % 4], c[k]))
    mm.write(os.path.join(MESH, "letters_loose.obj"))
    s = Scene()
    mesh = s.ext_res("ArrayMesh", f"{RES}/mesh/letters_loose.obj", "mesh")
    ids = [s.ext_res("Material", p, k) for k, p in (("env", env), ("edge", edge))]
    root(s, "LettersLoose", "Three envelopes fanned out on a table or doormat, 0.38 x 0.22 m (generated). No collider")
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh, **{f"surface_material_override/{i}": m for i, m in enumerate(ids)})
    save("letters_loose", s)


def main():
    os.makedirs(MESH, exist_ok=True)
    os.makedirs(MATD, exist_ok=True)
    frames()
    tv()
    boots()
    boxes()
    table_setting()
    books_mug()
    if os.path.exists(os.path.join(OUT, "art", "envelopes.png")):
        letters()
    else:
        print("skip letters: art/envelopes.png missing")


if __name__ == "__main__":
    main()
