# What makes each car itself: paint, glass, lamps, grille, wheels.
from detail import *
hx=lambda P:P
def rail(car,f0,f1,x,h=.045):
    p=[];n=24
    for t in np.linspace(0,1,n):
        f=f0+(f1-f0)*t;q,_=car.at('top',x,f);e=min(t,1-t)*n;p.append(q+Vector((0,0,h*min(1,(e/3)**.7)-(.004 if e==0 else 0))))
    return p
def spoiler(car,f,x,back,drop,mat,t=.022,ledw=.17):
    V=[];n=19;S=car.shell
    for i in range(n):
        u=-1+2*i/(n-1);xx=u*x;q,_=car.at('top',xx,f);k=1-.18*abs(u)**3
        a=Vector((xx,q.y-.10,car.at('top',xx,f+.10)[0].z+.001));b=Vector((xx,q.y,q.z+.010));c=Vector((xx,q.y+back*k,q.z-drop));e=Vector((xx,q.y+back*k-.006,q.z-drop-t));g=Vector((xx,q.y+.02,q.z-.05));V+=[a,b,c,e,g]
    F=[[i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1] for i in range(n-1) for j in range(4)];F+=[[0,1,2,3,4],[(n-1)*5+j for j in(4,3,2,1,0)]];S.add(*outward((V,F)),mat,32)
    q,_=car.at('top',0,f);S.add(*place(rbox(ledw*2,.006,.011,.003,1),(0,q.y+back-.001,q.z-drop-t*.5)),'LED_Red')
def badge(car,view,z,r):
    p,n=car.at(view,0,z);y=-1 if view=='front' else 1;R=n.to_track_quat('Y' if y>0 else '-Y','Z').to_matrix();S=car.shell
    S.add(*place(lathe([(r,-.004*y),(r,.007*y),(r*.9,.010*y),(r*.8,.007*y)],32,'y'),p,R),'Chrome',30);S.add(*outward(place(lathe([(0,.007*y),(r*.82,.007*y)],32,'y'),p,R)),'Piano')
    S.add(*place(rbox(r*.22,.006,r*.9,.002,1),p+n*.010+Vector((0,0,0)),R),'Beacon_Y')
# ---- wheels: x is outward ----
def barrel(o,R,w,face=.5,mat='Alloy',dark='Alloy_Dark'):
    h=w/2;o.add(*lathe([(R+.004,h-.006),(R-.003,h-.001),(R-.011,h-.004),(R-.016,h-.018),(R-.021,h*.2),(R-.026,-h*.6),(R-.012,-h+.004),(R+.004,-h+.002)],56),dark,40)
    o.add(*lathe([(R+.0055,h-.008),(R+.002,h+.002),(R-.007,h+.001),(R-.012,h-.008)],56),mat,60)
def spoke(o,R,x,ang,w0,w1,r0,twist=0,t=.022,mat='Alloy',side='Alloy_Dark',dish=.022,crown=.004,r1=None):
    "one spoke from hub radius r0 to the rim"
    n=9;V=[];r1=r1 or R-.012
    for i in range(n):
        q=i/(n-1);r=r0+(r1-r0)*q;w=w0+(w1-w0)*q;a=ang+twist*q;c=Vector((0,math.cos(a),math.sin(a)));p=Vector((0,-math.sin(a),math.cos(a)));xf=x-dish*(1-q)**1.6
        for u,dx in((-1,-t),(-1,-.003),(-.72,0),(0,crown),(.72,0),(1,-.003),(1,-t)):V.append(c*r+p*(u*w)+Vector((xf+dx,0,0)))
    F=[];M=[]
    for i in range(n-1):
        for k in range(6):F.append([i*7+k,(i+1)*7+k,(i+1)*7+k+1,i*7+k+1]);M.append(mat if 1<=k<=4 else side)
    a=(V[1]-V[0]).cross(V[7]-V[0]);g=o;fl=Vector((1,0,0)).dot((V[7+2]-V[2]).cross(V[3]-V[2]))
    if fl<0:F=[f[::-1] for f in F]
    # face must look outward (+x)
    f=F[2];nn=(V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]])
    if nn.x<0:F=[f[::-1] for f in F]
    g.add(V,F,M,30)
