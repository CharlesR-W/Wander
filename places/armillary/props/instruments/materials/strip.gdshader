shader_type spatial;
// Running strip chart. UV is metres (u across from the left edge, v along; paper runs toward +v, pens at v = pen_v).
#include "trace.gdshaderinc"
uniform float speed = .004; uniform float pen_v = .1; uniform float width = .3; uniform float pens = 3.0; uniform float start = 40.0;
float ln(float d, float w) { float f = fwidth(d); return 1.0-smoothstep(w, w+max(f,1e-5)*1.2, abs(d)); }
void fragment() {
	float s = start + TIME*speed; float y = UV.y-pen_v; float at = s-y;      // the paper under here passed the nib at `at`
	vec3 c = vec3(.80,.775,.70);
	float g = fract(at/.005)*.005, m = fract(at/.05)*.05; float gx = fract(UV.x/.005)*.005;
	float fade = clamp(1.5-fwidth(UV.y)/.002,0.0,1.0);
	c = mix(c, vec3(.47,.60,.52), .35*fade*max(ln(min(g,.005-g),.0001), ln(min(gx,.005-gx),.0001)));
	c = mix(c, vec3(.36,.52,.44), .6*ln(min(m,.05-m),.00018));
	if (y > 0.0) for (float i=0.0;i<pens;i++) {
		float w = width/pens, cx = (i+.5)*w; float x = cx+trace(at,i)*w*.42;
		float sl = (trace(at+.0006,i)-trace(at-.0006,i))*w*.42/.0012;
		c = mix(c, i==1.0?vec3(.45,.06,.05):vec3(.04,.05,.13), .92*ln((UV.x-x)/sqrt(1.0+sl*sl),.00035));
	}
	ALBEDO = c*c; ROUGHNESS = .85; SPECULAR = .2;
}
