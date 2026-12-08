shader_type spatial;
// Hanging lantern globe. Unlit (b = 0) it is dark, glossy glass that shows the sky's reflections;
// lit, it glows brightest where you look straight through it (a frosted globe round a flame) and
// fades toward the rim. Opaque: no sorting, no transparency cost.
render_mode cull_back;
#include "res://core/kit/forest/lantern_common.gdshaderinc"

varying float v_b;

void vertex() {
	float cord = lantern_cord(INSTANCE_CUSTOM, MODEL_MATRIX);
	mat3 r = lantern_rot(INSTANCE_CUSTOM, TIME);
	VERTEX = lantern_swing(VERTEX, cord, r);
	NORMAL = r * NORMAL;
	v_b = lantern_b(INSTANCE_CUSTOM) * lantern_flicker(INSTANCE_CUSTOM, TIME);
}

void fragment() {
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = mix(vec3(0.035, 0.045, 0.04), glow_color.rgb * 0.6, v_b);
	METALLIC = 0.0;
	ROUGHNESS = mix(0.05, 0.25, v_b);
	SPECULAR = 0.7;
	RIM = 0.4 * (1.0 - v_b);
	RIM_TINT = 0.6;
	EMISSION = glow_color.rgb * glow * v_b * (0.3 + 1.2 * nv * nv);
}
