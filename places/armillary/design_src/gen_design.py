import sys, math
sys.path.insert(0,'/home/crw/Programming/Wander/tools')
from wander import design_shells as shl, design_shapes as shp
A1,A2,A3=(0.351,0.902,0.251),(0.906,-0.395,0.155),(0.239,0.173,-0.956)
# ---- the v8 form (brief.md "Form", "Loops at the drums"; model form-v8.html)
R_IN,R_MID,R_HALO=77.4,115.4,144            # loop radii, to the middle of each ribbon
S_IN,S_MID,S_HALO=[1.2,4.5],[1.2,5],[6,1.2] # ribbon sections: radial, along the axis
DRUM_IN,DRUM_TOWER,DRUM_OUT=(41,71),(79,109),(117,147)   # Stores and Long room; Chart loft and Lens room; Helm and Listening room
COLLAR=4.9                                  # Halo's collar round the outer end of the Helm and Listening room, to its middle
# ---- the gondola as built (parts/gondola: gondola_ring.gd, gondola_station.gd, README.md)
CLEAR,CAR_Y,CAB_FACE=3.12,1.25,1.28         # ribbon face to cabin centre; floor to cabin centre; cabin centre to its door
LAND_HW,LAND_D=1.3,1.8                      # landing: half width, depth
DOOR_SIDE=-1                                # one side of each loop for every landing: against the loop's axis
QUARTER_OLD,DOORS,ARC_OLD=38,5,(70-.6-3.12)*math.pi/2   # measured: 38 s moving + 5 s of doors for a quarter of the old 70 m loop
O=[]; route=[]
def v(x):
    if isinstance(x,bool): return 'true' if x else 'false'
    if isinstance(x,(int,float)): return f"{round(x,2):g}"
    if isinstance(x,str): return '"'+x.replace('"','\\"')+'"'
    return '['+', '.join(v(a) for a in x)+']'
def T(_t,**k):
    O.append(f"\n[[{_t}]]\n"+'\n'.join(f"{a} = {v(b)}" for a,b in k.items() if b is not None))
def H(s): O.append(f"\n# ======== {s}")
def sp(id,**k): T('space',id=id,**k)
def link(a,b,**k): T('link',between=[a,b],**({'kind':'open'}|k))
def win(s,side,**k): T('link',space=s,side=side,kind='window',**k)
def blk(space,label,size,turn=0,**k): T('block',space=space,label=label,size=size,turn=turn or None,**k)
r2=lambda p:[round(a,2) for a in p]
mul=lambda a,s:[round(x*s,3) for x in a]
def at(b,r,lat=0):
    f=shp.bearing_vec(b); return [f[0]*r-f[1]*lat, f[1]*r+f[0]*lat]
SH={}
def shell(id,label,p,q,slot,glass):
    SH[id]=dict(shl.cylinder(p,q,4,slot,52,24),id=id)
    T('shell',id=id,label=label,**{'from':p,'to':q},radius=4,slot=slot,glass=glass)

# ---------------- Sun
H("THE SUN: a 26 m glazed globe. Hall floor 4 m below the Deck; the gallery on the Deck's level, where both gangways arrive")
SH['sun']=dict(id='sun',shape='globe',centre=[0,0,0],radius=13,heading=217.5)
T('shell',id='sun',label='The Sun',centre=[0,0,0],radius=13,heading=217.5)
sp('hall',stop=r2(shl.place(SH['sun'],-5.7,-1.9)),label='Sun: machine hall',kind='room',shell='sun',level=-4,height=16,purpose="The computer that resolves the survey. Its valves are the glow of the whole ship.",art="concept/v3-sun-hall.png",
   furniture=["valve cabinets in two curved ranks, 2.4 m high","operator's desk facing the plotting tables","two plotting tables side by side: field map, optical map","bank of round scopes","bedroll and coffee ring under the gallery"],lights=["thousands of valves","green-shaded desk lamp","lamps over the two tables"],read=["today's run sheet on the operator's desk"])
sp('sungal',label='Sun: gallery',kind='deck',shell='sun',level=0,run=[2.5,13],height=10,purpose="Arrive above the machines and look down on them.",furniture=["rail desk with the log","two wing chairs at the glass","paper recorders"],lights=["valve glow from below","two brass lamps"])
sp('sunstair',label='Sun: stair',kind='stair',shell='sun',run=[-3.9,2.5],across=0,width=1.6,level=-4,top=0,figure=False)
link('hall','sunstair'); link('sunstair','sungal')
cab=lambda b,l:(0,10.5*math.cos(math.radians(b)),10.5*math.sin(math.radians(b)),b,[4.6,.8,2.4],l)
for a,u,x,t,sz,l in [cab(148,'Valve cabinets'),cab(-148,'Valve cabinets'),*[cab(s*b,'') for s in(1,-1) for b in(118,88,58)],
  (0,-7.2,-1.55,0,[2.6,1.7,.95],'Field map'),(0,-7.2,1.55,0,[2.6,1.7,.95],'Optical map'),(0,-4.9,-3.3,20,[2.2,.8,.78],"Operator's desk"),(0,-5.6,5.6,48,[2.6,.7,1.6],'Round scopes'),(0,8.6,0,0,[4.2,.9,.45],'Settle, bedroll')]:
    blk('hall',l or 'Cabinets',sz,t,local=[u,x])
blk('sungal','Log desk',[2.2,.7,1.05],local=[3.2,-4.2]); blk('sungal','Recorders',[2.4,.6,1.3],local=[3.2,4.2]); blk('sungal','Chairs',[2.6,.9,.45],local=[9.5,0])

