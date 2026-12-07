// Snow/hail flakes for core/kit/weather.gd (one material per particle layer).
// Velocity-aligned soft streak (alignment comes from GPUParticles3D.transform_align), faint emission so
// they read in daylight, fade near the camera.
// Lighting: flakes are thin camera-facing quads, so ordinary (Lambert) lighting from a lamp overhead hits
// them edge-on and adds almost nothing. light() instead scatters every lamp regardless of the quad's angle,
// with a forward-scattering phase (a flake with the lamp behind it glows brightest), so snow streaks
// visibly through each lamp's pool at night. Directional lights (the sun) are scaled by `sun_scatter`
// so a sunny state doesn't light every flake to white. Per pixel; shadows are not sampled.
// Flakes whose centre lies inside one of `cull_boxes` (the Indoors volumes near the camera, mapped to
// the unit cube) collapse to nothing: snow never shows inside a room, even under glass roofs the
// collision heightfield can't see, or right after a camera jump before the heightfield re-renders.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, shadows_disabled;

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D dot_tex : source_color, filter_linear, repeat_disable;
uniform vec3 emission_color : source_color = vec3(1.0);
uniform float emission_energy = 0.5;
uniform float fade_near = 0.15;
uniform float fade_far = 0.9;
uniform mat4 cull_boxes[8];
uniform int cull_count = 0;
uniform float lamp_scatter = 1.5;
uniform float sun_scatter = 0.25;

void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz;
	for (int i = 0; i < cull_count; i++) {
		vec3 l = (cull_boxes[i] * vec4(c, 1.0)).xyz;
		if (all(lessThanEqual(abs(l), vec3(1.0)))) {
			VERTEX = vec3(0.0);
		}
	}
}

void fragment() {
	vec4 t = texture(dot_tex, UV);
	ALBEDO = albedo.rgb * COLOR.rgb;
	ALPHA = albedo.a * COLOR.a * t.a * smoothstep(fade_near, fade_far, length(VERTEX));
	EMISSION = emission_color * emission_energy * t.a;
}

void light() {
	// VIEW points to the camera, LIGHT to the light: -dot = 1 when the lamp is right behind the flake
	float back = clamp(-dot(VIEW, LIGHT), 0.0, 1.0);
	float b2 = back * back;
	float phase = 0.6 + 1.9 * b2 * b2;
	float k = LIGHT_IS_DIRECTIONAL ? sun_scatter : lamp_scatter;
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * (phase * k / PI);
}
