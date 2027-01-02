nodes.append(f'[node name="ArmPropsRest" type="Node3D"]\nscript = {res("Script", "res://core/place.gd")}\ntitle = "Rest, coffee and the kitchen: bench"\nvfog_grid = Vector2i(64, 64)\n')
node("WorldEnvironment", "WorldEnvironment", environment=res("Environment", M + "look_interior.tres"))
W = 27.0
node("Room", "Node3D", script=res("Script", "res://core/kit/room.gd"), size=(W, 3.0, HZ * 2), thickness=.15, footstep='"wood"', floor_material=res("Material", M + "lino.tres"), wall_material=res("Material", M + "steel_cream.tres"), ceiling_material=res("Material", M + "steel_cream.tres"), trim_material=res("Material", M + "steel_rib.tres"),
     openings='[{"wall": "n", "at": -11.6, "w": 2.3, "h": 1.95, "sill": 0.62, "frame": false}]')
box("OakN", (-W / 2, -.001, -HZ), (W / 2, .002, -HZ + 1.5), "oak_boards_x"); box("OakS", (-W / 2, -.001, HZ - 1.5), (W / 2, .002, HZ), "oak_boards_x")
for k, x in enumerate((-10.15, -7.6, -3.45, 1.05, 4.1, 7.2, 10.2)): box(f"FinN{k}", (x - .03, 0, -HZ), (x + .03, 3, -HZ + .75), "steel_greygreen", True); box(f"FinNe{k}", (x - .05, 0, -HZ + .75), (x + .05, 3, -HZ + .79), "steel_rib")
# slanted glass over the ledge, storm-dark behind
box("Glass", (-12.75, 1.55 - .95, -3.93), (-10.45, 1.55 + .95, -3.90), "glass_thick", rot=(-16, 0, 0)); [box(f"Mullion{k}", (x - .02, .60, -3.94), (x + .02, 2.55, -3.88), "steel_rib", rot=(-16, 0, 0)) for k, x in enumerate((-12.73, -11.6, -10.47))]
nodes.append(f'[node name="Storm" type="MeshInstance3D" parent="."]\nposition = Vector3(-11.6, 1.8, -5.2)\nmesh = SubResource("storm")\n')
nodes.insert(0, '[sub_resource type="StandardMaterial3D" id="stormm"]\nshading_mode = 0\nalbedo_color = Color(0.05, 0.075, 0.10, 1)\n\n[sub_resource type="QuadMesh" id="storm"]\nmaterial = SubResource("stormm")\nsize = Vector2(7, 6)\n')
for k, x in enumerate((-9.1, -6.7, -2.2, 1.9, 5.7, 9.6)):
    for z in (-1.15, 1.9): node(f"Pendant{k}{'ns'[z > 0]}", None, "res://places/armillary/parts/lamps/pendant_green.tscn", position=(x, 3, z))
