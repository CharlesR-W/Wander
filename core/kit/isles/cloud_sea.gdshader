// Cloud sea of core/kit/isles/cloud_sea.gd: an opaque cumulus deck to the horizon, seen from above.
// One mesh (a polar grid, dense under the camera, coarse far out) follows the camera in snapped steps
// and is displaced into domes in the vertex shader: broad heaps (value noise), big and middle domes
// (jittered sphere caps joined by a smooth max: rounded puffs with soft creases between them) and
// optional gaps (the deck sinks `gap_depth` into darker lower cloud; never through: the mesh is one
// sheet). Small puffs ride on them near the camera; a fine per-pixel fluff on top. Octaves fade out where
// the grid is too coarse for them, so the far deck is smooth heaps under haze, not aliasing.
// Shading is our own (unshaded + Godot's fog): wrapped sun diffuse tinted by the sun's colour, cool
// ambient in the hollows (height as occlusion), silver rims and forward glow toward the sun.
// The horizon: the outer ring rises to the camera's eye line (no gap to the sky's below-horizon
// colour), and the fog distance is lengthened toward the rim (FarLand's trick: VERTEX = view position
// times k > 1 while POSITION keeps the true projection), so the look's own aerial-perspective fog
// takes the deck into the sky colour in each direction. Without fog it blends to `horizon_color`.
// Motion: `scroll` (m, wind drift) and `evo_time` (s, domes slowly swelling) come from the script,
// accumulated on the CPU, so nothing jumps at Godot's TIME rollover.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled, skip_vertex_transform, specular_disabled;

uniform float deck_y = 0.0;
uniform float radius = 3700.0;
uniform float segments = 256.0;
uniform float snap = 24.0;
// Middle dome size (m, cell of the sphere-cap pattern; they stand 0.45 x this tall) and the big domes'
// height (m; the big domes are 3.4 x billow across).
uniform float billow = 40.0;
uniform float billow_height = 30.0;
// Broad heaps: size (m) and relief (m, centred on deck_y).
uniform float heap_size = 900.0;
uniform float heap_height = 24.0;
// Share of the deck at full height; below 1 lanes and holes sink `gap_depth` m into lower cloud.
uniform float coverage = 0.85;
uniform float gap_depth = 45.0;
// 0..1 how much the domes swell and shrink over time.
uniform float evolve = 0.12;
uniform vec2 scroll = vec2(0.0);
uniform float evo_time = 0.0;
// Strength of the per-pixel small puffs and fine texture.
uniform float detail = 1.0;
// 0..1 self-shadowing of the deck (domes shade the hollows behind them from a low sun).
uniform float shadows = 1.0;

uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);      // toward the light
uniform vec3 sun_color : source_color = vec3(1.0);
uniform float sun_tint = 0.5;
uniform vec3 lit_color : source_color = vec3(1.0, 0.97, 0.93);
uniform vec3 shadow_color : source_color = vec3(0.33, 0.37, 0.54);
uniform vec3 hollow_color : source_color = vec3(0.28, 0.3, 0.42);
uniform float energy = 2.2;
uniform float wrap = 0.45;
uniform float sky_fill = 0.25;
uniform float silver = 1.2;
uniform float glow = 0.35;

uniform float fog_density = 0.0;
// Extra fog optical depth reached at the rim (cubic ramp with distance).
uniform float horizon_haze = 2.5;
uniform vec3 horizon_color : source_color = vec3(0.78, 0.82, 0.9);
// tan of the angle above the eye line the far rim reaches (0.017 = 1 degree).
uniform float rim_rise = 0.0105;

varying vec3 v_wp;
varying vec3 v_n;
varying float v_ao;
varying float v_hz;
varying float v_fine;
varying float v_sun;

float hash12(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

vec3 hash32(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yxz + 33.33);
	return fract((p3.xxy + p3.yzz) * p3.zyx);
}

// value noise 0..1 with its gradient (x: value, yz: d/dp)
vec3 vnoised(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	vec2 du = 6.0 * f * (1.0 - f);
	float a = hash12(i);
	float b = hash12(i + vec2(1.0, 0.0));
	float c = hash12(i + vec2(0.0, 1.0));
	float d = hash12(i + vec2(1.0, 1.0));
	float k = a - b - c + d;
	return vec3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, du * (vec2(b - a, c - a) + k * u.yx));
}

