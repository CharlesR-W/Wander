// Wind for ordinary textured plants (Poly Haven shrubs, ferns, weeds: StandardMaterial3D with an albedo
// texture, often alpha-scissored). WindSway (core/kit/ambient/wind_sway.gd) builds one of these per source
// material at runtime, copying albedo, alpha cut, normal map and roughness. Sway grows with the square of
// height above the plant's root (sway_height m = weight 1), so leaves move and trunks stay put.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://core/kit/ambient/wind.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform vec4 albedo_color : source_color = vec4(1.0);
uniform bool use_alpha_cut = true;
uniform float alpha_cut = 0.5;
uniform sampler2D normal_tex : hint_roughness_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_normal = false;
uniform float normal_strength = 1.0;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 rough_channel = vec4(0.0, 1.0, 0.0, 0.0);   // glTF packs roughness in green
uniform float roughness_v = 1.0;
uniform vec3 uv_scale = vec3(1.0);
uniform vec3 uv_offset = vec3(0.0);
uniform float sway_height = 1.5;    // m above the root where weight reaches 1
uniform vec3 root = vec3(0.0);      // the plant's root in this mesh's local space (WindSway sets it)
uniform float translucency = 0.25;

varying float v_gust;

void vertex() {
	UV = UV * uv_scale.xy + uv_offset.xy;
	vec3 base = (MODEL_MATRIX * vec4(root, 1.0)).xyz;
	vec3 wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float k = clamp((wv.y - base.y) / sway_height, 0.0, 1.6);
	float g;
	// per-plant gust (from the root) plus a little per-vertex phase so leaves don't move as one sheet
	VERTEX += wind_offset(base + vec3(wv.x - base.x, 0.0, wv.z - base.z) * 0.15, k * k, MODEL_MATRIX, g);
	v_gust = g;
}

void fragment() {
	vec4 a = texture(albedo_tex, UV) * albedo_color;
	if (use_alpha_cut && a.a < alpha_cut) discard;
	ALBEDO = a.rgb * wind_sheen_factor(v_gust);
	ROUGHNESS = roughness_v * dot(texture(rough_tex, UV), rough_channel);
	if (use_normal) {
		NORMAL_MAP = texture(normal_tex, UV).rgb;
		NORMAL_MAP_DEPTH = normal_strength;
	}
	BACKLIGHT = vec3(translucency);
}
