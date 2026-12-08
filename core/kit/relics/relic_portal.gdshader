// "A different sky" seen through a doorway (RelicDoorway `portal`): an unshaded card in the opening that
// draws a sky by view direction, so it reads as distance, not as a painted picture: a gradient from
// `horizon` to `zenith`, a sun disc and glow toward `sun_dir` (in the doorway's space: -Z is the far
// side seen from the front), a sea below the horizon that mirrors the sky darker. Fog-free, so it stays
// bright across the haze; no light is cast (rule: emissive only).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;

uniform vec4 zenith : source_color = vec4(0.22, 0.20, 0.42, 1.0);
uniform vec4 horizon : source_color = vec4(1.0, 0.52, 0.28, 1.0);
uniform vec4 sun : source_color = vec4(1.0, 0.85, 0.55, 1.0);
uniform vec4 sea : source_color = vec4(0.16, 0.12, 0.2, 1.0);
uniform vec3 sun_dir = vec3(0.0, 0.06, -1.0);
uniform float energy = 1.0;
uniform float horizon_y = 0.0;      // tilt of the far horizon (elevation, -1..1)
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;

varying vec3 view_dir;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// the direction in the portal node's own space, so the sky turns with the doorway
	view_dir = (inverse(mat3(MODEL_MATRIX)) * normalize(wp - CAMERA_POSITION_WORLD));
}

void fragment() {
	vec3 d = normalize(view_dir);
	// seen from the back, look the other way through the same sky
	if (d.z > 0.0) d.z = -d.z;
	float el = d.y - horizon_y;
	vec3 sky = mix(horizon.rgb, zenith.rgb, smoothstep(0.0, 0.55, el));
	vec3 s = normalize(sun_dir);
	float sd = max(dot(d, s), 0.0);
	sky += sun.rgb * (pow(sd, 18.0) * 0.6 + pow(sd, 400.0) * 3.0);
	// banded cloud
	float c = texture(noise_tex, vec2(d.x / max(el + 0.08, 0.05) * 0.08, 0.3 / max(el + 0.08, 0.05) * 0.04)).g;
	sky = mix(sky, sky * vec3(0.75, 0.6, 0.7), smoothstep(0.55, 0.75, c) * smoothstep(0.0, 0.05, el) * 0.7);
	vec3 below = mix(sea.rgb, horizon.rgb * 0.7 + sun.rgb * pow(sd, 6.0) * 0.6, smoothstep(-0.25, 0.0, el));
	vec3 col = el > 0.0 ? sky : below;
	ALBEDO = col * energy;
}
