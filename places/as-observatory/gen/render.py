from geo import *
import maze, math, sys
sc=36; ox=-6; oz=-9
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{27*sc}" height="{27*sc}" style="background:white"><rect width="100%" height="100%" fill="white"/>']
def P(x,z): return ((x-ox)*sc,(z-oz)*sc)
def circ(c,r,col,w=2,fill="none"):
    x,y=P(*c); o.append(f'<circle cx="{x}" cy="{y}" r="{r*sc}" stroke="{col}" stroke-width="{w}" fill="{fill}"/>')
def line(a,b,col,w=1): o.append(f'<line x1="{P(*a)[0]}" y1="{P(*a)[1]}" x2="{P(*b)[0]}" y2="{P(*b)[1]}" stroke="{col}" stroke-width="{w}"/>')
def rect(a,b,col,fill="none",w=2):
    x0,y0=P(*a); x1,y1=P(*b); o.append(f'<rect x="{min(x0,x1)}" y="{min(y0,y1)}" width="{abs(x1-x0)}" height="{abs(y1-y0)}" stroke="{col}" fill="{fill}" stroke-width="{w}"/>')
for k in range(-6,21): line((k,-9),(k,18),"#eee"); line((-6,k),(21,k),"#eee")
circ((DC[0],DC[2]),PL_OUT,"#777"); circ((DC[0],DC[2]),PL_IN,"#777"); circ((DC[0],DC[2]),9.9,"#5af",1)
circ(TC,TR,"green",3); circ(TC,TR+TREAD*(NST+1),"#9b8",1); circ((0,2),1.7,"#444",3)
for b in (-SA,SA):
    a=math.radians(b); line((TC[0]+TR*math.cos(a),TC[1]-TR*math.sin(a)),(TC[0]+(TR+3.08)*math.cos(a),TC[1]-(TR+3.08)*math.sin(a)),"green",2)
rect((-1.215,-9.77),(1.215,-6.05),"black"); rect((-1.2,-6.0),(2.5,-3.6),"purple")
for s in maze.clip(maze.merge(maze.walls())):
    x0,z0,x1,z1=s
    if abs(x0-x1)<1e-6: rect((x0-maze.HW,z0),(x0+maze.HW,z1),"#3a2510","#a06e3c",1)
    else: rect((x0,z0-maze.HW),(x1,z1+maze.HW),"#3a2510","#a06e3c",1)
for ch,col in [("C","#fc8"),("G","#7cf"),("N","#fe9"),("D","#f99")]:
    for (x,z) in maze.cells(ch):
        p=P(x,z); o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="8" fill="{col}"/><text x="{p[0]-4}" y="{p[1]+4}" font-size="11">{ch}</text>')
p=P(0.2,-4.0); o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="5" fill="red"/>')
for extra in sys.argv[2:]:
    x,z,lab=extra.split(","); p=P(float(x),float(z)); o.append(f'<circle cx="{p[0]}" cy="{p[1]}" r="4" fill="blue"/><text x="{p[0]+5}" y="{p[1]}" font-size="10" fill="blue">{lab}</text>')
o.append("</svg>"); open("plan.svg","w").write("\n".join(o))
import subprocess; subprocess.run(["magick","plan.svg",sys.argv[1]],check=True)
