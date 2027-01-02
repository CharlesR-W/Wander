shader_type spatial;
// Many gauge needles in one mesh. UV = the needle's pivot in the mesh's own xy plane, so each can tremble about it.
uniform float tremble = 0.012;
void vertex() {
	vec2 c = vec2(UV.x, 1.0-UV.y); float h = fract(sin(dot(c, vec2(127.1, 311.7)))*43758.5);
	float a = tremble*(.3+h)*(sin(TIME*(.7+2.0*h)+h*40.0)*.6 + sin(TIME*(4.0+5.0*h)+h*9.0)*.4);
	vec2 q = VERTEX.xy-c; VERTEX.xy = c+mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)))*q;
}
void fragment() { ALBEDO = vec3(.012); ROUGHNESS = .45; }
