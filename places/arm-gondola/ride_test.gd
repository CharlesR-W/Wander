extends SceneTree
## Real-speed rides with the real player: buttons, call button, queueing, someone in the doorway.
## godot --headless --fixed-fps 120 --path . -s places/arm-gondola/ride_test.gd
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var sc: Node3D = load("res://places/arm-gondola/place.tscn").instantiate()
	root.add_child(sc)
	var car: Node3D = sc.get_node("InnerLoop/Gondola")
	for i in 10: await physics_frame
	var p: CharacterBody3D = get_first_node_in_group("player")   # place.gd spawned it; the car carries only this one
	p.global_position = car.to_global(Vector3(-0.3, 0.02, 0.1))
	for i in 30: await physics_frame
	print("prompts: lever '%s' | '%s' | '%s' | '%s'" % [car._prompt(-1), car._prompt(0), car._prompt(1), car._prompt(2)])
	await ride(car, p, func(): car._press(0, p), "button, aboard")
	# step off, send it away from the other landing's call button
	p.global_position = sc.get_node("StLoft").to_global(Vector3(0, 0.02, 1.0))
	for i in 30: await physics_frame
	await ride(car, p, func(): sc.get_node("StStores")._press(), "called to Stores, empty")
	print("  player stayed at the loft: ", p.global_position.distance_to(sc.get_node("StLoft").to_global(Vector3(0, 0, 1.0))) < 0.1, "  call prompt there: ", sc.get_node("StLoft")._prompt())
	# queue: call it to the loft, and mid-ride call it back
	await ride(car, p, func():
		sc.get_node("StLoft")._press()
		create_timer(6.0).timeout.connect(func(): sc.get_node("StStores")._press()), "called to loft, Stores queued")
	for i in 700: await physics_frame
	print("  queued ride under way: ", car.cycling and car._target == 1)
	while car.cycling: await physics_frame
	# standing in the doorway as it leaves
	p.global_position = car.to_global(Vector3(0.1, 0.02, 1.25))
	await ride(car, p, func(): car._press(0, p), "from the doorway")
	print("  ended at car-local ", car.to_local(p.global_position))
	quit()
func ride(car: Node3D, p: CharacterBody3D, go: Callable, what: String) -> void:
	go.call()
	var t := 0.0; var air := 0; var drift := 0.0; var l0 := Vector3.ZERO; var jump := 0.0; var was := Vector3.ZERO
	var on := false; var peak := 0.0
	while car.cycling and t < 120.0:
		await physics_frame
		t += 1.0 / 120.0
		peak = maxf(peak, absf(car.speed))
		if car.moving:
			var l := car.to_local(p.global_position)
			if not on: on = true; l0 = l; was = l
			if car.aboard(p):
				if not p.is_on_floor(): air += 1
				drift = maxf(drift, l.distance_to(l0)); jump = maxf(jump, l.distance_to(was)); was = l
	print("%s: %.1f s door to door, peak %.1f m/s, airborne %d, drift %.4f m, worst step %.5f m, now at %s" % [what, t, peak, air, drift, jump, car.station_name(car.station)])
