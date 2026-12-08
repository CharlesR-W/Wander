@tool
class_name Sequence
extends Node3D
## Things that happen, written as data (docs/recipes/events.md). A list of timed `steps` (SeqStep
## sub_resources in the .tscn): tween any property from A to B with easing, set a property (show/hide,
## particles on, a loop playing, collision off), play a sound, call a method, fire another Sequence,
## change the Weather's look. No per-level code.
##
## Starting it (the trigger contract, shared by every event node): anything calls `trigger()`.
##  - TriggerZone (walk into an area), GazeTrigger (look at something for a moment), an Actuator lever
##    or crank (core/kit/traversal/actuator.gd: `target` = this node, `method` = "trigger"), a Bell,
##    or another Sequence's `fire` step.
##  - `trigger()` plays it forward; with `reversible` it toggles (forward, then back on the next
##    trigger). `one_shot` (default) = it only ever plays once. `play()`, `reverse()`, `toggle()`,
##    `stop()`, `jump_to_end()`, `jump_to_start()` and `seek_to(t)` are there too.
##  - Signals `started(forward)` and `finished(forward)`.
##
## The state is a pure function of the playhead `t`, so it runs backwards, jumps to its end or start
## instantly and is the same at the same `t` however it got there (deterministic under the harness's
## fixed 30 fps). A property's value before its first step is whatever the scene says; tweens with no
## `from` start from the previous value.
##
## Harness (no harness edits needed):
##  - `wander walk`: with `walk_done` (default) the sequence starts at its end and ignores triggers,
##    so a bridge that only exists after its event is there for the navmesh and the walker.
##  - `wander shots` / `perf`: each view shows the start state unless something says otherwise:
##    the shot marker's `metadata/events` ("done", "start", or {"NodeName": "done" | "start" | seconds,
##    "*": default}), else env WANDER_EVENTS ("done", "start" or "Name=done,Other=2.5"), else this
##    node's `preview_time` (>= 0: that moment) or `preview_done`. Looping sequences run from
##    `preview_time` in every view, so a sweeping beam is caught at the same angle each run.
##    Sequences driven by another's `fire` step follow their driver.

signal started(forward: bool)
signal finished(forward: bool)

@export var steps: Array[SeqStep] = []
## Set going when this one finishes (`then_delay` s later): the second NodePath that wires a chain
## (a bell's answer lights the beacon; the beacon's light drains the pool). They play back with it.
@export var then: Array[NodePath] = []
@export var then_delay := 0.0
@export var autoplay := false
## Plays once only (ignored when `reversible`).
@export var one_shot := true
## `trigger()` toggles: forward, then back.
@export var reversible := false
## Runs round and round once started (a sweeping beam, a turning wheel).
@export var loop := false
@export var speed := 1.0
## Begin at the end (a door that starts open).
@export var start_done := false
@export_group("Harness")
## Shots show the end state when no marker or WANDER_EVENTS says.
@export var preview_done := false
## >= 0: shots show this moment (s) instead; for a loop, the phase it runs from.
@export var preview_time := -1.0
## `wander walk` runs with the end state (and triggers ignored).
@export var walk_done := true
@export_group("")

## Playhead, seconds.
var t := 0.0
var _dir := 0
var _fwd := false
var _played := false
var _locked := false
var _len := 0.0
var _chans: Array = []
var _acts: Array = []
var _set_up := false
var _driven := false
var _watch := false
var _view_xf := Transform3D()


func _ready() -> void:
	if Engine.is_editor_hint(): return
	add_to_group("event_sequence")
	set_process(false)
	_setup.call_deferred()


## Set pieces (subclasses) return the steps they generate; `steps` from the scene run after them.
func _generated_steps() -> Array[SeqStep]:
	return []


func length() -> float:
	_setup()
	return _len


func is_done() -> bool:
	return _fwd and t >= _len and _dir == 0


func is_running() -> bool:
	return _dir != 0


func trigger() -> void:
	if reversible: toggle()
	else: play()


