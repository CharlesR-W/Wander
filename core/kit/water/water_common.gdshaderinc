// Shared look of the water kit (core/kit/water/, docs/recipes/water.md): the sea's colour and noise
// normals (core/look/water.tres; the scripts copy its n1/n2 in), plus a fake reflection of the land.
// No screen reads. Godot's sky reflection (IBL) does the sky; where the reflected ray points below the
// terrain skyline (`skyline`, 16 bearings, set by the script from the height map) the sky reflection is
// turned down and the land is added instead: dark near the waterline, the haze colour just under the
// ridge. Without it, every lake at a grazing angle mirrored the bright overcast and read as ice.

uniform vec3 deep_color : source_color = vec3(0.025, 0.045, 0.05);    // the sea's colour
uniform vec3 shallow_color : source_color = vec3(0.12, 0.105, 0.07);  // the bed seen through shallow water
uniform float roughness_v = 0.07;
uniform float specular_v = 0.5;
uniform sampler2D n1 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D n2 : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float skyline[16];                 // radians above the horizontal, bearing 0 = toward -Z, clockwise
uniform vec3 land_near : source_color = vec3(0.12, 0.13, 0.1);
uniform vec3 land_far : source_color = vec3(0.45, 0.46, 0.47);
uniform float land_reflect = 1.0;          // 0 = sky everywhere (open sea)

float water_skyline(vec2 d) {
	float b = atan(d.x, -d.y);
	float f = fract(b / 6.2831853) * 16.0;
	int i = int(floor(f)) % 16;
	return mix(skyline[i], skyline[(i + 1) % 16], f - floor(f));
}

// n, wp, cam in world space. spec -> SPECULAR, emis -> add to EMISSION.
void water_reflect(vec3 n, vec3 wp, vec3 cam, out float spec, out vec3 emis) {
	vec3 v = normalize(cam - wp);
	vec3 r = reflect(-v, n);
	float elev = asin(clamp(r.y, -1.0, 1.0));
	float hz = water_skyline(r.xz);
	// a soft band round the skyline: rippled normals flick across it, and a hard switch made black specks
	float m = land_reflect * (1.0 - smoothstep(hz - 0.07, hz + 0.04, elev));
	float fres = 0.02 + 0.98 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
	vec3 land = mix(land_near, land_far, smoothstep(0.0, max(hz, 0.03), elev));
	spec = specular_v * (1.0 - 0.9 * m);
	emis = land * fres * m;
}
