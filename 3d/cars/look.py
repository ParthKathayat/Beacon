import bpy,math
from mathutils import Vector
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(n,h,rough=.5,metal=0,coat=0,emit=0,alpha=1):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=srgb(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    if emit:b.inputs['Emission Color'].default_value=srgb(h);b.inputs['Emission Strength'].default_value=emit
    if alpha<1:b.inputs['Alpha'].default_value=alpha
    return m
def studio(dark=False,floor=True):
    sc=bpy.context.scene;w=sc.world or bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.8,.85,.9,1);b.inputs[1].default_value=.28 if not dark else .1
    def area(loc,to,sx,sy,e,c='FFFFFF'):
        l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=srgb(c)[:3];o=bpy.data.objects.new('studio_l',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
    area((0,0,5),(0,0,0),1.6,7,420);area((-5,-3,2.4),(0,0,.7),1,5,330);area((5,-2,2.2),(0,0,.7),1,5,240,'FFF4E0');area((0,-7,2.5),(0,0,.6),4,1.4,260);area((0,7,2.6),(0,0,.7),4,1.4,260)
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60);o=bpy.context.object;o.name='studio_floor';o.data.materials.append(mat('studio_floor','8D8F92' if not dark else '1a1a1a',.35))
    sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=12;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('studio_cam',c);sc.collection.objects.link(o);sc.camera=o
def shoot(path,az,el,dist,look=(0,0,.72),lens=70,W=900,H=560,s=20):
    sc=bpy.context.scene;a,e=math.radians(az),math.radians(el);L=Vector(look);o=sc.camera;o.data.lens=lens
    o.location=L+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist;o.rotation_euler=(L-o.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.cycles.samples=s;sc.render.filepath=path;bpy.ops.render.render(write_still=True)
