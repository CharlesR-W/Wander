@tool
class_name GlacierCave
extends IceCavern
## An ice step in a glacier with a cave in it (docs/recipes/glacier.md): IceCavern's chambers, passages
## and solids, plus the glacier itself as one more void, "the outside", so the cave, its mouth, the ice
## cliff it opens in and the glacier top above are one scalloped ice surface. Everything above the ice
## surface G (glacier.r16, the same map GlacierSurface uses; G - `top_sink`) inside `region` is air.
## The landform recipe makes G step down across the glacier at the cave (the cliff) and hides
## GlacierSurface inside `region`; the region's sides must be buried in rock (the recipe's gate), since
## faces outside `region` shrunk by `edge` m are dropped and leave a cut there.
## Origin = the mouth's floor on the cliff line; the cave runs toward -Z. Coordinates as IceCavern.
## Extras over IceCavern:
##  - `windows`: AABBs (local). Faces whose centre is inside one get `window_material` (glacier_window:
##    see-through ice that tints and fogs what lies behind by its distance), so something set in the ice
##    behind them (a ship, a body, a machine) shows from outside and from inside the cave.
##  - per-vertex UV for glacier_ice.gdshader mode 1: x = interior (0 at the mouth and outside .. 1 deep
##    inside: the sun and sky are shut out), y = glow (light through thin ice: exp(-ice above or in front /
##    `glow_length`)), so the cave lights itself in blue with few or no lights.
## The terrain must stay below the cave floor under the voids (the recipe carves it), or it shows inside.

@export_file("*.r16") var glacier_map := "":
	set(v): glacier_map = v; _queue()
## The meshed volume (local). Its sides must be inside rock; its top above the ice; its bottom below.
@export var region := AABB(Vector3(-44, -6, -56), Vector3(88, 40, 68)):
	set(v): region = v; _queue()
## The glacier top sits this far below G, under GlacierSurface's edge where they overlap.
@export var top_sink := 0.1:
	set(v): top_sink = v; _queue()
## Wall relief multiplier of the cliff and the glacier top (IceCavern `relief` x this).
@export var face_relief := 1.0:
	set(v): face_relief = v; _queue()
## Faces this close to the region's sides are dropped (the grid's border).
@export var edge := 1.0:
	set(v): edge = v; _queue()
@export var windows: Array[AABB] = []:
	set(v): windows = v; _queue()
@export var window_material: Material:
	set(v): window_material = v; _queue()
## Metres over which a window fades into opaque ice at its edges.
@export var window_feather := 3.5:
	set(v): window_feather = v; _queue()
## Metres of ice over which the transmitted glow falls to 1/e.
@export var glow_length := 9.0:
	set(v): glow_length = v; _queue()

const K_OUT := 10
var _tg := PackedFloat32Array()   # top height grid (local y) over the region at 1 m
var _tnx := 0
var _tnz := 0

func _map_path() -> String:
	if glacier_map != "": return glacier_map
	var root: Node = self
	while root.get_parent() != null and not (root.get_parent() is Window): root = root.get_parent()
	for n in root.find_children("*", "Node3D", true, false):
		if n is Terrain and String((n as Terrain).height_map) != "":
			return String((n as Terrain).height_map).get_base_dir().path_join("glacier.r16")
	return ""

## Top of the ice (local y) over the region, sampled once from the glacier map at 1 m.
func _load_top() -> void:
	_tnx = int(region.size.x) + 3; _tnz = int(region.size.z) + 3
	_tg = PackedFloat32Array(); _tg.resize(_tnx * _tnz)
	var path := _map_path()
	var gs := GlacierSurface.new()
	gs.glacier_map = path
	var ok := path != "" and FileAccess.file_exists(path) and gs._load()
	var xf := global_transform if is_inside_tree() else transform
	for j in _tnz:
		for i in _tnx:
			var lp := Vector3(region.position.x - 1 + i, 0.0, region.position.z - 1 + j)
			var wp := xf * lp
			var h := (gs._g(wp.x, wp.z) - xf.origin.y - top_sink) if ok else region.end.y - 4.0
			_tg[j * _tnx + i] = h
	gs.free()
	if not ok: push_warning("GlacierCave %s: no glacier map (%s); flat top" % [name, path])

func _top(x: float, z: float) -> float:
	var fx := clampf(x - (region.position.x - 1), 0.0, _tnx - 1.001)
	var fz := clampf(z - (region.position.z - 1), 0.0, _tnz - 1.001)
	var i := int(fx); var j := int(fz)
	var u := fx - i; var v := fz - j
	var k := j * _tnx + i
	return lerpf(lerpf(_tg[k], _tg[k + 1], u), lerpf(_tg[k + _tnx], _tg[k + _tnx + 1], u), v)

func _parse() -> void:
	super._parse()
	_load_top()
	var pr := Prim.new()
	pr.kind = K_OUT
	pr.box = region
	pr.mult = face_relief
	pr.fr = 0.0
	pr.rb = 0.0
	_voids.append(pr)

