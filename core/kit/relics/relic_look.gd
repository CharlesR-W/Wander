@tool
class_name RelicLook
extends RefCounted
## Materials for the relics kit (docs/recipes/relics.md): one ShaderMaterial (relic_surface.gdshader)
## per (stuff, age, cover, amount, moving), cached, so every relic of the same look shares one material.
##   stuff: stone (grey dressed blocks), sandstone, brown (dark brown ashlar), basalt (black dressed stone), marble, rubble, bronze,
##          brass (polished bronze), iron, timber, concrete
##   age:   0 kept (clean, sharp), 1 abandoned (stained, a little moss / tarnish), 2 ancient (streaked,
##          mossy; bronze goes verdigris, iron goes to rust)
##   cover: none, moss, sand, snow, ash; `amount` 0..1 (drift depth up to ~1.2 m at 1)

const SHADER := preload("res://core/kit/relics/relic_surface.gdshader")
const NOISE := preload("res://assets/shared/prefabs/relics/textures/relic_noise.png")
const AGES := ["kept", "abandoned", "ancient"]
const COVERS := ["none", "moss", "sand", "snow", "ash"]

# stuff -> [library material, texture tile (m), tint, metallic, rough_add, family]
const STUFF := {
	"stone": ["large_sandstone_blocks", 3.0, Color(1.0, 1.0, 1.0), 0.0, 0.0, "stone"],
	"sandstone": ["sandstone_blocks_08", 3.0, Color(1.0, 0.9, 0.78), 0.0, 0.05, "stone"],
	"basalt": ["large_sandstone_blocks", 3.0, Color(0.34, 0.34, 0.37), 0.0, -0.05, "stone"],
	"brown": ["stone_block_wall", 2.1, Color(1.0, 0.96, 0.9), 0.0, 0.0, "stone"],
	"marble": ["Marble012", 2.0, Color(0.92, 0.9, 0.86), 0.0, 0.1, "stone"],
	"rubble": ["old_stone_wall", 2.0, Color(1, 1, 1), 0.0, 0.0, "stone"],
	"bronze": ["Metal008", 1.5, Color(0.7, 0.6, 0.48), 0.75, 0.15, "metal"],
	"brass": ["Metal008", 1.5, Color(0.95, 0.85, 0.62), 0.9, 0.05, "metal"],
	"iron": ["rusty_metal_04", 2.0, Color(0.8, 0.78, 0.76), 0.4, 0.0, "iron"],
	"timber": ["rough_wood", 1.4, Color(0.85, 0.8, 0.74), 0.0, 0.05, "timber"],
	"concrete": ["Concrete046", 2.0, Color(1, 1, 1), 0.0, 0.0, "stone"],
}

static var _cache := {}
static var _glow := {}


static func lib(id: String) -> StandardMaterial3D:
	return load("res://assets/library/textures/%s/%s.tres" % [id, id]) as StandardMaterial3D


## `shade` darkens the albedo (e.g. 0.6 for stair risers, so a flight reads under flat overcast light).
static func material(stuff: String, age := 1, cover := 0, amount := 0.6, moving := false, shade := 1.0) -> Material:
	if not STUFF.has(stuff):
		stuff = "stone"
	var key := "%s/%d/%d/%.2f/%s/%.2f" % [stuff, age, cover, amount, moving, shade]
	if _cache.has(key):
		return _cache[key]
	var s: Array = STUFF[stuff]
	var src := lib(s[0])
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("albedo_tex", src.albedo_texture)
	m.set_shader_parameter("normal_tex", src.normal_texture)
	m.set_shader_parameter("rough_tex", src.roughness_texture)
	m.set_shader_parameter("noise_tex", NOISE)
	m.set_shader_parameter("tex_size", s[1])
	m.set_shader_parameter("local_space", moving)
	var fam: String = s[5]
	var tint: Color = s[2]
	var metal: float = s[3]
	var rough: float = s[4]
	var grime: float = [0.08, 0.3, 0.45][age]
	var streaks: float = [0.06, 0.35, 0.6][age]
	var moss: float = [0.0, 0.18, 0.42][age]
	var streak := Color(0.12, 0.11, 0.09)
	var streak_metal := 0.0
	match fam:
		"metal":
			moss *= 0.25
			streak_metal = 1.0
			if age == 2:
				streak = Color(0.32, 0.55, 0.46)       # verdigris
				tint = tint * Color(0.75, 0.8, 0.78)
				metal *= 0.6
				rough += 0.15
				streaks = 0.7
			elif age == 1:
				streak = Color(0.17, 0.15, 0.11)
				tint = tint * 0.85
				rough += 0.1
			else:
				streaks = 0.0
		"iron":
			moss *= 0.2
			streak_metal = 1.0
			streak = Color(0.36, 0.16, 0.07)
			if age == 0:
				tint = Color(0.42, 0.42, 0.43)       # painted-dark, little rust
				streaks = 0.15
		"timber":
			streak = Color(0.1, 0.09, 0.08)
			tint = tint * [1.0, 0.85, 0.72][age]
	var cover_col := Color(0.93, 0.95, 1.0)
	var cap := 0.0
	var drift := 0.0
	match cover:
		1:
			moss = clamp(moss + 0.25 * amount + 0.05, 0.0, 0.7)
		2:
			cover_col = Color(0.78, 0.65, 0.47)
			cap = 0.35 * amount
			drift = 1.2 * amount
		3:
			cap = amount
			drift = 0.8 * amount
		4:
			cover_col = Color(0.16, 0.155, 0.16)
			cap = 0.5 * amount
			drift = 0.9 * amount
	m.set_shader_parameter("tint", tint * shade)
	m.set_shader_parameter("metallic", metal)
	m.set_shader_parameter("rough_add", rough)
	m.set_shader_parameter("grime", grime)
	m.set_shader_parameter("streaks", streaks)
	m.set_shader_parameter("streak_color", streak)
	m.set_shader_parameter("streak_metal", streak_metal)
	m.set_shader_parameter("moss", moss)
	m.set_shader_parameter("cover", cap)
	m.set_shader_parameter("cover_color", cover_col)
	m.set_shader_parameter("drift", drift)
	m.resource_name = key
	_cache[key] = m
	return m


## A flat emissive material (lantern glass, embers, a lit doorway). energy ~2-6 for a flame.
static func glow(col: Color, energy := 3.0) -> StandardMaterial3D:
	var key := "%s/%.2f" % [col.to_html(), energy]
	if _glow.has(key):
		return _glow[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = energy
	m.roughness = 0.4
	_glow[key] = m
	return m
