// Moss over a scanned model's own textures (logs, stumps, roots, boulders in prefabs/forest/).
// The model keeps its UV-mapped albedo / normal / ARM (ao, roughness, metal) or roughness map; moss
// (ambientCG Moss002, world triplanar, so it never stretches with a non-uniform scale) covers the
// faces that look up, with a ragged edge from a low-frequency read of the moss texture itself.
//  - moss_cover: world-normal y where moss is half on (0.3 = tops and upper flanks; -0.2 = nearly
//    everything but the underside). moss_soft widens the edge, moss_breakup makes it ragged.
//  - moss_floor: minimum cover everywhere (0..1), e.g. 0.25 for a damp green film on the sides.
//  - base_tint darkens the scan (wet wood reads darker than the dry scans), moss_tint the moss.
// Static props only (world-space projection swims on movers). Works inside NatureScatter MultiMeshes.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D base_albedo : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D base_arm : hint_default_white, filter_linear_mipmap_anisotropic;
// true: base_arm is glTF ARM (r ao, g roughness); false: a plain roughness map (r).
uniform bool arm_packed = true;
uniform vec3 base_tint : source_color = vec3(1.0);
uniform float base_rough_scale = 1.0;
uniform float base_normal_depth = 1.0;

uniform sampler2D moss_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 moss_tint : source_color = vec3(1.0);
uniform float moss_tile = 0.6;          // metres per moss texture tile
uniform float moss_cover = 0.3;
uniform float moss_soft = 0.2;
uniform float moss_breakup = 0.5;
uniform float moss_floor = 0.0;
uniform float moss_rough = 0.85;
// Extra moss low down (height above the prefab origin, m): full moss_base_amount at the origin fading
// out by moss_base_height. Snags and stumps go green from the ground up.
uniform float moss_base_height = 0.0;
uniform float moss_base_amount = 0.0;

varying vec3 v_wpos;
varying vec3 v_wnor;
varying float v_h;

void vertex() {
	v_wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wnor = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_h = v_wpos.y - MODEL_MATRIX[3].y;
}

vec4 tri(sampler2D t, vec3 p, vec3 w) {
	return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z;
}

void fragment() {
	vec3 n = normalize(v_wnor);
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 p = v_wpos / moss_tile;

	// ragged edge: a coarse (x0.13) read of the moss albedo's luminance, centred on 0
	vec3 coarse = tri(moss_albedo, p * 0.13 + vec3(0.37, 0.0, 0.71), w).rgb;
	float nz = clamp(dot(coarse, vec3(0.3, 0.6, 0.1)) / 0.1 - 1.0, -1.0, 1.0);   // Moss002 mean luminance ~0.1 linear
	float m = smoothstep(moss_cover - moss_soft, moss_cover + moss_soft, n.y + nz * moss_breakup);
	m = max(m, moss_floor);
	if (moss_base_height > 0.0) {
		float lowm = moss_base_amount * (1.0 - smoothstep(0.0, moss_base_height, v_h + nz * 0.4 * moss_base_height));
		m = max(m, lowm);
	}

	vec3 base = texture(base_albedo, UV).rgb * base_tint;
	vec4 arm = texture(base_arm, UV);
	float b_ao = arm_packed ? arm.r : 1.0;
	float b_rough = (arm_packed ? arm.g : arm.r) * base_rough_scale;
	vec3 moss = tri(moss_albedo, p, w).rgb * moss_tint;
	float m_ao = tri(moss_ao, p, w).r;

	ALBEDO = mix(base, moss, m);
	ROUGHNESS = clamp(mix(b_rough, moss_rough, m), 0.0, 1.0);
	AO = mix(b_ao, m_ao, m);
	AO_LIGHT_AFFECT = 0.3;
	NORMAL_MAP = mix(texture(base_normal, UV).rgb, tri(moss_normal, p, w).rgb, m);
	NORMAL_MAP_DEPTH = mix(base_normal_depth, 1.0, m);
}
