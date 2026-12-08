@tool
class_name RopeRail
extends Node3D
## A handrail along a polyline for exposed paths, ledges and cliff edges (docs/recipes/traversal.md):
## posts (timber) or iron stanchions every `post_spacing` m with a rope or chain hanging between them.
## `points` are local; with `snap` each post stands on the ground (Terrain/Snowfield) under it.
## `guard` adds an invisible 1.2 m wall along the line so the player can't step off the edge there
## (and `wander walk` won't route over it). One mesh for the whole run.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -8)]):
	set(v): points = v; _queue()
@export var snap := true:
	set(v): snap = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
@export_enum("rope", "chain") var kind := "rope":
	set(v): kind = v; _queue()
@export_enum("timber", "iron") var posts := "timber":
	set(v): posts = v; _queue()
@export var height := 0.95:               ## rope/chain height at the posts
	set(v): height = v; _queue()
@export var post_spacing := 2.4:
	set(v): post_spacing = v; _queue()
@export var droop := 0.12:                ## sag between posts
	set(v): droop = v; _queue()
@export var lower_rope := false:          ## a second rope at half height
	set(v): lower_rope = v; _queue()
@export var guard := true:
	set(v): guard = v; _queue()
@export var timber_material: Material:    ## trail_timber_dark.tres
	set(v): timber_material = v; _queue()
@export var rope_material: Material:      ## trail_rope.tres
	set(v): rope_material = v; _queue()
@export var iron_material: Material:      ## trail_iron.tres (chain, stanchions)
	set(v): iron_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild.call_deferred()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	if points.size() < 2: return
	var g := TM.find_ground(self, ground) if snap else null
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	# post positions: every corner, and evenly between at <= post_spacing
	var bases := PackedVector3Array()
	for i in range(1, points.size()):
		var a := points[i - 1]; var b := points[i]
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var k := maxi(1, ceili(L / post_spacing - 0.01))
		for j in range(0 if i == 1 else 1, k + 1):
			bases.append(a.lerp(b, float(j) / k))
	for i in bases.size():
		if g != null:
			bases[i].y = TM.to_local_y(self, bases[i], TM.ground_y(self, g, bases[i]))
	var m := TM.new()
	var tops := PackedVector3Array()
	for i in bases.size():
		var p := bases[i]
		var lean := Vector3(rng.randf_range(-0.02, 0.02), 0, rng.randf_range(-0.02, 0.02))
		var top := p + Vector3.UP * height + lean
		if posts == "timber":
			m.pole("timber", p + Vector3.DOWN * 0.4, top + Vector3.UP * 0.1, 0.055 + rng.randf_range(0.0, 0.01), 6)
		else:
			m.pole("iron", p + Vector3.DOWN * 0.2, top + Vector3.UP * 0.03, 0.017, 6)
			m.tube("iron", top + Vector3(-0.035, 0, 0), top + Vector3(0.035, 0, 0), 0.03, 6, true)   # eye
		tops.append(top)
	for i in range(1, tops.size()):
		var a := tops[i - 1]; var b := tops[i]
		var segs := maxi(3, ceili(a.distance_to(b) / 0.4))
		if kind == "rope":
			m.rope("rope", a, b, 0.016, droop, segs, 5)
			if lower_rope:
				m.rope("rope", a + Vector3.DOWN * height * 0.5, b + Vector3.DOWN * height * 0.5, 0.013, droop * 0.7, segs, 4)
		else:
			_chain(m, a, b, droop)
	if guard:
		var walls := TM.new()
		for i in range(1, bases.size()):
			walls.wall(bases[i - 1], bases[i], -0.3, 1.2)
		walls.commit_collision(self)
	m.commit(self, {"timber": timber_material, "rope": rope_material, "iron": iron_material}, true, timber_material)

## Chain: alternate flat and upright links (thin boxes) along the hanging curve.
func _chain(m: TM, a: Vector3, b: Vector3, sag: float) -> void:
	var L := a.distance_to(b)
	var link := 0.07
	var n := maxi(2, ceili(L / link))
	var prev := a
	for i in range(1, n + 1):
		var t := float(i) / n
		var p := a.lerp(b, t) + Vector3.DOWN * sag * 4.0 * t * (1.0 - t)
		var d := p - prev
		var side := d.cross(Vector3.UP).normalized()
		var up := side.cross(d.normalized()) if i % 2 == 0 else side
		# a link = two parallel bars, open in the middle
		for s: float in [-1.0, 1.0]:
			m.timber("iron", prev + up * s * 0.011, p + up * s * 0.011, 0.007, 0.007, up)
		prev = p
