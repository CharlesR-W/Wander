// Broadleaf foliage for the forest kit: GiantTree / FarTrunks leaf clumps and the ForestCanopy sheets
// (docs/recipes/deep-forest.md). Alpha-scissored canopy_leaves.png (tileable leaves), two-sided, lit as if
// facing up. The foliage is a solid mass inside (no leaf-texture speckle of sky) whose edges break up
// into single leaves (`edge_rag`), shaded darkest deep inside the mass (`deep_shade`) and toward the
// lower layers (`layer_shade`), with light *through* the leaves only round the gaps when you look up
// (`transmit`: backlit leaves glow yellow-green; set it near 0 at dusk so the canopy is a dark mass with
// a few pale holes). No shadows (the kit fakes dapple with SunPatch cookies).
//  - sheet = false (clumps): UV 0..1 per card, rounded and lobed by `clump_round`; UV2 = a per-clump
//    offset into the leaf texture. Darker in the middle and from below.
//  - sheet = true (canopy): leaves mapped from world XZ (`leaf_size` m per tile). Openings follow the
//    crown map (canopy_crowns.png: tree crowns `crown_tile`/6 m across) - "crown shyness" cracks along
//    crown boundaries widening into holes where canopy_noise.png R is low - with `gaps` the threshold
//    (0 closed .. ~0.5 broken); clearings from `clearings` (world x, z, radius, soft). COLOR.a
//    (ForestCanopy) closes the holes toward the sheet's drooping edge, COLOR.r = 1 - extra gaps,
//    COLOR.g = layer (0 lowest .. 1 top); UV2 offsets each layer.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, diffuse_burley, specular_disabled;

#include "res://core/kit/ambient/wind.gdshaderinc"

uniform sampler2D leaves : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gap_noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D crowns : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec3 tint : source_color = vec3(0.62, 0.72, 0.42);
uniform vec3 tint_b : source_color = vec3(0.45, 0.5, 0.28);
uniform float leaf_size = 4.0;
uniform float alpha_cut = 0.5;
uniform bool sheet = false;
uniform float gaps = 0.3;
uniform float gap_scale = 60.0;
uniform float crown_tile = 84.0;
uniform float clump_round = 0.45;
// how far single leaves break the edge of the mass (0 = smooth cut-out edge)
uniform float edge_rag = 0.5;
// darkening deep inside the mass, away from any gap (0..1), and of the lowest layer vs the top one
uniform float deep_shade = 0.6;
uniform float layer_shade = 0.35;
uniform vec4 clearings[8];
uniform int clearing_n = 0;
// light through leaves seen against the sky, round the gaps only
uniform vec3 transmit_color : source_color = vec3(0.75, 0.9, 0.35);
uniform float transmit = 0.9;
uniform float ambient_boost = 0.0;
uniform float leaf_sway = 0.0;
// sheets seen from below are this much darker (the shaded underside of the canopy); gaps still glow
uniform float underside = 0.35;

varying vec3 v_wpos;
varying float v_edge;
varying vec2 v_off;
varying float v_more_gaps;
varying float v_layer;

void vertex() {
	v_wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_edge = COLOR.a;
	v_off = UV2;
	v_more_gaps = 1.0 - COLOR.r;
	v_layer = COLOR.g;
	if (leaf_sway > 0.0) {
		float g;
		VERTEX += wind_offset(v_wpos, 1.0, MODEL_MATRIX, g) * leaf_sway;
	}
}

// openness field: low = open. Crown boundaries (crown ~0) plus low-R noise holes.
float foliage_field(vec2 xz) {
	float crown = texture(crowns, xz / crown_tile + v_off * 0.37).r;
	float nr = texture(gap_noise, xz / gap_scale + v_off).r;
	float ng = texture(gap_noise, xz / 23.0 + v_off.yx).g;
	return crown * 0.7 + nr * 0.45 + (ng - 0.5) * 0.25 - 0.1;
}

void fragment() {
	vec2 luv;
	float cov = 1.0;     // 1 = inside the mass
	float depth = 1.0;   // 0 at a gap's rim .. 1 deep inside
	if (sheet) {
		luv = v_wpos.xz / leaf_size + v_off;
		float f = foliage_field(v_wpos.xz);
		float g = gaps + v_more_gaps;
		float c = smoothstep(g - 0.06, g + 0.06, f);
		depth = smoothstep(g, g + 0.45, f);
		// no holes toward the sheet's drooping edge (COLOR.a 0): the wood closes in
		cov = mix(1.0, c, v_edge);
		depth = mix(1.0, depth, v_edge);
		for (int i = 0; i < clearing_n; i++) {
			vec4 cl = clearings[i];
			float d = length(v_wpos.xz - cl.xy) + (texture(gap_noise, v_wpos.xz / 23.0).g - 0.5) * cl.w * 1.2;
			cov *= smoothstep(cl.z, cl.z + cl.w, d);
			depth *= smoothstep(cl.z, cl.z + cl.w * 2.5, d);
		}
	} else {
		luv = UV * 0.9 + UV2;
		vec2 q = UV - 0.5;
		// lobed outline (a few big bulges, not a disc) plus finer raggedness
		float ang = atan(q.y, q.x) / 6.2832;
		float lobe = texture(gap_noise, vec2(ang * 0.5, 0.0) + UV2).r;
		float rag = texture(gap_noise, UV * 0.7 + UV2).g;
		float r = length(q) * (1.0 + (lobe - 0.5) * 0.9) + (rag - 0.5) * 0.3;
		cov = 1.0 - smoothstep(clump_round - 0.14, clump_round + 0.04, r);
		depth = 1.0 - smoothstep(0.0, clump_round, r);
	}
	vec4 lf = texture(leaves, luv);
	// solid inside, single leaves at the rim
	ALPHA = cov * 1.3 - 0.15 + (lf.a - 0.6) * edge_rag;
	ALPHA_SCISSOR_THRESHOLD = alpha_cut;
	float var_ = texture(gap_noise, v_wpos.xz / 17.0).b;
	vec3 col = lf.rgb * mix(tint_b, tint, var_);
	float shade = 1.0 - deep_shade * depth * (sheet ? 1.0 : 0.6);
	shade *= mix(1.0 - layer_shade, 1.0, v_layer);
	float below = sheet ? step(CAMERA_POSITION_WORLD.y, v_wpos.y) : smoothstep(1.0, 4.0, v_wpos.y - CAMERA_POSITION_WORLD.y);
	shade *= mix(1.0, underside, below);
	ALBEDO = col * shade;
	ROUGHNESS = 0.8;
	// no sky reflection: with the normal forced up, the bright sky's specular washed the whole
	// canopy (and clumps) a flat neutral grey from below
	SPECULAR = 0.0;
	// lit as facing up on both sides
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	// transmission: looking up, round the gaps (and clump edges), leaves glow
	vec3 vdir = normalize(v_wpos - CAMERA_POSITION_WORLD);
	float up = smoothstep(0.05, 0.6, vdir.y);
	float rim = (1.0 - depth) * (1.0 - depth);
	EMISSION = col * transmit_color * transmit * up * rim + col * ambient_boost;
}
