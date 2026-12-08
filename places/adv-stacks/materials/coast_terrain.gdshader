// adv-stacks copy of core/look/terrain.gdshader (2026-12-07): only the wet swash band is widened
// (`wet_band`, `wet_amount`), so the tidal flats read wet. Keep the name ending in terrain.gdshader
// (core/kit/terrain.gd checks it before passing its parameters).
// Ground of core/kit/terrain.gd: three CC0 layers mapped flat in world XZ (terrain slopes are gentle),
// blended by height and slope. 6 texture reads + 1 macro noise.
//  - layer A (grass, gravel, asphalt...) everywhere, layer B (sand) below `water_level + beach` with a
//    noisy edge (Terrain sets water_level; -1000 = no beach), layer C (rock) where the ground is steeper
//    than `rock_slope` (normal.y) or in macro-noise patches (`rock_patches`).
//  - macro tone breaks up tiling at distance; COLOR is Terrain's baked vertex tone.
//  - `wet` (rain presets): darker albedo, low roughness, and the sand below the water line always wet.
// A layer whose weight is exactly 0 is not read (identical result, fewer reads); see also `lod_dist`.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D a_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D a_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float a_size = 1.4;   // metres per tile
uniform float a_rough = 0.9;
uniform vec3 a_tint : source_color = vec3(1.0);
uniform sampler2D b_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D b_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float b_size = 4.0;
uniform float b_rough = 0.85;
uniform vec3 b_tint : source_color = vec3(1.0);
uniform sampler2D c_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D c_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float c_size = 3.0;
uniform float c_rough = 0.8;
uniform vec3 c_tint : source_color = vec3(1.0);
uniform sampler2D macro_noise : filter_linear_mipmap, repeat_enable;
uniform float macro_size = 90.0;
uniform float macro_strength = 0.18;
uniform float water_level = -1000.0;
uniform float beach = 0.9;
uniform float beach_noise = 0.35;
// Rock (layer C) where normal.y < rock_slope: 0.86 = slopes over ~30 degrees. For a green valley whose
// walls should stay meadow up to ~50 degrees use 0.6 (docs/fast-levels/LANDSCAPES.md).
uniform float rock_slope = 0.86;
uniform float rock_patches = 0.0;   // 0..1 share of flat ground covered by rock patches
uniform float normal_strength = 0.6;
uniform float tone = 1.0;
uniform float wet = 0.0;
// adv-stacks: the swash zone's height (m over water_level) and strength; core's terrain.gdshader has 0.25 and 0.8.
// Here the whole strand the tide has just left reads wet, mirroring the sky.
uniform float wet_band = 0.25;
uniform float wet_amount = 0.8;
uniform float wet_rough = 0.18;   // roughness of the wet ground (core: 0.18)
uniform float puddle_rough = 0.03;
// adv-stacks: ground under `puddle_level` m over water_level, where flat, is shaded as standing water
// (the landform's tide pools bottom out at 0.04 m: above the sea, so no wade walls). 0 = off.
uniform float puddle_level = 0.0;
uniform vec3 puddle_color : source_color = vec3(0.03, 0.045, 0.05);
// Painted areas (Terrain patches_b / patches_c): world rects (x0, z0, x1, z1) forced to layer B / C,
// with a noisy soft edge `patch_edge` m wide.
uniform vec4 patch_b[16];
uniform int patch_b_n = 0;
uniform vec4 patch_c[16];
uniform int patch_c_n = 0;
uniform float patch_edge = 1.2;
// Painted map (Terrain shape "map", tools/wander/landform.py paint.rgba8): R forces layer B (paths,
// worn ground, peat), G layer C (rock, scree), B tints layer A by heather_color, A is Terrain's
// ground-cover density (used here only by `cover_far`), over the world rect paint_rect (x0, z0, size_x, size_z).
uniform sampler2D paint_map : filter_linear, repeat_disable;
uniform bool use_paint = false;
uniform vec4 paint_rect = vec4(0.0);
// Cliffs: sample the rock layer (C) triplanar where it shows, so steep faces are not smeared.
// Costs up to 4 more texture reads where rock > 0 (projections that carry no weight are skipped).
uniform bool rock_triplanar = false;
// Far cliffs (triplanar only): c_far > 0 blends in layer C read again at c_size * c_far beyond 40-160 m
// (a 3 m rock tile repeated across a 60 m face 400 m off reads as a regular weave of vertical bands);
// c_strata > 0 darkens/lightens steep faces in horizontal bands (strata), about 6-20 m tall.
uniform float c_far = 0.0;
uniform float c_strata = 0.0;
// c_strata_color (alpha = strength, default off): bands also shift hue between this colour (light
// bands) and the rock's own (dark bands): cream-and-red sandstone.
uniform vec4 c_strata_color : source_color = vec4(1.0, 1.0, 1.0, 0.0);
// Rock that reads as rock from 50-300 m (triplanar only, steep faces): c_ledges > 0 cuts the face into
// noise-warped horizontal steps `c_ledge_size` m tall, a lit lip on top of each and a shadowed band
// under it (albedo and normal), plus vertical weathering streaks. 0.5-1 for gorge and valley walls.
uniform float c_ledges = 0.0;
uniform float c_ledge_size = 4.0;
// Moorland variety (all off by default):
//  - a_far > 0: layer A also read at a_size * a_far and blended in with distance (15-70 m), so its
//    tiling does not show across a long view;
//  - heather_macro > 0: large patches (macro noise at macro_size * heather_scale) of layer A tinted by
//    heather_color (heather-brown over green); the paint map's B channel adds tint where landform put it.
uniform float a_far = 0.0;
uniform vec3 heather_color : source_color = vec3(1.0);
uniform float heather_macro = 0.0;
uniform float heather_scale = 3.0;
// Layer B below the water line + beach (the shore) multiplied by this: B can be peat/path earth inland
// and paler shingle on the beach.
uniform vec3 shore_tint : source_color = vec3(1.0);
// Snow by height (off by default): from world y `snow_line` it thickens over `snow_fade` m (the line is
// warped by macro noise), lies where normal.y > snow_slope (steep rock stays bare, but its ledge lips
// hold snow with c_ledges) and gets snow_color / snow_rough.
uniform float snow_line = 100000.0;
uniform float snow_fade = 40.0;
uniform float snow_slope = 0.6;
uniform vec3 snow_color : source_color = vec3(0.9, 0.92, 0.96);
uniform float snow_rough = 0.55;
// Distance detail (Terrain sets these for shape "map"; 0 = off):
//  - lod_dist: normal maps fade out between lod_dist / 2 and lod_dist and are not read beyond it (at that
//    distance their mips are flat anyway); the far rock reads (c_far) replace the near ones.
//  - cover_far: beyond cover_fade (Terrain: where its grass cards have faded) the ground takes
//    cover_color in proportion to the paint map's cover density, so the far ground keeps the colour of
//    its ground cover instead of turning into a bare plane where the cards end.
uniform float lod_dist = 0.0;
uniform float cover_far = 0.0;
uniform vec3 cover_color : source_color = vec3(0.5);
uniform vec2 cover_fade = vec2(20.0, 40.0);

