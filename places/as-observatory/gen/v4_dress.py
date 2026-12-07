
# ================================================================ v6 dressing: sturdy solid-oak furniture (CSG, one combiner for all of it)
E("PackedScene", "res://assets/library/models/arctic_electric_kettle/arctic_electric_kettle.gltf", "kettle")
E("PackedScene", "res://assets/library/models/arctic_moka_pot/arctic_moka_pot.gltf", "moka")
E("PackedScene", "res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf", "mug")
E("PackedScene", "res://assets/library/models/desk_lamp_arm_01/desk_lamp_arm_01.gltf", "desklamp")
E("PackedScene", "res://assets/library/models/potted_plant_02/potted_plant_02.gltf", "plant")
E("PackedScene", "res://places/arctic-station/props/lib_whiteboard.tscn", "whiteboard")
E("PackedScene", "res://assets/shared/props/book_open.tscn", "bookopen")
E("Script", "res://core/kit/shelf_run.gd", "shelf")
E("Material", "res://places/arctic-station/materials/obs_shelf_oak.tres", "shelfoak")
# shared sturdy furniture (assets/shared/props/reading_*.tscn: sitter faces -Z, so rotation = facing bearing - 90)
E("PackedScene", "res://assets/shared/props/reading_armchair.tscn", "rarm")
E("PackedScene", "res://assets/shared/props/reading_armchair_walnut.tscn", "rarmw")
E("PackedScene", "res://assets/shared/props/reading_chair.tscn", "rchair")
E("PackedScene", "res://assets/shared/props/reading_table.tscn", "rtable")
def armchair(name, x, y, z, face_bearing, wool=True):
    node(name, ".", None, inst="rarmw" if wool else "rarm", props=[f"position = {v(x, y, z)}", f"rotation_degrees = Vector3(0, {face_bearing - 90:.1f}, 0)"])
def floor_lamp(name, x, y, z, energy, shadows):
    node(name, ".", None, inst="floorlamp", props=[f"position = {v(x, y, z)}"])
    node(name + "Light", ".", "Node3D", props=[
        f"position = {v(x, y + 1.45, z)}", "scale = Vector3(1.4, 1.4, 1.4)", 'script = ExtResource("fixture")', 'kind = "lamp"',
        "color = Color(1, 0.8, 0.58, 1)", f"energy = {energy}", "light_range = 4.0", f"shadows = {'true' if shadows else 'false'}", "clickable = true"])
def ang(a, b): return (a - b + 180) % 360 - 180

comb("Furniture", ".", True, extra=['metadata/footstep = "wood"'])
nfur = 0
def piece(name, x, y, z, rot):
    """A sub-combiner in the Furniture combiner; its children use piece-local coordinates (local +X = bearing rot)."""
    comb(name, "Furniture", False, extra=[f"position = {v(x, y, z)}", f"rotation_degrees = Vector3(0, {rot:.2f}, 0)"])
    return f"Furniture/{name}"
def solid_table(name, x, y, z, rot, L=1.9, W=0.88, H=0.75, mat=None):
    """Shared reading table(s) (1.90 x 0.88): L > 2.5 puts two end to end along the bearing `rot`."""
    n = 2 if L > 2.5 else 1
    d = dir_(rot)
    for k in range(n):
        off = (k - (n - 1) / 2) * 1.9
        node(f"{name}{k if n > 1 else ''}", ".", None, inst="rtable", props=[f"position = {v(x + off * d[0], y, z + off * d[1])}", f"rotation_degrees = Vector3(0, {rot:.1f}, 0)"])
def solid_chair(name, x, y, z, face, mat=None):
    node(name, ".", None, inst="rchair", props=[f"position = {v(x, y, z)}", f"rotation_degrees = Vector3(0, {face - 90:.1f}, 0)"])
def solid_block(name, x, y, z, rot, s=(0.5, 0.5, 0.5), mat="shelfoak"):
    """Side or low table: an oak block with an open niche."""
    p = piece(name, x, y, z, rot)
    box("Body", p, (0, s[1] / 2, 0), s, mat)
    box("Niche", p, (0, s[1] * 0.42, 0.06), (s[0] - 0.08, s[1] * 0.36, s[2]), mat, op=SUB)

