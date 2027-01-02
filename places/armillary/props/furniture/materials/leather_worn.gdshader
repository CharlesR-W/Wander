shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Leather with UVs in metres. COLOR.r below 1 = worn: the dye rubbed back to tan, smoother, broken up by the grain.
uniform sampler2D grain : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bump : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 dye : source_color = vec3(0.1, 0.2, 0.15);
uniform vec3 hide : source_color = vec3(0.45, 0.33, 0.2);
uniform float tile = 0.3;
uniform float rough = 0.5;
uniform float depth = 0.5;
void fragment() {
	float g = texture(grain, UV / tile).g;
	float b = texture(grain, UV / (tile * 3.7) + 0.37).g;
	float w = 1.0 - COLOR.r;
	float worn = clamp(w * 1.15 + (g - 0.5) * 0.3 * smoothstep(0.02, 0.5, w), 0.0, 1.0);
	ALBEDO = mix(dye * (0.80 + 0.25 * g + 0.25 * b), hide * (0.85 + 0.22 * g), worn * 0.62);
	ROUGHNESS = mix(rough, rough * 0.78, worn) + (g - 0.5) * 0.12;
	SPECULAR = 0.45;
	NORMAL_MAP = texture(bump, UV / tile).rgb;
	NORMAL_MAP_DEPTH = depth;
}
