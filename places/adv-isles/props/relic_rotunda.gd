@tool
extends Relic
## adv-isles only: the spring-house rotunda (concept dream-isles-1, the domed gazebo on the left isle).
## A round stepped platform, a ring of columns, an entablature ring and a shallow dome with an oculus;
## a round stone basin in the middle (the spring) whose water spills out through a notch on the -Z side.
## Built on the relics kit (Relic + RelicMesh + RelicLook materials), so it ages and mosses like them.
## Origin = the ground at the centre; the floor is `steps` x `step_h` above it. `missing` = indices of
## columns that have fallen (a drum or two lies near). Collision: platform, columns, basin kerb.

@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var radius := 4.2:                ## column circle radius
	set(v): radius = v; _queue()
@export var columns := 8:
	set(v): columns = v; _queue()
@export var column_h := 4.4:
	set(v): column_h = v; _queue()
@export var steps := 3:
	set(v): steps = v; _queue()
@export var step_h := 0.14:               ## the player steps up at most 0.15 m
	set(v): step_h = v; _queue()
@export var dome := true:
	set(v): dome = v; _queue()
@export var basin_r := 1.7:
	set(v): basin_r = v; _queue()
@export var missing := PackedInt32Array([5]):
	set(v): missing = v; _queue()


func floor_y() -> float:
	return steps * step_h


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var fy := floor_y()
	var outer := radius + 1.0 + steps * 0.45
	# platform: steps down to a footing that goes 1.5 m into the ground
	m.lathe("s", T(), PackedVector2Array([Vector2(outer + 0.2, -1.5), Vector2(outer, 0.0)]), 40, false, false)
	for i in steps:
		var r := outer - i * 0.45
		var y0 := i * step_h
		m.lathe("s", T(), PackedVector2Array([Vector2(r, y0), Vector2(r, y0 + step_h), Vector2(r - 0.45, y0 + step_h)]), 40, false, i == steps - 1)
		col_cyl(T(Vector3(0, y0 + step_h * 0.5 - 0.75, 0)), r, step_h + 1.5)
	# columns: square plinth, round shaft with entasis, capital block
	for i in columns:
		var a := TAU * (i + 0.5) / columns
		var p := Vector3(cos(a) * radius, fy, sin(a) * radius)
		if missing.has(i):
			m.box("s", T(p + Vector3(0, 0.12, 0)), Vector3(0.95, 0.24, 0.95))
			m.lathe("s", T(p + Vector3(0, 0.24, 0)), PackedVector2Array([Vector2(0.34, 0), Vector2(0.33, 0.7)]), 12)
			# its drums lie on the platform and off the edge
			var out := Vector3(cos(a), 0, sin(a))
			for k in 2:
				var q := p + out * (1.3 + k * 1.1) + Vector3(0, 0.33, 0)
				m.lathe("s", T(q, Vector3(90, rad_to_deg(-a) + 15 * k, 0)), PackedVector2Array([Vector2(0.33, -0.5), Vector2(0.33, 0.5)]), 12)
			continue
		m.box("s", T(p + Vector3(0, 0.12, 0)), Vector3(0.95, 0.24, 0.95))
		var prof := PackedVector2Array()
		for k in 7:
			var f := k / 6.0
			prof.append(Vector2(0.34 - 0.07 * f + 0.02 * sin(f * PI), 0.24 + f * (column_h - 0.6)))
		m.lathe("s", T(p), prof, 14)
		m.box("s", T(p + Vector3(0, column_h - 0.2, 0)), Vector3(0.85, 0.4, 0.85))
		col_cyl(T(p + Vector3(0, column_h * 0.5, 0)), 0.36, column_h)
	# entablature ring and cornice
	var ey := fy + column_h
	m.ring("s", T(Vector3(0, ey, 0)), radius, PackedVector2Array([Vector2(-0.55, 0), Vector2(0.55, 0), Vector2(0.55, 0.75), Vector2(0.75, 0.85), Vector2(0.75, 1.0), Vector2(-0.6, 1.0)]), 40)
	if dome:
		var dp := PackedVector2Array()
		var R := radius + 0.7
		for k in 9:
			var f := k / 8.0
			var ang := f * 1.18
			dp.append(Vector2(R * cos(ang), R * 0.62 * sin(ang)))
		dp.append(Vector2(R * cos(1.18) - 0.35, R * 0.62 * sin(1.18) + 0.05))
		m.lathe("roof", T(Vector3(0, ey + 0.95, 0)), dp, 32, true, false)
		# underside of the dome (seen from inside)
		var ip := PackedVector2Array()
		for k in range(8, -1, -1):
			var f := k / 8.0
			var ang := f * 1.18
			ip.append(Vector2((R - 0.3) * cos(ang), (R - 0.3) * 0.62 * sin(ang) - 0.05))
		m.lathe("s", T(Vector3(0, ey + 0.95, 0)), ip, 32, true, false)
	# the spring basin: a round kerb, water inside (a WaterLake polygon pool is added in the scene)
	var kerb := PackedVector2Array([Vector2(-0.18, 0), Vector2(0.18, 0), Vector2(0.18, 0.42), Vector2(-0.18, 0.42)])
	m.ring("s", T(Vector3(0, fy, 0)), basin_r, kerb, 32, 280, 620)
	for k in 6:
		var a := deg_to_rad(280 + k * 57)
		col_box(T(Vector3(cos(a + 0.5) * basin_r, fy + 0.25, sin(a + 0.5) * basin_r), Vector3(0, rad_to_deg(-a - 0.5) + 90, 0)), Vector3(0.4, 0.5, basin_r * 1.0))
	# a spout block on the far side and the overflow runnel out through the -Z steps
	m.box("s", T(Vector3(0, fy + 0.7, basin_r + 0.25)), Vector3(0.6, 1.4, 0.4))
	d.box("iron", T(Vector3(0, fy + 0.95, basin_r + 0.0), Vector3(-20, 0, 0)), Vector3(0.08, 0.08, 0.4))
	add_mesh(m, {"s": stuff, "roof": stuff})
	add_mesh(d, {"iron": "bronze"}, null, "Detail", true)
