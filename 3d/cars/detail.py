# Beacon cars: cuts real shut lines, glass, lamps and trims out of a body surface.
from body import *
A=lambda *v:Vector(v)
# projections: (u axis, v axis) in world space. f = forward = -y
SIDE=(A(0,-1,0),A(0,0,1));FRONT=(A(1,0,0),A(0,0,1));TOP=(A(1,0,0),A(0,-1,0))

def rpoly(P,R=0,M=5,closed=True):
    "polygon with rounded corners"
    P=[np.array(p,float) for p in P];n=len(P);R=[R]*n if np.isscalar(R) else list(R);out=[]
    for i in range(n):
        r=R[i]
        if r<=0 or(not closed and i in(0,n-1)):out.append(P[i]);continue
        a=P[i-1]-P[i];b=P[(i+1)%n]-P[i];la,lb=np.linalg.norm(a),np.linalg.norm(b);k=min(r,la*.49,lb*.49);p,q=P[i]+a/la*k,P[i]+b/lb*k
        for t in np.linspace(0,1,M):out.append((1-t)**2*p+2*t*(1-t)*P[i]+t*t*q)
    return [tuple(p) for p in out]
def shift(P,d,closed=True):
    "parallel line at distance d (to the left)"
    P=np.array(P,float);n=len(P);out=[]
    for i in range(n):
        a=P[i]-P[i-1] if(closed or i>0) else P[1]-P[0];b=P[(i+1)%n]-P[i] if(closed or i<n-1) else P[-1]-P[-2]
        a=a/(np.linalg.norm(a)+1e-12);b=b/(np.linalg.norm(b)+1e-12);na=np.array([-a[1],a[0]]);nb=np.array([-b[1],b[0]]);m=na+nb;m/=max(np.linalg.norm(m),1e-6);out.append(P[i]+m*d/max(.45,float(m@na)))
    return [tuple(p) for p in out]
def ccw(P):
    a=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)));return P if a>0 else P[::-1]
def inside(Q,P):
    "points Q (n,2) in polygon P"
    Q=np.asarray(Q,float);x,y=Q[:,0],Q[:,1];r=np.zeros(len(Q),bool);n=len(P)
    for i in range(n):
        x1,y1=P[i-1];x2,y2=P[i]
        if y1==y2:continue
        c=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1);r^=c
    return r
def band(P,w,closed=False):
    "region w wide either side of a line: list of polygons (outer, holes)"
    if closed:P=ccw(P);return shift(P,-w),shift(P,w)
    return ccw(shift(P,w,False)+shift(P,-w,False)[::-1]),None
def mirror(P):return [(-u,v) for u,v in P][::-1]

class Hi:
    "smooth reference surface: position -> true normal"
    def __init__(s,me):
        me.calc_loop_triangles();s.V=np.array([v.co for v in me.vertices]);s.N=np.array([v.normal for v in me.vertices]);s.T=[tuple(t.vertices) for t in me.loop_triangles];s.b=BVHTree.FromPolygons([Vector(v) for v in s.V],s.T)
    def n(s,co):
        p,_,i,_=s.b.find_nearest(co);a,b,c=s.T[i];A_,B,C=s.V[a],s.V[b],s.V[c];v0,v1,v2=B-A_,C-A_,np.array(p)-A_;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;D=d00*d11-d01*d01
        if abs(D)<1e-16:w=(1,0,0)
        else:v=(d11*d20-d01*d21)/D;u=(d00*d21-d01*d20)/D;w=(1-v-u,v,u)
        n=Vector(w[0]*s.N[a]+w[1]*s.N[b]+w[2]*s.N[c]);n.normalize();return n
    def ray(s,o,d):
        p,n,i,t=s.b.ray_cast(Vector(o),Vector(d));return p

