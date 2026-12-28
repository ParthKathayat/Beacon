# Builds the three Beacon cars.  blender --background --python build.py -- suv small luxury
# Needs ../taxi.glb next to this folder: the engine, battery, seats and running gear come from it.
import sys,os,time
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import bpy,car
from look import *
def gpu():
    try:
        p=bpy.context.preferences.addons['cycles'].preferences
        for t in('METAL','OPTIX','CUDA'):
            try:p.compute_device_type=t;break
            except TypeError:pass
        p.get_devices()
        for d in p.devices:d.use=True
        bpy.context.scene.cycles.device='GPU'
    except Exception as e:print('CPU render',e)
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['suv','small','luxury']
out=os.path.join(HERE,'out');os.makedirs(out,exist_ok=True);shoot_later=[]
for k in keys:
    t=time.time();car.build(k,os.path.join(HERE,'..','taxi.glb'),out);studio(dark=True)
    bpy.context.scene.view_settings.look='AgX - Punchy';d=dict(small=10.6).get(k,12.6);shot=lambda n,az,el,s:shoot(os.path.join(out,f'{k}-{n}.png'),az,el,d,look=(0,0,.70),lens=80,W=1600,H=900,s=s)
    bpy.ops.file.pack_all();shoot_later.append((k,shot));bpy.context.scene.render.filepath='//'+k+'.png'
    from mathutils import Vector
    import math
    L=Vector((0,0,.7));o=bpy.context.scene.camera;az,el=math.radians(36),math.radians(9);o.location=L+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*d;o.rotation_euler=(L-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=80
    for w in bpy.context.window_manager.windows:
        for ar in w.screen.areas:
            if ar.type=='VIEW_3D':ar.spaces[0].region_3d.view_perspective='CAMERA';ar.spaces[0].shading.type='MATERIAL'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,k+'.blend'),compress=True);print('SAVED',k,round(time.time()-t),flush=True)
for k,_ in shoot_later:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,k+'.blend'));gpu();d=dict(small=10.6).get(k,12.6)
    for n,az,el in(('front',36,9),('back',146,11)):shoot(os.path.join(out,f'{k}-{n}.png'),az,el,d,look=(0,0,.70),lens=80,W=1600,H=900,s=48);print('PICTURE',k,n,flush=True)
print('ALL DONE',flush=True)
