// adv-glacier copy of core/kit/glacier/glacier_ice.gdshaderinc (shared body of cave_ice / cave_window.gdshader).
// Changes from the kit, all inside the cave (UV.x `interior`): the scallop cells barely show in the glow and
// colour (`cell_glow`, `cell_tint`), the glow fades toward the floor (`glow_low`, `glow_y0/1`) and varies in
// big patches, the cliff's dirty annual layers continue inside (`in_strata`), dimming the glow where they lie,
// fine air bubbles sit a little below the surface (`bubbles`), and the crust thins (`in_crust`).
// Original header follows.
// Shared body of glacier_ice.gdshader and glacier_window.gdshader. Glacier ice for the glacier kit (core/kit/glacier/, docs/recipes/glacier.md). Opaque, world-space, no UV
// textures. A relative of assets/shared/materials/ice.gdshader (scallops, wrapped blue light, GGX), made
// for big open surfaces seen from 1 m to 600 m, plus the ice-step massif and its cave.
// mode 0 (GlacierSurface): vertex COLOR.b = 1 open .. 0 deep in a crevasse (bluer), COLOR.g = 1 .. 0
//   toward a crevasse bottom (darker), COLOR.a = dirt; UV = (s along the flow, d across, m): ogive bands
//   and debris streaks follow the flow.
// mode 1 (GlacierCave, the massif): COLOR as IceCavern (r core, g depth, b cavity); UV.x = interior
//   (0 outside .. 1 deep in the cave: the sun and sky are shut out), UV.y = glow (light coming through
//   thin ice: blue emission, the cave's main light).
// Above `firn_line` (world y) upward faces turn to old snow. Far pixels (beyond `lod_far`) skip the
// detail normals and cracks: most of a long view's ice is far.

uniform int mode = 0;
group_uniforms textures;
uniform sampler2D scallop_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;  // RG normal, B height, A noise
uniform sampler2D crack_tex : filter_linear_mipmap, repeat_enable;     // R sparse cracks, G fine, B blotches
uniform sampler2D dirt_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;  // moraine debris
uniform sampler2D macro_tex : filter_linear_mipmap, repeat_enable;     // soft noise
uniform float scallop_scale = 0.16;      // tiles per metre
uniform float crack_scale = 0.06;
uniform float dirt_scale = 0.25;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.45;
uniform float top_normal : hint_range(0.0, 1.0) = 0.3;      // scallops are a wall thing: weaker on top
uniform float lod_far = 90.0;            // metres: beyond, flat normals, no cracks

group_uniforms surface;
uniform vec3 crust : source_color = vec3(0.80, 0.84, 0.88);   // weathered white crust on top
uniform vec3 crust_grey : source_color = vec3(0.62, 0.66, 0.70);
uniform float crust_amount : hint_range(0.0, 1.0) = 0.8;
uniform vec3 body_shallow : source_color = vec3(0.62, 0.80, 0.90);
uniform vec3 body_deep : source_color = vec3(0.05, 0.27, 0.50);
uniform float steep_blue : hint_range(0.0, 2.0) = 0.6;        // walls show the blue body
uniform float wall_crust : hint_range(0.0, 1.0) = 0.5;        // weathered white on walls too (vertical streaks)
uniform float groove_blue : hint_range(0.0, 2.0) = 1.1;       // crevasses (COLOR.b) bluer
uniform vec3 abyss : source_color = vec3(0.0, 0.03, 0.08);
uniform float abyss_amount : hint_range(0.0, 1.0) = 0.9;
uniform float roughness : hint_range(0.0, 1.0) = 0.55;
uniform float clear_roughness : hint_range(0.0, 1.0) = 0.15;
uniform float specular : hint_range(0.0, 1.0) = 0.5;

group_uniforms dirt;
uniform vec3 dirt_color : source_color = vec3(0.30, 0.28, 0.26);
uniform float dirt_amount : hint_range(0.0, 2.0) = 1.0;
uniform float ogive_spacing = 26.0;      // m between dirty arcs along the flow
uniform float ogive_bow = 0.012;         // arcs bow down-glacier: s - bow * d^2
uniform float ogive_amount : hint_range(0.0, 1.0) = 0.25;
uniform float strata : hint_range(0.0, 1.0) = 0.6;              // mode 1: dirty layers in the cliff
uniform float strata_spacing = 1.7;
uniform float streak_amount : hint_range(0.0, 1.0) = 0.35;    // fine debris streaks along the flow
uniform float grit : hint_range(0.0, 1.0) = 0.2;              // fine dust everywhere on top

