// Vista sky for the vista_* environment presets (assets/shared/environments/vista_*.tscn) and any
// Weather look. Two sources, mixed by `pano_mix`:
//  - a photographed sky panorama (equirectangular HDR, e.g. a Poly Haven "puresky"), turned so that
//    its sun sits exactly behind the scene's DirectionalLight3D (`pano_sun_u` = the sun's column in the
//    image, 0..1): the light, the shadows and the photographed sun always agree, whatever the look's
//    sun_rotation or the place's Weather.sun_azimuth. Below the horizon the image is replaced by its
//    own horizon row fading to `ground_color` (land and sea cover it; ambient light from below is
//    the ground's colour, not the photographer's tripod).
//  - a procedural dome (as polar_sky): gradient, sun or moon disc and halo, warm horizon glow, a
//    lit cloud layer (`clouds`; silver edges toward the light, dark bases) and stars.
// No TIME, so the radiance map only re-renders when a uniform changes (Weather transitions), and the
// whole sky costs a texture read or a few noise octaves per sky pixel.
shader_type sky;

group_uniforms panorama;
uniform sampler2D panorama : filter_linear, repeat_enable, hint_default_black;
// 0 = procedural dome only, 1 = the panorama above the horizon.
uniform float pano_mix : hint_range(0.0, 1.0) = 0.0;
uniform float pano_energy : hint_range(0.0, 8.0) = 1.0;
// Column (0..1) of the sun in the image; with pano_follow_sun the image turns to put it behind LIGHT0.
uniform float pano_sun_u : hint_range(0.0, 1.0) = 0.5;
uniform bool pano_follow_sun = true;
// Degrees, when not following the sun (or with no light).
uniform float pano_rotation = 0.0;
// Brightest value kept from the image, hue preserved (the photographed sun is ~1e4; the
// DirectionalLight does the sun). Lower it to tame a glaring horizon under a low sun.
uniform float pano_clamp : hint_range(1.0, 200.0) = 12.0;
uniform float pano_saturation : hint_range(0.0, 2.0) = 1.0;
uniform vec3 pano_tint : source_color = vec3(1.0);
// Degrees above the horizon below which the image is replaced by its own horizon row (hides the
// photographed horizon line, haze or tripod shadow).
uniform float pano_horizon_deg : hint_range(0.0, 10.0) = 1.0;
group_uniforms;

group_uniforms dome;
uniform vec3 top_color : source_color = vec3(0.3, 0.45, 0.72);
uniform vec3 horizon_color : source_color = vec3(0.78, 0.84, 0.9);
uniform vec3 ground_color : source_color = vec3(0.3, 0.32, 0.3);
uniform float horizon_sharpness : hint_range(0.1, 8.0) = 2.0;
uniform float energy : hint_range(0.0, 8.0) = 1.0;
group_uniforms;

group_uniforms sun_and_moon;
uniform float sun_disc : hint_range(0.0, 200.0) = 30.0;
uniform float sun_halo : hint_range(0.0, 4.0) = 0.4;
uniform float sun_halo_power : hint_range(1.0, 2000.0) = 60.0;
// A wide soft glow around the light (sky brightening toward the sun; under a moon, its glow in haze).
uniform float sun_glow : hint_range(0.0, 4.0) = 0.0;
uniform float sun_glow_power : hint_range(1.0, 64.0) = 6.0;
uniform vec3 sun_horizon_tint : source_color = vec3(1.0, 0.85, 0.7);
uniform float sun_horizon_glow : hint_range(0.0, 2.0) = 0.3;
// > 0 mottles the disc like the moon's maria and gives it a hard edge.
uniform float moon : hint_range(0.0, 1.0) = 0.0;
// Disc size multiplier over the light's angular size (a moon reads better a little large).
uniform float disc_scale : hint_range(0.5, 8.0) = 1.0;
group_uniforms;

