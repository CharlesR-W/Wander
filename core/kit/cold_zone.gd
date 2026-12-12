extends Area3D
## Cold air: while the player is inside, their breath shows now and then as a small faint puff
## low in the view, every `breath_period` to `breath_period_max` seconds (random). Give it a CollisionShape3D covering the cold space (a BoxShape3D for `preview`).
## Costs nothing outside: the emitter (a CPUParticles3D of ~6 soft billboards) is created on the
## player's camera on entry and freed on exit. Overlapping zones share one emitter. No player.gd hook.
## preview: harness only. While a `wander shots` camera is inside the zone, a steady stream of breath
## is shown on it, so shots can show the effect. Leave it off in finished places.

@export var breath_period := 7.0         ## shortest gap between puffs (s)
@export var breath_period_max := 12.0    ## longest gap
@export_range(0.0, 1.0) var strength := 0.16   ## puff opacity
@export var tint := Color(1.0, 1.0, 1.0)   ## lower it in dim places, where unshaded white would glow
@export var preview := false

const FX := "_Breath"

var _poll: Timer
var _preview_in := false   # this zone's own membership for the preview camera

func _ready() -> void:
	body_entered.connect(func(b): if b.is_in_group("player"): _attach(_cam_of(b), false))
	body_exited.connect(func(b): if b.is_in_group("player"): _detach(_cam_of(b)))
	if preview and Harness.active:
		_poll = Timer.new(); _poll.wait_time = 0.1; _poll.autostart = true
		_poll.timeout.connect(_preview_tick)
		add_child(_poll)

func _cam_of(b: Node) -> Camera3D:
	var c := b.get_node_or_null("Head/Camera3D") as Camera3D
	return c if c else get_viewport().get_camera_3d()

func _attach(cam: Camera3D, frozen: bool) -> void:
	if cam == null: return
	cam.set_meta("_cold", int(cam.get_meta("_cold", 0)) + 1)
	if cam.get_node_or_null(FX): return
	var p := CPUParticles3D.new()
	p.name = FX
	p.position = Vector3(0, -0.24, -0.55)  # low in a 60° view, below the line of sight
	p.amount = 5
	p.lifetime = 2.2
	p.explosiveness = 0.85          # all leave together: one exhale
	# Camera-local (2026-12-08): world-space puffs were left hanging 0.4 m ahead and a walking player
	# (2.4 m/s) walked straight through them, filling the screen. Local, they drift ahead and fade.
	p.local_coords = true
	p.direction = Vector3(0, -0.15, -1)
	p.spread = 22.0
	p.initial_velocity_min = 0.25; p.initial_velocity_max = 0.4
	p.damping_min = 0.35; p.damping_max = 0.5
	p.gravity = Vector3(0, 0.06, 0)
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 0.03
	p.scale_amount_min = 0.018; p.scale_amount_max = 0.03
	var sc := Curve.new()
	sc.max_value = 5.0   # default range is 0..1 and would clamp the growth
	sc.add_point(Vector2(0, 0.6)); sc.add_point(Vector2(0.5, 2.0)); sc.add_point(Vector2(1, 2.4))
	p.scale_amount_curve = sc
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.05, Color(1, 1, 1, strength))
	g.add_point(0.5, Color(1, 1, 1, 0))
	p.color_ramp = g
	p.angle_min = 0; p.angle_max = 360
	var q := QuadMesh.new(); q.size = Vector2(1, 1)
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED   # a lit wisp: a touch brighter than white ice, or it vanishes
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_color = tint
	var gt := GradientTexture2D.new()
	gt.fill = GradientTexture2D.FILL_RADIAL
	gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(0.5, 0.0)
	gt.width = 64; gt.height = 64
	var gg := Gradient.new()
	gg.set_color(0, Color(1, 1, 1, 1)); gg.set_color(1, Color(1, 1, 1, 0))
	gg.add_point(0.45, Color(1, 1, 1, 0.45))
	gt.gradient = gg
	m.albedo_texture = gt
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.disable_receive_shadows = true
	q.material = m
	p.mesh = q
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if frozen:
		p.explosiveness = 0.0       # preview: a steady stream, so any frame shows some breath
		p.preprocess = p.lifetime
		cam.add_child(p)
		return
	# play: one puff now and then, not a metronome
	p.one_shot = true
	p.emitting = false
	var t := Timer.new()
	t.one_shot = true
	t.wait_time = randf_range(1.5, 4.0)
	t.timeout.connect(func():
		p.restart()
		t.start(randf_range(breath_period, maxf(breath_period, breath_period_max))))
	p.add_child(t)
	t.autostart = true
	cam.add_child(p)

func _detach(cam: Camera3D) -> void:
	if cam == null: return
	var n := int(cam.get_meta("_cold", 1)) - 1
	cam.set_meta("_cold", n)
	if n <= 0:
		var fx := cam.get_node_or_null(FX)
		if fx: fx.queue_free()

func _contains(p: Vector3) -> bool:
	for cs in find_children("*", "CollisionShape3D", false, false):
		var box := (cs as CollisionShape3D).shape as BoxShape3D
		if box == null: continue
		var lp: Vector3 = (cs as Node3D).global_transform.affine_inverse() * p
		if absf(lp.x) <= box.size.x / 2.0 and absf(lp.y) <= box.size.y / 2.0 and absf(lp.z) <= box.size.z / 2.0:
			return true
	return false

## Each zone tracks its own membership; the shared emitter goes only when the last zone lets go.
func _preview_tick() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var inside := _contains(cam.global_position)
	if inside and not _preview_in: _preview_in = true; _attach(cam, true)
	elif not inside and _preview_in: _preview_in = false; _detach(cam)
