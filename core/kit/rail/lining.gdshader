// Tunnel lining (rail kit, docs/recipes/rail-ride.md): world-triplanar stone like the library materials,
// but lit only by lamps, not by the sky's directional light. Vista looks keep the sun unshadowed (their
// shadow_policy), so a StandardMaterial lining glowed in the low sun right through the hill.
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(0.42, 0.4, 0.38, 1.0);
uniform float scale = 0.42;
uniform float sharpness = 4.0;
// share of directional (sun/moon) light let onto the lining: 0 = none
uniform float sky_light : hint_range(0.0, 1.0) = 0.0;

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec4 tri(sampler2D t, vec3 p, vec3 w) {
	return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z;
}

void fragment() {
	vec3 w = pow(abs(wnrm), vec3(sharpness));
	w /= (w.x + w.y + w.z);
	vec3 p = wpos * scale * vec3(1.0, -1.0, 1.0);
	ALBEDO = tri(albedo_tex, p, w).rgb * tint.rgb;
	ROUGHNESS = tri(rough_tex, p, w).r;
	AO = tri(ao_tex, p, w).r;
	NORMAL_MAP = tri(normal_tex, p, w).rgb;
}

void light() {
	float k = LIGHT_IS_DIRECTIONAL ? sky_light : 1.0;
	DIFFUSE_LIGHT += k * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
}
