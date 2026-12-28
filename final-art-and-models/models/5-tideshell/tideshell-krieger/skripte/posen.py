"""python posen.py out.png yaw el clip:frame ... : light sculpt (every part thinned) in poses of the bank, sun light"""
import sys,json,numpy as np,bpy,rend,math,pickle,os
from ek import *; import tide,egame,game_tide as g
from mathutils import Matrix,Vector
from PIL import Image
D=np.fromfile('/root/w/mv/out/tide.bin','<f4').reshape(-1,27,3,4); J=json.load(open('/root/w/mv/out/tide.json')); G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
f='/root/w/light.pkl'
if not os.path.exists(f):
    P=[p for p in tide.load() if p.name not in('ring','rivet')]; out=[]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import red; from scipy.spatial import cKDTree
    for p in P:
        v,t=red.reduce(p.v,p.f,max(300,min(9000,len(p.f)*.04))); c=(p.col*(1-p.team[:,None])+p.col*p.team[:,None]*hexc('#0f7f68')/.27)[cKDTree(p.v).query(v)[1]]; q=p.copy(v); out.append((v,t,c,egame.weights(q,g.R,g.special)))
    pickle.dump(out,open(f,'wb'))
L=pickle.load(open(f,'rb')); V=np.concatenate([a[0] for a in L]); W=np.concatenate([a[3] for a in L]); C=np.concatenate([a[2] for a in L]); o=0; F=[]
for a in L: F.append(a[1]+o); o+=len(a[0])
F=np.concatenate(F); ya,el=float(sys.argv[2]),math.radians(float(sys.argv[3])); I=[]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); su.data.energy=3.2; su.rotation_euler=(math.radians(40),0,math.radians(120)); s.collection.objects.link(su); m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='C'; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.8; nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=s.render.resolution_y=420
n=len(sys.argv)-4; cols=min(n,6)
for k,q in enumerate(sys.argv[4:]):
    cl,fr=q.split(':'); c=[c for c in J['clips'] if c['name']==cl][0]; M=D[c['start']+int(round(float(fr)*(c['frames']-1)))]; R=G.T@M[:,:,:3]@G; T=M[:,:,3]@G; X=np.einsum('nb,bij,nj->ni',W,R,V)+W@T
    me=egame.mesh('x',X,F,{'C':np.c_[C,np.ones(len(C))]}); me.materials.append(m); ob=egame.obj('x',me); fl=egame.obj('fl',egame.mesh('fl',np.array([[-4,-4,0],[4,-4,0],[4,4,0],[-4,4,0.]]),np.array([[0,1,2,3]]),{'C':np.tile([.16,.15,.14,1],(4,1))})); fl.data.materials.append(m)
    ca=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(ca); s.camera=ca; ca.data.lens=105; y=math.radians(ya); d=Vector((math.cos(y)*math.cos(el),math.sin(y)*math.cos(el),math.sin(el))); ca.location=Vector((.25,0,1.0 if cl!='death' else .5))+d*6.6; ca.rotation_euler=d.to_track_quat('Z','Y').to_euler(); s.render.filepath='/root/w/_p.png'; bpy.ops.render.render(write_still=True); I.append(Image.open('/root/w/_p.png').convert('RGB')); [bpy.data.objects.remove(x) for x in(ob,fl,ca)]
im=Image.new('RGB',(420*cols,420*((n+cols-1)//cols))); [im.paste(q,(420*(i%cols),420*(i//cols))) for i,q in enumerate(I)]; im.save(sys.argv[1])
