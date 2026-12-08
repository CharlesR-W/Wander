shader_type spatial;
// Camera-facing glow round a small emissive lamp (aviation beacon, nav light), so it still reads as a
// few pixels from 400 m+ where the lamp mesh itself is sub-pixel. Unshaded, additive, no real light.
// Size: `near_size` metres across close up, never less than `min_angle` radians across far away
// (0.015 rad = ~13 px of a 900 px, 60 deg view; the visible core is about a third of that, so a beacon
// stays ~3-6 px wide at any distance). Pulled toward the camera so it doesn't clip into
// the lamp. `intensity` is per instance (beacon_halo.gd copies a blink.gd lamp's pulse into it).
// Fog is disabled (fog on an additive quad adds a grey square); `fade_dist` dims it with distance instead.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;

uniform vec4 tint : source_color = vec4(1.0, 0.12, 0.05, 1.0);
uniform float energy = 14.0;
uniform float near_size = 1.0;
uniform float min_angle = 0.015;
uniform float max_size = 14.0;
uniform float fade_dist = 1500.0;
instance uniform float intensity = 1.0;

varying float fade;

void vertex() {
	vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float d = max(-c.z, 0.05);
	float size = min(max(near_size, min_angle * d), max_size);
	vec3 toward = normalize(-c);
	VERTEX = c + toward * min(0.5 * size + 0.3, 0.5 * d) + vec3(VERTEX.xy * size, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
	fade = exp(-length(c) / fade_dist);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float core = exp(-r * r * 22.0);
	float glow = exp(-r * r * 5.0) * 0.28;
	float edge = 1.0 - smoothstep(0.75, 1.0, r);
	ALBEDO = tint.rgb * energy * intensity * fade * (core + glow) * edge;
}
