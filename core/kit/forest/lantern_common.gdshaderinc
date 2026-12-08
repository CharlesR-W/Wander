// Shared by lantern_body / lantern_glass / lantern_halo (core/kit/forest/lantern_mesh.gd).
// One lantern instance: MODEL_MATRIX origin = the top of the lantern (where the cord meets the cap
// loop); the cord runs up from there. INSTANCE_CUSTOM = (wave rank 0..1, phase 0..1, cord length m,
// brightness variation 0..1). A single HangingLantern is a MultiMesh of one with rank 0, soft 1.
// Brightness b = clamp((lit - rank * (1 - soft)) / soft): with soft = 1 it is just `lit`; in a
// LanternCloud, raising `lit` 0 -> 1 lights the lanterns in rank (distance) order with a soft front.

instance uniform float lit = 0.0;
instance uniform float soft = 1.0;
instance uniform float glow = 4.0;
instance uniform vec4 glow_color : source_color = vec4(1.0, 0.66, 0.32, 1.0);
instance uniform float flicker = 0.08;
instance uniform float sway = 0.035;

const float GLASS_Y = -0.26;   // globe centre below the instance origin (lantern_mesh.gd GLASS_Y)
const float GLASS_R = 0.15;

float lantern_b(vec4 ic) {
	float s = max(soft, 0.001);
	float b = clamp((lit - ic.r * (1.0 - s)) / s, 0.0, 1.0);
	b = b * b * (3.0 - 2.0 * b);
	return b * mix(0.7, 1.0, ic.a);
}

float lantern_flicker(vec4 ic, float time) {
	float p = ic.g * 61.0;
	float n = (0.5 + 0.5 * sin(time * 11.0 + p)) * (0.5 + 0.5 * sin(time * 6.7 + p * 1.7));
	return 1.0 - flicker * n;
}

// Cord length in mesh units (the instance may be scaled).
float lantern_cord(vec4 ic, mat4 model) {
	return ic.b / max(length(model[0].xyz), 0.001);
}

// The swing: a small rotation about the cord's top (0, cord, 0).
mat3 lantern_rot(vec4 ic, float time) {
	float ph = ic.g * 6.2832;
	float ax = sway * sin(time * 0.9 + ph);
	float az = sway * 0.7 * sin(time * 0.67 + ph * 1.3);
	float cx = cos(ax), sx = sin(ax), cz = cos(az), sz = sin(az);
	mat3 rx = mat3(vec3(1.0, 0.0, 0.0), vec3(0.0, cx, sx), vec3(0.0, -sx, cx));
	mat3 rz = mat3(vec3(cz, sz, 0.0), vec3(-sz, cz, 0.0), vec3(0.0, 0.0, 1.0));
	return rz * rx;
}

vec3 lantern_swing(vec3 v, float cord, mat3 r) {
	vec3 top = vec3(0.0, cord, 0.0);
	return r * (v - top) + top;
}
