// Lake / tarn / pool surface (core/kit/water/water_lake.gd). One alpha-blended pass, no screen reads.
// UV2.x = water depth at the vertex (m), baked from the terrain's own mesh grid, so the depth reaches 0
// exactly where the surface meets the drawn ground: the shore fades in over `edge_fade` m of depth and
// there is no intersection line. Ripples drift downwind; AmbientWind gusts roughen it in travelling
// patches (cat's paws). Colour, normals and sky reflection are the sea's (water_common.gdshaderinc).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;

#include "res://core/kit/ambient/wind.gdshaderinc"
#include "res://core/kit/water/water_common.gdshaderinc"

uniform float size1 = 14.0;        // m per normal-map tile
uniform float size2 = 5.0;
uniform float ripple = 0.22;       // normal strength in a lull
uniform float gust_ripple = 0.5;   // extra in a full gust
uniform float drift = 0.22;        // m/s the ripples travel downwind
uniform float edge_fade = 0.22;    // m of depth over which the surface fades in at the shore
uniform float clarity = 1.4;       // m of depth over which the bed gives way to deep_color
uniform float shallow_alpha = 0.6; // opacity of the body over a shallow bed (reflections stay)

varying vec3 v_wp;
varying float v_depth;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_depth = UV2.x;
}

void fragment() {
	// seen from below (through an outlet notch, from a stream bed under the lake's level): nothing
	if (CAMERA_POSITION_WORLD.y < v_wp.y) discard;
	vec2 p = v_wp.xz;
	vec2 wd = normalize(wind_dir + vec2(1e-5));
	float g = wind_gust(p) * min(wind_strength, 1.5);
	vec2 f1 = wd * drift;
	vec2 f2 = (wd * 0.7 + vec2(-wd.y, wd.x) * 0.5) * drift * 0.6;
	vec2 a = texture(n1, (p - TIME * f1) / size1).xy * 2.0 - 1.0;
	vec2 b = texture(n2, (p - TIME * f2) / size2).xy * 2.0 - 1.0;
	float dist = length(v_wp - CAMERA_POSITION_WORLD);
	float k = (ripple + gust_ripple * g) / (1.0 + dist * 0.03);
	vec3 n = normalize(vec3((a.x + b.x) * k, 1.0, -(a.y + b.y) * k));
	float d = max(v_depth, 0.0);
	ALBEDO = mix(shallow_color, deep_color, smoothstep(0.0, clarity, d));
	ROUGHNESS = roughness_v + 0.06 * g;
	float spec;
	vec3 em;
	water_reflect(n, v_wp, CAMERA_POSITION_WORLD, spec, em);
	SPECULAR = spec;
	EMISSION = em;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALPHA = smoothstep(0.0, edge_fade, v_depth) * mix(shallow_alpha, 1.0, smoothstep(0.0, clarity * 0.7, d));
}
