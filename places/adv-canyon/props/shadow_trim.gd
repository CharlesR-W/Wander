extends Node
## adv-canyon (perf): only the Terrain tiles round the canyon cast sun shadows. The walkable square is
## 440 m at 1 m cells and every 64 m tile cast, so the sun's two shadow splits drew ~500k triangles of
## open plain and flat mesa top that shade nothing. Tiles whose box misses every `keep` rect (x, z, w, d
## in world metres) stop casting. Waits for the Terrain to build (it builds deferred) and re-checks for
## every second in case it rebuilds (49 tiles: negligible). A place-local stand-in for a Terrain
## "shadow extent" option.
## `sun_orthogonal`: the sun's shadow as one orthogonal map instead of Weather's two PSSM splits (the
## casters are drawn once, not twice: measured -2 ms ShotReach, -3 ms ShotPool on the Intel GPU). The
## slot's shadows are cliff-sized, so the coarser near texels don't show. Found at `sun_path`.

@export var keep: Array[Rect2] = []
@export var sun_orthogonal := true
@export var sun_path := NodePath("../../../Environment/_Sun")
var _frames := 0


func _process(_dt: float) -> void:
	_frames += 1
	if _frames % 30 == 1:
		_apply()


func _apply() -> void:
	var sun := get_node_or_null(sun_path) as DirectionalLight3D
	if sun and sun_orthogonal:
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	for t in get_tree().get_nodes_in_group("snowfield"):
		for c in t.get_children(true):
			if not (c is MeshInstance3D and c.has_meta("_snowfield")): continue
			var mi := c as MeshInstance3D
			if mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or mi.mesh == null: continue
			var box: AABB = mi.global_transform * mi.get_aabb()
			var r := Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
			var hit := false
			for k in keep:
				if k.intersects(r):
					hit = true
					break
			if not hit:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
