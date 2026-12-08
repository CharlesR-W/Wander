@tool
class_name RelicCamp
extends Relic
## The leavings of a small camp (docs/recipes/relics.md): a ring of fire stones round old ash and
## charred sticks, a tarp frame of poles with a torn tarp sagging from its ridge (`tarp` 0 = bare
## frame .. 1 = whole cloth), all within about 4 x 4 m. Origin = the ground at the fire; the frame
## stands to +X, its open side toward -Z. Furniture (a chair facing the view, a crate, a lantern) are
## plain library-model children in rl_camp.tscn. Collision: the fire ring (low), the poles.

@export var stuff := "rubble":            ## the fire stones
	set(v): stuff = v; _queue()
@export_range(0.0, 1.0) var tarp := 0.65:
	set(v): tarp = v; _queue()
@export var tarp_color := Color(0.5, 0.47, 0.36):
	set(v): tarp_color = v; _queue()

const FABRIC := preload("res://assets/library/textures/Fabric034/Fabric034.tres")
static var _cloth: Dictionary = {}


func _build() -> void:
	var m := new_mesh()
	# --- fire ring: rough stones, the ash, charred stick ends
	var n := 9
	for i in n:
		var a := TAU * i / n + rng.randf_range(-0.12, 0.12)
		var rr := 0.7 + rng.randf_range(-0.05, 0.05)
		var s := rng.randf_range(0.22, 0.32)
		var bot := RelicMesh.ngon(s, 6, rng.randf() * TAU, s * rng.randf_range(0.65, 0.9))
		var top := PackedVector2Array()
		for q in bot:
			top.append(q * rng.randf_range(0.45, 0.7) + Vector2(rng.randf_range(-0.03, 0.03), rng.randf_range(-0.03, 0.03)))
		var t := T(Vector3(cos(a) * rr, -0.06, sin(a) * rr), Vector3(rng.randf_range(-10, 10), -rad_to_deg(a), rng.randf_range(-10, 10)))
		m.loft("s", t, bot, top, 0.0, s * rng.randf_range(0.8, 1.2))
	add_mesh(m, {"s": stuff}, null, "Stones")
	var ash := new_mesh()
	ash.loft("a", Transform3D.IDENTITY, RelicMesh.ngon(0.6, 12), RelicMesh.ngon(0.45, 12), -0.08, 0.015)
	for k in 4:
		var a := rng.randf() * TAU
		var p0 := Vector3(cos(a) * 0.32, 0.06, sin(a) * 0.32)
		var p1 := Vector3(cos(a + 2.6) * 0.2, 0.09, sin(a + 2.6) * 0.2)
		ash.tube("c", PackedVector3Array([p0 - Vector3(0, 0.03, 0), p1 - Vector3(0, 0.03, 0)]), 0.035, 5)
	var ashm := StandardMaterial3D.new()
	ashm.albedo_color = Color(0.3, 0.29, 0.28)
	ashm.roughness = 1.0
	var charm := StandardMaterial3D.new()
	charm.albedo_color = Color(0.045, 0.04, 0.035)
	charm.roughness = 0.9
	add_mesh(ash, {"a": ashm, "c": charm}, null, "Ash")
	col_box(T(Vector3(0, 0.1, 0)), Vector3(1.6, 0.2, 1.6))
	# --- tarp frame: two A-poles and a ridge pole, guy stakes; open toward -Z
	var p := new_mesh()
	var cx := 2.3
	var L := 2.4                               # ridge length (along X)
	var ridge := 1.55
	var spread := 0.95
	var ends := [cx - L * 0.5, cx + L * 0.5]
	for x in ends:
		for sz in [-1.0, 1.0]:
			var foot := Vector3(x + sz * 0.04, -0.1, sz * spread)
			var tip := Vector3(x - sz * 0.02, ridge + 0.18, -sz * 0.12)
			p.tube("w", PackedVector3Array([foot, tip]), 0.03, 6)
		col_box(T(Vector3(x, ridge * 0.5, 0)), Vector3(0.12, ridge, 0.12))
	p.tube("w", PackedVector3Array([Vector3(ends[0] - 0.25, ridge + 0.02, 0.0), Vector3(ends[1] + 0.3, ridge - 0.03, 0.0)]), 0.028, 6)
	# a fallen third pole in the grass
	p.tube("w", PackedVector3Array([Vector3(cx + 1.6, 0.03, 0.9), Vector3(cx - 0.1, 0.03, 1.7)]), 0.028, 6)
	add_mesh(p, {"w": "timber"})
	# --- the torn tarp: a cloth grid draped from the ridge down the +Z side, cells missing toward its
	# torn lower edge; and one flap hanging from the -Z side
	if tarp > 0.0:
		var c := new_mesh()
		_cloth_sheet(c, Vector3(ends[0] - 0.1, ridge + 0.03, 0), Vector3(ends[1] + 0.1, ridge + 0.03, 0), Vector3(0, -ridge * 0.8, spread * 0.85), 10, 7, tarp)
		_cloth_sheet(c, Vector3(ends[0] - 0.1, ridge + 0.03, 0), Vector3(ends[0] + 1.1, ridge + 0.03, 0), Vector3(0.0, -ridge * 0.55, -spread * 0.5), 5, 5, tarp * 0.5)
		add_mesh(c, {"c": _cloth_mat(tarp_color)}, null, "Tarp")


func _cloth_sheet(c: RelicMesh, a: Vector3, b: Vector3, down: Vector3, nx: int, ny: int, keep: float) -> void:
	## A sagging sheet from edge a-b, hanging along `down`; cells drop out toward the lower edge.
	var g := []
	for j in ny + 1:
		var row := []
		var v := float(j) / ny
		for i in nx + 1:
			var u := float(i) / nx
			var sagv := sin(u * PI) * 0.18 * v
			var flap := Vector3(rng.randf_range(-0.03, 0.03), rng.randf_range(-0.03, 0.03), sin(u * 7.0 + v * 3.0) * 0.06 * v + rng.randf_range(-0.04, 0.04) * v)
			row.append(a.lerp(b, u) + down * v + Vector3(0, -sagv, 0) + down.normalized() * 0.0 + flap)
		g.append(row)
	for j in ny:
		for i in nx:
			var v := (j + 0.5) / ny
			var lost := v * v * 1.35 * (1.0 - keep) + rng.randf() * 0.5
			if v > 0.25 and lost > 0.55:
				continue
			var p00: Vector3 = g[j][i]; var p10: Vector3 = g[j][i + 1]
			var p01: Vector3 = g[j + 1][i]; var p11: Vector3 = g[j + 1][i + 1]
			# ragged: sometimes only one triangle of the cell survives
			if rng.randf() < 0.85 or v < 0.3:
				c.tri("c", p00, p01, p11)
			if rng.randf() < 0.85 or v < 0.3:
				c.tri("c", p00, p11, p10)


func _cloth_mat(col: Color) -> StandardMaterial3D:
	var k := col.to_html()
	if _cloth.has(k):
		return _cloth[k]
	var m := FABRIC.duplicate() as StandardMaterial3D
	m.albedo_color = col
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.uv1_scale = Vector3(2, 2, 2)
	_cloth[k] = m
	return m
