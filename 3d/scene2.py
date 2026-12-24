# Beacon garage scene. units: metres. car nose at -Y. x right/left, z up.
import bpy,bmesh,math,random
from mathutils import Vector,Matrix
S=.0251; Yc=-13.5
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(n,h,rough=.5,metal=0,coat=0,emit=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=srgb(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=srgb(h);b.inputs['Emission Strength'].default_value=emit
    return m
PARTS={}
def reg(o,part):
    PARTS.setdefault(part,[]).append(o);return o
def fin(o,m,part=None,bev=0,smooth=True):
    o.data.materials.clear();o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
    if smooth and o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
        if bev:
            w=o.modifiers.new('w','WEIGHTED_NORMAL')
    if part:reg(o,part)
    return o
def box(x,y,z,w,d,h,m,part=None,bev=.008,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot);o=bpy.context.object;o.scale=(w,d,h);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return fin(o,m,part,bev)
def cyl(p0,p1,r,m,part=None,bev=.003,n=40):
    a,b=Vector(p0),Vector(p1);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=n,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return fin(o,m,part,bev)
def tube(pts,r,m,part=None,ribs=0,ribh=.12):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';sp=cu.splines.new('NURBS');sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts):q.co=(*p,1)
    sp.use_endpoint_u=True;sp.order_u=min(4,len(pts));sp.resolution_u=48 if ribs else 16;cu.bevel_depth=r;cu.bevel_resolution=8;cu.use_fill_caps=True
    o=bpy.data.objects.new('tube',cu);sc.collection.objects.link(o);cu.materials.append(m)
    if part:reg(o,part)
    if ribs:
        bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
        # ribs as tori along the curve
        me=o.to_mesh();o.to_mesh_clear()
        P=[Vector(p) for p in pts]
        def bez(t):  # NURBS approx through Catmull
            n=len(P)-1;u=t*n;i=min(int(u),n-1);f=u-i;p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,n)]
            return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
    return o
