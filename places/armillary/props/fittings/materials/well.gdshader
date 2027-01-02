shader_type spatial;
// A floor port that needs no hole: every pixel looks along its own ray into a steel well `depth` deep, and out of the
// bottom of it at snow ridges `height` metres below, sliding past at `speed`. The mesh is a flat disc at y = 0 of its own node.
uniform float radius = 0.8; uniform float depth = 0.62; uniform float height = 500.0;
uniform vec2 flow = vec2(0.0, 80.0);      // m/s over the ground, in the node's own xz (+z is toward the front of the prop)
uniform float outside = 1.0;              // brightness of the ground
uniform float lip = 1.0;                  // brightness of the lit top of the well
varying vec3 mp;
float h2(vec2 p) { p = fract(p*vec2(.1031, .1030)); p += dot(p, p.yx+33.33); return fract((p.x+p.y)*p.x); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float ridges(vec2 p) { float a = 0.0, w = .5; for (int i=0;i<5;i++) { float n = 1.0-abs(2.0*vn(p)-1.0); a += w*n*n; p = mat2(vec2(1.6,1.2), vec2(-1.2,1.6))*p; w *= .5; } return a; }
void vertex() { mp = VERTEX; }
void fragment() {
	vec3 cam = (inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; vec3 d = normalize(mp-cam); d.y = min(d.y, -.02); d.xz *= .78;   // the glass bends the ray down
	vec2 p = mp.xz; float a = dot(d.xz, d.xz), b = dot(p, d.xz), c = dot(p, p)-radius*radius; float t = a > 1e-6 ? (-b+sqrt(max(b*b-a*c, 0.0)))/a : 1e3;
	float y = t*-d.y; vec3 col;
	if (y < depth) {
		vec2 q = p+d.xz*t; float ang = atan(q.x, q.y)/PI; vec3 n = vec3(-q.x, 0.0, -q.y)/radius; float e = fwidth(y)+1e-4;
		float band = smoothstep(.016+e, .016, abs(y-depth*.30))+smoothstep(.016+e, .016, abs(y-depth*.66))+smoothstep(.03+e, .03, abs(y-depth));
		vec2 rv = vec2((fract(ang*18.0)-.5)*PI*radius/18.0, 0.0); float rivet = smoothstep(.009, .006, length(vec2(rv.x, y-depth*.30)))+smoothstep(.009, .006, length(vec2(rv.x, y-depth*.66)));
		float fall = exp(-y*3.6)*.9+.03; col = mix(vec3(.10,.135,.115), vec3(.20,.21,.185), clamp(band,0.0,1.0))*fall*(.55+.45*n.z)*lip*.42; col += vec3(.10,.085,.06)*rivet*fall*lip; col *= 1.0-.5*smoothstep(.03, .0, abs(y-depth*.30-.03))*(1.0-band);
	} else {
		vec2 g = d.xz/-d.y*height - flow*TIME; vec2 k = g/310.0; float s = ridges(k), s1 = ridges(k+vec2(.03,.02)); float slope = clamp((s-s1)*7.0+.45, 0.0, 1.0);
		float px = fwidth(k.x)+fwidth(k.y); slope = mix(slope, .45, clamp(px*2.0-.2, 0.0, 1.0));
		col = mix(vec3(.010,.013,.019), vec3(.115,.135,.165), slope*smoothstep(.18,.72,s)); col = mix(col, vec3(.014,.016,.02), smoothstep(.55,.30,s)*.7);      // rock, then snow catching what light there is
		float scud = vn((d.xz/-d.y*170.0-flow*TIME)/95.0)*vn((d.xz/-d.y*170.0-flow*TIME)/38.0+7.0); col = mix(col, vec3(.060,.068,.080), smoothstep(.2,.75,scud)*.75); col *= outside;
	}
	ALBEDO = vec3(.006,.009,.008); EMISSION = col; ROUGHNESS = .035; SPECULAR = .55;
}
