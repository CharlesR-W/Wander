extends Place
## Bench for the armillary's storm. At the Strike* markers it makes a strike and holds it 0.03 s old, so a
## still catches it.
var _at := ""

## STORM="rain=0 haze=0.5" ./wander shots arm-sky ... tries the storm's settings without editing anything.
func _ready() -> void:
	super()
	if OS.get_environment("TIMES"): _times()
	for kv in OS.get_environment("STORM").split(" ", false): $Storm.set(kv.get_slice("=", 0), str_to_var(kv.get_slice("=", 1)))

func _process(_d: float) -> void:
	var storm := $Storm as ArmillaryStorm
	var cam := storm._camera()
	if cam == null: return
	var now := ""
	for m: Node3D in $Markers.get_children():
		if (m.name as String).begins_with("Strike") and cam.global_position.distance_to(m.global_position) < 0.3 \
			and (-cam.global_basis.z).angle_to(m.aim_at - m.global_position) < 0.2: now = m.name
	# Strike shares its spot with an earlier calm view, so wait for that one to be over
	if now == _at: return
	_at = now
	storm.hold_age = 0.03 if now != "" else -1.0
	if now == "Strike": storm.strike_ship()
	elif now != "": storm.strike_at(Vector3(900, 420, -2300), 2.2, true)


## TIMES=1 ./wander shots arm-sky --only Ring --settle 260 --quality ultra --res 1920x1200 ... prints the GPU ms
## of the storm with each part off. Takes one render lane, unlike perf; other agents' renders add noise.
func _times() -> void:
	var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true)
	var storm := $Storm as ArmillaryStorm
	var base := storm.cloud_steps
	while true:
		var out := ""
		for c: Array in [["all", base, ""], ["steps 64", 64, ""], ["steps 40", 40, ""], ["no clouds", base, "Clouds"], ["no ground", base, "Ground"], ["no rain", base, "Rain"]]:
			storm.cloud_steps = c[1]; storm._clouds.enabled = c[2] != "Clouds"
			for n in storm.get_children(): if n is GeometryInstance3D: n.visible = c[2] == "" or not c[2] in n.name
			var ms: Array[float] = []
			for i in 40:
				await get_tree().process_frame
				if i > 7: ms.append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			ms.sort(); out += "%s %.1f | " % [c[0], ms[ms.size() / 2]]
		print("TIMES ", out)