def hub(o,x,r,nuts=5,mat='Alloy',cap='Cap',nr=None):
    o.add(*outward(lathe([(r*1.02,x-.034),(r,x-.012),(r*.93,x-.004),(r*.55,x-.002),(r*.50,x-.010),(0,x-.010)],32)),mat,35);o.add(*outward(lathe([(r*.44,x-.010),(r*.44,x+.001),(r*.36,x+.005),(0,x+.006)],28)),cap,35)
    o.add(*place(rbox(.002,r*.10,r*.42,.0008,1),(x+.0065,0,0)),'Beacon_Y')
    for i in range(nuts):
        a=2*math.pi*(i+.5)/nuts;q=nr or r*.73;o.add(*place(outward(lathe([(.0085,x-.012),(.0085,x+.001),(.006,x+.004),(0,x+.004)],6)),(0,q*math.cos(a),q*math.sin(a))),'Bolt',20)
def wheel_suv(o,R,w,W):
    x=w/2-.012;barrel(o,R,w)
    for i in range(5):
        a=2*math.pi*i/5+math.pi/2
        for g in(-1,1):spoke(o,R,x,a+g*.10,.017,.021,.052,twist=g*.135,t=.030,dish=.018)
        for g in(-1,1):spoke(o,R,x-.012,a+math.pi/5+g*.02,.010,.011,.052,twist=g*.05,t=.02,mat='Alloy_Dark',dish=.010)
    hub(o,x-.014,.066)
def wheel_small(o,R,w,W):
    x=w/2-.010;barrel(o,R,w)
    for i in range(8):
        a=2*math.pi*i/8+math.pi/2;spoke(o,R,x,a,.022,.030,.045,twist=.16,t=.024,dish=.014)
    hub(o,x-.012,.056,4)
def wheel_luxury(o,R,w,W):
    x=w/2-.010;barrel(o,R,w)
    for i in range(10):
        a=2*math.pi*i/10+math.pi/2
        for g in(-1,1):spoke(o,R,x,a+g*.045,.0062,.0082,.055,twist=g*.085,t=.026,dish=.030,crown=.002)
    o.add(*lathe([(R-.010,x-.010),(R-.016,x+.001),(R-.024,x-.004)],56),'Alloy',40);hub(o,x-.024,.066)

# ============ SUV ============
def suv_front(car):
    s=car.sk;f=car.front
    s.region('chin',FRONT,rpoly([(-1.1,0.1),(1.1,0.1),(1.1,0.605),(.60,0.605),(.52,0.53),(-.52,0.53),(-.60,0.605),(-1.1,0.605)],.03),lambda p,n:f(p,n) or(-p.y>car.wf+.2 and p.z<.60),-.005,'Plastic','Plastic')
    # upper band: slim daytime lamps joined by a dark bar
    car.grille(rpoly([(-.56,0.785),(.56,0.785),(.58,0.955),(-.58,0.955)],.02),depth=.045,bars=(.815,.845,.875,.905,.935),bw=.0065,barmat='Piano')
    s.strip(FRONT,[(-.555,0.962),(.555,0.962)],.005,f,.004,.010,'Chrome')
    s.strip(FRONT,[(-.555,0.778),(.555,0.778)],.005,f,.004,.010,'Chrome')
    P=rpoly([(.585,0.885),(.99,0.895),(.99,0.955),(.59,0.955)],.014);car.lamp('front',P,lim=(1.93,.92,-.3,1),depth=.03,led=[dict(p=[(.605,0.939),(.97,0.939)],w=.0065),dict(p=[(.608,0.939),(.608,0.903)],w=.0055)],fill=[('Lamp_Amber',[(.63,0.9),(.97,0.906),(.97,0.918),(.63,0.912)])])
    P=rpoly([(.60,0.625),(.875,0.635),(.89,0.81),(.61,0.8)],.028);car.lamp('front',P,lim=(2.02,.72,-.3,1),depth=.055,proj=((.675,.718,.034),(.775,.723,.034)),led=[dict(p=shift(P,.013),w=.0035,closed=True,off=-.02,mat='Chrome')],rim='Piano')
    # lower intake, skid plate, fog lamps, tow eye
    car.grille(rpoly([(-.50,0.43),(.50,0.43),(.55,0.515),(-.55,0.515)],.02),depth=.045,bars=(.428,0.487),bw=.005)
    s.patch(FRONT,rpoly([(-.44,0.365),(.44,0.365),(.50,0.422),(-.50,0.422)],.015),lambda p,n:-p.y>car.F-.5 and n.y<.1,.014,.02,'Skid')
    for g in(1,-1):
        car.lamp('front',rpoly([(g*.66,0.46),(g*.80,0.465),(g*.80,0.52),(g*.655,0.52)],.012),both=False,depth=.025,proj=((g*.73,.492,.018),),rim='Piano')
    badge(car,'front',.875,.052);car.plate('front',.645)
