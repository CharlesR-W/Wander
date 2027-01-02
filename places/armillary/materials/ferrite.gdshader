shader_type spatial;
// Matte black sintered ferrite with hair-fine silver inlay. One normal-map triplanar + maths, no extra lights.
// The inlay follows the part without needing UVs: lines run AROUND the object's `axis` (a loop's own axis, a
// drum's long axis), at even spacing across whichever face is seen. ring_mode 0 uses UV.y (in metres) instead.
// Lines never go thinner than about a pixel; they fade to their average brightness, so they don't crawl.
uniform vec3 base_color : source_color = vec3(0.085, 0.088, 0.096);
uniform vec3 silver : source_color = vec3(0.78, 0.80, 0.83);
uniform float base_rough = 0.72;
uniform float silver_rough = 0.38;
uniform int ring_mode : hint_range(0, 1) = 1;
uniform vec3 axis = vec3(0.0, 1.0, 0.0);
uniform float pitch = 0.5;           // metres between inlay groups
uniform float line_width = 0.008;    // metres
uniform int lines = 2;               // hairlines per group
uniform float line_gap = 0.045;      // metres between hairlines in a group
uniform float inlay : hint_range(0.0, 1.0) = 1.0;
uniform float glint = 0.03;          // tiny self-light on the silver, so the lines can be found at night
uniform sampler2D mottle : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile = 1.5;
varying vec3 lp;
varying vec3 ln;

void vertex() { lp = VERTEX; ln = NORMAL; }

float hair(float c, float px) {
	float w = max(line_width, px);
	return (1.0 - smoothstep(0.5 * w - 0.5 * px, 0.5 * w + 0.5 * px, abs(c))) * (line_width / w);
}

void fragment() {
	vec3 n = normalize(ln);
	vec3 a = normalize(axis);
	vec3 b = pow(abs(n), vec3(6.0)); b /= b.x + b.y + b.z;
	vec3 p = lp / tile;
	float m = (texture(mottle, p.zy) * b.x + texture(mottle, p.xz) * b.y + texture(mottle, p.xy) * b.z).r;
	vec3 t = texture(nor, p.zy).rgb * b.x + texture(nor, p.xz).rgb * b.y + texture(nor, p.xy).rgb * b.z;
	t = t * 2.0 - 1.0;
	// perturb in view space with an arbitrary tangent frame (the grain has no direction)
	vec3 up = abs(NORMAL.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
	vec3 tx = normalize(cross(up, NORMAL));
	NORMAL = normalize(NORMAL + (tx * t.x + cross(NORMAL, tx) * t.y) * 0.8);

	float h = dot(lp, a);
	float r = length(lp - a * h);
	float s = ring_mode == 0 ? UV.y : (abs(dot(n, a)) > 0.7 ? r : h);
	float px = fwidth(s);
	float g = mod(s, pitch) - 0.5 * pitch;
	float line = 0.0;
	for (int i = 0; i < lines; i++) {
		line = max(line, hair(g - (float(i) - 0.5 * float(lines - 1)) * line_gap, px));
	}
	float avg = float(lines) * line_width / pitch;
	line = mix(line, avg, smoothstep(0.25, 0.6, px / pitch)) * inlay;
	ALBEDO = mix(base_color * (0.5 + m), silver, line);
	ROUGHNESS = mix(base_rough + 0.2 * (m - 0.5), silver_rough, line);
	METALLIC = 0.6 * line;
	SPECULAR = 0.4;
	EMISSION = silver * line * glint;
}
