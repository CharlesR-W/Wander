// The worn track along the stone stag's back (assets/shared/prefabs/forest/stone_stag.tscn): earth laid
// world-planar over a strip draped on the stone, its edges broken up by noise and faded out. UV.x runs
// across the strip (0..1), UV.y is the fade baked by gen_stone_stag.py (0 at the ends, 1 over the gap).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(0.85, 0.8, 0.72, 1.0);
uniform float tile = 2.5;           // metres per texture tile
uniform float core = 0.35;          // fraction of the half-width that is fully worn
uniform float opacity = 0.9;

varying vec3 w_pos;

void vertex() {
	w_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 a = texture(albedo_tex, w_pos.xz / tile).rgb * tint.rgb;
	float n = texture(noise_tex, w_pos.xz * 0.12).g;
	float f = texture(noise_tex, w_pos.xz * 0.6).r;
	float across = abs(UV.x * 2.0 - 1.0);
	float edge = 1.0 - smoothstep(core + 0.35 * (n - 0.5), 1.0, across + 0.25 * (f - 0.5));
	ALBEDO = a;
	ROUGHNESS = 0.95;
	ALPHA = clamp(edge * smoothstep(0.0, 1.0, UV.y) * opacity, 0.0, 1.0);
}
