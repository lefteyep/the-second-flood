"""contact sheet of a movement on the light mesh.  python zeig.py NAME OUT.jpg yaw el clip:f,f,f ...   env H height, W width px"""
import sys,os,json; sys.path.insert(0,'/root/v/r'); sys.path.insert(0,'/root/v/s'); import bpy,numpy as np,cv2,rend
from sehen import lade
N,out,yaw,el=sys.argv[1:5]; B=json.load(open(os.environ.get('BANK','/root/v/anim/un/out/varga.json'))); D=np.memmap(os.environ.get('BANK','/root/v/anim/un/out/varga.json')[:-4]+'bin','<f4','r').reshape(-1,B['joints'],3,4); G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
d=np.load(N+'.npz'); P=d['P']; W=d['W']; nn=d['N']; Wn=int(os.environ.get('W','380')); hh=float(os.environ.get('H','3.4')); bpy.ops.wm.read_factory_settings(use_empty=True); 
import sehen; small=os.environ.get('SM','1')=='1'
if small:      # quarter textures are enough here
    _l=np.load
    def ld(f,*a,**k): x=_l(f,*a,**k); return x[::8,::8] if isinstance(x,np.ndarray) and x.ndim==3 and x.shape[0]>2000 else x
    np.load=ld
ob=lade(N); rend.studio(); bpy.context.scene.cycles.samples=int(os.environ.get('SPP','6')); rows=[]
for a in sys.argv[5:]:
    c,fr=a.split(':'); c=[x for x in B['clips'] if x['name']==c][0]; r=[]
    for f in fr.split(','):
        f=int(round(float(f)*(c['frames']-1))) if '.' in f else int(f); M=D[c['start']+min(f,c['frames']-1)].astype('f8'); R=np.einsum('ba,jbc,cd->jad',G,M[:,:,:3],G); T=M[:,:,3]@G; Q=np.einsum('vj,jab,vb->va',W,R,P,optimize=True)+W@T; ob.data.vertices.foreach_set('co',Q.astype('f').ravel()); nq=np.einsum('vj,jab,vb->va',W,R,nn,optimize=True); ob.data.normals_split_custom_set_from_vertices((nq/np.linalg.norm(nq,axis=1,keepdims=True)).tolist()); ob.data.update(); cx=float(Q[:,0].mean()) if not os.environ.get('CX') else float(os.environ['CX'])
        o=f'/tmp/z_{os.getpid()}.png'; rend.shot(o,float(yaw),z=float(os.environ.get('ZC','1.1')),h=hh,el=float(el),res=(Wn,int(os.environ.get('HP','420'))),tgt=(cx*.6,0.)); im=cv2.imread(o); cv2.putText(im,f"{c['name']} {f}",(6,16),0,.45,(255,255,255),1); r.append(im)
    rows.append(np.hstack(r))
w=max(r.shape[1] for r in rows); cv2.imwrite(out,np.vstack([cv2.copyMakeBorder(r,0,0,0,w-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]),[1,88])
