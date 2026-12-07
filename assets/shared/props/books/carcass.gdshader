// ShelfRun carcass (sides, boards, plinth): a cheap stand-in for a world-triplanar StandardMaterial3D.
// One albedo fetch per pixel, projected on the box face the pixel belongs to, using the instance's own
// axes so wood grain runs along each board whatever the run's yaw. No normal/roughness maps: at shelf
// scale they are invisible, and triplanar textured materials cost ~9 fetches per pixel on the UHD 630.
shader_type spatial;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_tex = true;
uniform vec4 tint : source_color = vec4(1.0);
uniform float uv_scale = 2.0;
uniform float roughness = 0.75;

varying vec2 puv;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 ax = normalize(MODEL_MATRIX[0].xyz);
	vec3 ay = normalize(MODEL_MATRIX[1].xyz);
	vec3 az = normalize(MODEL_MATRIX[2].xyz);
	vec3 n = abs(NORMAL);   // object space: the unit box's face normal
	if (n.y > 0.5) puv = vec2(dot(wp, ax), dot(wp, az));        // top/bottom: grain along X
	else if (n.z > 0.5) puv = vec2(dot(wp, ax), -dot(wp, ay));  // front/back
	else puv = vec2(dot(wp, az), -dot(wp, ay));                 // left/right
}

void fragment() {
	vec3 c = tint.rgb;
	if (use_tex) c *= texture(albedo_tex, puv * uv_scale).rgb;
	ALBEDO = c;
	ROUGHNESS = roughness;
}