class Out:
    "collects finished geometry"
    def __init__(s):s.V=[];s.F=[];s.M=[];s.N=[];s.names=[]
    def mi(s,m):
        if m not in s.names:s.names.append(m)
        return s.names.index(m)
    def add(s,V,F,mat,smooth=True,normals=None):
        "normals: per face list of corner normals, or None for smooth/flat from geometry"
        b=len(s.V);V=[Vector(v) for v in V];s.V+=V
        if normals is None:
            fn=[]
            for f in F:
                n=Vector((0,0,0))
                for i in range(1,len(f)-1):n+=(V[f[i]]-V[f[0]]).cross(V[f[i+1]]-V[f[0]])
                fn.append(n)
            if smooth:
                ang=math.cos(math.radians(38 if smooth is True else smooth));inc={}
                key=[tuple(round(c,5) for c in v) for v in V]
                for k,f in enumerate(F):
                    for i in f:inc.setdefault(key[i],[]).append(k)
                un=[n.normalized() for n in fn];normals=[]
                for k,f in enumerate(F):
                    q=[]
                    for i in f:
                        t=Vector((0,0,0))
                        for j in inc[key[i]]:
                            if un[j].dot(un[k])>=ang:t+=fn[j]
                        q.append(t.normalized() if t.length>1e-14 else un[k])
                    normals.append(q)
            else:normals=[[n.normalized()]*len(f) for n,f in zip(fn,F)]
        m=[s.mi(x) for x in mat] if isinstance(mat,list) else [s.mi(mat)]*len(F)
        for f in F:s.F.append(tuple(i+b for i in f))
        s.M+=m;s.N+=normals
    def object(s,name,mats):
        me=bpy.data.meshes.new(name);me.from_pydata(s.V,[],s.F);me.materials.clear()
        for n in s.names:me.materials.append(mats(n))
        me.polygons.foreach_set('material_index',s.M);me.polygons.foreach_set('use_smooth',[True]*len(s.F));me.update()
        me.normals_split_custom_set([tuple(n) if n.length>.5 else (0,0,1) for f in s.N for n in f])
        o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o