func play() -> void:
	if _locked or (one_shot and _played and not reversible): return
	_played = true
	_run(1)


func reverse() -> void:
	if _locked: return
	_run(-1)


func toggle() -> void:
	if _locked: return
	_played = true
	_run(-1 if _fwd else 1)


func stop() -> void:
	_dir = 0


func jump_to_end() -> void:
	_setup()
	if loop:
		t = maxf(preview_time, 0.0)
		_fwd = true
		_dir = 1
		_refresh(true)
		set_process(true)
		return
	t = _len
	_fwd = true
	_dir = 0
	_refresh(true)


func jump_to_start() -> void:
	_setup()
	t = 0.0
	_fwd = false
	_dir = 0
	_refresh(true)


func seek_to(time: float) -> void:
	_setup()
	t = clampf(time, 0.0, _len)
	_fwd = true
	_dir = 0
	_refresh(true)


# ------------------------------------------------------------------ internals

func _run(d: int) -> void:
	_setup()
	if d > 0 and t >= _len and not loop:
		_reset_silent()   # played again from the end (a bell rung twice): start over, nothing undone
	if d < 0 and t <= 0.0:
		return
	_dir = d
	_fwd = d > 0
	set_process(true)
	started.emit(d > 0)
	_refresh(false)


func _reset_silent() -> void:
	t = 0.0
	_fwd = false
	for a in _acts: a["done"] = false
	_apply_chans()


func _setup() -> void:
	if _set_up or Engine.is_editor_hint(): return
	_set_up = true
	var all: Array[SeqStep] = _generated_steps()
	all.append_array(steps)
	all = all.filter(func(s): return s != null)
	all.sort_custom(func(a: SeqStep, b: SeqStep): return a.at < b.at)
	var by_key := {}
	_len = 0.0
	for s: SeqStep in all:
		var node: Node = self if s.target.is_empty() else get_node_or_null(s.target)
		if node == null:
			push_warning("Sequence %s: no node at %s" % [get_path(), s.target])
			continue
		var end := s.at + (s.duration if s.kind in ["tween", "weather"] else 0.0)
		_len = maxf(_len, end)
		if s.kind in ["tween", "set"]:
			if s.property == "":
				push_warning("Sequence %s: a %s step without a property" % [get_path(), s.kind]); continue
			var key := "%d|%s" % [node.get_instance_id(), s.property]
			var ch: Dictionary = by_key.get(key, {})
			if ch.is_empty():
				var rest: Variant = _read(node, s.property)
				ch = {"node": node, "prop": s.property, "rest": rest, "last": rest, "segs": []}
				by_key[key] = ch
				_chans.append(ch)
			var prev: Variant = ch["segs"][-1]["to"] if ch["segs"].size() > 0 else ch["rest"]
			var from: Variant = _like(s.from, prev) if (s.kind == "tween" and s.from != null) else prev
			var to: Variant = _like(s.to, prev)
			if s.kind == "tween" and s.relative and to != null:
				to = from + to
			ch["segs"].append({"at": s.at, "dur": s.duration if s.kind == "tween" else 0.0, "from": from, "to": to,
				"trans": s.trans, "ease": s.easing})
		else:
			_acts.append({"step": s, "node": node, "done": false, "prev": ""})
			if s.kind == "fire" and node is Sequence:
				(node as Sequence)._driven = true
	var after := _len + then_delay
	for p in then:
		var node := get_node_or_null(p)
		if node == null:
			push_warning("Sequence %s: no node at %s (then)" % [get_path(), p]); continue
		_acts.append({"step": SeqStep.fire(after, NodePath(p)), "node": node, "done": false, "prev": ""})
		if node is Sequence: (node as Sequence)._driven = true
		_len = maxf(_len, after)
	if Harness.active:
		var tasks: Array = Harness.job.get("tasks", [])
		if "walk" in tasks and walk_done:
			jump_to_end()
			_locked = true
		elif "walk" not in tasks:
			_watch = true
			set_process(true)
		return
	if start_done: jump_to_end()
	elif autoplay: play()


