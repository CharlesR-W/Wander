extends Node
## Arctic Station master: frame-time helpers applied once at load to the instanced wings. Nothing here
## changes what the player sees from where they stand; each part can be switched off (the harness's
## `perf --floor-steps set:StationManager:<flag>=false` measures each one).
##
##  - shadow_fade: shadowed lights beyond `shadow_distance` stop casting shadows (the light itself stays
##    on). With every wing loaded, the shadowed library lights in view (41 in the place) exhausted the positional shadow atlas
##    and nearby omni lights lost half their shadow map (a straight-edged black wedge, far room at night).
##  - player_areas: every Area3D that watched physics layer 1 watches only `PLAYER_LAYER`, which the
##    player gets when it enters the tree. All kit Areas react to the "player" group only; watching
##    layer 1 paired them with the big static trimeshes (snowfield, cavern) every physics step.
##    Area collision *layers* are left alone (footstep reverb reads layers 1 and 20).
##  - far_cull: small instanced props (chairs, books, fittings; < `cull_max_size` m, not emissive, not in
##    a Fixture) in every wing but the Tower get a draw distance of `cull_range` m, like the crossing's
##    look-back test (places/as-crossing-v2/far_cull.gd). Architecture and lights are never ranged;
##    props that already have a range (the library's lib_far_cull.gd) keep theirs.
##  - regions: visual-only region hiding. The camera's position picks a region (S surface, U underground east,
##    N observatory/rail/far room, D cavern); each region hides named top-level groups of the wings that
##    can't be seen from there (or are too far to matter). Only `visible` on those group nodes changes:
##    collision, Areas, scripts and audio keep running. See REGION_CORES / REGION_HIDE below.
## The `Occluders` slab in place.tscn (occlusion culling) is a separate, conservative surface/underground
## split. WANDER_STATION_OPT=0 turns all of it off; =shadow,areas,cull,occ,regions keeps only the listed parts.

const PLAYER_LAYER := 22

@export var wings: Array[NodePath] = []
@export var far_cull_skip: Array[NodePath] = []
@export var shadow_fade := true:
	set(v): shadow_fade = v; if is_node_ready(): _apply_shadow_fade(v)
@export var shadow_distance := 40.0
@export var player_areas := true:
	set(v): player_areas = v; if is_node_ready(): _apply_areas(v)
@export var far_cull := true:
	set(v): far_cull = v; if is_node_ready(): _apply_far_cull(v)
@export var cull_range := 120.0
## > 0: unshadowed lights in the wings fade out beyond this many metres (fixture meshes stay lit).
## Off by default; for measuring the cost of distant lights (perf --floor-steps).
@export var light_fade := 0.0:
	set(v): light_fade = v; if is_node_ready(): _apply_light_fade(v)
@export var cull_max_size := 3.0
@export var regions := true:
	set(v): regions = v; if is_node_ready() and _plans_ready: _switch(_pick(_cam_pos(), true) if v else "")
## Probes of a wing that is partly hidden are hidden too, so they are never captured with their room missing.
@export var hide_probes := true

var _lights := {}     # Light3D -> [distance_fade_enabled, begin, shadow, length] as authored
var _areas := {}      # Area3D -> authored mask
var _ranged := {}     # GeometryInstance3D -> true (ranged by us)


func _ready() -> void:
	if Engine.is_editor_hint(): return
	# WANDER_STATION_OPT=0: everything off and the occluder slab hidden (for before/after shots).
	# WANDER_STATION_OPT=shadow,areas,cull,occ keeps only the listed parts.
	var opt := OS.get_environment("WANDER_STATION_OPT")
	if opt != "":
		var on := opt.split(",")
		shadow_fade = "shadow" in on; player_areas = "areas" in on; far_cull = "cull" in on
		var occ := get_node_or_null("../Occluders") as Node3D
		if occ: occ.visible = "occ" in on
	get_tree().node_added.connect(_on_node_added)
	_cams = get_tree().root.find_children("*", "Camera3D", true, false)
	for n in _all(get_tree().current_scene if get_tree().current_scene else get_parent()):
		if n.is_in_group("player"): _tag_player(n)
	# Wing helpers and kit nodes build their children in _ready / deferred calls; apply after them.
	await get_tree().process_frame
	await get_tree().process_frame
	_apply_shadow_fade(shadow_fade)
	_apply_areas(player_areas)
	_apply_far_cull(far_cull)
	print("station_manager: shadow fade on %d lights, %d areas player-only, %d props ranged" % [_lights.size(), _areas.size(), _ranged.size()])
	# Regions start after Place's start-up probe capture (3 frames at load) so those probes see whole rooms.
	for i in 4: await get_tree().process_frame
	_build_plans()
	_plans_ready = true
	if regions: _switch(_pick(_cam_pos(), true))


