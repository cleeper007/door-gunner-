# small Blender helpers; everything stays in the game's own axes (y up, -z out of the left door)
import bpy, json, numpy as np, math, os
from mathutils import Matrix, Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=24; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.render.threads_mode='AUTO'
    return s
def mesh(name,P,F,mat=None,smooth=True,uv=None):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,p)) for p in P],[],[tuple(map(int,f)) for f in F]); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o
def mat(name,c,r=.8,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal; return m
def lights(sun=(-.5,.6,-.4),e=3.2,amb=.55):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.7,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value=amb
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=.05; l.color=(1,.9,.75); o=bpy.data.objects.new('sun',l); d=Vector(sun).normalized(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); bpy.context.scene.collection.objects.link(o)
def shot(path,eye,at,fov=35,w=700,h=700,samples=24):
    s=bpy.context.scene; e=Vector(eye); a=Vector(at); f=(a-e).normalized(); r=f.cross(Vector((0,1,0))).normalized(); u=r.cross(f)
    if 'cam' not in bpy.data.objects:
        c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c
    c=bpy.data.objects['cam']; c.data.angle=math.radians(fov); c.data.clip_start=.01; c.matrix_world=Matrix(((r.x,u.x,-f.x,e.x),(r.y,u.y,-f.y,e.y),(r.z,u.z,-f.z,e.z),(0,0,0,1)))
    s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=samples; s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
_d=None
def game(n):
    global _d
    if _d is None: _d=json.load(open('scene.json'))
    return np.array(_d[n]['p']).reshape(-1,3),np.array(_d[n]['i']).reshape(-1,3)