for k, x in enumerate((-10.1, -3.4, 3.4, 10.1)): node(f"Probe{k}", "ReflectionProbe", position=(x, 1.5, 0), size=(6.8, 3.1, 7.4), origin_offset=(0, .1, 0), box_projection=True, interior=True, ambient_mode=0, intensity=.8)
marker("Spawn", (0, 0, 0), (-8, 1.4, -1), "spawn"); marker("ShotRoomWest", (1, 1.62, .9), (-9, .9, -1.2)); marker("ShotRoomEast", (-1, 1.62, -.9), (9, .9, 1.2))
for k, x in enumerate((-12, -6, 0, 6, 12)): marker(f"Wp{k}", (x, 0, 0), kind="waypoint")
# --- beds along the north wall, front +z in their own frame
place("bed_window_ledge", -11.6, -HZ + .45, N, ((.5, 1.55, 2.0), (-.05, .62, -.1)), ((.1, 1.35, 1.05), (-.1, .62, -.1)))
place("bed_map_chest", -8.87, -HZ + .46, N, ((.5, 1.6, 2.25), (-.1, .68, 0)), ((-.25, 1.5, 1.15), (-.45, .76, .2)))
place("bed_hammock", -5.5, -HZ + 1.0, N, ((.7, 1.55, 2.5), (0, 1.0, 0)), ((.2, 1.35, 1.1), (-.35, 1.32, 0)))
place("bed_camp_cot", -.9, -HZ + .50, N, ((.3, 1.55, 2.2), (-.4, .55, 0)), ((-.55, 1.35, 1.1), (-1.0, .62, 0)))
place("bed_pilot_bench", 2.6, -HZ + .50, N, ((.3, 1.55, 2.4), (.05, .95, 0)), ((-.15, 1.4, 1.1), (-.35, .68, -.1)))
place("bed_stair_nest", 5.65, -HZ + .78, N, ((.3, 1.5, 2.1), (0, .35, 0)), ((.3, 1.25, 1.15), (.15, .28, 0)))
place("bedroll_rolled", 8.0, -HZ + .35, N, ((.2, 1.1, 1.3), (0, .15, 0)), ((.1, .7, .7), (0, .15, 0)))
for k in range(10): box(f"Tread{k}", (4.14 + .3 * k, .98 + .185 * k, -HZ), (4.46 + .3 * k, 1.015 + .185 * k, -HZ + 1.15), "oak_boards_x", True)
box("Stringer", (5.64 - 1.75, 1.72, -HZ + 1.12), (5.64 + 1.75, 1.94, -HZ + 1.16), "steel_rib", rot=(0, 0, 31.6))
# --- coffee along the south wall (front -z), from the east end
def cof(n, x, z, yaw, c, wide=1.7, close=.75, h=.5): place(n, x, z, yaw, ((.25, 1.55, wide), (c[0], c[1] - .12, c[2])), ((c[0] + .12, c[1] + h, c[2] + close), c), fov2=42)
cof("coffee_percolator", 12.5, HZ - .30, S, (0, .60, 0)); cof("coffee_vacuum", 11.1, HZ - .42, S, (0, .88, 0)); cof("coffee_moka", 9.9, HZ - .30, S, (0, .84, 0)); cof("coffee_cloth", 8.6, HZ - .26, S, (0, .98, 0)); cof("coffee_urn", 7.2, HZ - .25, S, (0, 1.12, 0), 1.9, .95, .35); cof("coffee_flask", 5.95, HZ - .36, S, (0, .24, 0), 1.5, .65, .6); cof("coffee_bench", 4.5, HZ - .31, S, (0, 1.05, 0), 2.1, 1.1, .4)
node("PendantK", None, "res://places/armillary/parts/lamps/pendant_green.tscn", position=(-11.9, 3, 1.9)); node("PendantE", None, "res://places/armillary/parts/lamps/pendant_green.tscn", position=(12.2, 3, 1.9)); node("PendantX", None, "res://places/armillary/parts/lamps/pendant_green.tscn", position=(12.2, 3, -1.5))
# --- kitchen, south wall west half
kx = -9.0; kz = HZ - .31
for n, x, c, w, h in (("kitchen_range", kx - 2.55 + .0, (-.1, .92, .1), 2.0, .45), ("kitchen_worktop", kx - 1.30, (0, .95, .05), 1.9, .5), ("kitchen_sink", kx + .15, (0, 1.15, 0), 2.1, .35)): cof(n, x, kz, S, c, w, .95, h)
cof("kitchen_shelves", kx - 1.30, HZ - .095, S, (.0, 1.68, 0), 1.9, 1.05, -.05); cof("kitchen_pans", kx - 3.75, HZ - .052, S, (0, 1.68, 0), 1.7, 1.0, -.05)
cof("kitchen_table", kx - .9, .75, 170, (.0, .80, .0), 2.1, .85, .55)
marker("ShotKitchen", (kx + 2.4, 1.62, -.9), (kx - 1.7, 1.0, 2.6)); marker("ShotKitchenB", (kx - 4.2, 1.62, -.6), (kx + .2, .95, 2.8))
# --- extras
cof("rest_ironing", 10.9, -2.3, N, (0, .88, 0), 2.1, 1.0, .5); cof("rest_birthday", 8.8, -3.0, N, (0, .84, 0), 1.5, .65, .4); cof("rest_washing_line", 11.8, -3.1, N, (0, 1.65, 0), 2.3, 1.2, -.1)
