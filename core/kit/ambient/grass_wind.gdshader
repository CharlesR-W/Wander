// Drop-in replacement for core/look/foliage.gdshader (Terrain grass cards, Treeline cards) with the shared
// wind (core/kit/ambient/wind.gdshaderinc): same uniforms (tex, alpha_cut, columns, tint, fade_near,
// fade_far, translucency; `sway` now means metres at the card top in a full gust), plus gusts that roll
// across the field and a slight paling of the blades in a gust. AmbientWind (adopt_grass, on by default)
// swaps Terrain's grass material to this shader at runtime; terrain.gd can use it directly instead.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled;

#include "res://core/kit/ambient/wind.gdshaderinc"

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float alpha_cut = 0.5;
uniform int columns = 1;
uniform vec3 tint : source_color = vec3(1.0);
uniform float fade_near = 0.0;    // 0 = no distance fade
uniform float fade_far = 0.0;
uniform float translucency = 0.35;
uniform bool up_both_sides = false;   // as core/look/foliage.gdshader: back faces lit as facing up too

varying vec3 v_tint;
varying float v_gust;

void vertex() {
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	if (fade_far > 0.0) {
		float d = distance(origin, (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
		VERTEX *= 1.0 - smoothstep(fade_near, fade_far, d);
	}
	float top = 1.0 - UV.y;
	float g;
	VERTEX += wind_offset(origin, top * top, MODEL_MATRIX, g);
	v_gust = g;
	if (columns > 1) {
		UV.x = (UV.x + floor(INSTANCE_CUSTOM.x * float(columns) + 0.001)) / float(columns);
	}
	v_tint = COLOR.rgb * tint;
	NORMAL = (inverse(MODEL_MATRIX) * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
}

void fragment() {
	vec4 t = texture(tex, UV);
	if (t.a < alpha_cut) discard;
	ALBEDO = t.rgb * v_tint * wind_sheen_factor(v_gust);
	if (up_both_sides && !FRONT_FACING) NORMAL = -NORMAL;
	BACKLIGHT = vec3(translucency);
}