def suv_rear(car):
    s=car.sk;r=car.rear
    s.region('chinr',FRONT,rpoly([(-1.1,0.1),(1.1,0.1),(1.1,0.65),(.72,0.65),(.64,0.605),(-.64,0.605),(-.72,0.65),(-1.1,0.65)],.03),lambda p,n:r(p,n) or(-p.y<car.wr-.2 and p.z<.66),-.005,'Plastic','Plastic')
    # tailgate
    L=rpoly([(-.70,.66),(.70,.66),(.755,.85),(.745,1.16),(.655,1.655),(-.655,1.655),(-.745,1.16),(-.755,.85)],.05);s.line('gate',FRONT,L,lambda p,n:r(p,n) and n.y>.3,closed=True)
    # window
    W=rpoly([(-.700,1.19),(.700,1.19),(.625,1.57),(-.625,1.57)],.05);s.region('rw',FRONT,W,r,.003,'Frit','Seal');s.region('rg',FRONT,shift(ccw(W),.03),r,.003,'Glass','Frit');car.rearhole.append((FRONT,W,lambda p,n:n.y>.1 and p.y>1.6))
    # lamps: upright clusters and a bar across the tailgate
    P=rpoly([(.60,1.035),(1.0,1.035),(1.0,1.125),(.60,1.125)],.02);Q=rpoly([(.815,0.85),(1.0,0.85),(1.0,1.125),(.60,1.125),(.60,1.055),(.795,1.055)],.018)
    car.lamp('rear',Q,lim=(car.R+.27,1.0,.25,-1),depth=.03,floor='Lamp_RedDark',wall='Lamp_Wall',lens='Lens_Smoke',led=[dict(p=[(.615,1.105),(.98,1.105)],w=.007),dict(p=[(.838,1.1),(.838,0.87)],w=.007)],ledmat='LED_Red',fill=[('Lamp_Amber',[(.862,0.95),(.97,0.95),(.97,0.98),(.862,0.98)]),('LED',[(.862,0.88),(.97,0.88),(.97,0.91),(.862,0.91)])])
    s.region('bar',FRONT,rpoly([(-.592,1.068),(.592,1.068),(.592,1.125),(-.592,1.125)],.01),r,.012,'Lamp_Black','Lamp_Wall');s.strip(FRONT,[(-.588,1.105),(.588,1.105)],.007,r,-.004,.01,'LED_Red')
    s.region('pl',FRONT,rpoly([(-.36,0.81),(.36,0.81),(.36,1.015),(-.36,1.015)],.03),r,.022,'Plastic','Plastic');s.strip(FRONT,[(-.33,1.002),(.33,1.002)],.008,r,-.002,.02,'Chrome');car.plate('rear',.895,lift=-.012)
    s.patch(FRONT,rpoly([(-.42,0.44),(.42,0.44),(.48,0.52),(-.48,0.52)],.015),lambda p,n:p.y>-car.R-.6 and n.y>-.1,.013,.02,'Skid')
    for g in(1,-1):
        s.patch(FRONT,rpoly([(g*.60,0.55),(g*.84,0.555),(g*.84,0.58),(g*.60,0.575)],.008),r,.009,.01,'Lamp_Red');p,_=car.at('rear',g*.62,.47);car.shell.add(*place(rbox(.15,.07,.055,.018,3),p+Vector((0,-.012,0))),'Chrome');car.shell.add(*place(rbox(.128,.004,.036,.012,2),p+Vector((0,.0235,0))),'Gap')
    badge(car,'rear',1.105,.03) if 0 else None
    spoiler(car,car.R+.21,.66,.155,.018,'Piano');p,_=car.at('rear',.05,1.21);car.shell.add(*tube([p+Vector((-.05,.02,-.012)),p+Vector((.12,.016,.03)),p+Vector((.38,.004,.06))],.007,6),'Wiper')
    for g in(1,-1):
        P=rail(car,-1.95,.18,g*.60,.05);car.rackO.add(*tube(P,.017,10,flat=.8),'Rail')
        for t in(.33,0.71):q=P[int(t*23)];h,_=car.at('top',g*.60,-q.y);car.rackO.add(*place(rbox(.028,.10,.055,.01,2),(q.x,q.y,(q.z+h.z)/2)),'Rail')
