extends Node
## Frame-time helper the scaffold adds to every module place (docs/fast-levels/MODULES.md "Frame time").
## Visual only, applied once at load: every shadowed positional light in the place (Fixtures' internal
## lights included) keeps its light but stops casting shadows beyond `shadow_distance` m from the camera,
## fading over `fade` m, with Godot's own per-light distance fade. Measured on mod-cur (UHD 630): a
## shadowed omni costs about 2.4 ms wherever it is in view, a shadowed spot about 0.5 ms; a neighbour
## module's shadows, seen through a doorway, are not worth that. Lights that already fade are left alone.
## `light_distance` > 0 also fades the lights themselves out beyond it (off by default: a lit room seen
## down a corridor would go dark).

@export var enabled := true:
	set(v): enabled = v; if is_node_ready(): _apply()
@export var shadow_distance := 6.0:
	set(v): shadow_distance = v; if is_node_ready(): _apply()
@export var fade := 2.0
@export var light_distance := 0.0:
	set(v): light_distance = v; if is_node_ready(): _apply()

var _authored := {}   # Light3D -> [enabled, begin, shadow, length]

func _ready() -> void:
	_apply.call_deferred()   # after every Fixture has built its lights

func _all(n: Node) -> Array:
	var out := [n]
	for c in n.get_children(true):
		out.append_array(_all(c))
	return out

func _apply() -> void:
	for l in _authored:
		if is_instance_valid(l):
			var a: Array = _authored[l]
			l.distance_fade_enabled = a[0]; l.distance_fade_begin = a[1]
			l.distance_fade_shadow = a[2]; l.distance_fade_length = a[3]
	_authored.clear()
	if not enabled or Engine.is_editor_hint():
		return
	for n in _all(get_parent()):
		if not (n is Light3D) or n is DirectionalLight3D:
			continue
		var l := n as Light3D
		if l.distance_fade_enabled or not (l.shadow_enabled or light_distance > 0.0):
			continue
		_authored[l] = [l.distance_fade_enabled, l.distance_fade_begin, l.distance_fade_shadow, l.distance_fade_length]
		l.distance_fade_enabled = true
		l.distance_fade_begin = light_distance if light_distance > 0.0 else 100000.0
		l.distance_fade_shadow = shadow_distance
		l.distance_fade_length = fade