group_uniforms snow;
uniform float firn_line = 10000.0;
uniform float firn_fade = 35.0;
uniform vec3 snow_color : source_color = vec3(0.90, 0.92, 0.95);

group_uniforms light;
uniform float wrap : hint_range(0.0, 1.0) = 0.45;
uniform vec3 scatter_color : source_color = vec3(0.25, 0.55, 1.0);
uniform float cavity_ao : hint_range(0.0, 1.0) = 0.6;

group_uniforms cave;
uniform vec3 glow_color : source_color = vec3(0.25, 0.62, 1.0);
uniform float glow_energy = 1.4;
uniform float interior_ao : hint_range(0.0, 1.0) = 0.85;     // the sky does not reach deep inside
uniform float cell_glow : hint_range(0.0, 1.0) = 1.0;    // how much the scallop cells shape the glow (kit 1)
uniform float cell_tint : hint_range(0.0, 1.0) = 1.0;    // how much they shape the body colour (kit 1)
uniform float glow_low : hint_range(0.0, 1.0) = 1.0;     // glow at/below glow_y0, as a fraction of the top's
uniform float glow_y0 = 40.0;
uniform float glow_y1 = 70.0;
uniform float glow_patch : hint_range(0.0, 1.0) = 0.0;   // big soft patches of brighter/darker ice
uniform float in_strata : hint_range(0.0, 1.0) = 0.0;    // dirty layers inside the cave
uniform float in_strata_spacing = 2.6;
uniform float in_strata_tilt = 0.06;
uniform float bubbles : hint_range(0.0, 1.0) = 0.0;
uniform float bubble_size = 0.14;                        // m between bubbles
uniform float in_normal : hint_range(0.0, 1.0) = 1.0;     // scallop relief inside, as a fraction of outside
uniform float in_crust : hint_range(0.0, 1.0) = 1.0;     // crust inside, as a fraction of outside

#ifdef WINDOW
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float clarity : hint_range(0.0, 1.0) = 1.0;   // how much of the window is see-through at its centre
uniform vec3 absorb = vec3(0.11, 0.045, 0.022);           // per metre of ice: red goes first (tints what is seen)
uniform float scatter = 0.06;      // per metre: how fast the lit ice veils what is behind it (lower = darker, clearer hull by day)
uniform vec3 depth_color : source_color = vec3(0.30, 0.62, 0.92);   // deep ice, lit through: what is behind a thing set in the ice
uniform float depth_energy = 0.9;   // albedo scale of the deep ice
uniform float depth_glow = 0.0;     // and a faint self-glow of it (dreamlike at night; shows the window box if high)
uniform float max_depth = 14.0;     // metres: beyond, nothing more is seen, only luminous ice (so a hull reads as a silhouette)
uniform float behind_light = 0.45;  // things set in the ice get only scattered light: darker than in the open (lamps and emission survive)
uniform float refract = 0.015;
uniform float window_specular = 0.2;
uniform float window_far = 300.0;   // beyond, plain ice
#endif

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 tri_normal(vec2 nx, vec2 ny, vec2 nz, vec3 n, vec3 w, float s) {
	vec3 tx = vec3(nx * s + n.zy, abs(n.x));
	vec3 ty = vec3(ny * s + n.xz, abs(n.y));
	vec3 tz = vec3(nz * s + n.xy, abs(n.z));
	tx.z *= sign(n.x); ty.z *= sign(n.y); tz.z *= sign(n.z);
	return normalize(tx.zyx * w.x + ty.xzy * w.y + tz.xyz * w.z);
}

