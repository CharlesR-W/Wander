// Alpha-scissor foliage for the nature set (assets/shared/prefabs/nature/): tree leaf/needle cards,
// tree impostor cards, shrub and heather cards. One material per tree; works on plain MeshInstance3Ds
// and on MultiMeshes (COLOR = per-instance tint).
//  - Crown AO from the local vertex position: cards near the crown centre (crown_center, crown_radius,
//    local metres) and low in the crown are darker. gen_trees.py bakes the same formula into the
//    impostor, so near and far match. ao_min = 1 turns it off (impostors, which have it baked in).
//  - Lighting normal = the card's outward normal bent toward up by normal_up (1 = lit as if facing up,
//    soft and even like core/look/foliage.gdshader; 0 = the mesh normal).
//  - Sway grows with height (sway m at sway_height).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alpha_cut = 0.5;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 crown_center = vec3(0.0, 5.0, 0.0);
uniform vec3 crown_radius = vec3(3.0, 3.0, 3.0);
uniform float ao_min = 1.0;
uniform float normal_up = 0.6;
uniform float sway = 0.06;
uniform float sway_height = 10.0;
uniform float translucency = 0.3;
// Impostors keep their outline at distance: mip levels average alpha away, so raise it a little with
// distance (0 = off).
uniform float far_alpha_boost = 0.0;
// Crossed impostor cards: fade a card out as it turns edge-on (|cos| of its mesh normal to the view
// below edge_fade), so the other card shows instead of a squeezed sliver (0 = off).
uniform float edge_fade = 0.0;
// Impostor cards: light them as if their normal faced the camera (bent toward up by normal_up), i.e. like
// the visible half of the near crown, whose outward normals face the viewer on average. Without it an
// impostor is lit as a flat up-facing sheet and switches brighter than the near tree.
uniform bool view_normal = false;

// Per-instance LOD crossfade (near mesh <-> impostor), by dithering, so it works per tree inside a
// MultiMesh cell and stays in the opaque pass: lod_role 1 = near part (shown below lod_fade_begin, gone by
// lod_fade_end), 2 = far part (the reverse), 0 = off. Distance from the camera to the instance origin.
uniform int lod_role = 0;
uniform float lod_fade_begin = 32.0;
uniform float lod_fade_end = 48.0;

varying vec3 v_col;
varying float v_lod;
varying float v_dist;
varying float v_face;

void vertex() {
	vec3 q = (VERTEX - crown_center) / crown_radius;
	float ao = mix(ao_min, 1.0, smoothstep(0.1, 1.0, length(q)));
	ao *= mix(mix(ao_min, 1.0, 0.6), 1.0, clamp(q.y * 0.5 + 0.5, 0.0, 1.0));
	v_col = COLOR.rgb * tint * ao;
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	v_lod = distance(CAMERA_POSITION_WORLD, origin);
	float k = clamp(VERTEX.y / sway_height, 0.0, 1.5);
	float ph = origin.x * 0.31 + origin.z * 0.17;
	VERTEX.x += (sin(TIME * 0.9 + ph) * 0.7 + sin(TIME * 2.3 + ph * 3.0 + VERTEX.y) * 0.3) * sway * k * k;
	VERTEX.z += sin(TIME * 0.7 + ph * 1.3) * sway * 0.5 * k * k;
	vec3 vp = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_face = abs(dot(normalize(mat3(MODELVIEW_MATRIX) * NORMAL), normalize(-vp)));
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), normal_up));
	v_dist = length(vp);
}

void fragment() {
	vec4 t = texture(tex, UV);
	float a = t.a;
	if (far_alpha_boost > 0.0) {
		a *= 1.0 + far_alpha_boost * smoothstep(60.0, 300.0, v_dist);
	}
	if (edge_fade > 0.0) {
		a *= smoothstep(edge_fade, edge_fade + 0.2, v_face);
	}
	if (a < alpha_cut) discard;
	if (lod_role > 0) {
		float f = smoothstep(lod_fade_begin, lod_fade_end, v_lod);
		vec2 fc = floor(FRAGCOORD.xy);
		float h = fract(52.9829189 * fract(dot(fc, vec2(0.06711056, 0.00583715))));   // interleaved gradient noise
		// complementary: each pixel shows exactly one of the two parts
		if ((lod_role == 1) == (h < f)) discard;
	}
	// Both faces of a card are lit with the authored (outward, up-bent) normal. With cull_disabled Godot
	// flips NORMAL on back faces, so half the cards in a crown were lit from inside and went black: the
	// "dark blotches" on every crown.
	if (view_normal) {
		NORMAL = normalize(mix(vec3(0.0, 0.0, 1.0), (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, normal_up));
	} else {
		NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	}
	ALBEDO = t.rgb * v_col;
	BACKLIGHT = vec3(translucency) * ALBEDO;
}
