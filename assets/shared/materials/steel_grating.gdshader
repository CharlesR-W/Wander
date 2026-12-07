// Galvanised bar grating (steel_grating_*.png, a 0.2 m tile; alpha is a distance field to the
// nearest bar edge). Uses mesh UVs in metres (the steel kit nodes write them), NOT triplanar.
// see_through: alpha-scissor holes that close up with distance (mip level) and at grazing view
// angles, the way real 30 mm deep bearing bars occlude each other, so it never "vanishes" at range.
// Off = cheap opaque fake (dark holes painted in).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_roughness_r, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile_m = 0.2;
uniform vec3 tint : source_color = vec3(1.0);
uniform float metallic = 0.2;
uniform float normal_strength = 0.4;
uniform bool see_through = true;
uniform float grazing_close = 0.8;   // how much holes close at grazing angles
uniform float lod_close = 0.22;      // how much holes close per mip level
uniform float far_lod = 2.9;        // mip level where it turns opaque and flat
uniform float far_mix = 0.5;        // how much the far albedo is pulled to far_color
uniform vec3 far_color : source_color = vec3(0.5, 0.51, 0.52);  // what it averages to at range

void fragment() {
	vec2 uv = UV / tile_m;
	vec4 a = texture(albedo_tex, uv);
	float r = texture(rough_tex, uv).r;
	float lod = textureQueryLod(albedo_tex, uv).y;
	float graze = 1.0 - abs(dot(NORMAL, VIEW));
	// once the bars are well under a pixel, go opaque and flat (the mipmapped albedo already
	// averages bars and holes) instead of letting alpha-scissor and normals alias into moire
	float far = smoothstep(far_lod - 0.6, far_lod + 0.6, lod + graze * graze);
	if (see_through) {
		float cov = a.a + graze * graze * grazing_close + max(lod - 0.5, 0.0) * lod_close;
		ALPHA = mix(cov, 1.0, far);
		ALPHA_SCISSOR_THRESHOLD = 0.5;
	}
	float bar = smoothstep(0.45, 0.55, a.a);
	ALBEDO = mix(a.rgb, far_color, far * far_mix) * tint;
	ROUGHNESS = mix(mix(0.7, r, bar), 0.6, far);
	METALLIC = metallic * bar * (1.0 - far);
	NORMAL_MAP = mix(texture(normal_tex, uv).rgb, vec3(0.5, 0.5, 1.0), far);
	NORMAL_MAP_DEPTH = normal_strength;
}