def side_pts(f0,f1,z0,z1,n=12):return [(f0+(f1-f0)*t,z0+(z1-z0)*t) for t in np.linspace(0,1,n)]
SUV=dict(mats=dict(Paint_Red=('E9E9E4',.24,0,1),Piano=('08090A',.08,.1,.5),Plastic=('1A1B1D',.68),Skid=('9A9DA1',.35,.9),Rail=('B4B8BC',.25,1),Dash=('141517',.8),Beacon_Y=('FFC60A',.35,0,.4),Lamp_Black=('0A0B0D',.22,.4),Grille_Frame=('0B0C0D',.4)),
  doors=dict(front=.90,pillar=-.10,rear=-1.17,rtop=-1.10,handles=(.045,-.98),low=.10,gap=.075),
  dlo=dict(rb=-2.03,rt=-1.90,fb=.93,ft=.93,r=.05,panes=[(-.055,-.055,.74,.93),(-1.10,-1.06,-.135,-.135),(-1.98,-1.86,-1.18,-1.14)]),
  clad=dict(w=.064,sill=.475),sidelines=[[(1.86,.62),(1.88,.68),(2.02,.79)],[(-1.89,.66),(-1.97,.85)]],flap=(-1.87,.985,.07),
  mouldings=[dict(p=[side_pts(.90,-.87,.455,.455,3)],w=.0045,mat='Chrome',off=.010,t=.014)],chrome='belt',handle='Piano',
  screen=dict(base=1.03,top=.40),roof=dict(rear=-2.02,front=.30,mat='Piano',**{'in':.055}),bonnet=dict(x0=.76,line=[(-.70,.985),(.70,.985)]),fin=-1.72,mirror=dict(f=.80,z=1.125,cap='Piano'),
  dash=dict(f=.46,z=1.07,w=.72),wheel=dict(rim=.265,width=.235,make=wheel_suv),fit=dict(ey=.03,ez=.02,cabin=dict(f0=-1.30,kf=1.0,kx=1.08,z0=.38,kz=1.07)),front=suv_front,rear=suv_rear)

# ============ SMALL CAR ============
def small_front(car):
    s=car.sk;f=car.front
    P=rpoly([(.40,.625),(.47,.575),(.90,.60),(.90,.765),(.70,.745),(.44,.685)],[.02,.03,.03,.02,.10,.03])
    car.lamp('front',P,lim=(1.50,.68,-.9,1),depth=.05,proj=((.565,.638,.034),(.665,.655,.026)),led=[dict(p=rpoly([(.425,.632),(.48,.593),(.72,.606),(.80,.640)],.03,closed=False),w=.006)],fill=[('Lamp_Amber',[(.715,.675),(.80,.69),(.80,.71),(.715,.695)])],rim='Piano')
    car.grille(rpoly([(-.375,.585),(.375,.585),(.395,.635),(-.395,.635)],.02),depth=.03,bars=(.610,),bw=.005,barmat='Chrome')
    car.grille(rpoly([(-.52,.285),(.52,.285),(.44,.455),(-.44,.455)],.045),depth=.05,bars=(.315,.345,.375,.405),bw=.005,frame='Piano',fw=.009)
    P=rpoly([(.575,.33),(.74,.35),(.70,.455),(.565,.44)],.025);car.lamp('front',P,depth=.03,proj=((.645,.395,.022),),lens='Lens',led=[dict(p=[(.60,.440),(.69,.449)],w=.004)],rim='Piano')
    s.region('lip',FRONT,[(-1,.1),(1,.1),(1,.262),(-1,.262)],lambda p,n:-p.y>car.wf+.25 and p.z<.27,-.004,'Plastic','Plastic')
    badge(car,'front',.680,.034);car.plate('front',.492)
