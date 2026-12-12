extends Node
## Records what the player hears on a rail-car ride: the mixed Master bus, in real time, headless.
## No GPU and no render lane: run it straight from the repo root:
##   ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . \
##     res://core/harness/ride_listen.tscn -- --scene=res://places/arctic-station/place.tscn \
##     --out=/tmp/ride.wav [--car=RailCar] [--pre=6] [--post=8] [--duration=S]
## The rider starts on the landing 2.6 m outside the open end, steps in over 1.5 s, rides with the
## doors closing as in play, and steps out over 1.5 s at the far dock. Beside the wav it writes
## `<out>.json`: per 0.1 s the time, the car's progress and speed (0..1 of peak) and where the
## rider is (landing_a / car / landing_b), so clips can be cut at departure, mid-span and docking.
## The dummy audio driver mixes on its own thread at wall-clock rate and the headless loop runs in
## real time, so the car's speed and the sound stay in step (only frame pacing jitters).

var args := {}
var samples := []
var events := []   # [t_wall, one-shot name, volume_db] for the car's Joint/Creak/Jolt/Settle
var _t0 := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "1"
	seed(int(args.get("seed", "1")))
	Engine.max_fps = 60
	_run.call_deferred()


func _run() -> void:
	var place: Node = load(args["scene"]).instantiate()
	get_tree().root.add_child(place)
	get_tree().current_scene = place
	for i in 30:
		await get_tree().process_frame
	print("ride_listen: scene up at %d ms" % Time.get_ticks_msec())
	var scene := get_tree().current_scene
	var car: Node3D = null
	for n in scene.find_children(args.get("car", "RailCar"), "", true, false):
		if n.has_method("start_crossing"):
			car = n; break
	var player := get_tree().get_first_node_in_group("player") as CharacterBody3D
	if car == null or player == null:
		printerr("ride_listen: no car or player"); get_tree().quit(1); return
	if args.has("duration"):
		car.duration = float(args["duration"])
	if args.has("mute"):   # --mute=Rumble,Hum: route these car sources (any depth) to a muted bus, to weigh each layer
		AudioServer.add_bus()
		var mb := AudioServer.bus_count - 1
		AudioServer.set_bus_name(mb, "ListenMuted")
		AudioServer.set_bus_mute(mb, true)
		for nm in String(args["mute"]).split(","):
			for n in car.find_children(nm, "", true, false):
				if n is AudioStreamPlayer3D: n.bus = "ListenMuted"
	var side := -1.0 if car.dock_b else 1.0          # the open end is +Z at dock A, -Z at dock B
	var outside := car.to_global(Vector3(0, 0.05, 2.6 * side))
	var inside := car.to_global(Vector3(0, 0.05, 0.0))
	player.global_position = outside
	player.face(car.global_position - car.global_basis.z * side * 10.0)
	for i in 60:
		await get_tree().physics_frame
	# one recorder on Master (what is heard) and one on every other bus (what each contributes)
	var recs := {}
	for b in AudioServer.bus_count:
		var r := AudioEffectRecord.new()
		AudioServer.add_bus_effect(b, r)
		recs[AudioServer.get_bus_name(b)] = r
	for r: AudioEffectRecord in recs.values():
		r.set_recording_active(true)
	_t0 = Time.get_ticks_msec()
	_sample.call_deferred(car, player)
	await _hold(float(args.get("pre", "6")) * 0.5)
	await _step(player, outside, inside, 1.5)
	await _hold(float(args.get("pre", "6")) * 0.5)
	print("ride_listen: start at %.1f s, cabin %s" % [(Time.get_ticks_msec() - _t0) / 1000.0, car.to_local(player.global_position)])
	car.start_crossing(player)
	while not car.cycling:
		await get_tree().physics_frame
	while car.cycling:
		await get_tree().physics_frame
	# doors open: step out of the far end onto its landing
	var end_b := -1.0 if car.dock_b else 1.0
	await _hold(1.0)
	await _step(player, player.global_position, car.to_global(Vector3(0, 0.05, 2.6 * end_b)), 1.5)
	await _hold(float(args.get("post", "8")))
	for r: AudioEffectRecord in recs.values():
		r.set_recording_active(false)
	var rec_wall := (Time.get_ticks_msec() - _t0) / 1000.0   # the dummy driver mixes a little slower than this
	var wav: AudioStreamWAV = recs["Master"].get_recording()
	wav.save_to_wav(args["out"])
	for b: String in recs:
		if b != "Master":
			recs[b].get_recording().save_to_wav(args["out"].get_basename() + "-" + b + ".wav")
	var f := FileAccess.open(args["out"].get_basename() + ".json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"duration": car.duration, "rec_wall": rec_wall, "samples": samples, "events": events}))
	f.close()
	print("ride_listen: wrote %s (%.1f s)" % [args["out"], wav.get_length()])
	get_tree().quit()


func _hold(seconds: float) -> void:
	var end := Time.get_ticks_msec() + int(seconds * 1000.0)
	while Time.get_ticks_msec() < end:
		await get_tree().physics_frame


func _step(player: CharacterBody3D, from: Vector3, to: Vector3, seconds: float) -> void:
	var start := Time.get_ticks_msec()
	while true:
		var u := clampf((Time.get_ticks_msec() - start) / (seconds * 1000.0), 0.0, 1.0)
		player.global_position = from.lerp(to, u)
		player.velocity = Vector3.ZERO
		await get_tree().physics_frame
		if u >= 1.0: break


func _sample(car: Node3D, player: Node3D) -> void:
	var last_p: float = car.progress
	var last_t := Time.get_ticks_msec()
	var last_pos := {}   # one-shot name -> playback position last sample (a drop or a fresh start = a new hit)
	while is_inside_tree():
		await get_tree().create_timer(0.1).timeout
		var now := Time.get_ticks_msec()
		var p: float = car.progress
		var mean := 1.0 / maxf(car.duration, 1.0)
		var spd := absf(p - last_p) / maxf((now - last_t) / 1000.0, 1e-3) / (mean * PI * 0.5)
		var local := car.to_local(player.global_position)
		var where := "car" if absf(local.z) < 1.4 and absf(local.x) < 1.1 else ("landing_b" if car.dock_b else "landing_a")
		var row := [(now - _t0) / 1000.0, snappedf(p, 0.0001), snappedf(spd, 0.001), where]
		if samples.size() % 10 == 0:   # once a second: every playing source within 60 m, or non-positional
			var playing := []
			for n in get_tree().root.find_children("*", "", true, false):
				if (n is AudioStreamPlayer or n is AudioStreamPlayer3D) and n.playing:
					var d := -1.0
					if n is AudioStreamPlayer3D:
						d = n.global_position.distance_to(player.global_position)
						if d > 60.0: continue
					playing.append([str(get_tree().current_scene.get_path_to(n)), n.bus, snappedf(n.volume_db, 0.1), snappedf(d, 0.1)])
			row.append(playing)
		samples.append(row)
		for n: String in ["Joint", "Creak", "Jolt", "Settle"]:
			var a := car.get_node_or_null(n) as AudioStreamPlayer3D
			if a == null: continue
			var pos := a.get_playback_position() if a.playing else -1.0
			if pos >= 0.0 and (pos < float(last_pos.get(n, -1.0)) or float(last_pos.get(n, -1.0)) < 0.0):
				events.append([(now - _t0) / 1000.0 - pos, n, snappedf(a.volume_db, 0.1)])
			last_pos[n] = pos
		last_p = p; last_t = now
