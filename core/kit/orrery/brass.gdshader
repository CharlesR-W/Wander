// Weathered brass / bronze for the Orrery kit (core/kit/orrery/orrery.gd, docs/recipes/orrery.md).
// Object-space triplanar (so moving rings and planets carry their texture with them), tinted brass
// over the grain of a dirty-copper scan (ambientCG Metal047B), with verdigris from a patina scan
// (Metal058C) laid in patches whose share is the `weathering` instance uniform (0 polished .. 1 green),
// more on upward faces and in drips below them. Optional engraving (graduations, zodiac signs) read
// through UV2: mode 1 = a 12-row atlas, UV2.x = fraction of the full circle, UV2.y = across the band;
// mode 2 = a plain texture on UV2. Optional emission through an emission mask on UV (the sun).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_lambert, specular_schlick_ggx;

uniform sampler2D grain_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain_rough : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;   // unused since 2026-12-07 (roughness from the grain)
uniform sampler2D grain_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D patina_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // unused since 2026-12-07
uniform sampler2D patina_mask : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // Metal058B: copper with green patches
uniform sampler2D engrave_tex : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D emit_mask : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;

uniform vec4 tint : source_color = vec4(0.80, 0.60, 0.30, 1.0);
uniform vec4 tarnish : source_color = vec4(0.36, 0.25, 0.13, 1.0);
uniform float metallic_amount : hint_range(0.0, 1.0) = 0.9;
uniform float roughness_base : hint_range(0.0, 1.0) = 0.42;
uniform float grain_scale = 0.45;         // texture repeats per metre
uniform float patina_scale = 0.22;
uniform float patina_bias = 0.0;           // per-material push (+ = greener)
uniform float normal_amount : hint_range(0.0, 2.0) = 0.6;
uniform int engrave_mode = 0;              // 0 none, 1 ring atlas (12 rows), 2 plain UV2
uniform float engrave_strength : hint_range(0.0, 1.0) = 0.8;
uniform float engrave_repeat = 1.0;        // mode 1: how many times the 360-degree atlas runs round
uniform vec4 emit_color : source_color = vec4(1.0, 0.62, 0.25, 1.0);
uniform float emit_base = 0.0;             // emission when `glow` = 0 (through emit_mask)
uniform float engrave_inlay : hint_range(0.0, 1.0) = 0.0;   // mode 2: lines bright (inlaid) instead of dark
uniform vec4 inlay_color : source_color = vec4(0.98, 0.8, 0.46, 1.0);
uniform float wet : hint_range(0.0, 1.0) = 0.5;   // glossy water film on upward faces
uniform float normal_far = 16.0;           // the grain normal map fades out by this distance (m)

instance uniform float weathering : hint_range(0.0, 1.0) = 0.5;
instance uniform float glow = 0.0;

varying vec3 o_pos;
varying vec3 o_nrm;

void vertex() {
	o_pos = VERTEX;
	o_nrm = NORMAL;
}

vec3 tri_w(vec3 n) {
	vec3 w = pow(abs(n), vec3(4.0));
	return w / (w.x + w.y + w.z);
}

// Triplanar, but one tap where a single projection dominates (flat decks, walls, most of a ring):
// about a third of the texture reads on most pixels. Gradients are taken outside the branch.
vec4 tri(sampler2D t, vec3 p, vec3 w) {
	vec3 dx = dFdx(p);
	vec3 dy = dFdy(p);
	if (w.y > 0.97) return textureGrad(t, p.xz, dx.xz, dy.xz);
	if (w.x > 0.97) return textureGrad(t, p.zy, dx.zy, dy.zy);
	if (w.z > 0.97) return textureGrad(t, p.xy, dx.xy, dy.xy);
	return textureGrad(t, p.zy, dx.zy, dy.zy) * w.x + textureGrad(t, p.xz, dx.xz, dy.xz) * w.y + textureGrad(t, p.xy, dx.xy, dy.xy) * w.z;
}