def small_rear(car):
    s=car.sk;r=car.rear
    L=rpoly([(-.58,.555),(.58,.555),(.620,.80),(.622,1.0),(.550,1.405),(-.550,1.405),(-.622,1.0),(-.620,.80)],.05);s.line('gate',FRONT,L,lambda p,n:r(p,n) and n.y>.3,closed=True)
    W=rpoly([(-.585,1.045),(.585,1.045),(.525,1.36),(-.525,1.36)],.06);s.region('rw',FRONT,W,r,.003,'Frit','Seal');s.region('rg',FRONT,shift(ccw(W),.026),r,.003,'Glass','Frit');car.rearhole.append((FRONT,W,lambda p,n:n.y>.1 and p.y>1.2))
    P=rpoly([(.505,.785),(.93,.765),(.93,.985),(.665,.985),(.62,.915),(.505,.90)],[.03,.02,.02,.03,.04,.03])
    car.lamp('rear',P,lim=(car.R+.25,.88,.25,-1),depth=.03,floor='Lamp_RedDark',lens='Lens_Smoke',ledmat='LED_Red',led=[dict(p=rpoly([(.525,.885),(.635,.898),(.680,.965),(.86,.965)],.03,closed=False),w=.007),dict(p=[(.525,.805),(.86,.79)],w=.005)],fill=[('Lamp_Amber',[(.70,.885),(.86,.885),(.86,.92),(.70,.92)]),('LED',[(.70,.835),(.86,.83),(.86,.86),(.70,.865)])])
    s.region('pl',FRONT,rpoly([(-.35,.645),(.35,.645),(.33,.835),(-.33,.835)],.03),r,.02,'Plastic','Plastic');s.strip(FRONT,[(-.30,.823),(.30,.823)],.007,r,-.002,.018,'Chrome');car.plate('rear',.728,lift=-.010)
    s.region('dif',FRONT,rpoly([(-1,.1),(1,.1),(1,.32),(.56,.32),(.46,.425),(-.46,.425),(-.56,.32),(-1,.32)],.03),lambda p,n:r(p,n) or(-p.y<car.wr-.25 and p.z<.33),-.004,'Plastic','Plastic')
    for g in(1,-1):s.patch(FRONT,rpoly([(g*.56,.40),(g*.74,.405),(g*.74,.43),(g*.56,.425)],.008),r,.004,.008,'Lamp_Red',lim=(car.R+.2,.4,0,-1))
    p,_=car.at('rear',.40,.30);car.shell.add(*place(lathe([(.026,-.10),(.026,.012),(.023,.016),(.020,.010),(.020,-.10)],24,'y'),p+Vector((0,.0,-.03))),'Chrome',30)
    spoiler(car,car.R+.235,.545,.135,.020,'Piano',t=.018,ledw=.12);p,_=car.at('rear',.03,1.07);car.shell.add(*tube([p+Vector((-.03,.02,-.012)),p+Vector((.10,.014,.03)),p+Vector((.31,.002,.05))],.006,6),'Wiper');badge(car,'rear',.965,.030)
SMALL=dict(mats=dict(Paint_Red=('FFC20A',.24,0,1),Piano=('08090A',.08,.1,.5),Plastic=('1A1B1D',.68),Dash=('141517',.8),Beacon_Y=('FFC60A',.35,0,.4),Lamp_Black=('0A0B0D',.22,.4),Grille_Frame=('0B0C0D',.4)),
  doors=dict(front=.80,pillar=-.18,rear=-.98,rtop=-.93,handles=(-.035,-.80),low=.075,hz=-.06),
  dlo=dict(rb=-1.30,rt=-1.24,fb=.86,ft=.86,r=.05,panes=[(-.135,-.135,.60,.86),(-1.00,-.95,-.215,-.215),(-1.25,-1.20,-1.06,-1.015)]),
  sidelines=[[(1.50,.262),(1.50,.40),(1.58,.60)],[(-1.50,.32),(-1.53,.76)]],flap=(-1.44,.73,.065),mouldings=[dict(p=[side_pts(.83,-.83,.325,.325,3)],w=.020,mat='Plastic',off=.010,t=.018)],handle='Piano',header=.052,
  screen=dict(base=.90,top=.20),roof=dict(rear=-1.52,front=.10,mat='Piano',**{'in':.050}),bonnet=dict(x0=.665,line=[(-.60,.765),(-.40,.728),(.40,.728),(.60,.765)]),fin=-1.22,mirror=dict(f=.70,z=.985,cap='Piano'),
  dash=dict(f=.36,z=.93,w=.66),wheel=dict(rim=.205,width=.195,make=wheel_small),fit=dict(ey=.0,ez=.0,ex=.92,cabin=dict(f0=-1.12,kf=.94,kx=.97,z0=.245,kz=1.06)),front=small_front,rear=small_rear)

