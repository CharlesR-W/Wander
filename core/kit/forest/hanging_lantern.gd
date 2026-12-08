@tool
class_name HangingLantern
extends Node3D
## One round glass lantern (brass cap, loop, wires, finial; 0.30 m globe at scale 1) hanging on a
## thin cord from this node's origin, which is the hang point (under a branch, a platform beam,
## a bracket's tip). Prefab: assets/shared/prefabs/forest/lantern_hanging.tscn. Recipe:
## docs/recipes/forest-dwelling.md. Many at once: LanternCloud (same meshes, MultiMeshes).
##
## Emissive only, no light: the globe's glass glows, the brass round it warms, and a small additive
## camera-facing halo grows with the glow. A few draws (body, glass, halo), no shadows by default.
## Event-ready: a Sequence `tween` step with `property = "lit"` lights it (docs/recipes/events.md);
## the harness and the editor show it at its exported `lit`.
##
## Exports:
##  cord_length   m from the hang point (origin) down to the top of the lantern's loop.
##  lit           0..1: 0 = dark glass (still glossy, reads as glass), 1 = fully lit. Tweenable.
##  glow          emission energy of the lit glass (about 3-6 reads as a candle globe at dusk).
##  glow_color    flame colour (glass emission, warm brass, halo).
##  flicker       0..1 depth of the flame's flutter (0 = steady).
##  sway          swing amplitude in radians about the hang point (0 = still). Slow, phase-shifted.
##  lantern_scale size: 1 = 0.30 m globe, 0.48 m from loop to finial.
##  halo_size     m across the halo at scale 1 when fully lit (it never drops below ~6 px far off).
##  halo_energy   halo brightness. halo_fade: m over which the halo dims with distance (fog stand-in).
##  phase         0..1: offsets the sway and flicker so neighbouring lanterns don't move in step.
##  cast_shadows  the brass and cord cast shadows (off by default; they are small).

const LM = preload("res://core/kit/forest/lantern_mesh.gd")

@export var cord_length := 1.5:
	set(v): cord_length = maxf(v, 0.02); _queue()
@export_range(0.0, 1.0) var lit := 0.0:
	set(v):
		lit = v
		LM.apply(_mmis, {"lit": lit})
@export var glow := 3.0:
	set(v): glow = v; _apply()
@export var glow_color := Color(1.0, 0.66, 0.32):
	set(v): glow_color = v; _apply()
@export_range(0.0, 1.0) var flicker := 0.08:
	set(v): flicker = v; _apply()
@export var sway := 0.03:
	set(v): sway = v; _apply()
@export var lantern_scale := 1.0:
	set(v): lantern_scale = maxf(v, 0.05); _queue()
@export var halo_size := 0.5:
	set(v): halo_size = v; _apply()
@export var halo_energy := 1.0:
	set(v): halo_energy = v; _apply()
@export var halo_fade := 40.0:
	set(v): halo_fade = v; _apply()
@export_range(0.0, 1.0) var phase := 0.0:
	set(v): phase = v; _queue()
@export var cast_shadows := false:
	set(v): cast_shadows = v; _queue()

var _mmis: Array[MultiMeshInstance3D] = []
var _queued := false


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if String(c.name).begins_with("_"):
			remove_child(c); c.queue_free()
	var xf := Transform3D(Basis.from_scale(Vector3.ONE * lantern_scale), Vector3(0, -cord_length, 0))
	var item := {"xf": xf, "custom": Color(0.0, phase, cord_length, 1.0)}
	var s := lantern_scale
	var aabb := AABB(Vector3(-0.6 * s - cord_length * 0.05, -cord_length - 0.6 * s, -0.6 * s - cord_length * 0.05),
		Vector3(1.2 * s + cord_length * 0.1, cord_length + 0.7 * s, 1.2 * s + cord_length * 0.1))
	_mmis = LM.build(self, "_Lantern", [item], aabb, cast_shadows)
	_apply()


func _apply() -> void:
	LM.apply(_mmis, {"lit": lit, "soft": 1.0, "glow": glow, "glow_color": glow_color,
		"flicker": flicker, "sway": sway, "halo_size": halo_size, "halo_energy": halo_energy,
		"halo_fade": halo_fade})