group_uniforms clouds;
// Coverage 0..1 of a lit cloud layer drawn on the dome (on top of the panorama too).
uniform float clouds : hint_range(0.0, 1.0) = 0.0;
uniform vec3 cloud_lit : source_color = vec3(0.95, 0.93, 0.9);
uniform vec3 cloud_shade : source_color = vec3(0.45, 0.48, 0.55);
// Size of the cloud features (larger = bigger clouds) and how soft their edges are.
uniform float cloud_scale : hint_range(0.1, 8.0) = 1.0;
uniform float cloud_softness : hint_range(0.01, 1.0) = 0.25;
// Stretch along a wind direction (radians about +Y) for streaky stratus/cirrus.
uniform float cloud_stretch : hint_range(1.0, 6.0) = 1.0;
uniform float cloud_wind_angle = 0.0;
uniform vec2 cloud_offset = vec2(0.0);
// How much a cloud in front of the light glows (silver lining) and how far that reaches.
uniform float cloud_silver : hint_range(0.0, 8.0) = 1.5;
uniform float stars : hint_range(0.0, 4.0) = 0.0;
group_uniforms;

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

float fbm(vec2 p, int octaves) {
	float s = 0.0;
	float a = 0.5;
	for (int i = 0; i < octaves; i++) {
		s += a * vnoise(p);
		p = p * 2.03 + vec2(17.1, 9.4);
		a *= 0.5;
	}
	return s;
}

vec3 saturate_col(vec3 c, float s) {
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	return max(mix(vec3(l), c, s), vec3(0.0));
}

// Azimuth of a direction, radians: 0 = -Z, +pi/2 = +X (clockwise from above, as Treeline/FarLand).
float azimuth(vec3 d) {
	return atan(d.x, -d.z);
}

vec3 pano_sample(vec3 d, bool cube) {
	float rot = radians(pano_rotation) / (2.0 * PI);
	float u0 = azimuth(d) / (2.0 * PI);
	float u;
	if (pano_follow_sun && LIGHT0_ENABLED) {
		u = u0 - azimuth(LIGHT0_DIRECTION) / (2.0 * PI) + pano_sun_u;
	} else {
		u = u0 + 0.5 + rot;
	}
	float el = asin(clamp(d.y, -1.0, 1.0));
	float el_min = radians(pano_horizon_deg);
	float v = 0.5 - max(el, el_min) / PI;
	// explicit LOD: no mip seam where u wraps; a blurrier read for the radiance cubemap
	vec3 c = textureLod(panorama, vec2(fract(u), v), cube ? 2.0 : 0.0).rgb;
	c *= pano_energy;
	// hue-preserving clamp: scale the brightest channel down to pano_clamp
	c *= min(1.0, pano_clamp / max(max(c.r, max(c.g, c.b)), 1e-4));
	return saturate_col(c, pano_saturation) * pano_tint;
}

