shader_type spatial;
// A loop: matte black ferrite, hair-fine silver, rain-wet, and the charge on its skin.
// UV = metres round and across (the surface's own), UV2 = round 0..1, across 0..1, COLOR.r = on a rim's edge.
#include "res://places/armillary/parts/exterior/charge.gdshaderinc"
uniform vec3 base_color : source_color = vec3(0.085, 0.088, 0.096);
uniform vec3 silver : source_color = vec3(0.42, 0.44, 0.48);
uniform float width = 4.5;
uniform float pitch = 0.75;
uniform float line_gap = 0.045;
uniform float line_width = 0.012;
uniform float glint = 0.02;
uniform sampler2D mottle : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D nor : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float wet = 0.6;
uniform vec3 sky_sheen : source_color = vec3(0.10, 0.13, 0.19);
uniform float sheen = 0.35;          // grazing reflection of the night sky: what draws the black edge
uniform float flash = 0.0;           // lightning, from the storm

float hair(float c, float px) {
	float w = max(line_width, px);
	return (1.0 - smoothstep(0.5 * w - 0.5 * px, 0.5 * w + 0.5 * px, abs(c))) * (line_width / w);
}
vec3 h3(vec2 p) { vec3 a = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); a += dot(a, a.yxz + 33.33); return fract((a.xxy + a.yzz) * a.zyx); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h3(i).x, h3(i + vec2(1, 0)).x, f.x), mix(h3(i + vec2(0, 1)).x, h3(i + vec2(1, 1)).x, f.x), f.y); }

// Drops that hold negative charge: a lit bead in every cell of a grid, when there is charge to hold.
float beads(vec2 p, float cell, float q, float px, float salt) {
	p += vec2(vn(p * 0.9 / cell * 0.35 + salt), vn(p.yx * 0.9 / cell * 0.35 + salt + 7.0)) * cell * 2.2;   // bends the grid out of sight
	vec2 c = p / cell, id = floor(c), f = fract(c) - 0.5;
	vec3 h = h3(id + salt);
	float r = mix(0.05, 0.24, h.z * h.z) * (0.7 + 0.5 * min(q, 2.0));
	float d = length(f - (h.xy - 0.5) * 0.62);
	float s = max(0.06, 1.5 * px / cell);
	float b = 1.0 - smoothstep(r - s, r + s, d);
	float halo = exp(-d * d / (0.03 + r * r)) * 0.22;
	float tw = 0.5 + 0.5 * sin(TIME * mix(3.0, 9.0, h.x) + 6.28 * h.y);
	float rank = fract(h.z * 7.31 + h.x);
	float on = smoothstep(rank * 0.45, rank * 0.45 + 0.12, q);      // thin charge lights only some
	return mix((b * 2.4 + halo) * (0.45 + 0.55 * tw) * on, 0.55 * smoothstep(0.0, 0.47, q), smoothstep(0.18, 0.55, px / cell * 2.0));
}

void fragment() {
	vec2 tuv = UV / 1.5;
	float m = texture(mottle, tuv).r;
	vec3 t = texture(nor, tuv).rgb * 2.0 - 1.0;
	vec3 gn = NORMAL;
	vec3 up = abs(NORMAL.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
	vec3 tx = normalize(cross(up, NORMAL));
	NORMAL = normalize(NORMAL + (tx * t.x + cross(NORMAL, tx) * t.y) * 0.6);

	float s = UV2.y * width, px = fwidth(s);
	float g = mod(s, pitch) - 0.5 * pitch;
	float line = COLOR.r > 0.5 ? 0.0 : mix(max(hair(g - 0.5 * line_gap, px), hair(g + 0.5 * line_gap, px)), 2.0 * line_width / pitch, smoothstep(0.25, 0.6, px / pitch));
	float fr = pow(1.0 - clamp(dot(gn, VIEW), 0.0, 1.0), 4.0);
	// rain film: patches, smoother than the stone
	float film = wet * smoothstep(0.35, 0.7, vn(UV * vec2(0.5, 1.1)) * 0.6 + 0.4 * m);
	ALBEDO = mix(base_color * (0.5 + m) * mix(1.0, 0.7, film), silver, line);
	ROUGHNESS = mix(mix(0.72 + 0.2 * (m - 0.5), 0.34, film), 0.38, line);
	METALLIC = 0.6 * line;
	SPECULAR = 0.5;

	vec4 q = charge_smooth(UV2);
	vec2 p = UV;
	float ppx = max(length(dFdx(UV)), length(dFdy(UV)));
	float dist = length(VERTEX);
	float near = 1.0 - smoothstep(7.0, 22.0, dist);
	float e = COLOR.r > 0.5 ? 1.1 : 1.0;
	// negative: beads, and seen closer a dust of finer ones between them
	float bn = beads(p, 0.30, q.r, ppx, 0.0);
	if (near > 0.0) bn = mix(bn, bn * 0.8 + 0.55 * beads(p + 3.1, 0.065, q.r * 0.8, ppx, 17.0), near);
	bn += mix(0.20, 0.07, near);                                             // the skin between them, faintly lit
	float ln = lit_at(q.r, calm_far(dist)) * bn * e;
	// positive: smooth, combed into threads along the current
	float fl = vn(vec2(p.x * 0.55 - q.b * TIME * 0.05, p.y * 5.0 + vn(vec2(p.x * 0.35, TIME * 0.35)) * 2.2)) * 0.65 + vn(vec2(p.x * 1.7 - TIME * 0.8, p.y * 13.0)) * 0.35;
	float th = mix(0.75, 0.35 + 1.1 * fl * fl * 1.6, 1.0 - smoothstep(25.0, 90.0, dist));
	float lp = lit_at(q.g, calm_far(dist)) * th * e;
	vec3 c = (RED * ln * 1.25 + VIOLET * lp * 1.4) * glow;
	c += vec3(1.0, 0.85, 0.9) * 0.75 * (smoothstep(3.0, 10.0, q.r) * (0.4 + 0.6 * bn) + smoothstep(3.0, 10.0, q.g) * th) * e * glow;
	c += silver * line * (glint + 1.3 * (ln * RED + lp * VIOLET) * glow);      // the silver takes up the glow
	c += sky_sheen * fr * sheen * (0.6 + 0.8 * film) * (1.0 + 14.0 * flash);
	EMISSION = c * 1.6;
}