def ribbed(pts,r,m,part,n=16,amp=.14,seg=260,t0=.18,t1=.82):
    """corrugated intake hose: revolve radius profile along smooth curve"""
    P=[Vector(p) for p in pts]
    def c(t):
        k=len(P)-1;u=min(max(t,0),1)*k;i=min(int(u),k-1);f=u-i;p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,k)]
        return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
    bm=bmesh.new();rings=[];up=Vector((0,0,1));N=36
    for i in range(seg+1):
        t=i/seg;d=(c(min(t+.004,1))-c(max(t-.004,0))).normalized();s=d.cross(up).normalized();u=s.cross(d)
        rr=r*(1+(amp*(math.sin((t-t0)/(t1-t0)*n*2*math.pi)*.5+.5) if t0<t<t1 else 0))
        if t<.05 or t>.95:rr*=1.1
        rings.append([bm.verts.new(c(t)+s*math.cos(a)*rr+u*math.sin(a)*rr) for a in[2*math.pi*j/N for j in range(N)]])
    for a,b in zip(rings,rings[1:]):
        for j in range(N):bm.faces.new((a[j],a[(j+1)%N],b[(j+1)%N],b[j]))
    me=bpy.data.meshes.new('hose');bm.to_mesh(me);o=bpy.data.objects.new('hose',me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    return fin(o,m,part),c
# ---------- materials
rubber=mat('rubber','1B1B1C',.75);alloy=mat('alloy','B9BCBE',.28,1);dark=mat('dark','26282A',.5);steel=mat('steel','9DA2A6',.32,1);cast=mat('cast','8C9093',.55,.85)
black=mat('black','141516',.4);plast=mat('plast','2B2E31',.45);copper=mat('copper','B5713F',.35,1);yellow=mat('plate','FFC400',.4);ink=mat('ink','0D0D0D',.5);heat=mat('heat','A98C6B',.4,1)
def text(s,x,y,z,size,m,part,rot):
    c=bpy.data.curves.new('tx','FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.001
    try:c.font=bpy.data.fonts.load(FONT)
    except Exception:pass
    o=bpy.data.objects.new('tx',c);sc.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=rot;c.materials.append(m);reg(o,part);return o
import glob
FONT=(glob.glob('*.ttf') or [''])[0]
def lathe(y0,y1,x,z,prof,m,part):
    bm=bmesh.new();n=48;rs=[]
    for t,r in prof:rs.append([bm.verts.new((x+math.cos(2*math.pi*j/n)*r*1.25,y0+(y1-y0)*t,z+math.sin(2*math.pi*j/n)*r*.82)) for j in range(n)])
    for a,b in zip(rs,rs[1:]):
        for j in range(n):bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('l');bm.to_mesh(me);o=bpy.data.objects.new('l',me);sc.collection.objects.link(o);return fin(o,m,part)

import numpy as np
D='models/'
def imp(f):
    pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=D+f+'.glb');return [o for o in bpy.data.objects if o not in pre]
def base(m,h=None,rough=None,metal=None,coat=None):
    b=m.node_tree.nodes['Principled BSDF']
    def st(k,v):
        for l in list(b.inputs[k].links):m.node_tree.links.remove(l)
        b.inputs[k].default_value=v
    if h:st('Base Color',srgb(h))
    if rough is not None:st('Roughness',rough)
    if metal is not None:st('Metallic',metal)
    if coat is not None:st('Coat Weight',coat)
new=imp('hatch');BODY=[o for o in new if o.name.startswith('Body')][0];WH=[o for o in new if o.name.startswith('Wheel')];STW=[o for o in new if o.name.startswith('Steering')][0]
# right hand drive: mirror body and wheel
for o in(BODY,STW):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    o.parent=None;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bm=bmesh.new();bm.from_mesh(o.data)
    for v in bm.verts:v.co.x*=-1
    bmesh.ops.reverse_faces(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    if o.data.attributes.get('custom_normal'):o.data.attributes.remove(o.data.attributes['custom_normal'])
    o.data.set_sharp_from_angle(angle=math.radians(35))
MM={m.name.split('.')[0]:m for m in bpy.data.materials}
base(MM['Paint_Red'],'F3F2EC',.28,0,1);base(MM['Caliper_Red'],'5A5F61',.5);base(MM['Belt_Red'],'222222',.6)
# plates: find where the made-up ones sit, cover them with yellow commercial plates
pi=[i for i,m in enumerate(BODY.data.materials) if m.name.startswith('Plate')]
for sgn in(-1,1):
    vs=[BODY.data.vertices[v].co for p in BODY.data.polygons if p.material_index in pi and p.center.y*sgn>0 for v in p.vertices]
    n=sum((p.normal*p.area for p in BODY.data.polygons if BODY.data.materials[p.material_index].name.split('.')[0]=='Plate' and p.center.y*sgn>0),Vector())
    mn=[min(v[i] for v in vs) for i in range(3)];mx=[max(v[i] for v in vs) for i in range(3)];c=Vector([(a+b)/2 for a,b in zip(mn,mx)])
    tilt=math.atan2(mx[1]-mn[1],mx[2]-mn[2]);print('PLATE',sgn,[round(q,3) for q in mn],[round(q,3) for q in mx],[round(q,2) for q in n])
    y=(mn[1] if sgn<0 else mx[1]);t=-math.atan2(n.z,abs(n.y))*(1 if sgn<0 else -1) if n.length>1e-6 else 0
    q=box(c.x,c.y+sgn*.012,c.z,mx[0]-mn[0]+.012,.014,mx[2]-mn[2]+.012,yellow,'kit',.004,(t,0,0))
    d=Vector((0,sgn*.0085,0));d.rotate(q.rotation_euler);p0=q.location+d
    text('RJ 15 AB 1234',p0.x,p0.y,p0.z,.098,ink,'kit',(math.pi/2+t if sgn<0 else math.pi/2-t,0,0 if sgn<0 else math.pi))
# neutral parts: strip the toy colours so only a fault is ever coloured
def neutral(o,sat=.12,val=1.0,rough=None):
    for m in o.data.materials:
        nt=m.node_tree;b=nt.nodes['Principled BSDF'];l=b.inputs['Base Color'].links
        if not l:continue
        src=l[0].from_socket;h=nt.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;nt.links.new(src,h.inputs['Color']);nt.links.new(h.outputs[0],b.inputs['Base Color'])
def place(f,loc,sc_,rot=0,part=None,sat=.12,val=1.0):
    new=imp(f);E=bpy.data.objects.new('g_'+f,None);sc.collection.objects.link(E);bpy.context.view_layer.update()
    ms=[o for o in new if o.type=='MESH']
    for o in ms:
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        o.data.transform(Matrix.Translation(loc)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Scale(sc_,4));neutral(o,sat,val);reg(o,part)
    for o in new:
        if o.type!='MESH':bpy.data.objects.remove(o)
    bpy.data.objects.remove(E);return ms
ENG=place('engine',(.06,-1.33,.19),.78,0,'engine',0.0,.86)[0]
AS=1.16;AP=(-.262-.236*AS,-1.555,.60-.305*AS)
AIR=place('air',AP,AS,0,'airbox',.05,.75)
lid=[o for o in AIR if 'lid' in o.name][0]
# pull the ribbed hose and its clamps off the lid
bpy.ops.object.select_all(action='DESELECT');lid.select_set(True);bpy.context.view_layer.objects.active=lid;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.separate(type='LOOSE');bpy.ops.object.mode_set(mode='OBJECT')
PARTS['airbox']=[o for o in PARTS['airbox'] if o!=lid]
for o in list(bpy.context.selected_objects):
    P=[(v.co-Vector(AP))/AS for v in o.data.vertices];z0=min(p.z for p in P);x0=min(p.x for p in P);x1=max(p.x for p in P);z1=max(p.z for p in P);y1=max(p.y for p in P)
    if z0>.1855 and x0>.055:
        clampy=(z1<.2125 and z0>.1905) or (x0>.2145 and x1<.2325 and z0>.259)
        if clampy:o.data.materials.clear();o.data.materials.append(steel);reg(o,'clamp')
        else:reg(o,'hose')
    else:reg(o,'airbox')
hm=mat('hoserub','1B1C1E',.5)
for o in PARTS['hose']:o.data.materials.clear();o.data.materials.append(hm)
mouth=Vector((.236,0,.305))*AS+Vector(AP);print('MOUTH',mouth)
# short coupler from hose mouth to the throttle body
coup,hc=ribbed([mouth-Vector((.012,0,0)),mouth+Vector((.03,0,0)),(-.205,-1.545,.568),(-.165,-1.545,.56)],.046,hm,'hose',n=4,amp=.12,seg=90,t0=.2,t1=.7)
cyl((-.178,-1.545,.561),(-.162,-1.545,.56),.054,steel,'clamp')
BAT=place('batt',(.475,-1.52,.46),.86,90,'battery',.25,.8)
box(.475,-1.52,.445,.2,.3,.03,black,'battery',.006)
tube([(.475,-1.42,.65),(.43,-1.35,.72),(.36,-1.30,.66),(.33,-1.25,.55)],.009,mat('red','3A3A3A',.4),'battery')
MUF=place('muff',(.30,1.62,.17),.62,90,'exhaust',.1)
# radiator
def cy(y):return y-.125
box(0,cy(-1.745),.44,.70,.028,.30,mat('fins','5E6467',.5,.8),'cooling',.004)
for i in range(46):box(-.337+i*.015,cy(-1.762),.44,.0035,.012,.28,alloy,'cooling',0)
for x in(-.365,.365):box(x,cy(-1.745),.44,.045,.05,.33,plast,'cooling',.012)
box(0,cy(-1.745),.60,.72,.045,.03,plast,'cooling',.01);box(0,cy(-1.745),.28,.72,.045,.03,plast,'cooling',.01)
bpy.ops.mesh.primitive_torus_add(major_radius=.145,minor_radius=.011,location=(.12,-1.80,.44),rotation=(math.pi/2,0,0),major_segments=60);fin(bpy.context.object,plast,'cooling')
for k in range(7):
    a=2*math.pi*k/7;box(.12+math.cos(a)*.075,-1.80,.44+math.sin(a)*.075,.12,.008,.038,plast,'cooling',.004,(0,-a,0))
tube([(.34,-1.85,.55),(.42,-1.74,.62),(.40,-1.58,.60),(.33,-1.42,.62)],.02,black,'cooling');tube([(-.34,-1.85,.36),(-.38,-1.72,.30),(-.26,-1.5,.30),(-.16,-1.42,.36)],.02,black,'cooling')
box(.60,-1.78,.55,.11,.13,.14,mat('tank','DDE0DA',.3),'cooling',.03);cyl((.60,-1.78,.62),(.60,-1.78,.65),.024,black,'cooling')
# exhaust run with the catalytic converter
tube([(.05,-1.08,.55),(.05,-.98,.50),(.05,-.92,.36),(.05,-.86,.25),(.05,-.76,.215)],.028,heat,'exhaust')
CATP=[(0,.028),(.18,.075),(.24,.08),(.27,.084),(.3,.08),(.7,.08),(.73,.084),(.76,.08),(.82,.075),(1,.028)]
lathe(-.80,-.30,.05,.21,CATP,heat,'cat')
tube([(.05,-.31,.21),(.05,.3,.20),(.10,.9,.20),(.24,1.2,.22),(.30,1.42,.235)],.024,steel,'exhaust')
# ---------- see-through shell
SOLID={'Seat','Seat_Cloth','Screens','Steel','Cast','Exhaust','Spring','Damper','Pad','Caliper_Red','Bolt','Lens','Lens_Smoke','Lamp_Red','LED_Red','LED','Projector','Reflector','Mirror','Chrome'}
LINES={'Gap','Seal'}
def ghostm(a,b,col='FFFFFF',flat=0):
    m=bpy.data.materials.new('ghost');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear();out=N.new('ShaderNodeOutputMaterial');tr=N.new('ShaderNodeBsdfTransparent');sh=N.new('ShaderNodeBsdfPrincipled');sh.inputs['Base Color'].default_value=srgb(col);sh.inputs['Roughness'].default_value=.22
    g=N.new('ShaderNodeMixShader')
    if flat:g.inputs[0].default_value=flat
    else:
        lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;p=N.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.4;L.new(lw.outputs['Facing'],p.inputs[0]);q=N.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=a;q.inputs[2].default_value=b;L.new(p.outputs[0],q.inputs[0]);L.new(q.outputs[0],g.inputs[0])
    L.new(tr.outputs[0],g.inputs[1]);L.new(sh.outputs[0],g.inputs[2]);L.new(g.outputs[0],out.inputs[0]);return m
GSH=ghostm(.8,.02);GIN=ghostm(.22,.0);GLN=ghostm(0,0,'FFFFFF',.62);GSEAT=mat('gseat','A9B5AF',.9)
ORIG=[m for m in BODY.data.materials];OS=[m for m in STW.data.materials]
def set_ghost(g):
    for i,m in enumerate(ORIG):
        n=m.name.split('.')[0]
        if not g:BODY.data.materials[i]=m
        elif n in LINES:BODY.data.materials[i]=GLN
        elif n in('Seat','Seat_Cloth'):BODY.data.materials[i]=GSEAT
        elif n in SOLID:BODY.data.materials[i]=m
        elif n=='Paint_Red':BODY.data.materials[i]=GSH
        else:BODY.data.materials[i]=GIN
    for i,m in enumerate(OS):STW.data.materials[i]=m
    for p in('engine','airbox','hose','clamp','battery','cooling','cat','exhaust','beacon','port'):show(p,bool(g))
for x in(-.52,.52):
    tube([(x,-.02,1.50),(x,.35,1.515),(x,.85,1.515),(x,1.28,1.485)],.013,steel,'rack')
    for y in(.02,.62,1.22):cyl((x,y,1.40),(x,y,1.495),.011,steel,'rack')
for i in range(6):
    y=.04+i*.24;cyl((-.54,y,1.515),(.54,y,1.515),.010,steel,'rack')

BXYZ=(-.50,-.62,.60)
# Beacon in the diagnostic port, driver side (right hand drive)
bx,by,bz=BXYZ
box(bx,by-.05,bz,.075,.04,.035,black,'port',.004);box(bx,by,bz-.01,.095,.055,.115,mat('beacon','17191A',.35,0,.6),'beacon',.012);BLED=mat('led','FFC400',.4,0,0,5);box(bx,by+.029,bz+.02,.05,.004,.012,BLED,'beacon',.002)
# ---------- garage. room stays still, the car turns.
CAR=bpy.data.objects.new('CAR',None);sc.collection.objects.link(CAR)
for o in list(sc.objects):
    if o!=CAR and o.parent is None:o.parent=CAR
def noise_mat(n,h1,h2,rough,scale,rvar=.15,bump=.0,coat=0):
    m=mat(n,h1,rough,0,coat);nt=m.node_tree;N=nt.nodes;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');ns=N.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=scale;ns.inputs['Detail'].default_value=8;ns.inputs['Roughness'].default_value=.62
    nt.links.new(tc.outputs['Object'],ns.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.68;r.color_ramp.elements[0].color=srgb(h1);r.color_ramp.elements[1].color=srgb(h2);nt.links.new(ns.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color'])
    mr=N.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=rough-rvar;mr.inputs['To Max'].default_value=rough+rvar;nt.links.new(ns.outputs[0],mr.inputs[0]);nt.links.new(mr.outputs[0],b.inputs['Roughness'])
    if bump:
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=scale*9;nt.links.new(tc.outputs['Object'],n2.inputs['Vector']);nt.links.new(n2.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
EXPO=0.0
WALLY=3.1
floorM=noise_mat('floor','2A4A40','345749',.32,1.3,.1,.02);wallM=noise_mat('wall','EFEDE2','F5F3EA',.9,.9,.05,.08);dadoM=noise_mat('dado','86AE99','92B8A3',.42,1.1,.08,.06);bandM=mat('band','1F5A45',.4)
room=[]
def rb(*a,**k):
    o=box(*a,**k);o.parent=None;room.append(o);return o
rb(0,-3,-.05,30,14,.1,floorM,None,0);rb(0,WALLY+.1,4,30,.2,8,wallM,None,0);rb(0,WALLY-.004,.61,30,.02,1.22,dadoM,None,0);rb(0,WALLY-.008,1.235,30,.02,.05,bandM,None,0);rb(0,WALLY-.012,.06,30,.03,.12,bandM,None,.004)
groove=mat('groove','183A2F',.7)
for x in range(-9,10):rb(x*1.5+.4,-3,.0005,.012,14,.002,groove,None,0)
for y in range(-7,3):rb(0,y*1.5+1.2,.0005,30,.012,.002,groove,None,0)
# light: soft daylight from a big shutter on the left, a little fill
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=srgb('DDEAF0');w.node_tree.nodes['Background'].inputs[1].default_value=.55
def area(loc,to,sz,en,col='FFFFFF',szy=None):
    bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=en;l.data.size=sz;l.data.color=srgb(col)[:3]
    if szy:l.data.shape='RECTANGLE';l.data.size_y=szy
    l.rotation_euler=(Vector(to)-l.location).to_track_quat('-Z','Y').to_euler();return l
area((-6,-3.2,3.4),(0,0,.4),3.2,520,'FFF1DC',3.6);area((5,-6,4.5),(0,0,.6),4,190,'E4F0FF');area((0,-.5,5.2),(0,0,0),4,170,'FFFFFF',2)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
def look(loc,to,lens,shift=(0,0)):
    cam.location=loc;cam.data.lens=lens;cam.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();cam.data.shift_x,cam.data.shift_y=shift
FAULT=mat('fault','FF2600',.5,0,.1,.22);GOOD=mat('good','0E8F63',.3,0,.5,.35)
def paint(part,m):
    for p in part if isinstance(part,(list,tuple)) else[part]:
        for o in PARTS.get(p,[]):
            for i in range(len(o.data.materials)):o.data.materials[i]=m
def show(part,v):
    for o in PARTS.get(part,[]):o.hide_render=not v
sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.view_settings.view_transform='Khronos PBR Neutral' ;sc.cycles.max_bounces=8;sc.cycles.transparent_max_bounces=24
sc.view_settings.exposure=EXPO
def shoot(path,w,h,s):
    sc.cycles.samples=s;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.image_settings.file_format='PNG';sc.render.filepath=path;bpy.ops.render.render(write_still=True)

area((0,-2.5,5.6),(0,WALLY,2.6),7,330,'FFF6E8',1.2)