# ---------------- Deck
H("THE DECK: one level ring, radius 38 to its middle, 5 m wide")
D=dict(centre=[0,0],radius=38,width=5,height=2.9)
deck=[('library','Library',[100,165],"The best wall of books on the ship, with the gold Sun over your shoulder.","concept/v1-ring-library.png",["bookcases to the ceiling, inner side","long reading table","ladder on a rail","armchair by the forward glass"],["green reading lamps","picture lights on the shelves"]),
('desk','Main desk',[40,100],"The desk where the work is thought about: blackboard behind, weather ahead.","concept/air-6-chartroom.png",["big oak desk facing the wind","slate blackboard, inner side","plan chests","coffee on a hotplate"],["desk lamp","blackboard light"]),
('north','North gallery',[340,40],"Nearly empty: slanted glass both ways, storm outside.","concept/v3-horizon-gallery.png",["bench along the glass","coat hooks and boots at the Stores stair"],["low lamps at knee height"]),
('west','West gallery',[300,340],"The quiet, dark stretch behind the Sun.",None,["bedroll in the corner","telescope on a stand"],["one wall lamp"]),
('kitchen','Kitchen',[225,300],"Warm, worn, one person's.",None,["counter and range, inner side","table for one, chairs for three","coffee machine the size of a boiler"],["bulb over the table","range hood lamp"]),
('coffee','Coffee corner',[165,225],"A low sofa, records, a small blackboard. Stair down to the Long room.",None,["sofa facing out","low table","record player and shelf","small blackboard"],["standard lamp"])]
for i,l,a,p,art,f,li in deck:
    sp(i,label='Deck: '+l.lower(),arc=a,**D,purpose=p,art=art,furniture=f,lights=li); win(i,'outer',sill=.45,head=2.7)
win('west','inner',sill=.45,head=2.7); win('north','inner',sill=.45,head=2.7); win('desk','inner',sill=1.5,head=2.7)
for a,b in [('library','desk'),('desk','north'),('north','west'),('west','kitchen'),('kitchen','coffee'),('coffee','library')]: link(a,b)
for b,g,to in [(150,'gang_a','library'),(285,'gang_b','kitchen')]:
    sp(g,label='Gangway, '+('library' if b==150 else 'kitchen')+' side',kind='corridor',centre=at(b,24.15),heading=b,size=[2,22.2,2.5],walls='glass',figure=False,purpose="Glass tube from the Deck to the Sun; the gallery fills the far end.",lights=["the Sun itself"])
    link('sungal',g,width=1.6); link(g,to,width=1.6)
for b in (105,113,121,129,137,160):
    blk('library','Books',[4.4,.45,2.5],180,polar=[b,36.05])
for b in (118,130): blk('library','Reading table',[3.6,1.1,.75],polar=[b,39.3])
blk('library','Armchair',[1,1,.45],polar=[142,39.6])
blk('desk','Main desk',[2.8,1,.76],polar=[78,39]); blk('desk','Blackboard',[4.2,.15,2.2],polar=[78,35.9])
for b in (58,64): blk('desk','Plan chest',[1.6,1,.95],polar=[b,36.4])
blk('kitchen','Counter and range',[7,.7,.92],polar=[262,36.2]); blk('kitchen','Counter',[4,.7,.92],polar=[274,36.2]); blk('kitchen','Table',[1.8,1,.75],polar=[262,39]); blk('kitchen','Dresser',[2.4,.5,2.1],polar=[246,36.1])
blk('coffee','Sofa',[2.6,1,.45],polar=[210,37.2]); blk('coffee','Low table',[1.4,.7,.4],polar=[210,39]); blk('coffee','Records',[2.4,.45,1.2],polar=[177,36.1])
blk('north','Bench',[5,.5,.45],polar=[355,39.9]); blk('north','Bench',[5,.5,.45],polar=[28,39.9]); blk('west','Bedroll',[2.1,1,.3],polar=[312,39.6])

# ---------------- shells
H("THE SIX DRUMS: one shell, 8 x 30 m, on the three gimbal axes; slot = the way its long window faces")
shell('stores','Stores',mul(A3,DRUM_IN[0]),mul(A3,DRUM_IN[1]),[.95,-.21,.235],'to')
shell('long','Long room',mul(A3,-DRUM_IN[0]),mul(A3,-DRUM_IN[1]),[.95,-.21,.235],'to')
shell('chart','Chart loft',mul(A1,DRUM_TOWER[0]),mul(A1,DRUM_TOWER[1]),[.927,-.372,.041],'to')
shell('lens','Lens room',mul(A1,-DRUM_TOWER[1]),mul(A1,-DRUM_TOWER[0]),[.927,-.372,.041],'from')
shell('helm','Helm',mul(A2,DRUM_OUT[0]),mul(A2,DRUM_OUT[1]),[-.19,-.21,-.96],'to')
shell('listen','Listening room',mul(A2,-DRUM_OUT[0]),mul(A2,-DRUM_OUT[1]),[-.19,-.21,-.96],'to')

