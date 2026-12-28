"""game sizes, UV and textures of the head. python3 s_paket.py"""
import sys; sys.path[:0]=['/root/w','/root/s2']; import bpy,numpy as np,cv2; from scipy.spatial import cKDTree; from s_form import rauschen,f32
D=dict(np.load('aus/kopf_detail.npz')); T=('schaedel','kiefer','zahn_o','zahn_u','rachen','wachs'); JO=dict(schaedel='head',kiefer='jaw',zahn_o='head',zahn_u='jaw',rachen='head',wachs='head')
ZI=((7000,2300,1450,1250,240,1800),(2300,900,520,440,110,640),(850,380,200,170,60,260),(330,150,70,60,30,90)); FULL=(130000,38000,16000,14000,2400,20000)
bpy.ops.wm.read_factory_settings(use_empty=True)
def neu(n,v,f): m=bpy.data.meshes.new(n); m.from_pydata(v.tolist(),[],f.tolist()); m.update(); o=bpy.data.objects.new(n,m); bpy.context.scene.collection.objects.link(o); return o
def weniger(o,ziel):
    n=len(o.data.polygons)
    if n<=ziel: return o
    m=o.modifiers.new('d','DECIMATE'); m.ratio=ziel/n; m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q=bpy.data.objects.new(o.name+'_',me); bpy.context.scene.collection.objects.link(q); o.modifiers.clear(); return q
def lesen(o,uv=True):
    me=o.data; me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',f); l=np.empty(len(f),int); me.loop_triangles.foreach_get('loops',l); v=np.empty(len(me.vertices)*3,f32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); f=f.reshape(-1,3)
    if not uv: return v,f
    u=np.empty(len(me.loops)*2,f32); me.uv_layers[0].data.foreach_get('uv',u); u=u.reshape(-1,2)[l]; return v,f,u.reshape(-1,3,2)
KT={k:cKDTree(D[k+'_v']) for k in T}
def vonfein(k,p,was,n=4): q,i=KT[k].query(p,k=n); w=1/(q+1e-5); w/=w.sum(1,keepdims=True); return [(D[k+'_'+a][i]*(w[...,None] if D[k+'_'+a].ndim>1 else w)).sum(1) for a in was]
un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def weich(k,v): return un(vonfein(k,v,('n',),12)[0]).astype(f32)
# full version with colour per point
voll={}; ob={}
for k,z in zip(T,FULL): o=weniger(neu(k,D[k+'_v'],D[k+'_f']),z); ob[k]=o; v,f=lesen(o,False); c,ao,ro=vonfein(k,v,('c','o','r'),3); voll.update({k+'_v':v,k+'_f':f.astype(np.int32),k+'_n':weich(k,v),k+'_c':c.astype(f32),k+'_ao':ao.astype(f32),k+'_rauheit':ro.astype(f32)})
# finest game level, unwrapped together
L0={k:weniger(ob[k],z) for k,z in zip(T,ZI[0])}; bpy.ops.object.select_all(action='DESELECT')
for k,o in L0.items(): o.data.uv_layers.new(name='UV'); o.select_set(True)
bpy.context.view_layer.objects.active=L0['schaedel']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(62),island_margin=.003,area_weight=.2); 
bpy.ops.object.mode_set(mode='OBJECT')
def paket(objs):
    o={}
    for k,ob_ in objs.items():
        v,f,u=lesen(ob_); key=np.c_[f.ravel(),np.round(u.reshape(-1,2)*8192)].astype(int); uq,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=f.ravel()[ix]; o.update({k+'_v':v[vi],k+'_f':iv.reshape(-1,3).astype(np.int32),k+'_uv':u.reshape(-1,2)[ix],k+'_n':weich(k,v)[vi]})
    return o
