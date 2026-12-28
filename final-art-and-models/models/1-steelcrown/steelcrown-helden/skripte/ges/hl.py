# Shared helpers: ICT head arrays (cm, y up, z front) -> Blender (x, -z, y)
import numpy as np, bpy, math, os
from mathutils import Matrix
W='/root/w/ges/'
def ict(): return np.load(W+'ict.npz')
def b(v): v=np.asarray(v,float); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX' ; s.render.image_settings.file_format='PNG'; return s
def mesh(name,v,F,uv=None,mat=None,smooth=True,mi=None,mats=None):
    """F: list/array of quads (-1 = triangle), uv: per-corner array like F with 2 values"""
    F=np.asarray(F); m=bpy.data.meshes.new(name); keep=F>=0; n=keep.sum(1); L=F[keep]
    m.vertices.add(len(v)); m.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); m.loops.add(len(L)); m.loops.foreach_set('vertex_index',L.astype(np.int32))
    m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(n)[:-1]]).astype(np.int32))
    if uv is not None: u=m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(uv,np.float32)[keep].ravel())
    if mi is not None: m.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',[smooth]*len(F)); 
    for x in (mats or ([mat] if mat else [])): m.materials.append(x)
    o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); return o
def simple(name,col,rough=.5,sss=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(1,.35,.2); p.inputs['Subsurface Scale'].default_value=.35
    return m
def camera(eye,target,fov,res,roll=0,shift=(0,0)):
    from mathutils import Vector
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); c.angle=math.radians(fov); o.location=eye
    q=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y'); o.rotation_euler=q.to_euler(); c.shift_x,c.shift_y=shift; c.clip_end=1e5
    s=bpy.context.scene; s.camera=o; s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; return o
def area(loc,target,size,power,col=(1,1,1)):
    from mathutils import Vector
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def world(col,st=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*col,1); w.node_tree.nodes['Background'].inputs[1].default_value=st
def render(path,samples=32): s=bpy.context.scene; s.cycles.samples=samples; s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
