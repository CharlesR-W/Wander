@tool
extends RelicStair
## adv-caldera: a RelicStair whose stone looks wet (darker, glossy), for the black stair the crater lake
## drains off (concept 1: wet steps catching the light). Place-local because the relics kit has no wet
## option; everything else is RelicStair (docs/recipes/relics.md). `wet` 0..1.
@export_range(0.0, 1.0) var wet := 1.0:
	set(v): wet = v; _wet_cache.clear(); _queue()

var _wet_cache := {}


func mat(stuff: String, moving := false, shade := 1.0) -> Material:
	var base := super(stuff, moving, shade)
	if wet <= 0.0 or not (base is ShaderMaterial):
		return base
	var key := "%s/%s/%.2f" % [stuff, moving, shade]
	if _wet_cache.has(key):
		return _wet_cache[key]
	var m := (base as ShaderMaterial).duplicate() as ShaderMaterial
	var t: Color = m.get_shader_parameter("tint")
	m.set_shader_parameter("tint", Color(t.r * (1.0 - 0.3 * wet), t.g * (1.0 - 0.3 * wet), t.b * (1.0 - 0.28 * wet), t.a))
	m.set_shader_parameter("rough_add", -0.55 * wet)
	_wet_cache[key] = m
	return m
