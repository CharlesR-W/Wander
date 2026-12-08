shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A soft additive light beam along a CylinderMesh, narrow end (+Y) at the lamp. From the lighthouse
// landmark's beam (assets/shared/prefabs/landmarks/lm_lighthouse.tscn), with `strength` animated by
// the Beacon's Sequence.
uniform vec4 tint : source_color = vec4(1.0, 0.78, 0.5, 1.0);
uniform float strength = 0.0;
uniform float half_length = 30.0;
uniform float far_fade = 160.0;
varying float along;
void vertex() {
	along = clamp((half_length - VERTEX.y) / (2.0 * half_length), 0.0, 1.0);
}
void fragment() {
	float edge = pow(clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0), 2.0);
	float fade = pow(1.0 - along, 1.6);
	float d = length(VERTEX);
	float near = smoothstep(0.6, 4.0, d);
	float far = exp(-d / far_fade);
	ALBEDO = tint.rgb * strength * edge * fade * near * far;
}
