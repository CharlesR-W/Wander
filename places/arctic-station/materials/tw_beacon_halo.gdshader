// Tower copy of fr_beacon_halo.gdshader, plus `near_fade`: the halo fades out closer than near_fade (it is the
// light scattered by snow, seen from afar; up close only the lens shows, and a 2.4 m additive disc a few metres
// away, or captured by a nearby reflection probe, blew the daytime storm frame out to white).
// Glow of an outline (obstruction) light in falling snow: a camera-facing additive disc, not fogged
// (it IS the light scattered by the snow), dimmed with distance by `fade_distance` instead.
// `blink_period` > 0 makes it a slow on/off pulse (seconds); 0 = steady.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform vec4 color : source_color = vec4(0.72, 0.86, 1.0, 1.0);
uniform float energy = 1.0;
uniform float sharpness = 7.0;
uniform float fade_distance = 140.0;
uniform float blink_period = 0.0;
uniform float blink_on = 0.35;
uniform float near_fade = 30.0;

varying float dist;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	dist = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = exp(-d * d * sharpness) * (1.0 - smoothstep(0.85, 1.0, d));
	float on = 1.0;
	if (blink_period > 0.0) {
		float t = fract(TIME / blink_period);
		on = smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(blink_on, blink_on + 0.12, t));
	}
	ALBEDO = color.rgb * energy * a * on * exp(-dist / fade_distance) * smoothstep(near_fade * 0.5, near_fade, dist);
}
