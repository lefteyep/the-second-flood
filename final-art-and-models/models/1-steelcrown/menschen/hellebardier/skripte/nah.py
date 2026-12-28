"""python nah.py <q> x0,x1,y0,y1 [yaw xc] ... : close look at a part of the figure in the sheet's pose, beside the painting"""
import sys,os,math,bpy,numpy as np,rend,arm,ortho; from PIL import Image; from mathutils import Vector
KS=arm.KS; P=ortho.build(float(sys.argv[1])); bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.30
next(n for n in bpy.data.materials['fig'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.2
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; s.render.film_transparent=True; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'
L=[]
for x,y,z,e,sz in((-1.,1.2,2.4,95,1.8),(1.6,.6,1.6,28,2.)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); L.append((o,x,y,z))
sh=Image.open(ortho.SHEET).convert('RGB'); f=sh.size[0]/1672; T=[]
for a in sys.argv[2:]:
    n,b=a.split(':'); x0,x1,y0,y1=map(float,b.split(',')); _,yaw,xc,_=[q for q in ortho.AX if q[0]==n][0]; a=math.radians(yaw); d=Vector((math.cos(a),math.sin(a),0)); r=Vector((-math.sin(a),math.cos(a),0)); H=620; W=round(H*(x1-x0)/(y1-y0)); C=r*((x0+x1)/2-xc)*KS+Vector((0,0,(908-(y0+y1)/2)*KS)); cam.location=C+d*6; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x=W; s.render.resolution_y=H; cam.data.sensor_fit='HORIZONTAL'; cam.data.ortho_scale=(x1-x0)*KS
    for o,x,y,z in L: o.location=r*x+d*(1.8*y+.8)+Vector((0,0,z)); o.rotation_euler=(o.location-Vector((0,0,1.1))).to_track_quat('Z','Y').to_euler()
    s.render.filepath='/tmp/n.png'; bpy.ops.render.render(write_still=True); i=Image.open('/tmp/n.png').convert('RGBA'); g=Image.new('RGB',(W*2,H),(70,70,72)); g.paste(sh.crop([int(v*f) for v in(x0,y0,x1,y1)]).resize((W,H),Image.LANCZOS),(0,0)); g.paste(i,(W,0),i); T.append(g)
W=sum(t.size[0] for t in T); m=Image.new('RGB',(W,620)); x=0
for t in T: m.paste(t,(x,0)); x+=t.size[0]
m.save('/root/w/nah.jpg',quality=92)
