extends Node3D
## adv-isles only: a stand-in "terrain" for the water kit's falls (WaterFall `terrain` = this node).
## The falls here pour off island lips into the cloud sea: there is no ground below to find, and the
## IsleSet (in the "snowfield" group) has no `size`/`cell` for WaterGround's grid. This answers with
## nothing below (so `drop` must be given) and an empty grid.
@export var size := 0.0
@export var cell := 1.0
@export var floor_y := -40.0


func height_at(_x: float, _z: float) -> float:
	return floor_y
