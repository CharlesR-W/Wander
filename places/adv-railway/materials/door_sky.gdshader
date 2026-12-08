// adv-railway: the other sky inside the doorway, and its mirror image on the lake. A photographed sky
// panorama sampled by view direction (so it reads as distance, with parallax, not as a picture): from the
// front (camera on the -Z side of the door) the sunset; from beyond, looking back, the afternoon left
// behind. Below the horizon the sky is mirrored darker, a still sea. Unshaded, fog-free.
// `water = true`: the card lies just over the lake in front of and behind the door and draws only where
// the camera's reflected ray passes through the opening, i.e. the opening's mirror image (opaque,
// discarded elsewhere, so it never sorts against the transparent lake). The kit portal
// (relic_portal.gdshader) draws a gradient; this place wanted the concept's painted sunset.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D front_pano : filter_linear, repeat_enable, hint_default_black;
uniform sampler2D back_pano : filter_linear, repeat_enable, hint_default_black;
uniform float front_u = 0.6;        // image column seen straight through toward +Z from the front
uniform float back_u = 0.2;         // image column seen straight through toward -Z from beyond
uniform float front_energy = 1.0;
uniform float back_energy = 0.9;
uniform float clamp_max = 8.0;      // brightest value kept (the photographed sun is ~1e4)
uniform float front_saturation = 1.7;  // the photographed sunset is lavender; the concept's is deep orange
uniform vec3 front_grade : source_color = vec3(1.15, 0.9, 0.85);
uniform float horizon_deg = 0.8;    // below this the image's horizon row is used (hides haze/tripod)
uniform vec3 sea_tint : source_color = vec3(0.62, 0.62, 0.7);
uniform vec3 door = vec3(246.0, 42.9, 232.0);   // threshold centre, world
uniform vec2 opening = vec2(14.0, 28.0);
uniform bool water = false;
uniform float water_mix = 0.82;     // how much of the mirror image shows over a dark lake colour
uniform vec3 lake_dark : source_color = vec3(0.05, 0.07, 0.1);
uniform float frame_out = 13.5;     // posts' outer half-width at the threshold (they batter inward)
uniform float frame_top = 35.0;     // top of the cornice over the threshold
uniform vec3 stone_dark : source_color = vec3(0.26, 0.26, 0.27);

varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

vec3 pano(vec3 d, bool front) {
	float az = atan(d.x, -d.z) / (2.0 * PI);        // +Z -> 0.5, -Z -> 0
	float u = front ? az - 0.5 + front_u : az + back_u;
	float el = asin(clamp(d.y, -1.0, 1.0));
	bool sea = el < 0.0;
	float e = max(abs(el), radians(horizon_deg));
	float v = 0.5 - e / PI;
	vec3 c = front ? textureLod(front_pano, vec2(fract(u), v), 0.0).rgb * front_energy
			: textureLod(back_pano, vec2(fract(u), v), 0.0).rgb * back_energy;
	c *= min(1.0, clamp_max / max(max(c.r, max(c.g, c.b)), 1e-4));
	if (front) {
		float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
		c = max(mix(vec3(l), c, front_saturation), 0.0) * front_grade;
	}
	if (sea) {
		c *= sea_tint * mix(0.85, 0.55, smoothstep(0.0, 0.3, -el));
	}
	return c;
}

void fragment() {
	bool front = CAMERA_POSITION_WORLD.z < door.z;
	vec3 d = normalize(wpos - CAMERA_POSITION_WORLD);
	if (!water) {
		ALBEDO = pano(d, front);
	} else {
		// faint ripples bend the mirror a little
		vec2 q = wpos.xz;
		float n1 = vnoise(q * vec2(0.9, 0.35)) - 0.5;
		float n2 = vnoise(q * vec2(0.35, 1.3) + 17.0) - 0.5;
		vec3 r = normalize(vec3(d.x + n1 * 0.012, -d.y, d.z + n2 * 0.004));
		float t = (door.z - wpos.z) / r.z;
		if (t <= 0.0) discard;
		vec3 hit = wpos + r * t;
		float rx = abs(hit.x - door.x);
		float ry = hit.y - door.y;
		float dx = opening.x * 0.5 - rx;
		float dy = min(ry, opening.y - ry);
		if (dx > 0.0 && dy > 0.0) {
			float edge = smoothstep(0.0, 0.6, dx) * smoothstep(0.0, 0.6, dy);
			ALBEDO = mix(stone_dark, mix(lake_dark, pano(r, front) * sea_tint, water_mix), edge);
		} else {
			// the posts, lintel and footings: a dark stone shape (the lake's own sky shows round it)
			float fo = frame_out - 0.04 * max(ry, 0.0) - rx;
			float ft = min(frame_top - ry, hit.y - (door.y - 4.0));
			if (fo < 0.0 || ft < 0.0) discard;
			ALBEDO = stone_dark;
		}
	}
}
