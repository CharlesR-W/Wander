// Window glass in the storm: clear pane, beads of water and runners the wind drags across it.
// One unlit layer, no screen read (a screen read would lose the cloud and rain behind it): each drop
// shows the sky turned upside down, as a real drop does, and glints when lightning comes.
// Put it on any pane, plane or box. Water runs with the ship's wind along the pane, down on panes that
// face the wind, and dries out on panes that face away from it.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "storm_common.gdshaderinc"
uniform float wet = 1.0;
uniform float drop_scale = 1.0;             // 2 = drops twice the size
uniform float pane_alpha = 0.03;
uniform vec3 room_reflect = vec3(0.05, 0.035, 0.02);   // what the pane mirrors at grazing angles
uniform vec3 lamp_glint = vec3(0.05, 0.034, 0.018);    // warm edge the drops catch from the room's lamps
varying vec3 wp; varying vec3 wn;
float h1(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }

// xy = slope of the water surface, z = cover
vec3 beads(vec2 p, float cell, float keep, float seed) {
	vec2 id = floor(p / cell), f = p / cell - id - 0.5;
	float r = h1(id + seed); if (r > keep) return vec3(0.0);
	vec2 o = (vec2(h1(id + seed + 3.1), h1(id + seed + 7.7)) - 0.5) * 0.5;
	float R = 0.14 + 0.26 * h1(id + seed + 1.7);
	vec2 v = (f - o) / R * vec2(0.8, 1.0); float l = length(v);
	return vec3(v, 1.0) * (1.0 - smoothstep(0.85, 1.0, l));
}
vec3 runners(vec2 p, float lane, float seg, float speed, float seed) {
	float id = floor(p.y / lane), r = h1(vec2(id, seed));
	float wob = (sin(p.x * 23.0 + r * 50.0) + sin(p.x * 57.0 + r * 20.0) * 0.5) * 0.16;
	float y = p.y / lane - id - 0.5 + wob;
	float t = p.x / seg - TIME * speed * (0.5 + r) / seg + r * 9.0;
	float s = floor(t), x = fract(t); float on = step(h1(vec2(id * 1.7 + seed, s)), 0.45);
	float w = mix(0.03, 0.17, x * x);                    // thin tail, fat head at x = 1
	float l = abs(y) / w;
	float body = (1.0 - smoothstep(0.8, 1.0, l)) * (1.0 - smoothstep(0.97, 1.0, x)) * smoothstep(0.0, 0.25, x);
	return vec3(0.25, y / w, 1.0) * body * on;
}
void fragment() {
	vec3 n = normalize(wn), view = normalize(wp - CAMERA_POSITION_WORLD);
	if (dot(n, view) < 0.0) n = -n;                     // n now points away from the eye: outward, from inside
	vec3 wind = vec3(-1.0, -0.16, 0.0);
	float facing = n.x;                                  // 1 = this pane meets the wind
	vec3 flow = normalize(mix(wind, vec3(-0.1, -1.0, 0.25 * sign(wp.z + 0.01)), smoothstep(0.5, 0.95, abs(facing))));
	flow = normalize(flow - n * dot(flow, n)); vec3 side = cross(n, flow);
	vec2 p = vec2(dot(wp, flow), dot(wp, side)) / drop_scale;
	float amount = wet * mix(1.0, 0.35, smoothstep(0.1, -0.8, facing));
	float far = length(wp - CAMERA_POSITION_WORLD), px = far * 0.0016 / drop_scale;
	vec3 w = beads(p, 0.016, 0.5 * amount, 0.0) * (1.0 - smoothstep(0.002, 0.007, px));
	vec3 b = beads(p + 0.37, 0.037, 0.3 * amount, 11.0) * (1.0 - smoothstep(0.006, 0.016, px)); if (b.z > w.z) w = b;
	vec3 r = runners(p, 0.034, 0.42, 0.55 + 0.9 * smoothstep(0.9, 0.2, abs(facing)), 5.0) * amount * (1.0 - smoothstep(0.004, 0.02, px)); if (r.z > w.z) w = r;
	// a drop is a strong lens: the view through it is flipped
	vec3 rd = normalize(view - (flow * w.x + side * w.y) * 1.5);
	vec3 sky = mix(horizon_colour(rd), sky_top, clamp(abs(rd.y) * 1.3, 0.0, 1.0)) * mix(0.35, 1.7, smoothstep(-0.5, 0.5, rd.y));
	float m = max(dot(rd, normalize(moon_dir)), 0.0);
	sky += moon_col * (0.25 * pow(m, 8.0) + 1.6 * pow(m, 90.0));
	sky += flash_at(wp) * (0.10 + 0.5 * smoothstep(0.2, 0.9, rd.y));
	float rim = smoothstep(0.55, 0.95, length(w.xy));
	sky = sky * (1.0 - 0.6 * rim) + lamp_glint * rim * (0.5 + 0.5 * w.y);
	float fr = pow(1.0 - abs(dot(n, view)), 4.0);
	vec3 pane = mix(vec3(0.02, 0.028, 0.034), room_reflect, fr) + flash_at(wp) * 0.04;
	float a = pane_alpha + 0.3 * fr, c = w.z * 0.82;
	ALPHA = a + c - a * c;
	ALBEDO = mix(pane * a, sky, c) / max(ALPHA, 0.001);
}
