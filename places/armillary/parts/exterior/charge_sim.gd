class_name ArmCharge
extends Node
## The charge on the three loops, simulated on the GPU 120 times a second (em/SPEC.md).
## `texture`: 512 round x 36 across (12 rows each: Inner, Middle, Halo), RGBA = negative, positive, current along, afterglow.
## Loop frames: rad(a) = e1 cos a + e2 sin a. Across runs along the axis on the two bands and INWARD on the Halo.

const NS := 512
const NW := 12
const DT := 1.0 / 120.0
const N1 := Vector3(0.3508, 0.9021, 0.2506)
const SHADER := preload("res://places/armillary/parts/exterior/charge.glsl")

@export var data: Resource = preload("res://places/armillary/parts/exterior/data/charge.tres")
@export_range(0.25, 1.5) var pace := 0.55         ## how fast the charge lives; 1 = waves at 30 m/s and the two colours swap rims about once a second
@export var wave_speed := 30.0                      ## m/s along a loop (stable up to about 60)
@export var cross_speed := 6.0                      ## m/s across it; the rims' glow is about cross_speed/5 wide
@export_range(0.0, 3.0) var rain := 0.7            ## charged drops per second per 100 m of loop
@export_range(0.0, 3.0) var field_drive := 1.0     ## how much the magnetised range below stirs it
@export var bolt := 16.0                            ## charge a strike puts down
@export var kick := 28.0                            ## current it drives round the loops

var texture := Texture2DRD.new()
var radii := [77.4, 115.4, 144.0]
var widths := [4.5, 5.0, 6.0]
var n: Array[Vector3] = []
var e1: Array[Vector3] = []
var turn := 0.0                     ## Halo's turn about -n2, radians; set by exterior.gd
var wanted_turn := 0.0              ## where the field asks it to point
var sectors := PackedFloat32Array() ## 3 x 32 x (mean -, mean +, peak -, peak +), a frame or two old
var t := 45.0
var x := 0.0
var z := 0.0

var _rd: RenderingDevice
var _sh: RID
var _pipe: RID
var _set: RID
var _tex: RID
var _buf := {}
var _carry := 0.0
var _blobs := []
var _kick := Vector3.ZERO
var _field: PackedFloat32Array
var _rng := RandomNumberGenerator.new()
var _e10 := Vector3.RIGHT
var _links := PackedInt32Array()
var _busy := false

static func axes() -> Array[Vector3]:
	var a := Vector3(0.35, 0.9, 0.25).normalized()
	var b := Vector3(1, 0, 0.25); b = (b - a * a.dot(b)).normalized()
	return [a, b, a.cross(b)]

func _enter_tree() -> void:
	var ax := axes()
	n = [ax[1], ax[2], ax[0]]
	var sq := func(h: Vector3, m: Vector3) -> Vector3: return (h - m * m.dot(h)).normalized()
	e1 = [sq.call(Vector3.UP, n[0]), sq.call(Vector3.UP, n[1]), sq.call(Vector3.RIGHT, n[2])]
	_e10 = e1[2]

func _ready() -> void:
	_rng.seed = 7
	_field = data.field.to_float32_array()
	x = data.sx; z = data.sz; turn = data.turn
	sectors.resize(384)
	var ax := axes()
	for l: Array in [[0, ax[0], 1], [0, -ax[0], 1], [1, ax[1], 2], [1, -ax[1], 2], [0, ax[2], -1], [0, -ax[2], -1]]:
		_links.append_array([l[0], cell(l[0], l[1]), l[2], cell(l[2], l[1]) if l[2] >= 0 else 0])
	_rd = RenderingServer.get_rendering_device()
	if _rd == null: push_warning("charge: no rendering device, loops stay dark"); set_process(false); return
	RenderingServer.call_on_render_thread(_gpu_init)

func cell(l: int, dir: Vector3) -> int:
	return posmod(roundi(atan2(dir.dot(n[l].cross(e1[l])), dir.dot(e1[l])) / TAU * NS), NS)

