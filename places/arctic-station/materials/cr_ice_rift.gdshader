// Crossing v2's rift walls (cr_rift.gd). Started as a copy of assets/shared/materials/ice_crevasse.gdshader
// (v1's crevasse, which must not change); additions for v2 are marked "v2" below:
//  * depth AO and strata (COLOR.g = 1 at the lip .. 0 at the floor),
//  * snow cover: COLOR.b (the cornice) plus any upward-facing ledge, in the snowfield's tone,
//  * crack/core glow scaled by the light level, so a night storm does not show a glowing crack network,
//  * its own FOG (see the fog groups): the scene's depth + volumetric fog worked out analytically from
//    cr_* uniforms that cr_rift.gd copies from the live Environment every frame, except that the part of
//    each view ray below the lip is in the chasm's sheltered air: thinner (chasm_density) and darker
//    (chasm_light). Writing FOG replaces Godot's fog for this material, so the two must agree at the lip.
// Glacial ice: milky, marble-like white with blue concentrated in cracks and cores. Opaque and cheap.
// World-triplanar (no UVs needed; flat-shaded facets work well). Used by ice_white / ice_blue_core /
// ice_floor / ice_crevasse .tres, and by the IceCave / IceFormation / IceCrevasse kit nodes.
// Two-sided (cull_disabled): displaced shells fold over in tight curves; the depth prepass makes
// hidden back faces nearly free.
//  * Cracks: a tileable crack map sampled at a point *behind* the surface along the view ray, so the
//    blue lines sit inside the ice and shift with parallax. A soft halo comes from a blurred mip.
//  * Cores: mesh vertex COLOR.r < 1 (or core_amount) turns the surface into deep blue ice with internal
//    cells (also parallax-offset) and a little emission, so it looks lit from within.
//  * Depth fade (crevasse): vertex COLOR.g = 1 at the top .. 0 at the bottom; fades through blue to abyss.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, diffuse_burley, specular_schlick_ggx;

group_uniforms surface;
uniform vec3 tint : source_color = vec3(0.95, 0.96, 0.975);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float tex_scale = 0.12;                         // repeats per metre
uniform float albedo_contrast : hint_range(0.0, 1.5) = 0.45;
uniform float normal_strength : hint_range(0.0, 2.0) = 0.6;
uniform float roughness : hint_range(0.0, 1.0) = 0.35;
uniform float specular : hint_range(0.0, 1.0) = 0.5;
uniform float triplanar_sharpness = 6.0;
uniform vec3 scatter : source_color = vec3(0.10, 0.16, 0.24);  // light wrapping round to the unlit side (BACKLIGHT)

group_uniforms cracks;
uniform sampler2D crack_tex : filter_linear_mipmap, repeat_enable;  // R sparse cracks, G fine network, B blotch mask
uniform float crack_scale = 0.07;                       // crack map repeats per metre
uniform float crack_amount : hint_range(0.0, 1.0) = 0.25;  // share of the surface that has cracks
uniform float fine_amount : hint_range(0.0, 1.0) = 0.15;   // fine hairline network strength
uniform float crack_depth = 0.25;                       // metres inside the ice
uniform vec3 crack_color : source_color = vec3(0.05, 0.42, 1.0);
uniform float crack_glow : hint_range(0.0, 4.0) = 0.8;

group_uniforms core;
uniform float core_amount : hint_range(0.0, 1.0) = 0.0;  // 1 = whole surface is blue core
uniform float vertex_core : hint_range(0.0, 1.0) = 1.0;  // weight of mesh COLOR.r mask (0 in COLOR.r = core)
uniform sampler2D core_tex : source_color, filter_linear_mipmap, repeat_enable;  // internal cells (e.g. Ice004)
uniform float core_scale = 0.3;
uniform float core_depth = 0.4;
uniform vec3 core_deep : source_color = vec3(0.01, 0.12, 0.5);
uniform vec3 core_light : source_color = vec3(0.30, 0.62, 1.0);
uniform float core_glow : hint_range(0.0, 4.0) = 0.6;

