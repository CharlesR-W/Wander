shader_type spatial;
// The Sun's glass from outside, standing in for the machine hall: a level gallery, rows of valves behind it,
// the floor below, all gold. Turn `SunGlass` off when the real hall is inside the lattice.
render_mode cull_back, shadows_disabled;
uniform vec3 gold : source_color = vec3(1.0, 0.50, 0.13);
uniform float energy = 1.0;
varying vec3 wp; varying vec3 cp;
float h1(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
void vertex() { wp = VERTEX; cp = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }
void fragment() {
	vec3 o = wp, d = normalize(wp - cp);
	// far side of the globe
	float b = dot(o, d), t = -2.0 * b; vec3 col = vec3(0.0); float through = 1.0;
	vec3 far_p = o + d * max(t, 0.0);
	// floor of the hall at -4, gallery ring at 0 (2.5..13 on one half)
	float tf = (-4.0 - o.y) / d.y; vec3 pf = o + d * tf;
	float tg = (0.0 - o.y) / d.y; vec3 pg = o + d * tg;
	// a drum of valve cabinets, radius 10.5, between floor and -1.4, and a second tier above the gallery
	float A = dot(d.xz, d.xz), B = dot(o.xz, d.xz), C = dot(o.xz, o.xz) - 9.6 * 9.6, disc = B * B - A * C;
	float tc = disc > 0.0 ? (-B + sqrt(disc)) / A : -1.0; vec3 pc = o + d * tc;
	float best = t; vec3 c = vec3(0.10, 0.045, 0.012) * (1.3 - 0.06 * abs(far_p.y));
	if (tf > 0.0 && tf < best) { best = tf; c = vec3(0.34, 0.15, 0.04) * (0.5 + 0.9 * exp(-dot(pf.xz, pf.xz) / 40.0)); }
	if (tc > 0.0 && tc < best && pc.y < -0.9 && pc.y > -4.0) {
		best = tc; float an = atan(pc.z, pc.x) * 9.6; vec2 g = vec2(an / 0.34, pc.y / 0.30), id = floor(g), f = fract(g) - 0.5; float px = length(fwidth(g));
		float dot_ = mix(smoothstep(0.34, 0.12, length(f)), 0.25, smoothstep(0.3, 1.0, px)) * (0.5 + h1(id)) * step(0.15, fract(an / 4.6));
		c = vec3(0.16, 0.07, 0.02) + vec3(1.0, 0.45, 0.10) * dot_ * 3.2;
	}
	if (tg > 0.0 && tg < best) { float r = length(pg.xz); if (r > 7.5) { best = tg; c = d.y > 0.0 ? vec3(0.26, 0.11, 0.03) : vec3(0.42, 0.21, 0.07); } }
	c += vec3(0.95, 0.42, 0.10) * 0.10 * clamp(t / 26.0, 0.0, 1.0);       // the air in there
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = vec3(0.01); ROUGHNESS = 0.08; SPECULAR = 0.7;
	EMISSION = c * gold / vec3(1.0, 0.5, 0.13) * energy * (1.0 - 0.6 * fr);
}
