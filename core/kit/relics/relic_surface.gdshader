// Relic surface (docs/recipes/relics.md): a library PBR texture laid triplanar (world, or object space
// for moving parts) plus weathering, so one piece can read as kept, abandoned or ancient, and stand in
// moss, sand or snow. Built by core/kit/relics/relic_look.gd; you rarely set these by hand.
//   grime   darkening toward the ground (instance uniform `ground_y` = the relic's base, world y)
//   streaks stains running down the sides (water marks, rust, verdigris): `streak_color`
//   moss    on up-facing and low surfaces, in blotches
//   cover   a cap on up-facing surfaces (snow or sand): `cover_color`
//   drift   metres of drifted sand/snow banked against the base
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float tex_size = 2.0;            // metres per texture tile
uniform float metallic = 0.0;
uniform float rough_add = 0.0;
uniform float normal_depth = 1.0;
uniform bool local_space = false;        // texture follows the object (moving parts)

uniform float grime = 0.25;
uniform float grime_height = 2.5;
uniform vec4 streak_color : source_color = vec4(0.16, 0.13, 0.10, 1.0);
uniform float streaks = 0.3;
uniform float streak_metal = 0.0;        // streaks are matte where metal (rust, patina)
uniform vec4 moss_color : source_color = vec4(0.24, 0.26, 0.15, 1.0);
uniform float moss = 0.0;
uniform vec4 cover_color : source_color = vec4(0.92, 0.94, 0.98, 1.0);
uniform float cover = 0.0;
uniform float drift = 0.0;
uniform float noise_scale = 0.25;        // noise cycles per metre / 4

instance uniform float ground_y = 0.0;

varying vec3 tp_pos;
varying vec3 tp_w;
varying vec3 w_pos;
varying vec3 w_nrm;

void vertex() {
	TANGENT = vec3(0.0, 0.0, -1.0) * abs(NORMAL.x) + vec3(1.0, 0.0, 0.0) * abs(NORMAL.y) + vec3(1.0, 0.0, 0.0) * abs(NORMAL.z);
	TANGENT = normalize(TANGENT);
	BINORMAL = vec3(0.0, 1.0, 0.0) * abs(NORMAL.x) + vec3(0.0, 0.0, -1.0) * abs(NORMAL.y) + vec3(0.0, 1.0, 0.0) * abs(NORMAL.z);
	BINORMAL = normalize(BINORMAL);
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_nrm = normalize(mat3(MODEL_MATRIX) * NORMAL);
	vec3 p = local_space ? VERTEX : w_pos;
	vec3 n = local_space ? NORMAL : w_nrm;
	vec3 w = pow(abs(n), vec3(4.0));
	tp_w = w / dot(w, vec3(1.0));
	tp_pos = p / tex_size * vec3(1.0, -1.0, 1.0);
}

vec4 tri(sampler2D s, vec3 p, vec3 w) {
	return texture(s, p.xy) * w.z + texture(s, p.xz) * w.y + texture(s, p.zy * vec2(-1.0, 1.0)) * w.x;
}

void fragment() {
	vec3 alb = tri(albedo_tex, tp_pos, tp_w).rgb * tint.rgb;
	float rough = tri(rough_tex, tp_pos, tp_w).r;
	vec3 nm = tri(normal_tex, tp_pos, tp_w).rgb;
	float metal = metallic;

	// weathering masks (world space)
	float up = w_nrm.y;
	float h = w_pos.y - ground_y;
	vec2 side_uv = vec2(w_pos.x * 0.7 + w_pos.z * 0.7, w_pos.y) * noise_scale;
	vec2 top_uv = w_pos.xz * noise_scale;
	float aw = abs(up);
	vec4 nz = mix(texture(noise_tex, side_uv), texture(noise_tex, top_uv), aw);
	float fine = nz.r;
	float blot = nz.g;

	// grime toward the ground
	float gr = grime * (1.0 - smoothstep(0.0, grime_height, h)) * (0.6 + 0.6 * blot);
	alb *= 1.0 - clamp(gr, 0.0, 0.7);

	// streaks run down the sides (strongest just under top edges, fading downward in noise)
	float st = texture(noise_tex, vec2((w_pos.x + w_pos.z) * 0.9, w_pos.y * 0.04) * noise_scale * 4.0).b;
	float sthr = 1.0 - 0.45 * streaks;
	float smask = smoothstep(sthr, sthr + 0.16, st * 0.7 + blot * 0.45) * (1.0 - aw * 0.8) * step(0.001, streaks);
	alb = mix(alb, streak_color.rgb * (0.7 + 0.5 * fine), smask * 0.6);
	rough = mix(rough, 0.85, smask * streak_metal);
	metal = mix(metal, 0.0, smask * streak_metal);

	// moss: tops and low sides, blotchy
	float mtop = smoothstep(0.25, 0.8, up) + (1.0 - smoothstep(0.0, 1.8, h)) * 0.6;
	float mm = smoothstep(1.0 - moss, 1.0 - moss + 0.18, fine * 0.55 + blot * 0.6 * mtop) * step(0.001, moss) * clamp(mtop, 0.0, 1.0);
	alb = mix(alb, moss_color.rgb * (0.55 + 0.8 * fine) * (0.8 + 0.4 * nz.a), mm * 0.85);
	rough = mix(rough, 0.95, mm);
	metal = mix(metal, 0.0, mm);

	// cover cap on up-facing faces, and drift at the base
	float cap = smoothstep(0.45, 0.75, up + (fine - 0.5) * 0.35) * smoothstep(0.05, 0.25, cover + (blot - 0.5) * 0.3) * step(0.001, cover);
	// drift: a wavy bank, deepest in hollows of the noise, thinning to nothing in places; soft top edge
	float dn = texture(noise_tex, w_pos.xz * 0.35).r;
	float dh = drift * clamp(0.15 + 1.3 * dn * dn + 0.4 * (blot - 0.5), 0.0, 1.3);
	float dr = (1.0 - smoothstep(dh - 0.18, dh + 0.04, h)) * step(0.001, drift) * smoothstep(-0.6, -0.1, up);
	float cv = clamp(max(cap, dr), 0.0, 1.0);
	alb = mix(alb, cover_color.rgb * (0.9 + 0.15 * fine), cv);
	rough = mix(rough, 0.9, cv);
	metal = mix(metal, 0.0, cv);
	nm = mix(nm, vec3(0.5, 0.5, 1.0), cv * 0.8);

	ALBEDO = alb;
	ROUGHNESS = clamp(rough + rough_add, 0.05, 1.0);
	METALLIC = metal;
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = normal_depth;
}
