shader_type spatial;
// Rain torn off a loop downwind, lit by the charge it left. Each instance is one streak; INSTANCE_CUSTOM is its luck.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;
#include "res://places/armillary/parts/exterior/charge.gdshaderinc"
uniform float radius = 77.4;
uniform float width = 4.5;
uniform float thick = 1.2;
uniform bool washer = false;
uniform vec3 e1; uniform vec3 e2; uniform vec3 axis;      // in world space
uniform vec3 centre;
uniform vec3 wind = vec3(-34.0, -5.0, 0.0);
uniform float reach = 9.0;
uniform float bright = 1.0;
varying vec3 tint;
void vertex() {
	vec4 r = INSTANCE_CUSTOM;
	float life = reach / length(wind), ph = fract(TIME / life * (0.7 + 0.6 * r.w) + r.z * 7.0), cyc = floor(TIME / life * (0.7 + 0.6 * r.w) + r.z * 7.0);
	float along = fract(r.x + cyc * 0.381966), w = fract(r.y + cyc * 0.6180);
	float a = along * TAU;
	vec3 rad = e1 * cos(a) + e2 * sin(a);
	float off = (w - 0.5) * width;
	vec3 p = centre + (washer ? rad * (radius - off) + axis * (r.w - 0.5) * thick : rad * (radius + (r.w - 0.5) * thick) + axis * off);
	vec4 q = charge_lin(vec2(along, w));
	vec3 wob = vec3(0.0, sin(r.x * 91.0 + ph * 5.0), sin(r.y * 77.0 + ph * 4.0)) * ph * 0.9;
	p += wind * life * ph + wob;
	vec3 dir = normalize(wind + vec3(0.0, cos(r.x * 91.0 + ph * 5.0), cos(r.y * 77.0 + ph * 4.0)) * 4.0);
	vec3 cam = CAMERA_POSITION_WORLD, to = cam - p; float d = length(to);
	vec3 side = normalize(cross(dir, to));
	float hw = max(0.006, d * 0.0007), len = 0.5 + 0.9 * r.w;
	vec3 wp = p + dir * VERTEX.y * len + side * VERTEX.x * hw;
	float amount = (lit(q.r) + lit(q.g)) * (1.0 - ph) * (1.0 - ph) * smoothstep(0.0, 0.06, ph) * (0.006 / hw + 0.15);
	tint = (RED * lit(q.r) + VIOLET * lit(q.g)) * (1.0 - ph) * (1.0 - ph) * smoothstep(0.0, 0.06, ph) * (1.0 - smoothstep(70.0, 190.0, d)) * smoothstep(0.6, 2.5, d) * glow * bright * clamp(0.0075 / hw + 0.12, 0.0, 1.0);
	if (amount < 0.004) wp = vec3(0.0, -1.0e5, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(wp, 1.0)).xyz;
}
void fragment() {
	float e = 1.0 - abs(UV.y * 2.0 - 1.0);
	ALBEDO = tint * e * (1.0 - abs(UV.x * 2.0 - 1.0));
}
