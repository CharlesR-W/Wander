@tool
class_name ArmExterior
extends Node3D
## The armillary from outside: three ferrite loops with charge on them, the Sun's globe, the Deck ring, six drum
## hulls. Instance exterior.tscn at the ship's centre, beside storm.tscn. See README.md.

@export_group("Charge")
@export_range(0.0, 4.0) var brightness := 1.0      ## all of the charge's light
@export_range(0.0, 5.0) var calm_brightness := 1.7 ## the faint part, when nothing much is happening
@export_range(0.0, 3.0) var aura := 1.0             ## the glow in the air round each loop
@export_range(0.0, 3.0) var spray := 1.0            ## lit rain blown off them
@export_range(0.0, 3.0) var lamps := 1.0            ## real light on hulls and rain near a bright stretch
@export_group("Halo")
@export var halo_turns := true
@export_range(0.0, 25.0) var halo_swing := 14.0    ## degrees each way, slowly
@export_range(60.0, 900.0) var halo_period := 190.0 ## seconds there and back
@export_range(0.0, 1.0) var halo_follow := 0.5     ## how much it also leans to the field below
@export_group("Night")
@export_range(0.0, 2.0) var sheen := 0.35           ## sky caught on the black at grazing angles
@export_range(0.0, 3.0) var sun_light := 1.0        ## the Sun's gold light on the ship

const HULL: ShaderMaterial = preload("res://places/armillary/parts/exterior/hull.tres")

@onready var charge: ArmCharge = $Charge
@onready var loops := [$Inner, $Middle, $Halo]
var halo_turn := 0.0                                 ## radians about -(Helm axis)
var _storm: Node
var _lamps: Array[Dictionary] = []
var _t := 0.0

func _ready() -> void:
	if Engine.is_editor_hint(): set_process(false); return
	for l in 3: charge.radii[l] = loops[l].radius; charge.widths[l] = loops[l].width
	for l in 3: for m: ShaderMaterial in loops[l].mats: m.set_shader_parameter("charge_tex", charge.texture)
	halo_turn = charge.turn
	_t = asin(clampf(halo_turn / deg_to_rad(maxf(halo_swing, 1)), -1, 1)) / TAU * halo_period
	_make_lamps()
	_apply()
	_find_storm.call_deferred()

func _find_storm() -> void:
	_storm = get_tree().get_first_node_in_group("storm")
	if _storm and _storm.has_signal("strike") and not _storm.is_connected("strike", strike): _storm.connect("strike", strike)

## Lightning at a place in the world: 1 = through the ship. The charge goes in on the Halo nearest the place and
## comes out at the foot of the Middle Loop. Far flashes only stir the currents.
func strike(world_position: Vector3, strength := 1.0) -> void:
	if strength < 0.05: return
	var d := to_local(world_position)
	var i := charge.cell(2, d)
	var j := charge.cell(1, Vector3.DOWN) + randi_range(-30, 30)
	if strength > 0.8: charge.strike(i, j, strength)
	else: charge._kick += Vector3(0.4, -0.6, 1.0) * charge.kick * strength * 0.5

func _process(delta: float) -> void:
	if halo_turns:
		_t += delta
		var want := deg_to_rad(halo_swing) * sin(TAU * _t / halo_period) + halo_follow * charge.wanted_turn
		want = clampf(want, -deg_to_rad(25), deg_to_rad(25))
		halo_turn += clampf((want - halo_turn) * delta / 6.0, -deg_to_rad(1.5) * delta, deg_to_rad(1.5) * delta)
	_apply()

func _apply() -> void:
	charge.turn = halo_turn
	$Halo.basis = Basis(ArmCharge.axes()[1], -halo_turn)
	var f: float = _storm.flash if _storm and "flash" in _storm else 0.0
	for l in 3:
		var L: Node3D = loops[l]
		for m: ShaderMaterial in L.mats: m.set_shader_parameter("glow", brightness); m.set_shader_parameter("calm_gain", calm_brightness)
		L.mats[0].set_shader_parameter("sheen", sheen); L.mats[0].set_shader_parameter("flash", f)
		L.mats[1].set_shader_parameter("strength", 0.32 * aura)
		if L.spray_mat:
			var B := global_basis.orthonormalized()
			var n: Vector3 = B * charge.n[l]; var e: Vector3 = B * charge.e1[l]
			for k: Array in [["axis", n], ["e1", e], ["e2", n.cross(e)], ["centre", global_position], ["bright", spray]]: L.spray_mat.set_shader_parameter(k[0], k[1])
	HULL.set_shader_parameter("sheen", sheen); HULL.set_shader_parameter("flash", f)
	$Sun/SunLight.light_energy = 60.0 * sun_light
	for d in _lamps: _light(d)

## How bright the charge is round cell i of loop l, a frame or two ago: (negative, positive).
func charge_near(l: int, i: int) -> Vector2:
	var s: float = float(posmod(i, 512)) / 16.0 - 0.5; var out := Vector2.ZERO
	for k: Array in [[floori(s), 1.0 - (s - floorf(s))], [floori(s) + 1, s - floorf(s)]]:
		var o := (l * 32 + posmod(k[0], 32)) * 4
		out += Vector2(charge.sectors[o], charge.sectors[o + 1]) * float(k[1])
	return out

static func colour_of(q: Vector2, calm: float) -> Color:
	var g := func(v: float) -> float: return calm * 0.9 * v * v / (0.22 + v) + smoothstep(0.35, 3.5, v)
	var a: float = g.call(q.x); var b: float = g.call(q.y)
	return Color(a * 1.0 + b * .50, a * .10 + b * .30, a * .045 + b * 1.0)

func _make_lamps() -> void:
	if lamps <= 0: return
	var ax := ArmCharge.axes()
	for s: Array in [[0, ax[0], 0], [0, -ax[0], 0], [0, ax[2], 0], [0, -ax[2], 0], [1, ax[0], 0], [1, -ax[0], 0], [1, ax[1], 0], [1, -ax[1], 0], [2, ax[1], 24], [2, ax[1], -24], [2, -ax[1], 24], [2, -ax[1], -24]]:
		var o := OmniLight3D.new()
		o.omni_range = 34.0; o.omni_attenuation = 1.1; o.light_energy = 0.0; o.light_specular = 1.5
		o.light_cull_mask = 1024                       # layer 11: the ship's outside only, so rooms stay out of it
		o.distance_fade_enabled = true; o.distance_fade_begin = 220.0; o.distance_fade_length = 80.0
		add_child(o)
		_lamps.append({"o": o, "l": s[0], "i": charge.cell(s[0], s[1]) + s[2], "r": loops[s[0]].radius - (7.0 if s[0] < 2 else 0.0)})

func _light(d: Dictionary) -> void:
	var o: OmniLight3D = d.o
	var c := colour_of(charge_near(d.l, d.i), calm_brightness); var e := maxf(c.r, maxf(c.g, c.b))
	var p := charge.radial(d.l, d.i) * float(d.r)
	if d.l == 2: p += charge.n[2] * 5.0
	o.position = p; o.visible = e > 0.01
	if e > 0.01: o.light_color = Color(c.r / e, c.g / e, c.b / e); o.light_energy = e * 14.0 * lamps * brightness
