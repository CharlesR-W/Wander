// ShelfRun back panel (one instance per bay): the carcass colour/texture with baked occlusion,
// darker just under each board, at the contact with the board below and beside each side, so the
// shelves read as recesses even under flat ceiling light.
// INSTANCE_CUSTOM = (bay centre x, bay inner width, board-offset code, 0) in the run's local metres;
// code holds each inner board's slot offset (-1/0/+1) as base-3 digits (board 1 = lowest digit).
shader_type spatial;

uniform vec3 albedo : source_color = vec3(0.86, 0.87, 0.86);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool use_tex = false;
uniform float uv_scale = 2.0;
uniform float roughness = 0.8;
uniform float y0 = 0.11;        // top of the bottom board
uniform float pitch = 0.31;     // nominal shelf pitch
uniform float slot = 0.032;
uniform float bt = 0.024;       // board thickness
uniform int levels = 7;
uniform float height = 2.3;
uniform float strength = 1.0;

varying vec2 lp;
varying flat vec2 bay;
varying flat float code;

void vertex() {
	bay = INSTANCE_CUSTOM.xy;
	code = INSTANCE_CUSTOM.z;
	lp = vec2(bay.x + VERTEX.x * bay.y, height * 0.5 + VERTEX.y * height);
}

float board_top(int k) {
	if (k <= 0) return y0;
	if (k >= levels) return y0 + float(levels) * pitch;
	float d = mod(floor(code / pow(3.0, float(k - 1))), 3.0) - 1.0;
	return y0 + float(k) * pitch + d * slot;
}

void fragment() {
	vec3 col = albedo;
	if (use_tex) col *= texture(albedo_tex, lp * uv_scale).rgb;
	float ao = 1.0;
	float top = y0 + float(levels) * pitch - bt;
	if (lp.y > y0 && lp.y < top) {
		// find the shelf this fragment is in
		float lo = y0;
		float hi = board_top(1) - bt;
		for (int k = 1; k < levels; k++) {
			float t = board_top(k);
			if (lp.y >= t) { lo = t; hi = board_top(k + 1) - bt; }
		}
		float d = clamp((lp.y - lo) / max(hi - lo, 0.01), 0.0, 1.0);
		ao *= mix(1.0, 0.42, smoothstep(0.4, 1.0, d));     // under the board above
		ao *= mix(0.75, 1.0, smoothstep(0.0, 0.1, d));     // contact with the board below
		float e = min(lp.x - (bay.x - bay.y * 0.5), (bay.x + bay.y * 0.5) - lp.x);
		ao *= mix(0.65, 1.0, smoothstep(0.0, 0.16, e));   // beside each side
		ao *= 0.85;                                         // deep in the carcass, generally
	}
	ALBEDO = col * mix(1.0, ao, strength);
	ROUGHNESS = roughness;
}
