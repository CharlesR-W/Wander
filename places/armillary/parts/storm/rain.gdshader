// Rain as streaks in a box that wraps round the camera. Every vertex of a streak carries the same random
// seed; the streak is laid along the drop's path relative to the ship, so it is nearly level.
// Lamps light it (light(), after core/look/precip.gdshader): forward scattering, brightest against a lamp.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
#include "storm_common.gdshaderinc"
#include "storm_shelter.gdshaderinc"
uniform vec3 box = vec3(30.0, 16.0, 30.0);
uniform vec3 scroll;            // distance fallen, in boxes
uniform vec3 fall_dir = vec3(-1.0, -0.08, 0.0);
uniform float streak = 1.6;     // metres
uniform float width = 0.004;
uniform float density = 1.0;    // share of drops drawn
uniform float opacity = 0.5;
uniform float near_fade = 0.6;
uniform float self_light = 0.8;
uniform float lamp_scatter = 1.6;
varying float fade;
varying float across;
varying vec3 glow;
void vertex() {
	vec3 cam = CAMERA_POSITION_WORLD, seed = VERTEX;
	float r = fract(dot(seed, vec3(71.3, 37.1, 53.7)));
	vec3 p = cam + (fract(seed + scroll * (0.94 + 0.0 * r) - cam / box) - 0.5) * box;
	vec3 dir = normalize(fall_dir + (vec3(fract(r * 13.0), fract(r * 29.0), fract(r * 47.0)) - 0.5) * vec3(0.0, 0.05, 0.07));
	float len = streak * (0.6 + 0.8 * r);
	vec3 a = p - dir * len * 0.5, b = p + dir * len * 0.5;
	fade = 0.0;
	if (fract(r * 91.7) > density || in_probe(VIEWPORT_SIZE) || sheltered(p) || sheltered(a) || sheltered(b)) {
		POSITION = vec4(2.0, 2.0, 2.0, 1.0);
	} else {
		vec3 e = mix(a, b, UV.y), v = e - cam; float dist = length(v);
		vec3 side = normalize(cross(dir, v));
		float px = 2.0 * dist / (VIEWPORT_SIZE.y * abs(PROJECTION_MATRIX[1][1])) * 1.15;
		float w = max(width, px);
		e += side * (UV.x - 0.5) * 2.0 * w;
		vec3 edge = abs(p - cam) / (box * 0.5);
		fade = opacity * sqrt(width / w) * (1.0 - smoothstep(0.7, 1.0, max(edge.x, max(edge.y, edge.z)))) * smoothstep(near_fade * 0.5, near_fade * 2.0, length(p - cam));
		// end-on streaks would be dots; let them thin out
		fade *= 0.35 + 0.65 * length(cross(dir, normalize(v)));
		across = (UV.x - 0.5) * 2.0;
		vec3 d = normalize(v);
		float m = max(dot(d, normalize(moon_dir)), 0.0);
		glow = (horizon_colour(d) * 1.9 + moon_col * (0.16 + 0.9 * m * m * m * m)) * self_light + flash_at(e) * 0.5;
		POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(e, 1.0));
		VERTEX = (VIEW_MATRIX * vec4(e, 1.0)).xyz; VERTEX = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		NORMAL = -d;
	}
	// the mesh sits at the origin, so model space is world space
	
}
void fragment() {
	ALBEDO = vec3(0.8, 0.86, 0.92);
	EMISSION = glow;
	ALPHA = fade * (1.0 - across * across);
}
void light() {
	float back = clamp(-dot(VIEW, LIGHT), 0.0, 1.0), b2 = back * back;
	if (!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (0.6 + 1.9 * b2 * b2) * lamp_scatter / PI;
}