class Skin:
    def __init__(s,me,hi,out):
        s.src=me;s.hi=hi;Skin.HI=hi;s.out=out;s.bm=bmesh.new();s.bm.from_mesh(me);s.regions=[]
    HI=None
    @staticmethod
    def fn(f):
        return Skin.HI.n(f.calc_center_median()) if f.calc_area()<6e-5 else f.normal
    @staticmethod
    def cut(bm,proj,P,ok,closed=True):
        a,b=proj;d=a.cross(b);U=[p[0] for p in P];W=[p[1] for p in P];lo=(min(U)-.01,min(W)-.01);hi=(max(U)+.01,max(W)+.01)
        def box(f):
            u=[v.co.dot(a) for v in f.verts];w=[v.co.dot(b) for v in f.verts];return min(u),max(u),min(w),max(w)
        cand={}
        for f in bm.faces:
            q=box(f)
            if q[1]>lo[0] and q[0]<hi[0] and q[3]>lo[1] and q[2]<hi[1] and any(ok(p,n) for n in(Skin.fn(f),) for p in [f.calc_center_median()]+[v.co for v in f.verts]):cand[f]=q
        n=len(P)
        for i in range(0 if closed else 1,n):
            p,q=P[i-1],P[i];du,dv=q[0]-p[0],q[1]-p[1]
            if du*du+dv*dv<1e-12:continue
            x0,x1=min(p[0],q[0])-1e-5,max(p[0],q[0])+1e-5;y0,y1=min(p[1],q[1])-1e-5,max(p[1],q[1])+1e-5
            hit=[f for f,c in cand.items() if c[1]>x0 and c[0]<x1 and c[3]>y0 and c[2]<y1]
            if not hit:continue
            geom=set(hit)
            for f in hit:geom.update(f.edges);geom.update(f.verts)
            for f in hit:del cand[f]
            r=bmesh.ops.bisect_plane(bm,geom=list(geom),dist=2e-5,plane_co=a*p[0]+b*p[1],plane_no=(a*(-dv)+b*du).normalized())
            new=[f for f in r['geom'] if isinstance(f,bmesh.types.BMFace)]
            for f in new:
                if f.is_valid:f.normal_update();cand[f]=box(f)
    @staticmethod
    def pick(bm,proj,P,ok,hole=None,NN=None):
        a,b=proj;F=[f for f in bm.faces if ok(f.calc_center_median(),NN[f] if NN else Skin.fn(f))];
        if not F:return []
        C=[f.calc_center_median() for f in F];Q=[(c.dot(a),c.dot(b)) for c in C];m=inside(Q,P)
        if hole:m&=~inside(Q,hole)
        return [f for f,k in zip(F,m) if k]
    @staticmethod
    def lim(ok,L):
        "keep only what is ahead of (sg=1) or behind (sg=-1) a slanted line seen from the side"
        f0,z0,k,sg=L;return lambda p,n:ok(p,n) and sg*(-p.y-(f0+(p.z-z0)*k))>0
    @staticmethod
    def limcut(bm,ok,L):
        f0,z0,k,sg=L;Skin.cut(bm,SIDE,[(f0+(z-z0)*k,z) for z in np.linspace(z0-.35,z0+.35,3)],ok,False)
    def region(s,name,proj,P,ok,depth,mat,wall='Gap',hole=None,lim=None):
        "cut now, sink (or raise if depth<0) later. Later regions win where they overlap"
        if lim:s.limcut(s.bm,ok,lim);ok=s.lim(ok,lim)
        s.cut(s.bm,proj,P,ok)
        if hole:s.cut(s.bm,proj,hole,ok)
        s.regions.append((name,proj,P,ok,depth,mat,wall,hole))
    def line(s,name,proj,P,ok,w=.0022,depth=.012,mat='Gap',closed=False):
        o,h=band(P,w,closed);s.region(name,proj,o,ok,depth,mat,mat,h)
    def finish(s,paint):
        bm=s.bm;bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.normal_update();bm.faces.ensure_lookup_table()
        reg=bm.faces.layers.int.new('reg');wl=bm.faces.layers.int.new('wall');ox=[bm.verts.layers.float.new('o%d'%i) for i in range(3)];nx=[bm.verts.layers.float.new('n%d'%i) for i in range(3)]
        for v in bm.verts:
            n=s.hi.n(v.co)
            for i in range(3):v[ox[i]]=v.co[i];v[nx[i]]=n[i]
        mats=[paint];NN={f:s.hi.n(f.calc_center_median()) for f in bm.faces}
        for k,(name,proj,P,ok,depth,mat,wall,hole) in enumerate(s.regions):
            for f in s.pick(bm,proj,P,ok,hole,NN):f[reg]=k+1
            mats+=[mat]
        walls={}
        for k,(name,proj,P,ok,depth,mat,wall,hole) in enumerate(s.regions):
            F=[f for f in bm.faces if f[reg]==k+1 and not f[wl]]
            if not F:continue
            if depth is None:bmesh.ops.delete(bm,geom=F,context='FACES');continue
            if depth==0:continue
            r=bmesh.ops.extrude_face_region(bm,geom=F);nf={f for f in r['geom'] if isinstance(f,bmesh.types.BMFace)};nv=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]
            for f in F:
                if f.is_valid:bm.faces.remove(f)
            for v in nv:
                for f in v.link_faces:
                    if f not in nf and not f[wl]==k+1:f[wl]=k+1;f[reg]=0
                v.co-=Vector([v[x] for x in nx])*depth
        bm.normal_update();idx={v:i for i,v in enumerate(bm.verts)};V=[v.co.copy() for v in bm.verts];F=[];M=[];N=[]
        for f in bm.faces:
            if f.calc_area()<1e-10:continue
            F.append([idx[v] for v in f.verts])
            if f[wl]:M.append(s.regions[f[wl]-1][6]);N.append([f.normal.copy()]*len(f.verts))
            else:M.append(mats[f[reg]]);N.append([Vector([v[x] for x in nx]) for v in f.verts])
        s.out.add(V,F,M,normals=N);bm.free()
    def patch(s,proj,P,ok,off,thick,mat,hole=None,wall=None,out=None,lim=None):
        "a separate piece that follows the body: lens, light strip, moulding, chrome"
        a,b=proj;bm=bmesh.new();bm.from_mesh(s.src);U=[p[0] for p in P];W=[p[1] for p in P];l,h,l2,h2=min(U)-.02,max(U)+.02,min(W)-.02,max(W)+.02;rm=[]
        for f in bm.faces:
            u=[v.co.dot(a) for v in f.verts];w=[v.co.dot(b) for v in f.verts]
            if max(u)<l or min(u)>h or max(w)<l2 or min(w)>h2 or not any(ok(p,n) for n in(Skin.fn(f),) for p in [f.calc_center_median()]+[v.co for v in f.verts]):rm.append(f)
        bmesh.ops.delete(bm,geom=rm,context='FACES')
        if lim:s.limcut(bm,ok,lim);ok=s.lim(ok,lim)
        s.cut(bm,proj,P,ok)
        if hole:s.cut(bm,proj,hole,ok)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);keep=set(s.pick(bm,proj,P,ok,hole));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f not in keep],context='FACES')
        if not bm.faces:bm.free();return
        bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=bm.edges);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        vs=list(bm.verts);ix={v:i for i,v in enumerate(vs)};n=[s.hi.n(v.co) for v in vs];V=[v.co+q*off for v,q in zip(vs,n)];F=[[ix[v] for v in f.verts] for f in bm.faces];N=[[n[i] for i in f] for f in F];M=[mat]*len(F)
        if thick:
            k=len(V);V+=[v.co+q*(off-thick) for v,q in zip(vs,n)]
            for e in bm.edges:
                if len(e.link_loops)!=1:continue
                lo=e.link_loops[0];x,y=ix[lo.vert],ix[lo.link_loop_next.vert];q=[y,x,x+k,y+k];nn=(V[x]-V[y]).cross(V[x+k]-V[y]).normalized();F.append(q);N.append([nn]*4);M.append(wall or mat)
        (out or s.out).add(V,F,M,normals=N);bm.free()
    def strip(s,proj,P,w,ok,off,thick,mat,closed=False,**k):
        o,h=band(P,w,closed);s.patch(proj,o,ok,off,thick,mat,hole=h,**k)

