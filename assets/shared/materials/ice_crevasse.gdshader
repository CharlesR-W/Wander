// Frozen copy of the original ice shader, kept for the crevasse (IceCrevasse) whose look was approved.
// The cavern and formations use ice.gdshader.
// Glacial ice: milky, marble-like white with blue concentrated in cracks and cores. Opaque and cheap.
// World-triplanar (no UVs needed; flat-shaded facets work well). Used by ice_white / ice_blue_core /
// ice_floor / ice_crevasse .tres, and by the IceCave / IceFormation / IceCrevasse kit nodes.
// Two-sided (cull_disabled): displaced shells fold over in tight curves; the depth prepass makes
// hidden back faces nearly free.
//  * Cracks: a tileable crack map sampled at a point *behind* the surface along the view ray, so the
//    blue lines sit inside the ice and shift with parallax. A soft halo comes from a blurred mip.
//  * Cores: mesh vertex COLOR.r < 1 (or core_amount) turns the surface into deep blue ice with internal
//    cells (also parallax-offset) and a little emission, so it looks lit from within.
//  * Depth fade (crevasse): vertex COLOR.g = 1 at the top .. 0 at the bottom; fades through blue to abyss.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

group_uniforms surface;
uniform vec3 tint : source_color = vec3(0.95, 0.96, 0.975);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float tex_scale = 0.12;                         // repeats per metre
uniform float albedo_contrast : hint_range(0.0, 1.5) = 0.45;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.6;
uniform float roughness : hint_range(0.0, 1.0) = 0.35;
uniform float specular : hint_range(0.0, 1.0) = 0.5;
uniform float triplanar_sharpness = 6.0;
uniform vec3 scatter : source_color = vec3(0.10, 0.16, 0.24);  // light wrapping round to the unlit side (BACKLIGHT)

group_uniforms cracks;
uniform sampler2D crack_tex : filter_linear_mipmap, repeat_enable;  // R sparse cracks, G fine network, B blotch mask
uniform float crack_scale = 0.07;                       // crack map repeats per metre
uniform float crack_amount : hint_range(0.0, 1.0) = 0.25;  // share of the surface that has cracks
uniform float fine_amount : hint_range(0.0, 1.0) = 0.15;   // fine hairline network strength
uniform float crack_depth = 0.25;                       // metres inside the ice
uniform vec3 crack_color : source_color = vec3(0.05, 0.42, 1.0);
uniform float crack_glow : hint_range(0.0, 4.0) = 0.8;

group_uniforms core;
uniform float core_amount : hint_range(0.0, 1.0) = 0.0;  // 1 = whole surface is blue core
uniform float vertex_core : hint_range(0.0, 1.0) = 1.0;  // weight of mesh COLOR.r mask (0 in COLOR.r = core)
uniform sampler2D core_tex : source_color, filter_linear_mipmap, repeat_enable;  // internal cells (e.g. Ice004)
uniform float core_scale = 0.3;
uniform float core_depth = 0.4;
uniform vec3 core_deep : source_color = vec3(0.01, 0.12, 0.5);
uniform vec3 core_light : source_color = vec3(0.30, 0.62, 1.0);
uniform float core_glow : hint_range(0.0, 4.0) = 0.6;

group_uniforms depth;
uniform float depth_fade : hint_range(0.0, 1.0) = 0.0;   // uses COLOR.g
uniform vec3 depth_mid : source_color = vec3(0.45, 0.68, 0.95);
uniform vec3 abyss : source_color = vec3(0.0, 0.025, 0.07);

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 tri_w(vec3 n) {
	vec3 w = pow(abs(n), vec3(triplanar_sharpness));
	return w / (w.x + w.y + w.z);
}

