// Far room v4: storm glass. One unshaded alpha layer (cheap, like assets/shared/materials/glass_clear),
// greyer than clear glass, with ragged rime in the lower corners and along the bottom, a few ice
// pellets frozen to the pane, and hail ticking against it: each 3.5 cm cell gets a pellet that
// flashes white and slides a little, at a random moment, every `1/(hit_rate x cell area)` seconds.
// Per pane: instance uniform `pane_size` (metres) on each MeshInstance3D (QuadMesh, UV 0..1).
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.3, 0.32, 0.33, 1.0);
uniform float base_alpha : hint_range(0.0, 1.0) = 0.42;
uniform float edge_alpha : hint_range(0.0, 1.0) = 0.45;
uniform float fresnel_power = 3.0;
uniform vec4 reflect_color : source_color = vec4(0.42, 0.41, 0.4, 1.0);
uniform vec4 rime_color : source_color = vec4(0.62, 0.65, 0.68, 1.0);
uniform float rime_depth = 0.05;
uniform float rime_corner = 0.11;
uniform float rime_alpha : hint_range(0.0, 1.0) = 0.7;
uniform vec4 ice_color : source_color = vec4(0.88, 0.91, 0.94, 1.0);
uniform float light = 1.0;          // follows the weather (fr_storm_light.gd): 1 day storm, ~0.3 night
// Seen from OUTSIDE (front faces: the panes face +Z, out of the room) the glass is a dull storm-grey
// reflection that hides most of the lit room, so from across the crevasse the windows don't glow.
uniform vec4 outside_color : source_color = vec4(0.5, 0.52, 0.55, 1.0);
uniform float outside_alpha : hint_range(0.0, 1.0) = 0.92;
uniform float room_light = 0.22;   // inside face: rime and hail catch the lamps even when the storm is dark
uniform float hit_rate = 40.0;      // impacts per m^2 per second
uniform float stuck_density = 120.0; // frozen pellets per m^2 at the bottom of the pane
instance uniform vec2 pane_size = vec2(1.0, 1.0);

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}
float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
	float a = 0.5;
	float s = 0.0;
	for (int i = 0; i < 4; i++) {
		s += a * vnoise(p);
		p *= 2.03;
		a *= 0.5;
	}
	return s;
}

void fragment() {
	vec2 m = vec2(UV.x, 1.0 - UV.y) * pane_size;   // metres from the pane's bottom-left
	// rime: heaviest along the bottom and in the lower corners, ragged and crystalline
	float n = fbm(m * 38.0);
	float ds = min(m.x, pane_size.x - m.x);
	float dt = pane_size.y - m.y;
	float edge = min(m.y, min(ds * 4.0, dt * 6.0));
	float corner = min(length(vec2(ds, m.y)), length(vec2(ds, dt)) * 1.8);
	float rime = max(1.0 - smoothstep(0.0, rime_depth, edge - (n - 0.5) * 0.05),
		1.0 - smoothstep(0.0, rime_corner, corner - (n - 0.5) * 0.08));
	rime *= 0.45 + 0.55 * fbm(m * 110.0 + 7.0);

	// frozen pellets, denser toward the bottom
	vec2 sc = vec2(0.022);
	vec2 sid = floor(m / sc);
	vec2 sf = fract(m / sc);
	float sp = stuck_density * sc.x * sc.y * mix(1.0, 0.15, clamp(m.y / 0.8, 0.0, 1.0));
	float has = step(hash21(sid + 11.0), sp);
	vec2 spos = vec2(hash21(sid + 2.0), hash21(sid + 5.0)) * 0.6 + 0.2;
	float srad = 0.07 + 0.09 * hash21(sid + 9.0);
	float stuck = has * (1.0 - smoothstep(srad * 0.6, srad, length(sf - spos)));

	// hail ticking: one impact per cell at a random phase; a short flash that slides down a little
	vec2 cs = vec2(0.035);
	vec2 cid = floor(m / cs);
	vec2 cf = fract(m / cs);
	float period = 1.0 / (hit_rate * cs.x * cs.y);
	float t = mod(TIME + hash21(cid) * period, period);
	vec2 hpos = vec2(hash21(cid + 3.1), hash21(cid + 7.7)) * 0.6 + 0.2 - vec2(0.0, -t * 1.2);
	float hrad = 0.06 + 0.08 * hash21(cid + 1.3);
	float tick = exp(-t * 7.0) * (1.0 - smoothstep(hrad * 0.5, hrad, length(cf - hpos)));

	float ndv = clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	float f = pow(1.0 - ndv, fresnel_power);
	vec3 col = mix(tint.rgb, reflect_color.rgb, clamp(f * 1.5, 0.0, 1.0)) * light;
	float a = mix(base_alpha, edge_alpha, f);
	if (FRONT_FACING) {
		col = outside_color.rgb * light;
		a = max(outside_alpha, a);
	}
	float il = FRONT_FACING ? light : max(light, room_light);
	col = mix(col, rime_color.rgb * il, rime * rime_alpha);
	a = mix(a, 1.0, rime * rime_alpha);
	float ice = max(stuck * 0.8, tick);
	col = mix(col, ice_color.rgb * il, ice);
	a = mix(a, 1.0, ice * 0.9);
	ALBEDO = col;
	ALPHA = clamp(a, 0.0, 1.0);
}