lv=[paket(L0)]
for zi in ZI[1:]: lv.append(paket({k:weniger(L0[k],z) for k,z in zip(T,zi)}))
def tang(o,k):
    v,f,u=o[k+'_v'],o[k+'_f'],o[k+'_uv']; e1,e2=v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]; a,b=u[f[:,1]]-u[f[:,0]],u[f[:,2]]-u[f[:,0]]; de=a[:,0]*b[:,1]-a[:,1]*b[:,0]; r=np.where(np.abs(de)<1e-12,0,np.sign(de))[:,None]; t=(e1*b[:,1:]-e2*a[:,1:])*r; s=np.sign(de); ac=np.stack([sum(np.bincount(f[:,i],t[:,j],len(v)) for i in range(3)) for j in range(3)],1); h=np.sign(sum(np.bincount(f[:,i],s,len(v)) for i in range(3))+1e-9); n=o[k+'_n']; t=un(ac-n*(ac*n).sum(1,keepdims=True)); return t,h
G=2048; C=np.zeros((G,G,3),f32); NM=np.zeros((G,G,3),f32); OM=np.zeros((G,G,3),f32); MA=np.zeros((G,G),np.uint8); o=lv[0]
for k in T:
    v,f,u,n=[o[k+'_'+a] for a in('v','f','uv','n')]; t,h=tang(o,k); id_=np.full((G,G),-1,np.int32); P=np.c_[u[:,0]*G-.5,(1-u[:,1])*G-.5]
    for i,tr in enumerate(P[f]): cv2.fillConvexPoly(id_,np.round(tr*16).astype(np.int32),i,shift=4)
    y,x=np.nonzero(id_>=0); i=id_[y,x]; a,b,c=[P[f[i,j]] for j in range(3)]; q=np.c_[x,y]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); w1=((q[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(q[:,1]-a[:,1]))/d; w2=((b[:,0]-a[:,0])*(q[:,1]-a[:,1])-(q[:,0]-a[:,0])*(b[:,1]-a[:,1]))/d; w=np.clip(np.nan_to_num(np.c_[1-w1-w2,w1,w2]),0,1); w/=w.sum(1,keepdims=True); ip=lambda A:(A[f[i]]*w[...,None]).sum(1)
    p=ip(v); N=un(ip(n)); Te=ip(t); Te=un(Te-N*(Te*N).sum(1,keepdims=True)); Bi=np.cross(N,Te)*h[f[i,0]][:,None]; c_,n_,o_,r_=vonfein(k,p,('c','n','o','r'),4)
    if k in('schaedel','kiefer'): e=rauschen(p*100,4.5,40,2); e2=rauschen(p*100,1.8,41,3); c_=c_*(1+.09*e+.10*e2)[:,None]; r_=r_+.05*e
    n_=un(n_); C[y,x]=c_; NM[y,x]=np.c_[(n_*Te).sum(1),(n_*Bi).sum(1),np.clip((n_*N).sum(1),.15,1)]; OM[y,x]=np.c_[o_,r_,o_*0]; MA[y,x]=1
from scipy.ndimage import distance_transform_edt
_,(iy,ix)=distance_transform_edt(MA==0,return_indices=True); C,NM,OM=C[iy,ix],un(NM[iy,ix]),OM[iy,ix]; print('texture filled',MA.mean().round(2))
sr=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
for n,a in(('C',sr(C)),('N',NM*.5+.5),('O',OM)): cv2.imwrite(f'aus/T_SelkaKopf_{n}.png',(a.clip(0,1)*255+.5).astype(np.uint8)[...,::-1])
jt=lambda o:np.array([f'{k}:{JO.get(k,"head")}' for k in sorted({a[:-2] for a in o if a.endswith('_v')})])
for i,o in enumerate([voll]+lv):
    o.update(np.load(f'aus/haar_{i}.npz')); n={k[:-2]:len(o[k]) for k in o if k.endswith('_f')}; o['joints']=jt(o); np.savez_compressed('aus/kopf_'+('voll' if i==0 else str(i-1))+'.npz',**o); print(i,sum(n.values()),n,flush=True)
