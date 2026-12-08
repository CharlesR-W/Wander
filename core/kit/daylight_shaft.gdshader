// Fake sun shaft through a window (DaylightWindow): additive, unshaded, soft at the prism's edges, fading
// along the beam, where it meets surfaces (depth) and close to the camera. No lights, no shadows.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 color = vec3(1.0, 0.7, 0.45);
uniform float strength = 0.05;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;

void fragment() {
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);           // 0 at the prism's long edges
	float along = (1.0 - UV.y);
	float a = strength * smoothstep(0.0, 0.5, across) * along * smoothstep(0.0, 0.08, UV.y);
	// view-dependent: faces seen edge-on (looking along the beam's side) read thicker
	a *= mix(0.5, 1.0, 1.0 - abs(dot(NORMAL, VIEW)));
	float d = texture(depth_tex, SCREEN_UV).r;
	vec4 sp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	float scene_z = -sp.z / sp.w;
	float here_z = -VERTEX.z;
	a *= smoothstep(0.0, 0.35, scene_z - here_z);          // soft where it meets walls and floor
	a *= smoothstep(0.3, 1.2, here_z);                     // fade near the camera
	ALBEDO = color * a;
	ALPHA = 1.0;
}
