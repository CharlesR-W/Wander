class_name WindSway
extends Node3D
## Makes an ordinary plant model sway in the place's wind (docs/recipes/ambient-life.md). Add as a child
## of a plant prefab or instance (a Poly Haven shrub, fern, weeds; anything with StandardMaterial3D
## surfaces): at runtime it gives every mesh under its parent a ShaderMaterial copy using
## core/kit/ambient/foliage_wind.gdshader (albedo, alpha cut, normal map and roughness carried over),
## one copy per source material, shared across all WindSways in the scene. Sway grows with height above
## this node's position (put it at the root of the plant), reaching `sway` metres at `sway_height`.
## Leaves the model's files alone. ShaderMaterials are left as they are (give those the wind include).
## Cost: a shader compile once; the same draws as before.

## Metres of movement at `sway_height` in a full gust (strength 1). Shrub 0.12, fern 0.08, tall weeds 0.2.
@export var sway := 0.12
@export var sway_height := 1.5
## Only convert alpha-cut (leaf) surfaces; opaque ones (trunks, stems) stay rigid.
@export var only_cutout := false

const SHADER := preload("res://core/kit/ambient/foliage_wind.gdshader")
static var _cache := {}   # "source material id|sway|height|root" -> ShaderMaterial


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_convert.call_deferred()


func _convert() -> void:
	var host := get_parent()
	if host == null: return
	var wind := AmbientWind.find(self)
	for mi in host.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null or not m3.is_visible_in_tree(): continue
		var root_local := m3.global_transform.affine_inverse() * global_position
		for s in m3.mesh.get_surface_count():
			var src := m3.get_active_material(s)
			if not (src is StandardMaterial3D): continue
			var sm := src as StandardMaterial3D
			var cut := sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_HASH
			if only_cutout and not cut: continue
			var key := "%d|%.3f|%.3f|%s" % [sm.get_instance_id(), sway, sway_height, str(root_local.snappedf(0.01))]
			var wm: ShaderMaterial = _cache.get(key)
			if wm == null:
				wm = _make(sm, cut, root_local)
				_cache[key] = wm
			m3.set_surface_override_material(s, wm)
			if wind: wind.register(wm)


func _make(sm: StandardMaterial3D, cut: bool, root_local: Vector3) -> ShaderMaterial:
	var wm := ShaderMaterial.new()
	wm.shader = SHADER
	wm.set_shader_parameter("albedo_color", sm.albedo_color)
	if sm.albedo_texture: wm.set_shader_parameter("albedo_tex", sm.albedo_texture)
	wm.set_shader_parameter("use_alpha_cut", cut)
	wm.set_shader_parameter("alpha_cut", sm.alpha_scissor_threshold if sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR else 0.5)
	if sm.normal_enabled and sm.normal_texture:
		wm.set_shader_parameter("use_normal", true)
		wm.set_shader_parameter("normal_tex", sm.normal_texture)
		wm.set_shader_parameter("normal_strength", sm.normal_scale)
	wm.set_shader_parameter("roughness_v", sm.roughness)
	if sm.roughness_texture:
		wm.set_shader_parameter("rough_tex", sm.roughness_texture)
		var ch := [Vector4(1, 0, 0, 0), Vector4(0, 1, 0, 0), Vector4(0, 0, 1, 0), Vector4(0, 0, 0, 1), Vector4(0.33, 0.33, 0.34, 0)]
		wm.set_shader_parameter("rough_channel", ch[clampi(sm.roughness_texture_channel, 0, 4)])
	wm.set_shader_parameter("uv_scale", sm.uv1_scale)
	wm.set_shader_parameter("uv_offset", sm.uv1_offset)
	wm.set_shader_parameter("sway", sway)
	wm.set_shader_parameter("sway_height", sway_height)
	wm.set_shader_parameter("root", root_local)
	return wm
