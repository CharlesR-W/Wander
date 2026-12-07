# maze: cells (i,j) on a 2 m grid; walls on every edge of a maze cell unless the edge is listed open
from geo import *
CS=2.0; X0=-0.8; Z0=-7.8
HW=0.27   # half wall thickness (two 0.26 runs back to back + 0.02)
RCLIP=9.85
def cx(i): return X0+(i+0.5)*CS
def cz(j): return Z0+(j+0.5)*CS
M = {(4,2),(5,2),(6,2), (4,3),(5,3),(6,3),(7,3), (4,4),(5,4),(6,4),(7,4),
     (4,5),(5,5),(6,5),(7,5),(8,5), (4,6),(5,6),(6,6),(7,6),(8,6),
     (4,7),(5,7),(6,7),(7,7), (4,8),(5,8),(6,8),(7,8), (4,9),(5,9),(6,9)}
OPEN = set()
def o(a,b): OPEN.add(frozenset([a,b]))
# axis: stair court (3,5) -> entrance (4,5) -> clearing (5..6,5..6) -> (7,5) -> glass clearing (8,5..6) -> ring
o((3,5),(4,5)); o((4,5),(5,5))
for a_,b_ in [((5,5),(6,5)),((5,6),(6,6)),((5,5),(5,6)),((6,5),(6,6))]: o(a_,b_)
o((6,5),(7,5)); o((7,5),(8,5)); o((8,5),(8,6)); o((7,6),(8,6)); o((8,5),(9,5)); o((8,6),(9,6))
o((4,6),(5,6))                                   # nook off the clearing
# north: east-west rows joined serpentine-fashion (walls mostly run along the line of sight from the terrace)
for j in (4,3): 
    for i in (4,5,6): o((i,j),(i+1,j))
o((4,2),(5,2)); o((5,2),(6,2))
o((4,5),(4,4)); o((7,4),(7,5))                   # row j4 joins the axis at both ends (a loop)
o((5,4),(5,3)); o((7,3),(8,3))                   # j4 -> j3; j3 ends at the glass
o((4,3),(4,2)); o((4,2),(3,2)); o((6,2),(7,2))   # j3 -> j2; j2 opens to the forecourt and ends at the desk by the glass
# south: the same idea mirrored
for j in (7,8):
    for i in (4,5,6): o((i,j),(i+1,j))
o((4,9),(5,9)); o((5,9),(6,9))
o((5,6),(5,7)); o((7,6),(7,7))                   # row j7 joins the clearing and the glass approach (a loop)
o((4,7),(4,8)); o((4,8),(3,8)); o((7,8),(8,8))   # j7 -> j8; j8 opens to the lounge and ends at the glass
o((6,8),(6,9)); o((6,9),(6,10))                  # j8 -> j9; j9 ends at the glass (south); (4,9) is a dead-end nook
def walls():
    segs=set()
    for (i,j) in M:
        for (di,dj) in [(1,0),(-1,0),(0,1),(0,-1)]:
            n=(i+di,j+dj)
            if frozenset([(i,j),n]) in OPEN: continue
            if di==1: segs.add((X0+(i+1)*CS,Z0+j*CS,X0+(i+1)*CS,Z0+(j+1)*CS))
            if di==-1: segs.add((X0+i*CS,Z0+j*CS,X0+i*CS,Z0+(j+1)*CS))
            if dj==1: segs.add((X0+i*CS,Z0+(j+1)*CS,X0+(i+1)*CS,Z0+(j+1)*CS))
            if dj==-1: segs.add((X0+i*CS,Z0+j*CS,X0+(i+1)*CS,Z0+j*CS))
    return [tuple(round(c,4) for c in s) for s in segs]
def merge(segs):
    out=[]
    for s in sorted(segs, key=lambda s:(s[0]!=s[2], s[0] if s[0]==s[2] else s[1], s[1] if s[0]==s[2] else s[0])):
        if out:
            p=out[-1]
            if s[0]==s[2]==p[0]==p[2] and abs(s[1]-p[3])<1e-6: out[-1]=(p[0],p[1],s[2],s[3]); continue
            if s[1]==s[3]==p[1]==p[3] and abs(s[0]-p[2])<1e-6: out[-1]=(p[0],p[1],s[2],s[3]); continue
        out.append(s)
    return out
def clip(segs):
    out=[]
    for (x0,z0,x1,z1) in segs:
        L=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L,(z1-z0)/L
        ins=[k*0.05 for k in range(int(round(L/0.05))+1) if rdc(x0+ux*k*0.05,z0+uz*k*0.05)<=RCLIP-HW]
        if not ins: continue
        t0,t1=min(ins),max(ins)
        if t1-t0<0.9: continue
        out.append((round(x0+ux*t0,3),round(z0+uz*t0,3),round(x0+ux*t1,3),round(z0+uz*t1,3)))
    return out
LABEL={(4,6):"N",(4,9):"N",(6,2):"D",(8,5):"G",(8,6):"G",(5,5):"C",(6,6):"C"}
def cells(ch): return [(cx(i),cz(j)) for (i,j),k in LABEL.items() if k==ch]
if __name__=="__main__":
    w=clip(merge(walls())); print(len(w),"runs, total length",round(sum(math.hypot(s[2]-s[0],s[3]-s[1]) for s in w),1))
