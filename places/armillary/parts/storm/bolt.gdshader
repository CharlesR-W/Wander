// A lightning channel: ribbons that always face the eye and never get thinner than about two pixels.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float energy = 1.0;
uniform vec3 tint = vec3(0.78, 0.84, 1.0);
varying float across; varying float k;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, v = w - CAMERA_POSITION_WORLD;
	float dist = length(v);
	vec3 side = normalize(cross(normalize(NORMAL), v));
	float px = 2.0 * dist / (VIEWPORT_SIZE.y * abs(PROJECTION_MATRIX[1][1]));
	float wd = max(UV2.x, px * (0.45 + 0.75 * UV2.y));
	w += side * (UV.x - 0.5) * 2.0 * wd * 3.0;
	across = (UV.x - 0.5) * 2.0; k = UV2.y * exp(-dist / 14000.0);
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(w, 1.0));
	POSITION.z = PROJECTION_MATRIX[3][2] * (dist > 1000.0 ? 0.55 : 1.0);      // the same squeezed depth as the ground
}
void fragment() {
	float a = abs(across), core = smoothstep(0.34, 0.16, a), halo = pow(1.0 - a, 3.0);
	ALBEDO = tint * energy * k * (core * 9.0 + halo * 0.7);
}
