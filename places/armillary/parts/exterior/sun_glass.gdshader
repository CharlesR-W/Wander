shader_type spatial;
// The Sun's glass from far off, standing in for the machine hall: a dark dome over a lamp-lit floor, the ring of
// opal lamps, the gallery, and the valve racks as dark machinery with small lights in it. Cream-gold, not orange.
// `SunGlass` is off when the real hall is inside the lattice.
render_mode cull_back, shadows_disabled;
uniform vec3 lamp : source_color = vec3(1.0, 0.86, 0.66);    // tungsten through opal glass
uniform vec3 wood : source_color = vec3(0.80, 0.58, 0.36);   // the same light off oak
uniform float energy = 1.0;
varying vec3 wp; varying vec3 cp;
float h1(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
void vertex() { wp = VERTEX; cp = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; }
void fragment() {
	vec3 o = wp, d = normalize(wp - cp);
	float t = max(-2.0 * dot(o, d), 0.0); vec3 far_p = o + d * t;              // far side of the globe
	float tf = (-4.0 - o.y) / d.y; vec3 pf = o + d * tf;                       // floor at -4
	float tg = -o.y / d.y; vec3 pg = o + d * tg;                               // gallery ring at 0
	float A = dot(d.xz, d.xz), B = dot(o.xz, d.xz), C = dot(o.xz, o.xz) - 9.6 * 9.6, disc = B * B - A * C;
	float tc = disc > 0.0 ? (-B + sqrt(disc)) / A : -1.0; vec3 pc = o + d * tc; // valve racks, radius 9.6, -4 to -1.2
	// far glass: nearly night, with the lattice catching lamplight low down
	float px = length(fwidth(far_p)), low = exp(-max(far_p.y, 0.0) * 0.16);
	vec2 cell = abs(fract(vec2(atan(far_p.z, far_p.x) * 5.1, far_p.y / 2.3)) - 0.5);
	float bars = mix(smoothstep(0.42, 0.47, max(cell.x, cell.y)), 0.16, smoothstep(0.5, 2.5, px));
	float best = t; vec3 c = wood * (0.05 + 0.30 * bars * low);
	if (tf > 0.0 && tf < best) { best = tf; float r2 = dot(pf.xz, pf.xz); c = wood * (0.16 + 0.75 * exp(-r2 / 38.0)); }
	if (tc > 0.0 && tc < best && pc.y < -1.2 && pc.y > -4.0) {
		best = tc; float an = atan(pc.z, pc.x) * 9.6; vec2 g = vec2(an / 0.34, pc.y / 0.30), id = floor(g), f = fract(g) - 0.5;
		float far_ = smoothstep(0.3, 1.0, length(fwidth(g)));
		float valve = mix(smoothstep(0.34, 0.12, length(f)) * (0.4 + h1(id)), 0.12, far_) * step(0.15, fract(an / 4.6));
		c = lamp * (0.045 + 0.8 * valve);
	}
	if (tg > 0.0 && tg < best && length(pg.xz) > 9.5) { best = tg; c = d.y > 0.0 ? vec3(0.02, 0.018, 0.014) : wood * 0.28; }
	// twelve opal lamps on the ring: never thinner than a pixel, never brighter for it
	float pix = length(fwidth(wp)), glow = 0.0;
	for (int i = 0; i < 12; i++) {
		float a = 6.2831853 * float(i) / 12.0; vec3 l = vec3(3.6 * cos(a), 4.0, 3.6 * sin(a)) - o;
		float m = dot(l, d); if (m < 0.0 || m > best) continue;
		float q = length(l - d * m), R = max(0.28, pix * 0.9);
		glow += smoothstep(R, R * 0.6, q) * 3.0 * (0.28 * 0.28) / (R * R) + 0.06 / (0.25 + q * q);
	}
	c += lamp * (glow + 0.035 * clamp(t / 26.0, 0.0, 1.0));                    // and the air between
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO = vec3(0.01); ROUGHNESS = 0.08; SPECULAR = 0.7;
	EMISSION = c * energy * (1.0 - 0.6 * fr);
}
