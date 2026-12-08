@tool
class_name IsleSet
extends Node3D
## The ground of a sky of floating islands (docs/recipes/floating-isles.md): put every FloatingIsland
## under one IsleSet (children, or grandchildren under plain Node3Ds), and the IsleSet near the top of
## the place scene, at the origin, so ground lookups find it first:
##  - TimberMesh.find_ground() (TrailBridge, Boardwalk, CliffSteps, RopeRail) takes the first node in a
##    breadth-first walk that has ground_at(world): ground_at returns the top of the island under
##    world x, z (of several stacked, the one whose top is nearest the query's y), and the query's own
##    y where no island is under it (a bridge end over the void keeps its y).
##  - Relics, lantern lines and FX look for the group "snowfield" with height_at(x, z): the IsleSet joins
##    it. height_at (local x, z) is the highest top under the point, else the nearest island's middle.
##  - NatureScatter: `ground = NodePath("../Isles")` (or the island itself) with respect_ground: items
##    stand only on tops, 1 m + their radius in from the lip, off painted paths (scatter_ok).
## `margin` (m): a query this far outside an island's lip still counts as on it (bridge ends at the edge).

@export var margin := 0.6

var _cache: Array = []
var _cache_frame := -1


func _ready() -> void:
	add_to_group("snowfield")


## Every FloatingIsland under this node (cached for the frame).
func isles() -> Array:
	var f := Engine.get_process_frames()
	if f == _cache_frame and _cache.all(func(n): return is_instance_valid(n)): return _cache
	_cache_frame = f
	_cache = []
	var stack: Array[Node] = [self]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			if c is FloatingIsland: _cache.append(c)
			else: stack.append(c)
	return _cache


## The island under a world point (stacked: the one whose top is nearest p.y), or null.
func isle_at(world: Vector3) -> FloatingIsland:
	var best: FloatingIsland = null
	var bd := INF
	for isle: FloatingIsland in isles():
		if not isle.contains(Vector2(world.x, world.z), margin): continue
		var dd := absf(isle.ground_at(world) - world.y)
		if dd < bd:
			bd = dd; best = isle
	return best


## World height of the island top under a world point; the point's own y where there is none.
func ground_at(world: Vector3) -> float:
	var isle := isle_at(world)
	return isle.ground_at(world) if isle else world.y


## Local height of the highest island top under local (x, z); off every island, the nearest island's
## middle (so a relic line crossing a gap does not drop to y 0).
func height_at(x: float, z: float) -> float:
	var xf := global_transform if is_inside_tree() else transform
	var w := xf * Vector3(x, 0, z)
	var best := -INF
	var near_d := INF
	var near_y := 0.0
	for isle: FloatingIsland in isles():
		if isle.contains(Vector2(w.x, w.z), margin):
			best = maxf(best, isle.ground_at(w))
		else:
			var o := isle.global_position if isle.is_inside_tree() else isle.position
			var dd := Vector2(o.x - w.x, o.z - w.z).length()
			if dd < near_d:
				near_d = dd; near_y = isle.ground_at(Vector3(o.x, 0, o.z))
	var wy := best if best > -INF else near_y
	return (xf.affine_inverse() * Vector3(w.x, wy, w.z)).y


## May an item of radius r stand at local (x, z)? Only on an island top, in from its lip, off paths.
func scatter_ok(x: float, z: float, r: float) -> bool:
	var xf := global_transform if is_inside_tree() else transform
	var w := xf * Vector3(x, 0, z)
	for isle: FloatingIsland in isles():
		if not isle.contains(Vector2(w.x, w.z)): continue
		var l := (isle.global_transform if isle.is_inside_tree() else isle.transform).affine_inverse() * w
		if isle.scatter_ok(l.x, l.z, r): return true
	return false