# ---------------- terraced drums
LV={}; RUN={}; VIA={}
def terraces(sid,n,depth,w,acr,info,rows):
    sh=SH[sid]; tan=sh['sin']/sh['cos']; y0=sh['from'][1]; total=sh['len']*sh['cos']; d=total/n
    E=[0,5.1,10.2,15.3,20.4,total] if sid=='helm' else [d*i for i in range(n+1)]
    for k in range(n):
        lv=round(y0+tan*(E[k]+E[k+1])/2-depth,2); LV[sid,k]=lv; RUN[sid,k]=[round(E[k],2) if k else -3,round(E[k+1],2) if k<n-1 else 33]
        l,p,f,li,bl=rows[k]
        sp(f'{sid}{k+1}',label=f"{sh_label[sid]}: {l}",shell=sid,level=lv,run=RUN[sid,k],height=3,purpose=p,furniture=f,lights=li,**(info if k==info_at[sid] else {}))
    for k in range(n-1):
        a,b=LV[sid,k],LV[sid,k+1]; edge=E[k+1]; rn=math.ceil(abs(b-a)/.178)*.28
        x=acr*(1 if k%2 else -1)
        run=[edge-rn,edge] if b>a else [edge,edge+rn]
        sp(f'{sid}_st{k+1}',label=f"{sh_label[sid]}: steps {k+1}",kind='stair',shell=sid,run=run,across=x,width=w,level=a,top=b,figure=False)
        VIA[sid,k,1]=(run[0]-.35,x); VIA[sid,k+1,0]=(run[1]+.35,x)
        link(f'{sid}{k+1}',f'{sid}_st{k+1}'); link(f'{sid}_st{k+1}',f'{sid}{k+2}')
    for k in range(n):
        for (lab,size,u,x,*t) in rows[k][4]: blk(f'{sid}{k+1}',lab,size,(t or [0])[0],local=[u,x])
sh_label={'stores':'Stores','long':'Long room','helm':'Helm','listen':'Listening room'}
info_at={'stores':0,'long':1,'helm':4,'listen':3}
H("Stores: three long terraces climbing 10 degrees")
terraces('stores',3,1.79,1.3,-1.6,{'art':'concept/form-v7/drums-a.png'},[
 ('larder',"Jars, tins and sacks down both sides of a central aisle.",["shelves both sides","flour and coffee sacks","scales"],["three pendant bulbs"],[('Shelves',[.5,5,2],4,-2.3),('Shelves',[.5,3.4,2],3.2,2.3)]),
 ('coffee roastery',"The roaster, and the smell of it.",["small drum roaster","sack trolley","stool at the slot"],["roaster glow","one pendant"],[('Roaster',[1.3,1.2,1.7],15.5,1.9),('Sacks',[.9,2.4,.9],12,-2.1)]),
 ('spares',"Valves, belts and wire in labelled drawers, then the glass end with the Inner Loop passing it.",["drawer wall","workbench","bedroll by the glass"],["bench lamp"],[('Drawers',[.5,3.6,2],22.3,2.2),('Bench',[1.9,.7,.9],27.9,1)])])
H("Long room: the same drum, the other way down")
terraces('long',3,1.21,1.3,1.6,{'art':'concept/form-v7/drums-a.png'},[
 ('blackboards',"Twelve metres of slate, worked over for months.",["slate boards down one side","chalk rail","lectern"],["long board lights"],[('Blackboards',[.15,7,2.2],5,2.6),('Lectern',[.6,.6,1.1],5.5,-1.9)]),
 ('exercise',"Rings, rowing machine, a mat, the slot beside you.",["rowing machine","wall bars","mat and weights"],["two caged lamps"],[('Rowing machine',[.7,2.3,.5],17.4,-1.7),('Mat',[1.4,2.2,.1],14,1.7)]),
 ('bedroll corner',"The best place to sleep: glass end, loops going by.",["bedroll and quilts on a low platform","books in a crate","coffee flask"],["one reading lamp"],[('Platform',[2,2.2,.35],27.4,-1.1),('Crate',[.6,.5,.5],27.9,.9)])])
H("Helm: five steep terraces falling 23 degrees into the wind, to the glass")
terraces('helm',5,1.5,1.0,1.7,{'art':'concept/v1-helm.png'},[
 ('coats',"Oilskins and a coffee urn; arrive from the Middle car.",["coat rail","coffee urn","settle"],["one bulb"],[('Settle',[.5,1.8,.45],2.4,-2.6)]),
 ('weather desk',"Barographs and paper recorders.",["recorder bench","barographs"],["desk lamp"],[('Recorders',[.6,2.2,1.1],7.5,1.9)]),
 ('engineer',"Loop currents on forty dials.",["dial panel","stool"],["dial lamps"],[('Dials',[.6,2.2,1.5],13,-1.9)]),
 ('chart table',"The course, drawn by hand.",["chart table","parallel rules"],["lamp on an arm"],[('Chart table',[1.1,1.9,.95],18.4,1.5)]),
 ('pilot',"One chair at the glass, the whole storm coming at it.",["pilot's chair","wheel and levers","instruments below the sightline"],["red instrument lamps"],[('Console',[3,.5,.75],26.6,-.1),('Chair',[.8,.8,.5],25.5,-.6)])])
H("Listening room: the same five terraces, climbing away aft like an auditorium")
terraces('listen',5,1.7,1.0,-1.7,{'art':'concept/form-v7/drums-a.png'},[
 ('horns',"Two horn loudspeakers taller than you, facing up the room.",["two horn loudspeakers","coat hook"],["valve glow"],[('Two horns',[3,.7,1.9],1.1,-1.1)]),
 ('receivers',"One receiver per loop.",["three receiver racks","patch panel"],["dial lamps"],[('Receivers',[.6,2.6,1.9],9.2,2.1)]),
 ('tape',"Every strike for a year, on reels.",["tape machines","reel shelves"],["bench lamp"],[('Tape',[.6,2.6,1.4],14.7,-2.1)]),
 ('armchair',"The seat everything points at: whistlers after each strike.",["armchair","side table with coffee","headphones"],["one shaded lamp"],[('Armchair',[1,1,.45],19.4,1.2)]),
 ('aft glass',"The wake: loops closing behind the ship.",["bench","bedroll"],["none"],[('Bench',[1.8,.5,.45],26,0)])])

