shader_type spatial;
// Magic-eye tuning tube: a green fan whose shadow narrows with the signal. UV 0..1.
uniform float seed = 0.0;
void fragment() {
	vec2 p = (UV-.5)*2.0; float r = length(p); float a = abs(atan(p.x,-p.y))/PI; float s = .5+.25*sin(TIME*.9+seed)+.12*sin(TIME*3.7+seed*2.0);
	float on = smoothstep(s*.35-.01,s*.35+.02,a)*smoothstep(1.0,.94,r)*smoothstep(.3,.36,r);
	ALBEDO = vec3(.01,.02,.015); EMISSION = vec3(.18,.95,.42)*on*.9*(.6+.4*r); ROUGHNESS=.1;
}
