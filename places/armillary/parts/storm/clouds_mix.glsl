#[compute]
#version 450
// Lays the half-size air from clouds_march.glsl over the picture. Nine rays are blended per pixel, which also
// smooths the march's grain; rays that stopped at another depth hardly count, so the ship's edges stay sharp.
layout(local_size_x = 8, local_size_y = 8) in;
layout(set = 0, binding = 0, std140) uniform U {
	mat4 cam; vec4 inv_proj; vec4 depth_k; vec4 cover;     // depth_k: proj[3][2], proj[2][2], steps, haze
	vec4 off_field4, off_base4, off_fine4, off_wisp4;
	vec4 flash_pos[3]; vec4 flash4; vec4 moon_dir4; vec4 moon_col4; vec4 sky_low4; vec4 glow_col4; vec4 glow_dir4;
	vec4 sizes;                                            // full xy, half xy
};
layout(set = 0, binding = 1) uniform sampler2D depth_tex;
layout(set = 0, binding = 2) uniform sampler2D air_tex;
layout(set = 0, binding = 3) uniform sampler2D z_tex;
layout(set = 0, binding = 4, rgba16f) uniform restrict image2D picture;
// ground.gdshader writes depth near/2d; the ship writes the usual value. Nothing of the ship is past 1000 m.
float view_z(float z) { return z < 1e-8 ? 1e6 : (z < depth_k.x * 0.00072 ? depth_k.x * 0.5 / z : depth_k.x / (z + depth_k.y)); }
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (any(greaterThanEqual(px, ivec2(sizes.xy)))) return;
	float lz = log2(view_z(texelFetch(depth_tex, px, 0).r));
	vec2 p = (vec2(px) + 0.5) * 0.5 - 0.5; ivec2 c = ivec2(round(p));
	vec4 sum = vec4(0.0); float ws = 0.0;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		ivec2 q = clamp(c + ivec2(x, y), ivec2(0), ivec2(sizes.zw) - 1);
		vec2 t = max(1.5 - abs(vec2(c + ivec2(x, y)) - p), 0.0);
		float w = t.x * t.y * (exp(-10.0 * abs(log2(texelFetch(z_tex, q, 0).r) - lz)) + 1e-5);
		sum += texelFetch(air_tex, q, 0) * w; ws += w;
	}
	sum /= max(ws, 1e-9);
	vec4 was = imageLoad(picture, px);
	imageStore(picture, px, vec4(was.rgb * sum.a + sum.rgb, was.a));
}
