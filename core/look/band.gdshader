// Continuous alpha-scissor ribbons for core/kit/treeline.gd: a horizontally tiling forest-edge or
// scrub band (alpha above the canopy) along an arc, so the world's edge has no gaps between cards.
// Lit as if facing up (even, soft), slight per-ribbon tint; fog does the depth.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float alpha_cut = 0.5;
uniform vec3 tint : source_color = vec3(1.0);

void vertex() {
	NORMAL = (inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

void fragment() {
	vec4 t = texture(tex, vec2(UV.x, clamp(UV.y, 0.002, 0.998)));
	if (t.a < alpha_cut) discard;
	ALBEDO = t.rgb * tint * COLOR.rgb;
}