func _process(delta: float) -> void:
	if Engine.is_editor_hint(): return
	if _watch and not _driven: _watch_view()
	if _dir == 0:
		if not _watch: set_process(false)
		return
	var nt := t + delta * speed * _dir
	if _dir > 0 and nt >= _len:
		if loop and _len > 0.0:
			t = _len
			_refresh(false)
			_reset_silent()
			_fwd = true
			t = fmod(nt - _len, _len)
			_refresh(false)
			return
		t = _len
		_dir = 0
		_refresh(false)
		finished.emit(true)
		return
	if _dir < 0 and nt <= 0.0:
		t = 0.0
		_dir = 0
		_fwd = false
		_refresh(false)
		finished.emit(false)
		return
	t = nt
	_refresh(false)


func _refresh(jump: bool) -> void:
	_apply_chans()
	var back := _dir < 0 or (jump and not _fwd)
	var n := _acts.size()
	for i in n:
		var a: Dictionary = _acts[n - 1 - i] if back else _acts[i]
		var want := _passed(a["step"].at)
		if want == a["done"]: continue
		a["done"] = want
		_act(a, want, jump)


## Has the playhead passed time `at`? A step exactly at the playhead counts while moving forward.
func _passed(at: float) -> bool:
	return t > at or (is_equal_approx(t, at) and _fwd)


func _apply_chans() -> void:
	for ch in _chans:
		var v: Variant = ch["rest"]
		for seg in ch["segs"]:
			if not _passed(seg["at"]): break
			if seg["dur"] <= 0.0:
				v = seg["to"]
			else:
				v = _interp(seg, clampf((t - seg["at"]) / seg["dur"], 0.0, 1.0))
		var last: Variant = ch["last"]
		if typeof(last) == typeof(v) and last == v: continue
		ch["last"] = v
		_write(ch["node"], ch["prop"], v)


static func _interp(seg: Dictionary, k: float) -> Variant:
	var a: Variant = seg["from"]
	var b: Variant = seg["to"]
	if typeof(a) != typeof(b): return b if k >= 1.0 else a
	match typeof(a):
		TYPE_FLOAT, TYPE_VECTOR2, TYPE_VECTOR3, TYPE_VECTOR4, TYPE_COLOR:
			return Tween.interpolate_value(a, b - a, k, 1.0, seg["trans"], seg["ease"])
		TYPE_INT:
			return int(roundf(Tween.interpolate_value(float(a), float(b - a), k, 1.0, seg["trans"], seg["ease"])))
	return b if k >= 1.0 else a


## Ints written in a scene where the property is a float (`to = 8`) become floats.
static func _like(v: Variant, ref: Variant) -> Variant:
	if typeof(v) == TYPE_INT and typeof(ref) == TYPE_FLOAT: return float(v)
	if typeof(v) == TYPE_FLOAT and typeof(ref) == TYPE_INT: return int(v)
	return v


static func _read(node: Node, prop: String) -> Variant:
	return node.get_indexed(NodePath(prop)) if ":" in prop else node.get(prop)


static func _write(node: Node, prop: String, v: Variant) -> void:
	if ":" in prop: node.set_indexed(NodePath(prop), v)
	else: node.set(prop, v)


