shader_type spatial;
// Hanging lantern body: brass cap, loop, wires, finial (vertex colour, alpha = metallic) and the
// dark cord (alpha 0), stretched to the instance's cord length. The brass nearest the globe warms
// as the lantern lights. See lantern_mesh.gd and lantern_common.gdshaderinc.
render_mode cull_back;
#include "res://core/kit/forest/lantern_common.gdshaderinc"

varying float v_b;
varying float v_warm;

void vertex() {
	float cord = lantern_cord(INSTANCE_CUSTOM, MODEL_MATRIX);
	vec3 v = VERTEX;
	if (v.y > 0.0005) v.y *= cord;
	if (COLOR.a < 0.5) {
		// the cord: thicken with distance so it stays a steady line about a pixel wide instead of
		// breaking into dashes (6 mm is sub-pixel past ~5 m)
		float d = length((MODELVIEW_MATRIX * vec4(v, 1.0)).xyz);
		v.xz *= max(1.0, 0.0007 * d / (0.006 * length(MODEL_MATRIX[0].xyz)));
	}
	v_warm = (1.0 - smoothstep(GLASS_R * 0.85, GLASS_R * 1.6, length(v - vec3(0.0, GLASS_Y, 0.0)))) * COLOR.a;
	mat3 r = lantern_rot(INSTANCE_CUSTOM, TIME);
	VERTEX = lantern_swing(v, cord, r);
	NORMAL = r * NORMAL;
	TANGENT = r * TANGENT;
	BINORMAL = r * BINORMAL;
	v_b = lantern_b(INSTANCE_CUSTOM) * lantern_flicker(INSTANCE_CUSTOM, TIME);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	METALLIC = COLOR.a;
	ROUGHNESS = mix(0.9, 0.36, COLOR.a);
	EMISSION = glow_color.rgb * glow * 0.06 * v_b * v_warm;
}
