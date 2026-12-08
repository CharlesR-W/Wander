// Surf for core/kit/ambient/shoreline.gd: a transparent strip on the sea around a Terrain's coast.
// UV.x = metres along the coast, UV.y = metres from the waterline (negative = toward land, under the
// beach, hidden by it). Waves come in as foam lines, wash up (the strip rises with each wave, so its edge
// runs up the beach slope) and leave a lacy edge as they draw back.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert, specular_disabled, shadows_disabled;

uniform vec3 foam_color : source_color = vec3(0.92, 0.95, 0.96);
uniform vec3 sheet_color : source_color = vec3(0.16, 0.22, 0.22);
uniform float period = 7.0;        // s between waves
uniform float swash = 0.09;        // m the water surface rises as a wave runs up
uniform float width = 9.0;         // m of surf zone seaward of the waterline
uniform float opacity = 0.85;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying float v_phase;

// wave count at a point of the shore; neighbouring stretches are a little out of step
float wave_t(float along) {
	return TIME / period + sin(along * 0.045) * 0.35 + sin(along * 0.013 + 1.7) * 0.4;
}

float wave_phase(float along) {
	return fract(wave_t(along));
}

void vertex() {
	float ph = wave_phase(UV.x);
	v_phase = ph;
	// run-up: quick rise over the first third, slow fall
	float up = ph < 0.3 ? smoothstep(0.0, 0.3, ph) : 1.0 - smoothstep(0.3, 1.0, ph);
	VERTEX.y += swash * up;
}

void fragment() {
	float d = UV.y;                       // m seaward of the still waterline
	float ph = v_phase;
	vec2 nuv = vec2(UV.x, d) * 0.12;
	float n = texture(noise_tex, nuv + vec2(TIME * 0.01, 0.0)).r;
	float n2 = texture(noise_tex, nuv * 3.1 - vec2(0.0, TIME * 0.03)).r;
	// the breaker line: from `width` m out to the waterline over the first 45% of the cycle
	float lp = width * (1.0 - smoothstep(0.0, 0.45, ph));
	float alive = 1.0 - smoothstep(0.4, 0.6, ph);
	// broken into lengths along the shore that change from wave to wave
	float seg = smoothstep(0.3, 0.6, texture(noise_tex, vec2(UV.x * 0.004, floor(wave_t(UV.x)) * 0.37)).r);
	float line = smoothstep(0.7 + 1.0 * n, 0.0, abs(d - lp)) * alive * (0.25 + 0.75 * seg);
	// foam trailing seaward of the line
	float trail = smoothstep(lp + 4.0, lp, d) * step(lp, d) * 0.45 * alive;
	// the edge: a band at the waterline that widens as the wave arrives and thins as it drains
	float ew = 0.8 + 2.2 * (1.0 - smoothstep(0.3, 1.0, ph));
	float edge = smoothstep(ew, 0.0, d);
	// lace left behind on the backwash
	float lace = smoothstep(0.55, 0.75, n2) * smoothstep(6.0, 0.0, d) * 0.7;
	float foam = max(max(line, trail), max(edge, lace)) * smoothstep(0.2, 0.5, n * 0.7 + 0.25);
	foam *= 1.0 - smoothstep(width * 0.85, width, d);
	float sheet = 0.3 * smoothstep(4.0, 0.0, d);
	ALBEDO = mix(sheet_color, foam_color, smoothstep(0.0, 0.3, foam));
	ALPHA = clamp(max(foam, sheet) * opacity, 0.0, 1.0);
	ROUGHNESS = mix(0.08, 0.85, foam);
	// always lit as facing up (seen from above the strip is a back face, whose normal Godot flips)
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
