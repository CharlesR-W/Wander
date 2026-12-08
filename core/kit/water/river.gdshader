// River / stream ribbon (core/kit/water/water_river.gd). One alpha-blended pass, no screen reads.
// Mesh attributes (written by the script):
//   UV.x  = metres across the flow (0 at the centreline)
//   UV.y  = travel time (s) from the source along the course: a texture sampled at (UV.y - TIME) moves
//           downstream at the local speed everywhere and is stretched where the water is fast, with no
//           pulsing or seams (no two-phase flow-map blend needed: the speed only varies along the flow).
//   UV2.x = depth at the vertex (m, from the terrain's mesh grid), UV2.y = white water 0..1 (slope, steps)
//   COLOR.r = fade (start / end of the ribbon), COLOR.g = |across| / half width (soft sides)
//   TANGENT = downstream direction
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://core/kit/water/water_common.gdshaderinc"

uniform sampler2D foam_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D streak_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 foam_color : source_color = vec3(0.74, 0.77, 0.78);
uniform float v_ref = 1.0;          // m/s at which the textures are unstretched
uniform float size1 = 4.0;          // m per normal-map tile
uniform float size2 = 1.6;
uniform float ripple = 0.3;         // normal strength on smooth water
uniform float rough_ripple = 0.55;   // extra in white water
uniform float foam_amount = 1.0;    // scales the drifting foam streaks on smooth water
uniform float edge_fade = 0.16;     // m of depth over which the water fades in at the banks
uniform float clarity = 0.9;        // m of depth over which the bed gives way to deep_color
uniform float shallow_alpha = 0.55;

varying vec3 v_wp;
varying vec3 v_n;
varying vec3 v_t;
varying float v_depth;
varying float v_white;
varying float v_fade;
varying float v_lat;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_t = normalize((MODEL_MATRIX * vec4(TANGENT, 0.0)).xyz);
	v_depth = UV2.x;
	v_white = UV2.y;
	v_fade = COLOR.r;
	v_lat = COLOR.g;
}

void fragment() {
	if (dot(CAMERA_POSITION_WORLD - v_wp, v_n) < 0.0) discard;   // from below: nothing
	float x = UV.x;
	float along = (UV.y - TIME) * v_ref;          // metres at the reference speed, moving downstream
	float along2 = (UV.y - TIME * 0.72) * v_ref;  // a slower layer, so the surface churns instead of sliding
	vec2 a = texture(n1, vec2(x / size1, along / size1)).xy * 2.0 - 1.0;
	vec2 b = texture(n2, vec2(x / size2 + 0.31, along2 / size2)).xy * 2.0 - 1.0;
	float w = v_white;
	float dist = length(v_wp - CAMERA_POSITION_WORLD);
	float k = (ripple + rough_ripple * w) / (1.0 + dist * 0.035);
	vec3 side = normalize(cross(v_t, v_n));
	vec3 n = normalize(v_n + (side * (a.x + b.x) + v_t * (a.y + b.y)) * k);

	// foam: long streaks drifting on smooth water, churn in white water, a lace line at the banks
	vec3 st = texture(streak_tex, vec2(x / 1.8, along / 9.0)).rgb;
	float f1 = texture(foam_tex, vec2(x / 2.4, along / 2.4)).r;
	float f2 = texture(foam_tex, vec2(x / 3.3 + 0.5, along2 / 3.3)).r;
	float fo = f1 * 0.55 + f2 * 0.45;
	float streak = smoothstep(0.93, 0.99, st.r) * smoothstep(0.45, 0.8, f2) * foam_amount;   // broken lengths
	float thr = 1.0 - 0.6 * w * w;   // share of churned foam: 60% in full white water, 15% at half
	float churn = smoothstep(thr, thr + 0.12, fo) * smoothstep(0.1, 0.35, w);
	float bank = (1.0 - smoothstep(0.03, 0.12, v_depth)) * smoothstep(0.72, 0.85, fo) * 0.45;
	float foam = clamp(max(max(streak, churn), bank), 0.0, 1.0);

	float d = max(v_depth, 0.0);
	vec3 body = mix(shallow_color, deep_color, smoothstep(0.0, clarity, d));
	ALBEDO = mix(body, foam_color, foam);
	ROUGHNESS = mix(roughness_v + 0.1 * w, 0.65, foam);
	float spec;
	vec3 em;
	water_reflect(n, v_wp, CAMERA_POSITION_WORLD, spec, em);
	SPECULAR = spec * (1.0 - foam);
	EMISSION = em * (1.0 - foam);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float lat = 1.0 - smoothstep(0.72, 1.0, v_lat);
	float body_a = smoothstep(0.0, edge_fade, v_depth) * mix(shallow_alpha, 1.0, smoothstep(0.0, clarity * 0.7, d));
	ALPHA = clamp(max(body_a, foam * smoothstep(0.0, 0.05, v_depth)) * lat * v_fade, 0.0, 1.0);
}
