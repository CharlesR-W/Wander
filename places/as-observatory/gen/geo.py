import math
SH=9/51; RING=5*SH; TER=15*SH
DC=(7.6,-1.6,4.2); RG=11.92; PL_IN=11.05; PL_OUT=11.75
TC=(-3.4,3.2); TR=6.4; NST=10; TREAD=0.27; SA=14.0
def gl_y(r): return DC[1]+math.sqrt(max(0,RG*RG-r*r))
def rdc(x,z): return math.hypot(x-DC[0],z-DC[2])
def rtc(x,z): return math.hypot(x-TC[0],z-TC[1])
def btc(x,z): return math.degrees(math.atan2(-(z-TC[1]),x-TC[0]))
if __name__=="__main__":
    print("glass y at PL_IN",gl_y(PL_IN),"crown",DC[1]+RG)
    for r in (9.5,9.9,10.15,10.5,10.9,11.14): print(" r",r,"glass y",round(gl_y(r),2))
    for x in (-1.215,1.215,1.3,2.4,2.5,4,7.6):
        dz=math.sqrt(PL_OUT**2-(x-DC[0])**2); print("plinth north at x",x,"z",round(DC[2]-dz,3),"master",round(DC[2]-dz-84,3))
    dz=math.sqrt(PL_IN**2-(0.2-DC[0])**2); zd=DC[2]-dz
    b=math.degrees(math.atan2(-(zd-DC[2]),0.2-DC[0])); print("door x0.2 z",zd,"bearing",b)
    print("footprint x",DC[0]-PL_OUT,DC[0]+PL_OUT,"z",DC[2]-PL_OUT,DC[2]+PL_OUT)
    print("steps foot r",TR+TREAD*(NST+1),"x",TC[0]+TR+TREAD*(NST+1))
