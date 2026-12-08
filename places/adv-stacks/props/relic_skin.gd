@tool
extends GeometryInstance3D
## Gives a plain mesh or CSG shape the relics kit's look (RelicLook: brass, bronze, stone ... with age,
## streaks and cover), so a hand-placed sphere or block matches the kit's pieces (adv-stacks: the
## half-buried brass planet on the strand).
@export var stuff := "brass":
	set(v): stuff = v; _apply()
@export_enum("kept", "abandoned", "ancient") var age := 2:
	set(v): age = v; _apply()
@export_enum("none", "moss", "sand", "snow", "ash") var cover := 0:
	set(v): cover = v; _apply()
@export_range(0.0, 1.0) var cover_amount := 0.5:
	set(v): cover_amount = v; _apply()

func _ready() -> void:
	_apply()

func _apply() -> void:
	if not is_inside_tree(): return
	material_override = RelicLook.material(stuff, age, cover, cover_amount)