// macros, not functions: Godot rejects one function taking samplers with different hints
#define TRI(t, p, w) (texture(t, (p).zy) * (w).x + texture(t, (p).xz) * (w).y + texture(t, (p).xy) * (w).z)
#define TRI_LOD(t, p, w, l) (textureLod(t, (p).zy, l) * (w).x + textureLod(t, (p).xz, l) * (w).y + textureLod(t, (p).xy, l) * (w).z)

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 w = tri_w(n);
	vec3 p = wpos * tex_scale;
	vec3 V = normalize(CAMERA_POSITION_WORLD - wpos);
	float ndv = max(dot(n, V), 0.3);

	// surface albedo
	vec3 tex = TRI(albedo_tex, p, w).rgb;
	vec3 col = tint * mix(vec3(1.0), tex * 1.08, albedo_contrast);

	// triplanar normal (whiteout blend)
	vec3 tx = (texture(normal_tex, p.zy).xyz * 2.0 - 1.0); tx.xy *= normal_strength;
	vec3 ty = (texture(normal_tex, p.xz).xyz * 2.0 - 1.0); ty.xy *= normal_strength;
	vec3 tz = (texture(normal_tex, p.xy).xyz * 2.0 - 1.0); tz.xy *= normal_strength;
	tx = vec3(tx.xy + n.zy, abs(tx.z) * n.x);
	ty = vec3(ty.xy + n.xz, abs(ty.z) * n.y);
	tz = vec3(tz.xy + n.xy, abs(tz.z) * n.z);
	vec3 nw = normalize(tx.zyx * w.x + ty.xzy * w.y + tz.xyz * w.z);

	// cracks, seen inside the ice
	// offset per object so cracks don't line up across neighbouring formations
	vec3 obj = NODE_POSITION_WORLD * vec3(1.37, 0.0, 1.73);
	vec3 pc = (wpos + obj - V * (crack_depth / ndv)) * crack_scale;
	vec3 pf = (wpos + obj - V * (crack_depth * 0.4 / ndv)) * crack_scale * 2.7;
	float mask = TRI(crack_tex, (wpos + obj) * crack_scale * 0.35, w).b;
	mask = smoothstep(1.0 - crack_amount, 1.0 - crack_amount + 0.25, mask);
	float crack = TRI(crack_tex, pc, w).r;
	float halo = TRI_LOD(crack_tex, (wpos + obj - V * (crack_depth * 2.0 / ndv)) * crack_scale, w, 4.0).r;
	float fine = TRI(crack_tex, pf, w).g * fine_amount;
	float c_line = clamp(crack * mask + fine * (0.3 + 0.7 * mask), 0.0, 1.0);
	float c_halo = clamp(halo * 4.0 * mask, 0.0, 1.0);
	col = mix(col, col * mix(vec3(1.0), crack_color, 0.75), c_halo);
	col = mix(col, crack_color, c_line * 0.85);
	vec3 emit = crack_color * crack_glow * (c_line + 0.25 * c_halo);

	// blue core
	float core = clamp(max(core_amount, (1.0 - COLOR.r) * vertex_core), 0.0, 1.0);
	if (core > 0.001) {
		vec3 pi = (wpos - V * (core_depth / ndv)) * core_scale;
		float cells = dot(TRI(core_tex, pi, w).rgb, vec3(0.333));
		vec3 ccol = mix(core_deep, core_light, smoothstep(0.25, 0.9, cells));
		ccol = mix(ccol, vec3(0.85, 0.93, 1.0), smoothstep(0.75, 1.0, dot(tex, vec3(0.333))) * 0.35);
		col = mix(col, ccol, core);
		emit = mix(emit, ccol * core_glow, core);
	}

	// depth fade (crevasse)
	if (depth_fade > 0.0) {
		float t = mix(1.0, COLOR.g, depth_fade);
		col = mix(col * depth_mid, col, smoothstep(0.45, 0.95, t));
		col = mix(abyss, col, smoothstep(0.0, 0.5, t));
		emit *= t;
	}

	ALBEDO = col;
	ROUGHNESS = roughness * mix(0.85, 1.15, tex.r);
	SPECULAR = specular;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	EMISSION = emit;
	BACKLIGHT = scatter * (1.0 - core * 0.5);
}
