// Glacial ice for the ice kit (IceCave, IceFormation, IceCrevasse). Opaque, world-triplanar (no UVs).
// Used by ice_white (cavern walls, formations), ice_blue_core, ice_floor (compacted snow) and
// ice_crevasse .tres. Reads as ice rather than white paper because of:
//  * Scallops: ice_scallops.png (tools/ice/make_scallop_texture.py) gives ablation dishes with sharp
//    ridges (normal + height) at `scallop_scale`; ridges and upward faces carry white frost, dish
//    bottoms are glassy and show the ice body.
//  * Body colour: what you see through the clear ice. Pale where thin, deep blue where thick: in
//    recesses (vertex COLOR.b = baked cavity, < 1), in cores (vertex COLOR.r < 1), and where the
//    view looks straight in. Banded layers (horizontal strata, warped) and internal fractures are
//    sampled *behind* the surface along the view ray, so they shift with parallax.
//  * Clear lenses: patches with no frost, dark and glassy, where fractures show most.
//  * Lighting (light()): wrapped diffuse whose wrapped part comes out blue (light scattered through
//    the ice), plus GGX specular, so floodlights leave blue terminators and wet glints.
//  * Fractures are not emissive: they are bright, smoother planes that catch light.
// textured = true uses albedo_tex/normal_tex instead of scallops (snow floor, crevasse).
// Depth fade (crevasse): vertex COLOR.g = 1 at the top .. 0 at the bottom.
// Two-sided (cull_disabled): displaced shells fold over; the depth prepass makes hidden faces cheap.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled;

group_uniforms surface;
uniform bool textured = false;                          // albedo_tex/normal_tex instead of scallops
uniform vec3 tint : source_color = vec3(0.95, 0.96, 0.975);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float tex_scale = 0.12;                         // repeats per metre (textured)
uniform float albedo_contrast : hint_range(0.0, 1.5) = 0.45;
uniform sampler2D scallop_tex : hint_default_white, filter_linear_mipmap, repeat_enable;  // RG normal, B height, A noise
uniform float scallop_scale = 0.12;                     // tiles per metre (one tile ~ 40 dishes)
uniform float normal_strength : hint_range(0.0, 2.0) = 0.25;
uniform float roughness : hint_range(0.0, 1.0) = 0.35;  // frost roughness; clear ice is smoother
uniform float clear_roughness : hint_range(0.0, 1.0) = 0.12;
uniform float specular : hint_range(0.0, 1.0) = 0.5;
uniform float triplanar_sharpness = 6.0;

group_uniforms frost;
uniform vec3 frost_color : source_color = vec3(0.93, 0.95, 0.97);
uniform float frost : hint_range(0.0, 1.0) = 0.65;      // overall frost cover
uniform float frost_up : hint_range(0.0, 1.0) = 0.45;   // extra on upward faces
uniform float frost_ridge : hint_range(0.0, 1.0) = 0.06; // extra on scallop ridges
uniform float lens_amount : hint_range(0.0, 1.0) = 0.14; // share of the surface that is clear lens

group_uniforms body;
uniform vec3 body_shallow : source_color = vec3(0.74, 0.84, 0.91);
uniform vec3 body_deep : source_color = vec3(0.07, 0.25, 0.52);
uniform vec3 lens_color : source_color = vec3(0.10, 0.24, 0.40);
uniform float thickness : hint_range(0.0, 1.0) = 0.35;  // base thickness everywhere
uniform float cavity_thickness : hint_range(0.0, 3.0) = 1.4; // from baked cavity (COLOR.b)
uniform float band_amount : hint_range(0.0, 1.0) = 0.35;
uniform float band_spacing = 0.9;                       // metres between strata
uniform float band_depth = 0.3;

group_uniforms lighting;
uniform float wrap : hint_range(0.0, 1.0) = 0.5;        // how far light wraps past the terminator
uniform vec3 scatter_color : source_color = vec3(0.25, 0.55, 1.0);  // colour of the wrapped light
uniform vec3 scatter : source_color = vec3(0.06, 0.12, 0.22);  // light leaking through from behind (BACKLIGHT)
uniform float cavity_ao : hint_range(0.0, 1.0) = 0.8;   // baked cavity darkens ambient (stands in for SSAO)

