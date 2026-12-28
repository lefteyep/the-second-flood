"""python kan_o.py <q> [views smtfb] : cannon beside its sheet -> ../kan_<view>.jpg (painting on top)"""
import sys,os,bpy,numpy as np,rend,kanone; from kanone import KC,KSH; from PIL import Image; from mathutils import Vector,Matrix
import kanone_m; P=kanone_m.voll(float(sys.argv[1])); T=np.array([.037,.103,.30])
for p in P: t=p.team[:,None]; p.col=p.col*(1-t+t*T); p.team=p.team*0; print(p.name,p.bone,len(p.v),end='; ')
bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; s.render.film_transparent=True; s.render.engine='CYCLES'; s.cycles.samples=10; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA'
L=[]
for x,y,z,e,sz in((-1.,2.2,2.4,130,1.8),(1.6,1.6,1.8,50,2.)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); L.append((o,x,y,z))
sh=Image.open('/root/w/fk2.png').convert('RGB')
V={'s':((0,1,0),(-1,0,0),(0,0,1),(105,25,1090,440),(596.6,428.4)),'t':((0,0,1),(-1,0,0),(0,-1,0),(105,515,1090,850),(596.6,684.5)),'f':((1,0,0),(0,1,0),(0,0,1),(1235,15,1565,440),(1401.2,430.5)),'b':((-1,0,0),(0,-1,0),(0,0,1),(1235,480,1575,910),(1403.,900.5))}
for n in (sys.argv[2] if len(sys.argv)>2 else 'stfb'):
    if n in 'pq': d=Vector((.75,.55,.40) if n=='p' else (.3,-.8,.45)).normalized(); r=Vector((-d.y,d.x,0)).normalized(); u=d.cross(r); C=Vector((.75,0,.8)); wd=4.2; W,H=1500,1050
    else: d,r,u,b,o=V[n]; d,r,u=map(Vector,(d,r,u)); C=r*(((b[0]+b[2])/2-o[0])*KSH)-u*(((b[1]+b[3])/2-o[1])*KSH); wd=(b[2]-b[0])*KSH; W=1300 if n in 'st' else 700; H=round(W*(b[3]-b[1])/(b[2]-b[0]))
    cam.matrix_world=Matrix.Translation(C+d*6)@Matrix((r,u,d)).transposed().to_4x4(); cam.data.ortho_scale=wd; cam.data.sensor_fit='HORIZONTAL'; s.render.resolution_x=W; s.render.resolution_y=H
    for o_,x,y,z in L: o_.location=C+r*x+d*y+u*z; o_.rotation_euler=(o_.location-C).to_track_quat('Z','Y').to_euler()
    s.render.filepath='/tmp/k.png'; bpy.ops.render.render(write_still=True); i=Image.open('/tmp/k.png').convert('RGBA'); g=Image.new('RGB',(W,H),(105,102,102)); g.paste(i,(0,0),i)
    if n not in 'pq': m=Image.new('RGB',(W,2*H) if n in 'st' else (2*W,H)); m.paste(sh.crop(b).resize((W,H),3),(0,0)); m.paste(g,(0,H) if n in 'st' else (W,0)); g=m
    g.save(f'/root/w/kan_{n}.jpg',quality=92)