void fragment() {
	vec3 n = normalize(wnrm);
	if (!FRONT_FACING) n = -n;
	vec3 V = CAMERA_POSITION_WORLD - wpos;
	float dist = length(V);
	V /= max(dist, 1e-4);
	float near = 1.0 - smoothstep(lod_far * 0.6, lod_far, dist);
	float up = smoothstep(0.35, 0.9, n.y);
	float steep = 1.0 - smoothstep(0.3, 0.75, n.y);

	float cav = 1.0 - COLOR.b;            // 0 open .. 1 deep recess / crevasse
	float dpth = COLOR.g;                  // 1 top .. 0 bottom
	float dirt = (mode == 0) ? COLOR.a : 0.0;
	float interior = (mode == 1) ? UV.x : 0.0;
	float glow = (mode == 1) ? UV.y : 0.0;
	float in_band = 0.0;

	// detail: scallop normals (triplanar near, top-down only far) and fractures
	vec3 w = pow(abs(n), vec3(6.0));
	w /= (w.x + w.y + w.z);
	vec3 p = wpos * scallop_scale;
	vec3 nw = n;
	float height = 0.5;
	float noise = texture(macro_tex, wpos.xz * 0.011).r;
	if (near > 0.001) {
		vec4 sy = texture(scallop_tex, p.xz);
		vec4 sx = w.x > 0.02 ? texture(scallop_tex, p.zy) : vec4(0.5, 0.5, 0.5, 0.5);
		vec4 sz = w.z > 0.02 ? texture(scallop_tex, p.xy) : vec4(0.5, 0.5, 0.5, 0.5);
		vec4 s = sx * w.x + sy * w.y + sz * w.z;
		height = s.b;
		nw = tri_normal(sx.xy * 2.0 - 1.0, sy.xy * 2.0 - 1.0, sz.xy * 2.0 - 1.0, n, w, normal_strength * near * mix(1.0, top_normal, up) * mix(1.0, in_normal, interior));
	}

	// body colour: thin and pale on top, deep blue in walls, crevasses and hollows
	float thick = 0.15 + steep * steep_blue * 0.6 + cav * groove_blue * 0.6 + (1.0 - height) * 0.12 * mix(1.0, cell_tint, interior) + (noise - 0.5) * 0.3;
	thick = clamp(thick, 0.0, 1.0);
	vec3 body = mix(body_shallow, body_deep, thick * thick * (3.0 - 2.0 * thick));
	// weathered crust: white to grey-white on upward faces, thin on walls
	float cr = clamp(crust_amount * (wall_crust + (1.0 - wall_crust) * 1.2 * up) - cav * 0.7 + (height - 0.5) * 0.25 * mix(1.0, cell_tint, interior)
		+ (texture(macro_tex, vec2(wpos.x + wpos.z, wpos.y * 0.15) * 0.02).r - 0.5) * 0.6 * steep, 0.0, 1.0);
	vec3 crust_col = mix(crust_grey, crust, smoothstep(0.25, 0.75, noise + (height - 0.5) * 0.6));
	cr *= mix(1.0, in_crust, interior);
	vec3 col = mix(body, crust_col, cr);
	float clear = (1.0 - cr) * (1.0 - steep * 0.3);

	// fractures inside the ice, near only
	if (near > 0.001) {
		vec3 pc = (wpos - V * (0.25 / max(dot(n, V), 0.25))) * crack_scale;
		vec4 ck = texture(crack_tex, abs(n.y) > 0.6 ? pc.xz : (abs(n.x) > abs(n.z) ? pc.zy : pc.xy));
		float line = clamp(ck.r * smoothstep(0.6, 0.9, ck.b) + ck.g * 0.15, 0.0, 1.0) * near;
		col = mix(col, vec3(0.82, 0.92, 1.0), line * (1.0 - cr * 0.7) * 0.7);
		clear = max(clear, line * 0.5);
	}

	// dirt: debris on the surface (margins, medial moraine, ogive arcs, streaks along the flow)
	if (mode == 0) {
		float og = 0.5 + 0.5 * sin(6.2832 * (UV.x - ogive_bow * UV.y * UV.y) / ogive_spacing + noise * 3.0);
		float streak = texture(macro_tex, vec2(UV.y * 0.09, UV.x * 0.004)).r;
		float dm = grit + dirt * dirt_amount + og * ogive_amount * 0.5 + smoothstep(0.55, 0.8, streak) * streak_amount;
		dm *= 0.35 + 0.65 * up;                   // debris lies on top, walls wash clean
		float dtex = 0.5;
		vec3 dc = dirt_color;
		if (dm > 0.02) {
			vec3 dt = texture(dirt_tex, wpos.xz * dirt_scale).rgb;
			dtex = dot(dt, vec3(0.333));
			dc = mix(dirt_color, dt * 0.9, 0.6);
		}
		float dmask = smoothstep(0.35, 0.75, dm + (dtex - 0.5) * 0.9 + (noise - 0.5) * 0.4);
		col = mix(col, mix(col * vec3(0.72, 0.72, 0.74), dc, 0.85), dmask);   // a grey film, then stones
		clear *= 1.0 - dmask;
	} else {
		col = mix(col, col * vec3(0.78, 0.8, 0.82), smoothstep(0.45, 0.8, noise) * up * 0.6);
		// annual layers in the cliff: thin dirty bands, gently warped, strongest on steep faces
		float yb = wpos.y / strata_spacing + (noise - 0.5) * 1.6 + sin(wpos.x * 0.07 + wpos.z * 0.05) * 0.5;
		float band = smoothstep(0.82, 0.97, abs(fract(yb) * 2.0 - 1.0));
		float wide = smoothstep(0.55, 0.9, texture(macro_tex, vec2(wpos.x * 0.004, yb * 0.11)).r);
		col = mix(col, col * vec3(0.55, 0.56, 0.58), (band * 0.7 + wide * 0.25) * strata * steep * (1.0 - interior));
		// inside: the same layers, wider apart and tilted, seen a little below the surface (dirt, not paint)
		float yi = (wpos.y + wpos.x * in_strata_tilt - wpos.z * in_strata_tilt * 0.5) / in_strata_spacing
			+ (texture(macro_tex, vec2(wpos.x + wpos.z, wpos.y) * 0.003).r - 0.5) * 0.45;
		float ib = smoothstep(0.45, 1.0, abs(fract(yi) * 2.0 - 1.0));
		ib *= ib * (0.55 + 0.9 * texture(macro_tex, vec2(yi * 0.37, (wpos.x - wpos.z) * 0.01)).r);
		float iw = smoothstep(0.6, 0.85, texture(macro_tex, vec2((wpos.x - wpos.z) * 0.003, yi * 0.07)).r);
		in_band = clamp((ib * 0.5 + iw * 0.45) * in_strata * interior, 0.0, 1.0);
		col = mix(col, col * vec3(0.55, 0.55, 0.56) + vec3(0.035, 0.032, 0.028), in_band);
		// air bubbles, parallaxed a few cm into the ice
		if (bubbles > 0.0 && near > 0.001) {
			vec3 pb = (wpos - V * (0.06 / max(dot(n, V), 0.25))) / bubble_size;
			vec2 q = abs(n.y) > 0.6 ? pb.xz : (abs(n.x) > abs(n.z) ? pb.zy : pb.xy);
			vec2 cell = floor(q);
			vec2 h = fract(sin(vec2(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)))) * 43758.5453);
			float h2 = fract(h.x * 17.13 + h.y * 3.7);
			float r = length(fract(q) - (0.2 + 0.6 * h)) / mix(0.04, 0.14, h2 * h2);
			float bub = (1.0 - smoothstep(0.6, 1.0, r)) * step(0.55, h2) * near;
			col = mix(col, vec3(0.75, 0.86, 0.95), bub * bubbles * interior * (1.0 - in_band));
		}
	}

	// old snow above the firn line
	float snow = smoothstep(firn_line - firn_fade, firn_line, wpos.y + (noise - 0.5) * 30.0) * smoothstep(0.2, 0.7, n.y);
	col = mix(col, snow_color, snow);
	clear *= 1.0 - snow;

	// crevasse bottoms go dark
	float ab = (1.0 - dpth) * abyss_amount;
	col = mix(col, abyss, smoothstep(0.0, 1.0, ab));

	ALBEDO = col;
	ROUGHNESS = mix(roughness, clear_roughness, clamp(clear * 0.6, 0.0, 1.0));
	SPECULAR = specular;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	float ao = 1.0 - cav * cavity_ao;
	ao *= 1.0 - interior * interior_ao;
	AO = ao;
	AO_LIGHT_AFFECT = 0.2;
	// transmitted light: blue where the ice is thin, strongest in the dish bottoms
	float cellk = mix(1.0, cell_glow, interior);
	float gfloor = mix(1.0, mix(glow_low, 1.0, smoothstep(glow_y0, glow_y1, wpos.y)), interior);
	float gpatch = 1.0 + (texture(macro_tex, vec2(wpos.x + wpos.y * 0.7, wpos.z - wpos.y * 0.5) * 0.008).r - 0.5) * 1.6 * glow_patch * interior;
	EMISSION = glow_color * glow_energy * glow * mix(1.0, 0.6 + 0.8 * (1.0 - height), cellk) * gfloor * max(gpatch, 0.2)
		* (1.0 - in_band * 0.7) * (1.0 - snow);
	BACKLIGHT = vec3(interior);   // carries `interior` to light() (backlight itself is not used)
