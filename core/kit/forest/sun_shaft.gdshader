// Fake god-ray shafts for SunPatch (core/kit/forest/sun_patch.gd): each shaft is one quad turned about
// its own axis (the sun direction) to face the camera; additive, unshadowed, no fog (it fades with
// distance itself). Brightest looking toward the sun (forward scatter), soft where it meets the ground
// (depth fade), gone within `near_fade` m of the eye so walking through one never floods the screen.
// Vertex data (SunPatch): VERTEX = point on the axis, UV.x = -1..1 across, UV.y = 0 ground .. 1 top,
// UV2.x = width (m), UV2.y = brightness.
shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, fog_disabled, shadows_disabled;

uniform vec3 axis_local = vec3(0.0, 1.0, 0.0);   // toward the sun, in the node's space
uniform vec3 color : source_color = vec3(1.0, 0.9, 0.7);
uniform float strength = 0.08;
uniform float near_fade = 3.0;
uniform float far_fade = 90.0;
uniform float ground_soft = 1.5;    // m of depth fade where the shaft meets geometry
uniform float forward = 0.65;       // share of the brightness that needs you to look toward the sun
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform float drift = 0.02;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;

varying vec3 v_wpos;
varying vec3 v_axis;
varying float v_bright;

void vertex() {
	vec3 axis = normalize((MODEL_MATRIX * vec4(axis_local, 0.0)).xyz);
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 to_cam = CAMERA_POSITION_WORLD - w;
	vec3 side = normalize(cross(axis, to_cam));
	w += side * UV.x * UV2.x * 0.5;
	v_wpos = w;
	v_axis = axis;
	v_bright = UV2.y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	float across = 1.0 - abs(UV.x);
	float a = across * across * (3.0 - 2.0 * across);
	float along = smoothstep(0.0, 0.08, UV.y) * (1.0 - smoothstep(0.55, 1.0, UV.y));
	vec3 vd = normalize(v_wpos - CAMERA_POSITION_WORLD);
	float fw = pow(max(dot(vd, v_axis), 0.0), 3.0);
	float dist = length(v_wpos - CAMERA_POSITION_WORLD);
	float fade = smoothstep(near_fade * 0.4, near_fade, dist) * (1.0 - smoothstep(far_fade * 0.6, far_fade, dist));
	// soft where it meets the ground
	float depth = texture(depth_tex, SCREEN_UV).r;
	vec4 ndc = vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	vec4 vpos = INV_PROJECTION_MATRIX * ndc;
	vpos.xyz /= vpos.w;
	float scene_d = -vpos.z;
	float frag_d = -VERTEX.z;
	float soft = clamp((scene_d - frag_d) / ground_soft, 0.0, 1.0);
	float n = texture(noise_tex, vec2(UV.x * 0.15 + v_bright * 3.1, UV.y * 0.6 - TIME * drift)).g;
	float k = a * along * fade * soft * (1.0 - forward + forward * fw) * (0.55 + 0.9 * n) * v_bright;
	ALBEDO = color * strength * k;
}