func _on_node_added(n: Node) -> void:
	if n is Camera3D: _cams.append(n)
	if n is CharacterBody3D:
		_tag_player.call_deferred(n)
	elif n is Area3D and player_areas and is_node_ready():
		_fix_area.call_deferred(n)


func _tag_player(n: Node) -> void:
	if is_instance_valid(n) and n is CollisionObject3D and n.is_in_group("player"):
		(n as CollisionObject3D).set_collision_layer_value(PLAYER_LAYER, true)


func _fix_area(a: Area3D) -> void:
	if not is_instance_valid(a) or a in _areas or not (a.collision_mask & 1): return
	_areas[a] = a.collision_mask
	a.collision_mask = 1 << (PLAYER_LAYER - 1)


func _apply_areas(on: bool) -> void:
	if on:
		for w in _wing_nodes():
			for n in _all(w):
				if n is Area3D: _fix_area(n)
	else:
		for a in _areas:
			if is_instance_valid(a): a.collision_mask = _areas[a]
		_areas.clear()


func _apply_shadow_fade(on: bool) -> void:
	if on:
		for w in _wing_nodes():
			for n in _all(w):
				if n is Light3D and not (n is DirectionalLight3D) and n.shadow_enabled and not n.distance_fade_enabled:
					var l := n as Light3D
					_lights[l] = [l.distance_fade_enabled, l.distance_fade_begin, l.distance_fade_shadow, l.distance_fade_length]
					l.distance_fade_enabled = true
					l.distance_fade_begin = 100000.0     # the light itself never fades
					l.distance_fade_shadow = shadow_distance
					l.distance_fade_length = 10.0
	else:
		for l in _lights:
			if is_instance_valid(l):
				var a: Array = _lights[l]
				l.distance_fade_enabled = a[0]; l.distance_fade_begin = a[1]
				l.distance_fade_shadow = a[2]; l.distance_fade_length = a[3]
		_lights.clear()


var _faded := {}      # Light3D -> authored [enabled, begin, length]

func _apply_light_fade(dist: float) -> void:
	for l in _faded:
		if is_instance_valid(l):
			var a: Array = _faded[l]
			l.distance_fade_enabled = a[0]; l.distance_fade_begin = a[1]; l.distance_fade_length = a[2]
	_faded.clear()
	if dist <= 0.0: return
	for w in _wing_nodes():
		for n in _all(w):
			if n is Light3D and not (n is DirectionalLight3D) and not n.shadow_enabled and not n.distance_fade_enabled:
				var l := n as Light3D
				_faded[l] = [l.distance_fade_enabled, l.distance_fade_begin, l.distance_fade_length]
				l.distance_fade_enabled = true
				l.distance_fade_begin = dist
				l.distance_fade_length = 20.0


func _apply_far_cull(on: bool) -> void:
	if on:
		var skip := []
		for p in far_cull_skip:
			var s := get_node_or_null(p)
			if s: skip.append(s)
		for w in _wing_nodes():
			if w in skip: continue
			_cull_walk(w, w, false)
	else:
		for g in _ranged:
			if is_instance_valid(g):
				g.visibility_range_end = 0.0; g.visibility_range_end_margin = 0.0
		_ranged.clear()


