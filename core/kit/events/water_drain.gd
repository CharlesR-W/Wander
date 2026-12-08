@tool
class_name WaterDrain
extends Sequence
## A lake's water drops (or rises) to uncover a causeway, a sunken path, a door (docs/recipes/events.md).
## A Sequence: anything calls `trigger()`. `lake` = a WaterLake (core/kit/water/water_lake.gd); empty =
## the lake nearest this node (put the node at the lake's middle; the sounds play from it). Shape
## what is uncovered in the landform (a causeway ridge in the basin, e.g. 1 m under the level) and
## make the drop clear it. On trigger: a rumble, the sound of draining, and the surface sinks `drop` m
## over `duration` s; the lake's shore moves in with it, as the shallow water's fade follows the new
## depth. Then every wade wall of the lake where the water is no longer over the lake's `wade_depth`
## is switched off, so the uncovered ground is walkable. Negative `drop` raises it (walls stay).
## Workaround until the water kit has a level API: the surface mesh is moved down and its shader gets a
## copy with an `event_drop` uniform (see "Requests" in docs/recipes/events.md).

const FX = preload("res://core/kit/events/ev_fx.gd")

@export var lake: NodePath
@export var drop := 1.3
@export var duration := 14.0
@export var drain_sound: AudioStream
@export var rumble_sound: AudioStream

## Metres the water has dropped (driven by the sequence).
var level_drop := 0.0:
	set(v):
		level_drop = v
		_apply()
## Wade walls off where the remaining water is shallow (driven by the sequence).
var walls_off := false:
	set(v):
		walls_off = v
		_walls()

var _surf: MeshInstance3D
var _mat: ShaderMaterial


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var rumble := rumble_sound if rumble_sound else FX.stream("res://assets/shared/audio/sfx/ev_rumble.ogg")
	var drain := drain_sound if drain_sound else FX.stream("res://assets/shared/audio/sfx/ev_water_drain.ogg")
	if rumble: out.append(SeqStep.snd(0.0, NodePath(""), rumble, 2.0, 0.8, 40.0))
	if drain: out.append(SeqStep.snd(0.8, NodePath(""), drain, 0.0, 1.0, 40.0))
	out.append(SeqStep.tw(0.5, NodePath(""), "level_drop", drop, duration, 0.0, Tween.TRANS_SINE, Tween.EASE_IN_OUT))
	if drop > 0.0:
		out.append(SeqStep.put(0.5 + duration * 0.85, NodePath(""), "walls_off", true))
	return out


func _lake() -> Node:
	if not is_inside_tree(): return null
	if not lake.is_empty(): return get_node_or_null(lake)
	var best: Node = null
	var d := INF
	for l in get_tree().get_nodes_in_group("water_lake"):
		var e := Vector2(l.global_position.x - global_position.x, l.global_position.z - global_position.z).length()
		if e < d: d = e; best = l
	return best


func _apply() -> void:
	if Engine.is_editor_hint(): return
	var lk := _lake()
	if lk == null: return
	if _surf == null:
		if lk.has_method("build"): lk.build()
		_surf = lk.get_node_or_null("_Surface") as MeshInstance3D
		if _surf == null: return
		var m := _surf.material_override as ShaderMaterial
		if m and m.shader and "v_depth = UV2.x;" in m.shader.code:
			var sh := Shader.new()
			sh.code = m.shader.code.replace("varying float v_depth;", "varying float v_depth;\nuniform float event_drop = 0.0;") \
				.replace("v_depth = UV2.x;", "v_depth = UV2.x - event_drop;")
			_mat = m.duplicate() as ShaderMaterial
			_mat.shader = sh
			_surf.material_override = _mat
		else:
			push_warning("WaterDrain %s: the lake shader has changed; only the surface moves" % get_path())
	_surf.position.y = -level_drop
	if _mat: _mat.set_shader_parameter("event_drop", level_drop)


func _walls() -> void:
	if Engine.is_editor_hint(): return
	var lk := _lake()
	if lk == null: return
	if lk.has_method("build"): lk.build()
	var walls := lk.get_node_or_null("_WadeWalls")
	if walls == null: return
	var wade: float = lk.get("wade_depth") if lk.get("wade_depth") != null else 0.8
	for cs in walls.get_children():
		if not cs is CollisionShape3D: continue
		var p := (cs as CollisionShape3D).global_position
		var deep: float = lk.depth_at(p.x, p.z) - drop if lk.has_method("depth_at") else 0.0
		(cs as CollisionShape3D).set_deferred("disabled", walls_off and deep <= wade)