# ---------------- towers
def tower(sid,label,floors,art,art_k):
    sh=SH[sid]; slope=sh['cos']/sh['sin']
    L=lambda k:sh['from'][1]+1.1+3.1*k
    uc=lambda k:(L(k)-sh['from'][1])*slope
    for k,(l,p,f,li,bl) in enumerate(floors):
        side=None if k==0 else ('W' if (k-1)%2==0 else 'E')
        n=None if k==0 else [side,uc(k)-1.3,uc(k)+2.22,1.6]
        LV[sid,k]=round(L(k),2)
        sp(f'{sid}{k+1}',label=f'{label} {k+1}: {l}',shell=sid,level=L(k),run=[-9,uc(0)+.6] if sid=='lens' and k==0 else None,height=2.8 if k<7 else 3.6,notch=n,purpose=p,furniture=f,lights=li,art=art if k==art_k else None)
        for lab,size,u,x,*t in bl:
            if 0<k<7: u,x,size=.6,(-1 if k%2==0 else 1)*.75,[1.0,1.5,size[2]]
            blk(f'{sid}{k+1}',lab,size,(t or [0])[0],local=[uc(k)+u,x])
    for k in range(7):
        sg=-1 if k%2==0 else 1
        sp(f'{sid}_st{k+1}',label=f'{label}: flight {k+1}',kind='stair',shell=sid,run=[uc(k)-1.2,uc(k+1)+2.22],across=sg*2.15,width=.9,level=L(k),top=L(k+1),figure=False)
        link(f'{sid}{k+1}',f'{sid}_st{k+1}'); link(f'{sid}_st{k+1}',f'{sid}{k+2}')
    def steps():
        out=[]
        for k in range(8):
            via=[(-1.1,1)] if sid=='lens' and k==0 else []
            if k: a=-1 if (k-1)%2==0 else 1; via+=[(2.75,a*2.0),(2.75,a*.95)]+([(-1.75,a*.95)] if k<7 or sid=='lens' else [])
            if k<7:
                b=-1 if k%2==0 else 1
                pass
                via+=[(-1.75,b*1.9)]
            out.append({'space':f'{sid}{k+1}','via':[r2(shl.place(sh,uc(k)+u,x)) for u,x in via]})
            if k<7: out.append(f'{sid}_st{k+1}')
        return out
    return uc,steps
H("Chart loft: eight small floors up a leaning tower, each 1.5 m further over than the last")
uc_c,chart_steps=tower('chart','Chart loft',[
 ('coats and car',"Arrive from the Inner car; the tower leans away above.",["coat hooks","bench","dumb waiter"],["lantern"],[('Bench',[.5,1.6,.45],2,.0)]),
 ('paper store',"Linen-backed sheets in flat drawers.",["plan chests"],["pendant"],[('Plan chest',[1.2,1,.95],.3,0)]),
 ('inks',"Bottles, pens, a sink.",["ink shelves","sink"],["pendant"],[('Inks',[1.2,.6,.95],.3,0)]),
 ('drawing board',"The big sloping board, under the slot.",["drawing board","high stool"],["lamp on an arm"],[('Drawing board',[1.5,1,1.05],.3,0)]),
 ('engraving',"Plates cut by hand.",["engraving bench","press"],["bench lamp"],[('Press',[1.1,1.1,1.5],.3,0)]),
 ('reference',"Atlases of the optical range.",["low bookcases","reading chair"],["reading lamp"],[('Books',[1.3,.5,1.2],.3,0)]),
 ('finished maps',"The ghost range, sheet by sheet, hung to dry.",["hanging rails","coffee"],["picture lights"],[('Map rack',[1.3,.9,1.4],.3,0)]),
 ('crown',"Glass overhead: the Middle Loop going past, and the next car.",["window seat","bedroll"],["none"],[('Window seat',[1.6,.6,.45],3.3,.6)])],'concept/v1-helm.png' if False else 'concept/air-6-chartroom.png',3)
H("Lens room: the same tower hung below. Laid out from its lowest, outer end upward")
uc_l,lens_steps=tower('lens','Lens room',[
 ('the glass',"The lowest room on the ship: a glass floor-end, mountains under it, the downward instrument.",["survey camera on its gimbal","kneeling bench"],["red lamp"],[('Instrument',[1,.8,1.9],.1,-.85)]),
 ('eyepiece',"Look down the instrument without going to the glass.",["eyepiece and chair"],["red lamp"],[('Eyepiece',[.9,.9,1.3],.3,0)]),
 ('plates',"Glass negatives, dated.",["plate racks"],["red lamp"],[('Plate rack',[1.2,.6,1.8],.3,0)]),
 ('darkroom',"Trays and a line of wet prints.",["trays","enlarger"],["safelight"],[('Trays',[1.3,.7,.9],.3,0)]),
 ('light table',"Overlay field on optical.",["light table"],["the table"],[('Light table',[1.3,.9,.9],.3,0)]),
 ('clocks',"Three chronometers; everything is timed.",["chronometers","log"],["desk lamp"],[('Clock desk',[1.2,.6,.95],.3,0)]),
 ('blackboard',"Corrections, in chalk.",["blackboard","coffee"],["board light"],[('Blackboard',[1.4,.2,2],.5,0)]),
 ('hatch room',"Warm and dry again; the Inner car.",["bench","blankets"],["lantern"],[('Bench',[1.6,.5,.45],3.3,.6)])],'concept/v1-lens-room.png',0)

