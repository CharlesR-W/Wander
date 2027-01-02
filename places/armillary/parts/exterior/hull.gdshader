shader_type spatial;
// Plain black ferrite for the Deck and the drum stand-ins, with the same edge of night sky as the loops.
uniform vec3 base_color : source_color = vec3(0.085, 0.088, 0.096);
uniform sampler2D mottle : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 sky_sheen : source_color = vec3(0.10, 0.13, 0.19);
uniform float sheen = 0.35;
uniform float flash = 0.0;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = VERTEX; wn = abs(NORMAL); }
void fragment() {
	vec3 w = pow(wn, vec3(4.0)); w /= w.x + w.y + w.z;
	float m = texture(mottle, wp.zy / 1.5).r * w.x + texture(mottle, wp.xz / 1.5).r * w.y + texture(mottle, wp.xy / 1.5).r * w.z;
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	float up = 0.5 + 0.5 * (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
	ALBEDO = base_color * (0.5 + m);
	ROUGHNESS = 0.5 + 0.3 * m;
	EMISSION = sky_sheen * sheen * (fr * 1.3 + 0.22 * up) * (0.7 + 0.6 * m) * (1.0 + 14.0 * flash);
}
