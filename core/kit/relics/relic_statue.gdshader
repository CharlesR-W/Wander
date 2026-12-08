// Relic statue (docs/recipes/relics.md): a scanned model (Poly Haven bust, statue...) scaled up 8-45x and
// turned to weathered stone. The model's own textures, sampled by UV, give the carved form (its normal map)
// and the cavities (its albedo/AO as a darkening mask); a world-triplanar rock texture adds the grain that
// a 1k scan lacks at that size; then the relic weathering: grime toward the ground, streaks, lichen and
// moss, and a cover cap. Use it as the model mesh's surface override (the rl_colossal_head / rl_toppled
// statue prefabs show how). Static pieces only (the rock grain is world-space).
//   own_color      0 = all `stone_color` (shaped by the model's cavities), 1 = the model's own albedo
//   cavity_mean    the model albedo's mean brightness (normalises the cavity mask); cavity 0..1 strength
//   detail_size    metres per rock-texture tile; detail = how much its grain shows; detail_normal = bumps
//   ground_drop    metres (world) from the mesh node's origin down to the ground it stands in
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D model_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D model_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D model_ao : hint_default_white, filter_linear_mipmap;   // optional (R channel)
uniform sampler2D detail_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_rough : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

uniform vec4 stone_color : source_color = vec4(0.62, 0.6, 0.55, 1.0);
uniform float own_color : hint_range(0.0, 1.0) = 0.3;
uniform float cavity_mean = 0.6;
uniform float cavity : hint_range(0.0, 1.0) = 0.6;
uniform float model_normal_depth = 1.0;
uniform float detail_size = 1.6;
uniform float detail : hint_range(0.0, 1.0) = 0.6;
uniform float detail_mean = 0.3;
uniform float detail_normal = 0.6;
uniform float roughness_add = 0.1;

uniform float ground_drop = 0.0;
uniform float grime = 0.4;
uniform float grime_height = 3.0;
uniform vec4 streak_color : source_color = vec4(0.13, 0.12, 0.1, 1.0);
uniform float streaks = 0.5;
uniform vec4 lichen_color : source_color = vec4(0.62, 0.64, 0.42, 1.0);
uniform float lichen = 0.35;
uniform vec4 moss_color : source_color = vec4(0.2, 0.26, 0.1, 1.0);
uniform float moss = 0.35;
uniform vec4 cover_color : source_color = vec4(0.92, 0.94, 0.98, 1.0);
uniform float cover = 0.0;
uniform float noise_scale = 0.08;

varying vec3 w_pos;
varying vec3 w_nrm;
varying float g_y;

void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w_nrm = normalize(mat3(MODEL_MATRIX) * NORMAL);
	g_y = NODE_POSITION_WORLD.y - ground_drop;
}

vec3 tri_w(vec3 n) {
	vec3 w = pow(abs(n), vec3(4.0));
	return w / dot(w, vec3(1.0));
}

