# Adapted from land-steppe / tools/wander/landforms/plain_scarp.py.
L = Land(size=1536, res=1.0, walk=560, water=None)
x, z = L.x, L.z
h = 21 + L.noise(260, seed=1) * 1.6 + L.noise(60, seed=2, octaves=3) * 0.35
r = np.sqrt(((x-100)/145)**2 + ((z+215)/105)**2)
edge = r + L.noise(70, seed=5, octaves=2) * 0.035
mesa = 30 * (1-smooth(0.83, 1.02, edge))
h += mesa
notch = [(60,-85), (77,-120), (96,-165), (110,-205)]
ramp = np.interp(z, [-205,-85], [51.0,21.0])
k = 1-smooth(13,32,L.dist(notch))
h = h*(1-k) + np.minimum(h,ramp)*k
# Broad, nearly level ground around the built pool.
d = np.hypot(x+101,z-120)
k = 1-smooth(22,38,d)
h = h*(1-k)+21*k
route=[(-85,192),(-68,147),(-78,140),(-81,125),(-68,120),(-54,95),(-30,65),(-5,30),(18,-8),(42,-55),(60,-85),(77,-120),(96,-165),(110,-192)]
h=L.path(h,route,width=3.2,smooth_m=22,name="keepers_route")
h=L.path(h,[(-81,125),(-82,128)],width=2.6,name="bell")
h=L.lake(h,(-101,120),(13.5,13.5),20.2,bottom=15.5,shelf=18,wobble=0,name="bell_pool")
gz,gx=np.gradient(h); grad=np.hypot(gx,gz)
cover=L.cover(base=0.65,edge=1.0,edge_m=14)*np.clip(0.85+0.35*L.noise(18,seed=18,octaves=2),0.4,1.1)
L.mark("Bell pool",-101,120);L.mark("Source",100,-205);L.mark("Camp",-37,63)
L.save(h,rock=smooth(0.55,1,grad),heather=np.clip(0.35+0.4*L.noise(70,seed=13),0,1),cover=np.clip(cover*(1-smooth(0.35,0.7,grad)),0,1))
