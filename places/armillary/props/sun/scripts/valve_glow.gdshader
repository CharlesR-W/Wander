shader_type spatial;
render_mode cull_disabled, shadows_disabled;
// Heaters and cathodes inside the valves. Per-instance custom data: r = brightness of this valve, g = phase.
uniform vec3 hot : source_color = vec3(1.0, 0.56, 0.22);
uniform float energy = 5.0;
instance uniform float level : hint_range(0.0, 2.0) = 1.0;
varying vec2 inst;
void vertex() { inst = INSTANCE_CUSTOM.rg; }
void fragment() {
	float l = inst.r * level;
	float slow = 1.0 + 0.05 * sin(TIME * 0.7 + inst.g * 40.0);
	ALBEDO = vec3(0.05, 0.035, 0.03);
	EMISSION = mix(vec3(1.0, 0.22, 0.05), hot, clamp(l, 0.0, 1.0)) * energy * l * l * slow;
}
