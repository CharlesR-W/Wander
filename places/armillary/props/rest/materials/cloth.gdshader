shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Woven cloth with UVs in metres (centred on the sheet): a printed/woven pattern laid at real size, a fine
// weave tiled over it, and a pale nap at grazing angles for wool.
uniform sampler2D pattern : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 pattern_size = vec2(1.0);       // metres covered by one copy of the pattern
uniform sampler2D weave : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D weave_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float weave_tile = 0.3;
uniform float weave_depth = 0.8;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 back_tint : source_color = vec3(1.0);
uniform float nap = 0.25;
uniform float rough = 0.95;
void fragment() {
	vec3 p = texture(pattern, UV / pattern_size + 0.5).rgb * (FRONT_FACING ? tint : back_tint);
	float w = texture(weave, UV / weave_tile).g;
	float f = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	ALBEDO = p * mix(1.0, w * 1.25, 0.75) * (1.0 + nap * 1.6 * f) + nap * 0.03 * f;
	ROUGHNESS = rough;
	SPECULAR = 0.2;
	NORMAL_MAP = texture(weave_normal, UV / weave_tile).rgb;
	NORMAL_MAP_DEPTH = weave_depth;
}
