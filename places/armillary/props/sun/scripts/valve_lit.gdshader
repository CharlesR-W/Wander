shader_type spatial;
render_mode cull_disabled;
// Metal behind and under a row of valves, lit by them without real lights.
// UV.x counts valves along the row, UV.y runs 0 (chassis deck) to 1 (the deck above); UV2 unused.
uniform vec3 paint : source_color = vec3(0.42, 0.41, 0.38);
uniform vec3 warm : source_color = vec3(1.0, 0.50, 0.20);
uniform float energy = 0.55;
uniform float peak = 0.28;
uniform float spread = 7.0;
instance uniform float level : hint_range(0.0, 2.0) = 1.0;
void fragment() {
	float x = 0.55 + 0.45 * cos((UV.x - 0.5) * 6.28318);
	float y = exp(-pow((UV.y - peak) * spread * 0.5, 2.0));
	ALBEDO = paint;
	METALLIC = 0.3;
	ROUGHNESS = 0.5;
	EMISSION = paint * warm * energy * level * (0.18 + x * y);
}
