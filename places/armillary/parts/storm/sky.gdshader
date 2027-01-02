// The backdrop behind the cloud, drawn with the solid things so the cloud pass can lie over it: night gradient, a low glow, the moon and its halo.
shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, shadows_disabled;
#include "storm_common.gdshaderinc"
varying vec3 ray;
void vertex() {
	vec4 v = INV_PROJECTION_MATRIX * vec4(VERTEX.xy, 1.0, 1.0);
	ray = mat3(INV_VIEW_MATRIX) * (v.xyz / v.w);
	POSITION = vec4(VERTEX.xy, 1e-9, 1.0);
}
void fragment() {
	vec3 d = normalize(ray);
	vec3 c = mix(horizon_colour(d), sky_top, pow(clamp(abs(d.y) * 1.6, 0.0, 1.0), 0.6));
	float m = dot(d, normalize(moon_dir));
	c += moon_col * (0.5 * pow(max(m, 0.0), 24.0) + 2.5 * pow(max(m, 0.0), 600.0) + 5.0 * smoothstep(0.99990, 0.99994, m));
	ALBEDO = c;
}
