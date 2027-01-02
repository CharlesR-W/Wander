@tool
extends Node3D
## A drum's hull from outside, 8 m x 30 m: one warm slot and a glass end. Use the real drum (parts/drum) where it
## can be walked; hide these then. Placed by direction: the axis runs from the Sun out through the loops.
const Mesher := preload("res://places/armillary/parts/exterior/ext_mesh.gd")
@export var direction := Vector3(0.906, -0.395, 0.155)
@export var from_radius := 117.0
@export var length := 30.0
@export var radius := 4.0
@export var slot_toward := Vector3(1, -0.6, 0)   ## which way the slot looks, roughly
@export var slot_width := 52.0                    ## degrees
@export var slot_length := 24.0
@export var glass_end := true
@export var energy := 1.0
@export var seed := 1.0
var mats: Array[ShaderMaterial] = []

func _ready() -> void:
	Mesher.clear(self)
	mats.clear()
	var Y := direction.normalized(); var X := (slot_toward - Y * Y.dot(slot_toward)).normalized()
	basis = Basis(X, Y, X.cross(Y)); position = Y * from_radius
	var h := Mesher.new(); var g := Mesher.new(); var b := Mesher.new(); var r := radius; var c := .35; var L := length
	var hw := deg_to_rad(slot_width / 2); var s0 := (L - slot_length) / 2; var s1 := L - s0; var far := Vector2(0, L / 2)
	h.lathe(PackedVector2Array([Vector2(.01, 0), Vector2(r - c, 0), Vector2(r, c), Vector2(r, s0)]), 0, TAU, 64)
	h.lathe(PackedVector2Array([Vector2(r, s1), Vector2(r, L - c), Vector2(r - c, L), Vector2(r - .6, L), Vector2(r - .8, L - .3)]), 0, TAU, 64)
	h.lathe(PackedVector2Array([Vector2(r, s0), Vector2(r, s1), far]), hw, TAU - hw, 56); _drop(h, 56)
	g.lathe(PackedVector2Array([Vector2(r - .12, s0), Vector2(r - .12, s1), far]), -hw, hw, 12); _drop(g, 12)
	for i in g.uv.size(): g.uv[i] = Vector2(g.uv[i].y, g.uv[i].x + 1.2)                     # along the drum, up the glass
	for i in 9:                                                                             # ribs across the slot
		var y := lerpf(s0, s1, i / 8.0)
		b.lathe(PackedVector2Array([Vector2(r - .2, y - .09), Vector2(r + .03, y - .09), Vector2(r + .03, y + .09), Vector2(r - .2, y + .09)]), -hw, hw, 12, true)
	for x: float in [-hw, 0, hw]:
		var d := Vector3(cos(x), 0, sin(x)) * (r - .03); b.bar(d + Vector3.UP * s0, d + Vector3.UP * s1, d, .14, .2)
	if glass_end:
		var e := Mesher.new(); e.lathe(PackedVector2Array([Vector2(.01, L - .28), Vector2(r - .75, L - .28), Vector2(1, 0)]), 0, TAU, 48); _drop(e, 48)
		for i in e.uv.size(): e.uv[i] = Vector2(e.v[i].z + 4, e.v[i].x + 1.2)
		_mat(e.commit(self, "_End", null, 1, false), 3.0)
		for k in 3: var a := PI * k / 3; var d := Vector3(cos(a), 0, sin(a)) * 3.3; b.bar(-d + Vector3.UP * (L - .2), d + Vector3.UP * (L - .2), Vector3.UP, .12, .2)
	h.commit(self, "_Hull", load("res://places/armillary/parts/exterior/hull.tres"), 1 | 1024)
	b.commit(self, "_Ribs", load("res://places/armillary/materials/steel_lattice.tres"), 1 | 1024)
	_mat(g.commit(self, "_Slot", null, 1, false), 2.6)

func _drop(m: Mesher, seg: int) -> void:
	var k := m.v.size() - seg * 6
	m.v.resize(k); m.n.resize(k); m.uv.resize(k); m.uv2.resize(k); m.col.resize(k)

func _mat(mi: MeshInstance3D, h: float) -> void:
	var g := ShaderMaterial.new(); g.shader = load("res://places/armillary/parts/exterior/lit_room.gdshader")
	g.set_shader_parameter("energy", energy); g.set_shader_parameter("height", h); g.set_shader_parameter("depth", 5.0); g.set_shader_parameter("bay", 50.0); g.set_shader_parameter("seed", seed); g.set_shader_parameter("dark_bays", .35)
	mi.material_override = g; mats.append(g)
