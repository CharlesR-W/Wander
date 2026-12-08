shader_type spatial;
// The trunk door's moving leaf and its little inner room (assets/shared/prefabs/forest/dwelling/trunk_door.gd).
// A plain PBR material (UV-mapped, so nothing swims when the leaf swings), plus one trick: the trunk's
// bark runs across the opening a few cm behind the door face, so behind an open leaf you would see
// bark, not the room. For every fragment seen THROUGH the opening (the camera ray crosses the
// opening's outline at the face plane and at the back of the reveal), the depth written is pulled
// forward to just behind the face plane (monotonic along the ray, so leaf and room still sort
// correctly among themselves) and beats the bark. Room fragments not seen through the opening are
// discarded, so the room never shows through the trunk's sides. trunk_door.gd fills the uniforms
// from the door's StandardMaterial3Ds and keeps `door_inv` (world -> door local) up to date.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_normal = false;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 rough_channel = vec4(1.0, 0.0, 0.0, 0.0);
uniform float roughness = 1.0;
uniform bool use_ao = false;
uniform sampler2D ao_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 ao_channel = vec4(1.0, 0.0, 0.0, 0.0);
uniform float metallic = 0.0;
uniform float specular = 0.5;
uniform vec3 uv_scale = vec3(1.0);
uniform vec3 uv_offset = vec3(0.0);
uniform vec4 emission : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_energy = 0.0;
// warm glow falling off from a point (door local); glow_radius 0 = flat emission
uniform vec3 glow_center = vec3(0.0);
uniform float glow_radius = 0.0;
uniform float glow_grain = 0.0;
// the opening, in door-local space: |x| <= open_r, y >= open_y0, half circle on top from open_hs
uniform mat4 door_inv = mat4(1.0);
uniform float open_r = 0.5;
uniform float open_hs = 1.4;
uniform float open_y0 = 0.1;
uniform float plane_front = 0.0;
uniform float plane_back = -0.08;
uniform float depth_k = 0.02;
uniform bool room = false;
// room only: ambient light fades to room_ao with depth behind the face (sky light does not reach in)
uniform float room_ao = 1.0;
uniform float room_ao_depth = 0.9;

void vertex() {
	UV = UV * uv_scale.xy + uv_offset.xy;
}

bool in_opening(vec3 c, vec3 d, float z) {
	vec3 q = c + d * ((z - c.z) / d.z);
	if (q.y < open_y0 || abs(q.x) > open_r) return false;
	if (q.y <= open_hs) return true;
	return length(vec2(q.x, q.y - open_hs)) <= open_r;
}

void fragment() {
	vec4 tex = texture(albedo_tex, UV);
	ALBEDO = albedo.rgb * tex.rgb;
	ROUGHNESS = dot(texture(rough_tex, UV), rough_channel) * roughness;
	METALLIC = metallic;
	SPECULAR = specular;
	if (use_normal) NORMAL_MAP = texture(normal_tex, UV).rgb;

	vec3 wp = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 p = (door_inv * vec4(wp, 1.0)).xyz;
	vec3 c = (door_inv * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
	float f = 1.0;
	bool through = c.z > plane_front && p.z < plane_front;
	if (through) {
		vec3 d = p - c;
		through = in_opening(c, d, plane_front) && in_opening(c, d, max(p.z, plane_back));
		if (through) f = mix((plane_front - c.z) / (p.z - c.z), 1.0, depth_k);
	}
	if (room && !through) discard;
	vec4 clip = PROJECTION_MATRIX * vec4(VERTEX * f, 1.0);
	DEPTH = clip.z / clip.w;

	float ao = use_ao ? dot(texture(ao_tex, UV), ao_channel) : 1.0;
	if (room) ao *= mix(1.0, room_ao, smoothstep(0.0, room_ao_depth, -p.z));
	AO = ao;
	float g = 1.0;
	if (glow_radius > 0.0) g = 1.0 - smoothstep(0.0, glow_radius, distance(p, glow_center));
	EMISSION = emission.rgb * emission_energy * g * mix(1.0, tex.r * 2.0, glow_grain);
}