void sky() {
	vec3 d = EYEDIR;
	bool cube = AT_CUBEMAP_PASS;
	float up = max(d.y, 0.0);
	float t = 1.0 - pow(1.0 - up, horizon_sharpness);
	vec3 col = mix(horizon_color, top_color, t) * energy;

	if (pano_mix > 0.001) {
		col = mix(col, pano_sample(d, cube), pano_mix);
	}
	// below the horizon: the horizon colour (or the image's horizon row) fading to the ground colour
	col = mix(col, ground_color * energy, smoothstep(0.0, 0.1, -d.y));

	float light_vis = 1.0;
	if (!cube && clouds > 0.001 && d.y > -0.02) {
		// a flat deck seen in perspective; features shrink toward the horizon
		vec2 dome = d.xz / (up + 0.1);
		float ca = cos(cloud_wind_angle), sa = sin(cloud_wind_angle);
		vec2 q = vec2(ca * dome.x - sa * dome.y, sa * dome.x + ca * dome.y);
		q.x /= cloud_stretch;
		q = q / cloud_scale + cloud_offset;
		float n = fbm(q * 0.8, 5);
		float cov = clamp(clouds, 0.0, 1.0);
		float th = mix(0.72, 0.18, cov);
		float dens = smoothstep(th - cloud_softness * 0.5, th + cloud_softness * 0.5, n);
		// self-shadow: sample a step toward the light; thicker toward the light = darker base
		vec3 lit = cloud_lit;
		float silver = 0.0;
		if (LIGHT0_ENABLED) {
			vec3 L = LIGHT0_DIRECTION;
			vec2 lstep = normalize(L.xz + 1e-4) * 0.12;
			vec2 lq = vec2(ca * lstep.x - sa * lstep.y, sa * lstep.x + ca * lstep.y);
			lq.x /= cloud_stretch;
			float n2 = fbm((q + lq / cloud_scale) * 0.8, 3);
			float shade = clamp((n2 - n) * 4.0 + 0.5, 0.0, 1.0);
			float c = max(dot(d, L), 0.0);
			// thin edges toward the light glow
			silver = cloud_silver * pow(c, 8.0) * (1.0 - dens) * dens * 4.0;
			lit = mix(cloud_lit, cloud_shade, shade * 0.8) * (0.6 + 0.4 * LIGHT0_ENERGY / max(LIGHT0_ENERGY, 1.0));
			lit += LIGHT0_COLOR * silver;
		}
		vec3 cc = mix(cloud_shade, lit, 0.35 + 0.65 * (1.0 - dens * 0.6));
		float fade = smoothstep(-0.02, 0.12, d.y);
		float a = dens * fade;
		col = mix(col, cc * energy, a);
		light_vis = 1.0 - a * 0.9;
	}

	if (LIGHT0_ENABLED) {
		vec3 L = LIGHT0_DIRECTION;
		float c = max(dot(d, L), 0.0);
		float sun_up = clamp(L.y * 4.0 + 0.3, 0.0, 1.0);
		float az = max(dot(normalize(d.xz + 1e-4), normalize(L.xz + 1e-4)), 0.0);
		float band = exp(-abs(d.y) * 9.0);
		col += sun_horizon_tint * sun_horizon_glow * band * az * az;
		col += LIGHT0_COLOR * (sun_halo * pow(c, sun_halo_power) + sun_glow * pow(c, sun_glow_power)) * sun_up;
		float size = max(LIGHT0_SIZE, 0.004) * disc_scale;
		float edge = moon > 0.0 ? 0.49 : 0.45;
		float disc = smoothstep(cos(size * 0.5), cos(size * edge), c);
		if (disc > 0.0 && !cube) {
			float m = 1.0;
			if (moon > 0.0) {
				// maria: noise on the disc's own plane
				vec3 ax = normalize(cross(L, vec3(0.0, 1.0, 0.0)) + 1e-4);
				vec3 ay = cross(ax, L);
				vec2 p = vec2(dot(d - L, ax), dot(d - L, ay)) / (size * 0.5);
				m = mix(1.0, 0.55 + 0.6 * fbm(p * 2.2 + vec2(3.0), 4), moon);
			}
			col += LIGHT0_COLOR * sun_disc * disc * m * light_vis * sun_up;
		}
	}

	if (!cube && stars > 0.001 && d.y > 0.0) {
		vec3 p = d * 170.0;
		vec3 cell = floor(p);
		float h = hash13(cell);
		if (h > 0.965) {
			vec3 sp = cell + vec3(hash13(cell + 1.3), hash13(cell + 2.7), hash13(cell + 5.1)) * 0.6 + 0.2;
			float r = length(p - sp);
			float b = pow((h - 0.965) / 0.035, 6.0) * 3.0 + 0.15;
			col += vec3(0.85, 0.9, 1.0) * stars * b * (1.0 - smoothstep(0.0, 0.32, r)) * smoothstep(0.0, 0.15, d.y) * light_vis;
		}
	}
	COLOR = col;
}
