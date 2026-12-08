// Waterfall sheet and plunge churn (core/kit/water/water_fall.gd). Alpha-blended cards, no screen reads.
// mode 0, the sheet: UV.x = metres across, UV.y = fall time (s) from the lip, UV2.x = 0 at the lip ..
//   1 at the foot, COLOR.g = |across| / half width. A texture sampled at (UV.y - TIME) falls with real
//   ballistic timing (slow at the lip, streaks lengthening as they accelerate). A short glassy tongue at
//   the lip, then broken white streaks; beyond ~60 m the sheet turns solid white so it reads as a
//   thread from far away instead of dissolving into its own alpha.
// mode 1, the churn at the foot: a disc (UV 0..1), foam boiling outward from the centre.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;

uniform int mode = 0;
uniform sampler2D streak_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D foam_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 foam_color : source_color = vec3(0.88, 0.9, 0.92);
uniform vec3 water_color : source_color = vec3(0.05, 0.07, 0.065);
uniform vec3 glow : source_color = vec3(0.1, 0.1, 0.1);   // a little light of its own (foam goes grey under overcast otherwise)
uniform float layer = 0.0;        // per-card offset into the textures
uniform float speed = 1.0;        // texture time scale
uniform float coverage = 0.58;    // share of the sheet that is water (vs gaps) in the lower part
uniform float glassy = 0.1;       // share of the drop that is a smooth tongue before it breaks white
uniform float far_solid = 0.9;
uniform float radius = 3.0;       // churn: disc radius (m)

varying vec3 v_wp;
varying float v_lat;

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_lat = COLOR.g;
}

void fragment() {
	float dist = length(v_wp - CAMERA_POSITION_WORLD);
	float far = smoothstep(45.0, 200.0, dist);
	if (mode == 0) {
		float fr = UV2.x;
		float q = UV.y - TIME * speed;
		// long streaks across the sheet, and clumps that fall through it (sampled densely in time, so
		// several pass down the drop at once: that is what reads as falling water up close)
		vec3 s = texture(streak_tex, vec2(UV.x / 2.0 + layer, q * 0.9 + layer * 1.7)).rgb;
		vec3 c = texture(streak_tex, vec2(UV.x / 0.9 - layer * 0.6, q * 2.2 + 0.3)).rgb;
		float white = smoothstep(0.0, glassy, fr);
		float field = s.r * 0.45 + c.g * 0.4 + c.b * 0.15;
		float cov = coverage * mix(1.1, 0.8, fr);
		float a = smoothstep(1.0 - cov - 0.12, 1.0 - cov + 0.16, field);
		a = max(a, 0.12 * white);   // a thin veil between the clumps
		a = mix(0.9, a, white);
		float side = 1.0 - smoothstep(0.62 + 0.18 * s.g, 1.0, v_lat);
		a *= side;
		a = mix(a, max(a, far_solid * side), far);
		a *= 1.0 - smoothstep(0.9, 1.0, fr);
		float fw = max(white * mix(0.3, 1.0, smoothstep(0.3, 0.85, field)), far);
		ALBEDO = mix(water_color, foam_color, fw);
		ROUGHNESS = mix(0.08, 0.55, fw);
		SPECULAR = mix(0.5, 0.2, fw);
		EMISSION = glow * fw;
		ALPHA = clamp(a, 0.0, 1.0);
	} else {
		vec2 c = UV * 2.0 - 1.0;
		float r = length(c);
		float ang = atan(c.y, c.x) / 6.2831853;
		// 5 texture tiles round the circle (seamless), radius in metres, scrolling outward
		vec2 puv = vec2(ang * 5.0, r * radius / 2.0 - TIME * 0.45);
		float f = texture(foam_tex, puv).r * 0.6 + texture(foam_tex, puv * 1.7 + vec2(0.3, TIME * 0.2)).r * 0.4;
		float thr = mix(0.25, 0.85, smoothstep(0.1, 1.0, r));
		float a = smoothstep(thr, thr + 0.15, f) * (1.0 - smoothstep(0.6, 1.0, r));
		a = max(a, (1.0 - smoothstep(0.0, 0.45, r)) * 0.85);
		ALBEDO = foam_color;
		ROUGHNESS = 0.6;
		SPECULAR = 0.2;
		EMISSION = glow;
		NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
		ALPHA = clamp(a * mix(1.0, 0.7, far), 0.0, 1.0);
	}
}
