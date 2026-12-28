"""python sicht.py mod out.png mode [parts]: mode sheet = four views beside the sheet; or close: d;centre;width[/...]"""
import sys,importlib,bpy,numpy as np,rend
from bk import *
from mathutils import Vector,Matrix
M=importlib.import_module(sys.argv[1]); TEAM=hexc('#8f1f1c')
def scene(P):
    bpy.ops.wm.read_factory_settings(use_empty=True); rend.build(P,TEAM*1.0); s=bpy.context.scene; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=int(__import__('os').environ.get('SPP','20')); s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.render.use_persistent_data=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; rend.sky(w); w.node_tree.nodes['Background'].inputs[1].default_value=.95
    l=bpy.data.lights.new('l','SUN'); l.energy=2.5; l.angle=.35; l.color=(1,.93,.84); rend.fixn(l); o=bpy.data.objects.new('l',l); s.collection.objects.link(o)
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; c.data.clip_end=50; return s,c
def shot(s,c,d,cen,w,h,sc=1.):
    d=nrm(A(*d)); up=A(0,0,1.) if abs(d[2])<.98 else A(1.,0,0); r=nrm(np.cross(up,d)); u=np.cross(d,r); s.render.resolution_x=int(w*sc); s.render.resolution_y=int(h*sc); c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w*K; c.location=Vector(np.asarray(cen)*K+d*8); c.rotation_euler=Matrix((r,u,d)).transposed().to_euler(); o=bpy.data.objects['l']; o.rotation_euler=Vector(d*.9+u*1.2-r*.8).to_track_quat('Z','Y').to_euler()
    s.render.filepath='/tmp/s%d.png'%__import__('os').getpid(); bpy.ops.render.render(write_still=True); return Image.open(s.render.filepath).convert('RGBA').copy()
def tier(s):
    if not isinstance(getattr(M,'G',None),dict) or __import__('os').environ.get('OHNE'): return
    z=np.load('ox_ruhe.npz'); P=(z['P']-A(-.13,0,1.685))*M.G['skal']/M.G['sc']+A(0,0,M.ZS*K); me=bpy.data.meshes.new('ox'); me.from_pydata(P.tolist(),[],z['F'].tolist()); o=bpy.data.objects.new('ox',me); s.collection.objects.link(o); m=bpy.data.materials.new('ox'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.10,.09,.08,1); me.materials.append(m)
if __name__=='__main__':
    P=M.load([k for k in sys.argv[4:]] or None); mode=sys.argv[3]; s,c=scene(P); tier(s)
    if mode=='sheet':
        sp=[p for p in P if p.bone=='itemR']; P=[p for p in P if p.bone!='itemR']; s,c=scene(P); H=870; z=M.ROW-(M.TOPR+H/2)
        L=[shot(s,c,(1,0,0),(0,0,z),M.WF,H),shot(s,c,(0,1,0),(0,0,z),M.WS,H),shot(s,c,(-1,0,0),(0,0,z),M.WF,H),shot(s,c,(np.cos(.87),0,np.sin(.87)),(0,0,400),M.WF,H)]
        sh=Image.open(M.SHEET).convert('RGB'); im=Image.new('RGB',(sum(a.width for a in L),2*H),(110,)*3); x=0
        for a,cx in zip(L,M.CX): im.paste(a,(x,0),a); im.paste(sh.crop((cx-a.width//2,M.TOPR,cx+a.width//2,M.TOPR+H)),(x,H)); x+=a.width
        im.save(sys.argv[2])
    else:
        f=lambda t:[float(x) for x in t.split(',')]; L=[]
        for q in mode.split('/'): d,ce,w=q.split(';'); L.append(shot(s,c,f(d),f(ce),float(w),float(w),900/float(w)))
        im=Image.new('RGB',(900*len(L),900),(110,)*3); [im.paste(a,(900*i,0),a) for i,a in enumerate(L)]; im.save(sys.argv[1+1])
