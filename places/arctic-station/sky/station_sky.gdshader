// Arctic Station copy (2026-12-10, task Q) of core/look/polar_sky.gdshader, plus `radiance_gain`: the
// station's storm sky is darker to look at than the core looks, but interiors are lit and reflect from the
// radiance cubemap, so the cubemap pass keeps the old brightness (gain = old sky / new sky). Without it
// the library and its centre read ~12/255 darker.
// Polar sky for the polar_* looks and core/kit/weather.gd (which lerps these uniforms between states).
// Gradient dome + sun/moon disc and halo from the first DirectionalLight3D, an optional flat cloud
// deck, hashed stars and a faint static aurora. No TIME, so the radiance map only re-renders when a
// uniform changes (i.e. during a weather transition), never every frame.
shader_type sky;

uniform vec3 top_color : source_color = vec3(0.35, 0.5, 0.75);
uniform vec3 horizon_color : source_color = vec3(0.85, 0.88, 0.92);
uniform vec3 ground_color : source_color = vec3(0.8, 0.82, 0.86);
// Larger = the pale horizon band hugs the horizon more tightly.
uniform float horizon_sharpness : hint_range(0.1, 8.0) = 2.0;
// Brightness multiplier for the whole dome (HDR; ambient light comes from this).
uniform float energy : hint_range(0.0, 8.0) = 1.0;
uniform float radiance_gain : hint_range(0.0, 8.0) = 1.0;
// Sun/moon: disc brightness, halo brightness and halo tightness.
uniform float sun_disc : hint_range(0.0, 200.0) = 30.0;
uniform float sun_halo : hint_range(0.0, 4.0) = 0.4;
uniform float sun_halo_power : hint_range(1.0, 2000.0) = 60.0;
// A broad warm glow along the horizon under a low sun.
uniform vec3 sun_horizon_tint : source_color = vec3(1.0, 0.85, 0.7);
uniform float sun_horizon_glow : hint_range(0.0, 2.0) = 0.3;
// Flat overcast deck: 0 = clear, 1 = sky fully covered by soft grey cloud.
uniform float cloud_cover : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cloud_color : source_color = vec3(0.75, 0.77, 0.8);
uniform float stars : hint_range(0.0, 4.0) = 0.0;
uniform float aurora : hint_range(0.0, 2.0) = 0.0;
uniform vec3 aurora_color : source_color = vec3(0.35, 0.95, 0.65);

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash13(vec3(i, 1.7));
	float b = hash13(vec3(i + vec2(1.0, 0.0), 1.7));
	float c = hash13(vec3(i + vec2(0.0, 1.0), 1.7));
	float d = hash13(vec3(i + vec2(1.0, 1.0), 1.7));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
	float s = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		s += a * vnoise(p);
		p = p * 2.03 + vec2(17.1, 9.4);
		a *= 0.5;
	}
	return s;
}

void sky() {
	vec3 d = EYEDIR;
	float up = max(d.y, 0.0);
	float t = 1.0 - pow(1.0 - up, horizon_sharpness);
	vec3 col = mix(horizon_color, top_color, t);
	// below the horizon: ground colour (normally hidden by the snowfield and fog)
	col = mix(col, ground_color, smoothstep(0.0, 0.08, -d.y));

	if (LIGHT0_ENABLED) {
		vec3 L = LIGHT0_DIRECTION;
		float c = max(dot(d, L), 0.0);
		float sun_up = clamp(L.y * 4.0 + 0.3, 0.0, 1.0);
		// low-sun glow spread along the horizon on the sun's side
		float az = max(dot(normalize(d.xz + 1e-4), normalize(L.xz + 1e-4)), 0.0);
		float band = exp(-abs(d.y) * 9.0);
		col += sun_horizon_tint * sun_horizon_glow * band * az * az * (1.0 - cloud_cover * 0.8);
		col += LIGHT0_COLOR * sun_halo * pow(c, sun_halo_power) * sun_up;
		float disc = smoothstep(cos(max(LIGHT0_SIZE, 0.004) * 0.5), cos(max(LIGHT0_SIZE, 0.004) * 0.45), c);
		col += LIGHT0_COLOR * sun_disc * disc * (1.0 - cloud_cover) * sun_up;
	}

	if (!AT_CUBEMAP_PASS) {
		vec2 dome = d.xz / (up + 0.12);
		if (cloud_cover > 0.001) {
			float n = fbm(dome * 0.9 + vec2(3.0, 1.0));
			float patchy = smoothstep(0.25, 0.75, n);
			vec3 cc = cloud_color * (0.92 + 0.16 * patchy);
			col = mix(col, cc, cloud_cover * smoothstep(-0.02, 0.15, d.y));
		}
		if (stars > 0.001 && d.y > 0.0) {
			vec3 p = d * 170.0;
			vec3 cell = floor(p);
			float h = hash13(cell);
			if (h > 0.965) {
				vec3 sp = cell + vec3(hash13(cell + 1.3), hash13(cell + 2.7), hash13(cell + 5.1)) * 0.6 + 0.2;
				float r = length(p - sp);
				float b = pow((h - 0.965) / 0.035, 6.0) * 3.0 + 0.15;
				col += vec3(0.85, 0.9, 1.0) * stars * b * (1.0 - smoothstep(0.0, 0.32, r)) * smoothstep(0.0, 0.15, d.y) * (1.0 - cloud_cover);
			}
		}
		if (aurora > 0.001 && d.y > 0.02) {
			// faint curtains: a wandering ribbon (centre elevation varies across the sky), fine
			// vertical rays, and big gaps so it never fills the sky. Direction-based noise: no seams.
			vec2 u = normalize(d.xz + 1e-5);
			float el = d.y;
			float centre = 0.25 + 0.2 * (fbm(u * 1.6 + vec2(4.0, 1.0)) - 0.5);
			float a0 = (el - centre) / 0.07;
			float a1 = (el - centre - 0.12) / 0.12;
			float shape = exp(-a0 * a0) + 0.6 * exp(-a1 * a1) * smoothstep(centre, centre + 0.05, el);
			float rays = 0.5 + 0.5 * vnoise(u * 90.0 + vec2(el * 3.0, 0.0));
			float presence = smoothstep(0.45, 0.7, fbm(u * 1.1 + vec2(9.0, 3.0)));
			vec3 ac = mix(aurora_color, vec3(0.4, 0.45, 0.9), smoothstep(centre, centre + 0.2, el));
			col += ac * aurora * shape * rays * presence * 0.12 * smoothstep(0.02, 0.12, el) * (1.0 - cloud_cover);
		}
	}
	COLOR = col * energy * (AT_CUBEMAP_PASS ? radiance_gain : 1.0);
}
