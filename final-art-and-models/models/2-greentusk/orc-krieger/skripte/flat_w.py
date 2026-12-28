"""python flat.py out.png [parts..] : figure at sheet scale from front, side, back beside the sheet"""
import sys,bpy,numpy as np,rend,werfer as orc
from sd import *
from mathutils import Vector,Matrix
from PIL import Image
def scene(P,flat=False,team=(.42,.035,.035)):
    bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P,team); s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.1 if flat else .9
    if not flat:
        l=bpy.data.lights.new('l','SUN'); l.energy=2.2; l.angle=.3; rend.fixn(l); o=bpy.data.objects.new('l',l); s.collection.objects.link(o); s['sun']=1
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; return s,c
def shot(s,c,d,cen,wpx,hpx,scale=1.,path='/tmp/s.png'):
    d=nrm(A(*d)); up=A(0,0,1.) if abs(d[2])<.98 else A(1.,0,0); r=nrm(np.cross(up,d)); u=np.cross(d,r); s.render.resolution_x=int(wpx*scale); s.render.resolution_y=int(hpx*scale); c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=wpx*K; c.location=Vector(np.asarray(cen)*K+d*6); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler()
    o=bpy.data.objects.get('l')
    if o: o.rotation_euler=Vector(d*1.+u*1.1-r*.7).to_track_quat('Z','Y').to_euler()
    s.render.filepath=path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGBA').copy()
if __name__=='__main__':
    P=orc.load([k for k in sys.argv[2:]] or [k for k in orc.GROUPS if k!='axe']); P=[p for p in P]; s,c=scene(P)
    v=[shot(s,c,(1,0,0),(0,0,829-450),440,780),shot(s,c,(0,1,0),(690-640,0,829-450),440,780),shot(s,c,(-1,0,0),(0,0,829-450),440,780)]; sh=Image.open('/mnt/project-files/footmen/bilder/v3/orcs-axtwerfer-v4-modellblatt.png').convert('RGB'); im=Image.new('RGB',(1320,1560),(118,)*3)
    ref=[sh.crop((25,60,465,840)),sh.crop((420,60,860,840)),sh.crop((867,60,1307,840))]; x=0
    for a,b in zip(v,ref): im.paste(a,(x,0),a); im.paste(b,(x,780)); x+=a.width
    im.save(sys.argv[1]); from scipy.ndimage import binary_fill_holes,binary_opening
    D=[]
    for a,b in zip(v,ref):
        m=np.asarray(a)[...,3]>127; q=np.asarray(b).astype(int); g=(np.abs(q-np.median(q[:8].reshape(-1,3),0)).max(2)>14); g=binary_opening(g,iterations=1)
        from scipy.ndimage import label; l,n=label(g); c=np.bincount(l.ravel()); c[0]=0; g=binary_fill_holes(l==c.argmax()) if n else g; print('overlap',round((m&g).sum()/(m|g).sum(),3)); D.append(np.dstack([m*255,g*255,(m&g)*120]).astype(np.uint8))
    Image.fromarray(np.concatenate(D,1)).save('sil.png')
