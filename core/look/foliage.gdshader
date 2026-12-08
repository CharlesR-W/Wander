// Alpha-scissor foliage cards for core/kit/terrain.gd (grass) and core/kit/treeline.gd (distant
// trees): one MultiMesh draw each. Lit as if facing up (soft, even, no dark backsides), swaying with
// height (UV.y = 0 at the top), shrunk to nothing between fade_near and fade_far (grass only), and
// tinted per instance (INSTANCE_CUSTOM.x picks an atlas column when `columns` > 1).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float alpha_cut = 0.5;
uniform int columns = 1;
uniform vec3 tint : source_color = vec3(1.0);
uniform float sway = 0.04;        // metres at the top
uniform float fade_near = 0.0;    // 0 = no distance fade
uniform float fade_far = 0.0;
uniform float fade_jitter = 0.0;  // 0..1: per-card random scale of the fade distances (thins out gradually)
uniform float translucency = 0.35;
uniform bool up_both_sides = false;   // terrain.gd turns it on for shape "map" (see fragment)

varying vec3 v_tint;

void vertex() {
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	if (fade_far > 0.0) {
		float d = distance(origin, (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
		if (fade_jitter > 0.0) {
			float r = 1.0 - fade_jitter * fract(sin(dot(origin.xz, vec2(12.9898, 78.233))) * 43758.5453);
			VERTEX *= 1.0 - smoothstep(fade_near * r, fade_far * r, d);
		} else {
			VERTEX *= 1.0 - smoothstep(fade_near, fade_far, d);
		}
	}
	float top = 1.0 - UV.y;
	VERTEX.x += sin(TIME * 1.3 + origin.x * 0.7 + origin.z * 0.4) * sway * top;
	VERTEX.z += sin(TIME * 1.1 + origin.z * 0.6) * sway * 0.6 * top;
	if (columns > 1) {
		UV.x = (UV.x + floor(INSTANCE_CUSTOM.x * float(columns) + 0.001)) / float(columns);
	}
	v_tint = COLOR.rgb * tint;
	NORMAL = (inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

void fragment() {
	vec4 t = texture(tex, UV);
	if (t.a < alpha_cut) discard;
	ALBEDO = t.rgb * v_tint;
	// cull_disabled flips the normal on back faces, which turns "facing up" into "facing down": those
	// cards took the ambient from below and went black under overcast and moonlight. Undo the flip.
	if (up_both_sides && !FRONT_FACING) NORMAL = -NORMAL;
	BACKLIGHT = vec3(translucency);
}
