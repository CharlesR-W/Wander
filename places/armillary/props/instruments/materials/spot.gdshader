shader_type spatial;
// Galvanometer scale: paper scale (UV 0..1) lit by the lamp image, with the hairline that the mirror throws on it.
uniform sampler2D roll : source_color, filter_linear_mipmap_anisotropic;
void fragment() {
	float t = TIME; float x = .5+.10*sin(t*.31)+.05*sin(t*.83+1.0)+.02*sin(t*2.9)+.12*exp(-fract(t/17.0)*9.0)*sin(t*6.0);
	vec3 c = texture(roll,UV).rgb; float d = (UV.x-x)*.6;
	float w = smoothstep(.022,.016,abs(d)); w *= 1.0-.9*smoothstep(.0012,.0006,abs(d));
	ALBEDO = c; EMISSION = c*w*vec3(1.0,.86,.62)*1.5 + c*vec3(1.0,.8,.55)*.05; ROUGHNESS=.7; SPECULAR=.2;
}
