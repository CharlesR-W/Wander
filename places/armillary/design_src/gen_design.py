import sys, math
sys.path.insert(0,'/home/crw/Programming/Wander/tools')
from wander import design_shells as shl, design_shapes as shp
A1,A2,A3=(0.351,0.902,0.251),(0.906,-0.395,0.155),(0.239,0.173,-0.956)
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
shell('stores','Stores',mul(A3,40.5),mul(A3,70.5),[.95,-.21,.235],'to')
shell('long','Long room',mul(A3,-40.5),mul(A3,-70.5),[.95,-.21,.235],'to')
shell('chart','Chart loft',mul(A1,69),mul(A1,99),[.927,-.372,.041],'to')
shell('lens','Lens room',mul(A1,-99),mul(A1,-69),[.927,-.372,.041],'from')
shell('helm','Helm',mul(A2,98),mul(A2,128),[-.19,-.21,-.96],'to')
shell('listen','Listening room',mul(A2,-98),mul(A2,-128),[-.19,-.21,-.96],'to')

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
terraces('stores',3,1.7,1.3,-1.6,{'art':'concept/form-v7/drums-a.png'},[
 ('larder',"Jars, tins and sacks down both sides of a central aisle.",["shelves both sides","flour and coffee sacks","scales"],["three pendant bulbs"],[('Shelves',[.5,5,2],4,-2.3),('Shelves',[.5,3.4,2],3.2,2.3)]),
 ('coffee roastery',"The roaster, and the smell of it.",["small drum roaster","sack trolley","stool at the slot"],["roaster glow","one pendant"],[('Roaster',[1.3,1.2,1.7],15.5,1.9),('Sacks',[.9,2.4,.9],12,-2.1)]),
 ('spares',"Valves, belts and wire in labelled drawers, then the glass end with the Inner Loop passing it.",["drawer wall","workbench","bedroll by the glass"],["bench lamp"],[('Drawers',[.5,3.6,2],22.3,2.2),('Bench',[1.9,.7,.9],27.9,1)])])
