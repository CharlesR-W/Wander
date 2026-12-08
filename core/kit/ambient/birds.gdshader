// Birds for core/kit/ambient/birds.gd: one MultiMesh draw, every bird animated here (no CPU per bird).
// Mesh: a body and two wings in local space facing -Z, UV.x = signed span position (-1 left tip .. 1
// right tip, 0 on the body). INSTANCE_CUSTOM per bird: xyz = slot (m, its place in the flock), w = phase.
// mode 0 flock: birds trail a shared wheeling path with lags and wobble, flapping fast.
// mode 1 loose: each bird circles on its own (gulls), gliding with bursts of flaps.
// mode 2 soar: wide slow circles, wings held in a shallow V, a few flaps now and then (raptor).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;

uniform int mode = 0;
uniform float radius = 70.0;        // m, path size
uniform float speed = 9.0;          // m/s along the path
uniform float rise = 12.0;          // m of height change along the path
uniform float flap_hz = 4.0;
uniform float flap_deg = 38.0;
uniform float glide = 0.0;          // 0 always flapping .. 1 mostly gliding
uniform float dihedral_deg = 6.0;
uniform float time_offset = 0.0;
uniform vec3 body_color : source_color = vec3(0.06, 0.06, 0.07);
uniform vec3 wing_color : source_color = vec3(0.05, 0.05, 0.06);
uniform vec3 under_color : source_color = vec3(0.08, 0.08, 0.09);

varying float v_span;

// Path of the flock centre (mode 0) or of one bird (modes 1, 2), local metres.
vec3 path(float t, vec4 c) {
	float r = radius;
	if (mode == 0) {
		float w = speed / r;
		float a = t * w;
		// a wandering loop: an ellipse whose centre and squash drift, so the flock wheels and swings out
		vec2 drift = vec2(sin(t * 0.031), cos(t * 0.023)) * r * 0.45;
		return vec3(drift.x + cos(a) * r, sin(a * 0.7 + 1.0) * rise + sin(a * 2.3) * rise * 0.25, drift.y + sin(a) * r * (0.55 + 0.25 * sin(t * 0.05)));
	}
	float rr = r * (0.55 + 0.45 * fract(c.w * 7.13));
	float w = speed / rr * (fract(c.w * 3.7) > 0.5 ? 1.0 : -1.0);
	float a = t * w + c.w * 6.2831;
	vec2 ctr = c.xz + vec2(sin(t * 0.017 + c.w * 5.0), cos(t * 0.013 + c.w * 3.0)) * r * 0.3;
	return vec3(ctr.x + cos(a) * rr, c.y + sin(t * 0.11 + c.w * 9.0) * rise, ctr.y + sin(a) * rr);
}

vec3 bird_pos(float t, vec4 c) {
	if (mode == 0) {
		float lag = c.w * 2.2;
		float tl = t - lag;
		vec3 wob = vec3(sin(tl * 0.9 + c.w * 40.0), sin(tl * 1.3 + c.w * 23.0) * 0.6, cos(tl * 0.7 + c.w * 31.0)) * 2.5;
		// the formation breathes: spread wide on the straights, bunched in the turns
		float spread = 0.7 + 0.5 * sin(tl * 0.19 + 2.0);
		return path(tl, c) + c.xyz * spread + wob;
	}
	return path(t, c);
}

void vertex() {
	vec4 c = INSTANCE_CUSTOM;
	float t = TIME + time_offset;
	vec3 p0 = bird_pos(t, c);
	vec3 p1 = bird_pos(t + 0.25, c);
	vec3 p2 = bird_pos(t + 0.5, c);
	vec3 fwd = normalize(p1 - p0 + vec3(1e-4, 0.0, 0.0));
	// bank into the turn from the change of heading
	vec3 turn = (p2 - p1) - (p1 - p0);
	vec3 right0 = normalize(cross(fwd, vec3(0.0, 1.0, 0.0)) + vec3(0.0, 0.0, 1e-4));
	float bank = clamp(dot(turn, right0) * 4.0, -0.9, 0.9);   // ~2.5x the coordinated-turn bank (a / g)
	vec3 up0 = cross(right0, fwd);
	vec3 right = right0 * cos(bank) - up0 * sin(bank);
	vec3 up = cross(right, fwd);

	// flapping: wings rotate about the body axis; gliders flap in bursts
	float span = UV.x;
	v_span = span;
	float burst = 1.0;
	if (glide > 0.0) {
		float s = sin(t * 0.35 + c.w * 17.0) * 0.5 + 0.5;
		burst = smoothstep(glide, min(glide + 0.12, 1.0), s);
	}
	float ang = radians(dihedral_deg) + radians(flap_deg) * sin(t * flap_hz * 6.2831 + c.w * 50.0) * burst;
	vec3 v = VERTEX;
	float side = sign(span);
	float ax = abs(v.x);
	if (abs(span) > 0.01) {
		// wingtips lag the arm a little: bend more toward the tip
		float a2 = ang * (1.0 + 0.35 * abs(span));
		v = vec3(side * ax * cos(a2), v.y + ax * sin(a2), v.z);
	}
	vec3 world = p0 + right * v.x + up * v.y - fwd * v.z;
	VERTEX = world;
	NORMAL = up;
}

void fragment() {
	vec3 col = abs(v_span) > 0.01 ? (FRONT_FACING ? wing_color : under_color) : body_color;
	ALBEDO = col;
	ROUGHNESS = 0.9;
}