void fragment() {
	// --- the model's own form
	vec3 own = texture(model_albedo, UV).rgb;
	float lum = dot(own, vec3(0.3, 0.59, 0.11)) * texture(model_ao, UV).r;
	float cav = mix(1.0, clamp(lum / cavity_mean, 0.35, 1.35), cavity);

	// --- rock grain, world triplanar
	vec3 tw = tri_w(w_nrm);
	vec3 p = w_pos / detail_size;
	vec2 uz = p.xy, uy = p.xz, ux = p.zy;
	vec3 da = texture(detail_albedo, uz).rgb * tw.z + texture(detail_albedo, uy).rgb * tw.y + texture(detail_albedo, ux).rgb * tw.x;
	float dl = dot(da, vec3(0.3, 0.59, 0.11));
	float dmod = mix(1.0, clamp(dl / detail_mean, 0.4, 1.6), detail);
	float rough = texture(detail_rough, uz).r * tw.z + texture(detail_rough, uy).r * tw.y + texture(detail_rough, ux).r * tw.x;

	vec3 base = stone_color.rgb * cav * dmod;
	vec3 alb = mix(base, own * dmod, own_color);

	// --- weathering masks (world)
	float up = w_nrm.y;
	float aw = abs(up);
	float h = w_pos.y - g_y;
	vec2 side_uv = vec2(w_pos.x * 0.7 + w_pos.z * 0.7, w_pos.y) * noise_scale;
	vec4 nz = mix(texture(noise_tex, side_uv), texture(noise_tex, w_pos.xz * noise_scale), aw);
	float fine = nz.r;
	float blot = nz.g;
	float hf = texture(noise_tex, w_pos.xz * noise_scale * 6.0 + w_pos.y * 0.3).r;

	alb *= 1.0 - clamp(grime * (1.0 - smoothstep(0.0, grime_height, h)) * (0.6 + 0.6 * blot), 0.0, 0.7);

	// streaks: long, running down the sides
	float st = texture(noise_tex, vec2((w_pos.x + w_pos.z) * 0.45, w_pos.y * 0.012) * noise_scale * 6.0).b;
	float sthr = 1.0 - 0.45 * streaks;
	float smask = smoothstep(sthr, sthr + 0.16, st * 0.7 + blot * 0.45) * (1.0 - aw * 0.7) * step(0.001, streaks);
	alb = mix(alb, streak_color.rgb * (0.7 + 0.5 * fine), smask * 0.55);

	// lichen: pale crusty blotches on up- and side-facing surfaces, higher frequency than moss
	float lm = smoothstep(1.0 - lichen, 1.0 - lichen + 0.08, hf * 0.6 + blot * 0.5) * step(0.001, lichen) * smoothstep(-0.3, 0.4, up);
	alb = mix(alb, lichen_color.rgb * (0.75 + 0.5 * fine), lm * 0.85);

	// moss: tops and the foot
	float mtop = smoothstep(0.3, 0.85, up) + (1.0 - smoothstep(0.0, 2.5, h)) * 0.7;
	float mm = smoothstep(1.0 - moss, 1.0 - moss + 0.18, fine * 0.55 + blot * 0.6 * mtop) * step(0.001, moss) * clamp(mtop, 0.0, 1.0);
	alb = mix(alb, moss_color.rgb * (0.65 + 0.7 * fine), mm);
	rough = mix(rough, 0.95, max(mm, lm));

	float cap = smoothstep(0.5, 0.8, up + (fine - 0.5) * 0.35) * smoothstep(0.05, 0.25, cover + (blot - 0.5) * 0.3) * step(0.001, cover);
	alb = mix(alb, cover_color.rgb * (0.9 + 0.15 * fine), cap);

	// --- normal: the model's map (UV tangent space) plus rock bumps (world triplanar, UDN-style)
	vec2 mn = texture(model_normal, UV).xy * 2.0 - 1.0;
	vec3 mnz = vec3(mn, sqrt(max(0.0, 1.0 - dot(mn, mn))));
	vec3 n = normalize(mix(NORMAL, TANGENT * mnz.x + BINORMAL * mnz.y + NORMAL * mnz.z, model_normal_depth));
	vec2 tz = texture(detail_normal_tex, uz).xy * 2.0 - 1.0;
	vec2 ty = texture(detail_normal_tex, uy).xy * 2.0 - 1.0;
	vec2 tx = texture(detail_normal_tex, ux).xy * 2.0 - 1.0;
	vec3 dw = vec3(tz.x, tz.y, 0.0) * tw.z + vec3(ty.x, 0.0, ty.y) * tw.y + vec3(0.0, tx.y, tx.x) * tw.x;
	n = normalize(n + mat3(VIEW_MATRIX) * dw * detail_normal * (1.0 - cap * 0.8) * (1.0 - mm * 0.5));

	ALBEDO = clamp(alb, 0.0, 1.0);
	ROUGHNESS = clamp(rough + roughness_add, 0.05, 1.0);
	METALLIC = 0.0;
	NORMAL = n;
}
