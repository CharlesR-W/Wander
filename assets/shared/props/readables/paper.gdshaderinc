// Paper, card, tape and plate faces for the readables kit (readable_base.gd). Everything is drawn in
// metres from the top-left corner, so ruled lines keep their real pitch at any card size, and a
// QuadMesh needs no texture. Text is a Label3D in front of this, never baked in.

uniform vec2 size = vec2(0.127, 0.076);         // face size in metres (QuadMesh size)
uniform vec4 paper_color : source_color = vec4(0.93, 0.91, 0.85, 1.0);
uniform float fibre = 0.035;                    // fibre/noise contrast
uniform float edge_dark = 0.12;                 // darkening at the edges (handled paper)
uniform float rough = 0.85;
uniform float metal = 0.0;
// Ruled lines (pitch 0 = none). rule_top = distance of the first rule below the top edge.
uniform float rule_pitch = 0.0;
uniform float rule_top = 0.02;
uniform float rule_width = 0.0004;
uniform vec4 rule_color : source_color = vec4(0.45, 0.6, 0.8, 1.0);
uniform vec4 head_color : source_color = vec4(0.82, 0.35, 0.35, 1.0);  // first rule (index card)
uniform float margin_x = 0.0;                   // vertical margin line from the left (0 = none)
uniform vec4 margin_color : source_color = vec4(0.85, 0.45, 0.45, 1.0);
// Printed form: column rules at these x (m, < 0 = unused) below header_h; header band tint.
uniform vec4 columns = vec4(-1.0);
uniform vec4 columns2 = vec4(-1.0);
uniform float header_h = 0.0;
uniform vec4 header_tint : source_color = vec4(0.86, 0.86, 0.84, 1.0);
// Torn tape ends (masking/clear tape) and translucency.
uniform float torn = 0.0;
uniform float alpha = 1.0;
uniform float curl = 0.0;                       // sticky-note lift: shade toward the bottom

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float line_at(float coord, float pos, float w) {
	float fw = max(fwidth(coord), 1e-6);
	return 1.0 - smoothstep(w * 0.5, w * 0.5 + fw, abs(coord - pos));
}

void fragment() {
	vec2 m = UV * size;                         // metres from the top-left
	vec3 c = paper_color.rgb;
	// fibres: stretched fine noise plus a soft blotch
	float n = vnoise(m * vec2(900.0, 260.0)) * 0.6 + vnoise(m * 90.0) * 0.4;
	c *= 1.0 + (n - 0.5) * fibre * 2.0;
	// header band
	if (header_h > 0.0 && m.y < header_h) c = mix(c, c * header_tint.rgb, 1.0);
	// rules
	if (rule_pitch > 0.0) {
		float k = (m.y - rule_top) / rule_pitch;
		if (k > -0.5) {
			float nearest = rule_top + round(k) * rule_pitch;
			float l = line_at(m.y, nearest, rule_width);
			vec3 rc = (round(k) < 0.5 && head_color.a > 0.0) ? head_color.rgb : rule_color.rgb;
			if (nearest < size.y - 0.004) c = mix(c, rc, l * 0.8);
		}
	}
	if (margin_x > 0.0) c = mix(c, margin_color.rgb, line_at(m.x, margin_x, rule_width) * 0.7);
	if (header_h > 0.0) c = mix(c, rule_color.rgb, line_at(m.y, header_h, rule_width * 1.5) * 0.9);
	for (int i = 0; i < 4; i++) {
		if (columns[i] > 0.0) c = mix(c, rule_color.rgb, line_at(m.x, columns[i], rule_width) * 0.85);
		if (columns2[i] > 0.0) c = mix(c, rule_color.rgb, line_at(m.x, columns2[i], rule_width) * 0.85);
	}
	// handled edges
	vec2 d = min(m, size - m);
	float e = min(d.x, d.y);
	c *= 1.0 - edge_dark * (1.0 - smoothstep(0.0, 0.006, e)) - edge_dark * 0.4 * vnoise(m * 40.0) * (1.0 - smoothstep(0.0, 0.02, e));
	if (curl > 0.0) c *= 1.0 - curl * smoothstep(0.55, 1.0, UV.y) * 0.25;
	float a = alpha;
	if (torn > 0.0) {
		float jag = vnoise(vec2(m.y * 900.0, 3.0)) * 0.0025 + vnoise(vec2(m.y * 220.0, 9.0)) * 0.0015;
		a *= smoothstep(0.0, 0.0004, d.x - jag);
	}
	ALBEDO = c;
	ROUGHNESS = rough;
	METALLIC = metal;
#ifdef PAPER_ALPHA
	ALPHA = a;
#endif
}