# ---------------- stairs Deck to the 10 degree drums
H("Short stairs from the Deck: in toward the Sun, turn, then out over (Stores) or under (Long room) the Deck")
def box(id,label,kind,b,r0,r1,lat,w,h,**k):
    sp(id,label=label,kind=kind,centre=at(b,(r0+r1)/2,lat),heading=b,size=[w,abs(r1-r0),h],walls='glass',figure=False,**k)
def deckstair(pre,deckroom,b,y1,y2,r_in,r_flat,r_end,room):
    up=y1>0
    box(pre+'_a','Stair to '+room,'stair',b,r_in,35.25,-.95,1.5,2.4,level=min(0,y1),top=max(0,y1),rise='S' if up else 'N')
    box(pre+'_turn','Turn','deck',b,r_in-1.7,r_in-.1,0,3.5,2.4,level=y1)
    run=math.ceil(abs(y2-y1)/.178)*.28
    s0=r_end-run if up else r_in+.0
    if up:
        box(pre+'_b','Bridge over the Deck','corridor',b,r_in,s0-.1,.95,1.5,2.4,level=y1)
        box(pre+'_c','Stair to '+room,'stair',b,s0,r_end,.95,1.5,2.4,level=y1,top=y2,rise='N'); seq=[pre+x for x in('_a','_turn','_b','_c')]
    else:
        box(pre+'_b','Stair to '+room,'stair',b,s0,s0+run,.95,1.5,2.4,level=y2,top=y1,rise='S')
        box(pre+'_c','Bridge under the Deck','corridor',b,s0+run+.1,r_end,.95,1.5,2.4,level=y2); seq=[pre+x for x in('_a','_turn','_b','_c')]
    link(deckroom,seq[0],width=1.2)
    for a,c in zip(seq,seq[1:]): link(a,c)
    return seq
up=deckstair('up','north',14.04,3.3,LV['stores',0],29.9,0,39.95,'the Stores')
dn=deckstair('down','coffee',194.04,-4.4,LV['long',0],27.9,0,39.99,'the Long room')
link(up[-1],'stores1',width=1.2); link(dn[-1],'long1',width=1.2)

# ---------------- stations
H("THE TWO GONDOLAS: one level car per loop, inside the ribbon, drawn at all four of its stops. Landings face along the loop's axis")
unit=lambda a:[x/math.sqrt(sum(y*y for y in a)) for x in a]
dot=lambda a,b:sum(x*y for x,y in zip(a,b))
CAB={}; SEQ={}; DIRS={}; W=1.3
class Stop:
    """A station on loop `ring`, `deg` round from the drum's axis `a` toward `toward`. Plan frame at the car: L = metres out
    through the door (along the loop's axis), T = metres to the right of that (along the loop)."""
    def __init__(s,ring,a,toward,deg):
        R,n=(R_IN,A2) if ring=='inner' else (R_MID,A3); s.rc=R-.6-CLEAR; n=unit(n)
        a=unit([x-dot(a,n)*y for x,y in zip(a,n)]); w=[x-dot(toward,n)*y for x,y in zip(toward,n)]; w=unit([x-dot(w,a)*y for x,y in zip(w,a)])
        k=math.radians(deg); s.dir=[x*math.cos(k)+y*math.sin(k) for x,y in zip(a,w)]
        c=[x*s.rc for x in s.dir]; s.c=(c[0],c[2]); s.y=c[1]-CAR_Y
        f=math.hypot(n[0],n[2]); s.o=(DOOR_SIDE*n[0]/f,DOOR_SIDE*n[2]/f); s.t=(-s.o[1],s.o[0]); s.b=shp.bearing_of(*s.o)
        s.l0=CAB_FACE+2.7*abs(n[1]/f)+.2; s.l1=s.l0+LAND_D      # the landing, from and to
    def P(s,L,T): return [s.c[i]+s.o[i]*L+s.t[i]*T for i in(0,1)]
    def LT(s,p): d=(p[0]-s.c[0],p[1]-s.c[1]); return dot(d,s.o),dot(d,s.t)
def solve(f,lo=0,hi=14):
    """First zero of f between lo and hi."""
    q=[lo+(hi-lo)*k/1400 for k in range(1401)]
    for a,b in zip(q,q[1:]):
        if f(a)*f(b)<=0:
            for _ in range(40):
                m=(a+b)/2
                if f(a)*f(m)<=0: b=m
                else: a=m
            return a
    raise SystemExit(f'no station angle: {f(lo):.2f} .. {f(hi):.2f}')
def pas(id,label,p,q,lv,top=None,w=W,**k):
    """A glazed passage from p to q (plan points, middle of each end), or a stair when `top` is given: lv at p, top at q."""
    d=math.dist(p,q); up=top is None or top>lv
    sp(id,label=label,kind='corridor' if top is None else 'stair',centre=[(a+b)/2 for a,b in zip(p,q)],heading=shp.bearing_of(q[0]-p[0],q[1]-p[1]),size=[w,d,2.4],
       level=lv if up else top,walls='glass',figure=False,**({} if top is None else dict(top=top if up else lv,rise='N' if up else 'S')),**k)
