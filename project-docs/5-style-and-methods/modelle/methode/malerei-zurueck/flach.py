"""python flach.py : evenly lit orthographic sheets of the figure for painting over (no sun, no cast shadow, no gloss) with masks and cameras.
Blatt 1: body without shield, sword, cape. Blatt 2: cape, shield, sword."""
from ek import *
import sys,json,bpy,view,rend,game,math,os
from mathutils import Vector
from PIL import Image
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); W,H=1672,941; BG=128; Q=float(os.environ.get('Q','.5')); P=game.make(Q)
G2=lambda p:p.name in('mantle','shield','blade','guard','grip') or str(p.bone).startswith('item')
body=[p for p in P if not G2(p)]; cape=[p for p in P if p.name=='mantle']; sh=[p for p in P if str(p.bone)=='itemL']; sw=[p for p in P if str(p.bone)=='itemR']
print({n:sorted({p.name for p in L}) for n,L in (('body',body),('cape',cape),('shield',sh),('sword',sw))})
def scene(L):
    rend_=view.setup.__globals__; bpy.ops.wm.read_factory_settings(use_empty=True)
    for p in L: t=p.team[:,None]; p.col0=p.col.copy(); p.team0=p.team.copy(); p.col=p.col*(1-t+t*view.TEAM); p.team=0*p.team; p.m0=p.metal.copy(); p.r0=p.rough.copy(); p.metal=0*p.metal; p.rough=0*p.rough+1.; p.g0=p.glow; p.glow=0*p.rough
    rend.build(L); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.15
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value=0
    s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera=c; c.data.type='ORTHO'; return s,c
def sheet_(views,name,gap=14):
    """views: [(label, parts, camera direction, up)]; every view gets the same scale"""
    dims=[]
    for lb,L,d,up in views:
        d=nrm(A(*d)); r=nrm(np.cross(A(*up),d)); u=np.cross(d,r); V=np.concatenate([p.v for p in L]); a,b=V@r,V@u; dims.append((r,u,d,a.min(),a.max(),b.min(),b.max()))
    S=min((W-gap*(len(views)+1))/sum(q[4]-q[3] for q in dims),(H-2*gap)/max(q[6]-q[5] for q in dims)); im=Image.new('RGB',(W,H),(BG,)*3); ma=Image.new('L',(W,H),0); x=(W-S*sum(q[4]-q[3] for q in dims)-gap*(len(views)-1))/2; cams=[]; last=None
    for (lb,L,_,_),(r,u,d,a0,a1,b0,b1) in zip(views,dims):
        if last is not L: s,c=scene(L); last=L
        else: pass
        w,h=int(np.ceil((a1-a0)*S))+4,int(np.ceil((b1-b0)*S))+4; ca,cb=(a0+a1)/2,(b0+b1)/2; X=int(round(x-2)); Y=(H-h)//2; s.render.resolution_x,s.render.resolution_y=w,h; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w/S; c.location=Vector(r*ca+u*cb+d*6); from mathutils import Matrix; c.rotation_euler=Matrix((r,u,d)).transposed().to_euler(); f='/root/w/_fl.png'; s.render.filepath=f; bpy.ops.render.render(write_still=True)
        t=Image.open(f).convert('RGBA'); im.paste(t.convert('RGB'),(X,Y),t.getchannel('A')); ma.paste(t.getchannel('A').point(lambda v:255 if v>127 else 0),(X,Y)); cams.append(dict(name=lb,rechts=list(r),hoch=list(u),blick=list(d),px_je_m=S,mitte_px=[X+w/2,Y+h/2],mitte_m=[ca,cb],kasten=[X,Y,X+w,Y+h])); x+=(a1-a0)*S+gap
        if views[-1][0]!=lb and views[[v[0] for v in views].index(lb)+1][1] is not L:
            for p in L: p.col=p.col0; p.team=p.team0; p.metal=p.m0; p.rough=p.r0; p.glow=p.g0
    im.save(f'{OUT}/{name}.png'); ma.save(f'{OUT}/{name}-maske.png'); json.dump(cams,open(f'{OUT}/{name}-kameras.json','w'),indent=1); print(name,'scale',round(S,1))
Z=(0,0,1); q_=2**-.5; ONLY=os.environ.get('BLATT','123')
if '3' in ONLY: sheet_([('schraeg-vorn',body,(q_,0,q_),Z),('schraeg-hinten',body,(-q_,0,q_),Z),('schraeg-links',body,(0,q_,q_),Z),('schraeg-rechts',body,(0,-q_,q_),Z)],'blatt3-schraeg-von-oben')
if '1' in ONLY: sheet_([('vorn',body,(1,0,0),Z),('hinten',body,(-1,0,0),Z),('links',body,(0,1,0),Z),('rechts',body,(0,-1,0),Z)],'blatt1-koerper')
import foot
nS=nrm(A(math.cos(math.radians(56)),math.sin(math.radians(56)),0)); ax=nrm(foot.SWA); f_=nrm(A(.55,.70,.45)-ax*(A(.55,.70,.45)@ax))
if '2' in ONLY: sheet_([('schild-vorn',sh,nS,Z),('schild-innen',sh,-nS,Z),('schwert-a',sw,f_,-ax),('schwert-b',sw,-f_,-ax)],'blatt2-schild-schwert',24)
