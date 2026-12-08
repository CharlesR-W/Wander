// Sea/lake plane of core/kit/terrain.gd (render-only, opaque): dark water with two scrolling noise
// normal maps; reflections come from the sky radiance and depth fog does the horizon. No screen reads,
// no transparency, so it costs one cheap opaque pass.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 color : source_color = vec3(0.025, 0.045, 0.05);
uniform float roughness_v = 0.07;
uniform float specular_v = 0.5;
uniform sampler2D n1 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n2 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float size1 = 14.0;   // metres per tile
uniform float size2 = 5.0;
uniform vec2 flow1 = vec2(0.25, 0.1);   // metres per second
uniform vec2 flow2 = vec2(-0.12, 0.3);
uniform float strength = 0.35;

varying vec3 v_wp;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = v_wp.xz;
	vec2 a = texture(n1, (p + TIME * flow1) / size1).xy * 2.0 - 1.0;
	vec2 b = texture(n2, (p + TIME * flow2) / size2).xy * 2.0 - 1.0;
	// calmer with distance: less sparkle aliasing, a smooth sheen toward the horizon
	float k = strength / (1.0 + length(VERTEX) * 0.03);
	vec3 n = normalize(vec3((a.x + b.x) * k, 1.0, -(a.y + b.y) * k));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = color;
	ROUGHNESS = roughness_v;
	SPECULAR = specular_v;
}