## in_prop: below an instanced scene other than the wing itself (a .gltf model or a prop .tscn).
func _cull_walk(n: Node, wing: Node, in_prop: bool) -> void:
	for c in n.get_children(true):
		var sc: Script = c.get_script()
		if sc != null and sc.resource_path.ends_with("fixture.gd"):
			continue    # lamps, beacons and their lights stay at any distance
		var prop := in_prop or (c != wing and c.scene_file_path != "")
		if prop and c is GeometryInstance3D and not (c is Label3D):
			var g := c as GeometryInstance3D
			if g.visibility_range_end == 0.0 and g.is_visible_in_tree() and _small(g) and not _emissive(g):
				g.visibility_range_end = cull_range
				g.visibility_range_end_margin = 10.0
				_ranged[g] = true
		_cull_walk(c, wing, prop)


func _small(g: GeometryInstance3D) -> bool:
	var b: AABB = g.global_transform * g.get_aabb()
	return b.size != Vector3.ZERO and maxf(b.size.x, maxf(b.size.y, b.size.z)) < cull_max_size


func _emissive(g: GeometryInstance3D) -> bool:
	var mats := [g.material_override]
	if g is MeshInstance3D:
		var mi := g as MeshInstance3D
		if mi.mesh:
			for i in mi.mesh.get_surface_count():
				mats.append(mi.get_surface_override_material(i))
				mats.append(mi.mesh.surface_get_material(i))
	for m in mats:
		if m is BaseMaterial3D and (m as BaseMaterial3D).emission_enabled: return true
		if m is ShaderMaterial: return true     # unknown shader: could glow, leave it
	return false


func _wing_nodes() -> Array:
	var out := []
	for p in wings:
		var w := get_node_or_null(p)
		if w: out.append(w)
	return out


func _all(n: Node) -> Array:
	var out := [n]
	for c in n.get_children(true): out.append_array(_all(c))
	return out


