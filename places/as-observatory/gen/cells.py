from geo import *
import sys
CS=float(sys.argv[1]); X0=float(sys.argv[2]); Z0=float(sys.argv[3])
nx=int((19.5-X0)/CS)+1; nz=int((16.5-Z0)/CS)+1
for j in range(nz):
    row=""
    for i in range(nx):
        x0,x1,z0,z1=X0+i*CS,X0+(i+1)*CS,Z0+j*CS,Z0+(j+1)*CS
        corners=[(x0,z0),(x1,z0),(x0,z1),(x1,z1)]
        cen=((x0+x1)/2,(z0+z1)/2)
        inn=sum(rdc(*c)<=10.0 for c in corners)
        ter=any(rtc(*c)<TR+0.5 for c in corners+[cen])
        st=any(rtc(*c)<TR+TREAD*(NST+1)+0.9 and abs(btc(*c))<SA+10 for c in corners+[cen])
        ch = "T" if ter else ("s" if st else ("#" if inn==4 else ("+" if rdc(*cen)<9.9 else ".")))
        row+=ch
    print(f"z{Z0+j*CS:6.1f} {row}")
print("x lines", [round(X0+i*CS,2) for i in range(nx+1)])
