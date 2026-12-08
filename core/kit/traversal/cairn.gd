@tool
class_name Cairn
extends Node3D
## A cairn: a pile of rough stones tapering to a point, built from `seed` (docs/recipes/traversal.md).
## Origin = the ground at its centre; it sinks `sink` m so it sits in uneven ground. One mesh,
## one cylinder collider. Prefabs: assets/shared/prefabs/traversal/cairn_small.tscn, cairn_tall.tscn.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var height := 1.1:
	set(v): height = v; _queue()
@export var radius := 0.55:                ## of the base
	set(v): radius = v; _queue()
@export var sink := 0.12:
	set(v): sink = v; _queue()
@export var material: Material:            ## trail_stone.tres
	set(v): material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var m := TM.new()
	var y := -sink
	var r := radius
	var lean := Vector2(rng.randf_range(-0.05, 0.05), rng.randf_range(-0.05, 0.05))
	while y < height - 0.05:
		var f := clampf((y + sink) / (height + sink), 0.0, 1.0)
		var layer_r := radius * (1.0 - 0.78 * f)
		var th := lerpf(0.2, 0.11, f) * rng.randf_range(0.85, 1.15)
		var count := maxi(1, roundi(layer_r / 0.13))
		var off := Vector3(lean.x * f, 0, lean.y * f) * height
		if count <= 2:
			var sz := Vector3(layer_r * 2.0 * rng.randf_range(0.9, 1.2), th, layer_r * 1.7 * rng.randf_range(0.9, 1.2))
			m.stone("s", off + Vector3(0, y + th * 0.5, 0), Basis(Vector3.UP, rng.randf() * TAU), sz, rng, 0.2)
		else:
			# a ring of stones round a core stone
			m.stone("s", off + Vector3(0, y + th * 0.5, 0), Basis(Vector3.UP, rng.randf() * TAU), Vector3(layer_r * 1.2, th * 0.95, layer_r * 1.1), rng, 0.2)
			for i in count:
				var a := TAU * (i + rng.randf_range(-0.2, 0.2)) / count
				var rr := layer_r * rng.randf_range(0.6, 0.8)
				var sl := layer_r * rng.randf_range(0.55, 0.85)
				var c := off + Vector3(cos(a) * rr, y + th * 0.5 + rng.randf_range(-0.02, 0.02), sin(a) * rr)
				var bas := Basis(Vector3.UP, -a) * Basis(Vector3.FORWARD, rng.randf_range(-0.12, 0.12))
				m.stone("s", c, bas, Vector3(sl, th, sl * rng.randf_range(0.6, 0.9)), rng, 0.22)
		y += th * 0.82
	# a capstone, slightly tipped
	m.stone("s", Vector3(lean.x, 0, lean.y) * height + Vector3(0, height, 0), Basis(Vector3.RIGHT, rng.randf_range(-0.2, 0.2)) * Basis(Vector3.UP, rng.randf() * TAU),
		Vector3(0.16, 0.14, 0.12) * rng.randf_range(0.9, 1.3), rng, 0.25)
	m.commit(self, {"s": material}, true, material)
	var body := TM.body(self, "stone")
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = radius * 0.8; cyl.height = height + sink
	cs.shape = cyl
	cs.position = Vector3(0, (height - sink) * 0.5, 0)
	body.add_child(cs)