group_uniforms cracks;
uniform sampler2D crack_tex : filter_linear_mipmap, repeat_enable;  // R sparse cracks, G fine network, B blotch mask
uniform float crack_scale = 0.07;
uniform float crack_amount : hint_range(0.0, 1.0) = 0.25;
uniform float fine_amount : hint_range(0.0, 1.0) = 0.15;
uniform float crack_depth = 0.25;
uniform vec3 crack_color : source_color = vec3(0.78, 0.9, 1.0);
uniform float crack_glow : hint_range(0.0, 4.0) = 0.0;  // emission; 0 = fractures only catch light

group_uniforms core;
uniform float core_amount : hint_range(0.0, 1.0) = 0.0;
uniform float vertex_core : hint_range(0.0, 1.0) = 1.0;
uniform sampler2D core_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float core_scale = 0.3;
uniform float core_depth = 0.4;
uniform vec3 core_deep : source_color = vec3(0.01, 0.10, 0.36);
uniform vec3 core_light : source_color = vec3(0.30, 0.60, 0.95);
uniform float core_glow : hint_range(0.0, 4.0) = 0.12;

group_uniforms depth;
uniform float depth_fade : hint_range(0.0, 1.0) = 0.0;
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

#define TRI(t, p, w) (texture(t, (p).zy) * (w).x + texture(t, (p).xz) * (w).y + texture(t, (p).xy) * (w).z)

// whiteout blend of three tangent-space normals (xy in -1..1) onto world normal n
vec3 tri_normal(vec2 nx, vec2 ny, vec2 nz, vec3 n, vec3 w, float s) {
	vec3 tx = vec3(nx * s + n.zy, abs(n.x));
	vec3 ty = vec3(ny * s + n.xz, abs(n.y));
	vec3 tz = vec3(nz * s + n.xy, abs(n.z));
	tx.z *= sign(n.x); ty.z *= sign(n.y); tz.z *= sign(n.z);
	return normalize(tx.zyx * w.x + ty.xzy * w.y + tz.xyz * w.z);
}

