shader_type spatial;
render_mode unshaded, cull_disabled;
// Plan view of walkable ground (Snowfield/Terrain with plan_visible, Terrain shape "map"): hill shade
// from the north-west, height tint, contours every `contour` m (darker every 5th), sea below
// `water_level`, painted paths (Terrain paint map R) light.
uniform float y_min = 0.0;
uniform float y_max = 50.0;
uniform float water_level = -1000.0;
uniform float contour = 5.0;
uniform sampler2D paint_map : filter_linear, repeat_disable;
uniform bool use_paint = false;
uniform vec4 paint_rect = vec4(0.0);
varying vec3 wpos;
varying vec3 wn;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float h = clamp((wpos.y - y_min) / max(y_max - y_min, 0.01), 0.0, 1.0);
	vec3 c = mix(vec3(0.24, 0.3, 0.2), vec3(0.62, 0.58, 0.48), h);
	float shade = clamp(dot(normalize(wn), normalize(vec3(-0.6, 1.0, -0.6))), 0.0, 1.0);
	c *= 0.35 + 0.8 * shade;
	if (use_paint) {
		float pr = texture(paint_map, (wpos.xz - paint_rect.xy) / paint_rect.zw).r;
		c = mix(c, vec3(0.85, 0.74, 0.55), smoothstep(0.4, 0.7, pr) * 0.8);
	}
	float f = wpos.y / contour;
	float d = abs(fract(f + 0.5) - 0.5) / max(fwidth(f), 1e-4);
	float major = step(abs(fract(wpos.y / (contour * 5.0) + 0.5) - 0.5) * contour * 5.0, contour * 0.5);
	float line = (1.0 - smoothstep(0.5, 1.5, d)) * step(1e-5, fwidth(f));   // no line over a flat at a contour height
	c *= 1.0 - line * mix(0.25, 0.55, major);
	if (wpos.y < water_level) c = mix(vec3(0.1, 0.2, 0.3), vec3(0.18, 0.32, 0.45), clamp((wpos.y - water_level + 8.0) / 8.0, 0.0, 1.0));
	ALBEDO = c;
}