func _eval(pr: Prim, p: Vector3) -> Vector4:
	if pr.kind != K_OUT: return super._eval(pr, p)
	var s := _top(p.x, p.z)
	var sx := (_top(p.x + 0.5, p.z) - _top(p.x - 0.5, p.z))
	var sz := (_top(p.x, p.z + 0.5) - _top(p.x, p.z - 0.5))
	var k := sqrt(1.0 + sx * sx + sz * sz)
	return Vector4((s - p.y) / k, sx / k, -1.0 / k, sz / k)

func _cache_key() -> String:
	var path := _map_path()
	var xf := global_transform if is_inside_tree() else transform
	return (super._cache_key() + var_to_str([region, top_sink, face_relief, edge, windows, window_feather, glow_length, xf,
		FileAccess.get_md5(path) if path != "" else ""])).md5_text()

func _clean(verts: PackedVector3Array, tris: PackedInt32Array) -> PackedInt32Array:
	var keep := region.grow(-edge)
	var out := PackedInt32Array()
	for t in range(0, tris.size(), 3):
		var c := (verts[tris[t]] + verts[tris[t + 1]] + verts[tris[t + 2]]) / 3.0
		if c.x < keep.position.x or c.x > keep.end.x or c.z < keep.position.z or c.z > keep.end.z or c.y > keep.end.y or c.y < keep.position.y:
			continue
		out.append(tris[t]); out.append(tris[t + 1]); out.append(tris[t + 2])
	return super._clean(verts, out)

## Window weight at a vertex: 1 inside, falling to 0 within `window_feather` m of its window's edges
## (measured across the face, i.e. on the two axes the face normal is not along).
func _window_weight(p: Vector3, n: Vector3) -> float:
	var best := 0.0
	for w in windows:
		var b := w as AABB
		if not b.grow(0.01).has_point(p): continue
		var dx := minf(p.x - b.position.x, b.end.x - p.x)
		var dy := minf(p.y - b.position.y, b.end.y - p.y)
		var dz := minf(p.z - b.position.z, b.end.z - p.z)
		var a := n.abs()
		var d := minf(dx, dy) if a.z >= a.x and a.z >= a.y else (minf(dx, dz) if a.y >= a.x else minf(dy, dz))
		best = maxf(best, smoothstep(0.0, window_feather, d))
	return best

## Interior (0 outside .. 1 deep in) and glow for a vertex.
func _light_uv(p: Vector3) -> Vector2:
	if _tg.is_empty(): _load_top()
	var above := _top(p.x, p.z) - p.y
	var behind := -p.z
	var inside := smoothstep(1.0, 3.0, above) * smoothstep(0.5, 7.0, behind)
	var thick := maxf(minf(above, behind + 1.5), 0.0)
	return Vector2(inside, inside * exp(-thick / maxf(glow_length, 0.1)))

func _attach(data: Dictionary) -> void:
	var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ck in data["chunks"]:
		var mat: int = ck[0]
		var verts: PackedVector3Array = ck[3]
		var nrm: PackedVector3Array = ck[4]
		var col: PackedColorArray = ck[5]
		# split off window faces (packed arrays are values: keep one set of locals per group)
		var ov := PackedVector3Array(); var on := PackedVector3Array(); var oc := PackedColorArray(); var ou := PackedVector2Array()
		var wv := PackedVector3Array(); var wn := PackedVector3Array(); var wc := PackedColorArray(); var wu := PackedVector2Array()
		for t in range(0, verts.size(), 3):
			var c := (verts[t] + verts[t + 1] + verts[t + 2]) / 3.0
			var win := false
			for w in windows:
				if (w as AABB).has_point(c): win = true; break
			for q in 3:
				var uvq := _light_uv(verts[t + q])
				if win:
					var cw := col[t + q]
					cw.a = _window_weight(verts[t + q], nrm[t + q])
					wv.append(verts[t + q]); wn.append(nrm[t + q]); wc.append(cw); wu.append(uvq)
				else:
					ov.append(verts[t + q]); on.append(nrm[t + q]); oc.append(col[t + q]); ou.append(uvq)
		var groups := [[ov, on, oc, ou], [wv, wn, wc, wu]]
		for gi in 2:
			var G: Array = groups[gi]
			if (G[0] as PackedVector3Array).is_empty(): continue
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = G[0]
			arrays[Mesh.ARRAY_NORMAL] = G[1]
			arrays[Mesh.ARRAY_COLOR] = G[2]
			arrays[Mesh.ARRAY_TEX_UV] = G[3]
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			var mi := MeshInstance3D.new()
			mi.name = "_%s_%d_%d" % ["Window" if gi == 1 else ("Floor" if mat == 1 else "Wall"), ck[1], ck[2]]
			mi.mesh = am
			mi.material_override = window_material if gi == 1 else (floor_material if mat == 1 else wall_material)
			mi.cast_shadow = cast   # windows too: what is set in the ice is out of the sun
			mi.layers = visual_layers
			mi.set_meta("_ice", true)
			add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		var body := StaticBody3D.new()
		body.name = "_Body_%d_%d_%d" % [mat, ck[1], ck[2]]
		body.set_meta("footstep", footstep)
		body.set_meta("_ice", true)
		var cs := CollisionShape3D.new()
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(verts)
		cs.shape = shape
		body.add_child(cs)
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
