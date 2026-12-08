// Basalt columns (core/kit/volcanic/basalt_columns.gd, docs/recipes/volcanic.md). The mesh carries:
//   UV    side faces: (metres along the face + a per-column offset, world-ish height); tops/bottoms: local xz
//   UV2   (joint phase m, joint spacing m) per column
//   COLOR rgb = per-column tint, a = 0..1 across a side face (0.5 on caps): lights the arrises
// One albedo + one normal read per pixel (the faces are flat, so no triplanar is needed), plus one noise
// read for lichen and moss. Cross joints (the horizontal cracks every 0.4-1.2 m) are drawn here, so the
// mesh stays one prism per column.
shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_opaque, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D spot_noise : filter_linear_mipmap, repeat_enable;   // lichen / moss patches
uniform float tex_size = 2.5;                 // metres per texture tile
uniform vec3 tint : source_color = vec3(0.55, 0.54, 0.53);
uniform float roughness = 0.88;
uniform float normal_depth = 0.9;
uniform float joint_dark = 0.55;              // how dark a cross joint is
uniform float joint_width = 0.022;            // m
uniform float joint_dip = 0.12;               // joints tilt across a face (m over the face)
uniform float arris_light = 0.22;             // the vertical edges weathered paler
uniform float arris_width = 0.07;             // share of the face
uniform vec3 lichen_color : source_color = vec3(0.72, 0.74, 0.66);
uniform float lichen = 0.28;                  // share of the side faces with pale lichen spots
uniform float lichen_size = 0.9;              // m
uniform vec3 moss_color : source_color = vec3(0.34, 0.38, 0.13);
uniform float top_moss = 0.55;                // share of the column tops with moss
uniform float side_moss = 0.08;               // moss creeping down the sides from the joints
uniform float wet_foot = 0.0;                 // darker below wet_level (columns standing in water)
uniform float wet_level = -1000.0;

varying vec3 v_wp;
varying vec3 v_wn;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 uv = UV / tex_size;
	vec3 col = texture(albedo_tex, uv).rgb * tint * COLOR.rgb;
	vec3 nm = texture(normal_tex, uv).rgb;
	float up = v_wn.y;
	float side = 1.0 - smoothstep(0.5, 0.8, abs(up));
	float sp = texture(spot_noise, v_wp.xz * 0.013 + vec2(v_wp.y * 0.021, 0.0) + UV2.x * 0.37).r;
	float sp2 = texture(spot_noise, UV / lichen_size + UV2.x).r;
	// cross joints on the sides
	float j = 0.0;
	if (side > 0.0) {
		float y = UV.y + UV2.x + (COLOR.a - 0.5) * joint_dip;
		float f = fract(y / UV2.y) * UV2.y;
		float d = min(f, UV2.y - f);
		j = (1.0 - smoothstep(joint_width * 0.4, joint_width, d)) * side;
		float lip = (1.0 - smoothstep(joint_width, joint_width * 3.0, f)) * side;   // lit lip just above a joint
		col *= 1.0 - j * joint_dark;
		col *= 1.0 + lip * 0.15;
		nm.g += (lip - j) * 0.35;
		// arrises paler
		float e = min(COLOR.a, 1.0 - COLOR.a);
		col *= 1.0 + (1.0 - smoothstep(0.0, arris_width, e)) * arris_light;
		// lichen spots
		float l = smoothstep(1.0 - lichen, 1.0 - lichen + 0.06, sp2) * smoothstep(0.35, 0.6, sp);
		col = mix(col, lichen_color * (0.8 + 0.4 * sp), l * 0.85);
		// moss creeping from the joints
		float m = smoothstep(1.0 - side_moss * 3.0, 1.0, sp) * (1.0 - smoothstep(0.0, 0.12, min(f, 0.2)));
		col = mix(col, moss_color, m * 0.8);
	}
	// moss on the tops
	if (up > 0.6) {
		float m = smoothstep(1.0 - top_moss, 1.0 - top_moss + 0.15, sp * 0.6 + sp2 * 0.5);
		col = mix(col, moss_color * (0.75 + 0.5 * sp2), m * smoothstep(0.6, 0.9, up));
	}
	float w = wet_foot * (1.0 - smoothstep(wet_level - 0.05, wet_level + 0.35, v_wp.y));
	col *= 1.0 - 0.4 * w;
	ALBEDO = col;
	ROUGHNESS = mix(roughness, 0.25, w);
	NORMAL_MAP = nm;
	NORMAL_MAP_DEPTH = normal_depth;
}
