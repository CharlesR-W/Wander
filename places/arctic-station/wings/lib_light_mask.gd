extends Node
## Library wing helper: keeps the hall's lamps off the snow outside the glass. The SnowDrift banks
## under `drifts` go on visual layer `layer` (only), and every Light3D under `lights` (Fixtures'
## internal lights included) drops that layer from its cull mask. So the drifts are lit by the sky,
## sun and moon like the snowfield around them (dark at night), not by reading lamps through the glass.
## The drifts also stop casting shadows (110 shadow draws in the long view; the storm light is diffuse).
## Lighting budget (per-pixel cost follows how many lights overlap a pixel): the Fixtures' fill omnis
## under `no_fill` are switched off, and Light3Ds under `fade` get a distance fade, so only nearby lamps
## light (their shades stay emissive). Light3Ds under `far` that have no fade of their own (the pendants'
## internal spots) get a long one, `far_begin` + `far_length`: past it a pool is a smudge in the haze.
## Re-applied every `period` s, because a Fixture rebuilds its light when its settings change. Cheap.

@export var drifts: Array[NodePath] = []
@export var lights: Array[NodePath] = []
@export_range(2, 20) var layer := 2
@export var no_fill: Array[NodePath] = []
@export var fade: Array[NodePath] = []
@export var fade_begin := 18.0
@export var fade_length := 5.0
@export var far: Array[NodePath] = []
@export var far_begin := 40.0
@export var far_length := 15.0
@export var period := 0.5
var _t := 0.0

func _ready() -> void:
	_apply.call_deferred()

func _process(delta: float) -> void:
	_t += delta
	if _t >= period:
		_t = 0.0
		_apply()

func _apply() -> void:
	var bit := 1 << (layer - 1)
	for p in drifts:
		var n := get_node_or_null(p)
		if n: _layers(n, bit)
	for p in lights:
		var n := get_node_or_null(p)
		if n: _mask(n, bit)
	for p in no_fill:
		var n := get_node_or_null(p)
		if n: _fills(n)
	for p in fade:
		var n := get_node_or_null(p)
		if n: _fade(n)
	for p in far:
		var n := get_node_or_null(p)
		if n: _far(n)

func _fills(n: Node) -> void:
	for c in n.get_children(true):
		if c is OmniLight3D: (c as OmniLight3D).visible = false
		_fills(c)

func _fade(n: Node) -> void:
	for c in n.get_children(true):
		if c is Light3D:
			var l := c as Light3D
			l.distance_fade_enabled = true
			l.distance_fade_begin = fade_begin
			l.distance_fade_length = fade_length
		_fade(c)

func _far(n: Node) -> void:
	for c in n.get_children(true):
		if c is Light3D and not (c as Light3D).distance_fade_enabled:
			var l := c as Light3D
			l.distance_fade_enabled = true
			l.distance_fade_begin = far_begin
			l.distance_fade_length = far_length
		_far(c)

func _layers(n: Node, bit: int) -> void:
	for c in n.get_children(true):
		if c is VisualInstance3D: (c as VisualInstance3D).layers = bit
		if c is GeometryInstance3D: (c as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_layers(c, bit)

func _mask(n: Node, bit: int) -> void:
	for c in n.get_children(true):
		if c is Light3D: (c as Light3D).light_cull_mask &= ~bit
		_mask(c, bit)
