# Quick top-down layout check for the observatory wing: python3 places/as-observatory/plan_svg.py places/arctic-station/wings/observatory.tscn /tmp/plan.svg && magick /tmp/plan.svg /tmp/plan.png
import re, math, sys
t = open(sys.argv[1]).read()
DC=(5.5,2.55); TC=(-2.6,2.4)
sc=30; ox=-5; oz=-8
def P(x,z): return ((x-ox)*sc, (z-oz)*sc)
out=['<svg xmlns="http://www.w3.org/2000/svg" width="660" height="660" style="background:white">']
def circ(c,r,col,fill="none"):
    x,y=P(*c); out.append(f'<circle cx="{x}" cy="{y}" r="{r*sc}" stroke="{col}" fill="{fill}" stroke-width="2"/>')
circ(DC,9.45,"#888"); circ(DC,8.85,"#888"); circ(TC,5.4,"green"); circ(TC,6.9,"#9a7"); circ((0,2),1.7,"#555"); circ(DC,6.9,"#4af")
for m in re.finditer(r'\[node name="([^"]+)"[^\]]*\]\n((?:[^\[\n].*\n)*)', t):
    name, body = m.group(1), m.group(2)
    pm = re.search(r'position = Vector3\(([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\)', body)
    if not pm: continue
    x,y,z = map(float, pm.groups())
    rm = re.search(r'rotation_degrees = Vector3\([-\d.]+, ([-\d.e]+),', body); ry = float(rm.group(1)) if rm else 0
    if name.startswith("Shelf") and "length" in body:
        L=float(re.search(r'length = ([\d.]+)',body).group(1)); a=math.radians(ry)
        ex=(math.cos(a), -math.sin(a)); ez=(math.sin(a), math.cos(a))
        pts=[(x,z),(x+L*ex[0],z+L*ex[1]),(x+L*ex[0]-0.3*ez[0],z+L*ex[1]-0.3*ez[1]),(x-0.3*ez[0],z-0.3*ez[1])]
        out.append('<polygon fill="#c96" stroke="#000" stroke-width="0.5" points="'+" ".join(f"{P(*p)[0]},{P(*p)[1]}" for p in pts)+'"/>')
    elif any(name.startswith(k) for k in ("Terrace","Nook","Glass","Desk","Whiteboard","Kitchen","Plant","Coffee","CallBox","PorchDoor","ObsLanding")) and "Light" not in name and "Bounce" not in name and "Ramp" not in name and "Floor" not in name and "Skirt" not in name:
        px,py=P(x,z); out.append(f'<circle cx="{px}" cy="{py}" r="5" fill="red"/><text x="{px+6}" y="{py}" font-size="9">{name}</text>')
    elif name.startswith("ObsShot") or name.startswith("ObsWp9"):
        px,py=P(x,z); col="orange" if "Shot" in name else "blue"
        out.append(f'<circle cx="{px}" cy="{py}" r="3" fill="{col}"/><text x="{px+4}" y="{py+8}" font-size="8" fill="{col}">{name[3:]}</text>')
x,y=P(-1.2,-6); x2,y2=P(2.5,-3); out.append(f'<rect x="{x}" y="{y}" width="{x2-x}" height="{y2-y}" fill="none" stroke="purple"/>')
x,y=P(-1.215,-9.77); x2,y2=P(1.215,-6.05); out.append(f'<rect x="{x}" y="{y}" width="{x2-x}" height="{y2-y}" fill="none" stroke="black"/>')
out.append('</svg>'); open(sys.argv[2],"w").write("\n".join(out))