# ============ LUXURY ============
def lux_front(car):
    s=car.sk;f=car.front
    car.grille(rpoly([(-.27,.345),(.27,.345),(.335,.665),(-.335,.665)],[.05,.05,.035,.035]),depth=.05,vbars=np.linspace(-.29,.29,15),bw=.0045,barmat='Chrome',frame='Chrome',fw=.011)
    P=rpoly([(.395,.600),(.46,.565),(.90,.585),(.90,.685),(.70,.690),(.42,.660)],[.02,.03,.02,.02,.08,.02])
    car.lamp('front',P,lim=(2.16,.63,-.8,1),depth=.045,proj=((.545,.615,.022),(.622,.620,.022),(.700,.625,.022)),led=[dict(p=[(.43,.648),(.70,.676),(.86,.674)],w=.0055),dict(p=[(.43,.644),(.445,.592)],w=.005)],rim='Piano')
    P=rpoly([(.44,.275),(.80,.30),(.80,.43),(.50,.40)],.03)
    for Q in(P,mirror(P)):car.grille(Q,depth=.045,bars=(.315,.345,.375),bw=.0045)
    for g in(1,-1):s.strip(FRONT,[(g*.445,.262),(g*.80,.287)],.006,f,.005,.010,'Chrome');s.strip(FRONT,[(g*.802,.29),(g*.805,.43)],.005,f,.003,.008,'Chrome')
    s.region('lip',FRONT,[(-1.1,.1),(1.1,.1),(1.1,.232),(-1.1,.232)],lambda p,n:-p.y>car.wf+.3 and p.z<.24,-.003,'Piano','Piano')
    badge(car,'front',.748,.026);car.plate('front',.40)