#ifdef WINDOW
	// see into the ice: the scene behind, absorbed by the ice between (COLOR.a = window weight, feathered)
	float k = clarity * COLOR.a * (1.0 - smoothstep(window_far * 0.6, window_far, dist)) * (1.0 - snow);
	vec2 suv = SCREEN_UV + (nw.xz - n.xz) * refract;
	float dz = texture(depth_tex, suv).r;
	vec4 vv = INV_PROJECTION_MATRIX * vec4(suv * 2.0 - 1.0, dz, 1.0);
	float raw_m = max(-vv.z / vv.w + VERTEX.z, 0.0);
	float thick_m = min(raw_m, max_depth);
	vec3 tr = exp(-absorb * thick_m);
	// deep ice is lit like a surface (albedo), so the window matches the cliff around it in any light;
	// only what is seen through it (the screen: a hull, a lamp) is emission
	float far_k = smoothstep(max_depth * 0.6, max_depth, raw_m);
	vec3 fogged = vec3(mix(1.0 - exp(-scatter * thick_m), 1.0, far_k));
	vec3 deep = depth_color * depth_energy * (0.8 + 0.4 * noise);
	vec3 seen = textureLod(screen_tex, suv, 0.0).rgb * behind_light * tr * (1.0 - far_k);
	float k2 = k * (1.0 - cr * 0.15);
	ALBEDO = ALBEDO * (1.0 - k2) + deep * fogged * k2;
	EMISSION = EMISSION * (1.0 - k2) + (seen + deep * fogged * depth_glow) * k2;
	ROUGHNESS = mix(ROUGHNESS, clear_roughness, k2);
	SPECULAR = mix(SPECULAR, window_specular, k2);   // less sky sheen, so a hull reads by day
	ALPHA = 1.0;