# --- plain parts ---
def rbox(sx,sy,sz,r=.01,n=2):
    "box with rounded edges, centred"
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))
    if r:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,sx*.49,sy*.49,sz*.49),segments=n,affect='EDGES',profile=.5)
    bm.verts.index_update();V=[v.co.copy() for v in bm.verts];F=[[v.index for v in f.verts] for f in bm.faces];bm.free();return V,F
def lathe(P,n=48,axis='x',close=False):
    "P: (radius, along)"
    V=[];F=[];m=len(P)
    for i in range(n):
        a=2*math.pi*i/n;c,s_=math.cos(a),math.sin(a)
        for r,x in P:V.append(Vector((x,r*c,r*s_)) if axis=='x' else Vector((r*c,r*s_,x)) if axis=='z' else Vector((r*s_,x,r*c)))
    for i in range(n):
        j=(i+1)%n
        for k in range(m-1):
            q=[i*m+k,i*m+k+1,j*m+k+1,j*m+k]
            if P[k][0]<1e-6:q=[i*m+k,i*m+k+1,j*m+k+1]
            elif P[k+1][0]<1e-6:q=[i*m+k,i*m+k+1,j*m+k]
            F.append(q)
    return V,F
def tube(path,r,n=8,cap=True,flat=1,up=(0,0,1)):
    P=[Vector(p) for p in path];V=[];F=[];m=len(P);up=Vector(up)
    for i,p in enumerate(P):
        t=(P[min(i+1,m-1)]-P[max(i-1,0)]).normalized();a=t.cross(up);a=a.normalized() if a.length>1e-4 else t.orthogonal().normalized();b=a.cross(t);rr=r[i] if hasattr(r,'__len__') else r
        for k in range(n):q=2*math.pi*k/n;V.append(p+a*math.cos(q)*rr+b*math.sin(q)*rr*flat)
    for i in range(m-1):
        for k in range(n):j=(k+1)%n;F.append([i*n+k,(i+1)*n+k,(i+1)*n+j,i*n+j])
    if cap:F+=[list(range(n)),[ (m-1)*n+k for k in range(n)][::-1]]
    return V,F
def place(g,loc=(0,0,0),rot=None,scale=None,flip=False):
    "move a (V,F) pair; flip mirrors in x"
    from mathutils import Euler
    V,F=g;M=Euler(rot).to_matrix() if rot is not None and not hasattr(rot,'to_matrix') and not hasattr(rot,'col') else(rot.to_matrix() if hasattr(rot,'to_matrix') else rot)
    W=[]
    for v in V:
        v=Vector((v.x*scale[0],v.y*scale[1],v.z*scale[2])) if scale else v.copy()
        if M is not None:v=M@v
        v=v+Vector(loc)
        if flip:v.x=-v.x
        W.append(v)
    return W,[list(f)[::-1] if flip else list(f) for f in F]
def outward(g):
    "make faces of a closed part point out"
    V,F=g;bm=bmesh.new();vs=[bm.verts.new(v) for v in V]
    for f in F:
        try:bm.faces.new([vs[i] for i in f])
        except ValueError:pass
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.verts.index_update();r=[v.co.copy() for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces];bm.free();return r
