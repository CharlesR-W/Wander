class_name ArmillaryClouds
extends CompositorEffect
## Runs the cloud march (clouds_march.glsl, half size) and lays it over the picture (clouds_mix.glsl) after the
## solid things and the sky, before anything transparent. storm.gd adds it to the WorldEnvironment's compositor
## and fills `p` each frame.

var p := {}                 ## the storm's numbers now; replaced whole, never edited in place
var noise: RID              ## the cloud noise (RenderingServer texture)
var _rd: RenderingDevice
var _sh: Array[RID] = []
var _pipe: Array[RID] = []
var _ubo: RID
var _near: RID
var _wrap: RID


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_PRE_TRANSPARENT
	access_resolved_color = true; access_resolved_depth = true
	var spirv: Array[RDShaderSPIRV] = []
	for n: String in ["res://places/armillary/parts/storm/clouds_march.glsl", "res://places/armillary/parts/storm/clouds_mix.glsl"]: spirv.append((load(n) as RDShaderFile).get_spirv())
	RenderingServer.call_on_render_thread(_make.bind(spirv))


func _make(spirv: Array[RDShaderSPIRV]) -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null: return               # headless or the compatibility renderer: no cloud
	for s in spirv:
		_sh.append(_rd.shader_create_from_spirv(s)); _pipe.append(_rd.compute_pipeline_create(_sh[-1]))
	_ubo = _rd.uniform_buffer_create(84 * 4)
	_near = _rd.sampler_create(RDSamplerState.new())
	var w := RDSamplerState.new()
	w.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR; w.mag_filter = w.min_filter; w.mip_filter = w.min_filter
	w.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_REPEAT; w.repeat_v = w.repeat_u; w.repeat_w = w.repeat_u
	_wrap = _rd.sampler_create(w)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd:
		for r: RID in _sh + [_ubo, _near, _wrap]: if r.is_valid(): _rd.free_rid(r)   # a shader takes its pipeline along


func _u(type: int, at: int, ids: Array) -> RDUniform:
	var u := RDUniform.new(); u.uniform_type = type; u.binding = at
	for i: RID in ids: u.add_id(i)
	return u


func _render_callback(_type: int, data: RenderData) -> void:
	if _pipe.size() < 2 or p.is_empty(): return
	var b := data.get_render_scene_buffers() as RenderSceneBuffersRD
	var size := b.get_internal_size() if b else Vector2i.ZERO
	if size.x < 2 or size.y < 2 or size.x == size.y: return      # square: a reflection probe
	var half := (size + Vector2i.ONE) / 2
	var usage := RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	var air := b.create_texture("storm", "air", RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, half, 1, 1, true, false)
	var z := b.create_texture("storm", "z", RenderingDevice.DATA_FORMAT_R32_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, half, 1, 1, true, false)
	var depth := b.get_depth_layer(0)
	_rd.buffer_update(_ubo, 0, 84 * 4, _numbers(data.get_render_scene_data(), size, half).to_byte_array())
	var SAMP := RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE; var IMG := RenderingDevice.UNIFORM_TYPE_IMAGE
	var ub := _u(RenderingDevice.UNIFORM_TYPE_UNIFORM_BUFFER, 0, [_ubo])
	var sets := [
		[ub, _u(SAMP, 1, [_near, depth]), _u(SAMP, 2, [_wrap, RenderingServer.texture_get_rd_texture(noise)]), _u(IMG, 3, [air]), _u(IMG, 4, [z])],
		[ub, _u(SAMP, 1, [_near, depth]), _u(SAMP, 2, [_near, air]), _u(SAMP, 3, [_near, z]), _u(IMG, 4, [b.get_color_layer(0)])]]
	for i in 2:
		var s: Vector2i = half if i == 0 else size
		var l := _rd.compute_list_begin()
		_rd.compute_list_bind_compute_pipeline(l, _pipe[i])
		_rd.compute_list_bind_uniform_set(l, UniformSetCacheRD.get_cache(_sh[i], 0, sets[i]), 0)
		_rd.compute_list_dispatch(l, (s.x + 7) / 8, (s.y + 7) / 8, 1)
		_rd.compute_list_end()


func _numbers(sd: RenderSceneData, size: Vector2i, half: Vector2i) -> PackedFloat32Array:
	var t := sd.get_cam_transform(); var q := sd.get_cam_projection()   # already Vulkan-style, reversed z
	var o := PackedFloat32Array()
	for c: Vector3 in [t.basis.x, t.basis.y, t.basis.z]: o.append_array([c.x, c.y, c.z, 0.0])
	o.append_array([t.origin.x, t.origin.y, t.origin.z, 1.0,
		1.0 / q.x.x, 1.0 / absf(q.y.y), q.z.x, q.z.y,
		q.w.z, q.z.z, p["steps"], p["haze"], p["below"], p["around"], p["above"], 0.0])
	for k: String in ["off_field", "off_base", "off_fine", "off_wisp"]: var v: Vector3 = p[k]; o.append_array([v.x, v.y, v.z, 0.0])
	for v: Vector4 in p["flash_pos"]: o.append_array([v.x, v.y, v.z, v.w])
	o.append_array([0.72, 0.8, 1.0, 1.0])
	for k: String in ["moon_dir", "moon_col", "sky_low", "glow_col", "glow_dir"]: var v: Vector3 = p[k]; o.append_array([v.x, v.y, v.z, 0.0])
	o.append_array([size.x, size.y, half.x, half.y])
	return o
