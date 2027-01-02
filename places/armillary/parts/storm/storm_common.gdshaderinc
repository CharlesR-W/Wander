// Shared by the storm's shaders. World frame = the ship's: +x is ahead, wind and rain come from +x,
// the ground and the cloud slide toward -x. storm.gd sets every uniform here each frame.
uniform vec4 flash_pos[3];      // xyz world, w = energy now
uniform vec3 flash_tint = vec3(0.72, 0.8, 1.0);
uniform float flash_gain = 1.0;
uniform vec3 moon_dir = vec3(0.6, 0.45, -0.66);   // toward the moon
uniform vec3 moon_col = vec3(0.16, 0.2, 0.26);
uniform vec3 sky_top = vec3(0.007, 0.011, 0.018);
uniform vec3 sky_low = vec3(0.022, 0.033, 0.047);
uniform vec3 glow_col = vec3(0.035, 0.047, 0.056);  // faint light low on the horizon round glow_dir
uniform vec3 glow_dir = vec3(0.42, 0.0, -0.9);

const float FLASH_R = 900.0;    // metres at which a flash has fallen to half

vec3 horizon_colour(vec3 d) {
	vec2 g = normalize(d.xz + vec2(1e-5)); float a = max(dot(g, normalize(glow_dir.xz)), 0.0);
	return sky_low + glow_col * a * a * a;
}
vec3 flash_at(vec3 p) {         // light arriving at p from every flash, no direction
	float e = 0.0;
	for (int i = 0; i < 3; i++) { vec3 v = flash_pos[i].xyz - p; e += flash_pos[i].w / (1.0 + dot(v, v) / (FLASH_R * FLASH_R)); }
	return flash_tint * e * flash_gain;
}
// Reflection probes render square faces; the player's view never is. The cloud pass and rain skip probes.
bool in_probe(vec2 viewport) { return abs(viewport.x - viewport.y) < 0.5; }
