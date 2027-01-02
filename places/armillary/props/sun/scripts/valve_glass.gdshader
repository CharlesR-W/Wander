shader_type spatial;
render_mode blend_add, cull_back, shadows_disabled, depth_draw_never;
// Valve envelopes: additive, so hundreds overlap without sorting. Rim sheen, a little of the heater's light caught in the glass.
uniform vec3 warm : source_color = vec3(1.0, 0.45, 0.16);
uniform float rim = 0.12;
uniform float inner = 0.055;
instance uniform float level : hint_range(0.0, 2.0) = 1.0;
varying vec2 inst;
void vertex() { inst = INSTANCE_CUSTOM.rg; }
void fragment() {
	float ndv = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float f = pow(1.0 - ndv, 2.5);
	ALBEDO = vec3(0.02);
	ROUGHNESS = 0.06;
	SPECULAR = 0.6;
	EMISSION = vec3(0.75, 0.85, 0.8) * rim * f * 0.35 + warm * inst.r * level * (inner * (0.35 + f));
}
