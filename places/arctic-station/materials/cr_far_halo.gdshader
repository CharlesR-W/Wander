// cr_far_halo: fr_beacon_halo plus `min_angle` and `ring_dark`: beyond the distance where the quad would subtend less than
// `min_angle` (radians, full width), the quad grows so it keeps that angular size, so a line or outline lamp
// stays a readable dot at 150-300 m (fr_beacon's fixed 2.4 m disc shrinks to a speck). Set `quad_size` to
// the QuadMesh's size. Crossing v2 line lamps, car marker lamps and the base beacon study.
// Glow of an outline (obstruction) light in falling snow: a camera-facing additive disc, not fogged
// (it IS the light scattered by the snow), dimmed with distance by `fade_distance` instead.
// `blink_period` > 0 makes it a slow on/off pulse (seconds); 0 = steady.
// `near_fade` (m): the disc fades out closer than this (from tw_beacon_halo.gdshader): up close only the
// lens shows; a 2.4 m additive disc a few metres away (or caught by a reflection probe) blows the daytime
// storm frame out to white. 0 = no near fade.
shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform vec4 color : source_color = vec4(0.72, 0.86, 1.0, 1.0);
uniform float energy = 1.0;
uniform float sharpness = 7.0;
uniform float fade_distance = 140.0;
uniform float blink_period = 0.0;
uniform float blink_on = 0.35;
uniform float near_fade = 30.0;
uniform float min_angle = 0.0;
// `ring_dark` (0..1): a soft dark ring around the glow (premultiplied alpha: the glow adds, the ring
// darkens what is behind), so a light still reads against bright daytime storm fog. 0 = pure additive.
uniform float ring_dark = 0.0;
uniform float ring_inner = 0.28;
uniform float ring_outer = 0.75;
uniform float quad_size = 2.4;

varying float dist;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	dist = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
	VERTEX *= max(1.0, dist * min_angle / quad_size);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = exp(-d * d * sharpness) * (1.0 - smoothstep(0.85, 1.0, d));
	float on = 1.0;
	if (blink_period > 0.0) {
		float t = fract(TIME / blink_period);
		on = smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(blink_on, blink_on + 0.12, t));
	}
	float near = near_fade > 0.0 ? smoothstep(near_fade * 0.5, near_fade, dist) : 1.0;
	float k = exp(-dist / fade_distance) * near;
	ALBEDO = color.rgb * energy * a * on * k;
	float ring = smoothstep(ring_inner * 0.6, ring_inner, d) * (1.0 - smoothstep(ring_inner, ring_outer, d));
	ALPHA = clamp(ring_dark * ring * k, 0.0, 1.0);
}
