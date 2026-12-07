extends Node3D
## Library wing helper on the `Furniture` node: gives the instanced props below a draw distance by
## name prefix (their meshes are inside .tscn/.gltf instances, so it is set here, once, at load).
## Down a 144 m hall every chair, book and mug was drawn (~370 surfaces): far away they are a few
## pixels in the haze. Lamps that light the hall (Fixture nodes) are not touched. No fade (a fade
## draws the prop transparent while it crosses the margin); the haze hides the cut.
## Small clutter also stops casting shadows. Runtime only. No per-frame cost.

## prefix -> [draw distance m, casts shadows]; longest prefix wins. Unlisted children are left alone.
const RULES := {
	"Book": [14.0, false], "GalBook": [14.0, false], "Stack": [14.0, false], "GalStack": [14.0, false],
	"Mug": [12.0, false], "Box": [16.0, false], "Catalogue": [20.0, true],
	"Chair": [20.0, true], "Lamp": [22.0, true], "Board": [24.0, true], "Trolley": [24.0, true],
	"Table": [28.0, true], "Seat": [30.0, true], "SeatLamp": [30.0, true], "Ladder": [30.0, true],
}
@export var margin := 3.0

func _ready() -> void:
	_apply.call_deferred()

func _apply() -> void:
	for c in get_children():
		var best := ""
		for p in RULES:
			if String(c.name).begins_with(p) and p.length() > best.length():
				best = p
		# Fixture lights share a prefix (SeatLampLight): leave every Fixture alone
		var sc: Script = c.get_script()
		if best == "" or (sc != null and sc.resource_path.ends_with("fixture.gd")):
			continue
		var r: Array = RULES[best]
		_walk(c, float(r[0]), bool(r[1]))

func _walk(n: Node, dist: float, shadows: bool) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			var g := c as GeometryInstance3D
			g.visibility_range_end = dist
			g.visibility_range_end_margin = margin
			if not shadows:
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_walk(c, dist, shadows)
