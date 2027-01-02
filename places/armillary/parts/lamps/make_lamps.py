"""Lathe/tube meshes for the lamps -> mesh/*.obj (one surface per material). uv run --with numpy <this>"""
import numpy as np, pathlib
OUT = pathlib.Path(__file__).parent / "mesh"
class M:
    def __init__(s): s.v=[]; s.n=[]; s.f={}
    def grid(s, mat, P, Nn, flip=False):
        b=len(s.v); r,c=P.shape[:2]
        s.v+=P.reshape(-1,3).tolist(); s.n+=Nn.reshape(-1,3).tolist()
        for i in range(r-1):
            for j in range(c-1):
                a,d,e,g=b+i*c+j,b+i*c+j+1,b+(i+1)*c+j+1,b+(i+1)*c+j
                for t in ((a,d,e),(a,e,g)):
                    p=np.array([s.v[k] for k in t]); fn=np.cross(p[1]-p[0],p[2]-p[0])
                    if np.linalg.norm(fn)<1e-12: continue
                    if fn@np.array([s.n[k] for k in t]).sum(0)<0: t=(t[0],t[2],t[1])
                    s.f.setdefault(mat,[]).append(t)
    def lathe(s, mat, prof, seg=40, inward=False, o=(0,0,0), ax='y', smooth=True):
        """prof = [(r,y)...]; outward normals unless inward"""
        prof=np.array(prof,float)
        parts=[prof] if smooth else [prof[i:i+2] for i in range(len(prof)-1)]
        cen=prof.mean(0)
        for p in parts:
            t=np.gradient(p,axis=0); nn=np.stack([t[:,1],-t[:,0]],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
            mid=len(p)//2; ref=p[mid]-np.array([0,cen[1] if not smooth else p[:,1].min()-.02]) if smooth else p.mean(0)-np.array([0,cen[1]])
            sgn=np.sign((nn[mid]*ref).sum()) or 1
            if inward: sgn=-sgn
            nn*=sgn
            th=np.linspace(0,2*np.pi,seg+1); C,S=np.cos(th),np.sin(th)
            f=lambda r,y:np.stack([np.outer(r,C),np.repeat(y[:,None],seg+1,1),np.outer(r,S)],2)
            P=f(p[:,0],p[:,1]); Q=f(nn[:,0],nn[:,1])
            if ax=='z': P=P[...,[0,2,1]]; Q=Q[...,[0,2,1]]
            if ax=='x': P=P[...,[1,0,2]]; Q=Q[...,[1,0,2]]
            s.grid(mat,P+np.array(o),Q)
    def cyl(s, mat, r, y0, y1, **k): s.lathe(mat,[(0,y0),(r,y0),(r,y1),(0,y1)],smooth=False,**k)
    def tube(s, mat, pts, r, seg=10, closed=False):
        p=np.array(pts,float); t=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0)
        t/=np.linalg.norm(t,axis=1,keepdims=True)
        u=np.cross(t[0],[0,0,1.]); u=np.cross(t[0],[1.,0,0]) if np.linalg.norm(u)<.1 else u
        rows=[];nr=[]; th=np.linspace(0,2*np.pi,seg+1)
        for i in range(len(p)):
            u=u-t[i]*(u@t[i]); u/=np.linalg.norm(u); w=np.cross(t[i],u)
            n=np.outer(np.cos(th),u)+np.outer(np.sin(th),w); rows.append(p[i]+r*n); nr.append(n)
        if closed: rows.append(rows[0]); nr.append(nr[0])
        s.grid(mat,np.array(rows),np.array(nr))
    def box(s, mat, c, d):
        c=np.array(c);d=np.array(d)/2
        for a in range(3):
            for q in (-1,1):
                n=np.zeros(3);n[a]=q; u=np.zeros(3);u[(a+1)%3]=d[(a+1)%3]; w=np.zeros(3);w[(a+2)%3]=d[(a+2)%3]
                P=c+n*d+np.array([[-u-w,u-w],[-u+w,u+w]]); s.grid(mat,P,np.broadcast_to(n,(2,2,3)))
    def save(s,name):
        with open(OUT/f"{name}.obj","w") as f:
            f.write(f"# surfaces in order: {', '.join(s.f)}\no {name}\n")
            f.writelines("v %.5f %.5f %.5f\n"%tuple(v) for v in s.v); f.writelines("vn %.4f %.4f %.4f\n"%tuple(v) for v in s.n)
            for m,t in s.f.items():
                f.write(f"g {m}\nusemtl {m}\n"); f.writelines("f "+" ".join(f"{k+1}//{k+1}" for k in q)+"\n" for q in t)
        print(name,list(s.f),sum(map(len,s.f.values())),"tris")
def dome(R,h,y0,r0,k=10,p=2.2):
    """bell profile: radius r0 at the top y0+h to R at the rim y0"""
    u=np.linspace(0,1,k); return [(r0+(R-r0)*np.sin(a*np.pi/2)**.9, y0+h*(1-a**p)) for a in u]
