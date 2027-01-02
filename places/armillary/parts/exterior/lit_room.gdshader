shader_type spatial;
// A lived-in room seen through its glass from outside, without the room: a back wall, floor and ceiling found by
// ray, warm lamps in some bays. For windows that are only ever seen from tens of metres off.
// UV = metres along the glass and up it. Glass bars are drawn too.
uniform vec3 warm : source_color = vec3(1.0, 0.80, 0.56);
uniform float energy = 1.0;
uniform float depth = 4.6;
uniform float height = 2.3;
uniform float bay = 1.6;             // metres between bars
uniform float dark_bays : hint_range(0, 1) = 0.25;
uniform bool by_bearing = false;     // the Deck: bearing 40-300 lived in, the rest nearly dark
uniform float seed = 0.0;
varying vec3 opos;
void vertex() { opos = VERTEX; }
float h1(float p) { p = fract(p * 0.1031 + seed * 0.37); p *= p + 33.33; p *= p + p; return fract(p); }
void fragment() {
	// view ray in the window's own frame: x along, y up the glass, z inward
	vec3 N = normalize(NORMAL);
	vec3 du = dFdx(VERTEX), dv = dFdy(VERTEX); vec2 tu = dFdx(UV), tv = dFdy(UV);
	vec3 T = normalize((du * tv.y - dv * tu.y) * sign(tu.x * tv.y - tv.x * tu.y) + 1e-9), Bn = normalize(cross(N, T)); Bn *= sign(dot(Bn, (dv * tu.x - du * tv.x) * sign(tu.x * tv.y - tv.x * tu.y)) + 1e-9);
	vec3 V = -VIEW; vec3 r = vec3(dot(V, T), dot(V, Bn), max(0.02, dot(V, -N)));
	float tz = depth / r.z, ty = r.y > 0.0 ? (height + 0.2 - UV.y) / max(r.y, 1e-4) : (-0.45 - UV.y) / min(r.y, -1e-4);
	float tt = min(tz, ty); vec3 p = vec3(UV, 0.0) + r * tt;
	float room = 4.2, id = floor(p.x / room), on = step(dark_bays, h1(id + 3.0));
	vec2 lamp = vec2((id + 0.3 + 0.4 * h1(id)) * room, 1.1 + 0.6 * h1(id + 9.0));
	float ld = length(vec3(p.x - lamp.x, p.y - lamp.y, (p.z - depth + 0.7) * 1.0));
	float pool = on * (0.9 / (0.6 + ld * ld)) + 0.05;
	float stuff = ty < tz ? (r.y < 0.0 ? 0.45 : 0.8) : mix(0.35, 1.0, step(0.35, h1(floor(p.x * 2.6) + floor(p.y * 2.4) * 17.0)));
	float live = 1.0;
	if (by_bearing) { float b = degrees(atan(opos.x, -opos.z)); b = b < 0.0 ? b + 360.0 : b; live = smoothstep(38.0, 46.0, b) * (1.0 - smoothstep(296.0, 304.0, b)) + 0.12; }
	float aa = fwidth(UV.x) / bay, f = abs(fract(UV.x / bay) - 0.5) * 2.0, w = 0.09 / bay * 2.0;
	float bar = 1.0 - smoothstep(1.0 - w - aa * 2.0, 1.0 - w + 0.01, f) * clamp(w / max(aa, 1e-4), 0.0, 1.0);
	ALBEDO = vec3(0.02); ROUGHNESS = 0.15; SPECULAR = 0.6;
	EMISSION = warm * pool * stuff * live * bar * energy;
}
