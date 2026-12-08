// Far land of core/kit/farland.gd: ranges, headlands and islands 0.5-3.5 km away. Lit by the sun and
// the sky's ambient (so a low sun models the ridges), no textures: albedo from the baked vertex colour,
// rock on steep faces, optional snow above `snow_line` with bare rock and scree in the `rock_band`
// below it. Depth fog with the look's fog_aerial_perspective does the bluing and fading with distance
// (see the vista_* presets); two corrections shape it here:
//  - `haze_height`: the fog thins with altitude (the optical depth of a ray through an exponential
//    atmosphere of that scale height, relative to the air at the camera), so peaks and snow stand
//    clear above hazy valleys instead of fading to grey with their distance.
//  - `backlit`: looking toward a low sun or moon (`sun_dir`, set by FarLand), the fog thins further,
//    so ranges against the glare stay dark in silhouette instead of taking the bright sky colour.
// Both scale the view-space position the fog sees (VERTEX) by k < 1 while POSITION keeps the true
// projection and depth: the fog and aerial perspective are Godot's own, only their distance changes.
// (Lighting is directional + sky ambient only, which doesn't depend on position; shadows are not
// received: far land sits beyond every preset's shadow distance anyway.)
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled, skip_vertex_transform, shadows_disabled;

uniform vec3 rock_color : source_color = vec3(0.34, 0.33, 0.31);
uniform vec3 snow_color : source_color = vec3(0.9, 0.92, 0.95);
// Slope (1 - normal.y) where grass/forest gives way to rock.
uniform float rock_slope : hint_range(0.0, 1.0) = 0.45;
// World height (m) above which snow lies on all but the steepest faces; <= 0 = no snow.
uniform float snow_line = 0.0;
// Metres below the snow line that are bare rock and scree (above the treeline); at most 0.4 x snow_line.
uniform float rock_band = 260.0;
// Gullies and spurs: a noise normal bent into the mesh normal (strength, feature size in m).
uniform float detail = 0.6;
uniform float detail_size = 90.0;
// Haze scale height (m); 0 = the look's fog unchanged.
uniform float haze_height = 1100.0;
// Direction toward the sun/moon (world); (0,-1,0) = none.
uniform vec3 sun_dir = vec3(0.0, -1.0, 0.0);
uniform float backlit : hint_range(0.0, 1.0) = 0.9;
// How tight the clearing is around the light (higher = only close to it).
uniform float backlit_power = 4.0;

varying vec3 v_wp;
varying vec3 v_wn;

float hash12(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash12(i), hash12(i + vec2(1.0, 0.0)), f.x),
		mix(hash12(i + vec2(0.0, 1.0)), hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	vec3 vv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * vec4(vv, 1.0);
	float k = 1.0;
	if (haze_height > 0.0) {
		// mean density along the ray / density at the camera: (1 - e^-z) / z, z = rise / scale height
		float z = (v_wp.y - CAMERA_POSITION_WORLD.y) / haze_height;
		k = abs(z) < 0.001 ? 1.0 - 0.5 * z : (1.0 - exp(-z)) / z;
		k = min(k, 1.6);
	}
	vec3 vd = normalize(v_wp - CAMERA_POSITION_WORLD);
	k *= 1.0 - backlit * pow(max(dot(vd, sun_dir), 0.0), backlit_power);
	VERTEX = vv * k;
	NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 wn = normalize(v_wn);
	// gullies and spurs: a noise normal bent mostly across the fall line (gully walls face sideways),
	// plus broader isotropic spurs; stronger on steep faces. (Rotating the noise's coordinates to the
	// fall line swirls into contour-like moire at these distances, so only the bend is anisotropic.)
	float gully = 0.5;
	if (detail > 0.0) {
		vec2 fall = wn.xz / max(length(wn.xz), 1e-3);
		vec2 across = vec2(-fall.y, fall.x);
		float steep = 1.0 - wn.y;
		vec2 q = v_wp.xz / detail_size;
		float e = 0.3;
		float n0 = vnoise(q) + 0.5 * vnoise(q * 2.7 + 5.0);
		float nx = vnoise(q + vec2(e, 0.0)) + 0.5 * vnoise((q + vec2(e, 0.0)) * 2.7 + 5.0);
		float nz = vnoise(q + vec2(0.0, e)) + 0.5 * vnoise((q + vec2(0.0, e)) * 2.7 + 5.0);
		vec2 g = vec2(nx - n0, nz - n0) / e;
		gully = n0 / 1.5;
		vec2 q2 = v_wp.xz / (detail_size * 3.5);
		float b0 = vnoise(q2);
		vec2 gb = vec2(vnoise(q2 + vec2(0.3, 0.0)) - b0, vnoise(q2 + vec2(0.0, 0.3)) - b0) / 0.3;
		vec2 t = across * dot(g, across) * 0.85 + g * 0.15 + gb * 0.5;
		wn = normalize(wn - vec3(t.x, 0.0, t.y) * detail * (0.2 + steep));
		NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	}
	float slope = 1.0 - clamp(wn.y, 0.0, 1.0);
	float n = vnoise(v_wp.xz * 0.02) * 0.6 + vnoise(v_wp.xz * 0.11) * 0.4;
	vec3 rock = rock_color * (0.75 + 0.35 * n) * mix(0.75, 1.15, gully);
	// forest and meadow patches a few hundred metres across break up the flat green
	vec3 land = COLOR.rgb * mix(0.8, 1.08, smoothstep(0.25, 0.75, vnoise(v_wp.xz / 320.0 + 3.1)));
	vec3 c = mix(land, rock, smoothstep(rock_slope - 0.12, rock_slope + 0.12, slope + (n - 0.5) * 0.15));
	if (snow_line > 0.0) {
		float hy = v_wp.y + (n - 0.5) * 110.0;
		// treeline: forest and grass give way to bare rock and scree below the snow
		float rb = min(rock_band, 0.4 * snow_line);
		c = mix(c, rock, 0.85 * smoothstep(snow_line - rb, snow_line - rb * 0.35, hy));
		// a clear snow line; snow clings to all but the steepest faces, gullies hold it longer
		float s = smoothstep(snow_line - 15.0, snow_line + 35.0, hy);
		s *= 1.0 - smoothstep(0.42, 0.62, slope - (n - 0.5) * 0.2);
		c = mix(c, snow_color, s);
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