# ---------------------------------------------------------------------------------------------- regions
## Core boxes of each region, in world space, tested against the rendering camera (eye). A region changes
## only when the camera enters another region's core; between cores (the joins) the current one stays, so
## each gap is the hysteresis. A jump of more than JUMP m in one frame (spawn, harness views) picks the
## region whose core is nearest instead, so a harness view gets the same region whatever came before it.
##  S/U: L-1 stair shaft, eye y -3.6..-3.0 (below -3 the top landing slab hides the Commons door).
##  U/N: observatory helix drum, eye y -1.5..-0.5 (the tunnel is straight: L-1 is visible along all of it).
##  U/D: cavern airlock 1 (doors at x -87.3 / -89.9; both regions show the airlock and the cavern hall).
##  S/N: surface z -45..-40, not walkable (harness views only).
const REGION_CORES := {
	"S": [AABB(Vector3(-2000, -3.0, -40), Vector3(4000, 2000, 4000))],
	"U": [AABB(Vector3(-87.0, -30, -80), Vector3(127, 26.4, 85)), AABB(Vector3(-6, -8, -87), Vector3(12, 6.5, 8))],
	"N": [AABB(Vector3(-2000, -0.5, -2000), Vector3(4000, 2000, 1955))],
	"D": [AABB(Vector3(-2000, -1000, -1000), Vector3(1909.8, 992, 2000))],
}
const JUMP := 2.0
## Wings whose probes are never hidden: they lie within (or near) Place's START_PROBE_RADIUS of Spawn, so
## they are captured whole at load, and a hidden probe recaptures when shown again (measured: the L-1 shaft
## read brighter after a visit to the dome or cavern). Other wings' probes are hidden with their rooms, so
## they are never captured with the room missing.
const PROBES_KEPT := ["Commons", "Arrival", "L1"]
## What each region hides, per wing (node name): "all" = every top-level group; or an Array of group names
## ("Prefix*" matches a prefix); "all_except:" + comma-separated names; "west_of:<x>" = groups not wholly
## east of x. Unlisted wings and groups stay visible. L-1 is not hidden from N (20 draws from the dome) because
## hiding its probes there makes them recapture later, and the L-1 shaft then reads brighter.
const REGION_HIDE := {
	"S": {
		"Cavern": "west_of:-92",
		"Observatory": ["Furniture", "Kitchen", "Plant", "Rug", "TerraceChair*", "TableBook", "NookChair", "MazeFrame", "Stack*"],
		# Crossing: nothing. Its top-level groups (Rift, Spur*, Line, Dress, RailCar) are each either seen from the
		# base or one merged mesh; the short crossing's small groups (Ledges, Truss, ...) went with it on 2026-12-10.
		"FarRoom": ["Kitchenette", "Table", "Chair", "Shelf", "Radiators"],
	},
	"U": {
		"Arrival": "all", "Library": "all", "LibraryCentre": "all", "Tower": "all",
		"Crossing": "all", "FarRoom": "all",
		# the ice cave's fill suns light render layer 20, which L-1 and the observatory tunnel also use
		# (to keep the Weather sun out); outside the cave they flat-lit L-1's ceiling and floor pale blue
		"Cavern": ["IceGlow", "IceBounce"],
	},
	"N": {
		"Library": ["Shelves", "Furniture", "Galleries", "Joinery", "Carpet*", "Border*"],
		"LibraryCentre": ["Horseshoe", "LowRoom", "HallFurniture", "Island", "Sitting", "LowShelf*", "SleepingCorner",
			"Mezzanine", "Living", "Panelling", "Kitchen", "SouthShelf*", "NorthShelfWall"],
		"Tower": ["Stair", "UnderStair", "Extinguisher", "Switch*", "LandingSigns", "Thresholds", "DoorTrim", "Riser"],
		"Commons": "all_except:Room,Exterior,Roof,Window*,Door*,Reveal*,WeatherMast,BeaconMast,BeaconCorner*,Drift*,Coving,Beam*,Laundry,LaundryCeiling,LibraryPortal,Downlight*,DomeHall*,Pendant,PendantShade,PendantLight,FloorLamp,FloorLampLight,DeskLamp,DeskLampLight,SBLamp,SideboardLampLight,WallLamp,WallLampShade,CoffeeLamp,LaundryLight",
		"Arrival": ["Fit", "Lining", "Mat", "Wellies", "Extinguisher", "NoticeBoard", "BootSwitch", "HutFit", "HutSwitch"],
		"Cavern": "all",
	},
	"D": {
		"Arrival": "all", "Commons": "all", "Library": "all", "LibraryCentre": "all", "Tower": "all",
		"Observatory": "all", "Crossing": "all", "FarRoom": "all",
		"L1": "all_except:Stair*",
	},
}

var _cams: Array = []
var _plans := {}          # region -> Array[Node3D] to hide
var _plans_ready := false
var _region := ""
var _hidden := {}         # Node3D -> true (hidden by us)
var _last_cam := Vector3.INF


func _process(_dt: float) -> void:
	if not _plans_ready or not regions: return
	var p := _cam_pos()
	if p == Vector3.INF: return
	var jumped := _last_cam == Vector3.INF or p.distance_to(_last_cam) > JUMP
	_last_cam = p
	var r := _pick(p, jumped)
	if r != _region: _switch(r)


## The current camera of a 3D viewport: the player's, a harness shots camera or the perf SubViewport's.
func _cam_pos() -> Vector3:
	var cam: Camera3D = null
	for c in _cams:
		if is_instance_valid(c) and c.is_inside_tree() and c.current and not c.get_viewport().disable_3d:
			cam = c
			if c.get_viewport() != get_tree().root: break     # perf's SubViewport camera wins
	if cam == null:
		cam = get_viewport().get_camera_3d()
	return cam.global_position if cam else Vector3.INF


func _pick(p: Vector3, jumped: bool) -> String:
	if p == Vector3.INF: return _region
	for r in REGION_CORES:
		for b: AABB in REGION_CORES[r]:
			if b.has_point(p): return r
	if not jumped and _region != "": return _region
	var best := ""; var bd := INF
	for r in REGION_CORES:
		for b: AABB in REGION_CORES[r]:
			var q := p.clamp(b.position, b.end)
			if q.distance_to(p) < bd: bd = q.distance_to(p); best = r
	return best