def boards(name,lab,S,lv,rest):
    """Car, gangway and landing, as built."""
    c=lambda L:S.P(L,0); CAB[name]=S.c; DIRS[name]=S.dir
    sp(name+'_car',label=f'{lab}: car',kind='corridor',centre=S.c,heading=S.b,size=[2.5,2*CAB_FACE,2.5],level=lv,walls='glass',figure=False,**({'purpose':"Bench, lamp, coffee hook; stays level while it rides round inside the loop.",'lights':["one lamp"]} if name in('in1','mid1') else {}))
    pas(name+'_gang',f'{lab}: gangway',c(CAB_FACE+.05),c(S.l0-.05),lv,w=1.14)
    sp(name+'_land',label=f'{lab}: landing',kind='corridor',centre=c((S.l0+S.l1)/2),heading=S.b,size=[2*LAND_HW,LAND_D,2.4],level=lv,walls='glass',figure=False)
    SEQ[name]=[name+x for x in ('_car','_gang','_land')]+rest
    link(name+'_car',name+'_gang',width=1.1); link(name+'_gang',name+'_land',width=1.1)
def level_stop(name,lab,ring,sid,k,side,u,a,far):
    """Stores, Long room, Helm, Listening room: the stop is moved a degree or two round the loop until the cabin floor meets
    the terrace, then a level passage runs along the loop between the landing and a door in the drum's side."""
    sh=SH[sid]; lv=LV[sid,k]; sg=1 if side=='E' else -1
    S=Stop(ring,a,A1,solve(lambda d:Stop(ring,a,A1,d).y-lv,-4,4))
    L,T=S.LT(shl.place(sh,u,sg*shl.half_width(sh,lv,u))); e=1 if T>0 else -1; i=name+'_pass'
    Lc=max(L+.2,S.l1+.08 if far else 0)+W/2
    pas(i,f'{lab}: passage'+(' past the loop' if ring=='middle' else ''),S.P(Lc,-e*.75 if far else e*(LAND_HW+.12)),S.P(Lc,T+e*.75),lv)
    boards(name,lab,S,lv,[i]); link(name+'_land',i,width=.9); link(i,f'{sid}{k+1}',width=1.1)
def tower_stop(name,lab,ring,sid,k,side,u,x,a,toward,least):
    """Chart loft, Lens room: the car stops well above or below the drum's end, so the stop is moved round the loop by just
    enough for one straight covered stair (at least `least` metres out from the car) between the landing and the drum."""
    sh=SH[sid]; lv=LV[sid,k]; h=shp.bearing_vec(sh['heading'])
    if side=='S': D=shl.place(sh,shl.floor(sh,lv)['run'][0],x); v=(-h[0],-h[1])
    else: D=shl.place(sh,u,shl.half_width(sh,lv,u)); v=(-h[1],h[0])
    D=[D[i]+v[i]*.2 for i in(0,1)]
    def plan(deg):
        S=Stop(ring,a,toward,deg); L,T=S.LT(D); vo,vt=dot(v,S.o),dot(v,S.t); run=math.ceil(abs(lv-S.y)/.178)*.28
        e=-1 if S.LT(SH_MID(sid,lv))[1]>0 else 1          # which way from the drum back to the landing
        if abs(vo)>.7:                                    # the door faces out: lobby outwards, stair against its side
            Ls=max(least,L+.8,S.l1+.12)+W/2; m=(Ls-L)/vo; tan=abs(vt/vo)
            end=m+W/2/abs(vo)+W/2*tan; Tq=T+vt*m+e*((W/2+.06)/abs(vo)+W/2*tan)
        else:                                             # the door faces along the loop: stair straight on from a short lobby
            end=max(1,(least+W/2-L)/vo); Ls=L+vo*end; Tq=T+vt*end+e*(.12+W/2*abs(vo)/abs(vt))
        return S,Ls,Tq,end,e,run
    def miss(deg):
        S,Ls,Tq,end,e,run=plan(deg); return Tq*e+abs(lv-S.y)/.178*.28+.14+.8
    deg=solve(miss); S,Ls,Tq,end,e,run=plan(deg); foot=-e*.8; run=abs(Tq-foot)
    pas(name+'_turn',f'{lab}: foot of the stair' if lv>S.y else f'{lab}: head of the stair',S.P(S.l1+.12,0),S.P(Ls+W/2,0),round(S.y,2),w=1.4)
    pas(name+'_stair',f'{lab}: stair past the loop' if ring=='inner' else f'{lab}: stair',S.P(Ls,foot),S.P(Ls,Tq),round(S.y,2),top=lv)
    pas(name+'_pass',f'{lab}: lobby',[D[i]+v[i]*end for i in(0,1)],D,lv)
    boards(name,lab,S,round(S.y,2),[name+x for x in('_turn','_stair','_pass')])
    link(name+'_land',name+'_turn',width=1.1); link(name+'_turn',name+'_stair'); link(name+'_stair',name+'_pass'); link(name+'_pass',f'{sid}{k+1}',width=1.1)
