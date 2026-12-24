exec(open('scene2.py').read())
import sys,os,time
A=math.radians
for o in room:bpy.data.objects.remove(o)
for o in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(o)
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
w.node_tree.nodes['Background'].inputs[0].default_value=srgb('BFC6CC');w.node_tree.nodes['Background'].inputs[1].default_value=.16
# livery: black body, yellow roof
base(MM['Paint_Red'],'121212',.24,0,1);YR=mat('roofY','FFC60A',.26,0,1)
BODY.data.materials.append(YR);yi=len(BODY.data.materials)-1
pr=[i for i,m in enumerate(BODY.data.materials) if m.name.startswith('Paint_Red')]
belt=lambda y:1.0
for p in BODY.data.polygons:
    if p.material_index in pr:
        c=p.center
        if c.z>1.03 and c.y>-.78:p.material_index=yi
ORIG.append(YR);GSY=ghostm(.85,.05,'FFC60A')
bpy.context.view_layer.update()
for o in WH:
    mw=o.matrix_world.copy();o.parent=CAR;o.matrix_parent_inverse=CAR.matrix_world.inverted();o.matrix_world=mw
base(MM['Under'],'4A4C4E',.5);base(MM['Chassis'],'5A5D60',.45)
# thin yellow line along the flanks reads as taxi livery
CABIN={'Seat','Seat_Cloth','Screens','Screen_Edge','Belt','Belt_Red','Pedal'}
CHAS={'Under','Chassis','Steel','Bolt','Cast','Spring','Damper','Pad','Caliper_Red','Dark','Exhaust'}
def split(names,nm):
    bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=BODY;BODY.select_set(True)
    idx={i for i,m in enumerate(BODY.data.materials) if m.name.split('.')[0] in names}
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_mode(type='FACE');bpy.ops.mesh.select_all(action='DESELECT');bpy.ops.object.mode_set(mode='OBJECT')
    for p in BODY.data.polygons:p.select=p.material_index in idx
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.separate(type='SELECTED');bpy.ops.object.mode_set(mode='OBJECT')
    o=[q for q in bpy.context.selected_objects if q!=BODY][0];o.name=nm;return o
def area2(loc,to,sx,sy,en,col='FFFFFF'):
    l=area(loc,to,sx,en,col,sy);l.visible_camera=False;return l
area2((0,.3,4.6),(0,.1,0),1.1,5.5,260)                 # long overhead strip
area2((-4.6,1.8,2.2),(0,.2,.7),.8,3.6,330,'FFFFFF')     # rim left back
area2((4.8,2.6,2.4),(0,.2,.7),.8,3.6,170,'FFF2D6')      # rim right back, warm
area2((-3.2,-5.2,2.3),(0,-1,.6),2.4,1.8,240,'F6F6FF')   # key front left
area2((3.4,-4.6,.9),(0,-1,.5),1.6,1.0,95,'FFFFFF')
FAULT=mat('fault2','F02A0C',.45,0,.2,.55)
E0=EXPO
def moved(k):
    "k=0 whole, k=1 apart"
    G=lambda names,v,rot=None:[(o,Vector(v)) for n in names for o in PARTS.get(n,[])]
    L=[(SHELL,Vector((0,.12,1.18))),(SEATS,Vector((0,.12,.42)))]+[(STW,Vector((0,.0,.50)))]
    L+=G(['rack'],(0,.12,1.42))+G(['engine'],(.05,-.55,.30))+G(['airbox'],(-.42,-.72,.50))+G(['hose','clamp'],(-.10,-.95,1.02))+G(['battery'],(.62,-.62,.50))+G(['cooling'],(.30,-1.05,.0))+G(['cat','exhaust'],(1.0,.1,-.08))+G(['kit'],(0,.12,1.18))+G(['beacon','port'],(-1.05,-.35,.55))
    L+=[(o,Vector((.42 if o.name.startswith('Wheel_FL') or o.name.startswith('Wheel_RL') else -.42,0,0))) for o in WH]
    for o,v in L:
        if o.name not in HOME:HOME[o.name]=o.location.copy()
        o.location=HOME[o.name]+v*k
HOME={}
def mk():
    global SEATS,CH,SHELL
    SEATS=split(CABIN,'cabin');CH=split(CHAS,'chas');SHELL=BODY
def solidparts(v=True):
    for p in('engine','airbox','hose','clamp','battery','cooling','cat','exhaust','beacon','port'):show(p,v)
def out(n,W,H,s):
    if FULL and os.path.exists('taxi/%s.png'%n):return
    t=time.time();f='taxi/%s%s.png'%(n,'' if FULL else '_t');q=1 if FULL else .4
    shoot(os.path.abspath(f+'.tmp.png'),int(W*q),int(H*q),s if FULL else 10);os.replace(f+'.tmp.png',f);print('DONE',n,round(time.time()-t),flush=True)
FULL='full' in sys.argv;only=[a for a in sys.argv[1:] if a not in('full',)]
want=lambda n:not only or n in only
sc.cycles.use_adaptive_sampling=True
def v34():CAR.location=(0,0,0);CAR.rotation_euler=(0,0,A(-36))
def rear():CAR.location=(0,0,0);CAR.rotation_euler=(0,0,A(145))
set_ghost(0)
def camhero():look((0,-9.6,1.55),(-.12,0,1.22),60)
if want('side'):
    CAR.rotation_euler=(0,0,A(90));look((0,-14,.9),(0,0,.80),100);out('side',1600,720,40)
if want('rear'):rear();look((0,-9.6,1.3),(0,0,.85),58);out('rear',1700,1000,40)
if want('whole'):v34();camhero();out('whole',2000,1360,40)
# x-ray before the mesh is split
def darkbg(on):
    sc.render.film_transparent=not on
    nt=w.node_tree
    if on and 'cambg' not in nt.nodes:
        bg=nt.nodes['Background'];b2=nt.nodes.new('ShaderNodeBackground');b2.name='cambg';b2.inputs[0].default_value=(.0346,.0346,.0346,1);lp=nt.nodes.new('ShaderNodeLightPath');mx=nt.nodes.new('ShaderNodeMixShader');o=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0];b2.inputs[1].default_value=1
        nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(b2.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
if want('xray') or want('bay'):
    darkbg(1);set_ghost(1)
    GIN2=ghostm(.07,.0)
    for i,m in enumerate(BODY.data.materials):
        if m==GIN:BODY.data.materials[i]=GIN2
    BODY.data.materials.append(GIN2);g2=len(BODY.data.materials)-1;ORIG.append(GIN2);gap=[i for i,m in enumerate(ORIG) if m.name.startswith('Gap')]
    for p in BODY.data.polygons:
        if p.material_index in gap and p.center.y<-1.8 and p.center.z<.72 and abs(p.center.x)<.86:p.material_index=g2
    BODY.data.materials[yi]=GSY
    paint('hose',FAULT);v34();
    if want('xray'):look((-.5,-7.6,4.3),(.02,.08,.62),58);out('xray',1700,1105,36)
    if want('bay'):CAR.rotation_euler=(0,0,A(-30));look((-1.1,-4.7,3.3),(-.86,-1.32,.55),66);out('bay',1300,975,36)
    for i,m in enumerate(ORIG):BODY.data.materials[i]=m
if want('apart'):
    darkbg(0)
    set_ghost(0)
    for i,m in enumerate(ORIG):BODY.data.materials[i]=m
    mk();solidparts();paint('hose',FAULT);moved(1);v34();camhero();out('apart',2000,1360,40)
print('ALLDONE',flush=True)
