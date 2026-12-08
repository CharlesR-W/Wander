@tool
class_name SeqStep
extends Resource
## One timed step of a Sequence (core/kit/events/sequence.gd, docs/recipes/events.md). Written as a
## sub_resource in the place scene. `target` is relative to the Sequence (empty = the Sequence itself).
## Kinds:
##  tween   — `property` goes from `from` (null = whatever it was before this step) to `to` over
##            `duration` with `trans`/`easing`; `relative` adds `to` to the start value. Runs backwards too.
##  set     — `property` becomes `to` at `at` (and goes back when the sequence plays backwards).
##            Show/hide (`visible`), particles (`emitting`), a looped sound (`playing`), collision
##            (`process_mode` 4 = disabled), anything.
##  sound   — plays `stream` as a one-shot 3D sound at the target (a Node3D), or, with no stream, plays
##            the target AudioStreamPlayer(3D). Forward only unless `both_ways`.
##  call    — calls `method` (with `args`) on the target; `reverse_method` when played back over it.
##  fire    — sets another Sequence going (play; reverse when played back; jumps when this one jumps).
##            Any other node: `method` (default `trigger`).
##  weather — the place's Weather changes to look `state` over `duration` s (`look` is added to its
##            `looks` if it lacks that name). Played back, it returns to the look it left.
## `property` takes Godot's indexed form: "position:y", "rotation_degrees:z", "light_energy",
## "material_override:emission_energy_multiplier", "instance_shader_parameters/intensity".

@export_enum("tween", "set", "sound", "call", "fire", "weather") var kind := "tween"
## Seconds from the start of the sequence.
@export var at := 0.0
## tween / weather: seconds the change takes.
@export var duration := 1.0
@export var target: NodePath
@export var property := ""
## tween: end value; set: the value.
@export var to: Variant
## tween: start value; null = the value before this step (the scene's value, or the `to` of the
## previous step on the same property).
@export var from: Variant
@export var relative := false
@export var trans: Tween.TransitionType = Tween.TRANS_SINE
@export var easing: Tween.EaseType = Tween.EASE_IN_OUT
@export_group("Sound")
@export var stream: AudioStream
@export var volume_db := 0.0
@export var pitch := 1.0
## Distance (m) at which the sound is at `volume_db`; it falls off beyond.
@export var unit_size := 10.0
## 0 = no limit.
@export var max_distance := 0.0
@export var both_ways := false
@export_group("Call")
@export var method: StringName
@export var args: Array = []
@export var reverse_method: StringName
@export_group("Weather")
@export var state := ""
@export var look: Environment
@export_group("")


## Shorthand for scripts that generate steps (the set pieces).
static func tw(at_: float, target_: NodePath, property_: String, to_: Variant, duration_: float,
		from_: Variant = null, trans_ := Tween.TRANS_SINE, easing_ := Tween.EASE_IN_OUT, relative_ := false) -> SeqStep:
	var s := SeqStep.new()
	s.kind = "tween"; s.at = at_; s.target = target_; s.property = property_; s.to = to_
	s.duration = duration_; s.from = from_; s.trans = trans_; s.easing = easing_; s.relative = relative_
	return s


static func put(at_: float, target_: NodePath, property_: String, value: Variant) -> SeqStep:
	var s := SeqStep.new()
	s.kind = "set"; s.at = at_; s.target = target_; s.property = property_; s.to = value
	return s


static func snd(at_: float, target_: NodePath, stream_: AudioStream, volume := 0.0, pitch_ := 1.0, unit := 10.0) -> SeqStep:
	var s := SeqStep.new()
	s.kind = "sound"; s.at = at_; s.target = target_; s.stream = stream_
	s.volume_db = volume; s.pitch = pitch_; s.unit_size = unit
	return s


static func fire(at_: float, target_: NodePath) -> SeqStep:
	var s := SeqStep.new()
	s.kind = "fire"; s.at = at_; s.target = target_
	return s
