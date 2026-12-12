@tool
extends "res://assets/shared/props/readables/readable_base.gd"
## A printed or engraved station label (IBM Plex Sans Condensed): a screwed door plate, a small
## engraved label for a switch, valve or pipe, a shelf-edge card strip, or embossed label-maker tape.
## Its width follows the text unless `size` is set. No [E] prompt unless `text` is set.
## Origin = centre of the back, on the wall; +Z faces the room.

@export var label := "LABEL":
	set(v): label = v; _queue()
@export_enum("door_plate", "engraved", "shelf", "dymo") var kind := "engraved":
	set(v): kind = v; _queue()
@export_enum("white_on_black", "white_on_green", "white_on_red", "white_on_blue", "black_on_white", "black_on_yellow") var scheme := "white_on_black":
	set(v): scheme = v; _queue()
## Cap height-ish letter (em) size in metres; 0 = the kind's default.
@export var em := 0.0:
	set(v): em = v; _queue()
## Face size, metres. Zero = fit the text.
@export var size := Vector2.ZERO:
	set(v): size = v; _queue()
@export_range(-6.0, 6.0) var tilt := 0.0:
	set(v): tilt = v; _queue()

const SCHEMES := {
	"white_on_black": [Color(0.07, 0.07, 0.08), Color(0.92, 0.92, 0.9)],
	"white_on_green": [Color(0.05, 0.3, 0.17), Color(0.93, 0.94, 0.9)],
	"white_on_red": [Color(0.62, 0.08, 0.06), Color(0.95, 0.93, 0.9)],
	"white_on_blue": [Color(0.06, 0.2, 0.45), Color(0.93, 0.94, 0.95)],
	"black_on_white": [Color(0.92, 0.92, 0.9), Color(0.08, 0.08, 0.09)],
	"black_on_yellow": [Color(0.95, 0.78, 0.1), Color(0.08, 0.08, 0.07)],
}

func _build() -> void:
	var font := _font("sans")
	var e := em
	if e <= 0.0:
		var dd: Dictionary = {"door_plate": 0.03, "engraved": 0.011, "shelf": 0.012, "dymo": 0.009}
		e = dd[kind]
	var cols: Array = SCHEMES[scheme]
	var bg: Color = cols[0]; var fg: Color = cols[1]
	if kind == "dymo": bg = Color(0.04, 0.04, 0.05) if scheme == "white_on_black" else bg
	if kind == "shelf": bg = Color(0.94, 0.93, 0.89); fg = Color(0.08, 0.08, 0.09)
	var m := _measure(label, font, e, 0.0, 0.0)
	var padx := e * (0.9 if kind == "door_plate" else 0.55)
	var pady := e * (0.55 if kind == "door_plate" else 0.3)
	var sz := size if size != Vector2.ZERO else Vector2(m.x + padx * 2.0, m.y + pady * 2.0)
	if size != Vector2.ZERO:
		e = _fit(label, font, e, sz - Vector2(padx, pady) * 2.0, 0.0)
		m = _measure(label, font, e, 0.0, 0.0)
	var r := deg_to_rad(tilt)
	var depth: float = {"door_plate": 0.003, "engraved": 0.0016, "shelf": 0.001, "dymo": 0.0006}[kind]
	var face := _std(bg, 0.35 if kind != "shelf" else 0.8)
	var plate := _box(Vector3(sz.x, sz.y, depth), face, Vector3(0, 0, depth * 0.5))
	plate.rotation_degrees = Vector3(0, 0, tilt)
	if kind == "shelf":
		# clear plastic holder lip over the card
		var lip := StandardMaterial3D.new()
		lip.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		lip.albedo_color = Color(0.9, 0.95, 1.0, 0.12); lip.roughness = 0.1
		_box(Vector3(sz.x + 0.01, sz.y + 0.006, 0.0012), lip, Vector3(0, 0, depth + 0.0012))
	if kind == "door_plate":
		var screw := _std(Color(0.6, 0.6, 0.6), 0.35, 0.9)
		for sx in [-1.0, 1.0]:
			_sphere(0.003, screw, Vector3(sx * (sz.x * 0.5 - padx * 0.45), 0, depth))
	var l := _label(label, font, e, fg, Vector3(0, m.y * 0.5, 0).rotated(Vector3.BACK, r) + Vector3(0, 0, depth + 0.0005),
		0.0, HORIZONTAL_ALIGNMENT_CENTER, 0.0, tilt)
	l.modulate.a = 0.96
	_collider(Vector3(sz.x, sz.y, 0.008), Vector3(0, 0, 0.004))