void fragment() {
	vec3 n = normalize(wnrm);
	if (!FRONT_FACING) n = -n;
	vec3 w = tri_w(n);
	vec3 V = normalize(CAMERA_POSITION_WORLD - wpos);
	float ndv = max(dot(n, V), 0.25);
	float cavity = 1.0 - COLOR.b;                       // baked: 0 open .. 1 deep recess
	float v_clear = 0.0;                                // 1 = clear glassy ice (smoother)

	vec3 col;
	vec3 nw;
	float height = 0.5;
	float noise = 0.5;
	float tex_lum = 0.5;
	if (textured) {
		vec3 p = wpos * tex_scale;
		vec3 tex = TRI(albedo_tex, p, w).rgb;
		tex_lum = dot(tex, vec3(0.333));
		col = tint * mix(vec3(1.0), tex * 1.08, albedo_contrast);
		vec2 a = texture(normal_tex, p.zy).xy * 2.0 - 1.0;
		vec2 b = texture(normal_tex, p.xz).xy * 2.0 - 1.0;
		vec2 c = texture(normal_tex, p.xy).xy * 2.0 - 1.0;
		nw = tri_normal(a, b, c, n, w, normal_strength);
	} else {
		vec3 p = wpos * scallop_scale;
		vec4 sx = texture(scallop_tex, p.zy);
		vec4 sy = texture(scallop_tex, p.xz);
		vec4 sz = texture(scallop_tex, p.xy);
		vec4 s = sx * w.x + sy * w.y + sz * w.z;
		height = s.b; noise = s.a;
		nw = tri_normal(sx.xy * 2.0 - 1.0, sy.xy * 2.0 - 1.0, sz.xy * 2.0 - 1.0, n, w, normal_strength);
		col = tint;
	}

	// fractures and lenses, seen inside the ice (parallax)
	vec3 obj = NODE_POSITION_WORLD * vec3(1.37, 0.0, 1.73);
	vec3 pc = (wpos + obj - V * (crack_depth / ndv)) * crack_scale;
	vec4 ck = TRI(crack_tex, pc, w);
	float lens = smoothstep(1.0 - lens_amount, 1.0 - lens_amount + 0.3, ck.b) * float(!textured);
	float cmask = smoothstep(1.0 - crack_amount, 1.0 - crack_amount + 0.3, ck.b);
	float c_line = clamp(ck.r * cmask + ck.g * fine_amount * (0.4 + 0.6 * cmask), 0.0, 1.0);

	// body: thin = pale, thick = deep blue
	float core = clamp(max(core_amount, (1.0 - COLOR.r) * vertex_core), 0.0, 1.0);
	float thick = thickness + cavity * cavity_thickness + (1.0 - height) * 0.25 + (1.0 - ndv) * -0.2;
	if (band_amount > 0.0) {
		vec3 pb = wpos - V * (band_depth / ndv);
		float yb = pb.y / band_spacing + (noise - 0.5) * 2.5 + sin(pb.x * 0.21 + pb.z * 0.17) * 0.8;
		float band = smoothstep(0.55, 0.95, abs(fract(yb) * 2.0 - 1.0));        // thin dense layers
		float wide = 0.5 + 0.5 * sin(yb * 0.37 + 1.3);                            // slow variation
		thick += (wide - 0.5) * band_amount * 0.8 - band * band_amount * 0.6;
	}
	thick = clamp(thick, 0.0, 1.0);
	vec3 body = mix(body_shallow, body_deep, thick * thick * (3.0 - 2.0 * thick));

	if (!textured) {
		float up = smoothstep(0.15, 0.85, nw.y);
		float fr = frost + frost_up * up + frost_ridge * smoothstep(0.55, 0.95, height)
			+ (noise - 0.5) * 0.6 - cavity * 0.5;
		fr = clamp(fr, 0.0, 1.0) * (1.0 - lens) * (1.0 - core * 0.85);
		col = mix(body, frost_color * tint, fr);
		col = mix(col, lens_color, lens * 0.55);
		// fractures show where the ice is clear: bright silvery planes, not glow
		float vis = 1.0 - fr * 0.75;
		col = mix(col, crack_color, c_line * vis * 0.8);
		v_clear = clamp((1.0 - fr) * 0.7 + lens * 0.3 + c_line * vis * 0.5, 0.0, 1.0);
	} else {
		col = mix(col, col * mix(vec3(1.0), body_deep, 0.35), c_line * 0.6);
		col = mix(col, col * body, cavity * 0.6);
		v_clear = 0.0;
	}
	vec3 emit = crack_color * crack_glow * c_line;

	if (core > 0.001) {
		vec3 pi = (wpos - V * (core_depth / ndv)) * core_scale;
		float cells = dot(TRI(core_tex, pi, w).rgb, vec3(0.333));
		vec3 ccol = mix(core_deep, core_light, smoothstep(0.25, 0.9, cells));
		col = mix(col, ccol, core);
		emit = mix(emit, ccol * core_glow, core);
		v_clear = mix(v_clear, 1.0, core);
	}

	if (depth_fade > 0.0) {
		float t = mix(1.0, COLOR.g, depth_fade);
		col = mix(col * depth_mid, col, smoothstep(0.45, 0.95, t));
		col = mix(abyss, col, smoothstep(0.0, 0.5, t));
		emit *= t;
	}

	ALBEDO = col;
	ROUGHNESS = mix(roughness * mix(0.85, 1.15, tex_lum), clear_roughness, v_clear);
	SPECULAR = specular;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	EMISSION = emit;
	BACKLIGHT = scatter * (1.0 + core);
	AO = 1.0 - cavity * cavity_ao;
	AO_LIGHT_AFFECT = 0.25;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float lam = max(ndl, 0.0);
	float wr = max((ndl + wrap) / (1.0 + wrap), 0.0);
	vec3 lc = LIGHT_COLOR / PI * ATTENUATION;
	// the part of the wrapped light beyond plain Lambert has travelled through ice: blue
	DIFFUSE_LIGHT += lc * (lam + max(wr - lam, 0.0) * scatter_color * 1.6);
	DIFFUSE_LIGHT += lc * BACKLIGHT * max(-ndl, 0.0);
	// GGX specular
	vec3 H = normalize(LIGHT + VIEW);
	float nh = max(dot(NORMAL, H), 0.0);
	float r = max(ROUGHNESS, 0.04);
	float a2 = r * r * r * r;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	float D = a2 / (PI * d * d);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	float k = r * r * 0.5;
	float G = 0.25 / ((lam * (1.0 - k) + k) * (nv * (1.0 - k) + k));
	float f0 = 0.08 * specular;
	float F = f0 + (1.0 - f0) * pow(1.0 - max(dot(LIGHT, H), 0.0), 5.0);
	SPECULAR_LIGHT += lc * lam * D * G * F * SPECULAR_AMOUNT;
}
