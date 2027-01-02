// One pen's position, -1..1, as a function of s = metres of paper that have passed. Paper and pen both call it,
// so the ink always starts exactly under the nib.
float trace(float s, float ch) {
	float a = .35*sin(s*(23.0+ch*7.0)+ch*2.1) + .18*sin(s*(61.0+ch*13.0)) + .05*sin(s*(310.0+ch*40.0))*(.5+.5*sin(s*9.0+ch));
	float q = fract(s/(.9+ch*.13)+ch*.37)-.5;                       // now and then a strike: a kick that rings down
	a += step(0.0,q)*exp(-q*26.0)*sin(q*420.0)*.75;
	return clamp(a,-.98,.98);
}