def shade(m,R,h,y0,r0,o=(0,0,0),ax='y'):
    m.lathe("glass",dome(R,h,y0,r0),o=o,ax=ax); m.lathe("inner",dome(R-.004,h-.004,y0,r0-.001),inward=True,o=o,ax=ax)
    a=np.linspace(0,2*np.pi,41)[:-1]; m.tube("metal",[(R*np.cos(t)+o[0],y0+o[1],R*np.sin(t)+o[2]) for t in a],.0035,6,True)
# 1 pendant: bulb at the origin
m=M(); shade(m,.20,.135,-.085,.032)
m.lathe("metal",[(.034,.048),(.037,.055),(.034,.075),(.022,.085),(.018,.12),(.008,.13)],24); m.cyl("dark",.021,.03,.05,seg=20); m.save("pendant")
# ceiling rose, origin on the ceiling
m=M(); m.lathe("metal",[(.055,0),(.055,-.012),(.035,-.026),(.008,-.032)],28); m.save("rose")
# 2 caged bulkhead: origin on the wall, faces -Z; bulb at z -0.075
m=M(); m.lathe("body",[(.10,0),(.10,-.018),(.092,-.028),(.074,-.03),(.074,-.045),(.066,-.048),(.0,-.048)],32,ax='z',smooth=False)
jar=[(.056*np.cos(a)**.7 if a<1.57 else 0,-.06-.085*np.sin(a)) for a in np.linspace(0,np.pi/2,9)]
m.lathe("jar",[(.056,-.046)]+jar,28,ax='z')
for k in range(3):
    a=k*np.pi/3; pr=[(.068,-.045),(.068,-.075),(.064,-.11),(.05,-.138),(.026,-.153),(0,-.157)]; pr=pr+[(-r,z) for r,z in pr[-2::-1]]
    m.tube("cage",[(r*np.cos(a),r*np.sin(a),z) for r,z in pr],.0032,7)
for z,r in ((-.078,.069),(-.118,.0625)): m.tube("cage",[(r*np.cos(t),r*np.sin(t),z) for t in np.linspace(0,2*np.pi,33)[:-1]],.0032,7,True)
m.save("bulkhead")
# 3 desk lamp: origin under the base; arm reaches -Z; bulb at (0,.385,-.16)
m=M(); m.lathe("metal",[(.092,0),(.092,.012),(.085,.02),(.05,.027),(.022,.04),(.013,.06),(.010,.08)],36)
g=[(0,.07,0),(0,.2,0),(0,.36,0)]+[(0,.40+.08*np.sin(a),-.08+.08*np.cos(a)) for a in np.linspace(0,np.pi*.97,14)]; m.tube("metal",g,.0065,12)
m.lathe("metal",[(.0066,.19),(.011,.195),(.011,.215),(.0066,.22)],20)
o=(0,.385,-.16); shade(m,.115,.085,-.045,.022,o=o); m.lathe("metal",[(.024,.034),(.025,.042),(.018,.052),(.006,.056)],20,o=o); m.save("desk")
# 4 chart light: origin on the wall, 0.6 m long trough, arms 0.16 m out; strip at (0,.0,-.17)
m=M(); L=.30; c=np.array([0,.0,-.17]); th=np.linspace(-.25,np.pi+.25,15); tilt=np.radians(-28)
for mat,r,sg in (("metal",.032,1),("inner",.030,-1)):
    yz=np.stack([np.sin(th+tilt),np.cos(th+tilt)],1)
    P=np.stack([np.concatenate([[x],c[1:]+r*q]) for x in (-L,L) for q in yz]).reshape(2,15,3); Nn=np.stack([np.concatenate([[0],sg*q]) for x in (-L,L) for q in yz]).reshape(2,15,3); m.grid(mat,P,Nn)
for x in (-L,L):
    f=np.array([c+[x,0,0]]+[[x,c[1]+.032*np.sin(t+tilt),c[2]+.032*np.cos(t+tilt)] for t in th]); s=np.sign(x)
    for q in (s,-s):
        b=len(m.v); m.v+=f.tolist(); m.n+=[[q,0,0]]*len(f)
        for i in range(1,len(f)-1):
            t=(b,b+i,b+i+1); p=f[[0,i,i+1]]; 
            if np.cross(p[1]-p[0],p[2]-p[0])[0]*q<0: t=(t[0],t[2],t[1])
            m.f["metal"].append(t)
for x in (-.17,.17): m.tube("metal",[(x,-.05,0),(x,-.045,-.03),(x,-.02,-.075),(x,.015,-.12),(x,.03,-.155)],.005,8); m.lathe("metal",[(.02,0),(.02,-.006),(.006,-.01)],18,o=(x,-.05,0),ax='z')
m.save("chart_light")
