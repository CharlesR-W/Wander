@tool
class_name RelicDoorway
extends Relic
## A colossal free-standing doorway (docs/recipes/relics.md): two battered posts, a lintel and cornice,
## a stepped plinth you can walk up and through, optional great door leaves, and optionally "a different
## sky" in the opening (`portal`). Origin = the ground at the centre of the threshold; you walk through
## along Z; the front is -Z (the leaves swing toward it).
##   opening   clear width x height (m). 6 x 14 reads from 300 m; 3 x 7 is a garden folly.
##   leaves    none / closed pair; `open_amount` 0 shut .. 1 open (100 deg). Tween it, or open()/close().
##   state     intact / broken (lintel down in front of it, one post snapped, no leaves).
##   portal    the opening shows another sky (relic_portal.gdshader: `portal_*` colours) while open.
## Collision: posts, lintel, plinth with ramps on both faces (the player can't climb 0.15 m+ steps),
## leaves (AnimatableBody3D, they push the player). Data: metadata/pad on the prefabs.

@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var trim := "bronze":            ## the leaves and their studs
	set(v): trim = v; _queue()
@export var opening := Vector2(6.0, 14.0):
	set(v): opening = v; _queue()
@export var post := 2.6:                  ## post width (along X)
	set(v): post = v; _queue()
@export var depth := 2.4:                 ## post depth (along Z)
	set(v): depth = v; _queue()
@export var steps := 4:                   ## plinth steps each side (0 = none)
	set(v): steps = v; _queue()
@export var sink := 1.0:                  ## how far the footing goes below the origin
	set(v): sink = v; _queue()
@export_enum("none", "pair") var leaves := 1:
	set(v): leaves = v; _queue()
@export_range(0.0, 1.0) var open_amount := 0.35:
	set(v):
		open_amount = v
		_apply_open()
@export_enum("intact", "broken") var state := 0:
	set(v): state = v; _queue()
@export var portal := false:
	set(v): portal = v; _queue()
@export var portal_zenith := Color(0.22, 0.2, 0.42):
	set(v): portal_zenith = v; _queue()
@export var portal_horizon := Color(1.0, 0.52, 0.28):
	set(v): portal_horizon = v; _queue()
@export var portal_sun := Color(1.0, 0.85, 0.55):
	set(v): portal_sun = v; _queue()
@export var swing_seconds := 6.0
@export var sound: AudioStream            ## played by open()/close() at the doorway

const PORTAL := preload("res://core/kit/relics/relic_portal.gdshader")
var _hinges: Array[Node3D] = []
var _portal_mi: MeshInstance3D
var _tween: Tween


