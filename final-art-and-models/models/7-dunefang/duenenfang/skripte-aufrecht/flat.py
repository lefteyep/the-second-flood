"""python flat.py out.png [parts..] : figure at sheet scale from front, side, back beside the sheet"""
import sys,bpy,numpy as np,rend
from sd import *
from mathutils import Vector,Matrix
from PIL import Image
def scene(P,flat=False,team=(.42,.035,.035)):
    bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P,team); s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.1 if flat else .42
    if not flat:
        l=bpy.data.lights.new('l','SUN'); l.energy=3.4; l.angle=.25; rend.fixn(l); o=bpy.data.objects.new('l',l); s.collection.objects.link(o); s['sun']=1
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; return s,c
def shot(s,c,d,cen,wpx,hpx,scale=1.,path='/tmp/s.png'):
    d=nrm(A(*d)); up=A(0,0,1.) if abs(d[2])<.98 else A(1.,0,0); r=nrm(np.cross(up,d)); u=np.cross(d,r); s.render.resolution_x=int(wpx*scale); s.render.resolution_y=int(hpx*scale); c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=wpx*K; c.location=Vector(np.asarray(cen)*K+d*6); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler()
    o=bpy.data.objects.get('l')
    if o: o.rotation_euler=Vector(d*1.+u*1.1-r*.7).to_track_quat('Z','Y').to_euler()
    s.render.filepath=path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGBA').copy()
