// Hanging moss / old-man's-beard curtains (prefabs/forest/hanging_moss_*): alpha-scissor cards hung
// from their origin (top), swaying more the further below it (sway m at 1 m down), phase from the
// instance origin so a MultiMesh of them does not move in step. Both faces lit with the authored
// normal (Godot flips NORMAL on back faces), bent toward up by normal_up; a little backlight.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float alpha_cut = 0.45;
uniform vec3 tint : source_color = vec3(1.0);
uniform float normal_up = 0.35;
uniform float sway = 0.05;
uniform float translucency = 0.4;

void vertex() {
	vec3 origin = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float ph = origin.x * 0.43 + origin.z * 0.29;
	float k = max(-VERTEX.y, 0.0);
	k *= k;
	VERTEX.x += (sin(TIME * 0.8 + ph) * 0.7 + sin(TIME * 1.9 + ph * 2.3) * 0.3) * sway * k;
	VERTEX.z += sin(TIME * 0.6 + ph * 1.7) * sway * 0.6 * k;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), normal_up));
}

void fragment() {
	vec4 t = texture(tex, UV);
	if (t.a < alpha_cut) discard;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ALBEDO = t.rgb * tint;
	BACKLIGHT = vec3(translucency) * ALBEDO;
	ROUGHNESS = 1.0;
}