func _plinth_h() -> float:
	return steps * 0.25


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var W := opening.x
	var H := opening.y
	var P := post
	var D := depth
	var y0 := _plinth_h()
	var half_out := W / 2 + P
	var LT := maxf(2.0, H * 0.2)          # lintel height
	var broken := state == 1
	# --- plinth: a platform under the posts and the threshold, with steps down both faces
	if steps > 0:
		var pw := W + 2 * P + 2.4
		for i in steps:
			var run := 0.6
			var ext := (steps - i) * run
			var ytop := (i + 1) * 0.25
			m.box("s", T(Vector3(0, (ytop - sink) / 2, 0)), Vector3(pw + ext * 0.5, ytop + sink, D + 1.2 + 2 * ext))
		# ramps for the player and the navmesh (front and back)
		var L := steps * 0.6
		var slope := atan2(y0, L)
		var rl := sqrt(L * L + y0 * y0)
		for sg in [-1.0, 1.0]:
			col_box(T(Vector3(0, y0 / 2 - 0.15 * cos(slope), sg * (D / 2 + 0.6 + L / 2)), Vector3(rad_to_deg(slope) * sg, 0, 0)),
				Vector3(pw, 0.3, rl))
		col_box(T(Vector3(0, (y0 - sink) / 2, 0)), Vector3(pw, y0 + sink, D + 1.2))
	# --- posts: battered (the outer face leans in), on a base block, with a capital band
	for sg in [-1.0, 1.0]:
		var xi: float = sg * W / 2
		var xo: float = sg * half_out
		var cx := (xi + xo) / 2
		var hp := H if not (broken and sg > 0) else H * 0.62
		# base block
		m.box("s", T(Vector3(cx + sg * 0.15, y0 + 0.6, 0)), Vector3(P + 0.7, 1.2, D + 0.6))
		var bot := PackedVector2Array([Vector2(xi, -D / 2), Vector2(xo, -D / 2), Vector2(xo, D / 2), Vector2(xi, D / 2)])
		var lean := 0.07 * hp
		var top := PackedVector2Array([Vector2(xi, -D / 2 + 0.1), Vector2(xo - sg * lean, -D / 2 + 0.1), Vector2(xo - sg * lean, D / 2 - 0.1), Vector2(xi, D / 2 - 0.1)])
		m.loft("s", Transform3D.IDENTITY, bot, top, y0 + 1.2, y0 + hp)
		if broken and sg > 0:
			# a snapped top: a tilted cap block and rubble at the foot
			m.box("s", T(Vector3(cx - sg * 0.3, y0 + hp + 0.4, 0.2), Vector3(8, 0, 14)), Vector3(P * 0.8, 0.9, D * 0.8))
			for k in 4:
				var rp := Vector3(cx + rng.randf_range(-2.5, 2.5), y0 + 0.3, rng.randf_range(-D * 0.5 - 3.0, -D * 0.5 - 0.6))
				m.box("s", T(rp, Vector3(rng.randf_range(-20, 20), rng.randf() * 90, rng.randf_range(-20, 20))), Vector3(1, 0.7, 0.9) * rng.randf_range(0.6, 1.3))
		else:
			# capital band
			m.box("s", T(Vector3(cx - sg * lean * 0.5, y0 + hp - 0.35, 0)), Vector3(P - lean + 0.4, 0.7, D + 0.25))
		col_box(T(Vector3(cx, y0 + hp / 2, 0)), Vector3(P, hp, D))
		# architrave bands round the opening, front and back (the inner reveal)
		for fz in [-1.0, 1.0]:
			d.box("s", T(Vector3(xi + sg * 0.25, y0 + 1.2 + (hp - 1.2) / 2 - (0.0 if not (broken and sg > 0) else 0.0), fz * (D / 2 + 0.08))), Vector3(0.5, hp - 1.2, 0.16))
	# --- lintel and cornice
	var lw := 2 * half_out + 0.6
	if not broken:
		m.box("s", T(Vector3(0, y0 + H + LT / 2, 0)), Vector3(lw, LT, D + 0.2))
		m.box("s", T(Vector3(0, y0 + H + LT + 0.3, 0)), Vector3(lw + 0.9, 0.6, D + 1.0))
		m.box("s", T(Vector3(0, y0 + H + LT + 0.85, 0)), Vector3(lw + 0.3, 0.5, D + 0.5))
		for fz in [-1.0, 1.0]:
			d.box("s", T(Vector3(0, y0 + H + 0.25, fz * (D / 2 + 0.18))), Vector3(W + 1.0, 0.5, 0.16))
			# a keystone-like tablet over the opening
			d.box("s", T(Vector3(0, y0 + H + LT * 0.55, fz * (D / 2 + 0.12))), Vector3(W * 0.35, LT * 0.5, 0.2))
		col_box(T(Vector3(0, y0 + H + LT / 2 + 0.5, 0)), Vector3(lw + 0.9, LT + 1.0, D + 1.0))
	else:
		# the lintel lies broken in two in front of the doorway, half sunk
		var gz := -D / 2 - 2.0 - LT
		var a := T(Vector3(-lw * 0.22, LT * 0.35, gz), Vector3(0, 9, -4))
		var b := T(Vector3(lw * 0.3, LT * 0.3, gz - 1.6), Vector3(12, -14, 6))
		m.box("s", a, Vector3(lw * 0.55, LT, D + 0.2))
		m.box("s", b, Vector3(lw * 0.42, LT, D + 0.2))
		m.box("s", T(Vector3(lw * 0.05, 0.35, gz + 3.2), Vector3(20, 40, 75)), Vector3(lw * 0.3, 0.6, D + 0.9))
		col_box(a, Vector3(lw * 0.55, LT, D + 0.2))
		col_box(b, Vector3(lw * 0.42, LT, D + 0.2))
	add_mesh(m, {"s": stuff})
	add_mesh(d, {"s": stuff}, null, "Detail", true)
	# --- leaves
	_hinges.clear()
	if leaves == 1 and not broken:
		for sg in [-1.0, 1.0]:
			var hinge := Node3D.new()
			hinge.name = "HingeL" if sg < 0 else "HingeR"
			hinge.position = Vector3(sg * W / 2, y0, -D / 2 + 0.35)
			add_node(hinge)
			_hinges.append(hinge)
			var leaf := AnimatableBody3D.new()
			leaf.name = "Leaf"
			leaf.sync_to_physics = false
			hinge.add_child(leaf)
			var lm := new_mesh()
			var lwid := W / 2 - 0.02
			var cxl: float = -sg * lwid / 2
			lm.box("t", T(Vector3(cxl, H / 2, 0)), Vector3(lwid, H - 0.02, 0.35))
			# raised panels and studs on the front face
			var rows := 4
			for r in rows:
				var ph := (H - 1.2) / rows
				var py := 0.6 + ph * (r + 0.5)
				lm.box("t", T(Vector3(cxl, py, -0.2)), Vector3(lwid - 0.7, ph - 0.45, 0.1))
				lm.box("t", T(Vector3(cxl, py, 0.2)), Vector3(lwid - 0.7, ph - 0.45, 0.1))
			for r in 9:
				lm.box("t", T(Vector3(cxl + (lwid / 2 - 0.18) * -sg, 0.5 + (H - 1.0) * r / 8.0, -0.2)), Vector3(0.16, 0.16, 0.12))
			# the great ring handle
			lm.ring("t", T(Vector3(-sg * (lwid - 0.8), H * 0.42, -0.32), Vector3(90, 0, 0)), 0.42, RelicMesh.ngon(0.06, 6), 20, 0.0, 360.0, true)
			var mi := MeshInstance3D.new()
			mi.name = "Mesh"
			mi.mesh = lm.commit({"t": mat(trim, true)})
			leaf.add_child(mi)
			mi.set_instance_shader_parameter("ground_y", global_position.y if is_inside_tree() else 0.0)
			if collide:
				var cs := CollisionShape3D.new()
				var bs := BoxShape3D.new()
				bs.size = Vector3(lwid, H, 0.4)
				cs.shape = bs
				cs.position = Vector3(cxl, H / 2, 0)
				leaf.add_child(cs)
	# --- portal sky in the opening
	_portal_mi = null
	if portal and not broken:
		var q := QuadMesh.new()
		q.size = Vector2(W, H)
		var sm := ShaderMaterial.new()
		sm.shader = PORTAL
		sm.set_shader_parameter("zenith", portal_zenith)
		sm.set_shader_parameter("horizon", portal_horizon)
		sm.set_shader_parameter("sun", portal_sun)
		sm.set_shader_parameter("noise_tex", RelicLook.NOISE)
		q.material = sm
		_portal_mi = MeshInstance3D.new()
		_portal_mi.name = "Portal"
		_portal_mi.mesh = q
		_portal_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_portal_mi.position = Vector3(0, y0 + H / 2, 0.15)
		add_node(_portal_mi)


func _after_build() -> void:
	_apply_open()


func _apply_open() -> void:
	var a := clampf(open_amount, 0.0, 1.0) * 100.0
	for h in _hinges:
		if is_instance_valid(h):
			h.rotation_degrees.y = a if h.name == "HingeL" else -a
	if is_instance_valid(_portal_mi):
		_portal_mi.visible = open_amount > 0.02 or leaves == 0


## Swing the leaves open over `seconds` (default swing_seconds).
func open(seconds := -1.0) -> void:
	_swing_to(1.0, seconds)


func close(seconds := -1.0) -> void:
	_swing_to(0.0, seconds)


func toggle() -> void:
	_swing_to(0.0 if open_amount > 0.5 else 1.0, -1.0)


func _swing_to(v: float, seconds: float) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "open_amount", v, swing_seconds if seconds < 0.0 else seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if sound:
		var p := AudioStreamPlayer3D.new()
		p.stream = sound
		p.unit_size = 20.0
		p.position = Vector3(0, opening.y * 0.5, 0)
		add_child(p)
		p.play()
		p.finished.connect(p.queue_free)
