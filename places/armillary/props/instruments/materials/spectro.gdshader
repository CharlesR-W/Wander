shader_type spatial;
// Spectrograph roll: UV.x 0..1 across `span` metres of visible paper, stylus at UV.x = stylus. `pos` = seconds into the loop.
uniform sampler2D roll : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform float pos = 20.0; uniform float span = .56; uniform float stylus = .9; uniform float mps = .03; uniform float loop_s = 48.0;
void fragment() {
	float m = (UV.x-stylus)*span; float t = pos+m/mps; vec3 blank = vec3(.57,.53,.42);
	vec3 c = m < 0.0 ? blank*pow(clamp(texture(roll, vec2(t/loop_s, UV.y)).rgb/blank, 0.0, 1.0), vec3(1.9)) : blank;
	ALBEDO = c; EMISSION = vec3(1.0,.55,.2)*.5*exp(-pow(m/.0012,2.0)); ROUGHNESS = .8; SPECULAR = .2;
}
