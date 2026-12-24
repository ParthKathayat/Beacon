src=open('taxi.py').read().split("FAULT=mat('fault2'")[0]
exec(src)
import numpy as np
def bpysel(os_):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_:o.hide_set(False);o.hide_viewport=False;o.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]
set_ghost(0)
for i,m in enumerate(ORIG):BODY.data.materials[i]=m
SHM=MM['Gap'].copy();SHM.name='Sheet';base(SHM,'0B0C0D',.61);BODY.data.materials.append(SHM);si=len(BODY.data.materials)-1
gi=[i for i,m in enumerate(BODY.data.materials) if m.name.startswith('Gap')]
for p in BODY.data.polygons:
    if p.material_index in gi and p.center.y<-1.8 and p.center.z<.72 and abs(p.center.x)<.86:p.material_index=si
SEATS=split(CABIN,'cabin');CH=split(CHAS,'chas');SHELL=BODY
# clean unused slots
G={'shell':[SHELL],'cabin':[SEATS],'chas':[CH],'stw':[STW]}
for k in('engine','airbox','hose','clamp','battery','cooling','cat','exhaust','kit','rack'):G[k]=list(PARTS[k])
G['kit']=[o for o in PARTS['kit'] if o.type=='MESH']
for o in PARTS['kit']:
    print('KIT',o.type,[round(x,4) for x in o.location],[round(x,4) for x in o.rotation_euler],[round(x,4) for x in o.dimensions])
G['beacon']=PARTS['beacon']+PARTS['port']
for o in WH:G['w_'+o.name.split('_')[1].split('.')[0].lower()]=[o]
# image work: bake the hue/sat neutralising into small textures
done={}
for m in list(bpy.data.materials):
    if not m.use_nodes:continue
    nt=m.node_tree
    for n in [n for n in nt.nodes if n.type=='HUE_SAT']:
        src_=n.inputs['Color'].links[0].from_node;sat=n.inputs['Saturation'].default_value;val=n.inputs['Value'].default_value
        out_=n.outputs[0].links[0].to_socket if n.outputs[0].links else None
        if src_.type=='TEX_IMAGE' and src_.image and out_:
            im=src_.image;key=(im.name,sat,val)
            if key not in done:
                a=np.array(im.pixels[:],dtype=np.float32).reshape(im.size[1],im.size[0],4);mx=a[...,:3].max(-1,keepdims=True);a[...,:3]=(mx+(a[...,:3]-mx)*sat)*val
                q=bpy.data.images.new(im.name+'_n',im.size[0],im.size[1],alpha=True);q.pixels=np.clip(a,0,1).ravel();
                if max(q.size)>512:q.scale(512,512)
                q.pack();done[key]=q
            t=nt.nodes.new('ShaderNodeTexImage');t.image=done[key];nt.links.new(t.outputs[0],out_)
        nt.nodes.remove(n)
for im in bpy.data.images:
    if im.size[0]>512:
        r=512/max(im.size);im.scale(int(im.size[0]*r),int(im.size[1]*r));im.pack()
        print('IMG',im.name)
for m in bpy.data.materials:
    if m.use_nodes:
        b=m.node_tree.nodes.get('Principled BSDF')
        if b:
            for s in('Normal','Coat Normal'):
                for l in list(b.inputs[s].links):m.node_tree.links.remove(l)
bpy.context.view_layer.update()
keep=[]
for k,os_ in G.items():
    ms=[]
    for o in os_:
        o.hide_render=False;bpysel([o]);bpy.ops.object.convert(target='MESH');ms.append(bpy.context.view_layer.objects.active)
    for o in ms:
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw
        if o.data.users>1:o.data=o.data.copy()
    bpysel(ms);bpy.ops.object.make_single_user(object=False,obdata=True)
    if len(ms)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=k
    if k[:2]=='w_' or k in('hose','engine','battery','cooling','airbox','stw'):bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    else:bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    bpy.ops.object.material_slot_remove_unused();keep.append(o);print('GRP',k,len(o.data.polygons),[round(x,2) for x in o.location],[m.name for m in o.data.materials][:60])
for o in list(sc.objects):
    if o not in keep:bpy.data.objects.remove(o)
bpysel(keep)
bpy.ops.export_scene.gltf(filepath='taxi-raw.glb',use_selection=True,export_apply=True,export_image_format='WEBP',export_image_quality=80,export_yup=True,export_animations=False,export_tangents=False)
import os;print('SIZE',os.path.getsize('taxi-raw.glb'))
