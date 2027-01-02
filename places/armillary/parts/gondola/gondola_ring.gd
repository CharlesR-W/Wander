@tool
extends Node3D
## The circle a gondola rides (see README.md beside this file). The node's origin is the circle's centre;
## +Y of the node must be world up. Nothing here is visible unless `draw_ribbon` is on (a plain stand-in).
## All angles are degrees round the ring from its highest point, turning from "top" toward axis x top.
## Stations are given as directions from the centre (e.g. a drum's axis), not as angles.

const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
## Cabin floor to the hoops' centre, which is the point that travels round the circle.
const CENTRE_Y := 1.25
## Cabin centre to its door face.
const CABIN_FACE := 1.28

@export var axis := Vector3(0.906, -0.395, 0.155):
	set(v): axis = v; _redraw()
@export var radius := 70.0:          ## middle of the ribbon
	set(v): radius = v; _redraw()
@export var ribbon_thickness := 1.2: ## radial
	set(v): ribbon_thickness = v; _redraw()
@export var ribbon_width := 4.5:     ## along the axis
	set(v): ribbon_width = v; _redraw()
## Ribbon's inner face to the cabin's centre. Under 3.0 the carriage's jaws come up through a landing floor.
@export var clearance := 3.12
## Which side of the ring the cabin door, and so every landing, is on: along the axis (+1) or against it (-1).
@export_enum("along axis:1", "against axis:-1") var door_side := -1
@export var station_names := PackedStringArray()
@export var station_dirs := PackedVector3Array()
@export var draw_ribbon := false:
	set(v): draw_ribbon = v; _redraw()

var car: Node3D                 # set by the gondola
var landings := {}              # station index -> gondola_station node, set by each station

func _ready() -> void:
	_redraw()

# ------------------------------------------------------------------ geometry (all in this node's space)
## The ring's axis, pointing out through the cabin door.
func out_axis() -> Vector3:
	return axis.normalized() * float(door_side)

func top() -> Vector3:
	var n := axis.normalized()
	return (Vector3.UP - n * n.y).normalized()

func radial(deg: float) -> Vector3:
	var a := deg_to_rad(deg)
	return top() * cos(a) + axis.normalized().cross(top()) * sin(a)

## Radius of the circle the cabin's centre travels.
func car_radius() -> float:
	return radius - ribbon_thickness * 0.5 - clearance

## The same everywhere on the ring: this is what "level" means. +Z goes out through the door.
func car_basis() -> Basis:
	var z := out_axis(); z.y = 0.0; z = z.normalized()
	return Basis(Vector3.UP.cross(z), Vector3.UP, z)

func car_transform(deg: float) -> Transform3D:
	return Transform3D(car_basis(), radial(deg) * car_radius() - Vector3.UP * CENTRE_Y)

## The carriage: +Y to the ribbon, +Z along the axis on the door side, origin at the cabin's centre.
func carriage_basis(deg: float) -> Basis:
	var r := radial(deg)
	var a := out_axis()
	return Basis(r.cross(a), r, a)

## Angle of the axis above (+) or below (-) level, seen going out of the door. The hoops lean by this.
func lean() -> float:
	return asin(clampf(out_axis().y, -1.0, 1.0))

## Floor-level gap between the cabin door and a landing. The ring leans, so a level cabin climbing past a
## landing also slides toward or away from it; this is the least gap at which it never touches.
func bridge_length() -> float:
	return 2.7 * absf(tan(lean())) + 0.2

func station_count() -> int:
	return mini(station_names.size(), station_dirs.size())

func station_angle(i: int) -> float:
	var d := station_dirs[i]
	var t := top()
	return fposmod(rad_to_deg(atan2(d.dot(axis.normalized().cross(t)), d.dot(t))), 360.0)

## Origin of a landing: floor level, middle of its door; +Z on into the landing, away from the ring.
func station_transform(i: int) -> Transform3D:
	var c := car_transform(station_angle(i))
	c.origin += c.basis.z * (CABIN_FACE + bridge_length())
	return c

# ------------------------------------------------------------------ the stand-in ribbon
func _redraw() -> void:
	if not is_node_ready():
		return
	Mesher.clear(self)
	if not draw_ribbon:
		return
	var m := Mesher.new()
	var t := ribbon_thickness * 0.5
	var b := Basis(top(), axis.normalized().cross(top()), axis.normalized())
	m.arc("ribbon", Vector3.ZERO, b.x, b.y, radius, ribbon_width, ribbon_thickness, 0.0, TAU, 240)
	for z: float in [-0.34, -0.3, 0.3, 0.34]:   # silver inlay, inside face
		m.arc("silver", b.z * z * ribbon_width, b.x, b.y, radius - t, 0.018, 0.012, 0.0, TAU, 240)
	m.finish(self, true)
