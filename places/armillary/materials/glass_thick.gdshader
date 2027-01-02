shader_type spatial;
render_mode cull_disabled, shadows_disabled, depth_draw_never;
// Thick, slightly green plate. Nearly clear face-on, greener and more reflective at a glancing angle.
// Put it on ONE quad or a thin slab per pane. Rain belongs in a second layer outside (or extend this).
uniform vec3 tint : source_color = vec3(0.30, 0.42, 0.36);
uniform float face_alpha : hint_range(0.0, 1.0) = 0.10;
uniform float edge_alpha : hint_range(0.0, 1.0) = 0.62;
uniform float rough = 0.05;
void fragment() {
	float f = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 3.0);
	ALBEDO = tint * mix(0.35, 0.16, f);
	ALPHA = mix(face_alpha, edge_alpha, f);
	ROUGHNESS = rough;
	SPECULAR = 0.9;
}
