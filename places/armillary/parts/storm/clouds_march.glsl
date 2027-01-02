#[compute]
#version 450
// All the air between the eye and what it sees: haze, valley mist, cloud below, scud through the ship,
// the overcast above. Marches one ray per 2x2 pixels as far as the depth buffer says; clouds_mix.glsl then
// lays it over the picture at full size. Run by clouds.gd before anything transparent is drawn.
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0, std140) uniform U {
	mat4 cam; vec4 inv_proj; vec4 depth_k; vec4 cover;     // depth_k: proj[3][2], proj[2][2], steps, haze
	vec4 off_field4, off_base4, off_fine4, off_wisp4;
	vec4 flash_pos[3]; vec4 flash4; vec4 moon_dir4; vec4 moon_col4; vec4 sky_low4; vec4 glow_col4; vec4 glow_dir4;
	vec4 sizes;                                            // full xy, half xy
};
layout(set = 0, binding = 1) uniform sampler2D depth_tex;
layout(set = 0, binding = 2) uniform sampler3D noise_tex;
layout(set = 0, binding = 3, rgba16f) uniform restrict writeonly image2D out_air;    // light added, share let through
layout(set = 0, binding = 4, r32f) uniform restrict writeonly image2D out_z;
#define off_field off_field4.xyz
#define off_base off_base4.xyz
#define off_fine off_fine4.xyz
#define off_wisp off_wisp4.xyz
#define below cover.x
#define around cover.y
#define above cover.z
#define haze depth_k.w
#define steps int(depth_k.z)
#define moon_dir moon_dir4.xyz
#define moon_col moon_col4.xyz
#define sky_low sky_low4.xyz
#define glow_col glow_col4.xyz
#define glow_dir glow_dir4.xyz
#define flash_tint flash4.xyz
#define flash_gain flash4.w
const float FLASH_R = 900.0, start_m = 24.0;
const float FIELD = 15000.0, BASE = 3300.0, FINE = 760.0, WISP = 170.0, FAR = 42000.0;
// ground.gdshader writes depth near/2d; the ship writes the usual value. Nothing of the ship is past 1000 m.
float view_z(float z) { return z < 1e-8 ? 1e6 : (z < depth_k.x * 0.00072 ? depth_k.x * 0.5 / z : depth_k.x / (z + depth_k.y)); }
vec3 horizon_colour(vec3 d) {
	vec2 g = normalize(d.xz + vec2(1e-5)); float a = max(dot(g, normalize(glow_dir.xz)), 0.0);
	return sky_low + glow_col * a * a * a;
}
vec3 turn(vec3 p, float c, float s) { return vec3(c * p.x - s * p.z, p.y, s * p.x + c * p.z); }

// extinction per metre
float cloud(vec3 p, float stp, bool fine) {
	float h = p.y, lod = log2(max(stp, 1.0));
	float lo = smoothstep(-1650.0, -1250.0, h) * (1.0 - smoothstep(-900.0, -520.0, h));
	float mid = smoothstep(-420.0, -120.0, h) * (1.0 - smoothstep(160.0, 420.0, h));
	float hi = smoothstep(330.0, 620.0, h) * (1.0 - smoothstep(1500.0, 2300.0, h));
	float f = textureLod(noise_tex, turn(p, 0.955, 0.296) * vec3(1.0, 2.0, 1.0) / FIELD + off_field, lod - 6.8).a - 0.5;
	float cov = lo * (below + f * 0.75) + mid * (around + f * 0.35) + hi * (above + f * 0.45);
	if (cov < 0.02) return 0.0;
	float b = textureLod(noise_tex, turn(p, 0.974, -0.225) * vec3(1.0, 1.9, 1.0) / BASE + off_base, lod - 5.2).r;
	float d = b - (1.0 - cov);
	if (d < -0.02) return 0.0;
	float e = 0.5;
	if (fine) {
		e = textureLod(noise_tex, turn(p, 0.98, 0.199) * vec3(1.0, 1.5, 1.0) / FINE + off_fine, lod - 3.4).g;
		if (stp < 60.0) e = mix(e, textureLod(noise_tex, p * vec3(0.6, 1.3, 1.0) / WISP + off_wisp, lod - 0.41).b, 0.45 * (1.0 - stp / 60.0));
	}
	d = clamp((d - (1.0 - e) * 0.38) * 4.5, 0.0, 1.0);
	return d * (lo * 0.0045 + mid * 0.006 + hi * 0.005);
}
// inside cloud light dies off faster than in the open, so a flash is a glowing core with dark round it
vec3 flash_in(vec3 p) {
	float e = 0.0;
	for (int i = 0; i < 3; i++) if (flash_pos[i].w > 0.001) {
		vec3 v = flash_pos[i].xyz - p; float d2 = dot(v, v) / (FLASH_R * FLASH_R);
		e += flash_pos[i].w * (0.03 / (1.0 + d2 * 0.05) + 1.5 / ((1.0 + d2) * (1.0 + d2 * 0.6)));
	}
	return flash_tint * e * flash_gain;
}
float phase(float c, float g) { float q = 1.0 + g * g - 2.0 * g * c; return (1.0 - g * g) / (q * sqrt(q)); }