def SH_MID(sid,lv): sh=SH[sid]; return shl.place(sh,(lv-sh['from'][1])*sh['cos']/sh['sin'],0)
neg=lambda a:[-x for x in a]
level_stop('in1','Inner car at Stores','inner','stores',2,'W',27.2,A3,False); level_stop('in4','Inner car at Long room','inner','long',2,'E',27.2,neg(A3),True)
level_stop('mid2','Middle car at Listening room','middle','listen',0,'W',3.2,neg(A2),True); level_stop('mid3','Middle car at Helm','middle','helm',0,'E',3.2,A2,True)
tower_stop('in2','Inner car at Chart loft','inner','chart',0,'S',0,1.65,A1,A3,4.6)
tower_stop('in3','Inner car at Lens room','inner','lens',7,'E',uc_l(7)+.6,0,neg(A1),neg(A3),5.0)
tower_stop('mid1','Middle car at Chart loft','middle','chart',7,'E',uc_c(7)+.6,0,A1,A2,4.3)
tower_stop('mid4','Middle car at Lens room','middle','lens',0,'E',uc_l(0)-.55,0,neg(A1),neg(A2),3.8)
def car(a,b,l,**k):
    th=math.degrees(math.acos(dot(DIRS[a],DIRS[b]))) if not k else sum(math.degrees(math.acos(dot(DIRS[x],DIRS['mid1']))) for x in(a,b))
    arc=math.radians(th)*((R_IN if a[:2]=='in' else R_MID)-.6-CLEAR); t=round(QUARTER_OLD*arc/ARC_OLD+DOORS); RIDE[a,b]=(th,arc,t)
    T('link',kind='car',between=[a+'_car',b+'_car'],spots=[r2(CAB[a]),r2(CAB[b])],time=t,label=l,around=[0,-CAR_Y,0],**k)
RIDE={}
car('in1','in2','Inner car, a quarter turn'); car('in3','in4','Inner car, a quarter turn')
car('mid1','mid2','Middle car, a quarter turn'); car('mid2','mid3','Middle car, half a turn over the top',over=r2([x*(R_MID-.6-CLEAR)-(CAR_Y if i==1 else 0) for i,x in enumerate(DIRS['mid1'])])); car('mid3','mid4','Middle car, a quarter turn')

# ---------------- loops
H("THE THREE LOOPS: seen, not walked. None is cut by a room: only the Halo parts, where it joins the collar that turns on the drum")
pm=lambda a,r:[mul(a,r),mul(a,-r)]
T('structure',id='inner',label='Inner Loop',shape='ring',centre=[0,0,0],radius=R_IN,normal=A2,section=S_IN)
T('structure',id='middle',label='Middle Loop',shape='ring',centre=[0,0,0],radius=R_MID,normal=A3,section=S_MID)
T('structure',id='halo',label='The Halo',shape='ring',centre=[0,0,0],radius=R_HALO,normal=A1,section=S_HALO,gaps=pm(A2,R_HALO),gap=2*COLLAR)
for i,l,g in(('collar_helm','Halo collar at the Helm',1),('collar_listen','Halo collar at the Listening room',-1)):
    T('structure',id=i,label=l,shape='ring',centre=mul(A2,g*R_HALO),radius=COLLAR,normal=A2,section=[1,6])

H("drawings, moments and cameras")
for n,b,l in [('A',14.04,'Long room, Sun and Stores (axis 3)'),('B',99.7,'Listening room, Sun and Helm (axis 2)'),('C',125.6,'Chart loft, Sun and Lens room (axis 1)')]:
    T('section',name=n,label=l,**{'from':at(b,-152),'to':at(b,152)})
def view(name,label,sid,k,u,x,lu,lx,ly=None,eye=1.62):
    sh=SH[sid]; lv=LV[sid,k] if (sid,k) in LV else k
    p=shl.place(sh,u,x); q=shl.place(sh,lu,lx); T('view',name=name,label=label,at=[p[0],lv+eye,p[1]],look=[q[0],ly if ly is not None else lv+1.3,q[1]])
view('sun_arrival','Sun: arriving on the gallery','sun',0,5,-8,-6,2,-3)
view('sun_hall','Sun: the hall from the operator\'s desk','sun',-4,-9.8,0,6,0,1)
T('view',name='gangway',label='Gangway: the Sun ahead',at=[*at(150,33)][:1]+[1.62]+at(150,33)[1:],look=[0,1,0])
T('view',name='deck_library',label='Deck: library',at=[at(160,38.6)[0],1.62,at(160,38.6)[1]],look=[at(118,37.6)[0],1.3,at(118,37.6)[1]])
T('view',name='deck_kitchen',label='Deck: kitchen',at=[at(243,38.6)[0],1.62,at(243,38.6)[1]],look=[at(268,37.6)[0],1.2,at(268,37.6)[1]])
view('stores','Stores: up the three terraces','stores',0,1.2,.2,18,0,LV['stores',1]+1.3)
view('long','Long room: down the terraces to the glass','long',0,1.5,-.5,26,0,LV['long',2]+1)
view('helm_top','Helm: down five terraces into the wind','helm',0,3.9,-.3,25,0,LV['helm',4]+1.4)
view('helm_glass','Helm: the pilot\'s chair','helm',4,23.3,-1.4,30,1,LV['helm',4]-.5)
view('listening','Listening room: up from the horns','listen',0,2.1,-1.2,22,0,LV['listen',3]+1.5)
view('chart4','Chart loft: the drawing board','chart',3,uc_c(3)-2.6,.6,uc_c(3)+3,-1)
view('chart_top','Chart loft: crown, looking out','chart',7,uc_c(7)-2,0,uc_c(7)+12,2,LV['chart',7]-3)
view('lens_glass','Lens room: over the glass','lens',0,uc_l(0)+.25,.4,uc_l(0)+1.9,0,LV['lens',0]-2.5)
_s=SH['helm']; 
for n,l,sid,k,u,sg in [('slot_stores','Stores: out of the slot','stores',1,16.5,1)]:
    sh=SH[sid]; hw=shl.half_width(sh,LV[sid,k],u); p=shl.place(sh,u,-sg*hw*.3); d=[a for a in sh['e1']]
    T('view',name=n,label=l,at=[p[0],LV[sid,k]+1.62,p[1]],look=[p[0]+d[0]*20,LV[sid,k]+1.62+d[1]*14,p[1]+d[2]*20])
