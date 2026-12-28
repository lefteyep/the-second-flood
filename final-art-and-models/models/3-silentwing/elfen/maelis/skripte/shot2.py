"""python shot2.py tag q views region=x0,y0,x1,y1 scale opts : orthographic pictures in the sheet's own pixels, beside the sheet.
views: front,side,back,q35,game ; region in sheet pixels (front/side/back)"""
import sys,os,time,math,numpy as np; t0=time.time()
import bpy, rend, yrsa
from mathutils import Vector
from PIL import Image
K=yrsa.K; a=sys.argv; tag=a[1]; q=float(a[2]); o=dict(x.split('=') if '=' in x else (x,True) for x in a[3:]); S=float(o.get('s',1.6)); spp=int(o.get('spp',16))
P=yrsa.make(q,o['parts'].split(',') if 'parts' in o else None,hands='game' if 'game' in o else 'sheet',cloak_on='cloak' in o,head='head' in o,helm='helm' in o)
if 'pose' in o: import yrig; P=yrig.posed(P,o['pose'])
print('built',round(time.time()-t0,1),sum(len(p.f)*(2 if p.f.shape[1]==4 else 1) for p in P)//1000,'k tris'); bpy.ops.wm.read_factory_settings(use_empty=True)
rend.build(P,team=(.018,.034,.060) if 'red' not in o else (.12,.012,.01)); sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; rend.sky(w); w.node_tree.nodes['Background'].inputs[1].default_value=float(o.get('sky',1.0))
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.max_bounces=2; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; sc.render.use_persistent_data=True; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=50
VW=dict(front=(0,0,yrsa.FRONT,(20,15,500,915)),side=(90,0,yrsa.XS0,(500,15,720,915)),back=(180,0,yrsa.BACK,(730,15,1200,915)),q35=(38,8,250,(0,15,500,915)),q215=(215,10,250,(0,15,500,915)),sidein=(-90,0,yrsa.XS0,(500,15,720,915)),game=(30,50,250,(0,15,500,915)),gameb=(200,50,250,(0,15,500,915)))
def lamps(yaw):
    for x in [x for x in bpy.data.objects if x.type=='LIGHT']: bpy.data.objects.remove(x)
    for az,el,size,e,col in ((30,50,2.2,150,(1,.95,.88)),(-50,25,3,45,(.85,.92,1)),(150,45,2,70,(.9,.95,1)),(-140,40,2,60,(1,.93,.85))):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; rend.fixn(l); x=bpy.data.objects.new('l',l); sc.collection.objects.link(x); r,h=math.radians(yaw+az),math.radians(el); T=Vector((0,0,1)); p=T+Vector((math.cos(r)*math.cos(h),math.sin(r)*math.cos(h),math.sin(h)))*4; x.location=p; x.rotation_euler=(T-p).to_track_quat('-Z','Y').to_euler()
sh=Image.open('sheet.png').convert('RGB'); out=[]
for vn in o.get('v','front,side,back').split(','):
    yaw,el,xc,reg=VW[vn]; reg=tuple(float(z) for z in o['r'].split(',')) if 'r' in o else reg; x0,y0,x1,y1=reg; lamps(yaw); r,h=math.radians(yaw),math.radians(el); D=Vector((math.cos(r)*math.cos(h),math.sin(r)*math.cos(h),math.sin(h))); right=Vector((-math.sin(r),math.cos(r),0)); up=D.cross(right)
    W,H=int((x1-x0)*S),int((y1-y0)*S); piv=Vector((0,0,(910-(465 if el else 0))*K if el else 0)); ctr=piv+right*(((x0+x1)/2-xc)*K)+up*(((465 if el else 910)-(y0+y1)/2)*K); cam.location=ctr+D*8; cam.rotation_euler=(-D).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=max(W,H)/S*K
    sc.render.resolution_x,sc.render.resolution_y=W,H; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; f=os.path.abspath(f's_{tag}_{vn}.png'); sc.render.filepath=f; t=time.time(); bpy.ops.render.render(write_still=True); im=Image.open(f); bg=Image.new('RGB',im.size,(103,102,102)); bg.paste(im,(0,0),im); print(vn,round(time.time()-t,1),flush=True)
    if not el and yaw in (0,90,180) and 'solo' not in o: out.append(sh.crop([int(z) for z in reg]).resize((W,H),3))
    out.append(bg)
    if vn in ('front','side','back') and 'r' not in o:
        m=np.load('masks.npz')[vn][int(y0):int(y1),int(x0):int(x1)]; g=np.asarray(im.split()[3].resize((m.shape[1],m.shape[0]),Image.BOX))>127; k=slice(0,890); m,g=m[k],g[k]; print(vn,'IoU',round((m&g).sum()/(m|g).sum(),3),'missing',round((m&~g).sum()/m.sum(),3),'too much',round((g&~m).sum()/m.sum(),3)); Image.fromarray(np.dstack([m*255,g*255,(m&g)*255]).astype('u1')).save(f'sil_{vn}.png')
T=Image.new('RGB',(sum(i.width for i in out),max(i.height for i in out)),(60,60,60)); x=0
for i in out: T.paste(i,(x,0)); x+=i.width
T.save(f'c_{tag}.jpg',quality=90); print('total',round(time.time()-t0,1),T.size)