def lux_rear(car):
    s=car.sk;r=car.rear;t=lambda p,n:n.z>.12 and -p.y<-.9
    xr=lambda f:car.cv('rail',f)
    def scr(b,tp,i):
        lo=[(x,b-.05*(1-(x/(xr(b)-i))**2)) for x in np.linspace(xr(b)-i-.03,-(xr(b)-i)+.03,13)];hi=[(x,tp-.02*(1-(x/.6)**2)) for x in np.linspace(-(xr(tp)-i)+.03,xr(tp)-i-.03,13)];rs=[(xr(f)-i,f) for f in np.linspace(tp,b,9)[1:-1]];return lo+[(-x,f) for x,f in rs][::-1]+hi+rs
    W=ccw(scr(-1.80,-1.08,.055));s.region('rw',TOP,W,t,.003,'Frit','Seal');s.region('rg',TOP,shift(W,.026),t,.003,'Glass','Frit');car.rearhole.append((TOP,W,lambda p,n:n.z>.1 and p.y>1.0))
    # boot lid: top sides then down the back
    for g in(1,-1):s.line('boot',TOP,[(g*(xr(f)-.02),f) for f in np.linspace(-1.93,-2.50,8)],lambda p,n:n.z>.3 and -p.y<-1.8)
    x=xr(-2.5)-.02;s.line('boot2',FRONT,rpoly([(-x,1.03),(-x,.86),(-.60,.60),(.60,.60),(x,.86),(x,1.03)],.04,closed=False),r)
    # full width lamp
    P=rpoly([(.02,.845),(.40,.835),(.94,.775),(.94,.905),(.40,.905),(.02,.905)],[0,.05,.02,.02,.0,0])
    Q=ccw([p for p in P if p[0]>.021]);Q=ccw(Q+[(-u,v) for u,v in Q][::-1]) if 0 else ccw(rpoly([(-.94,.785),(-.42,.838),(.42,.838),(.94,.785),(.94,.905),(-.94,.905)],[.02,.08,.08,.02,.02,.02]))
    car.lamp('rear',Q,both=False,lim=(car.R+.30,.86,.3,-1),depth=.028,floor='Lamp_RedDark',lens='Lens_Smoke',ledmat='LED_Red',led=[dict(p=[(-.86,.888),(.86,.888)],w=.0055),dict(p=[(-.86,.815),(-.44,.858),(.44,.858),(.86,.815)],w=.004)],fill=[('Lamp_Amber',[(.56,.853),(.84,.836),(.84,.858),(.56,.870)]),('Lamp_Amber',[(-.84,.836),(-.56,.853),(-.56,.870),(-.84,.858)])],rim='Chrome')
    s.region('pl',FRONT,rpoly([(-.36,.635),(.36,.635),(.34,.805),(-.34,.805)],.03),r,.018,'Piano','Piano');car.plate('rear',.715,lift=-.008)
    s.region('dif',FRONT,rpoly([(-1.1,.1),(1.1,.1),(1.1,.33),(.62,.33),(.54,.43),(-.54,.43),(-.62,.33),(-1.1,.33)],.03),lambda p,n:r(p,n) or(-p.y<car.wr-.3 and p.z<.34),-.003,'Piano','Piano');s.strip(FRONT,[(-.53,.442),(.53,.442)],.006,r,.005,.01,'Chrome')
    for g in(1,-1):
        p,_=car.at('rear',g*.60,.365);car.shell.add(*place(rbox(.20,.10,.070,.028,4),p+Vector((0,-.042,-.005))),'Chrome');car.shell.add(*place(rbox(.176,.004,.048,.02,3),p+Vector((0,.009,-.005))),'Gap');s.patch(FRONT,rpoly([(g*.66,.475),(g*.86,.48),(g*.86,.502),(g*.66,.497)],.008),r,.004,.008,'Lamp_Red',lim=(car.R+.2,.49,0,-1))
    badge(car,'rear',.945,.034);q=[]
    # lip on the boot
    s.strip(TOP,[(x_,-2.535+.07*(x_/.75)**2) for x_ in np.linspace(-.66,.66,15)],.018,lambda p,n:n.z>.3 and -p.y<-2.2,.012,.014,'Paint_Red')
LUX=dict(mats=dict(Paint_Red=('BFC3C7',.25,.6,1),Piano=('07080A',.08,.1,.5),Plastic=('1A1B1D',.68),Dash=('15120F',.7),Beacon_Y=('FFC60A',.35,0,.4),Lamp_Black=('0A0B0D',.22,.4),Grille_Frame=('0B0C0D',.4)),
  doors=dict(front=1.05,pillar=.02,rear=-1.18,rtop=-1.05,handles=(.175,-.92),low=.085,hz=-.045),
  dlo=dict(rb=-1.62,rt=-1.05,fb=1.08,ft=1.08,r=.06,panes=[(.065,.065,.86,1.08),(-1.10,-1.02,-.015,-.015),(-1.55,-1.08,-1.17,-1.09)]),
  sidelines=[[(2.05,.24),(2.08,.45),(2.16,.60)],[(-1.98,.33),(-2.03,.60),(-2.10,.79)]],flap=(-1.93,.70,.070),mouldings=[dict(p=[side_pts(1.10,-.98,.300,.300,3)],w=.007,mat='Chrome',off=.007,t=.012),dict(p=[side_pts(1.36,1.115,.60,.585,3)],w=.012,mat='Chrome',off=.006,t=.012)],handle='Paint_Red',chrome='loop',header=.046,
  screen=dict(base=1.19,top=.32),ditch=(-.98,.24),bonnet=dict(x0=.725,line=[(-.66,.735),(-.40,.712),(.40,.712),(.66,.735)]),fin=-.86,finmat='Paint_Red',mirror=dict(f=.93,z=.955),
  dash=dict(f=.60,z=.90,w=.70),wheel=dict(rim=.262,width=.235,make=wheel_luxury),fit=dict(ey=.10,ez=-.015,cabin=dict(f0=-1.22,kf=1.10,kx=1.05,z0=.25,kz=.955)),front=lux_front,rear=lux_rear)
DESIGN=dict(suv=SUV,small=SMALL,luxury=LUX)