group_uniforms depth;
uniform float depth_fade : hint_range(0.0, 1.0) = 0.0;   // uses COLOR.g
uniform vec3 depth_mid : source_color = vec3(0.45, 0.68, 0.95);
uniform vec2 depth_blue_range = vec2(0.45, 0.95);   // v2: COLOR.g over which white firn turns to blue ice
uniform vec3 abyss : source_color = vec3(0.0, 0.025, 0.07);
// crossing v2 (cr_ice_rift): the depth also takes the light away, so the walls darken with depth under
// a white sky (the shared shader only darkened the albedo, and sky ambient lit the bottom like the top)
uniform float depth_ao : hint_range(0.0, 1.0) = 0.96;          // ambient lost at the bottom
uniform float depth_ao_light : hint_range(0.0, 1.0) = 0.75;    // share of direct light it also takes
uniform float depth_ao_start : hint_range(0.0, 1.0) = 0.985;    // COLOR.g where the darkening starts (1 = lip)
uniform float night_glow : hint_range(0.0, 1.0) = 0.25;         // v2: share of the crack/core glow kept in the dark
group_uniforms snow;   // v2: snow on the cornice (COLOR.b) and on ledges, matching snowfield.tres
uniform sampler2D snow_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 snow_tint : source_color = vec3(1.0, 0.975, 0.94);
uniform float snow_size = 7.0;                                  // metres per tile, as the snowfield's ripples
uniform vec2 snow_wind = vec2(12.0, 3.5);                       // the snowfield's wind (texture orientation)
uniform float snow_roughness = 0.88;
uniform float snow_specular = 0.2;
uniform float ledge_snow : hint_range(0.0, 1.0) = 1.0;          // snow on up-facing ice
uniform vec2 ledge_snow_slope = vec2(0.5, 0.8);                 // normal.y where it starts / is full
uniform vec3 snow_deep : source_color = vec3(0.62, 0.78, 1.0);  // tint of snow down in the chasm

group_uniforms strata;
uniform float strata_strength : hint_range(0.0, 1.0) = 0.32;   // dark annual layers in the wall
uniform float strata_spacing = 0.9;                            // metres between layers (varies +-40%)
uniform float strata_blue : hint_range(0.0, 1.0) = 0.5;

// v2: fog. The cr_* uniforms are set every frame by cr_rift.gd from the Environment (Weather owns it and
// changes it with every gust); don't set them by hand. Until the first sync there is no fog.
group_uniforms scene_fog;
uniform bool cr_fog_on = false;
uniform bool cr_depth_fog = false;
uniform bool cr_fog_exp = false;
uniform vec3 cr_fog_color : source_color = vec3(0.8);
uniform float cr_fog_energy = 1.0;
uniform float cr_fog_density = 1.0;
uniform vec3 cr_fog_depth = vec3(20.0, 180.0, 1.0);            // begin, end, curve
uniform vec2 cr_fog_height = vec2(0.0, 0.0);                   // height, height density
uniform bool cr_vfog = false;
uniform float cr_vfog_density = 0.0;
uniform vec3 cr_vfog_albedo : source_color = vec3(0.9);
uniform vec3 cr_vfog_emission : source_color = vec3(0.0);
uniform float cr_vfog_emission_energy = 1.0;
uniform float cr_vfog_length = 64.0;
uniform float cr_vfog_inject = 1.0;
uniform vec3 cr_ambient : source_color = vec3(0.0);
uniform float cr_ambient_energy = 1.0;
uniform float cr_ambient_sky = 1.0;
group_uniforms chasm_fog;   // the look
uniform float sky_gain = 1.0;            // the volumetric fog's light: sky radiance taken as fog_light_color x this
uniform float chasm_density : hint_range(0.0, 1.0) = 0.3;      // fog density in the chasm / in the open
uniform vec3 chasm_light : source_color = vec3(0.5, 0.6, 0.75);  // light in the chasm air / in the open
uniform float chasm_blend = 3.0;         // metres below the lip over which the air turns into chasm air

varying vec3 wpos;

// v2: share of a straight ray from height y0 to y1 that lies below the plane y = ly
float sheltered(float y0, float y1, float ly) {
	float lo = min(y0, y1), hi = max(y0, y1);
	if (hi <= ly) return 1.0;
	if (lo >= ly) return 0.0;
	return (ly - lo) / max(hi - lo, 1e-4);
}
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec3 tri_w(vec3 n) {
	vec3 w = pow(abs(n), vec3(triplanar_sharpness));
	return w / (w.x + w.y + w.z);
}

// macros, not functions: Godot rejects one function taking samplers with different hints
#define TRI(t, p, w) (texture(t, (p).zy) * (w).x + texture(t, (p).xz) * (w).y + texture(t, (p).xy) * (w).z)
#define TRI_LOD(t, p, w, l) (textureLod(t, (p).zy, l) * (w).x + textureLod(t, (p).xz, l) * (w).y + textureLod(t, (p).xy, l) * (w).z)

