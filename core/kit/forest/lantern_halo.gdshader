shader_type spatial;
// Hanging lantern halo: a small camera-facing additive glow at the globe's centre, sized and
// brightened by the lantern's brightness (zero size when dark, so unlit lanterns cost no fill).
// Fog does not touch it (fog on an additive quad paints a grey square); `halo_fade` dims it with
// distance instead. Same idea as assets/shared/prefabs/landmarks/beacon_halo.gdshader.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled, skip_vertex_transform;
#include "res://core/kit/forest/lantern_common.gdshaderinc"

instance uniform float halo_size = 0.8;
instance uniform float halo_energy = 1.4;
instance uniform float halo_fade = 40.0;

varying float v_b;
varying float v_fade;

void vertex() {
	float cord = lantern_cord(INSTANCE_CUSTOM, MODEL_MATRIX);
	mat3 r = lantern_rot(INSTANCE_CUSTOM, TIME);
	vec3 c = lantern_swing(vec3(0.0, GLASS_Y, 0.0), cord, r);
	vec4 cv = MODELVIEW_MATRIX * vec4(c, 1.0);
	float d = max(-cv.z, 0.05);
	float sc = length(MODEL_MATRIX[0].xyz);
	v_b = lantern_b(INSTANCE_CUSTOM) * lantern_flicker(INSTANCE_CUSTOM, TIME);
	float size = max(halo_size * sc, 0.006 * d) * sqrt(v_b);
	vec3 toward = normalize(-cv.xyz);
	VERTEX = cv.xyz + toward * min(GLASS_R * sc + 0.08, 0.5 * d) + vec3(VERTEX.xy * size, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
	v_fade = exp(-d / max(halo_fade, 0.1));
}

void fragment() {
	float rr = length(UV - 0.5) * 2.0;
	float core = exp(-rr * rr * 16.0);
	float wide = exp(-rr * rr * 4.0) * 0.3;
	float edge = 1.0 - smoothstep(0.7, 1.0, rr);
	ALBEDO = glow_color.rgb * halo_energy * v_b * v_fade * (core + wide) * edge;
}
