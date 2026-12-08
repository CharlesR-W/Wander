// Shared wind for vegetation (core/kit/ambient/, docs/recipes/ambient-life.md).
// `#include "res://core/kit/ambient/wind.gdshaderinc"` in a spatial shader, then in vertex():
//     float g;   // gust 0..1 here, for wind_sheen_factor() (pass it to fragment() in your own varying)
//     VERTEX += wind_offset(world_origin_or_vertex, weight, MODEL_MATRIX, g);   // weight 0 at the root, 1 at the top
// and optionally in fragment(): ALBEDO *= wind_sheen_factor(v_gust);
// Gusts are patches of value noise (`wind_gust_size` m) that travel downwind at `wind_speed` m/s, so a
// field shows waves rolling across it. An AmbientWind node (core/kit/ambient/ambient_wind.gd) drives the
// uniforms on every material that has them (wind_driven = true, wind_scroll each frame); without one the
// material runs on its own defaults with TIME. The same noise is evaluated on the CPU by AmbientWind.gust_at().

uniform vec2 wind_dir = vec2(0.6, -0.8);    // unit, world XZ, the way the wind blows
uniform float wind_speed = 4.0;              // m/s the gust pattern travels
uniform float wind_strength = 1.0;           // 0 calm, 1 breeze, 2 strong wind
uniform float wind_gust_size = 26.0;         // m, size of a gust patch
uniform vec2 wind_scroll = vec2(0.0);        // set by AmbientWind (distance the pattern has moved)
uniform bool wind_driven = false;
uniform float sway = 0.12;                   // m at weight 1 in a full gust at strength 1
uniform float wind_flutter = 0.3;            // share of sway that is quick back-and-forth
uniform float wind_sheen = 0.18;             // albedo lift in a gust (blades bending show paler)

float wind_hash(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float wind_vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = wind_hash(i);
	float b = wind_hash(i + vec2(1.0, 0.0));
	float c = wind_hash(i + vec2(0.0, 1.0));
	float d = wind_hash(i + vec2(1.0, 1.0));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

vec2 wind_scroll_now() {
	return wind_driven ? wind_scroll : wind_dir * wind_speed * TIME;
}

// 0 (lull) .. 1 (gust) at a world XZ position.
float wind_gust(vec2 xz) {
	vec2 q = (xz - wind_scroll_now()) / wind_gust_size;
	float n = wind_vnoise(q) * 0.65 + wind_vnoise(q * 2.3 + vec2(17.0, 5.0)) * 0.35;
	return smoothstep(0.32, 0.78, n);
}

// World-space offset for a vertex. `at` is a world position (the plant's origin for rigid cards, the
// vertex for big trees), `weight` 0..1 (0 at the root), model = MODEL_MATRIX (offset returned in model
// space, so add it to VERTEX).
vec3 wind_offset(vec3 at, float weight, mat4 model, out float g) {
	g = wind_gust(at.xz);
	float ph = dot(at.xz, vec2(0.37, 0.23));
	float lean = 0.25 + 0.75 * g;
	float flick = sin(TIME * (2.1 + 1.3 * g) + ph) * 0.6 + sin(TIME * 3.7 + ph * 2.1) * 0.4;
	vec2 d = normalize(wind_dir + vec2(1e-5));
	vec2 side = vec2(-d.y, d.x);
	float s = sway * wind_strength * weight;
	vec2 w = d * s * (lean * (1.0 - wind_flutter) + flick * wind_flutter * (0.4 + 0.6 * g))
		+ side * s * wind_flutter * 0.5 * sin(TIME * 1.7 + ph * 1.3) * (0.3 + 0.7 * g);
	vec3 world = vec3(w.x, -0.25 * s * lean * lean * weight, w.y);   // a bent stem is a little shorter
	return (inverse(mat3(model)) * world);
}

float wind_sheen_factor(float gust) {
	return 1.0 + wind_sheen * wind_strength * (gust - 0.35);
}
