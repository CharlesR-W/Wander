@tool
extends Node3D
## The Sun from outside: a 26 m globe of heavy glazing bars (a triangulated lattice), glass, and its gold light.
const Mesher := preload("res://places/armillary/parts/exterior/ext_mesh.gd")
@export var radius := 13.0
@export_range(2, 6) var frequency := 4       ## bars per edge of the parent icosahedron; 4 = panes about 4 m
@export var bar_width := 0.24
@export var bar_depth := 0.5
@export var fake_inside := true              ## the glowing stand-in for the machine hall; off when the hall is there
@export var inside_energy := 1.0
@export var gangway_bearings := PackedFloat32Array([150, 285])
var glass: ShaderMaterial

func _ready() -> void:
	Mesher.clear(self)
	var steel: Material = load("res://places/armillary/materials/steel_lattice.tres")
	var m := Mesher.new()
	var g := (1.0 + sqrt(5.0)) / 2.0
	var P: Array[Vector3] = []
	for s1: float in [-1, 1]: for s2: float in [-g, g]: P.append_array([Vector3(0, s1, s2), Vector3(s1, s2, 0), Vector3(s2, 0, s1)])
	var turn := Basis(Vector3.RIGHT, atan2(1.0, g))  # a vertex straight up
	for i in P.size(): P[i] = turn * P[i].normalized()
	var L := 2.0 / sqrt(1.0 + g * g)
	var seen := {}; var hubs := {}
	var key := func(v: Vector3) -> Vector3i: return Vector3i((v * 1000.0).round())
	for a in 12: for b in range(a + 1, 12): for c in range(b + 1, 12):
		if absf(P[a].distance_to(P[b]) - L) > .01 or absf(P[b].distance_to(P[c]) - L) > .01 or absf(P[a].distance_to(P[c]) - L) > .01: continue
		var at := func(i: int, j: int) -> Vector3: return (P[a] * (frequency - i - j) + P[b] * i + P[c] * j).normalized()
		for i in frequency: for j in frequency - i:
			for e: Array in [[i, j, i + 1, j], [i + 1, j, i, j + 1], [i, j + 1, i, j]]:
				var u: Vector3 = at.call(e[0], e[1]); var v: Vector3 = at.call(e[2], e[3])
				var k := str(key.call(u + v)); if seen.has(k): continue
				seen[k] = true; hubs[key.call(u)] = u; hubs[key.call(v)] = v
				if _in_portal(u * radius) or _in_portal(v * radius) or _in_portal((u + v) / 2 * radius): continue
				m.bar(u * radius, v * radius, u + v, bar_width, bar_depth)
	for h: Vector3 in hubs.values():
		if _in_portal(h * radius): continue
		var s := h.cross(Vector3.UP if absf(h.y) < .9 else Vector3.RIGHT).normalized(); var w := h.cross(s)
		for q in 6:                                   # cast node, six-sided
			var a0 := TAU * q / 6; var a1 := TAU * (q + 1) / 6
			var p0 := (s * cos(a0) + w * sin(a0)) * .36; var p1 := (s * cos(a1) + w * sin(a1)) * .36
			var top := h * (radius + bar_depth / 2 + .07); var low := h * (radius - .2)
			m.flat(low + p0, low + p1, top + p1, top + p0, (p0 + p1).normalized()); m.flat(top, top + p0, top + p1, top, h)
	# a level belt where the gallery and the gangways come in
	m.lathe(PackedVector2Array([Vector2(12.75, -.22), Vector2(13.3, -.22), Vector2(13.3, .1), Vector2(12.75, .1)]), 0, TAU, 96, true)
	for b in gangway_bearings:                        # portals: a deep square frame for each gangway
		var d := Vector3(sin(deg_to_rad(b)), 0, -cos(deg_to_rad(b))); var s := d.cross(Vector3.UP); var c := d * 12.9
		for x: float in [-1.45, 1.45]: m.bar(c + s * x, c + s * x + Vector3.UP * 3.1, d, .26, 1.1)
		m.bar(c - s * 1.58 + Vector3.UP * 3.0, c + s * 1.58 + Vector3.UP * 3.0, Vector3.UP, 1.1, .26)
	m.commit(self, "_Lattice", steel, 1 | 1024)
	if fake_inside:
		var sp := SphereMesh.new(); sp.radius = radius - .22; sp.height = sp.radius * 2; sp.radial_segments = 96; sp.rings = 48
		glass = ShaderMaterial.new(); glass.shader = load("res://places/armillary/parts/exterior/sun_glass.gdshader"); glass.set_shader_parameter("energy", inside_energy)
		var mi := MeshInstance3D.new(); mi.name = "_SunGlass"; mi.mesh = sp; mi.material_override = glass; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

func _in_portal(p: Vector3) -> bool:
	for b in gangway_bearings:
		var d := Vector3(sin(deg_to_rad(b)), 0, -cos(deg_to_rad(b)))
		if p.dot(d) > 9 and absf(p.dot(d.cross(Vector3.UP))) < 1.4 and p.y > -.1 and p.y < 3.0: return true
	return false
