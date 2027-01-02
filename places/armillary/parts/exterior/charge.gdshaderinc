// Reading and drawing the charge: 12 texels across per loop in an atlas of 512 x 36 (repeats round, clamped across).
uniform sampler2D charge_tex : filter_linear, repeat_enable, hint_default_black;
uniform int loop_row = 0;
uniform float calm_gain = 1.7;       // the faint, always-there part
uniform float glow = 1.0;            // everything
const vec3 RED = vec3(1.0, 0.10, 0.045);
const vec3 VIOLET = vec3(0.50, 0.30, 1.0);

vec4 charge_lin(vec2 a) {            // a.x round 0..1, a.y across 0..1
	return textureLod(charge_tex, vec2(a.x, (float(loop_row) * 12.0 + clamp(a.y * 12.0, 0.5, 11.5)) / 36.0), 0.0);
}
vec4 charge_smooth(vec2 a) {         // cubic B-spline, so cells of half a metre never show
	vec2 p = a * vec2(512.0, 12.0) - 0.5, i = floor(p), f = p - i;
	vec2 w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0, w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0, w3 = f * f * f / 6.0, w2 = 1.0 - w0 - w1 - w3;
	vec2 g0 = w0 + w1, g1 = w2 + w3, h0 = (i - 0.5 + w1 / g0) / vec2(512.0, 12.0), h1 = (i + 1.5 + w3 / g1) / vec2(512.0, 12.0);
	return (charge_lin(vec2(h0.x, h0.y)) * g0.x + charge_lin(vec2(h1.x, h0.y)) * g1.x) * g0.y + (charge_lin(vec2(h0.x, h1.y)) * g0.x + charge_lin(vec2(h1.x, h1.y)) * g1.x) * g1.y;
}
// Weak charge stays dark, so the black shows between patches; far off, the calm part fades and only surges carry.
float lit_at(float q, float calm) { return calm_gain * calm * 0.9 * q * q / (0.22 + q) + smoothstep(0.35, 3.5, q); }
float lit(float q) { return lit_at(q, 1.0); }
float calm_far(float d) { return mix(1.5, 1.0, smoothstep(3.0, 25.0, d)) * mix(1.0, 0.55, smoothstep(80.0, 400.0, d)); }
