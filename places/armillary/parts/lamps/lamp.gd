@tool
extends Node3D
## Root of each armillary lamp. Passes its settings to the Fixture child named "Light" (under `Head` in the
## pendant). `toggle()` / `on` work like a Fixture's, so switches can point straight at the lamp.
const INNER := preload("res://places/armillary/parts/lamps/shade_inner.tres")
const INNER_LIT := preload("res://places/armillary/parts/lamps/shade_inner_lit.tres")

@export var on := true:
	set(v): on = v; _apply()
@export_range(0.0, 16.0) var energy := 1.0:
	set(v): energy = v; _apply()
@export var light_range := 6.0:
	set(v): light_range = v; _apply()
@export var color := Color(1.0, 0.85, 0.69):
	set(v): color = v; _apply()
## Share of `energy` that spills out unshadowed around the shade.
@export_range(0.0, 1.0) var spill := 0.15:
	set(v): spill = v; _apply()
@export var shadows := true:
	set(v): shadows = v; _apply()
## Pendant only: ceiling to bulb, metres.
@export var drop := 0.0:
	set(v): drop = v; _apply()

func _ready() -> void:
	_apply()

func _apply() -> void:
	if not is_node_ready() and not is_inside_tree():
		return
	var head := get_node_or_null("Head") as Node3D
	if head and drop > 0.0:
		head.position.y = -drop
	var l: Node = get_node_or_null("Head/Light") if head else get_node_or_null("Light")
	if l == null:
		return
	# Shaded lamps have a shadowed spot, "Pool", that does the work; the Fixture's own light is then only the
	# soft unshadowed spill round the bulb. (An omni shadowed by its own shade dots the walls with a PCF pattern.)
	var pool := l.get_node_or_null("Pool") as SpotLight3D
	if pool:
		pool.set_meta("_base_energy", energy)
		pool.spot_range = light_range
		pool.light_color = color
		pool.shadow_enabled = shadows
		l.set("energy", energy * spill)
		l.set("light_range", light_range * 0.7)
		l.set("shadows", false)
	else:
		l.set("energy", energy)
		l.set("light_range", light_range)
		l.set("shadows", shadows)
	l.set("color", color)
	if head:
		l.set("cord", maxf(drop - 0.05, 0.0))
	l.set("on", on)
	var shade := get_node_or_null("Head/Shade") as MeshInstance3D
	if shade:
		shade.set_surface_override_material(1, INNER_LIT if on and energy > 0.0 else INNER)

func toggle() -> void:
	on = not on

func set_on(value: bool) -> void:
	on = value
