// Far room: quiet honed terrazzo. The Terrazzo012 photo, sampled finer (`tile` m per repeat), almost
// desaturated and with its contrast pulled toward `base`, so the chips read as a fine pale grain
// instead of confetti. Faint divider joints every `joint_spacing` m (object space, so they line up
// with the room, not the world). Planar projection picked per face (floor: XZ; walls: XY or ZY), so
// the same material serves skirting, sills and the floor border.
shader_type spatial;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float tile = 0.7;
uniform vec3 base : source_color = vec3(0.7, 0.69, 0.66);
uniform float tex_mean = 0.72;
uniform float contrast = 0.32;
uniform float saturation = 0.12;
uniform float joint_spacing = 1.2;
uniform float joint_width = 0.003;
uniform vec3 joint_color : source_color = vec3(0.5, 0.5, 0.49);
uniform float joint_strength = 0.35;
uniform vec2 roughness_range = vec2(0.42, 0.62);

varying vec3 lp;
varying vec3 ln;

void vertex() {
	lp = VERTEX;
	ln = NORMAL;
}

void fragment() {
	vec3 an = abs(ln);
	vec2 p = an.y > 0.5 ? lp.xz : (an.x > an.z ? lp.zy : lp.xy);
	vec2 uv = p / tile;
	vec3 c = texture(albedo_tex, uv).rgb;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, saturation);
	c = base + (c - vec3(tex_mean)) * contrast;
	if (an.y > 0.5 && joint_spacing > 0.0) {
		vec2 g = abs(fract(lp.xz / joint_spacing + 0.5) - 0.5) * joint_spacing;
		float d = min(g.x, g.y);
		float w = fwidth(d);
		float j = 1.0 - smoothstep(joint_width * 0.5, joint_width * 0.5 + w, d);
		c = mix(c, joint_color, j * joint_strength);
	}
	ALBEDO = clamp(c, 0.0, 1.0);
	ROUGHNESS = mix(roughness_range.x, roughness_range.y, texture(rough_tex, uv).r);
}
