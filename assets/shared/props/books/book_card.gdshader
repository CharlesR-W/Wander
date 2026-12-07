// Far-range stand-in for a shelf of books in ShelfRun: one alpha-tested quad per shelf showing the
// same strip of the spine atlas as the near per-book geometry, a little behind the spine faces, so
// it is hidden inside the books when they are drawn and shows the same books when they are not.
// INSTANCE_CUSTOM = strip rect (u0, v0, u1, v1); u0 > u1 mirrors.
shader_type spatial;
render_mode cull_back;

uniform sampler2D spines : source_color, filter_linear_mipmap_anisotropic, repeat_disable;

varying flat vec4 rect;

void vertex() {
	rect = INSTANCE_CUSTOM;
}

void fragment() {
	vec4 t = texture(spines, mix(rect.xy, rect.zw, UV));
	// the strip has no top faces; darken toward the top a little (the shelf above shades it)
	ALBEDO = t.rgb * mix(0.78, 1.0, smoothstep(0.0, 0.6, UV.y));
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.85;
}