varying vec3 v_wp;
varying vec3 v_wn;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec2 nrm(sampler2D t, vec2 uv) {
	return texture(t, uv).xy * 2.0 - 1.0;
}

float rect_mask(vec4 r, vec2 p, float n) {
	vec2 d = max(max(r.xy - p, p - r.zw), vec2(0.0));
	return 1.0 - smoothstep(0.0, patch_edge, length(d) + (n - 0.5) * patch_edge);
}

void fragment() {
	vec2 p = v_wp.xz;
	float dist = length(v_wp - CAMERA_POSITION_WORLD);
	float macro = texture(macro_noise, p / macro_size).r;
	float macro2 = texture(macro_noise, p / (macro_size * 0.23) + vec2(0.37, 0.71)).r;
	// ---- layer weights first (cheap), then only the layers that show are read
	float sand = 1.0 - smoothstep(-beach_noise, beach_noise, v_wp.y - water_level - beach + (macro2 - 0.5) * beach_noise * 2.0);
	float shore = sand;
	float rock = 1.0 - smoothstep(rock_slope - 0.04, rock_slope + 0.04, v_wn.y);
	rock = max(rock, smoothstep(1.0 - rock_patches * 0.5, 1.02 - rock_patches * 0.5, macro2) * step(0.001, rock_patches));
	for (int i = 0; i < patch_b_n; i++) sand = max(sand, rect_mask(patch_b[i], p, macro2));
	for (int i = 0; i < patch_c_n; i++) rock = max(rock, rect_mask(patch_c[i], p, macro2));
	float heath = 0.0;
	if (heather_macro > 0.0) {
		float m3 = texture(macro_noise, p / (macro_size * heather_scale) + vec2(0.11, 0.53)).r;
		heath = smoothstep(0.4, 0.65, m3) * heather_macro;
	}
	vec4 pm = vec4(0.0);
	if (use_paint) {
		vec2 pu = (p - paint_rect.xy) / paint_rect.zw;
		pm = texture(paint_map, pu);
		heath = max(heath, pm.b);
		float edge = (macro2 - 0.5) * 0.5;
		sand = max(sand, smoothstep(0.35, 0.65, pm.r + edge));
		rock = max(rock, smoothstep(0.25, 0.6, pm.g + edge * 0.5));
	}
	// normal maps: full near, gone beyond lod_dist (lod_dist 0 = always full)
	float nd = lod_dist > 0.0 ? 1.0 - smoothstep(lod_dist * 0.5, lod_dist, dist) : 1.0;
	float wa = (1.0 - sand) * (1.0 - rock);   // layer A's share
	float wb = sand * (1.0 - rock);
	// ---- layer A
	vec3 ca = vec3(0.0);
	vec2 na = vec2(0.0);
	if (wa > 0.0) {
		ca = texture(a_albedo, p / a_size).rgb * a_tint;
		if (a_far > 0.0) {
			vec3 caf = texture(a_albedo, p / (a_size * a_far)).rgb * a_tint;
			ca = mix(ca, caf, smoothstep(15.0, 70.0, dist) * 0.6);
		}
		if (heather_macro > 0.0 || use_paint) ca *= mix(vec3(1.0), heather_color, heath);
		if (nd > 0.0) na = nrm(a_normal, p / a_size);
	}
	// ---- layer B
	vec3 cb = vec3(0.0);
	vec2 nb = vec2(0.0);
	if (wb > 0.0) {
		cb = texture(b_albedo, p / b_size).rgb * b_tint;
		cb *= mix(vec3(1.0), shore_tint, shore);
		if (nd > 0.0) nb = nrm(b_normal, p / b_size);
	}
	// ---- layer C
	vec3 cc = vec3(0.0);
	vec2 nc = vec2(0.0);
	vec3 tri_off = vec3(0.0);   // rock normal perturbation in world space (triplanar only)
	bool tri = rock_triplanar && rock > 0.001;
	float lip = 0.0;            // ledge lips (c_ledges): they hold snow
	if (rock > 0.0 && !tri) {
		cc = texture(c_albedo, p / c_size).rgb * c_tint;
		if (nd > 0.0) nc = nrm(c_normal, p / c_size);
	}
	if (tri) {
		// x, y and z projections blended by how the face points (a projection with no weight is not
		// read). Each projection's normal-map offset goes along its own world tangent axes.
		vec3 bw = pow(abs(v_wn), vec3(4.0));
		bw /= bw.x + bw.y + bw.z;
		bw = max(bw - 0.004, vec3(0.0));
		bw /= bw.x + bw.y + bw.z;
		vec2 py_ = p / c_size;
		vec2 px_ = v_wp.zy / c_size;
		vec2 pz_ = v_wp.xy / c_size;
		float fd = c_far > 0.0 ? smoothstep(40.0, 160.0, dist) : 0.0;
		float near_w = lod_dist > 0.0 ? 1.0 - fd : 1.0 - fd * 0.8;   // share of the near reads
		vec3 acc = vec3(0.0);
		if (near_w > 0.0) {
			if (bw.y > 0.0) acc += texture(c_albedo, py_).rgb * bw.y;
			if (bw.x > 0.0) acc += texture(c_albedo, px_).rgb * bw.x;
			if (bw.z > 0.0) acc += texture(c_albedo, pz_).rgb * bw.z;
		}
		if (fd > 0.0) {
			float k = 1.0 / c_far;
			vec3 ccf = vec3(0.0);
			if (bw.y > 0.0) ccf += texture(c_albedo, py_ * k).rgb * bw.y;
			if (bw.x > 0.0) ccf += texture(c_albedo, px_ * k).rgb * bw.x;
			if (bw.z > 0.0) ccf += texture(c_albedo, pz_ * k).rgb * bw.z;
			acc = acc * near_w + ccf * (1.0 - near_w);
		}
		cc = acc * c_tint;
		float steep = 1.0 - bw.y;
		if (c_strata > 0.0) {
			float sb = texture(macro_noise, vec2((v_wp.x + v_wp.z) / 700.0, v_wp.y / 45.0)).r;
			float sb2 = texture(macro_noise, vec2((v_wp.x - v_wp.z) / 300.0 + 0.5, v_wp.y / 13.0)).r;
			cc *= 1.0 + ((sb - 0.5) * 1.4 + (sb2 - 0.5) * 0.8) * c_strata * steep;
			cc = mix(cc, c_strata_color.rgb * (0.6 + 0.8 * dot(cc, vec3(0.333))), smoothstep(0.45, 0.6, sb * 0.6 + sb2 * 0.4) * c_strata_color.a * steep);
		}
		if (c_ledges > 0.0 && steep > 0.05) {
			// steps along y, warped by noise so they wander and pinch out; one noise read gives the warp
			// (low frequency along the face) and the streaks (stretched down the face)
			float h = v_wp.x * 0.7 + v_wp.z * 0.7;
			float wn = texture(macro_noise, vec2(h / (c_ledge_size * 18.0), v_wp.y / (c_ledge_size * 9.0)) + vec2(0.21, 0.67)).r;
			float st = texture(macro_noise, vec2(h / (c_ledge_size * 2.2), v_wp.y / (c_ledge_size * 40.0)) + vec2(0.63, 0.29)).r;
			float y = v_wp.y / c_ledge_size + (wn - 0.5) * 2.4 + (macro2 - 0.5) * 0.8;
			float f = fract(y);
			lip = smoothstep(0.0, 0.06, f) * (1.0 - smoothstep(0.1, 0.32, f));
			float under = smoothstep(0.7, 0.98, f);
			float k = c_ledges * steep;
			cc *= 1.0 + (lip * 0.3 - under * 0.42 + (st - 0.5) * 0.7) * k;
			tri_off.y += (lip * 1.1 - under * 0.7) * k;
			lip *= k;
		}
		if (nd > 0.0) {
			vec2 ny_ = bw.y > 0.0 ? nrm(c_normal, py_) : vec2(0.0);
			vec2 nx_ = bw.x > 0.0 ? nrm(c_normal, px_) : vec2(0.0);
			vec2 nz_ = bw.z > 0.0 ? nrm(c_normal, pz_) : vec2(0.0);
			tri_off += (vec3(ny_.x, 0.0, -ny_.y) * bw.y + vec3(0.0, -nx_.y, nx_.x) * bw.x + vec3(nz_.x, -nz_.y, 0.0) * bw.z) * nd;
		}
	}
	vec3 col = mix(mix(ca, cb, sand), cc, rock);
	float rough = mix(mix(a_rough, b_rough, sand), c_rough, rock);
	col *= 1.0 + (macro - 0.5) * 2.0 * macro_strength;
	col *= mix(vec3(1.0), COLOR.rgb, tone);
	// far ground cover: the cards' colour where the paint map has cover, once the cards have faded
	if (cover_far > 0.0 && use_paint) {
		float cf = smoothstep(cover_fade.x, cover_fade.y, dist) * pm.a * cover_far * (1.0 - rock);
		col = mix(col, cover_color * (0.7 + macro2 * 0.6), cf);
	}
	// snow by height
	float snow = 0.0;
	if (snow_line < 99999.0) {
		float hy = v_wp.y + ((macro - 0.5) * 1.2 + (macro2 - 0.5) * 0.6) * snow_fade;
		snow = smoothstep(snow_line, snow_line + snow_fade, hy);
		float lie = smoothstep(snow_slope - 0.08, snow_slope + 0.06, v_wn.y + (macro2 - 0.5) * 0.15);
		snow *= max(lie, min(lip * 2.5, 1.0));
		col = mix(col, snow_color * (0.94 + macro2 * 0.12), snow);
		rough = mix(rough, snow_rough, snow);
	}
	// wet: everything under rain, plus the swash zone just above the water line
	float w = max(wet, (1.0 - smoothstep(wet_band * 0.55, wet_band, v_wp.y - water_level + (macro2 - 0.5) * wet_band * 0.5)) * wet_amount);
	col *= 1.0 - 0.45 * w;
	rough = mix(rough, wet_rough, w);
	vec3 off;
	if (tri) {
		vec2 nab = mix(na, nb, sand);
		off = mix(vec3(nab.x, 0.0, -nab.y) * nd, tri_off, rock);
	} else {
		vec2 n2 = mix(mix(na, nb, sand), nc, rock) * nd;
		off = vec3(n2.x, 0.0, -n2.y);
	}
	off *= 1.0 - snow * 0.8;
	float pud = 0.0;
	if (puddle_level > 0.0) {
		pud = (1.0 - smoothstep(puddle_level - 0.035, puddle_level, v_wp.y - water_level)) * smoothstep(0.985, 0.997, v_wn.y);
		col = mix(col, puddle_color, pud);
		rough = mix(rough, puddle_rough, pud);
		off *= 1.0 - pud;
	}
	vec3 n = normalize(v_wn + off * normal_strength * (1.0 - 0.5 * w));
	ALBEDO = col;
	ROUGHNESS = rough;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
}
