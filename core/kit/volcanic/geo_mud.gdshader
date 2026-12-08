// A mud pot's surface (core/kit/volcanic/geo_mud_pot.gd): a subdivided disc of wet grey-brown mud. Bubbles
// swell as domes (vertex lift and shaded normals), burst, and leave a ring that spreads and settles; each
// bubble site has its own period. Soft edge into the ground. One draw, no screen reads, no lights.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 mud : source_color = vec3(0.30, 0.27, 0.24);
uniform vec3 mud_dark : source_color = vec3(0.14, 0.125, 0.11);
uniform float radius = 1.5;      // m, the disc's radius (the mesh is 2 * radius across)
uniform float speed = 1.0;
uniform float dome = 0.09;       // m, a big bubble's height
uniform int sites = 9;

varying vec2 v_q;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

// height (m) at local xz (m) and the burst rings
float mud_h(vec2 q, float t) {
	float h = 0.0;
	for (int i = 0; i < sites; i++) {
		float fi = float(i);
		float per = mix(1.6, 4.2, hash(fi + 2.0));
		float cyc = t / per + hash(fi + 9.0);
		float k = floor(cyc);
		float f = fract(cyc);
		float ang = 6.2832 * hash(fi * 2.3 + k * 1.1);
		float rr = radius * 0.7 * sqrt(hash(fi * 4.7 + k * 3.3));
		vec2 c = vec2(cos(ang), sin(ang)) * rr;
		float sz = mix(0.12, 0.3, hash(fi * 7.1 + k)) * radius / 1.5;
		float d = length(q - c);
		// grow for 0..0.55, burst, ring out and settle
		float g = smoothstep(0.0, 0.55, f) * step(f, 0.55);
		h += dome * g * g * exp(-d * d / (sz * sz));
		float e = max(f - 0.55, 0.0) / 0.45;
		float ring = exp(-pow((d - sz * (0.6 + 2.2 * e)) / (sz * 0.25), 2.0)) * (1.0 - e) * (1.0 - e);
		h += dome * 0.35 * ring - dome * 0.25 * step(0.55, f) * (1.0 - e) * exp(-d * d / (sz * sz * 0.3));
	}
	return h;
}

void vertex() {
	v_q = VERTEX.xz;
	VERTEX.y += mud_h(VERTEX.xz, TIME * speed);
}

void fragment() {
	vec2 q = v_q;
	float t = TIME * speed;
	float e = 0.03;
	float hx = mud_h(q + vec2(e, 0.0), t) - mud_h(q - vec2(e, 0.0), t);
	float hz = mud_h(q + vec2(0.0, e), t) - mud_h(q - vec2(0.0, e), t);
	vec3 n = normalize(vec3(-hx / (2.0 * e), 1.0, -hz / (2.0 * e)));
	float r = length(q) / radius;
	// darker and wetter in the middle, a drying crust towards the edge
	float wet = smoothstep(0.95, 0.55, r);
	ALBEDO = mix(mud * 1.15, mix(mud, mud_dark, 0.4), wet);
	ROUGHNESS = mix(0.75, 0.22, wet);
	NORMAL = normalize((VIEW_MATRIX * (MODEL_MATRIX * vec4(n, 0.0))).xyz);
	ALPHA = smoothstep(1.0, 0.82, r);
}
