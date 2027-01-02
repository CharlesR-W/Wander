// The Sun's lit air as seen from outside: a warm veil just inside the lattice, so the globe reads as a lamp from
// the Deck and the far rooms. Only front faces draw, so it is not there from inside the hall; it fades out on approach.
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 tint : source_color = vec3(1.0, 0.72, 0.42);
uniform float strength = 0.3;
varying float near_fade;
void vertex() {
	near_fade = smoothstep(14.0, 24.0, distance(CAMERA_POSITION_WORLD, MODEL_MATRIX[3].xyz));
}
void fragment() {
	float k = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float below = smoothstep(-1.0, 0.25, UV.y * -2.0 + 1.0);
	ALBEDO = tint * strength * near_fade * (0.25 + 0.75 * k * k) * mix(0.55, 1.0, below);
}
