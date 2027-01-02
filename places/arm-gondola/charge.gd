@tool
extends Node3D
## Bench stand-in for the charge running round the loops (another builder makes the real thing).
const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
@export var ring: NodePath
@export var color := Color(1.0, 0.16, 0.08)
@export var speed := 0.35
@export var energy := 1.6
func _ready() -> void:
	var r := get_node_or_null(ring)
	if r == null: return
	for c in get_children():
		if c.name.begins_with("_"): c.free()
	var n: Vector3 = r.axis.normalized(); var x: Vector3 = r.top(); var y := n.cross(x)
	var m := Mesher.new()
	for s: float in [-1.0, 1.0]:
		m.arc("silver", n * s * (r.ribbon_width * 0.5 + 0.02), x, y, r.radius, 0.05, 0.5, 0.0, TAU, 240)
		m.arc("silver", n * s * r.ribbon_width * 0.32, x, y, r.radius - r.ribbon_thickness * 0.5 - 0.005, 0.1, 0.01, 0.0, TAU, 240)
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, blend_add, cull_disabled, shadows_disabled; uniform vec3 col; uniform float e; uniform float sp; uniform float R; void fragment(){ float a=UV.x/R; float w=pow(0.5+0.5*sin(a*3.0-TIME*sp),6.0)*(0.7+0.3*sin(a*71.0+TIME*3.0)); ALBEDO=col*e*(w+0.02); }"
	var mt := ShaderMaterial.new()
	mt.shader = sh
	mt.set_shader_parameter("col", color); mt.set_shader_parameter("e", energy)
	mt.set_shader_parameter("sp", speed); mt.set_shader_parameter("R", r.radius)
	m.commit(self, {"silver": mt}, false)
