class_name CloudShadows
extends Node3D
## Cloud shadows drifting across the land (docs/recipes/ambient-life.md). Godot's DirectionalLight3D
## ignores `light_projector` (only omni and spot lights take one), so this projects a soft cloud mask
## straight down with one Decal instead: a seamless mask repeated 3 x 3 in one texture, the decal 3 tiles
## wide, slid downwind every frame and stepped back one tile whenever the camera leaves its centre tile
## (the pattern repeats, so the step can't be seen; the decal's edges stay at least one tile away).
## A decal darkens albedo (mixes toward black by the mask), which on sunlit ground reads as the sun going
## in; it also falls on grass, rocks, the sea and FarLand.
## Wind: AmbientWind's direction; clouds travel at `cloud_speed` (they move faster than the ground wind).
## Cost: one decal, one 768^2 texture built once at start (about 60 ms); per pixel one decal sample.
## Leave out under overcast or night looks (no direct sun to interrupt).
## (Four abutting decals showed pale seams along their edges: the decal atlas's mipmaps bleed at the
## edge of each texture, so distant ground at a tile edge lost its shadow.)

## How dark a cloud's shadow is (share of albedo removed at the cloud's centre).
@export_range(0.0, 0.95) var strength := 0.6
## Share of the sky that casts a shadow (0.2 scattered fair-weather cumulus, 0.5 broken cloud).
@export_range(0.05, 0.9) var coverage := 0.35
## Typical cloud width, m.
@export var cloud_size := 140.0
## m/s; real cumulus shadows cross the ground at 5-15 m/s.
@export var cloud_speed := 7.0
## The mask repeats every `tile` m; shadows reach at least this far from the camera.
@export var tile := 1600.0
## Height of the projection box: everything between y - height/2 and y + height/2 is shadowed.
@export var height := 1200.0
## Softness of each cloud's edge (0 crisp .. 1 very soft).
@export_range(0.05, 1.0) var softness := 0.45
@export var seed := 3
## Used when the place has no AmbientWind: the way the clouds go (0 = toward -Z, clockwise from above).
@export var toward_deg := 40.0

const RES := 256

var _decal: Decal
var _offset := Vector2.ZERO


func _ready() -> void:
	_decal = Decal.new()
	_decal.name = "_Clouds"
	_decal.top_level = true
	_decal.size = Vector3(tile * 3.0, height, tile * 3.0)
	_decal.texture_albedo = _make_texture()
	_decal.modulate = Color(0, 0, 0, 1)   # white texture tinted black: the mask is in alpha
	_decal.albedo_mix = 1.0
	_decal.upper_fade = 0.02
	_decal.lower_fade = 0.02
	_decal.normal_fade = 0.0
	_decal.cull_mask = 0xFFFFF & ~(1 << 19)   # not on layer 20 (buried interiors), as Weather's sun
	add_child(_decal)
	_place()


func _make_texture() -> ImageTexture:
	var n := FastNoiseLite.new()
	n.seed = seed
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.fractal_type = FastNoiseLite.FRACTAL_FBM
	n.fractal_octaves = 4
	n.fractal_gain = 0.5
	# features per tile ~ tile / cloud_size; noise frequency is per pixel of the image
	n.frequency = clampf((tile / maxf(cloud_size, 10.0)) / float(RES) * 0.55, 0.002, 0.5)
	var img := n.get_seamless_image(RES, RES, false, false, 0.1, true)
	img.convert(Image.FORMAT_L8)
	var src := img.get_data()
	# alpha = smoothstep around the noise value that `coverage` of the image lies above (a percentile,
	# so coverage means what it says whatever the noise's spread)
	var hist := PackedInt32Array()
	hist.resize(256)
	for v in src: hist[v] += 1
	var above := 0
	var tb := 255
	while tb > 0 and above + hist[tb] <= int(coverage * RES * RES):
		above += hist[tb]
		tb -= 1
	var t := tb / 255.0
	var w := 0.02 + 0.2 * softness
	var lut := PackedByteArray()
	lut.resize(256)
	for v in 256:
		lut[v] = int(round(255.0 * smoothstep(t - w * 0.5, t + w * 0.5, v / 255.0) * strength))
	# one tile, then repeated 3 x 3 by whole rows
	var one := PackedByteArray()
	one.resize(RES * 4)
	var block := PackedByteArray()
	for y in RES:
		one.fill(255)
		for x in RES:
			one[x * 4 + 3] = lut[src[y * RES + x]]
		block.append_array(one + one + one)
	var out := block + block + block
	var R3 := RES * 3
	var rgba := Image.create_from_data(R3, R3, false, Image.FORMAT_RGBA8, out)
	return ImageTexture.create_from_image(rgba)


func _process(delta: float) -> void:
	var wind := AmbientWind.find(self)
	var d := Vector2(sin(deg_to_rad(toward_deg)), -cos(deg_to_rad(toward_deg)))
	var k := 1.0
	if wind:
		var w3 := wind.dir3()
		d = Vector2(w3.x, w3.z)
		k = clampf(wind.strength, 0.3, 2.0)
	_offset += d * cloud_speed * k * delta
	_offset = Vector2(fposmod(_offset.x, tile), fposmod(_offset.y, tile))
	_place()


## The pattern's tiles sit on a grid of `tile` shifted by the drift; centre the decal on the camera's tile.
func _place() -> void:
	var cam := AmbientWind.camera_of(self)
	var c := cam.global_position if cam else global_position
	var o := Vector2(global_position.x, global_position.z) + _offset
	var ix := floorf((c.x - o.x) / tile)
	var iz := floorf((c.z - o.y) / tile)
	_decal.global_position = Vector3(o.x + (ix + 0.5) * tile, global_position.y, o.y + (iz + 0.5) * tile)
