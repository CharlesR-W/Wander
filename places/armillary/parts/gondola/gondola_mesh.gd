@tool
extends "res://core/kit/steel_mesh.gd"
## The kit's mesh builder plus what the gondola needs: swept arcs, lathed shapes, rivets, glass panes,
## and the material table (the place's palette where it exists, stand-ins where it does not).

const PALETTE := "res://places/armillary/materials/"
## slot -> [palette file, or "" for none, stand-in colour, roughness, metallic]
const SLOTS := {
	"cream":  ["steel_cream_local.tres", Color(0.74, 0.69, 0.56), 0.5, 0.0],
	"green":  ["steel_greygreen_local.tres", Color(0.27, 0.32, 0.27), 0.5, 0.0],
	"dark":   ["steel_lattice_local.tres", Color(0.045, 0.048, 0.052), 0.55, 0.4],
	"steel":  ["steel_bright_local.tres", Color(0.42, 0.43, 0.43), 0.35, 0.9],
	"brass":  ["brass_local.tres", Color(0.62, 0.45, 0.2), 0.32, 0.9],
	"oak":    ["oak_joinery_h_local.tres", Color(0.36, 0.22, 0.11), 0.5, 0.0],
	"cork":   ["cork_local.tres", Color(0.38, 0.25, 0.15), 0.8, 0.0],
	"wool":   ["wool_navy_local.tres", Color(0.16, 0.17, 0.2), 0.95, 0.0],
	"canvas": ["", Color(0.3, 0.3, 0.25), 0.9, 0.0],
	"enamel": ["enamel_green_local.tres", Color(0.05, 0.13, 0.09), 0.25, 0.0],
	"white":  ["enamel_cream_local.tres", Color(0.78, 0.76, 0.7), 0.3, 0.0],
	"plate":  ["", Color(0.5, 0.47, 0.38), 0.75, 0.0],
	"ribbon": ["ferrite_uv.tres", Color(0.03, 0.031, 0.035), 0.7, 0.1],
	"silver": ["", Color(0.6, 0.62, 0.66), 0.3, 0.9],
	"oak_z":  ["oak_joinery_v_local.tres", Color(0.36, 0.22, 0.11), 0.5, 0.0],
	"rubber": ["bakelite_local.tres", Color(0.03, 0.03, 0.03), 0.8, 0.0],
	"oat":    ["wool_oat_local.tres", Color(0.5, 0.45, 0.36), 0.95, 0.0],
	"rib":    ["steel_rib_local.tres", Color(0.2, 0.24, 0.2), 0.5, 0.0],
	"edge":   ["glass_edge.tres", Color(0.12, 0.27, 0.21), 0.15, 0.0],
	"glass":  ["glass_thick.tres", Color(0.6, 0.75, 0.72, 0.07), 0.05, 0.0],
}
static var _cache := {}

static func mat(slot: String) -> Material:
	if _cache.has(slot):
		return _cache[slot]
	var s: Array = SLOTS[slot]
	var m: Material
	if s[0] != "" and ResourceLoader.exists(PALETTE + s[0]):
		m = load(PALETTE + s[0])
		if m is BaseMaterial3D and m.uv1_world_triplanar:   # world triplanar swims on a moving car
			m = m.duplicate()
			m.uv1_world_triplanar = false
	else:
		var sm := StandardMaterial3D.new()
		sm.albedo_color = s[1]
		sm.roughness = s[2]
		sm.metallic = s[3]
		if slot == "glass":
			sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			sm.cull_mode = BaseMaterial3D.CULL_DISABLED
		m = sm
	_cache[slot] = m
	return m

## One MeshInstance3D for everything opaque and one, casting no shadow, for the glass.
func finish(owner: Node3D, shadows := true) -> void:
	var glass = _st.get("glass")
	_st.erase("glass")
	var mats := {}
	for s in _st: mats[s] = mat(s)
	if not _st.is_empty():
		commit(owner, mats, shadows)
	if glass:
		_st = {"glass": glass}
		commit(owner, {"glass": mat("glass")}, false, null, "_Glass")
	_st = {}

func _quad(st: SurfaceTool, p: Array, n: Array, uv: Array) -> void:
	var f: Vector3 = (n[0] + n[1] + n[2] + n[3]).normalized()
	_tri(st, [p[0], p[1], p[2]], [n[0], n[1], n[2]], [uv[0], uv[1], uv[2]], f)
	_tri(st, [p[0], p[2], p[3]], [n[0], n[2], n[3]], [uv[0], uv[2], uv[3]], f)

