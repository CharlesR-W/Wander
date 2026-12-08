@tool
class_name StoneDoor
extends Sequence
## A great stone door that grinds open (docs/recipes/events.md): a monolithic slab in a massive
## rubble portal (two jambs and a corniced lintel). A Sequence: anything calls `trigger()`.
## Origin = the ground at the middle of the threshold; the door's face looks toward +Z (the approach).
## `opens`: "sink" (down into the ground: the terrain hides it), "rise", "slide_left", "slide_right"
## (behind a jamb: make `jamb_width` >= `width`). On trigger: a rumble, the glyph on the slab glows,
## the slab shudders, then grinds open over `open_time` s with dust at its edge, and stops with a thud.
## `reversible` makes it close again on the next trigger. The slab is an AnimatableBody3D, so the
## doorway is blocked until it opens; with `walk_done` (default) `wander walk` finds it open.

const M = preload("res://core/kit/events/ev_mesh.gd")
const FX = preload("res://core/kit/events/ev_fx.gd")

@export var width := 3.0:
	set(v): width = v; _queue()
@export var height := 5.5:
	set(v): height = v; _queue()
@export var thickness := 0.7:
	set(v): thickness = v; _queue()
@export_enum("sink", "rise", "slide_left", "slide_right") var opens := "sink":
	set(v): opens = v; _queue()
@export var portal := true:
	set(v): portal = v; _queue()
@export var jamb_width := 1.4:
	set(v): jamb_width = v; _queue()
@export var lintel_height := 1.5:
	set(v): lintel_height = v; _queue()
@export var portal_depth := 2.2:
	set(v): portal_depth = v; _queue()
## A glowing ring carved on the slab's face.
@export var glyph := true:
	set(v): glyph = v; _queue()
@export var glyph_color := Color(0.55, 0.8, 1.0):
	set(v): glyph_color = v; _queue()
@export var glyph_energy := 3.0
@export var open_time := 7.0
@export var slab_material: Material = preload("res://assets/shared/prefabs/events/materials/ev_slab.tres"):
	set(v): slab_material = v; _queue()
@export var portal_material: Material = preload("res://assets/library/textures/old_stone_wall/old_stone_wall.tres"):
	set(v): portal_material = v; _queue()
@export var grind_sound: AudioStream
@export var rumble_sound: AudioStream
@export var thud_sound: AudioStream

var _queued := false


func _ready() -> void:
	_rebuild()
	super._ready()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _offset() -> Vector3:
	match opens:
		"rise": return Vector3(0, height + 0.1, 0)
		"slide_left": return Vector3(-(width + 0.05), 0, 0)
		"slide_right": return Vector3(width + 0.05, 0, 0)
	return Vector3(0, -(height + 0.15), 0)


