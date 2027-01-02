shader_type spatial;
render_mode diffuse_burley;
// Furniture wood, UVs in metres with the grain along U. COLOR.r below 1 = rubbed: polish gone pale on edges, silky where hands go.
uniform sampler2D albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bump : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rough_tex : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 scale = vec2(0.77);
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 pale : source_color = vec3(0.55, 0.40, 0.25);
uniform float keep = 0.0;       // paint: how much of the wood picture shows through
uniform float rough = 0.8;
uniform float depth = 0.35;
void fragment() {
	vec2 uv = UV * scale;
	vec3 c = texture(albedo, uv).rgb;
	float g = dot(c, vec3(0.5, 0.35, 0.15));
	float n = texture(albedo, uv * vec2(3.1, 2.3) + 0.21).g;
	float w = 1.0 - COLOR.r;
	float worn = smoothstep(0.25, 0.95, w * 1.1 + (n - 0.15) * 1.2 * step(0.01, w));
	vec3 base = mix(c * tint, tint * (0.9 + g * 0.5), keep);
	ALBEDO = mix(base, pale * (0.55 + g * 2.2), worn * 0.6);
	ROUGHNESS = texture(rough_tex, uv).g * mix(rough, rough * 0.8, worn);
	SPECULAR = 0.5;
	NORMAL_MAP = texture(bump, uv).rgb;
	NORMAL_MAP_DEPTH = depth;
}
