// Near-range book for ShelfRun (core/kit/shelf_run.gd) and loose books.
// Mesh: unit box centred on the origin with only front (+Z, the spine), top, bottom and sides.
// The instance transform scales it to the book (x = thickness, y = height, z = depth).
// INSTANCE_CUSTOM = spine rect in the atlas (u0, v0, u1, v1); u0 > u1 mirrors the spine.
shader_type spatial;
render_mode cull_back;

uniform sampler2D spines : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 page_color : source_color = vec3(0.76, 0.72, 0.64);

varying flat vec4 rect;
varying flat int face;   // 0 spine, 1 top/bottom (page block), 2 side (cover board)
varying vec3 dims;
varying vec3 lp;         // object-space position, 0..1 (z = 1 at the spine)

void vertex() {
	rect = INSTANCE_CUSTOM;
	dims = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	lp = VERTEX + 0.5;
	face = NORMAL.z > 0.5 ? 0 : (abs(NORMAL.y) > 0.5 ? 1 : 2);
}

void fragment() {
	vec2 mid = vec2(mix(rect.x, rect.z, 0.5), mix(rect.y, rect.w, 0.55));
	vec3 cover = textureLod(spines, mid, 4.0).rgb;
	vec3 col;
	float rough = 0.82;
	if (face == 0) {
		col = texture(spines, mix(rect.xy, rect.zw, UV)).rgb;
		// rounded spine: bend the normal across the width so light falls off toward the joints
		float sx = UV.x * 2.0 - 1.0;
		NORMAL = normalize(NORMAL + TANGENT * sx * 0.55);
		// a little shade toward the head, under the shelf above
		col *= mix(0.86, 1.0, smoothstep(0.0, 0.35, UV.y));
	} else if (face == 1) {
		float t = 0.0022;
		float ex = min(lp.x, 1.0 - lp.x) * dims.x;
		float ez = (1.0 - lp.z) * dims.z;
		if (ex < t || ez < t * 1.5) {
			col = cover * 0.9;
		} else {
			float lines = 0.94 + 0.06 * sin(lp.x * dims.x * 2400.0 + sin(lp.z * 40.0) * 2.0);
			float soil = mix(0.82, 1.0, smoothstep(0.0, 0.012, ex));
			float back = mix(1.0, 0.55, smoothstep(0.0, 1.0, 1.0 - lp.z));   // deeper into the shelf = darker
			col = page_color * lines * soil * back;
			rough = 0.9;
		}
	} else {
		col = cover * 0.88;
	}
	ALBEDO = col;
	ROUGHNESS = rough;
}
