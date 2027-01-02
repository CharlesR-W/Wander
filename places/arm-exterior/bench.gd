extends Place
## Bench for the ship's exterior. Markers named Surge2* and Surge8* show the ship 2 s and 8 s after a strike; the
## Seq markers share one view and run on from a strike (half a second apart with --settle 15; CALM=1 leaves the strike out). Everything else is calm: no lightning.
## EXT="calm_brightness=2 aura=0.5" and STORM="haze=0.5" ./wander shots arm-exterior try settings unedited.
var _was := ""

func _ready() -> void:
	super()
	for kv in OS.get_environment("EXT").split(" ", false): $Exterior.set(kv.get_slice("=", 0), str_to_var(kv.get_slice("=", 1)))
	for kv in OS.get_environment("STORM").split(" ", false): $Storm.set(kv.get_slice("=", 0), str_to_var(kv.get_slice("=", 1)))

	# the Halo turns; keep the marker beside it over it
	$Markers/HaloNear.global_transform = $Exterior/Halo.global_transform * $Markers/HaloNear.global_transform
	if Harness.active: $Exterior.halo_turns = false

func _process(_d: float) -> void:
	if not Harness.active: return
	var cam := get_viewport().get_camera_3d()
	if cam == null or not cam.name.begins_with("_Harness"): return
	var now := ""; var best := 0.05
	for m: Node3D in get_tree().get_nodes_in_group("shot"):
		var e: float = cam.global_position.distance_to(m.global_position) + cam.global_basis.z.angle_to(m.global_basis.z)
		if e < best: best = e; now = m.name
	if now == _was: return
	_was = now
	var c: ArmCharge = $Exterior.charge
	if now == "Seq01" and OS.get_environment("CALM") == "": c.advance(12.0); $Exterior.strike(Vector3(90, 92, 0), 1.0)
	if now.begins_with("Surge"):                      # the harness settles 60 frames = 2 s before the picture
		c.advance(12.0)
		$Exterior.strike(Vector3(90, 92, 0), 1.0)
		if now.begins_with("Surge8"): c.advance(6.0 * c.pace)