#endif
}

void light() {
	float shut = LIGHT_IS_DIRECTIONAL ? (1.0 - BACKLIGHT.x) : 1.0;   // no sun inside the cave
	float ndl = dot(NORMAL, LIGHT);
	float lam = max(ndl, 0.0);
	float wr = max((ndl + wrap) / (1.0 + wrap), 0.0);
	vec3 lc = LIGHT_COLOR / PI * ATTENUATION * shut;
	DIFFUSE_LIGHT += lc * (lam + max(wr - lam, 0.0) * scatter_color * 1.4);
	vec3 H = normalize(LIGHT + VIEW);
	float nh = max(dot(NORMAL, H), 0.0);
	float r = max(ROUGHNESS, 0.04);
	float a2 = r * r * r * r;
	float d = nh * nh * (a2 - 1.0) + 1.0;
	float D = a2 / (PI * d * d);
	float nv = max(dot(NORMAL, VIEW), 1e-3);
	float k = r * r * 0.5;
	float G = 0.25 / ((lam * (1.0 - k) + k) * (nv * (1.0 - k) + k));
	float f0 = 0.08 * SPECULAR_AMOUNT;
	float F = f0 + (1.0 - f0) * pow(1.0 - max(dot(LIGHT, H), 0.0), 5.0);
	SPECULAR_LIGHT += lc * lam * D * G * F;
}