func _act(a: Dictionary, forward: bool, jump: bool) -> void:
	var s: SeqStep = a["step"]
	var n: Node = a["node"]
	match s.kind:
		"sound":
			if not jump and (forward or s.both_ways) and not Harness.active:
				_sound(s, n)
		"call":
			var m: StringName = s.method if forward else s.reverse_method
			if m != &"" and n.has_method(m):
				n.callv(m, s.args if forward else [])
		"fire":
			if n is Sequence:
				var q := n as Sequence
				if jump:
					if forward: q.jump_to_end()
					else: q.jump_to_start()
				elif forward and q.one_shot and not q.reversible and q.is_done():
					pass   # a one-shot already played (a bell rung twice doesn't relight its beacon)
				else:
					q._played = true
					q._run(1 if forward else -1)
			else:
				var m: StringName = (s.method if s.method != &"" else &"trigger") if forward else s.reverse_method
				if m != &"" and n.has_method(m): n.call(m)
		"weather":
			var w := _weather()
			if w == null:
				push_warning("Sequence %s: a weather step but no Weather in the place" % get_path()); return
			var secs := 0.0 if jump else s.duration / maxf(speed, 0.01)
			if forward:
				a["prev"] = w.state
				if s.look and not w.looks.has(s.state):
					w.looks[s.state] = s.look
				w.set_state(s.state, secs)
			elif a["prev"] != "":
				w.set_state(a["prev"], secs)


func _sound(s: SeqStep, n: Node) -> void:
	if s.stream == null:
		if n.has_method("play"): n.play()
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = s.stream
	p.volume_db = s.volume_db
	p.pitch_scale = s.pitch
	p.unit_size = s.unit_size
	p.max_distance = s.max_distance
	var host: Node = n if n is Node3D else self
	host.add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


func _weather() -> Node:
	return get_tree().get_first_node_in_group("weather") if is_inside_tree() else null


# ------------------------------------------------------------------ harness views

## The camera being rendered: the player's, or the harness's (its perf runs render into a SubViewport).
func _view_camera() -> Camera3D:
	if Harness.active:
		var sv = Harness.get("_perf_sv")
		if sv is SubViewport and (sv as SubViewport).get_camera_3d():
			return (sv as SubViewport).get_camera_3d()
	return get_viewport().get_camera_3d() if is_inside_tree() else null


func _watch_view() -> void:
	var cam := _view_camera()
	if cam == null: return
	var xf := cam.global_transform
	if xf.is_equal_approx(_view_xf): return
	_view_xf = xf
	var want: Variant = _preview_for(xf.origin)
	if want is String and want == "done":
		jump_to_end()
	elif want is String and want == "start":
		jump_to_start()
		_dir = 0
	elif want is float or want is int:
		if loop:
			t = clampf(float(want), 0.0, _len)
			_fwd = true
			_dir = 1
			_refresh(true)
		else:
			seek_to(float(want))


func _preview_for(pos: Vector3) -> Variant:
	# the marker the camera stands on: the nearest within 5 cm (a before/after pair from one spot is
	# two markers 1 cm apart); the spawn view is 1.62 m over the Spawn marker
	var spec: Variant = null
	var best := 0.05
	var found: Node = null
	for m in get_tree().get_nodes_in_group("shot"):
		if m is Node3D and (m as Node3D).global_position.distance_to(pos) < best:
			best = (m as Node3D).global_position.distance_to(pos); found = m
	for m in get_tree().get_nodes_in_group("spawn"):
		if m is Node3D and ((m as Node3D).global_position + Vector3(0, 1.62, 0)).distance_to(pos) < best:
			best = ((m as Node3D).global_position + Vector3(0, 1.62, 0)).distance_to(pos); found = m
	if found and found.has_meta("events"): spec = found.get_meta("events")
	if spec == null and OS.get_environment("WANDER_EVENTS") != "":
		var e := OS.get_environment("WANDER_EVENTS")
		if e in ["done", "start"]: spec = e
		else:
			var d := {}
			for part in e.split(","):
				var kv := part.split("=")
				if kv.size() == 2: d[kv[0].strip_edges()] = kv[1].strip_edges()
			spec = d
	var mine: Variant = (preview_time if preview_time >= 0.0 else ("done" if preview_done else "start"))
	if loop and preview_time < 0.0 and preview_done: mine = "done"
	if spec == null: return mine
	if spec is String: return spec if spec in ["done", "start"] else mine
	if spec is Dictionary:
		var v: Variant = spec.get(String(name), spec.get(name, spec.get("*", null)))
		if v == null: return mine
		if v is String and v.is_valid_float(): return float(v)
		return v
	return mine
