// A boiling spot on a hot spring (core/kit/volcanic/geo_hot_spring.gd): one flat alpha disc a centimetre
// over the water. Rings pulse out from the middle where the water domes up, and bubbles swell and burst
// round it (each a ring that grows and fades on its own period). No screen reads, no lights.
// Drawn after the water (render_priority 1; the lake is 0).
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;

uniform vec3 foam : source_color = vec3(0.92, 0.95, 0.95);
uniform float strength = 1.0;   // overall opacity
uniform float speed = 1.0;      // boil rate
uniform int bubbles = 12;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;    // -1..1 across the disc
	float r = length(p);
	float t = TIME * speed;
	// the dome: a pale mound of water in the middle, swelling in surges
	float surge = 0.55 + 0.45 * sin(t * 2.3) * sin(t * 0.9 + 1.3);
	float dome = smoothstep(0.32, 0.0, r) * (0.12 + 0.2 * surge);
	// rings running out from the dome
	float w = sin(r * 26.0 - t * 7.0);
	float rings = smoothstep(0.55, 1.0, w) * smoothstep(0.85, 0.15, r) * (0.25 + 0.3 * surge);
	// bubbles: rings that grow and burst, scattered round the middle
	float b = 0.0;
	for (int i = 0; i < bubbles; i++) {
		float fi = float(i);
		float per = mix(0.7, 1.9, hash(fi + 1.0));
		float cyc = t / per + hash(fi + 7.0);
		float k = floor(cyc);
		float f = fract(cyc);
		float ang = 6.2832 * hash(fi * 3.1 + k * 1.7);
		float rad = 0.5 * sqrt(hash(fi * 5.3 + k * 2.9));
		vec2 c = vec2(cos(ang), sin(ang)) * rad;
		float rb = mix(0.02, 0.11, f);
		float d = abs(length(p - c) - rb);
		b += smoothstep(0.03, 0.0, d) * (1.0 - f) * 0.9;
		b += smoothstep(rb, 0.0, length(p - c)) * (1.0 - f) * 0.25;   // the bubble's cap
	}
	float a = clamp(dome + rings + b, 0.0, 1.0) * smoothstep(1.0, 0.75, r) * strength;
	ALBEDO = foam;
	EMISSION = foam * 0.35;
	ROUGHNESS = 0.25;
	SPECULAR = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ALPHA = a;
}
