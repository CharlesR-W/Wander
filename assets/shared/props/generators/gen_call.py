import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from tscn import CSG, Scene
s = Scene()
script = s.ext_res("Script", "res://core/kit/rail_call_box.gd", "script")
tex = s.ext_res("Texture2D", "res://assets/shared/art/signage/call_plate.png", "plate_tex")
click = s.ext_res("AudioStream", "res://assets/shared/audio/sfx/arctic_light_switch.ogg", "click")
GREY = s.sub_res("StandardMaterial3D", "Housing", "albedo_color = Color(0.3, 0.32, 0.33, 1)\nroughness = 0.55\nmetallic = 0.4")
RUBBER = s.sub_res("StandardMaterial3D", "Rubber", "albedo_color = Color(0.05, 0.056, 0.06, 1)\nroughness = 0.85")
PLATE = s.sub_res("StandardMaterial3D", "Plate", f"albedo_texture = {tex}\nroughness = 0.5\ntexture_filter = 5")
LAMP = s.sub_res("StandardMaterial3D", "Call_lamp", """
resource_local_to_scene = true
albedo_color = Color(0.1, 0.45, 0.22, 1)
roughness = 0.25
emission_enabled = true
emission = Color(0.2, 1, 0.45, 1)
emission_energy_multiplier = 0.0""")
s.node("RailCallBox", "StaticBody3D", None, script=script)
s.node("Hit", "CollisionShape3D", ".", position=(0, 0, 0.03), shape=s.shape_box((0.14, 0.22, 0.06)))
s.node("Housing", "CSGCombiner3D", ".")
c = CSG(s, "Housing")
c.boxc(GREY, (0, 0, 0.016), (0.14, 0.22, 0.032))
c.cyl(RUBBER, (0, 0.005, 0.036), 0.03, 0.01, axis="z", sides=20)
s.node("Face", "MeshInstance3D", ".", position=(0, 0, 0.0325), mesh=s.quad(0.12, 0.2), material_override=PLATE, cast_shadow=0)
s.node("Lamp", "MeshInstance3D", ".", position=(0, 0.005, 0.047), rotation_degrees=(90, 0, 0), mesh=s.cyl(0.024, 0.016, 20), material_override=LAMP, cast_shadow=0)
s.node("Press", "AudioStreamPlayer3D", ".", stream=click, volume_db=-10.0, max_distance=6.0)
open("/home/crw/Programming/Wander/assets/shared/props/rail_call_box.tscn", "w").write(s.text())
print("ok")
