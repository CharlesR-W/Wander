shader_type spatial;
render_mode unshaded, cull_disabled;
// Height-coded architectural plan: floors dark, walls light, 1 m grid.
uniform float y_min = 0.0;
uniform float y_max = 3.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float h = clamp((wpos.y - y_min) / max(y_max - y_min, 0.01), 0.0, 1.0);
	vec3 c = mix(vec3(0.16, 0.17, 0.2), vec3(0.92, 0.9, 0.84), smoothstep(0.15, 0.9, h));
	vec2 g = abs(fract(wpos.xz + 0.5) - 0.5) / fwidth(wpos.xz);
	float line = 1.0 - min(min(g.x, g.y), 1.0);
	c = mix(c, c + vec3(0.12), line * (1.0 - h));
	ALBEDO = c;
}
