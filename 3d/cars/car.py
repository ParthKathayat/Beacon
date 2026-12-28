# Builds one Beacon car (suv / small / luxury) with the same named parts as taxi.glb, so the website can pull it apart.
import json,os
from detail import *
from specs import SPECS
from designs import DESIGN
from look import srgb,mat

class Car:
    def __init__(s,key,taxi):
        s.key=key;s.c=c=SPECS[key]();s.d=DESIGN[key];s.B=Body(c);s.F,s.R=c['F'],c['R'];s.wf,s.wr=c['wheels'];s.zw=c['zw'];s.Ra=c['Ra'];s.meta={'key':key}
        bpy.ops.import_scene.gltf(filepath=taxi);s.T={o.name:o for o in bpy.data.objects if o.type=='MESH'}
        s.hi=Hi(s.B.mesh('hi',link=False));s.src=s.B.mesh('lo',lo=True,link=False);s.shell=Out();s.sk=Skin(s.src,s.hi,s.shell)
        for n,a in s.d['mats'].items():s.newmat(n,*a)
        s.newmat('Lens','20262C',.02,0,0,.13)
        s.Wm=max(float(c['W'](f)) for f in np.linspace(s.R,s.F,50))
        F,R,wf,wr=s.F,s.R,s.wf,s.wr
        s.side=lambda p,n:abs(n.x)>.22 and abs(p.x)>.3
        s.front=lambda p,n:n.y<-.10 and -p.y>F-.62
        s.rear=lambda p,n:n.y>.10 and -p.y<R+.75
        s.top=lambda p,n:n.z>.16
    def newmat(s,n,h,r=.5,m=0,coat=0,alpha=1,emit=0):
        q=bpy.data.materials.get(n)
        if q:bpy.data.materials.remove(q)
        q=mat(n,h,r,m,coat,emit,alpha);q.use_backface_culling=True
        if alpha<1:q.surface_render_method='BLENDED'
    def m(s,n):
        q=bpy.data.materials.get(n)
        if not q:raise KeyError('material '+n)
        return q
    # places on the body
    def at(s,view,u,v):
        o,d={'side':((3,-u,v),(-1,0,0)),'front':((u,-6,v),(0,1,0)),'rear':((u,6,v),(0,-1,0)),'top':((u,-v,4),(0,0,-1))}[view];p=s.hi.ray(o,d)
        if p is None:raise ValueError((view,u,v))
        return p,s.hi.n(p)
    def cv(s,k,f):return float(s.c[k](f))
    # side window outline
    def ztop(s,f):return s.cv('top',f)-s.cv('crown',f)-s.d.get('header',.058)
    def zbot(s,f):return s.cv('belt',f)+.016
    def pane(s,rb,rt,fb,ft,i=0,r=.03):
        "side glass outline: rear bottom/top, front bottom/top"
        n=26;lo=[(f,s.zbot(f)+i) for f in np.linspace(rb,fb,n)];up=[]
        for f in np.linspace(ft,rt,n):up.append((f,s.ztop(f)-i))
        up=[p for p in up if p[1]>s.zbot(p[0])+i+.012];lo=[p for p in lo if s.ztop(p[0])-i>p[1]+.012 or p[0]<up[0][0]-.05]
        P=lo+up;R=[0]*len(P);R[0]=r;R[len(lo)-1]=r*.8;R[len(lo)]=r*.8;R[-1]=r;return rpoly(P,R)
    def shell_side(s):
        d,c,sk=s.d,s.c,s.sk;D=d['doors'];side=s.side;wf,wr,zw,Ra=s.wf,s.wr,s.zw,s.Ra
        ffd,pB,frd=D['front'],D['pillar'],D['rear'];zl=lambda f:s.cv('sill',f)+D.get('low',.075)
        circ=lambda w,r,a0=0,a1=360,n=56:[(w+r*math.cos(math.radians(a)),zw+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n,endpoint=a1-a0<360)]
        if 'clad' in d:
            k=d['clad'];lowside=lambda p,n:side(p,n) and n.z>-.75
            for w in(wf,wr):sk.region('clad_arch',SIDE,circ(w,Ra+k['w']),lambda p,n:side(p,n),-.007,'Plastic','Plastic')
            sk.region('clad_sill',SIDE,rpoly([(wr,.1),(wf,.1),(wf,k['sill']),(wr,k['sill'])]),side,-.007,'Plastic','Plastic')
        w=d['dlo'];P=s.pane(w['rb'],w['rt'],w['fb'],w['ft'],r=w.get('r',.045));s.DLO=P
        # door shut lines
        n=len(P);up=[p for p in shift(P,-.030) if p[1]>s.zbot(p[0])+.05];up=sorted(up);up=[p for p in up if D.get('rtop',frd)<p[0]<ffd-.02]
        rear=[(frd,s.zbot(frd))]+[p for p in circ(wr,Ra+D.get('gap',.045),70,0,14) if p[0]>frd and p[1]>zl(p[0])]
        if D.get('rearline'):rear=D['rearline']
        a=rear[-1][0];loop=[(ffd-.01,zl(ffd))]+[(ffd,s.cv('crease',ffd)-.1),(ffd,s.zbot(ffd)-.012)]+up[::-1]+rear+[(a,zl(a))]
        loop=[p for i,p in enumerate(loop) if i==0 or math.hypot(p[0]-loop[i-1][0],p[1]-loop[i-1][1])>.006];R=[0]*len(loop);R[0]=.03;R[2]=.02;R[3]=.05;R[3+len(up)-1]=.06;R[-1]=.02
        sk.line('door',SIDE,rpoly(loop,R),side,closed=True)
        sk.line('pillar',SIDE,[(pB,zl(pB)-.001),(pB,s.zbot(pB))],side)
        # wings, bumpers, flap
        for L in d.get('sidelines',[]):sk.line('sl',SIDE,rpoly(L,.03,closed=False),side)
        if 'flap' in d:
            f,z,r=d['flap'];sk.line('flap',SIDE,rpoly([(f-r,z-r),(f+r,z-r),(f+r,z+r),(f-r,z+r)],r*.45),lambda p,n:side(p,n) and p.x<0,w=.0016,closed=True)
        # glass
        sk.region('dlo',SIDE,P,side,.003,'Piano','Seal')
        s.panes=[s.pane(*q,i=.013,r=.028) for q in w['panes']]
        for q in s.panes:sk.region('glass',SIDE,q,side,.006,'Glass','Seal')
        if 'chrome' in d:
            sk.strip(SIDE,shift(P,-.007),.0055,side,.003,.007,'Chrome',closed=True) if d['chrome']=='loop' else sk.strip(SIDE,[p for p in sorted(shift(P,-.006)) if abs(p[1]-s.zbot(p[0]))<.03],.005,side,.003,.007,'Chrome')
        for M in d.get('mouldings',[]):
            for q in M['p']:sk.strip(SIDE,q,M['w'],side,M.get('off',.008),M.get('t',.014),M['mat'])
        # handles
        for f in D['handles']:
            z=s.cv('crease',f)+D.get('hz',-.055);sk.region('cup',SIDE,[(f+.052*math.cos(t),z+.021*math.sin(t)) for t in np.linspace(0,2*math.pi,22,endpoint=False)],side,.014,'Handle_Cup','Handle_Cup')
            sk.patch(SIDE,rpoly([(f-.10,z-.012),(f+.085,z-.012),(f+.095,z+.012),(f-.10,z+.012)],.011),side,.026,.012,d.get('handle','Paint_Red'))
            for q in(-.082,.075):sk.patch(SIDE,rpoly([(f+q-.013,z-.009),(f+q+.013,z-.009),(f+q+.013,z+.009),(f+q-.013,z+.009)],.004),side,.016,.018,d.get('handle','Paint_Red'))
        for i,w_ in enumerate((wf,wr)):
            sk.region('arch',SIDE,circ(w_,Ra),lambda p,n,w_=w_:abs(p.x)>.45 and abs(-p.y-w_)<Ra+.05 and p.z<zw+Ra+.02,None,'Arch')
    def shell_top(s):
        d,sk=s.d,s.sk;G=d['screen'];top=lambda p,n:n.z>.12 and n.y<.25;xr=lambda f:s.cv('rail',f)
        def scr(b,t,i,ib,bow,sgn=1):
            x0,x1=xr(b)-i,xr(t)-i;lo=[(x,b+sgn*bow*(1-(x/x0)**2)) for x in np.linspace(-x0+.03,x0-.03,15)];hi=[(x,t+sgn*bow*.35*(1-(x/x1)**2)) for x in np.linspace(x1-.03,-x1+.03,15)]
            rs=[(xr(f)-i,f) for f in np.linspace(b,t,9)[1:-1]];ls=[(-x,f) for x,f in rs][::-1]
            return lo+rs+hi+ls
        P=scr(G['base'],G['top'],.048,0,.045)
        if d.get('roof'):
            r=d['roof'];n=20;Q=[(xr(f)-r['in'],f) for f in np.linspace(r['rear'],r['front'],n)];Q=Q+[(-x,f) for x,f in Q][::-1];sk.region('roof',TOP,Q,lambda p,n:n.z>.35 and p.z>s.cv('belt',0)+.3,0,r['mat'])
            for q in(1,-1):sk.strip(TOP,[(q*(xr(f)-r['in']),f) for f in np.linspace(r['rear']+.005,r['front']-.005,n)],.007,lambda p,n:n.z>.3 and p.z>s.cv('belt',0)+.3,.001,.004,'Seal')
        elif d.get('ditch'):
            for q in(1,-1):sk.line('ditch',TOP,[(q*(xr(f)-.03),f) for f in np.linspace(d['ditch'][0],d['ditch'][1],16)],lambda p,n:n.z>.3 and p.z>s.cv('belt',0)+.3,w=.005,depth=.006,mat='Seal')
        sk.region('frit',TOP,P,top,.003,'Frit','Seal');sk.region('screen',TOP,shift(ccw(P),.028),top,.003,'Glass','Frit');s.SCR=P
        # cowl under the wipers
        b=G['base'];x0=xr(b)-.03;co=[(x,b+.05*(1-(x/x0)**2)+.004) for x in np.linspace(-x0,x0,17)]+[(x,b+.052+.05*(1-(x/x0)**2)) for x in np.linspace(x0+.01,-x0-.01,17)]
        sk.region('cowl',TOP,co,lambda p,n:n.z>.3 and -p.y>b-.05,.012,'Plastic','Gap')
        # bonnet
        H=d['bonnet'];Z=H['line'];e=[p for p in Z if p[0]>=0][-1];p,_=s.at('front',e[0],e[1]);fe=-p.y
        for g in(1,-1):sk.line('bonnet',TOP,[(g*(H['x0']+(e[0]-H['x0'])*t**1.7),b+.03+(fe-b-.03)*t) for t in np.linspace(0,1,14)],lambda p,n:n.z>.08 and -p.y>b-.02 and p.z>e[1]-.004)
        sk.line('bonnetf',FRONT,rpoly(Z,.06,closed=False),lambda p,n:-p.y>s.wf and n.z>-.1 and abs(p.x)<e[0]+.002)
        for q in H.get('creases',[]):
            for g in(1,-1):sk.patch(TOP,ccw([(g*u,v) for u,v in q]),lambda p,n:n.z>.3,.004,.004,'Paint_Red')
        # wipers
        for q in((-.30,.34),(.26,.36)):
            p=[]
            for t in np.linspace(0,1,9):
                x=q[0]+(-1 if q[0]<0 else -1)*q[1]*(t-.5)*1.25;f=b+.045*(1-(x/x0)**2)-.055-.02*t;h,n=s.at('top',x,f);p.append(h+n*.014)
            s.shell.add(*tube(p,.006,6),'Wiper');h,n=s.at('top',q[0]+.12,b+.03);s.shell.add(*tube([h+n*.004,h+n*.03,p[4]+Vector((0,0,.008))],.007,6),'Wiper')
        # aerial fin
        f=d['fin'];h,n=s.at('top',0,f);V=[];n_=10
        for i in range(n_+1):
            t=i/n_;hgt=.056*math.sin(min(1,t*1.12)*math.pi*.5)**1.4 if t<.9 else .056*(1-(t-.9)*4);w_=.013*(math.sin(math.pi*min(1,.12+t*.86)))**.6
            for a in np.linspace(0,math.pi,9):V.append(Vector((math.cos(a)*w_*(1-.55*math.sin(a)),-(f+.09-t*.19),0))+Vector((0,0,s.at('top',0,f+.09-t*.19)[0].z-.003+math.sin(a)*max(.002,hgt))))
        s.shell.add(V,[[i*9+k,(i+1)*9+k,(i+1)*9+k+1,i*9+k+1] for i in range(n_) for k in range(8)]+[[n_*9+k for k in range(9)]],d.get('finmat','Piano'))
    def lamp(s,view,P,both=True,depth=.04,floor='Lamp_Black',wall='Lamp_Wall',lens='Lens',led=None,proj=(),ledmat='LED',ledw=.006,ledoff=-.014,rim=None,fill=(),lim=None):
        pr,ok=(FRONT,s.front) if view=='front' else (FRONT,s.rear);P=ccw(P)
        if lim:ok=(lambda p,n:n.y<.3 and -p.y>s.F-.7) if view=='front' else (lambda p,n:n.y>-.3 and -p.y<s.R+.6)
        for Q,g in ((P,1),(mirror(P),-1)) if both else ((P,1),):
            Q=ccw(Q);s.sk.region('lamp',pr,Q,ok,depth,floor,wall,lim=lim);kl=dict(lim=(lim[0]+lim[3]*.012,)+tuple(lim[1:])) if lim else {}
            for m,q in fill:s.sk.patch(pr,ccw([(g*u,v) for u,v in q]),ok,-.012,.02,m,**kl)
            for L in led or []:s.sk.strip(pr,[(g*u,v) for u,v in L['p']],L.get('w',ledw),ok,L.get('off',ledoff),L.get('t',.018),L.get('mat',ledmat),closed=L.get('closed',False),**kl)
            for x,z,r in proj:
                p,n=s.at(view,g*x,z);y=-1 if view=='front' else 1;bz=p+Vector((0,-y*.016,0));q=[(r*1.22,.03),(r*1.22,-.006),(r*1.08,-.010),(r*1.0,.004)];s.shell.add(*place(lathe([(a,b*-y) for a,b in q],24,'y'),bz),'Chrome',30)
                s.shell.add(*outward(place(lathe([(r*math.cos(t),y*(r*.42*math.sin(t)-.004)) for t in np.linspace(0,math.pi/2,7)],24,'y'),bz)),'Projector',60)
            if lens:s.sk.patch(pr,shift(Q,.0015),ok,-.001,.004,lens,lim=lim)
            if rim:s.sk.strip(pr,Q,.003,ok,.0015,.006,rim,closed=True,lim=lim)
    def grille(s,P,depth=.05,floor='Grille_Frame',bars=(),vbars=(),frame=None,fw=.008,barmat='Piano',bw=.006,view='front'):
        ok=s.front if view=='front' else s.rear;P=ccw(P);s.sk.region('grille',FRONT,P,ok,depth,floor,'Piano')
        def clip(L):
            q=np.array([[a+(b-a)*t for a,b in zip(L[0],L[1])] for t in np.linspace(0,1,81)]);m=inside(q,P);return q[m] if m.any() else None
        for z in bars:
            q=clip(((-1,z),(1,z)))
            if q is not None and len(q)>2:s.sk.strip(FRONT,[tuple(q[0]),tuple(q[-1])],bw,ok,-.010,.022,barmat)
        for x in vbars:
            q=clip(((x,0),(x,1.6)))
            if q is not None and len(q)>1:s.sk.strip(FRONT,[tuple(q[0]),tuple(q[-1])],bw,ok,-.006,.026,barmat)
        if frame:s.sk.strip(FRONT,shift(P,-fw*.6),fw,ok,.006,.014,frame,closed=True)
    def plate(s,view,z,tilt=None,lift=.012):
        p,n=s.at(view,0,z);y=-1 if view=='front' else 1;a=math.atan2(n.z,n.y*y) if tilt is None else tilt
        # clear the curve of the bumper across the plate's width
        q=max(((s.at(view,x,z+v)[0]-p).dot(Vector((0,y*math.cos(a),math.sin(a)))) for x in(0,.13,.26) for v in(-.06,0,.06)));c=p+Vector((0,y*math.cos(a),math.sin(a)))*(max(0,q)+lift)
        rot=Matrix.Rotation(a*(1 if y>0 else -1),3,'X');s.kit.add(*place(rbox(.552,.010,.138,.004,2),c-Vector((0,y*math.cos(a),math.sin(a)))*.007,rot),'Grille_Frame')
        for x in(-.2,.2):s.kit.add(*place(lathe([(0,.003*y),(.007,.003*y),(.009,0)],12,'y'),c+Vector((x,0,0))+Vector((0,y*math.cos(a),math.sin(a)))*.001,rot),'Bolt')
        s.meta['plateF' if y<0 else 'plateR']=dict(pos=[0,round(c.z,4),round(-c.y,4)],tilt=round(-a if y<0 else a,4) if 0 else round(a,4))
    def mirrors(s):
        d=s.d['mirror'];f,z=d['f'],d['z'];p,_=s.at('side',f,z-.03)
        for flip in(False,True):
            def add(g,m,sm=True,**k):s.shell.add(*place(g,flip=flip,**k),m,sm)
            c=Vector((p.x+.135,-f+.01,z+.045));V,F=rbox(.215,.115,.135,.052,5);V=[Vector((v.x,v.y*(1-.22*(v.x/.215+.5)),v.z*(1-.20*(v.x/.215+.5)))) for v in V];Z=np.array([sum(V[i].z for i in q)/len(q) for q in F])
            add((V,[q for q,k in zip(F,Z) if k>-.030]),d.get('cap','Paint_Red'),loc=c);add((V,[q for q,k in zip(F,Z) if k<=-.030]),'Mirror_Case',loc=c)
            add(rbox(.176,.006,.098,.003,1),'Mirror',loc=c+Vector((-.004,.0555,.002)));add(rbox(.12,.006,.008,.003,1),'Lamp_Amber',loc=c+Vector((.03,-.053,-.022)))
            add(tube([Vector((p.x-.02,-f+.02,z-.028)),Vector((p.x+.03,-f+.018,z-.026)),Vector((p.x+.075,-f+.014,z+.004))],[.030,.026,.024],10,flat=.62),'Mirror_Case')
    def liner(s):
        "dark lining so you never see an empty shell"
        c=s.c;L=s.B.mesh('liner',off=-.034,lo=True,link=False);bm=bmesh.new();bm.from_mesh(L);side,top=s.side,lambda p,n:n.z>.1
        cut=[(SIDE,P,lambda p,n:abs(n.x)>.3 and p.z>.7) for P in [s.DLO]]+[(TOP,s.SCR,lambda p,n:n.z>.12 and -p.y>0)]+s.rearhole
        for pr,P,ok in cut:Skin.cut(bm,pr,P,ok)
        kill=set()
        for pr,P,ok in cut:kill|=set(Skin.pick(bm,pr,P,ok))
        b=s.d['screen']['base']
        for f in bm.faces:
            q=f.calc_center_median();w=min(abs(-q.y-s.wf),abs(-q.y-s.wr))
            if q.z<s.cv('sill',-q.y)+.05 or(math.hypot(min(abs(-q.y-s.wf),abs(-q.y-s.wr)),q.z-s.zw)<s.Ra+.03) or(abs(-q.y)>0 and -q.y>s.F-.14):kill.add(f)
        bmesh.ops.delete(bm,geom=list(kill),context='FACES');bmesh.ops.triangulate(bm,faces=bm.faces);bm.verts.index_update();V=[v.co.copy() for v in bm.verts];F=[[v.index for v in f.verts][::-1] for f in bm.faces];s.shell.add(V,F,'Carpet',60);bm.free()
        for w in(s.wf,s.wr):
            n=26;x1=s.cv('W',w)-.028;x0=.52;V=[];r=s.Ra+.004
            for a in np.linspace(math.radians(-14),math.radians(194),n):
                y,z=-(w+r*math.cos(a)),s.zw+r*math.sin(a);V+=[Vector((x1,y,z)),Vector((x0,y,z))]
            V+=[Vector((x0,-w,s.zw))];F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)];G=[[2*i+1,2*n,2*i+3] for i in range(n-1)]
            for g in(1,-1):
                W=[Vector((g*v.x,v.y,v.z)) for v in V];s.shell.add(W,[f if g<0 else f[::-1] for f in F],'Arch',60);s.shell.add(W,[f if g<0 else f[::-1] for f in G],'Arch',60)
    def dash(s):
        d=s.d['dash'];f,z,w=d['f'],d['z'],d['w'];P=[(f+.34,z-.03),(f+.10,z+.012),(f+.02,z+.004),(f-.015,z-.03),(f+.01,z-.13),(f+.06,z-.26),(f+.16,z-.40),(f+.34,z-.42)];Q=rpoly(P,[0,.05,.03,.02,.03,.05,.05,0],4);n=len(Q);V=[]
        for x in np.linspace(-w,w,9):
            for u,v in Q:V.append(Vector((x,-(u+.05*(abs(x)/w)**3*-1),v)))
        s.shell.add(V,[[i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k] for i in range(8) for k in range(n-1)],'Dash',50);s.shell.add(*place(rbox(.27,.014,.12,.006,2),(0,-(f-.012),z+.045),(-.18,0,0)),'Piano');s.shell.add(*place(rbox(.10,.10,.30,.02,2),(0,-(f+.02),z-.30)),'Dash')
        s.shell.add(*place(rbox(.30,.16,.07,.03,3),(-.36*w/.7,-(f+.03),z+.022)),'Dash')
        # console
        s.shell.add(*place(rbox(.20,.95,.16,.03,3),(0,-(f-.52),s.zw+.10)),'Dash')
    def underside(s):
        for f in [f for f in s.sk.bm.faces if f.normal.z<-.93 and abs(f.calc_center_median().x)<s.Wm-.17 and f.calc_center_median().z<s.cv('sill',-f.calc_center_median().y)+.02]:s.sk.bm.faces.remove(f)
    # --- running gear, moved from the taxi to this wheelbase ---
    def fit(s):
        wf,wr,zw=s.wf,s.wr,s.zw;tr=s.c['track'];dz=zw-.32;d=s.d['fit']
        def fy(f):return np.where(f>1.32,f-1.32+wf,np.where(f<-1.28,f+1.28+wr,wr+(f+1.28)/(2.60)*(wf-wr)))
        def move(n,fn):
            o=s.T[n];me=o.data=o.data.copy();mw=np.array(o.matrix_world);V=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)@mw[:3,:3].T+mw[:3,3];V=fn(V.copy());o.parent=None;o.matrix_world=Matrix.Identity(4);me.vertices.foreach_set('co',V.ravel());me.update();return V
        import numpy as _
        kf=min(1.03,(s.F-.30-wf)/.77);kr=min(1.03,(-s.R-.15+wr)/.67);ke=min(1,(s.F-.24-wf)/.58)
        def chas(V):
            f=-V[:,1];g=np.where(f>1.32,wf+(f-1.32)*kf,np.where(f<-1.28,wr+(f+1.28)*kr,fy(f)));V[:,1]=-g
            up=np.clip((g-wf-.26)/.14,0,1)*np.maximum(0,s.c['sill'](g)+.035-V[:,2]-dz)+np.clip((wr-.27-g)/.14,0,1)*np.maximum(0,(s.c['sill'](g)+.035-V[:,2]-dz));V[:,2]+=up;k=np.clip((np.abs(V[:,0])-.45)/.3,0,1);V[:,0]+=np.sign(V[:,0])*k*(tr-.77);V[:,2]+=dz;return V
        def exh(V):
            f=-V[:,1];V[:,1]=-np.where(f<-1.28,wr+(f+1.28)*kr,fy(f));V[:,2]+=dz+np.clip((wr-g0(f))/.2,0,1)*.03;return V
        g0=lambda f:np.where(f<-1.28,wr+(f+1.28)*kr,fy(f))
        def eng(V):f=-V[:,1];V[:,1]=-(np.where(f>1.32,wf+(f-1.32)*ke,wf+(f-1.32)))-d['ey'];V[:,0]*=d.get('ex',1);V[:,2]+=dz+d['ez'];return V
        move('chas',chas);move('cat',exh);move('exhaust',exh)
        for n in('engine','airbox','hose','clamp','battery','cooling'):move(n,eng)
        cs=d['cabin']
        def cab(V):
            f=-V[:,1];V[:,1]=-(cs['f0']+(f+1.22)*cs['kf']);V[:,0]*=cs['kx'];V[:,2]=cs['z0']+(V[:,2]-.25)*cs['kz'];return V
        move('cabin',cab);move('stw',cab);move('beacon',cab)
        o=s.T['exhaust'];return
    def wheels(s):
        rw=s.c['rw'];W=s.d['wheel'];Rr=W['rim'];tr=s.c['track'];src=s.T['w_fl'];me=src.data;keep=('Tyre','Tread_Sport','Sidewall','Disc','Disc_Hat','Bolt');mw=src.matrix_world;org=mw.translation.copy();wd=W['width']/.234
        bm=bmesh.new();bm.from_mesh(me);S_=mw.to_3x3().to_4x4();S_.translation=-Vector([(min(k)+max(k))/2 for k in zip(*[(mw.to_3x3()@Vector(q))[:] for q in src.bound_box])]);bm.transform(S_);nm=[m.name for m in me.materials];rm=[f for f in bm.faces if nm[f.material_index] not in keep];bmesh.ops.delete(bm,geom=rm,context='FACES')
        for v in bm.verts:
            r=math.hypot(v.co.y,v.co.z)
            if r>.23:k=(Rr+(r-.238)/(.325-.238)*(rw-Rr))/r;v.co.x*=wd
            else:k=min(1.18,(Rr-.045)/.19)
            v.co.y*=k;v.co.z*=k
        t=bpy.data.meshes.new('tyre');bm.to_mesh(t);bm.free()
        for m in me.materials:t.materials.append(m)
        rim=Out();W['make'](rim,Rr,W['width'],W)
        for k,(x,f) in dict(w_fl=(1,s.wf),w_rl=(1,s.wr),w_fr=(-1,s.wf),w_rr=(-1,s.wr)).items():
            bpy.data.objects.remove(s.T[k]);a=bpy.data.objects.new(k,t.copy());r=rim.object(k+'_rim',s.m)
            for o in(a,r):
                if o is a:bpy.context.scene.collection.objects.link(o)
                if x<0:
                    N=[tuple(n.vector) for n in o.data.corner_normals];o.data.transform(Matrix.Rotation(math.pi,4,'Z'))
                    if o is r:o.data.normals_split_custom_set([(-n[0],-n[1],n[2]) for n in N])
            bpy.ops.object.select_all(action='DESELECT');r.select_set(True);a.select_set(True);bpy.context.view_layer.objects.active=a;bpy.ops.object.join();a.location=(x*tr,-f,rw);s.T[k]=a
    def build(s):
        s.kit=Out();s.rackO=Out();s.underside();s.shell_side();s.shell_top();s.rearhole=[];s.d['front'](s);s.d['rear'](s);s.mirrors();s.sk.finish('Paint_Red');s.liner();s.dash()
        print('shell tris',sum(len(f)-2 for f in s.shell.F),flush=True)
        s.fit();s.wheels();old=s.T.pop('shell');bpy.data.objects.remove(old)
        for k,o in(('kit',s.kit),('rack',s.rackO)):
            bpy.data.objects.remove(s.T.pop(k))
            if o.V:s.T[k]=o.object(k,s.m)
        s.T['shell']=s.shell.object('shell',s.m);s.T['kit'].name='kit'
        for k,o in s.T.items():o.name=k
        s.meta.update(rw=s.c['rw'],len=round(s.F-s.R,2),F=s.F,R=s.R,top=round(max(s.cv('top',f) for f in np.linspace(s.R,s.F,60)),3));return s
from mathutils import Matrix
def build(key,taxi,out):
    bpy.ops.wm.read_factory_settings(use_empty=True);c=Car(key,taxi).build()
    for o in list(bpy.data.objects):
        if o not in c.T.values():bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='SELECT');os.makedirs(out,exist_ok=True)
    for o in bpy.data.objects:
        if o.type=='MESH' and len(o.material_slots)>1:bpy.context.view_layer.objects.active=o;bpy.ops.object.material_slot_remove_unused()
    bpy.ops.export_scene.gltf(filepath=f'{out}/{key}.glb',use_selection=True,export_apply=False,export_image_format='WEBP',export_image_quality=80,export_yup=True,export_animations=False,export_tangents=False)
    json.dump(c.meta,open(f'{out}/{key}.json','w'));tri={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects};print(key,sum(tri.values()),tri,os.path.getsize(f'{out}/{key}.glb'),c.meta);return c
