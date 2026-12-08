// Copy of nature_bark.gdshader for the orrery garden oak: matte (rough 0.85-1, specular 0.15) so the low sun does not glaze the trunk white.
// UV-mapped bark for the nature set's generated trees (UVs in metres: u around, v up the stem).
// Tint blends from tint_low to tint_high between tint_from and tint_to metres of local height
// (Scots pine: grey-brown plates low, orange-red flaky bark up in the crown). Sways with the foliage.
shader_type spatial;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec2 uv_scale = vec2(1.0, 1.0);   // texture repeats per metre
uniform vec3 tint_low : source_color = vec3(1.0);
uniform vec3 tint_high : source_color = vec3(1.0);
uniform float tint_from = 0.0;
uniform float tint_to = 1.0;
uniform float normal_strength = 1.0;
uniform float sway = 0.06;
uniform float sway_height = 10.0;

// Per-instance LOD crossfade (near mesh <-> impostor), by dithering, so it works per tree inside a
// MultiMesh cell and stays in the opaque pass: lod_role 1 = near part (shown below lod_fade_begin, gone by
// lod_fade_end), 2 = far part (the reverse), 0 = off. Distance from the camera to the instance origin.
uniform int lod_role = 0;
uniform float lod_fade_begin = 32.0;
uniform float lod_fade_end = 48.0;

varying float v_h;
varying float v_lod;

void vertex() {
	v_h = VERTEX.y;
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	v_lod = distance(CAMERA_POSITION_WORLD, origin);
	float k = clamp(VERTEX.y / sway_height, 0.0, 1.5);
	float ph = origin.x * 0.31 + origin.z * 0.17;
	VERTEX.x += (sin(TIME * 0.9 + ph) * 0.7 + sin(TIME * 2.3 + ph * 3.0 + VERTEX.y) * 0.3) * sway * k * k;
	VERTEX.z += sin(TIME * 0.7 + ph * 1.3) * sway * 0.5 * k * k;
}

void fragment() {
	if (lod_role > 0) {
		float f = smoothstep(lod_fade_begin, lod_fade_end, v_lod);
		vec2 fc = floor(FRAGCOORD.xy);
		float h = fract(52.9829189 * fract(dot(fc, vec2(0.06711056, 0.00583715))));   // interleaved gradient noise
		// complementary: each pixel shows exactly one of the two parts
		if ((lod_role == 1) == (h < f)) discard;
	}
	vec2 uv = UV * uv_scale;
	float m = smoothstep(tint_from, tint_to, v_h);
	ALBEDO = texture(albedo_tex, uv).rgb * COLOR.rgb * mix(tint_low, tint_high, m);
	NORMAL_MAP = texture(normal_tex, uv).rgb;
	NORMAL_MAP_DEPTH = normal_strength;
	ROUGHNESS = mix(0.85, 1.0, texture(rough_tex, uv).r);
	SPECULAR = 0.15;
}
