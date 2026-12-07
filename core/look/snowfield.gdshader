// Ground of core/kit/snowfield.gd: snow surface mapped flat in world XZ, turned to the storm wind.
// Cheaper than the shared triplanar snow.tres (5 texture reads instead of 12): the snowfield is never
// steep, so one projection from above is enough.
//  - Snow008A wind ripples, their long axis laid along `wind` (they read as small sastrugi).
//  - Wind streaks: long thin bands along the wind (darker scoured crust / soft deposit), in tone and
//    in the normal, so even under flat storm light the ground shows which way the wind runs.
//  - Macro tone (~60 m patches) breaks up the pale plane at distance.
//  - Fake overcast skylight (relief_shade): slopes facing upwind-left lighter, the far side darker.
//  - Windward slopes (facing into the wind) are packed, brighter; lee slopes softer, cooler, darker.
//  - COLOR: the per-vertex tone Snowfield bakes (hollows darker and cooler, dune crests brighter).
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec3 albedo_tint : source_color = vec3(1.0, 0.975, 0.94);
uniform sampler2D ripple_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ripple_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float ripple_size = 7.0;          // metres per tile
uniform float ripple_normal_scale = 0.25;
uniform sampler2D macro_noise : filter_linear_mipmap, repeat_enable;   // greyscale 0..1
uniform float macro_size = 200.0;   // metres per tile (≈3 patches per tile)
uniform float macro_strength = 0.12;
uniform sampler2D streak_noise : filter_linear_mipmap_anisotropic, repeat_enable;  // greyscale 0..1
uniform vec2 streak_size = vec2(300.0, 24.0);   // metres per tile along / across the wind (≈10 bands per tile)
uniform float streak_strength = 0.06;
uniform float streak_bump = 0.12;
uniform vec3 streak_color : source_color = vec3(0.86, 0.9, 0.97);   // tone of the scoured bands
uniform vec2 wind = vec2(12.0, 3.5);      // world XZ direction the wind blows toward
uniform float lee_strength = 0.12;
// Flat storm light shows no relief (a whiteout has no sun). This fakes a brighter part of the
// overcast: slopes facing it lighten, slopes facing away darken, so swells and drifts still read.
// The bright side comes from upwind and to the left of the wind; 0 turns it off.
uniform float relief_shade = 2.4;
uniform float roughness_value = 0.88;
uniform float specular_value = 0.2;

varying vec3 v_world;
varying vec3 v_wn;

void vertex() {
	v_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec2 w = normalize(wind + vec2(1e-5, 0.0));
	vec2 c = vec2(-w.y, w.x);
	vec2 p = vec2(dot(v_world.xz, w), dot(v_world.xz, c));   // along, across the wind (metres)

	vec2 ruv = p / ripple_size;
	vec3 alb = texture(ripple_albedo, ruv).rgb * albedo_tint;
	vec3 rn = texture(ripple_normal, ruv).rgb * 2.0 - 1.0;

	float macro = texture(macro_noise, v_world.xz / macro_size).r;
	alb *= 1.0 - macro_strength * (1.0 - macro);

	vec2 suv = p / streak_size;
	float s0 = texture(streak_noise, suv).r;
	float s1 = texture(streak_noise, suv + vec2(0.0, 0.012)).r;
	// bands come and go: only where the macro patches are scoured
	float band = smoothstep(0.45, 0.8, s0) * smoothstep(0.35, 0.65, macro);
	alb = mix(alb, alb * streak_color, band * streak_strength * 4.0);

	vec3 n = normalize(v_wn);
	// slope component along the wind: < 0 faces into the wind (windward), > 0 lee
	float lee = clamp(dot(n.xz, w) * 5.0, -1.0, 1.0);
	alb *= 1.0 - lee_strength * lee;
	alb = mix(alb, alb * vec3(0.95, 0.97, 1.03), max(lee, 0.0) * 0.6);
	vec2 sd = normalize(c * 0.8 - w * 0.6);
	alb *= 1.0 + clamp(dot(n.xz, sd) * relief_shade, -0.3, 0.2);
	alb *= COLOR.rgb;

	// perturb the world normal: ripples (tangent = along wind) and the across-wind slope of the streaks
	vec3 t = vec3(w.x, 0.0, w.y);
	vec3 b = vec3(c.x, 0.0, c.y);
	n = normalize(n + (t * rn.x - b * rn.y) * ripple_normal_scale - b * (s1 - s0) * streak_bump * 30.0 * (0.4 + 0.6 * macro));

	ALBEDO = alb;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = roughness_value - 0.1 * max(-lee, 0.0);
	SPECULAR = specular_value;
}
