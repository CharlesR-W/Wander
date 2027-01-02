shader_type spatial;
// Chart paper moving past the pens; metres of paper per second = speed.
uniform sampler2D strip : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float speed = 0.004;
uniform float paper_length = 1.2;
void fragment() {
	ALBEDO = texture(strip, UV + vec2(0.0, -TIME * speed / paper_length)).rgb;
	ROUGHNESS = 0.8;
	SPECULAR = 0.2;
}
