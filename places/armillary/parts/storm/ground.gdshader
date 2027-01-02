// The mountains: nested grids round the camera, displaced from a looping height map that slides aft.
// Unshaded, with its own moon, sky and lightning light, so no lamp or fog of the ship's touches it.
// Depth is written squeezed behind everything the ship draws (see clouds.gdshader), so the camera's far
// plane never clips it.
shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled;
#include "storm_common.gdshaderinc"
uniform sampler2D height_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D surface_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cover_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_tex : filter_linear_mipmap_anisotropic, repeat_enable, source_color;
uniform sampler2D snow_tex : filter_linear_mipmap_anisotropic, repeat_enable, source_color;
uniform float tile = 16384.0;
uniform vec2 offset01;          // how far the map has slid, in tiles
uniform vec2 rot = vec2(0.974, 0.225);   // cos, sin of the map's turn against the flight
uniform float base_y = -2400.0; // world height of the map's zero
uniform vec2 h_range = vec2(0.0, 1.0);   // metres: lowest, span
uniform float half_cells = 128.0;
varying vec2 uvt;
varying vec3 wpos;

vec2 to_map(vec2 w) { return vec2(rot.x * w.x - rot.y * w.y, rot.y * w.x + rot.x * w.y); }
vec2 from_map(vec2 m) { return vec2(rot.x * m.x + rot.y * m.y, -rot.y * m.x + rot.x * m.y); }

void vertex() {
	float cell = UV.x, lod = UV.y;
	vec2 cam = to_map(CAMERA_POSITION_WORLD.xz) + offset01 * tile;
	vec2 g = VERTEX.xz, b = round(cam / (2.0 * cell)) * 2.0 * cell;
	vec2 rel = abs(b + g * cell - cam) / (half_cells * cell);
	float m = smoothstep(0.75, 0.96, max(rel.x, rel.y));
	g -= (g - 2.0 * floor(g * 0.5)) * m;     // odd vertices slide onto the next coarser grid
	vec2 p = b + g * cell;
	uvt = p / tile;
	float h = h_range.x + h_range.y * mix(textureLod(height_tex, uvt, lod).r, textureLod(height_tex, uvt, lod + 1.0).r, m);
	vec2 w = from_map(p - offset01 * tile);
	wpos = vec3(w.x, base_y + h, w.y);
	vec3 v = (VIEW_MATRIX * vec4(wpos, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(v, 1.0);
	POSITION.z = PROJECTION_MATRIX[3][2] * 0.5;
}
void fragment() {
	vec4 s = texture(surface_tex, uvt), c = texture(cover_tex, uvt);
	vec2 nm = (s.rg - 0.5) * 2.0;
	vec2 nw = from_map(nm);
	vec3 r1 = texture(rock_tex, uvt * 93.0).rgb, r2 = texture(rock_tex, uvt.yx * 431.0).rgb;
	float rl = (r1.g * 0.6 + r2.g * 0.4);
	float sn1 = texture(snow_tex, uvt * 61.0).g;
	vec3 n = normalize(vec3(nw.x, sqrt(max(1.0 - dot(nm, nm), 0.02)), nw.y));
	// break the map's smooth edges with rock relief
	float k = (rl - 0.35) * 1.3;
	float snow = smoothstep(0.34, 0.74, c.g - (r2.g - 0.35) * 0.18 + (sn1 - 0.6) * 0.1);
	float ice = smoothstep(0.35, 0.65, c.r);
	n = normalize(n + vec3(r1.r - r2.r, 0.0, r2.g - r1.b) * 0.6 * (1.0 - 0.75 * max(snow, ice)));
	vec3 alb = mix(vec3(0.05, 0.052, 0.058), vec3(0.15, 0.15, 0.155), clamp(rl * 1.6, 0.0, 1.0));
	vec3 icec = mix(vec3(0.2, 0.26, 0.31), vec3(0.5, 0.56, 0.6), smoothstep(0.25, 0.8, c.b + (sn1 - 0.6) * 0.5));
	alb = mix(alb, icec, ice);
	alb = mix(alb, vec3(0.72, 0.76, 0.8), snow * mix(1.0, 0.45, ice));
	float ao = c.a;
	vec3 md = normalize(moon_dir);
	vec3 L = moon_col * max(dot(n, md), 0.0) * smoothstep(0.1, 0.6, ao) * 1.8;
	L += mix(sky_low, sky_top, 0.35) * 1.5 * ao * (0.5 + 0.5 * n.y);
	for (int i = 0; i < 3; i++) if (flash_pos[i].w > 0.001) {
		vec3 v = flash_pos[i].xyz + vec3(0.0, 400.0, 0.0) - wpos; float d2 = dot(v, v);
		L += flash_tint * flash_gain * flash_pos[i].w / (1.0 + d2 / (FLASH_R * FLASH_R * 6.0)) * (max(dot(n, v) / sqrt(d2), 0.0) + 0.12 * ao);
	}
	vec3 col = alb * L;
	float dist = length(wpos - CAMERA_POSITION_WORLD);
	if (in_probe(VIEWPORT_SIZE)) col = mix(col, horizon_colour(wpos - CAMERA_POSITION_WORLD), 1.0 - exp(-dist / 9000.0));
	ALBEDO = col;
}
