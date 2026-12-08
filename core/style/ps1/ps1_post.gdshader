// PS1 colour-depth reduction with ordered dither, on the final (nearest-upscaled) frame.
// Dither cells follow the low internal resolution, so they are as chunky as the pixels.
// Based on MenacingMecha/godot-psx-style-demo shaders/pp_band-dither.gdshader (MIT); the dither
// matrix is computed (4x4 Bayer) instead of read from a texture.
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform vec2 internal_res = vec2(480.0, 270.0);
uniform float col_depth = 31.0;     // levels per channel (PS1 framebuffer: 5 bits = 31)
uniform float dither_amount = 1.0;

float bayer4(vec2 p) {
	int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
	int i = x + y * 4;
	const float m[16] = float[](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
	return m[i] / 16.0 - 0.5 + 1.0 / 32.0;
}

void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb;
	vec2 cell = floor(SCREEN_UV * internal_res);
	COLOR = vec4(round(c * col_depth + bayer4(cell) * dither_amount) / col_depth, 1.0);
}
