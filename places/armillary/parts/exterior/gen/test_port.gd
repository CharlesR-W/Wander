extends Node
## Compare the GPU port with the prototype: `bake_charge.mjs OUT` writes the prototype's state 4 s on without rain.
func _ready() -> void:
	var c: Node = load("res://places/armillary/parts/exterior/charge_sim.gd").new()
	c.rain = 0.0; c.set_process(false); add_child(c)
	c.set_process(false)
	await get_tree().process_frame
	await get_tree().process_frame
	for i in 240: c.turn = c.turn + clampf((c.wanted_turn - c.turn) / 6.0 / 60.0, -0.0004363, 0.0004363) if i else c.turn; c.advance(1.0 / 60.0 + 1e-7)
	var a: PackedFloat32Array = c.read_state().to_float32_array()
	var b := FileAccess.get_file_as_bytes(OS.get_environment("REF")).to_float32_array()
	var n := 3 * 512 * 12
	for part in 2:
		for l in 3:
			var e := 0.0; var s := 0.0; var m := 0.0
			for i in 6144: var o := part * n + l * 6144 + i; e += pow(a[o] - b[o], 2); s += b[o] * b[o]; m = maxf(m, absf(a[o]))
			print("PORT part ", part, " loop ", l, " rel error ", sqrt(e / s), " rms ", sqrt(s / 6144), " max ", m)
	print("PORT x ", c.x, " turn ", c.turn)
	get_tree().quit()