T('view',name='slot_helm',label='Helm: along the slot, the Halo outside',at=[97.44+19*A2[0],-41.88+19*A2[1],14.5+19*A2[2]],look=[83.3+19*A2[0],-38.35+19*A2[1],.36+19*A2[2]])
for n,l,a,b in [('ride_inner','Inner car, half way: the ship from the loop','in1','in2'),('ride_middle','Middle car, half way: the ship from the loop','mid1','mid2')]:
    m=[x*((R_IN if a=='in1' else R_MID)-.6-CLEAR) for x in unit([(x+y)/2 for x,y in zip(DIRS[a],DIRS[b])])]; T('view',name=n,label=l,at=[m[0],m[1]-CAR_Y+1.62,m[2]],look=[0,0,0])
T('view',name='outside',label='From outside, off the wind',at=[215,80,170],look=[0,0,0])
T('view',name='outside_near',label='From outside, near the Deck',at=[62,26,52],look=[0,0,0])
beats=[('sungal',"Out of the machine: gallery, glass, the Deck's ring of light"),('library',"First room of home, with the Sun behind the books"),('north',"Dark gallery: first full view of the loops"),('stores3',"Glass end: the Inner Loop passes"),('in2_car',"First ride, hanging over the whole ship"),('chart8',"Top of the climb"),('listen4',"Sit. Strike, then the whistlers"),('mid3_car',"Half a turn over the top: the longest look at the ship"),('helm5',"The storm head on"),('lens1',"Lowest point: mountains through the floor"),('long1',"Chalk and warmth again"),('kitchen',"Coffee. The round is done")]
for s,t in beats: T('beat',space=s,text=t)

# ---------------- route
def chain(sid,ks,stop=None):
    out=[]
    for i,k in enumerate(ks):
        up=ks[0]<ks[-1]; ends=[VIA.get((sid,k-1,e)) for e in ((0,1) if up else (1,0))]
        st={'space':f'{sid}{k}','via':[r2(shl.place(SH[sid],*e)) for e in ends if e]}
        if i==len(ks)-1 and stop: st['stop']=stop
        out.append(st)
        if i<len(ks)-1: out.append(f'{sid}_st{min(k,ks[i+1])}')
    return out
def deadend(sid,n,u,x):
    return chain(sid,list(range(1,n+1)),r2(shl.place(SH[sid],u,x)))+chain(sid,list(range(n,0,-1)))[1:]
gv=lambda s:[r2(shl.place(SH['sun'],u,x)) for u,x in ((3.2,0),(5.2,s*2.5),(5.2,s*7))]
hs=r2(shl.place(SH['sun'],-5.7,-1.9))
on=lambda n:SEQ[n]; off=lambda n:SEQ[n][::-1]      # off: from the room to the car
R=[{'space':'hall','via':[hs,r2(shl.place(SH['sun'],-4.6,0))]} ,'sunstair',{'space':'sungal','via':gv(-1)},'gang_a','library','desk','north',*up,*chain('stores',[1,2,3]),*off('in1'),*on('in2'),*chart_steps(),*off('mid1'),*on('mid2'),
 *deadend('listen',5,24.6,0),*off('mid2'),*on('mid3'),*deadend('helm',5,25.5,.7),*off('mid3'),*on('mid4'),*lens_steps(),*off('in3'),*on('in4'),*chain('long',[3,2,1]),*dn[::-1],'coffee','kitchen','gang_b',{'space':'sungal','via':gv(1)[::-1]},'sunstair',{'space':'hall','via':[r2(shl.place(SH['sun'],-4.6,0))],'stop':hs}]
def rv(x): return v(x) if isinstance(x,str) else '{ '+', '.join(f'{a} = {v(b)}' for a,b in x.items())+' }'
head=f'''# The Armillary, block-out. Metres, origin at the Sun's centre: x east = into the wind, z south, y up.
# Bearings are degrees clockwise from north. Form: brief.md and form-v8.html. Keys: docs/DESIGN_FILE.md.
#   axis 1 = (0.351, 0.902, 0.251)   Chart loft (+), Lens room (-)       64 degrees from level
#   axis 2 = (0.906, -0.395, 0.155)  Helm (+), Listening room (-)        23 degrees
#   axis 3 = (0.239, 0.173, -0.956)  Stores (+), Long room (-)           10 degrees
# Inside a drum, `run` is metres along its plan heading from its `from` end, `across` metres right of its middle.
title = "Armillary"
walk_speed = 2.4

route = [
'''
line='  '
for x in R:
    s=rv(x)+', '
    if len(line)+len(s)>118: head+=line.rstrip()+'\n'; line='  '
    line+=s
head+=line.rstrip()+'\n]\n'
open('/home/crw/Programming/Wander/places/armillary/design.toml','w').write(head+'\n'.join(O)+'\n')
if '-v' in sys.argv:
    for s,n in (('stores',3),('long',3),('helm',5),('listen',5)): print(s,[[round(x,1) for x in shl.floor(SH[s],LV[s,k],RUN[s,k])['run']]+[LV[s,k]] for k in range(n)])
    for n in sorted(DIRS): print(n,'station_dir',[round(x,4) for x in DIRS[n]],'floor',round(DIRS[n][1]*((R_IN if n[:2]=='in' else R_MID)-.6-CLEAR)-CAR_Y,2),SEQ[n][2:])
    for k,(th,arc,t) in RIDE.items(): print(*k,f'{th:.1f} deg {arc:.0f} m {t} s')