void fragment() {
	vec3 n = normalize(wnrm);
	vec3 w = tri_w(n);
	vec3 p = wpos * tex_scale;
	vec3 V = normalize(CAMERA_POSITION_WORLD - wpos);
	float ndv = max(dot(n, V), 0.3);

	// surface albedo
	vec3 tex = TRI(albedo_tex, p, w).rgb;
	vec3 col = tint * mix(vec3(1.0), tex * 1.08, albedo_contrast);

	// triplanar normal (whiteout blend)
	vec3 tx = (texture(normal_tex, p.zy).xyz * 2.0 - 1.0); tx.xy *= normal_strength;
	vec3 ty = (texture(normal_tex, p.xz).xyz * 2.0 - 1.0); ty.xy *= normal_strength;
	vec3 tz = (texture(normal_tex, p.xy).xyz * 2.0 - 1.0); tz.xy *= normal_strength;
	tx = vec3(tx.xy + n.zy, abs(tx.z) * n.x);
	ty = vec3(ty.xy + n.xz, abs(ty.z) * n.y);
	tz = vec3(tz.xy + n.xy, abs(tz.z) * n.z);
	vec3 nw = normalize(tx.zyx * w.x + ty.xzy * w.y + tz.xyz * w.z);

	// cracks, seen inside the ice
	// offset per object so cracks don't line up across neighbouring formations
	vec3 obj = NODE_POSITION_WORLD * vec3(1.37, 0.0, 1.73);
	vec3 pc = (wpos + obj - V * (crack_depth / ndv)) * crack_scale;
	vec3 pf = (wpos + obj - V * (crack_depth * 0.4 / ndv)) * crack_scale * 2.7;
	float mask = TRI(crack_tex, (wpos + obj) * crack_scale * 0.35, w).b;
	mask = smoothstep(1.0 - crack_amount, 1.0 - crack_amount + 0.25, mask);
	float crack = TRI(crack_tex, pc, w).r;
	float halo = TRI_LOD(crack_tex, (wpos + obj - V * (crack_depth * 2.0 / ndv)) * crack_scale, w, 4.0).r;
	float fine = TRI(crack_tex, pf, w).g * fine_amount;
	float c_line = clamp(crack * mask + fine * (0.3 + 0.7 * mask), 0.0, 1.0);
	float c_halo = clamp(halo * 4.0 * mask, 0.0, 1.0);
	col = mix(col, col * mix(vec3(1.0), crack_color, 0.75), c_halo);
	col = mix(col, crack_color, c_line * 0.85);
	vec3 emit = crack_color * crack_glow * (c_line + 0.25 * c_halo);

	// blue core
	float core = clamp(max(core_amount, (1.0 - COLOR.r) * vertex_core), 0.0, 1.0);
	if (core > 0.001) {
		vec3 pi = (wpos - V * (core_depth / ndv)) * core_scale;
		float cells = dot(TRI(core_tex, pi, w).rgb, vec3(0.333));
		vec3 ccol = mix(core_deep, core_light, smoothstep(0.25, 0.9, cells));
		ccol = mix(ccol, vec3(0.85, 0.93, 1.0), smoothstep(0.75, 1.0, dot(tex, vec3(0.333))) * 0.35);
		col = mix(col, ccol, core);
		emit = mix(emit, ccol * core_glow, core);
	}

	// v2: light level from the fog colour (~1 by day, ~0 in a night storm): ice does not glow in the dark
	float lit = cr_fog_on ? clamp(dot(cr_fog_color * cr_fog_energy, vec3(0.2126, 0.7152, 0.0722)) * 3.0, night_glow, 1.0) : 1.0;
	emit *= lit;

	// v2: snow cover (cornice by COLOR.b, ledges by slope), in the snowfield's tone
	float snow = max(COLOR.b, ledge_snow * smoothstep(ledge_snow_slope.x, ledge_snow_slope.y, n.y));
	if (snow > 0.001) {
		vec2 sw = normalize(snow_wind + vec2(1e-5, 0.0));
		vec2 suv = vec2(dot(wpos.xz, sw), dot(wpos.xz, vec2(-sw.y, sw.x))) / snow_size;
		vec3 salb = texture(snow_tex, suv).rgb * snow_tint;
		salb = mix(salb * snow_deep, salb, smoothstep(0.6, 0.97, COLOR.g));
		col = mix(col, salb, snow);
		emit *= 1.0 - snow;
		nw = normalize(mix(nw, n, snow * 0.7));
	}

	// depth fade (crevasse)
	if (depth_fade > 0.0) {
		float t = mix(1.0, COLOR.g, depth_fade);
		col = mix(col * depth_mid, col, smoothstep(depth_blue_range.x, depth_blue_range.y, t));
		col = mix(abyss, col, smoothstep(0.0, 0.5, t));
		emit *= t;
		// strata: thin horizontal layers, wavy along the wall; they shrink with distance and depth,
		// which is what tells the eye how far down the wall goes
		// v2: broad, soft layers that wander slowly (the marble-driven wobble read as ruled squiggles)
		float wav = sin(dot(wpos.xz, vec2(0.11, 0.07))) * 0.6 + sin(dot(wpos.xz, vec2(-0.05, 0.13)) + wpos.y * 0.2) * 0.45;
		float sy = (wpos.y + wav) / strata_spacing;
		float k = abs(fract(sy) * 2.0 - 1.0);
		float thick = mix(0.5, 0.85, fract(floor(sy) * 0.618));
		float band = smoothstep(thick, 1.0, k) * smoothstep(0.15, 0.85, t) * (1.0 - abs(n.y));
		col = mix(col, col * mix(vec3(1.0), depth_mid * 0.8, strata_blue), band * strata_strength * 2.5);
		AO = mix(1.0 - depth_ao, 1.0, pow(smoothstep(0.0, depth_ao_start, t), 1.6));
		AO_LIGHT_AFFECT = depth_ao_light;
	}

	ALBEDO = col;
	ROUGHNESS = mix(roughness * mix(0.85, 1.15, tex.r), snow_roughness, snow);
	SPECULAR = mix(specular, snow_specular, snow);
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	EMISSION = emit;
	BACKLIGHT = scatter * (1.0 - core * 0.5) * (1.0 - snow);

	// v2: fog, as Godot's (depth fog behind volumetric, non-legacy blending), with the stretch of each
	// ray that lies more than chasm_blend m below the lip in thinner, darker chasm air
	FOG = vec4(0.0);   // no fog until cr_rift.gd has synced (e.g. in the editor)
	if (cr_fog_on) {
		vec3 cam = CAMERA_POSITION_WORLD;
		float dist = length(wpos - cam);
		float vdepth = max(-(VIEW_MATRIX * vec4(wpos, 1.0)).z, 0.0);   // volumetric fog integrates view depth
		float ly = NODE_POSITION_WORLD.y - chasm_blend;
		float below = sheltered(cam.y, wpos.y, ly);
		vec3 fc = cr_fog_color * cr_fog_energy;
		float fa = 0.0;
		if (cr_depth_fog) {
			float de = dist * (1.0 - below * (1.0 - chasm_density));
			fa = cr_fog_exp ? 1.0 - exp(-de * cr_fog_density)
				: pow(smoothstep(cr_fog_depth.x, cr_fog_depth.y, de), cr_fog_depth.z) * cr_fog_density;
			if (abs(cr_fog_height.y) >= 0.0001) {
				fa = max(fa, 1.0 - exp(min(0.0, (wpos.y - cr_fog_height.x) * cr_fog_height.y)));
			}
			fa = clamp(fa, 0.0, 1.0);
			fc *= mix(vec3(1.0), chasm_light, below);
		}
		float tv = 1.0;
		vec3 acc = vec3(0.0);
		if (cr_vfog && cr_vfog_density > 0.0) {
			// the froxel volume ends at cr_vfog_length (view depth): only that part of the ray counts
			float L = min(vdepth, cr_vfog_length);
			float yend = mix(cam.y, wpos.y, L / max(vdepth, 1e-4));
			float vb = sheltered(cam.y, yend, ly);
			vec3 light = mix(cr_ambient, cr_fog_color * cr_fog_energy * sky_gain, cr_ambient_sky) * cr_ambient_energy * cr_vfog_inject;
			vec3 c_out = light * cr_vfog_albedo + cr_vfog_emission * cr_vfog_emission_energy;
			vec3 c_in = c_out * chasm_light;
			float t_out = exp(-cr_vfog_density * L * (1.0 - vb));
			float t_in = exp(-cr_vfog_density * chasm_density * L * vb);
			acc = cam.y >= ly ? c_out * (1.0 - t_out) + t_out * c_in * (1.0 - t_in)
				: c_in * (1.0 - t_in) + t_in * c_out * (1.0 - t_out);
			tv = t_out * t_in;
		}
		float a = 1.0 - (1.0 - fa) * tv;
		FOG = vec4((fc * fa * tv + acc) / max(a, 1e-4), a);
	}
}