void main() {
	ivec2 h = ivec2(gl_GlobalInvocationID.xy), full = ivec2(sizes.xy);
	if (any(greaterThanEqual(h, ivec2(sizes.zw)))) return;
	// nearest and farthest of the four pixels in turn, so both sides of every edge have rays to borrow from
	float z0 = 1e9, z1 = 0.0;
	for (int i = 0; i < 4; i++) { float v = view_z(texelFetch(depth_tex, min(h * 2 + ivec2(i & 1, i >> 1), full - 1), 0).r); z0 = min(z0, v); z1 = max(z1, v); }
	float vz = ((h.x + h.y) & 1) == 0 ? z0 : z1;
	vec2 ndc = (vec2(h * 2) + 1.0) / sizes.xy * 2.0 - 1.0;
	vec3 ray = mat3(cam) * vec3((ndc.x + inv_proj.z) * inv_proj.x, (-ndc.y + inv_proj.w) * inv_proj.y, -1.0);
	float len = length(ray), dist = min(vz * len, FAR * 1.4);
	vec3 d = ray / len, o = cam[3].xyz, md = normalize(moon_dir);
	float mu = dot(d, md);
	float ph = 0.55 * phase(mu, 0.72) + 0.45 * phase(mu, -0.15);
	vec3 hz = horizon_colour(d);
	float tend = min(dist, FAR), q = pow(FAR / start_m, 1.0 / float(steps));
	float j = fract(52.9829189 * fract(dot(vec2(h), vec2(0.06711056, 0.00583715))));
	float a = start_m, T = 1.0; vec3 C = vec3(0.0);
	float jit = pow(q, j * 0.16 - 0.08);
	for (int i = 0; i < steps; i++) {
		float e = a * q; if (i == 0) e *= jit;
		if (i > 0) e = start_m * pow(q, float(i + 1)) * jit;
		float t1 = min(e, tend), dl = t1 - a; if (dl <= 0.0) break;
		vec3 p = o + d * (a + dl * 0.5);
		float s = cloud(p, dl, true) * smoothstep(0.0, 60.0, a - start_m + dl);
		// haze thickens toward the valleys
		float sh = haze * (1.0 / 16000.0 + exp(-max(p.y + 2250.0, 0.0) / 330.0) / 2600.0) * (1.0 - smoothstep(600.0, 2600.0, p.y));
		vec3 fl = flash_in(p);
		vec3 src = hz * 0.9 * sh;
		src += fl * 0.10 * sh;
		if (s > 0.0) {
			float sm = cloud(p + md * (90.0 + dl * 0.35), dl * 1.5 + 60.0, false);
			float shade = exp(-sm * 420.0) * mix(0.35, 1.0, exp(-s * 130.0));
			if (fl.b > 0.02) {       // while it lasts, the nearest flash throws shadow through the cloud too
				vec3 v = flash_pos[0].xyz - p; float w = flash_pos[0].w;
				if (flash_pos[1].w > w) { v = flash_pos[1].xyz - p; w = flash_pos[1].w; }
				if (flash_pos[2].w > w) v = flash_pos[2].xyz - p;
				float fs = cloud(p + normalize(v) * min(length(v), 110.0 + dl * 0.4), dl * 1.5 + 60.0, false);
				fl *= mix(0.25, 1.5, exp(-fs * 380.0));
			}
			float up = clamp((p.y + 1300.0) / 2600.0, 0.0, 1.0);
			vec3 amb = mix(sky_low * 0.62, sky_low * 1.0, up) * mix(1.0, 0.55, clamp(s * 190.0, 0.0, 1.0));
			src += s * (amb + moon_col * ph * shade * 0.34 + fl * mix(0.55, 0.25, clamp(s * 170.0, 0.0, 1.0)));
		}
		float st = s + sh, tr = exp(-st * dl);
		C += T * src / max(st, 1e-7) * (1.0 - tr);
		T *= tr; a = t1;
		if (T < 0.01) break;
	}
	imageStore(out_air, h, vec4(C, T)); imageStore(out_z, h, vec4(vz));
}
