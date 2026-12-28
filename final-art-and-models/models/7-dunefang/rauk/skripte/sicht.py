"""python sicht.py out.jpg [groups|-] [views f,s,b,q,h,hs,g] : Rauk beside the sheet"""
import sys,os,bpy,numpy as np,rend,rauk
from sdr import *
from mathutils import Vector,Matrix
from PIL import Image
SHEET=os.environ.get('SHEET','/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/20-rauk-real-f.png'); TEAM=np.array(hexc('#a06c1b'))*.85
def scene(P,flat=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P,TEAM); s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=int(os.environ.get('SPP','20')); s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.9,.95,1.05,1); b.inputs[1].default_value=1.1 if flat else .55
    if not flat:
        for e,n in((float(os.environ.get('KEY','3.6')),'l'),(2.2,'r')): l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=float(os.environ.get('SOFT','.25')); l.color=(1,.9,.76); rend.fixn(l); s.collection.objects.link(bpy.data.objects.new(n,l))
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; return s,c
def shot(s,c,d,cen,wpx,hpx,scale=1.,path='/tmp/s.png'):
    d=nrm(A(*d)); r=nrm(np.cross(A(0,0,1.),d)); u=np.cross(d,r); s.render.resolution_x=int(wpx*scale); s.render.resolution_y=int(hpx*scale); c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=wpx*K; c.location=Vector(np.asarray(cen)*K+d*8); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler()
    for n,v in(('l',d+u*1.3-r*.9),('r',-d*.9+u*.7+r*.8)):
        o=bpy.data.objects.get(n)
        if o: o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler()
    s.render.filepath=path; bpy.ops.render.render(write_still=True); return Image.open(path).convert('RGBA').copy()
VW={'f':((1,0,0),(0,0,754-440),480,680,(-12,100,468,780)),'s':((0,1,0),(680-640,0,754-440),480,680,(400,100,880,780)),'b':((-1,0,0),(0,0,754-440),480,680,(872,100,1352,780)),
 'q':((1,.75,.35),(20,0,310),520,680,None),'h':((1,0,0),(100,0,754-212),220,220,(118,102,338,322)),'hs':((0,1,0),(680-590,0,754-212),220,220,(480,102,700,322)),'hq':((1,.6,.12),(100,0,754-212),220,220,None),'g':((np.cos(np.radians(50)),.35,np.sin(np.radians(50))),(20,0,300),560,560,None),'ham':((1,.1,0),(150,-40,130),300,330,(100,440,400,770)),'gq':((1,-.8,.3),(20,0,310),520,680,None),'pad':((.5,1,.3),(-10,120,480),260,260,None),'han':((1,-.4,.2),(110,-150,360),170,170,None),'hanL':((1,.8,.1),(10,160,250),170,170,None)}
def board(P,vs,out,scale=1.3):
    s,c=scene(P); ims=[]; sh=Image.open(SHEET).convert('RGB')
    for v in vs:
        d,cen,w,h,box=VW[v]; k=scale*(3 if w<340 else 1)*(1 if w>=300 else 1); a=shot(s,c,d,cen,w,h,k); im=Image.new('RGB',(a.width,a.height*(2 if box else 1)),(112,110,109)); im.paste(a,(0,0),a)
        if box: im.paste(sh.crop(box).resize(a.size,Image.LANCZOS),(0,a.height))
        ims.append(im)
    H_=max(i.height for i in ims); o=Image.new('RGB',(sum(i.width for i in ims),H_),(112,110,109)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(out,quality=90)
if __name__=='__main__': g=sys.argv[2]; board(rauk.load(None if g=='-' else g.split(',')) if g!='-' else rauk.load([k for k in rauk.GROUPS if k!='fur']),sys.argv[3].split(','),sys.argv[1])
