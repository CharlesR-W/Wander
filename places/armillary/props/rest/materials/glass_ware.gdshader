shader_type spatial;
render_mode cull_back, depth_draw_opaque, specular_schlick_ggx;
// Clear blown glass: nearly nothing face-on, pale at the rim.
uniform vec3 tint : source_color = vec3(0.86, 0.92, 0.90);
uniform float face_alpha = 0.07;
uniform float rim_alpha = 0.78;
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	ALBEDO = tint * mix(0.15, 1.0, f);
	ALPHA = mix(face_alpha, rim_alpha, f);
	ROUGHNESS = 0.06;
	SPECULAR = 0.8;
}
