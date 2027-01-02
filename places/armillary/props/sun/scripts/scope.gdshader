shader_type spatial;
render_mode cull_disabled;
// A round tube showing the charge round one loop, recorded from the loop simulation (em/prototype.html) at 10 frames a second.
// The trace is pushed out (violet) where charge is positive, in (red) where negative. `loop_index`: 0 Inner, 1 Middle, 2 Halo.
uniform sampler2D data : filter_linear, repeat_enable;
uniform float energy = 2.6;
instance uniform int loop_index = 0;
instance uniform float level : hint_range(0.0, 2.0) = 1.0;
float m(float a, float t) { return texture(data, vec2(a / TAU, t))[loop_index] * 2.0 - 1.0; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p), a = atan(p.y, p.x), t = TIME / 56.0;
	float v = m(a, t), R = 0.56 + 0.30 * v;
	float g = (m(a + 0.03, t) - m(a - 0.03, t)) * 0.30 / 0.06 / max(r, 0.05);
	float px = fwidth(r) * 0.8;
	float d = abs(r - R) / sqrt(1.0 + g * g);
	float w = max(0.011, px);
	float line = exp(-d * d / (w * w)) * 0.011 / w + 0.10 * exp(-d / 0.05);
	vec3 col = mix(vec3(1.0, 0.16, 0.08), vec3(0.50, 0.34, 1.0), smoothstep(-0.06, 0.06, v));
	float gr = max(exp(-pow(p.x / 0.006, 2.0)), exp(-pow(p.y / 0.006, 2.0))) + exp(-pow((r - 0.56) / 0.006, 2.0)) + 0.6 * exp(-pow((r - 0.86) / 0.006, 2.0));
	float inside = smoothstep(0.985, 0.93, r);
	ALBEDO = vec3(0.012, 0.017, 0.015);
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	EMISSION = (col * line * energy + vec3(0.30, 0.36, 0.28) * gr * 0.10 + vec3(0.010, 0.016, 0.013)) * inside * level;
}
