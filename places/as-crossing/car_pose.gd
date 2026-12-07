extends Node
## Dev place only. CROSS_P=0..1 in the environment parks the rail car at that fraction of its travel
## (doors shut, landing untouched) so `wander shots` can look out of it mid-span:
##   CROSS_P=0.5 ./wander shots as-crossing --only CrossShotCarWest,CrossShotCarFloor
@export var car: NodePath

func _ready() -> void:
	var v := OS.get_environment("CROSS_P")
	if v == "":
		return
	# No awaits: this node sits after the wing in the tree, so the car is ready, and the harness
	# reads marker transforms soon after load.
	var c := get_node_or_null(car)
	if c == null:
		return
	var p := clampf(float(v), 0.0, 1.0)
	c.set("progress", p)
	c.position = c.get("_origin") + c.get("travel") * p
	if p > 0.001 and p < 0.999:
		c.call("_set_gate", 0.0)
	elif p >= 0.999:
		c.call("_set_gate", 0.0)      # shut the A end, then open the B end as on arrival
		c.set("dock_b", true)
		c.call("_set_gate", 1.0)
