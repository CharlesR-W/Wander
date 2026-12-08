// A slow second cloud layer drifting over a photographed (static) vista sky: thin high wisps (or low
// scud) on a dome that always surrounds the camera at 3.9 km, in front of the sky and behind all land
// (FarLand ends at 3.8 km; the camera's far plane is 4 km). Used by assets/shared/environments/
// vista_drift.tscn, which the photographed vista_* presets instance as `Environment/Drift`.
// Why a mesh and not the sky shader: TIME in a sky shader makes Godot re-render and re-filter the
// radiance cubemap every frame (Sky process mode switches to real-time). Here the cost is one
// alpha-blended draw over the sky's pixels, and the sky, the sun and the lighting stay as they were.
// Per-instance settings (`instance_shader_parameters/...` on the node) so each preset tints its own.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled, skip_vertex_transform;

// Peak opacity of the layer (0 hides it).
instance uniform float opacity = 0.3;
// 0..1 share of the sky the wisps cover.
instance uniform float coverage = 0.45;
instance uniform vec3 lit_color : source_color = vec3(1.0, 0.98, 0.96);
instance uniform vec3 shade_color : source_color = vec3(0.72, 0.76, 0.84);
// Brightness (HDR multiplier; match the photographed clouds under the look's exposure).
instance uniform float energy = 1.6;
// Feature size (larger = bigger clouds), stretch along the wind (streaky cirrus), wind direction
// (degrees, 0 = drifting toward -Z, clockwise from above) and speed (deck heights per minute:
// 0.1 is high cirrus in a breeze, 0.6 low scud in a gale).
instance uniform float scale = 1.0;
instance uniform float stretch = 2.5;
instance uniform float wind_deg = 30.0;
instance uniform float speed = 0.12;

const float DOME_R = 3900.0;
varying vec3 v_dir;

float hash12(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
		mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	v_dir = normalize(VERTEX);
	vec3 wp = CAMERA_POSITION_WORLD + v_dir * DOME_R;
	VERTEX = (VIEW_MATRIX * vec4(wp, 1.0)).xyz;
}

void fragment() {
	vec3 d = normalize(v_dir);
	float up = max(d.y, 0.0);
	// a flat deck seen in perspective, scrolling with the wind
	float a = radians(wind_deg);
	vec2 wdir = vec2(sin(a), -cos(a));
	vec2 deck = d.xz / (up + 0.06);
	vec2 q = vec2(dot(deck, vec2(wdir.y, -wdir.x)), dot(deck, wdir));
	q.y /= stretch;
	q = q / scale - vec2(0.0, TIME * speed / 60.0) / scale;
	float n = vnoise(q * 1.3) * 0.5 + vnoise(q * 2.9 + 7.1) * 0.27 + vnoise(q * 6.1 + 3.3) * 0.15 + vnoise(q * 12.7) * 0.08;
	float th = mix(0.78, 0.3, clamp(coverage, 0.0, 1.0));
	float dens = smoothstep(th, th + 0.22, n);
	// fade toward the horizon (the deck thins into the haze) and in the zenith's foreshortening
	float fade = smoothstep(0.03, 0.22, d.y);
	ALBEDO = mix(shade_color, lit_color, smoothstep(0.0, 0.7, dens)) * energy;
	ALPHA = clamp(dens * opacity * fade, 0.0, 1.0);
}