// Jittered sphere caps (p in cell units), joined by a smooth max. Returns (height, gradient) in cell
// units; height 0..~rmax. `t` swells each cap slowly on its own phase.
vec3 caps(vec2 p, float t, float rmin, float rmax, float soft) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	// a floor, so cells a small cap leaves uncovered are shallow creases, not pits
	float h = 0.15 * rmax;
	vec2 g = vec2(0.0);
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 o = vec2(float(x), float(y));
			vec3 r = hash32(i + o);
			vec2 c = o + 0.15 + 0.7 * r.xy;
			float R = mix(rmin, rmax, r.z) * (1.0 + evolve * sin(t * (0.6 + 0.8 * r.x) + 6.283 * r.y));
			vec2 d = f - c;
			float v = R * R - dot(d, d);
			if (v > 0.0) {
				// a sphere cap (crisp puff) blended toward a smooth bump (no steep rim) by `soft`
				float q = 1.0 - v / (R * R);
				float hs = sqrt(v);
				float hc = mix(hs, R * (1.0 - q) * (1.0 - q), soft);
				vec2 gc = mix(-d / max(hs, 0.4), -4.0 * d * (1.0 - q) / R, soft);
				float s = clamp(0.5 + 0.5 * (hc - h) / 0.25, 0.0, 1.0);
				h = mix(h, hc, s) + 0.25 * s * (1.0 - s);
				g = mix(g, gc, s);
			}
		}
	}
	return vec3(h, g);
}

float fade_for(float spacing, float cell) {
	return 1.0 - smoothstep(cell * 0.2, cell * 0.5, spacing);
}

// Deck height (m above deck_y) and its gradient at world xz. `spacing` = grid spacing there (m).
// ao: 0 deep in a hollow .. 1 on a top.
vec3 deck(vec2 xz, float spacing, out float ao) {
	// heaps
	vec2 q = (xz - scroll * 0.7) / heap_size;
	vec3 s1 = vnoised(q);
	vec3 s2 = vnoised(q * 2.03 + vec2(5.2, 1.7));
	vec3 sw = s1 * 0.65 + vec3(s2.x, s2.yz * 2.03) * 0.35;
	sw.yz /= heap_size;
	// giant domes (the rounded heaps that still read at the horizon)
	float cg = heap_size * 0.5;
	vec3 gi = caps((xz - scroll * 0.75) / cg + vec2(7.3, 2.9), evo_time * 0.02, 0.55, 0.85, 0.5) / 0.85;
	gi.yz /= cg;
	gi *= fade_for(spacing, cg);
	sw = sw * 0.5 + gi * 0.5;
	// gaps (a separate, larger noise)
	vec3 gn = vnoised((xz - scroll * 0.85) / (heap_size * 1.3) + vec2(11.3, 4.1));
	float th = mix(0.8, 0.12, clamp(coverage, 0.0, 1.0));
	float ge = smoothstep(th - 0.08, th + 0.08, gn.x);
	float gd = (gn.x > th - 0.08 && gn.x < th + 0.08) ? 6.0 * (gn.x - th + 0.08) / 0.16 * (1.0 - (gn.x - th + 0.08) / 0.16) / 0.16 : 0.0;
	vec2 gg = gd * gn.yz / (heap_size * 1.3);
	// domes
	float cb = billow * 3.4;
	vec3 big = caps((xz - scroll) / cb, evo_time * 0.04, 0.5, 0.85, 0.3) / 0.85;
	big.yz /= cb;
	vec3 mid = caps((xz - scroll * 1.05) / billow + vec2(3.1, 7.7), evo_time * 0.07, 0.42, 0.85, 0.2) / 0.85;
	mid.yz /= billow;
	big *= fade_for(spacing, cb);
	mid *= fade_for(spacing, billow);
	// middle puffs heap up on the big domes; heaps raise both (taller in the high parts)
	float big_h = billow_height;
	float mid_h = billow * 0.45;
	float pm = 0.5 + 0.5 * big.x;
	vec3 dome = big * big_h + vec3(mid.x * pm, mid.yz * pm + mid.x * 0.5 * big.yz) * mid_h;
	float m = 0.6 + 0.6 * sw.x;
	vec3 hd = vec3(dome.x * m, dome.yz * m + dome.x * 0.6 * sw.yz);
	float dn = hd.x / (big_h + mid_h);
	hd.x -= 0.5 * big_h + 0.4 * mid_h;
	vec3 hh = vec3(sw.x - 0.5, sw.yz) * heap_height;
	float gk = mix(0.35, 1.0, ge);
	vec3 h = vec3(hd.x * gk, hd.yz * gk + hd.x * 0.65 * gg) + hh;
	h.x -= gap_depth * (1.0 - ge);
	h.yz += gap_depth * gg;
	ao = clamp(0.1 + 0.8 * dn + 0.15 * sw.x, 0.0, 1.0) * mix(0.25, 1.0, ge);
	return h;
}

