shader_type spatial;
// Comparator tube: channel 0 = the range below (green), 1 = the ghost range (violet-white). Rolls slowly as the ship flies.
uniform sampler2D relief : filter_linear_mipmap, repeat_enable;
instance uniform int channel = 0;
instance uniform float level : hint_range(0.0, 2.0) = 1.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	vec2 q = UV * 0.62 + vec2(0.02 + TIME * 0.0022, 0.05);
	float v = texture(relief, q)[channel];
	v = pow(v, 1.5) * (0.82 + 0.18 * sin(UV.y * 620.0));
	float sweep = fract(UV.x - TIME * 0.11);
	v *= 0.72 + 0.5 * pow(sweep, 5.0);
	float e = smoothstep(1.0, 0.80, pow(pow(abs(p.x), 4.0) + pow(abs(p.y), 4.0), 0.25));
	float cross_h = exp(-pow(p.x / 0.006, 2.0)) + exp(-pow(p.y / 0.006, 2.0));
	vec3 c = channel == 0 ? vec3(0.22, 1.0, 0.48) : vec3(0.60, 0.48, 1.0);
	ALBEDO = vec3(0.012);
	ROUGHNESS = 0.12;
	EMISSION = c * (v * 1.5 + cross_h * 0.15) * e * level;
}
