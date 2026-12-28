"""orthographic front, side, back of the sculpt beside the sheet at the same scale. python cmp.py OUT.jpg [views]"""
import sys,os,time,math; sys.path.insert(0,'/root/v/r'); sys.path.insert(0,'/root/v/s'); import numpy as np,cv2,bpy,varga as V,rend
from sv import K
from mathutils import Vector
out=sys.argv[1]; views=sys.argv[2] if len(sys.argv)>2 else 'fsb'; Z=float(os.environ.get('Z','2')); bpy.ops.wm.read_factory_settings(use_empty=True)
P=V.load([g for g in V.GROUPS if g not in os.environ.get('OHNE','').split(',')])+(__import__('pickle').load(open(f'{V.CACHE}/fell_{V.V}.pkl','rb')) if os.environ.get('FELL') else []); ob=rend.build(P,team=(.44,.20,.028)); s=bpy.context.scene
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.75,.78,.82,1); bg.inputs[1].default_value=.75
# (crop on the sheet x,y,w,h) and how a sheet pixel maps to the world
D=dict(f=(60,0,450,460),s=(520,0,900,460),b=(0,440,560,480)); crop=[int(q) for q in os.environ['CROP'].split(',')] if 'CROP' in os.environ else None; S=cv2.imread(V.SHEET); rows=[]
for v in views:
    x,y,wd,h=crop or D[v]; cx,cy=x+wd/2,y+h/2
    if v=='f': c=(3,(cx-V.FC if hasattr(V,'FC') else cx-241)*K,(443-cy)*K); d=(-1,0,0)
    if v=='s': c=((790-cx)*K,4,(443-cy)*K); d=(0,-1,0)
    if v=='b': c=(-9,(395-cx)*K,(892-cy)*K); d=(1,0,0)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=max(wd,h)*K; cam.data.clip_end=50; cam.location=c; cam.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    l=bpy.data.lights.new('k','SUN'); l.energy=2.6; l.angle=.25; l.color=(1,.95,.88); lo=bpy.data.objects.new('k',l); s.collection.objects.link(lo); r=Vector(d).cross(Vector((0,0,1))); lo.rotation_euler=(Vector(d)*.75+r*.45-Vector((0,0,1))*.8).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES'; s.cycles.samples=int(os.environ.get('SPP','12')); s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.resolution_x=int(wd*Z); s.render.resolution_y=int(h*Z); s.view_settings.view_transform='Standard'; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.filepath=f'/tmp/cmp_{os.getpid()}.png'; bpy.ops.render.render(write_still=True)
    a=cv2.imread(s.render.filepath,-1).astype('f4'); al=a[...,3:]/255; a=(a[...,:3]*1+(1-al)*119).clip(0,255).astype('u1') ; b=cv2.resize(S[y:y+h,x:x+wd],(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC); rows.append(np.hstack([b,a]) if wd<1.5*h else np.vstack([b,a]))
W=max(r.shape[1] for r in rows); rows=[cv2.copyMakeBorder(r,0,4,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]; cv2.imwrite(out,np.vstack(rows),[1,88])
