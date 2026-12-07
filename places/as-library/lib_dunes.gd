extends SceneTree
# Dev tool for gen_library.py: prints the vault drift crest heights (both sides, every 0.5 m) using
# the same noise as core/kit/snow_bank.gd. Env: SEED DLEN PEAK H0 LEE. Run with godot --headless --script.
# Replicates snow_bank.gd crest height H(z) for the library vault, both sides. Env: SEED, DLEN, PEAK, H0, LEE, CROWN
func _init() -> void:
	var seed_ := int(OS.get_environment("SEED"))
	var dlen := float(OS.get_environment("DLEN"))
	var peak := float(OS.get_environment("PEAK"))
	var h0b := float(OS.get_environment("H0"))
	var lee := float(OS.get_environment("LEE"))
	var crown := float(OS.get_environment("CROWN"))
	var out := []
	for side in ["e", "w"]:
		var sg := 1.0 if side == "e" else -1.0
		var s := seed_ + (0 if side == "e" else 977)
		var H0 := h0b
		var pk := minf(peak, crown - 0.3)
		if side == "w":
			H0 = h0b * lee
			if pk > h0b: pk = H0 + (pk - h0b) * lee * 0.6
		var nb := FastNoiseLite.new(); nb.seed = s; nb.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nb.frequency = 1.0
		nb.fractal_type = FastNoiseLite.FRACTAL_FBM; nb.fractal_octaves = 3
		var nf := FastNoiseLite.new(); nf.seed = s + 31; nf.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nf.frequency = 1.0
		nf.fractal_type = FastNoiseLite.FRACTAL_FBM; nf.fractal_octaves = 3
		var nd := FastNoiseLite.new(); nd.seed = s + 57; nd.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nd.frequency = 1.0
		nd.fractal_type = FastNoiseLite.FRACTAL_NONE
		var row := []
		var vz := -72.0
		while vz <= 72.0:
			var z := vz * sg
			var H := H0 * (1.0 + 0.22 * nb.get_noise_1d(z * 0.06)) + 0.28 * nb.get_noise_1d(z * 0.35 + 40.0) \
				+ 0.07 * nb.get_noise_1d(z * 1.6 + 90.0) + 0.04 * nf.get_noise_1d(z * 4.0 + 130.0)
			if pk > H0:
				var k := smoothstep(-0.35, 0.6, nd.get_noise_1d(z / dlen))
				var d := 72.0 - absf(vz)
				if side == "e": d = minf(d, maxf(-6.06 - vz, vz - 6.06))
				H += (pk - H0) * k * smoothstep(2.0, 16.0, d)
			row.append(snappedf(clampf(H, 0.3, crown - 0.3), 0.01))
			vz += 0.5
		out.append(row)
	print(JSON.stringify(out))
	quit()
