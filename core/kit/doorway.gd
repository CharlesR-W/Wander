@tool
class_name Doorway
extends Node3D
## The casing, threshold and (optionally) a closed leaf for a module door socket
## (docs/fast-levels/MODULES.md). Origin = the socket: centre of the opening's bottom edge on the
## module's OUTER wall face; the module's own wall lies along +Z (0 .. depth_in), the joined
## module's wall along -Z (-depth_out .. 0). Jambs and head line the whole reveal and stand `proud`
## past both outer faces, `frame_width` wide on the face (the gap Room's baseboards leave).
## leaf: none = open doorway; fixed = a closed door that does not open (caps); plug = wall fill.
## A hinged leaf is an ordinary door.gd assembly added by hand as a child of this node.

@export var width := 1.0:
	set(v): width = v; _queue()
@export var height := 2.1:
	set(v): height = v; _queue()
@export var depth_in := 0.15:   ## the module's wall thickness (+Z side)
	set(v): depth_in = v; _queue()
@export var depth_out := 0.15:  ## the joined module's wall thickness (-Z side); 0 for caps
	set(v): depth_out = v; _queue()
@export var frame_width := 0.07:
	set(v): frame_width = v; _queue()
@export var proud := 0.02:
	set(v): proud = v; _queue()
@export_enum("none", "fixed", "plug") var leaf := "none":
	set(v): leaf = v; _queue()
@export var trim_material: Material:   ## casing on the +Z (this module's) half of the reveal
	set(v): trim_material = v; _queue()
## Casing on the -Z (joined module's) half; empty = trim_material. Each side then shows its own trim.
@export var trim_material_out: Material:
	set(v): trim_material_out = v; _queue()
@export var leaf_material: Material:
	set(v): leaf_material = v; _queue()
@export var knob_material: Material:
	set(v): knob_material = v; _queue()
@export var plug_material: Material:
	set(v): plug_material = v; _queue()
@export var threshold := true:
	set(v): threshold = v; _queue()

var _queued := false
var _csg: CSGCombiner3D

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _box(name_: String, pos: Vector3, sz: Vector3, mat: Material) -> CSGBox3D:
	var b := CSGBox3D.new()
	b.name = name_
	b.position = pos
	b.size = sz
	b.material = mat
	_csg.add_child(b)
	return b

func _rebuild() -> void:
	_queued = false
	if _csg and is_instance_valid(_csg):
		_csg.free()
	_csg = CSGCombiner3D.new()
	_csg.name = "_Brushes"
	_csg.use_collision = true
	add_child(_csg, false, Node.INTERNAL_MODE_FRONT)
	var ln := 0.012                       # lining reaches this far into the opening
	var fw := frame_width
	var z0 := -depth_out - proud
	var z1 := depth_in + proud
	# one casing through the reveal, or two halves split at the socket plane when the sides differ
	var spans := [[z0, z1, trim_material]]
	if trim_material_out and trim_material_out != trim_material and depth_out > 0.0:
		spans = [[z0, 0.0, trim_material_out], [0.0, z1, trim_material]]
	for sp in spans:
		var a: float = sp[0]; var b: float = sp[1]; var m: Material = sp[2]
		for side in [-1.0, 1.0]:
			_box("Jamb", Vector3(side * (width / 2 + fw / 2 - ln / 2), (height + fw) / 2, (a + b) / 2),
				Vector3(fw + ln, height + fw, b - a), m)
		_box("Head", Vector3(0, height + fw / 2 - ln / 2, (a + b) / 2), Vector3(width + 2 * fw, fw + ln, b - a), m)
	var cw := width - 2 * ln               # clear width
	if threshold:
		# covers the floor seam at the socket plane; visual only (12 mm is walkable anyway)
		var t := _box("Threshold", Vector3(0, ln / 2, (-depth_out + depth_in) / 2), Vector3(cw, ln, depth_out + depth_in), trim_material)
		t.use_collision = false
	match leaf:
		"fixed":
			var lz := depth_in - 0.035      # near the module's inner face, so it reads as a door from inside
			_box("Leaf", Vector3(0, (height - ln) / 2 + ln, lz), Vector3(cw - 0.006, height - 2 * ln - 0.004, 0.045), leaf_material)
			var kx := cw / 2 - 0.08
			var stem := CSGCylinder3D.new()
			stem.radius = 0.012; stem.height = 0.06; stem.material = knob_material
			stem.position = Vector3(kx, 1.0, lz + 0.05); stem.rotation_degrees = Vector3(90, 0, 0)
			_csg.add_child(stem)
			var knob := CSGSphere3D.new()
			knob.radius = 0.03; knob.radial_segments = 12; knob.rings = 6; knob.material = knob_material
			knob.position = Vector3(kx, 1.0, lz + 0.085)
			_csg.add_child(knob)
		"plug":
			_box("Plug", Vector3(0, height / 2, depth_in / 2), Vector3(width + 0.002, height + 0.002, depth_in - 0.004), plug_material)