void fragment() {
	// Three texture families, not five (perf, adv-stacks 2026-12-07): roughness comes from the grain's
	// own luminance and the verdigris colour from the patina mask scan (Metal058B is copper with green
	// patches, so its green areas are verdigris), and the normal map is read only within `normal_far` m.
	vec3 w = tri_w(o_nrm);
	vec3 gp = o_pos * grain_scale;
	vec3 g = tri(grain_albedo, gp, w).rgb;
	float lum = dot(g, vec3(0.3, 0.55, 0.15));
	float r_tex = clamp(0.95 - lum * 1.1, 0.0, 1.0);
	vec3 pp = o_pos * patina_scale + vec3(0.37, 0.11, 0.73);
	vec3 pm = tri(patina_mask, pp, w).rgb;
	// patch map from the copper-with-patches scan: 0 bare copper .. 1 green patch
	float green = clamp((pm.g - pm.r) * 3.0 + 0.55, 0.0, 1.0);
	float up = clamp(o_nrm.y, -1.0, 1.0);
	float wth = clamp(weathering, 0.0, 1.0);
	float m = green * 0.8 + up * 0.12 - (1.0 - wth) * 1.15 + patina_bias;
	float verd = smoothstep(0.15, 0.75, m) * 0.85;
	// tarnish: brown oxidation over the grain where the scan is dark
	float tar = clamp((0.42 - lum) * 2.0 + wth * 0.4 - 0.2, 0.0, 1.0);
	vec3 brass = tint.rgb * mix(0.7, 1.2, smoothstep(0.08, 0.45, lum));
	brass = mix(brass, tarnish.rgb, tar * 0.55);
	float pl = dot(pm, vec3(0.3, 0.55, 0.15));
	// grime: metre-scale dark patches from the patina scan, so a long band is not one even colour
	float grime = (1.0 - smoothstep(0.16, 0.42, pl)) * wth;
	brass *= 1.0 - grime * 0.45;
	// verdigris: the scan's green, pulled toward a dusty blue-green (not pale cyan)
	vec3 vcol = mix(pm * vec3(0.55, 1.0, 0.85), vec3(pl), 0.3) * vec3(0.62, 0.8, 0.7);
	vec3 col = mix(brass, vcol, verd);
	float rough = mix(clamp(roughness_base + (r_tex - 0.5) * 0.5 + tar * 0.2 + grime * 0.25, 0.08, 1.0), 0.82, verd);
	// sea-wet: upward faces of bare metal hold a film of water and glint
	rough = mix(rough, 0.14, wet * smoothstep(0.35, 0.95, up) * (1.0 - verd));
	float metal = metallic_amount * (1.0 - verd) * (1.0 - tar * 0.35);
	if (engrave_mode == 1) {
		float u = fract(UV2.x * engrave_repeat) * 12.0;
		float row = floor(u);
		vec2 auv = vec2(fract(u), (row + clamp(UV2.y, 0.02, 0.98)) / 12.0);
		float e = textureGrad(engrave_tex, auv, dFdx(auv) * vec2(1.0, 1.0), dFdy(auv)).r * engrave_strength;
		col = mix(col, col * 0.18, e);
		rough = mix(rough, 0.9, e);
		metal *= 1.0 - e * 0.7;
	} else if (engrave_mode == 2) {
		float e = texture(engrave_tex, UV2).r * engrave_strength;
		if (engrave_inlay > 0.0) {
			// inlay: polished bright brass let into a darker patinated field
			col = mix(col, inlay_color.rgb, e * engrave_inlay);
			rough = mix(rough, 0.18, e * engrave_inlay);
			metal = mix(metal, 1.0, e * engrave_inlay);
		} else {
			col = mix(col, col * 0.18, e);
			rough = mix(rough, 0.9, e);
			metal *= 1.0 - e * 0.7;
		}
	}
	ALBEDO = col;
	ROUGHNESS = rough;
	METALLIC = metal;
	float nfade = 1.0 - smoothstep(normal_far * 0.6, normal_far, length(VERTEX));
	if (nfade > 0.0) {
		vec3 nt = tri(grain_normal, gp, w).rgb;
		NORMAL_MAP = mix(vec3(0.5, 0.5, 1.0), nt, normal_amount * nfade * (1.0 - verd * 0.5));
	}
	float em = emit_base + glow;
	if (em > 0.0) {
		float mask = texture(emit_mask, UV).r;
		EMISSION = emit_color.rgb * mask * em;
	}
}
