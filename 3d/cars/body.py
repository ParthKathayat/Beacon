# Beacon cars: body surfaces. Metres, nose at -Y, z up. "f" means forward, so y = -f.
import bpy,bmesh,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def curve(pts):
    "smooth curve through points, no overshoot (monotone cubic)"
    p=sorted(pts);x=np.array([a for a,_ in p],float);y=np.array([b for _,b in p],float);h=np.diff(x);d=np.diff(y)/h;m=np.zeros(len(x))
    m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0:
            a=2*h[i]+h[i-1];b=h[i]+2*h[i-1];m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def g(q):
        q=np.clip(np.asarray(q,float),x[0],x[-1]);i=np.clip(np.searchsorted(x,q)-1,0,len(h)-1);t=(q-x[i])/h[i]
        return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return g
def lin(pts):
    p=sorted(pts);x=[a for a,_ in p];y=[b for _,b in p];return lambda q:np.interp(q,x,y)
def soft(fn,s,n=21):
    "same curve with its corners rounded over +-s"
    k=np.linspace(-1,1,n);w=np.cos(k*math.pi/2)**2;w/=w.sum()
    return lambda q:sum(wi*fn(np.asarray(q,float)+ki*s) for ki,wi in zip(k,w))
def sstep(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)

def fillet(P,R,N,M=4):
    "polyline P (n,2) with corner radii R, N points per straight and M per corner. Constant count, so sections line up"
    P=np.asarray(P,float);n=len(P);out=[];a=P[0]
    for i in range(1,n):
        if i<n-1:
            u=P[i-1]-P[i];v=P[i+1]-P[i];lu=np.linalg.norm(u)+1e-9;lv=np.linalg.norm(v)+1e-9;r=min(R[i],lu*.48,lv*.48);b=P[i]+u/lu*r;c=P[i]+v/lv*r
        else:b=c=P[i]
        for t in np.linspace(0,1,N[i-1],endpoint=False):out.append(a+(b-a)*t)
        if i<n-1:
            for t in np.linspace(0,1,M,endpoint=False):out.append((1-t)**2*b+2*t*(1-t)*P[i]+t*t*c)
            a=c
        else:out.append(P[i])
    return np.array(out)

class Body:
    """c: dict of curves. The car is a run of cross sections, then curved in plan and profile at both ends."""
    def __init__(s,c):s.c=c
    def section(s,f,lo=False):
        c=s.c;W=float(c['W'](f));zs=float(c['sill'](f));zb=float(c['belt'](f));zt=float(c['top'](f));cr=float(c['crease'](f));wb=W-float(c['tuck'](f));xr=float(c['rail'](f));dr=float(c['crown'](f))
        zt=max(zt,zb+.014);zr=zt-dr;pz=min(max(zr-.022,zb+.007),zt-.006);pq=min(max(zr+dr*.42,pz+.003),zt-.002)
        mid=zs+(cr-zs)*.52
        P=[(0,zs-.005),(W-.20,zs-.005),(W-.075,zs+.012),(W-.030,zs+.10),(W-.004,mid),(W+.004,cr-.055),(W,cr),(W-.026,cr+.035),(wb+.004,zb-.018),(wb-.018,zb+.004),(xr+.016+.10*max(0,min(1,(zr-zb)/.45))*.0,pz),(xr-.10,pq),(xr*.48,max(zt-dr*.14,pq+.001)),(0,zt)]
        rc=float(c['railr'](f))
        R=[0,.05,.03,.06,.12,.05,.007+float(c.get('soften',lambda q:0)(f)),.03,.018,.016,rc,.16,.2,0]
        N=[4,3,3,4,5,3,2,5,2,12,3,5,7] if not lo else [2,1,1,2,3,1,1,2,1,5,1,2,3]
        return fillet(P,R,N,5 if not lo else 2)
    def rows(s,lo=False):
        c=s.c;F,Rr=c['F'],c['R'];re=c.get('re',(.085,.075))
        # stations: dense where the roofline bends
        q=np.linspace(Rr+re[1],F-re[0],1400);z=c['top'](q);den=1/(1+0*q)+2.2*np.abs(np.gradient(z,q))+.10*np.abs(np.gradient(np.gradient(z,q),q))
        for w in c['wheels']:den+=1.0*np.exp(-((np.abs(q-w)-c['Ra'])/.12)**2)
        cum=np.concatenate([[0],np.cumsum((den[1:]+den[:-1])/2*np.diff(q))]);st=np.interp(np.linspace(0,cum[-1],c.get('ns',150) if not lo else 62),cum,q)
        rows=[]
        def cap(sec,r,end,sign):
            zc=.5*(sec[:,1].min()+sec[:,1].max());hw=sec[:,0].max();hh=.5*(sec[:,1].max()-sec[:,1].min());out=[]
            for th in np.linspace(0,math.pi/2,8 if not lo else 5)[1:]:
                d=r*(1-math.cos(th));out.append((end-sign*r*(1-math.sin(th)),1-d/hw,1-d/hh,zc))
            kx,kz=out[-1][1],out[-1][2]
            for t in ([.965,.92,.86,.79,.71,.62,.52,.42,.31,.2,.1,.03] if not lo else [.93,.84,.7,.52,.3,.06]):out.append((end,kx*t,kz*t,zc))
            return [(fe,np.stack([sec[:,0]*a,zc_+(sec[:,1]-zc_)*b],1)) for fe,a,b,zc_ in out]
        s0=s.section(st[0],lo);s1=s.section(st[-1],lo)
        for r in reversed(cap(s0,re[1],Rr,-1)):rows.append(r)
        for f in st:rows.append((f,s.section(f,lo)))
        rows+=cap(s1,re[0],F,1)
        return rows
    def warp(s,f0,x,z):
        c=s.c;ax=np.abs(x);F,Rr=c['F'],c['R'];Wm=float(np.max(c['W'](np.linspace(Rr,F,60))))
        wf=sstep(c['wheels'][0]-.25,F,f0)*1.0;wr=sstep(c['wheels'][1]+.25,Rr,f0)
        f=f0-wf*(c['planF'](ax/Wm)+c['profF'](z))+wr*(c['planR'](ax/Wm)+c['profR'](z))
        # wheel arch flares
        for i,w in enumerate(c['wheels']):
            d=np.hypot(f0-w,z-c['zw']);fl=c['flare']*np.exp(-((d-c['Ra']-.025)/.055)**2)*sstep(.62*Wm,.82*Wm,ax)*sstep(c['zw']+c['Ra']+.17,c['zw']+c['Ra']+.02,z);x=x+np.sign(x)*fl
        return f,x,z
    def mesh(s,name,off=0,lo=False,link=True):
        rows=s.rows(lo);tri=True;n=len(rows[0][1]);V=[];
        for f0,sec in rows:
            x=np.concatenate([sec[:,0],-sec[-2:0:-1,0]]);z=np.concatenate([sec[:,1],sec[-2:0:-1,1]]);f,x,z=s.warp(np.full(len(x),f0),x,z);V.append(np.stack([x,-f,z],1))
        m=len(V[0]);V=np.concatenate(V);R=len(rows);faces=[]
        for i in range(R-1):
            for j in range(m):
                k=(j+1)%m;faces.append((i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j))
        faces.append(tuple(range(m-1,-1,-1)));faces.append(tuple((R-1)*m+j for j in range(m)))
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],faces);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4 or tri]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if off:
            bm.normal_update()
            for v in bm.verts:v.co+=v.normal*off
        bm.to_mesh(me);bm.free()
        for p in me.polygons:p.use_smooth=True
        if not link:return me
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
