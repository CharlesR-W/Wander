shader_type spatial;
// A sheet on a plotter: the printed form, and the ink drawn so far. Columns of the carriage are inked in turn, up one and down the next.
uniform sampler2D sheet : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D ink : source_color, filter_linear_mipmap_anisotropic;
uniform float columns = 160.0;
instance uniform float progress : hint_range(0.0, 1.0) = 0.58;
void fragment() {
	vec3 base = texture(sheet, UV).rgb;
	vec4 k = texture(ink, UV);
	float t = progress * columns, c = floor(t), f = t - c, me = floor(UV.x * columns);
	float along = mod(c, 2.0) < 0.5 ? UV.y : 1.0 - UV.y;
	float drawn = me < c || (me == c && along < f) ? 1.0 : 0.0;
	ALBEDO = mix(base, k.rgb * 0.6, clamp(k.a * 1.7, 0.0, 1.0) * drawn);
	ROUGHNESS = 0.85;
	SPECULAR = 0.2;
}