H("Long room: the same drum, the other way down")
terraces('long',3,1.3,1.3,1.6,{'art':'concept/form-v7/drums-a.png'},[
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
dn=deckstair('down','coffee',194.04,-4.4,LV['long',0],27.9,0,39.5,'the Long room')
link(up[-1],'stores1',width=1.2); link(dn[-1],'long1',width=1.2)

# ---------------- stations
H("THE TWO GONDOLAS: one level car per loop, drawn at all four of its stops")
CAB={}
def station(name,sid,k,side,u,lab):
    sh=SH[sid]; lv=LV[sid,k]; hd=sh['heading']
    if side in 'EW': sg=1 if side=='E' else -1; p=shl.place(sh,u,sg*(shl.half_width(sh,lv,u)+.35)); b=hd+90*sg
    else: p=shl.place(sh,u-.35,0); b=hd+180
    f=shp.bearing_vec(b); c=lambda r:[p[0]+f[0]*r,p[1]+f[1]*r]
    sp(name+'_land',label=f'{lab}: landing',kind='corridor',centre=c(.8),heading=b%360,size=[1.7,1.6,2.3],level=lv,walls='glass',figure=False)
    sp(name+'_car',label=f'{lab}: car',kind='corridor',centre=c(1.7+1.5),heading=b%360,size=[3,3,2.4],level=lv,walls='glass',figure=False,**({'purpose':"Bench, lamp, coffee hook; stays level while the loop turns under it.",'lights':["one lamp"]} if name in('in1','mid1') else {}))
    link(f'{sid}{k+1}',name+'_land',width=1.1); link(name+'_land',name+'_car',width=1.1); CAB[name]=c(3.2)
def S0(sid,k): 
    sh=SH[sid]; return shl.floor(sh,LV[sid,k])['run'][0]
station('in1','stores',2,'W',24.4,'Inner car at Stores'); station('in2','chart',0,'S',S0('chart',0),'Inner car at Chart loft')
station('in3','lens',7,'S',S0('lens',7),'Inner car at Lens room'); station('in4','long',2,'E',24.4,'Inner car at Long room')
station('mid1','chart',7,'E',uc_c(7)+.6,'Middle car at Chart loft'); station('mid2','listen',0,'W',3.6,'Middle car at Listening room')
station('mid3','helm',0,'E',3.6,'Middle car at Helm'); station('mid4','lens',0,'E',uc_l(0)-.55,'Middle car at Lens room')
def car(a,b,t,l,**k): T('link',kind='car',between=[a+'_car',b+'_car'],spots=[r2(CAB[a]),r2(CAB[b])],time=t,label=l,around=[0,0,0],**k)
car('in1','in2',28,'Inner car, a quarter turn'); car('in3','in4',28,'Inner car, a quarter turn')
car('mid1','mid2',38,'Middle car, a quarter turn'); car('mid2','mid3',77,'Middle car, half a turn over the top',over=r2([CAB['mid1'][0],LV['chart',7],CAB['mid1'][1]])); car('mid3','mid4',38,'Middle car, a quarter turn')

# ---------------- loops
H("THE THREE LOOPS: seen, not walked. Each parts round the drums it meets (gaps, 10 m)")
pm=lambda a,r:[mul(a,r),mul(a,-r)]
T('structure',id='inner',label='Inner Loop',shape='ring',centre=[0,0,0],radius=70,normal=A2,section=[1.2,4.5],gaps=pm(A1,70)+pm(A3,70),gap=10)
T('structure',id='middle',label='Middle Loop',shape='ring',centre=[0,0,0],radius=98,normal=A3,section=[1.2,5],gaps=pm(A1,98)+pm(A2,98),gap=10)
T('structure',id='halo',label='The Halo',shape='ring',centre=[0,0,0],radius=128,normal=A1,section=[6,1.2],gaps=pm(A2,128),gap=10)

H("drawings, moments and cameras")
for n,b,l in [('A',14.04,'Long room, Sun and Stores (axis 3)'),('B',99.7,'Listening room, Sun and Helm (axis 2)'),('C',125.6,'Chart loft, Sun and Lens room (axis 1)')]:
    T('section',name=n,label=l,**{'from':at(b,-134),'to':at(b,134)})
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
T('view',name='slot_helm',label='Helm: along the slot, the Halo outside',at=[97.44,-41.88,14.5],look=[83.3,-38.35,.36])
def mid(a,b,la,lb,f=.5):
    p,q=[CAB[a][0],la,CAB[a][1]],[CAB[b][0],lb,CAB[b][1]]; w=[x*(1-f)+y*f for x,y in zip(p,q)]; k=(math.hypot(*p)*(1-f)+math.hypot(*q)*f)/math.hypot(*w); return [x*k for x in w]
for n,l,a,b,la,lb in [('ride_inner','Inner car, half way: the ship from the loop','in1','in2',LV['stores',2],LV['chart',0]),('ride_middle','Middle car, half way: the ship from the loop','mid1','mid2',LV['chart',7],LV['listen',0])]:
    m=mid(a,b,la,lb); T('view',name=n,label=l,at=[m[0],m[1]+1.62,m[2]],look=[0,0,0])
T('view',name='outside',label='From outside, off the wind',at=[190,70,150],look=[0,0,0])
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
R=[{'space':'hall','via':[hs,r2(shl.place(SH['sun'],-4.6,0))]} ,'sunstair',{'space':'sungal','via':gv(-1)},'gang_a','library','desk','north',*up,*chain('stores',[1,2,3]),'in1_land','in1_car','in2_car','in2_land',*chart_steps(),'mid1_land','mid1_car','mid2_car','mid2_land',
 *deadend('listen',5,24.6,0),'mid2_land','mid2_car','mid3_car','mid3_land',*deadend('helm',5,25.5,.7),'mid3_land','mid3_car','mid4_car','mid4_land',*lens_steps(),'in3_land','in3_car','in4_car','in4_land',*chain('long',[3,2,1]),*dn[::-1],'coffee','kitchen','gang_b',{'space':'sungal','via':gv(1)[::-1]},'sunstair',{'space':'hall','via':[r2(shl.place(SH['sun'],-4.6,0))],'stop':hs}]
def rv(x): return v(x) if isinstance(x,str) else '{ '+', '.join(f'{a} = {v(b)}' for a,b in x.items())+' }'
head=f'''# The Armillary, block-out. Metres, origin at the Sun's centre: x east = into the wind, z south, y up.
# Bearings are degrees clockwise from north. Form: brief.md and form-v7.html. Keys: docs/DESIGN_FILE.md.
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