## Unit vector from the centre to cell i of loop l.
func radial(l: int, i: float) -> Vector3:
	var a := TAU * i / NS
	return e1[l] * cos(a) + n[l].cross(e1[l]) * sin(a)

func _gpu_init() -> void:
	_sh = _rd.shader_create_from_spirv(SHADER.get_spirv())
	_pipe = _rd.compute_pipeline_create(_sh)
	var st: PackedByteArray = data.state
	var zero := func(k: int) -> PackedByteArray: var b := PackedByteArray(); b.resize(k); return b
	var a := 3 * NS * NW * 4; var b := 3 * NS * (NW + 1) * 4
	var rows := PackedFloat32Array(); rows.resize(2 * 3 * NS * 4)
	var us := st.slice(a, 2 * a).to_float32_array()
	var mean := PackedFloat32Array(); mean.resize(12)
	for g in 3 * NS:
		var s := 0.0
		for j in NW: s += us[g * NW + j]
		rows[g * 4 + 3] = s; mean[(g / NS) * 4] += s / (NS * NW)
	var src := [st.slice(0, a), st.slice(a, 2 * a), st.slice(2 * a, 2 * a + b), zero.call(a), rows.to_byte_array(), mean.to_byte_array(), data.field, zero.call(2048 + 128), zero.call(3 * 32 * 16)]
	var us2: Array[RDUniform] = []
	for i in src.size():
		_buf[i] = _rd.storage_buffer_create(src[i].size(), src[i])
		var r := RDUniform.new(); r.uniform_type = RenderingDevice.UNIFORM_TYPE_STORAGE_BUFFER; r.binding = i; r.add_id(_buf[i]); us2.append(r)
	var f := RDTextureFormat.new()
	f.width = NS; f.height = 36; f.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT
	f.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT
	_tex = _rd.texture_create(f, RDTextureView.new(), [zero.call(NS * 36 * 8)])
	var ri := RDUniform.new(); ri.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE; ri.binding = 9; ri.add_id(_tex); us2.append(ri)
	_set = _rd.uniform_set_create(us2, _sh, 0)
	texture.texture_rd_rid = _tex

func _exit_tree() -> void:
	texture.texture_rd_rid = RID()
	if _rd: RenderingServer.call_on_render_thread(_gpu_free)

func _gpu_free() -> void:
	for r: RID in _buf.values() + [_tex, _sh]: if r.is_valid(): _rd.free_rid(r)
	_buf.clear()

func field_at(ch: int, px: float, pz: float) -> float:
	px /= 100.0; pz /= 100.0
	var i := floori(px); var j := floori(pz); var a := px - i; var b := pz - j
	var i0 := i & 127; var i1 := (i + 1) & 127; var j0 := (j & 127) * 128 + ch * 16384; var j1 := ((j + 1) & 127) * 128 + ch * 16384
	return lerpf(lerpf(_field[j0 + i0], _field[j0 + i1], a), lerpf(_field[j1 + i0], _field[j1 + i1], a), b)

func _process(delta: float) -> void:
	advance(minf(delta, 0.05) * pace)

## Move the charge on by `sec` seconds (any length; long jumps cost in proportion).
func advance(sec: float) -> void:
	if _rd == null: return
	_carry += sec
	var steps := int(_carry / DT)
	_carry -= steps * DT
	while steps > 0:
		var k := mini(steps, 6)
		steps -= k
		_batch(k)