void vertex() {
	vec2 base = floor(CAMERA_POSITION_WORLD.xz / snap + 0.5) * snap;
	float r = length(VERTEX.xz);
	vec3 wp = vec3(base.x + VERTEX.x, deck_y, base.y + VERTEX.z);
	// grid spacing here (as CloudSea.ring_step())
	float spacing = max(r * 6.2832 / segments, 1.0) * max(1.0, sqrt(r / 400.0));
	float ao;
	vec3 h = deck(wp.xz, spacing, ao);
	// self-shadow: is the deck toward the sun higher than the sun's ray from here? (one sample)
	v_sun = 1.0;
	vec2 lxz = sun_dir.xz;
	float ll = length(lxz);
	if (sun_dir.y <= 0.0) {
		v_sun = 0.0;
	} else if (ll > 0.02 && shadows > 0.0) {
		float tan_e = sun_dir.y / ll;
		lxz /= ll;
		float dd = billow * 0.8;
		float a2;
		vec3 h2 = deck(wp.xz + lxz * dd, spacing, a2);
		float occ = (h2.x - (h.x + tan_e * dd)) / (billow_height * 0.6);
		v_sun = 1.0 - clamp(occ, 0.0, 1.0);
		v_sun = mix(1.0, v_sun, shadows);
	}
	// small puffs: near the camera only, where the grid is fine enough (1-3 m) to carry them
	float cs = billow * 0.3;
	float fs = fade_for(spacing, cs);
	if (fs > 0.0 && detail > 0.0) {
		vec3 sm = caps((wp.xz - scroll * 1.1) / cs + vec2(1.3, 9.1), evo_time * 0.11, 0.45, 0.8, 0.6) / 0.8;
		float k = billow * 0.15 * fs * detail * mix(0.5, 1.0, ao);
		h += vec3(sm.x, sm.yz / cs) * k;
		ao = clamp(ao + (sm.x - 0.5) * 0.25 * fs * detail, 0.0, 1.0);
	}
	wp.y += h.x;
	// the rim rises to (just above) the eye line, so the deck always meets the sky's horizon and covers
	// a photographed sky's grey horizon row with far cloud banks
	float rim = smoothstep(radius * 0.86, radius, r);
	wp.y = mix(wp.y, max(wp.y, CAMERA_POSITION_WORLD.y + rim_rise * radius), rim);
	v_wp = wp;
	v_n = normalize(vec3(-h.y, 1.0, -h.z));
	v_ao = ao;
	v_fine = spacing;
	vec3 vv = (VIEW_MATRIX * vec4(wp, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(vv, 1.0);
	float dist = length(vv);
	float dr = dist / radius;
	float extra = horizon_haze * dr * dr * dr;
	v_hz = 0.0;
	if (fog_density > 1e-6) {
		float tau = fog_density * dist;
		VERTEX = vv * min((tau + extra) / max(tau, 1e-5), 60.0);
	} else {
		VERTEX = vv;
		v_hz = 1.0 - exp(-extra);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(v_n, 0.0)).xyz);
}

void fragment() {
	vec3 n = normalize(v_n);
	float foot = length(fwidth(v_wp));
	float ao = v_ao;
	if (detail > 0.0) {
		// fine fluff
		float cf = billow * 0.07;
		float ff = (1.0 - smoothstep(cf * 0.05, cf * 0.2, foot)) * detail;
		if (ff > 0.0) {
			vec3 a = vnoised((v_wp.xz - scroll * 1.15) / cf);
			vec3 b = vnoised((v_wp.xz - scroll * 1.15) / (cf * 0.43) + 3.7);
			vec2 g = (a.yz / cf + b.yz / (cf * 0.43) * 0.5) * cf * 0.2;
			n = normalize(n + vec3(-g.x, 0.0, -g.y) * ff);
		}
	}
	// far out the grid can't carry the big domes: keep them as shading (normal only)
	float rr = length(v_wp.xz - CAMERA_POSITION_WORLD.xz);
	float cb = billow * 3.4;
	float far_w = 1.0 - fade_for(max(rr * 6.2832 / segments, 1.0) * max(1.0, sqrt(rr / 400.0)), cb);
	if (far_w > 0.01) {
		vec3 big = caps((v_wp.xz - scroll) / cb, evo_time * 0.04, 0.5, 0.85, 0.3) / 0.85;
		vec2 g = big.yz / cb * billow_height * far_w;
		n = normalize(n + vec3(-g.x, 0.0, -g.y));
		ao = mix(ao, clamp(ao * (0.6 + 0.6 * big.x), 0.0, 1.0), far_w);
	}
	vec3 V = normalize(CAMERA_POSITION_WORLD - v_wp);
	vec3 L = normalize(sun_dir);
	vec3 sunc = mix(vec3(1.0), sun_color, sun_tint);
	float ndl = dot(n, L);
	float diff = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	// light scattered on inside the cloud: shadowed hollows keep some sun
	diff *= mix(0.55, 1.0, ao) * mix(0.3, 1.0, v_sun);
	vec3 amb = mix(hollow_color, shadow_color, smoothstep(0.0, 0.9, ao));
	amb *= 1.0 + sky_fill * (n.y - 0.5);
	// exposure: a high sun would burn the deck to white and a low one leave it grey, so the sunlit
	// term is partly normalised by how much sun a flat top gets
	float top = clamp((L.y + wrap) / (1.0 + wrap), 0.05, 1.0);
	float ex = energy * pow(0.4 / max(top, 0.3), 0.6);
	vec3 col = amb + lit_color * sunc * diff * ex;
	// toward the sun: silver rims on the puffs' edges, and a general forward glow
	float toward = max(dot(-V, L), 0.0);
	float rim = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 3.0);
	col += lit_color * sunc * (silver * rim * pow(toward, 3.0) + glow * pow(toward, 10.0)) * ex;
	col = mix(col, horizon_color, v_hz);
	ALBEDO = col;
}