func _rebuild() -> void:
	_queued = false
	FX.clear(self)
	# ---- the slab (moves: local triplanar material)
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	FX.add(self, body, "_Slab")
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	M.box(st, Vector3(-width * 0.5, 0.0, -thickness * 0.5), Vector3(width * 0.5, height, thickness * 0.5))
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = slab_material
	body.add_child(mi)
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(width, height, thickness)
	cs.shape = b
	cs.position = Vector3(0, height * 0.5, 0)
	body.add_child(cs)
	if glyph:
		var r := minf(width, height) * 0.3
		var ring := PackedVector2Array()
		for k in 9:
			var a := TAU * k / 8.0
			ring.append(Vector2(r + cos(a) * 0.06, sin(a) * 0.035 + 0.0))
		var g := MeshInstance3D.new()
		g.mesh = M.lathe(ring, 40)
		g.rotation_degrees.x = 90.0
		g.position = Vector3(0, height * 0.58, thickness * 0.5 + 0.005)
		var gm := StandardMaterial3D.new()
		gm.albedo_color = Color(0.1, 0.1, 0.1)
		gm.roughness = 0.4
		gm.emission_enabled = true
		gm.emission = glyph_color
		gm.emission_energy_multiplier = 0.0
		g.material_override = gm
		g.name = "Glyph"
		body.add_child(g)
		# a bar through the ring and a dot: a plain sigil, nothing to read
		var bar := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(0.08, r * 2.9, 0.06)
		bar.mesh = bm
		bar.material_override = gm
		bar.position = g.position + Vector3(0, -r * 0.2, 0)
		body.add_child(bar)
	var dust := FX.dust(Vector3(width * 0.5, 0.05, 0.25))
	dust.position = Vector3(0, 0.1 if opens != "rise" else height, thickness * 0.5 + 0.3)
	FX.add(self, dust, "_Dust")
	# ---- the portal (static)
	if portal:
		var ps := SurfaceTool.new()
		ps.begin(Mesh.PRIMITIVE_TRIANGLES)
		var hw := width * 0.5
		var d := portal_depth * 0.5
		var top := height + lintel_height
		for sx in [-1.0, 1.0]:
			var x0: float = sx * (hw + 0.02)
			var x1: float = sx * (hw + jamb_width)
			M.box(ps, Vector3(minf(x0, x1), -0.8, -d), Vector3(maxf(x0, x1), top, d))
			# a plinth course at the foot
			M.box(ps, Vector3(minf(x0, x1) - (0.12 if sx < 0 else 0.0), -0.8, -d - 0.12), Vector3(maxf(x0, x1) + (0.12 if sx > 0 else 0.0), 0.5, d + 0.12))
		M.box(ps, Vector3(-hw - 0.05, height + 0.02, -d), Vector3(hw + 0.05, top, d))
		M.box(ps, Vector3(-hw - jamb_width - 0.25, top, -d - 0.25), Vector3(hw + jamb_width + 0.25, top + 0.45, d + 0.25))   # cornice
		M.box(ps, Vector3(-hw - jamb_width * 0.6, top + 0.45, -d), Vector3(hw + jamb_width * 0.6, top + 0.9, d))
		var pm := MeshInstance3D.new()
		pm.mesh = ps.commit()
		pm.material_override = portal_material
		FX.add(self, pm, "_Portal")
		var pb := StaticBody3D.new()
		pb.set_meta("footstep", "stone")
		FX.add(self, pb, "_PortalBody")
		for sx in [-1.0, 1.0]:
			var c := CollisionShape3D.new()
			var bb := BoxShape3D.new()
			bb.size = Vector3(jamb_width, top + 0.8, portal_depth)
			c.shape = bb
			c.position = Vector3(sx * (hw + jamb_width * 0.5), (top - 0.8) * 0.5, 0)
			pb.add_child(c)
		var lc := CollisionShape3D.new()
		var lb := BoxShape3D.new()
		lb.size = Vector3(width + 0.1, lintel_height + 0.9, portal_depth)
		lc.shape = lb
		lc.position = Vector3(0, height + (lintel_height + 0.9) * 0.5, 0)
		pb.add_child(lc)


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var rumble := rumble_sound if rumble_sound else FX.stream("res://assets/shared/audio/sfx/ev_rumble.ogg")
	var grind := grind_sound if grind_sound else FX.stream("res://assets/shared/audio/sfx/ev_stone_grind.ogg")
	var thud := thud_sound if thud_sound else FX.stream("res://assets/shared/audio/sfx/out_rock_clatter.ogg")
	var slab := NodePath("_Slab")
	if rumble: out.append(SeqStep.snd(0.0, slab, rumble, 2.0, 0.9, 20.0))
	if glyph:
		out.append(SeqStep.tw(0.0, NodePath("_Slab/Glyph"), "material_override:emission_energy_multiplier", glyph_energy, 1.6, null, Tween.TRANS_SINE, Tween.EASE_IN))
	# a shudder before it gives
	var off := _offset()
	var side := Vector3(0.025, 0, 0)
	out.append(SeqStep.tw(1.3, slab, "position", side, 0.08))
	out.append(SeqStep.tw(1.38, slab, "position", -side, 0.1))
	out.append(SeqStep.tw(1.48, slab, "position", side * 0.5, 0.1))
	out.append(SeqStep.tw(1.58, slab, "position", Vector3.ZERO, 0.12))
	var t0 := 1.9
	if grind: out.append(SeqStep.snd(t0, slab, grind, 2.0, 1.0, 18.0))
	out.append(SeqStep.put(t0, NodePath("_Dust"), "emitting", true))
	out.append(SeqStep.tw(t0, slab, "position", off, open_time, Vector3.ZERO, Tween.TRANS_SINE, Tween.EASE_IN_OUT))
	out.append(SeqStep.put(t0 + open_time - 0.6, NodePath("_Dust"), "emitting", false))
	if thud: out.append(SeqStep.snd(t0 + open_time - 0.1, slab, thud, 0.0, 0.7, 12.0))
	if glyph:
		out.append(SeqStep.tw(t0 + open_time, NodePath("_Slab/Glyph"), "material_override:emission_energy_multiplier", glyph_energy * 0.35, 3.0))
	return out