func _batch(k: int) -> void:
	var h := k * DT
	t += h
	x = fposmod(x + 320.0 * h, 12800.0); z = fposmod(z + 320.0 * h * 800.0 / 12800.0, 12800.0)
	var ax := axes()
	var b := Vector3(field_at(0, x, z), field_at(1, x, z), field_at(2, x, z))
	var B := ax[0] + b
	wanted_turn = atan2(B.dot(ax[2]), B.dot(ax[0]))
	var rot := Basis(ax[1], -turn)
	n[2] = rot * ax[0]; e1[2] = rot * _e10
	_rain(h)
	var p := PackedFloat32Array()
	for l in 3:
		p.append_array([e1[l].x, e1[l].y, e1[l].z, radii[l], n[l].x, n[l].y, n[l].z, widths[l], 4.0 * B.dot(n[l]), _kick[l], 1.0 if l == 2 else 0.0, 0.0, 0, 0, 0, 0])
	p.append_array([B.x, B.y, B.z, 5.0, x, z, 12.0 * 80.0 * field_drive, _blobs.size(), wave_speed, cross_speed, 0.05, 0.4, 0.08, 0.02, 3.0, 3.0, 0.0, 0.5, 0.3, 1.0 - exp(-h * 2.5)])
	var bytes := p.to_byte_array()
	bytes.append_array(_links.to_byte_array())
	for q: Array in _blobs:
		bytes.append_array(PackedInt32Array([q[0], q[1], 0, 0]).to_byte_array())
		bytes.append_array(PackedFloat32Array([q[2], q[3], q[4], q[5]]).to_byte_array())
	_blobs.clear(); _kick = Vector3.ZERO
	RenderingServer.call_on_render_thread(_gpu_step.bind(bytes, k))

func _gpu_step(par: PackedByteArray, k: int) -> void:
	if _buf.is_empty(): return
	_rd.buffer_update(_buf[7], 0, par.size(), par)
	var cl := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(cl, _pipe)
	_rd.compute_list_bind_uniform_set(cl, _set, 0)
	var go := func(mode: int, groups: int, first: int) -> void:
		_rd.compute_list_set_push_constant(cl, PackedInt32Array([mode, first, 0, 0]).to_byte_array(), 16)
		_rd.compute_list_dispatch(cl, groups, 1, 1)
		_rd.compute_list_add_barrier(cl)
	go.call(0, 3 * NS, 0)
	for s in k:
		var f := 1 if s == 0 else 0
		go.call(1, 1, f); go.call(2, 3 * NS, f); go.call(3, 3 * NS, f); go.call(4, 3 * NS, f); go.call(5, 54, f)
	go.call(6, 3 * NS, 0); go.call(7, 96, 0)
	_rd.compute_list_end()
	if not _busy:
		_busy = _rd.buffer_get_data_async(_buf[8], _got) == OK

func _got(d: PackedByteArray) -> void:
	sectors = d.to_float32_array(); _busy = false

## For tests: q, u, v as they stand (stalls the GPU).
func read_state() -> PackedByteArray:
	return _rd.buffer_get_data(_buf[0]) + _rd.buffer_get_data(_buf[1]) + _rd.buffer_get_data(_buf[2])

# ---------------------------------------------------------------- what falls on it
func put(l: int, i: int, j: float, amount: float, sig_along: float, sig_across := 0.0) -> void:
	if _blobs.size() < 48: _blobs.append([l, posmod(i, NS), j, amount, sig_along, sig_across])

func _rain(h: float) -> void:
	var gust := maxf(0.15, 1.0 + 0.6 * sin(t * 0.23) + 0.4 * sin(t * 0.61 + 2.0))
	for l in 3:
		var p: float = rain * gust * h * radii[l] * TAU / 100.0
		while p > 0 and _rng.randf() < p:
			p -= 1.0
			var i := 0
			while true:
				i = _rng.randi() % NS
				if _rng.randf() <= 0.05 + maxf(0.0, radial(l, i).x): break
			put(l, i, _rng.randf() * NW, -(0.4 + 1.2 * _rng.randf()), 1.0 + 2.0 * _rng.randf(), 0.5)

## Lightning: in on the Halo at `i`, out at the foot of the Middle Loop at `j`, and a current round all three.
func strike(i: int, j: int, strength := 1.0) -> void:
	put(2, i, 0, -bolt * strength, 6.0); put(1, j, 0, bolt * strength, 6.0)
	_kick += Vector3(0.4, -0.6, 1.0) * kick * strength
