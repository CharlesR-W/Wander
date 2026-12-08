// Mossy bark for the forest kit's generated wood (GiantTree, TrunkBridge, FarTrunks; docs/recipes/deep-forest.md).
// Base: a UV-mapped bark set (the generators write U round the trunk and V along it, in metres / bark_tile,
// so grain runs along every limb). Moss (world triplanar, Moss002) covers faces that look up, climbs from the
// ground (`moss_base_height` m above the node's origin; GiantTree passes height through UV2.y instead so a
// MultiMesh of trunks works too), and a damp green film (`moss_floor`) tints the rest.
// Vertex COLOR (times a MultiMesh's instance colour): r = moss multiplier (1 normal, 0 none), g = overall
// brightness (1 normal; FarTrunks varies it per trunk), b = 1 - worn (0 = the trodden top of a log bridge:
// bare, darker, smoother wood). A mesh without vertex colours reads white = normal.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D bark_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_rough : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bark_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 bark_tint : source_color = vec3(0.8, 0.75, 0.7);
uniform float bark_normal_depth = 1.4;

uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 moss_tint : source_color = vec3(1.0);
uniform float moss_tile = 0.7;
// world-normal y at which moss is half on: 0.35 = tops of limbs, -0.1 = most of the trunk
uniform float moss_cover = 0.35;
uniform float moss_soft = 0.25;
uniform float moss_breakup = 0.6;
uniform float moss_floor = 0.12;
uniform float moss_rough = 0.9;
// moss climbing from the ground: full at height 0, gone by moss_base_height (m, from UV2.y)
uniform float moss_base_height = 3.0;
uniform float moss_base_amount = 0.85;
// streaks: moss running down the bark furrows (0..1)
uniform float moss_streaks = 0.5;
uniform vec3 worn_tint : source_color = vec3(0.7, 0.52, 0.36);
// a little light through the moss (it is never black in shade)
uniform float moss_wrap = 0.25;
// canopy shade: the bark darkens from `shade_from` to `shade_to` m up (UV2.y), so a trunk fades into the
// dark underside of the canopy instead of ending in a lit cut
uniform float shade_from = 9.0;
uniform float shade_to = 22.0;
uniform float shade_amount = 0.7;
// a worn top (log bridge) keeps this share of its moss in patches
uniform float worn_moss = 0.45;

varying vec3 v_wpos;
varying vec3 v_wnor;
varying float v_h;

void vertex() {
	v_wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wnor = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_h = UV2.y;
}

vec4 tri(sampler2D t, vec3 p, vec3 w) {
	return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z;
}

void fragment() {
	vec3 n = normalize(v_wnor);
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 p = v_wpos / moss_tile;
	vec3 coarse = tri(moss_albedo, p * 0.11 + vec3(0.37, 0.0, 0.71), w).rgb;
	float nz = clamp(dot(coarse, vec3(0.3, 0.6, 0.1)) / 0.1 - 1.0, -1.0, 1.0);

	vec3 bark = texture(bark_albedo, UV).rgb * bark_tint;
	float b_rough = texture(bark_rough, UV).r;
	float b_ao = texture(bark_ao, UV).r;
	// furrows: dark in the bark's AO; moss runs down them
	float furrow = 1.0 - b_ao;

	float m = smoothstep(moss_cover - moss_soft, moss_cover + moss_soft, n.y + nz * moss_breakup);
	float lowm = moss_base_amount * (1.0 - smoothstep(0.0, moss_base_height, v_h + nz * 0.5 * moss_base_height));
	m = max(m, lowm);
	m = max(m, clamp(moss_streaks * furrow * 2.5 * (0.5 + 0.5 * nz), 0.0, 1.0) * 0.8);
	m = max(m, moss_floor);
	m *= COLOR.r;
	float worn = 1.0 - COLOR.b;
	m *= 1.0 - worn * (1.0 - worn_moss * smoothstep(0.1, 0.6, nz));

	vec3 moss = tri(moss_albedo, p, w).rgb * moss_tint;
	vec3 base = mix(bark, bark * worn_tint, worn);
	float shade = 1.0 - shade_amount * smoothstep(shade_from, shade_to, v_h);
	ALBEDO = mix(base, moss, m) * shade * COLOR.g;
	ROUGHNESS = clamp(mix(mix(b_rough, 0.7, worn), moss_rough, m), 0.0, 1.0);
	AO = mix(b_ao, 1.0, m * 0.5);
	AO_LIGHT_AFFECT = 0.35;
	NORMAL_MAP = mix(texture(bark_normal, UV).rgb, tri(moss_normal, p, w).rgb, m);
	NORMAL_MAP_DEPTH = mix(bark_normal_depth, 1.0, m);
	BACKLIGHT = moss * m * moss_wrap * shade;
}
