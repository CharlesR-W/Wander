// Rain puddle: dark wet albedo, sharp real specular for lamp highlights, and a faked sky reflection.
// There is no SSR at any quality level, so a glossy puddle at night reflects only black sky radiance
// ("mirror black", GAPS #29). Instead the reflected direction picks a colour from a two-stop sky
// gradient (sky_low at the horizon, sky_high overhead) weighted by Fresnel, added as emission.
// Tint sky_low to the place's horizon (warm sodium glow at night, pale grey by day).
shader_type spatial;
render_mode cull_back;

uniform vec3 base_color : source_color = vec3(0.085, 0.08, 0.075);
uniform vec3 sky_low : source_color = vec3(0.42, 0.29, 0.2);
uniform vec3 sky_high : source_color = vec3(0.07, 0.055, 0.05);
uniform float sky_strength = 0.55;
uniform float gloss_roughness = 0.07;

void fragment() {
	ALBEDO = base_color;
	ROUGHNESS = gloss_roughness;
	SPECULAR = 0.65;
	vec3 v = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec3 r = reflect(-v, vec3(0.0, 1.0, 0.0));
	float fres = 0.12 + 0.88 * pow(1.0 - clamp(v.y, 0.0, 1.0), 3.0);
	vec3 sky = mix(sky_low, sky_high, smoothstep(0.02, 0.8, r.y));
	EMISSION = sky * fres * sky_strength;
}
