@tool
class_name RockArch
extends Node3D
## Natural rock arch (docs/recipes/rock-forms.md). Built at load. Origin = centre of the opening at
## ground level; the span runs along X, you walk through it along Z. `span` = opening width at the
## ground, `height` = clearance under the crown. The rock band arches over it: `leg` m thick (along
## the span) at the feet, `crown` m thick over the top, `depth` m through (along Z, `crown_depth`
## at the top); the feet flare and go `sink` m into the ground. `fin` > 0 adds rock above the crown
## (a fin with a hole, like Durdle Door) instead of a thin bow; `skew` (-1..1) makes one leg heavier.
## Walls carry beds (`strata`) that follow the world's horizontal, so the layers run straight through
## the legs and the lintel as in real arches. Walk-under: span ~6-10, height ~5-8. Seen from afar:
## span 25-50, height 20-40 (`cell` 0.9+). Collision: trimesh.

@export var span := 8.0:
	set(v): span = v; _queue()
@export var height := 7.0:
	set(v): height = v; _queue()
@export var leg := 4.0:
	set(v): leg = v; _queue()
@export var crown := 2.4:
	set(v): crown = v; _queue()
@export var depth := 5.0:
	set(v): depth = v; _queue()
@export var crown_depth := 3.2:
	set(v): crown_depth = v; _queue()
@export var fin := 1.2:
	set(v): fin = v; _queue()
## Extra thickness on the outer side at the shoulders (m): squarer outer outline, less of a hoop.
@export var shoulder := 2.0:
	set(v): shoulder = v; _queue()
@export_range(-1.0, 1.0) var skew := 0.0:
	set(v): skew = v; _queue()
## Roundness of the opening: 2 = elliptic, 3+ = squarer shoulders.
@export var squareness := 2.3:
	set(v): squareness = v; _queue()
@export var strata := 0.35:
	set(v): strata = v; _queue()
@export var strata_h := 1.3:
	set(v): strata_h = v; _queue()
@export var joints := 0.35:
	set(v): joints = v; _queue()
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
@export var sink := 2.0:
	set(v): sink = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var cell := 0.45:
	set(v): cell = v; _queue()
@export var collide := true:
	set(v): collide = v; _queue()
@export var footstep := "stone":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _built: Array[Node] = []


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild.call_deferred()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n): n.queue_free()
	_built.clear()
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var sc := clampf((span + height) / 15.0, 0.6, 3.0)
	var d := RockMesh.Disp.new(seed, 4.0 * sc, 1.6 * sc, 2.5 * sc)
	d.lump_amp = 0.22 * roughness * sc
	d.ridge_amp = 0.18 * roughness * sqrt(sc)
	d.joint_amp = joints * roughness
	d.strata_amp = strata * roughness
	d.strata_h = strata_h
	# spine: the midline of the rock band, a superellipse over the opening, legs carried straight down
	var a := span * 0.5 + leg * 0.5
	var b := height + crown * 0.5
	var dense := PackedVector2Array()
	var leg_n := 6
	for j in leg_n:   # right leg, from below ground up
		dense.append(Vector2(a, lerpf(-sink, 0.0, float(j) / leg_n)))
	var N := 90
	for j in N + 1:
		var t := PI * float(j) / N
		var cs := cos(t); var sn := sin(t)
		dense.append(Vector2(a * signf(cs) * pow(absf(cs), 2.0 / squareness), b * pow(sn, 2.0 / squareness)))
	for j in range(1, leg_n + 1):
		dense.append(Vector2(-a, lerpf(0.0, -sink, float(j) / leg_n)))
	var length := 0.0
	for i in range(1, dense.size()): length += dense[i].distance_to(dense[i - 1])
	var ns := maxi(24, int(length / cell))
	var spine := RockMesh.even2(dense, ns)
	var nrm2 := RockMesh.normals2(spine, false)   # outward (away from the opening)
	var ring := clampi(int(PI * (leg + depth) / cell), 20, 120)
	var rows: Array = []; var dark: Array = []
	for i in ns:
		var s := spine[i]
		var n2 := nrm2[i]
		# 0 at the feet .. 1 at the crown, by height
		var up := clampf(s.y / maxf(b, 0.1), 0.0, 1.0)
		var cw := smoothstep(0.35, 1.0, up)
		var side := signf(s.x)
		var lk := 1.0 + skew * side * 0.35
		var th := lerpf(leg * lk, crown, cw)
		var dp := lerpf(depth * lk, crown_depth, cw)
		var foot := 1.0 - smoothstep(-0.5, 2.5, s.y)
		th *= 1.0 + 0.8 * foot; dp *= 1.0 + 0.5 * foot
		var ang := atan2(maxf(s.y, 0.0) / maxf(b, 0.1), absf(s.x) / maxf(a, 0.1))
		var sh := shoulder * pow(sin(2.0 * ang), 2.0)
		var off := fin * 0.5 * smoothstep(0.55, 1.0, up) + sh * 0.5
		th += fin * smoothstep(0.55, 1.0, up) + sh
		var c3 := Vector3(s.x, s.y, 0) + Vector3(n2.x, n2.y, 0) * off
		var N3 := Vector3(n2.x, n2.y, 0)
		var row := PackedVector3Array(); var drow := PackedFloat32Array()
		for k in ring:
			var ph := TAU * k / ring
			var cp := cos(ph); var sp := sin(ph)
			var e := 5.0
			var u := signf(cp) * pow(absf(cp), 2.0 / e)
			var v := signf(sp) * pow(absf(sp), 2.0 / e)
			var p := c3 + N3 * (u * th * 0.5) + Vector3.BACK * (v * dp * 0.5)
			var nn := (N3 * signf(cp) * pow(absf(cp), 1.0 - 2.0 / e) / th + Vector3.BACK * signf(sp) * pow(absf(sp), 1.0 - 2.0 / e) / dp)
			nn = nn.normalized() if nn.length_squared() > 1e-10 else N3
			p += nn * d.at(xf * p, (xf.basis * nn).normalized())
			row.append(p)
			# underside of the lintel is darker (sky hidden)
			drow.append(lerpf(1.0, 0.7, clampf(-nn.dot(N3), 0.0, 1.0) * cw))
		rows.append(row); dark.append(drow)
	var rm := RockMesh.new()
	rm.add_grid(rows, true, true, Callable(), dark)
	var mi := rm.commit(self, RockMesh.skin(material), collide, 1.3, true, "Arch")
	_built.append(mi)
	mi.set_meta("footstep", footstep)
	for c in mi.get_children(): c.set_meta("footstep", footstep)