# ---------------------------------------------------------------- mezzanine: kitchenette against the west glass, facing in
kx, kz = dir_dc(KB, KR)
node("Kitchen", ".", "Node3D", props=[f"position = {v(kx, TER, kz)}", f"rotation_degrees = Vector3(0, {KB + 90:.1f}, 0)"])
comb("Units", "Kitchen", True)
box("Body", "Kitchen/Units", (0, 0.43, 0), (2.2, 0.86, 0.6), "birch")
box("Plinth", "Kitchen/Units", (0, 0.05, -0.27), (2.2, 0.1, 0.08), "green", op=SUB)
for i, x in enumerate([-0.55, 0.0, 0.55]):
    box(f"Seam{i}", "Kitchen/Units", (x, 0.48, -0.3), (0.006, 0.74, 0.01), "green", op=SUB)
comb("Top", "Kitchen", True)
box("Slab", "Kitchen/Top", (0, 0.88, 0), (2.24, 0.04, 0.64), "stainless")
box("Bowl", "Kitchen/Top", (-0.55, 0.82, -0.02), (0.5, 0.16, 0.38), "stainless", op=SUB)
box("Upstand", "Kitchen", (0, 1.12, 0.3), (2.24, 0.44, 0.04), "green")
cyl("Tap", "Kitchen", (-0.55, 1.03, 0.2), 0.015, 0.26, "stainless", sides=10)
box("Spout", "Kitchen", (-0.55, 1.155, 0.11), (0.03, 0.03, 0.2), "stainless")
node("Kettle", "Kitchen", None, inst="kettle", props=[f"position = {v(0.3, 0.908, -0.02)}", "rotation_degrees = Vector3(0, -150, 0)", "scale = Vector3(0.016, 0.016, 0.016)"])
node("Moka", "Kitchen", None, inst="moka", props=[f"position = {v(0.62, 0.971, 0.06)}", "rotation_degrees = Vector3(0, -70, 0)", "scale = Vector3(0.07, 0.07, 0.07)"])
for i, (x, z, r) in enumerate([(0.05, -0.14, 20), (0.17, -0.05, 160), (0.92, 0.1, 80)]):
    node(f"Mug{i}", "Kitchen", None, inst="mug", props=[f"position = {v(x, 0.9, z)}", f"rotation_degrees = Vector3(0, {r}, 0)", "scale = Vector3(0.009, 0.009, 0.009)"])
node("CounterLight", "Kitchen", "Node3D", props=[
    f"position = {v(0.25, 1.36, 0.26)}", 'script = ExtResource("fixture")', 'kind = "sconce"', "color = Color(1, 0.82, 0.6, 1)",
    "energy = 1.4", "light_range = 3.2", "shadows = false"])
node("Plant", ".", None, inst="plant", props=[f"position = {v(-2.0, TER, 4.25)}"])

# ---------------------------------------------------------------- mezzanine: a sitting room facing east over the balustrade
SCX, SCZ, FACE = 0.35, 5.75, 8.0
fd = dir_(FACE); pd = dir_(FACE + 90)
box("Rug", ".", (SCX + 0.4 * fd[0], TER + 0.006, SCZ + 0.4 * fd[1]), (2.6, 0.012, 2.9), "rug", extra=[f"rotation_degrees = Vector3(0, {FACE:.0f}, 0)"])
for name, s in [("TerraceChairA", 0.85), ("TerraceChairB", -0.85)]:
    armchair(name, SCX + s * pd[0], TER, SCZ + s * pd[1], FACE + (-14 if s > 0 else 14))
solid_block("LowTable", SCX + 1.2 * fd[0], TER, SCZ + 1.2 * fd[1], FACE, s=(0.6, 0.38, 0.9))
node("TableBook", ".", None, inst="book", props=[f"position = {v(SCX + 1.2 * fd[0], TER + 0.385, SCZ + 1.2 * fd[1] - 0.15)}", "rotation_degrees = Vector3(0, 20, 0)"])
floor_lamp("TerraceLamp", SCX - 0.75, TER, SCZ + 1.45, 2.0, True)
# north end: one chair looking past the porch toward the car
armchair("NookChair", 1.55, TER, -0.45, 100, wool=False)
solid_block("NookSideTable", 2.2, TER, -1.05, 10, s=(0.42, 0.5, 0.42))
