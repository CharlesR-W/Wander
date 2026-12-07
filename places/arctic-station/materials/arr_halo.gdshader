// Arrival: the glow of a warm lamp in the falling snow, seen from a distance. A camera-facing additive
// disc, not fogged (it stands for the lamp light scattered by the flakes), dimmed with distance by
// `fade_distance`, and faded out close up (`near_fade` .. `near_full` m) where real light, the cone and
// the lit flakes take over. Adapted from fr_beacon_halo.gdshader (outline beacons), plus the near fade.
// The QuadMesh is authored tiny (1 cm) and blown up here by `quad_scale`: the `walk` navmesh is baked from
// visual meshes, and a full-size quad by a door reads to it as a wall. Give the instance extra_cull_margin.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform vec4 color : source_color = vec4(1.0, 0.72, 0.42, 1.0);
uniform float energy = 1.0;
uniform float sharpness = 6.0;
uniform float fade_distance = 90.0;
uniform float near_fade = 6.0;
uniform float near_full = 18.0;
uniform float quad_scale = 1.0;

varying float dist;

void vertex() {
	VERTEX *= quad_scale;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	dist = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = exp(-d * d * sharpness) * (1.0 - smoothstep(0.85, 1.0, d));
	float k = smoothstep(near_fade, near_full, dist) * exp(-dist / fade_distance);
	ALBEDO = color.rgb * energy * a * k;
}
