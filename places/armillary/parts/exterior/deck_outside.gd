@tool
extends Node3D
## The Deck from outside (floor at y = 0): a level ring, 38 m to its middle, slanted glass outward all round and
## inward where the design has it, lamps in the lived-in part. And the two glass gangways to the Sun.
const Mesher := preload("res://places/armillary/parts/exterior/ext_mesh.gd")
@export var ring := true
@export var gangways := true
@export var energy := 1.0
@export var gangway_bearings := PackedFloat32Array([150, 285])
@export var inner_windows: Array[Vector2] = [Vector2(300, 400), Vector2(40, 100)]   ## bearings with glass toward the Sun
var mats: Array[ShaderMaterial] = []

func _a(bearing: float) -> float: return deg_to_rad(bearing - 90.0)

func _ready() -> void:
	Mesher.clear(self)
	var black: Material = load("res://places/armillary/parts/exterior/hull.tres")
	var steel: Material = load("res://places/armillary/materials/steel_lattice.tres")
	var shell := Mesher.new(); var bars := Mesher.new(); var glow := Mesher.new()
	if ring:
		var out_lo := Vector2(41.15, .45); var out_hi := Vector2(40.55, 2.7); var in_lo := Vector2(34.95, .45); var in_hi := Vector2(35.35, 2.7)
		shell.lathe(PackedVector2Array([in_hi, Vector2(35.9, 3.3), Vector2(37, 3.62), Vector2(39, 3.62), Vector2(40.1, 3.3), out_hi]), 0, TAU, 240)
		shell.lathe(PackedVector2Array([out_lo, Vector2(41.15, -.1), Vector2(40.4, -.75), Vector2(39.2, -1.05), Vector2(36.8, -1.05), Vector2(35.6, -.75), Vector2(34.95, -.1), in_lo]), 0, TAU, 240)
		glow.lathe(PackedVector2Array([out_lo + Vector2(-.06, 0), out_hi + Vector2(-.06, 0), Vector2(38, 1)]), 0, TAU, 240)
		_drop_last(glow, 240)
		var k := 0.0
		for w in inner_windows:
			var g := Mesher.new(); g.lathe(PackedVector2Array([in_lo + Vector2(.06, 0), in_hi + Vector2(.06, 0), Vector2(38, 1)]), _a(w.x), _a(w.y), 90)
			_drop_last(g, 90); glow.v.append_array(g.v); glow.n.append_array(g.n); glow.uv.append_array(g.uv); glow.uv2.append_array(g.uv2); glow.col.append_array(g.col)
			if w.x > k: shell.lathe(PackedVector2Array([in_lo, in_hi, Vector2(38, 1)]), _a(maxf(k, 100)), _a(300), 130); _drop_last(shell, 130)
			k = w.x
		for i in 48:                                 # real glazing bars, every 5 m of glass
			var a := TAU * i / 48; var d := Vector3(cos(a), 0, sin(a))
			bars.bar(d * out_lo.x + Vector3.UP * .4, d * out_hi.x + Vector3.UP * 2.75, d, .16, .3)
		_mat(glow.commit(self, "_Windows", null, 1, false), true)
	if gangways:
		for b in gangway_bearings:
			var d := Vector3(sin(deg_to_rad(b)), 0, -cos(deg_to_rad(b))); var s := d.cross(Vector3.UP); var U := Vector3.UP
			var r0 := 13.2; var r1 := 35.1
			bars.bar(d * r0 - U * .16, d * r1 - U * .16, U, 2.3, .3)
			for x: float in [-1.12, 1.12]: for y: float in [1.05, 2.1]: bars.bar(d * r0 + s * x + U * y, d * r1 + s * x + U * y, U, .07, .1)
			bars.bar(d * r0 + U * 2.72, d * r1 + U * 2.72, U, .3, .14)
			var n := 9
			for i in n + 1:
				var c := d * lerpf(r0, r1, float(i) / n); var p := [s * -1.14 - U * .1, s * -1.14 + U * 2.1, s * -.6 + U * 2.7, s * .6 + U * 2.7, s * 1.14 + U * 2.1, s * 1.14 - U * .1]
				for q in 5: bars.bar(c + p[q], c + p[q + 1], d, .12, .12)
			var gl := Mesher.new()
			for q: Array in [[s * -1.1, s * -1.1 + U * 2.1, -s], [s * 1.1, s * 1.1 + U * 2.1, s]]: gl.flat(d * r0 + q[0], d * r1 + q[0], d * r1 + q[1], d * r0 + q[1], q[2])
			gl.commit(self, "_Glass", load("res://places/armillary/materials/glass_thick.tres"), 1, false)
	shell.commit(self, "_Shell", black, 1 | 1024); bars.commit(self, "_Bars", steel, 1 | 1024)

func _drop_last(m: Mesher, seg: int) -> void:   # the lathe's last span only told it which way is out
	var k := m.v.size() - seg * 6
	m.v.resize(k); m.n.resize(k); m.uv.resize(k); m.uv2.resize(k); m.col.resize(k)

func _mat(mi: MeshInstance3D, deck: bool) -> void:
	var g := ShaderMaterial.new(); g.shader = load("res://places/armillary/parts/exterior/lit_room.gdshader")
	g.set_shader_parameter("by_bearing", deck); g.set_shader_parameter("energy", energy); mi.material_override = g; mats.append(g)