func _switch(r: String) -> void:
	var want := {}
	if r != "":
		for n in _plans.get(r, []): want[n] = true
	for n in _hidden.keys():
		if not want.has(n):
			if is_instance_valid(n): n.visible = true
			_hidden.erase(n)
	for n in want:
		if not _hidden.has(n) and is_instance_valid(n) and n.visible:
			n.visible = false; _hidden[n] = true
	if OS.get_environment("WANDER_REGION_LOG") != "":
		print("station_manager: region %s -> %s (%d hidden)" % [_region, r, _hidden.size()])
	_region = r


func _build_plans() -> void:
	var by_name := {}
	for w in _wing_nodes(): by_name[String(w.name)] = w
	# WANDER_REGION_SKIP=Library,Cavern: leave those wings out of every region (bisecting a difference).
	for wn in OS.get_environment("WANDER_REGION_SKIP").split(",", false): by_name.erase(wn)
	for r in REGION_HIDE:
		var out: Array = []
		var spec: Dictionary = REGION_HIDE[r]
		for wn in spec:
			var w: Node = by_name.get(wn)
			if w == null:
				if OS.get_environment("WANDER_REGION_SKIP").contains(wn): continue
				push_warning("station_manager: region %s names unknown wing %s" % [r, wn]); continue
			var groups := _select(w, spec[wn])
			for g in groups: out.append_array(_targets(g, wn in PROBES_KEPT))
			if hide_probes and not groups.is_empty() and not wn in PROBES_KEPT:
				for pr in w.find_children("*", "ReflectionProbe", true, false): out.append(pr)
		_plans[r] = out
		print("station_manager: region %s hides %d nodes" % [r, out.size()])


func _select(w: Node, rule) -> Array:
	var out := []
	var tops := w.get_children().filter(func(c): return c is Node3D and c.is_inside_tree())
	if rule is Array:
		var hit := {}
		for c in tops:
			for pat: String in rule:
				if _match(String(c.name), pat): out.append(c); hit[pat] = true; break
		for pat: String in rule:
			if not hit.has(pat): push_warning("station_manager: %s has no group %s" % [w.name, pat])
		return out
	var s := String(rule)
	if s == "all": return tops
	if s.begins_with("all_except:"):
		var keep := Array(s.trim_prefix("all_except:").split(","))
		return tops.filter(func(c): return not keep.any(func(k): return _match(String(c.name), k)))
	if s.begins_with("west_of:"):
		var x := float(s.trim_prefix("west_of:"))
		return tops.filter(func(c): return _box(c).position.x < x)
	push_warning("station_manager: bad region rule %s" % s)
	return out


func _match(n: String, pat: String) -> bool:
	return n.begins_with(pat.trim_suffix("*")) if pat.ends_with("*") else n == pat


## The group itself, plus any Node3D below it whose parent is not a Node3D (visibility doesn't pass
## through a plain Node). keep_probes: a subtree holding a ReflectionProbe is split around the probe.
func _targets(g: Node3D, keep_probes: bool) -> Array:
	if keep_probes and g.find_children("*", "ReflectionProbe", true, false).size() > 0:
		var out := []
		for c in g.get_children(true):
			if c is ReflectionProbe: continue
			if c is Node3D: out.append_array(_targets(c, true))
			else:
				for d in c.get_children(true): if d is Node3D: out.append_array(_targets(d, true))
		return out
	var out := [g]
	var stack := g.get_children(true)
	while not stack.is_empty():
		var c: Node = stack.pop_back()
		if c is Node3D and not (c.get_parent() is Node3D): out.append(c)
		stack.append_array(c.get_children(true))
	return out


## World AABB of a group's geometry; a group without geometry (lights only) is a point at its origin.
func _box(g: Node3D) -> AABB:
	var box := AABB(g.global_position, Vector3.ZERO)
	var has := false
	for n in [g] + g.find_children("*", "GeometryInstance3D", true, false):
		if n is GeometryInstance3D and n.is_inside_tree():
			var b: AABB = n.global_transform * (n as GeometryInstance3D).get_aabb()
			if b.size == Vector3.ZERO: continue
			box = b if not has else box.merge(b); has = true
	return box

