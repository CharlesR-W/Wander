shader_type spatial;
// The glow in the wet air round a loop: a soft sleeve, brightest through its middle.
render_mode unshaded, blend_add, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
#include "res://places/armillary/parts/exterior/charge.gdshaderinc"
uniform float strength = 0.16;
void fragment() {
	float k = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec4 a = charge_lin(vec2(UV2.x, 0.12)) + charge_lin(vec2(UV2.x, 0.88)), b = charge_lin(vec2(UV2.x, 0.5));
	vec2 q = (a.rg + b.rg) / 3.0;
	float drift = 0.75 + 0.5 * sin(UV.x * 0.21 + TIME * 1.1) * sin(UV.x * 0.083 - TIME * 0.6);
	float d = length(VERTEX);
	ALBEDO = (RED * lit_at(q.r, calm_far(d)) + VIOLET * 1.1 * lit_at(q.g, calm_far(d))) * glow * strength * k * k * k * drift * smoothstep(6.0, 30.0, d);
}
