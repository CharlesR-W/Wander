"""Emit assets/shared/props/airlock_door.tscn (origin = threshold centre, leaf slides +X 1.42)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tscn import CSG, Scene, f

OUT = "/home/crw/Programming/Wander/assets/shared/props/airlock_door.tscn"
s = Scene()
rough = s.ext_res("Texture2D", "res://assets/library/textures/Metal032/Metal032_2K-JPG_Roughness.jpg", "paint_rough")
normal = s.ext_res("Texture2D", "res://assets/library/textures/Metal032/Metal032_2K-JPG_NormalGL.jpg", "paint_normal")
script = s.ext_res("Script", "res://core/kit/slide_door.gd", "script")
steel_w = s.ext_res("Material", "res://assets/shared/materials/white_steel.tres", "steel")
sign_tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/airlock_sign.png", "sign_tex")
haz_tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/hazard_stripe.png", "hazard_tex")
dp_diff = s.ext_res("Texture2D", "res://assets/library/textures/DiamondPlate003/DiamondPlate003_2K-JPG_Color.jpg", "dp_diff")
dp_nor = s.ext_res("Texture2D", "res://assets/library/textures/DiamondPlate003/DiamondPlate003_2K-JPG_NormalGL.jpg", "dp_nor")
snd_hiss = s.ext_res("AudioStream", "res://assets/shared/audio/sfx/airlock_hiss.ogg", "snd_hiss")
snd_thunk = s.ext_res("AudioStream", "res://assets/shared/audio/sfx/arctic_door_latch.ogg", "snd_thunk")

ENAMEL = s.sub_res("StandardMaterial3D", "Enamel", f"""
albedo_color = Color(0.88, 0.89, 0.88, 1)
roughness = 0.75
roughness_texture = {rough}
normal_enabled = true
normal_scale = 0.25
normal_texture = {normal}
uv1_triplanar = true
uv1_scale = Vector3(0.5, 0.5, 0.5)
metallic_specular = 0.2""")
GREY = s.sub_res("StandardMaterial3D", "Frame_grey", f"""
albedo_color = Color(0.3, 0.32, 0.33, 1)
roughness = 0.6
metallic = 0.4
normal_enabled = true
normal_scale = 0.2
normal_texture = {normal}
uv1_triplanar = true""")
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
DIAMOND = s.sub_res("StandardMaterial3D", "Diamond_plate", f"""
albedo_color = Color(0.8, 0.82, 0.82, 1)
albedo_texture = {dp_diff}
metallic = 0.8
roughness = 0.4
normal_enabled = true
normal_texture = {dp_nor}
uv1_triplanar = true
uv1_world_triplanar = true
uv1_scale = Vector3(1.6, 1.6, 1.6)""")
GLASS = s.sub_res("StandardMaterial3D", "Glass", """
transparency = 1
cull_mode = 2
albedo_color = Color(0.75, 0.85, 0.86, 0.07)
shading_mode = 0""")
SIGN = s.sub_res("StandardMaterial3D", "Sign", f"albedo_texture = {sign_tex}\nroughness = 0.5\ntexture_filter = 5")
HAZ = s.sub_res("StandardMaterial3D", "Hazard", f"albedo_texture = {haz_tex}\nroughness = 0.7\ntexture_filter = 5\nuv1_triplanar = true\nuv1_scale = Vector3(5, 5, 5)")
GOBTN = s.sub_res("StandardMaterial3D", "Button_green", "albedo_color = Color(0.1, 0.48, 0.24, 1)\nroughness = 0.3\nemission_enabled = true\nemission = Color(0.1, 0.8, 0.35, 1)\nemission_energy_multiplier = 0.4")
YELLOW = s.sub_res("StandardMaterial3D", "Box_yellow", "albedo_color = Color(0.93, 0.68, 0.05, 1)\nroughness = 0.5")
LAMP = s.sub_res("StandardMaterial3D", "Status_lamp", """
resource_local_to_scene = true
albedo_color = Color(0.1, 0.6, 0.2, 1)
roughness = 0.2
emission_enabled = true
emission = Color(0.15, 1, 0.35, 1)
emission_energy_multiplier = 3.0""")

s.node("AirlockDoor", "Node3D", None, script=script)

# ---------------------------------------------------------------- fixed frame
s.node("Frame", "CSGCombiner3D", ".")
c = CSG(s, "Frame")
# closing-side jamb (solid) and pocket-side jamb split round the leaf slot
c.box(steel_w, (-0.751, 0, -0.125), (-0.631, 2.28, 0.125))
for z0, z1 in ((-0.125, -0.075), (0.075, 0.125)):
    c.box(steel_w, (0.631, 0, z0), (0.751, 2.28, z1))
# face frames (architrave) on both faces, grey, round the opening
for zs in (-1, 1):
    zl, zh = sorted((zs * 0.125, zs * 0.142))
    c.box(GREY, (-0.83, 0, zl), (-0.631, 2.42, zh))
    c.box(GREY, (0.631, 0, zl), (0.83, 2.42, zh))
    c.box(GREY, (-0.83, 2.245, zl), (0.83, 2.42, zh))
c.box(steel_w, (-0.751, 2.255, -0.125), (0.751, 2.42, 0.125))
for zs in (-1, 1):
    zl, zh = sorted((zs * 0.066, zs * 0.125))
    c.box(RUBBER, (-0.751, 2.205, zl), (0.751, 2.255, zh))   # head brush seals either side of the leaf
# compression seals: closing jamb, head, and pocket-side brush seals
c.box(RUBBER, (-0.652, 0.01, -0.09), (-0.624, 2.25, 0.09))
c.box(RUBBER, (-0.65, 2.235, -0.09), (0.65, 2.255, 0.09))
for zs in (-1, 1):
    zl, zh = sorted((zs * 0.068, zs * 0.08))
    c.box(RUBBER, (0.625, 0.01, zl), (0.66, 2.25, zh))
# drive housing over the head and pocket (both faces)
c.box(ENAMEL, (-0.83, 2.42, -0.15), (2.06, 2.62, 0.16))
c.box(GREY, (-0.83, 2.42, -0.155), (2.06, 2.44, 0.165))
c.box(GREY, (-0.83, 2.6, -0.155), (2.06, 2.62, 0.165))
for x in (-0.6, 0.2, 1.0, 1.8):
    for zs in (-0.152, 0.162):
        c.cyl(STEEL, (x, 2.52, zs), 0.008, 0.006, axis="z", sides=8)   # cover screws
# status lamp housings (lenses are separate nodes)
for zs in (-1, 1):
    z = zs * 0.17 if zs > 0 else -0.16
    c.boxc(GREY, (-0.45, 2.52, z), (0.11, 0.11, 0.025))
# threshold plate
c.box(DIAMOND, (-0.69, 0, -0.16), (0.69, 0.012, 0.16))
# push-button boxes on the closing jamb, both faces
for zs in (-1, 1):
    z = zs * 0.157
    c.boxc(YELLOW, (-0.73, 1.15, z), (0.085, 0.13, 0.03))
    c.cyl(RUBBER, (-0.73, 1.16, z + zs * 0.017), 0.026, 0.006, axis="z", sides=16)
    c.cyl(GOBTN, (-0.73, 1.16, z + zs * 0.024), 0.019, 0.012, axis="z", sides=16)

# hazard stripes on the jamb faces next to the opening, both faces (in the frame combiner)
for zs in (-1, 1):
    for x in (-0.656, 0.656):
        zl, zh = sorted((zs * 0.142, zs * 0.144))
        c.box(HAZ, (x - 0.02, 0.02, zl), (x + 0.02, 2.22, zh))

# status lamps (lenses), shared local material
for i, (name, z) in enumerate((("StatusLamp", 0.185), ("StatusLamp2", -0.175))):
    s.node(name, "MeshInstance3D", ".", position=(-0.45, 2.52, z), rotation_degrees=(90, 0, 0),
           mesh=s.cyl(0.035, 0.02, 16), material_override=LAMP, cast_shadow=0)

# ---------------------------------------------------------------- leaf
s.node("Leaf", "AnimatableBody3D", ".", position=(0, 0, 0), sync_to_physics=True)
s.node("Collision", "CollisionShape3D", "Leaf", position=(0, 1.115, 0), shape=s.shape_box((1.3, 2.225, 0.13)))
s.node("Body", "CSGCombiner3D", "Leaf")
oct_leaf = "PackedVector2Array(-0.567, -1.115, 0.567, -1.115, 0.65, -1.032, 0.65, 1.032, 0.567, 1.115, -0.567, 1.115, -0.65, 1.032, -0.65, -1.032)"
s.node("Shell", "CSGPolygon3D", "Leaf/Body", position=(0, 1.115, 0.065), polygon=oct_leaf, depth=0.13, material=ENAMEL)
# perimeter: stainless edge caps on both faces
lc = CSG(s, "Leaf/Body")
for zs in (-1, 1):
    zl, zh = sorted((zs * 0.06, zs * 0.071))
    lc.box(STEEL, (-0.62, 2.19, zl), (0.62, 2.215, zh))
    lc.box(STEEL, (-0.64, 0.03, zl), (-0.615, 2.17, zh))
    lc.box(STEEL, (0.615, 0.03, zl), (0.64, 2.17, zh))
    lc.box(STEEL, (-0.61, 0.07, zl), (0.61, 0.31, zh))                     # kick plate
    lc.box(GREY, (-0.61, 0.31, zl), (0.61, 0.325, zh))
for zs in (-1, 1):
    zl, zh = sorted((zs * 0.06, zs * 0.069))
    lc.box(RUBBER, (-0.615, 2.155, zl), (0.615, 2.19, zh))
    lc.box(RUBBER, (-0.615, 0.325, zl), (-0.58, 2.155, zh))
    lc.box(RUBBER, (0.58, 0.325, zl), (0.615, 2.155, zh))
# leading-edge seal (closes against the jamb seal)
lc.box(RUBBER, (-0.665, 0.04, -0.045), (-0.645, 2.18, 0.045))
# window bezel, then the opening through everything
bez = "PackedVector2Array(-0.204, -0.3, 0.204, -0.3, 0.275, -0.229, 0.275, 0.229, 0.204, 0.3, -0.204, 0.3, -0.275, 0.229, -0.275, -0.229)"
hole = "PackedVector2Array(-0.179, -0.26, 0.179, -0.26, 0.235, -0.204, 0.235, 0.204, 0.179, 0.26, -0.179, 0.26, -0.235, 0.204, -0.235, -0.204)"
s.node("Bezel", "CSGPolygon3D", "Leaf/Body", position=(0.105, 1.529, 0.08), polygon=bez, depth=0.16, material=GREY)
s.node("WindowHole", "CSGPolygon3D", "Leaf/Body", position=(0.105, 1.529, 0.1), polygon=hole, depth=0.2, material=RUBBER, operation=2)
# cold-store lever handles, both faces: round boss, horizontal lever, and a vertical grab bar
for zs in (-1, 1):
    lc.cyl(STEEL, (-0.5, 1.1, zs * 0.08), 0.045, 0.03, axis="z", sides=16)
    lc.cyl(GREY, (-0.5, 1.1, zs * 0.1), 0.02, 0.03, axis="z", sides=10)
    lc.boxc(STEEL, (-0.39, 1.1, zs * 0.118), (0.26, 0.032, 0.026))
    lc.cyl(RUBBER, (-0.27, 1.1, zs * 0.118), 0.022, 0.07, axis="x", sides=10)
    lc.cyl(STEEL, (-0.53, 0.72, zs * 0.12), 0.016, 0.42, sides=12)
    for y in (0.55, 0.89):
        lc.cyl(STEEL, (-0.53, y, zs * 0.093), 0.011, 0.055, axis="z", sides=8)
s.node("Pane", "MeshInstance3D", "Leaf", position=(0.105, 1.529, 0), mesh=s.mesh_box((0.48, 0.54, 0.016)),
       material_override=GLASS, cast_shadow=0)
for name, zs in (("SignFront", 1), ("SignBack", -1)):
    s.node(name, "MeshInstance3D", "Leaf", position=(0.105, 0.86, zs * 0.0655),
           rotation_degrees=(0, 0 if zs > 0 else 180, 0), mesh=s.quad(0.24, 0.36), material_override=SIGN, cast_shadow=0)

# ---------------------------------------------------------------- threshold sensor, fixed control
s.node("Threshold", "Area3D", ".", collision_layer=0, collision_mask=1, monitorable=False)
s.node("Clearance", "CollisionShape3D", "Threshold", position=(0, 0.98, 0), shape=s.shape_box((1.36, 1.96, 0.36)))
s.node("FixedControl", "StaticBody3D", ".")
s.node("Jamb", "CollisionShape3D", "FixedControl", position=(-0.691, 1.14, 0), shape=s.shape_box((0.12, 2.28, 0.25)))
s.node("Buttons", "CollisionShape3D", "FixedControl", position=(-0.73, 1.15, 0), shape=s.shape_box((0.09, 0.14, 0.36)))

# ---------------------------------------------------------------- sound
s.node("Hiss", "AudioStreamPlayer3D", ".", position=(0, 2.4, 0), stream=snd_hiss, unit_size=2.0, max_distance=20.0)
s.node("Thunk", "AudioStreamPlayer3D", ".", position=(-0.6, 1.1, 0), stream=snd_thunk, unit_size=2.0, max_distance=20.0)

open(OUT, "w").write(s.text())
print("wrote", OUT, len(s.nodes), "nodes")