## Rectangular bar bent round a circle in the plane (u, v): middle radius R, `w` along the axis, `h` radially.
func arc(slot: String, c: Vector3, u: Vector3, v: Vector3, R: float, w: float, h: float, a0: float, a1: float, n: int) -> void:
	var st := _tool(slot)
	var ax := u.cross(v).normalized()
	for i in n:
		var A := lerpf(a0, a1, float(i) / n); var B := lerpf(a0, a1, float(i + 1) / n)
		var ra := u * cos(A) + v * sin(A); var rb := u * cos(B) + v * sin(B)
		var la := A * R; var lb := B * R
		for s: float in [-1.0, 1.0]:
			var rr := R + s * h * 0.5
			_quad(st, [c + ra * rr - ax * w * 0.5, c + rb * rr - ax * w * 0.5, c + rb * rr + ax * w * 0.5, c + ra * rr + ax * w * 0.5],
				[ra * s, rb * s, rb * s, ra * s], [Vector2(la, 0), Vector2(lb, 0), Vector2(lb, w), Vector2(la, w)])
			var z := ax * s * w * 0.5
			_quad(st, [c + ra * (R - h * 0.5) + z, c + rb * (R - h * 0.5) + z, c + rb * (R + h * 0.5) + z, c + ra * (R + h * 0.5) + z],
				[ax * s, ax * s, ax * s, ax * s], [Vector2(la, 0), Vector2(lb, 0), Vector2(lb, h), Vector2(la, h)])
	if a1 - a0 < TAU - 0.01:
		for e: Array in [[a0, -1.0], [a1, 1.0]]:
			var r: Vector3 = u * cos(e[0]) + v * sin(e[0])
			var t: Vector3 = (v * cos(e[0]) - u * sin(e[0])) * float(e[1])
			poly(slot, PackedVector3Array([c + r * (R - h * 0.5) - ax * w * 0.5, c + r * (R + h * 0.5) - ax * w * 0.5,
				c + r * (R + h * 0.5) + ax * w * 0.5, c + r * (R - h * 0.5) + ax * w * 0.5]), t)

## Turned shape: `prof` is (radius, height) pairs from bottom to top; `up` is its axis. Smooth across the profile.
func lathe(slot: String, base: Vector3, prof: Array, sides := 20, up := Vector3.UP) -> void:
	var st := _tool(slot)
	var ref := Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.BACK
	var x := ref.cross(up).normalized(); var z := x.cross(up)
	for k in range(prof.size() - 1):
		var p0: Vector2 = prof[k]; var p1: Vector2 = prof[k + 1]
		var d := p1 - p0
		if d.length() < 1e-5: continue
		var nr := d.y / d.length(); var ny := -d.x / d.length()
		for i in sides:
			var A := TAU * i / sides; var B := TAU * (i + 1) / sides
			var ra := x * cos(A) + z * sin(A); var rb := x * cos(B) + z * sin(B)
			var na := ra * nr + up * ny; var nb := rb * nr + up * ny
			_quad(st, [base + ra * p0.x + up * p0.y, base + rb * p0.x + up * p0.y, base + rb * p1.x + up * p1.y, base + ra * p1.x + up * p1.y],
				[na, nb, nb, na], [Vector2(A * 0.1, p0.y), Vector2(B * 0.1, p0.y), Vector2(B * 0.1, p1.y), Vector2(A * 0.1, p1.y)])

## Domed rivet heads every `gap` metres from a to b, standing out along `n`.
func rivets(slot: String, a: Vector3, b: Vector3, n: Vector3, gap := 0.16, r := 0.011) -> void:
	var L := a.distance_to(b)
	var k := maxi(1, roundi(L / gap))
	for i in k:
		lathe(slot, a.lerp(b, (i + 0.5) / k), [Vector2(r, 0), Vector2(r * 0.75, r * 0.55), Vector2(0, r * 0.7)], 6, n)

## A pane with the thickness showing: two faces `t` apart. Corners in order round the pane.
func pane(pts: Array, t := 0.03) -> void:
	var q := PackedVector3Array(pts)
	var n := (q[1] - q[0]).cross(q[2] - q[0]).normalized()
	for s: float in [-0.5, 0.5]:
		var f := PackedVector3Array()
		for p in q: f.append(p + n * t * s)
		poly("glass", f, n * signf(s))

## Four telescoping glazed door leaves (two a side, 0.29 wide each) for a 1.14 x 2.06 m doorway, as
## children of `owner`. `z` is the plane of the first pair; the second runs `dz` from it.
static func make_leaves(owner: Node3D, z: float, dz: float) -> Array:
	var out := []
	for k in 2:
		for s: float in [-1.0, 1.0]:
			var n := Node3D.new()
			n.name = "_Leaf"
			owner.add_child(n, true)
			n.position = Vector3(0, 0, z + dz * k)
			n.set_meta("x0", s * (0.143 if k == 0 else 0.4275))
			n.set_meta("x1", s * 0.717)
			var m = new()
			var w := 0.293; var h := 2.045
			for x: float in [-1.0, 1.0]:
				m.box("cream", Vector3(x * (w * 0.5 - 0.02), h * 0.5 + 0.005, 0), Vector3(0.04, h, 0.03))
			for y: float in [0.03, 0.9, h - 0.03]:
				m.box("cream", Vector3(0, y, 0), Vector3(w, 0.06, 0.029))
			m.box("green", Vector3(0, 0.46, 0), Vector3(w - 0.07, 0.84, 0.014))
			if k == 0:
				m.box("rubber", Vector3(-s * (w * 0.5 - 0.003), h * 0.5, 0), Vector3(0.006, h, 0.034))
				m.tube("brass", Vector3(-s * 0.1, 0.96, -dz * 0.7), Vector3(-s * 0.1, 1.2, -dz * 0.7), 0.009, 8, true)
			m.pane([Vector3(-w * 0.5 + 0.04, 0.93, 0), Vector3(w * 0.5 - 0.04, 0.93, 0), Vector3(w * 0.5 - 0.04, h - 0.06, 0), Vector3(-w * 0.5 + 0.04, h - 0.06, 0)], 0.012)
			m.finish(n, true)
			out.append(n)
	pose_leaves(out, 0.0)
	return out

static func pose_leaves(leaves: Array, o: float) -> void:
	for n: Node3D in leaves:
		n.position.x = lerpf(n.get_meta("x0"), n.get_meta("x1"), o)
