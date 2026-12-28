"""verdeckt.py in.glb out.bin : triangles of LOD0 that lie closely under another part moving with the same joints (skin and cloth under a collar).
The lighter levels leave them out (stufen.mjs, HID=out.bin); otherwise they come through the simplified fur as dark and red spots."""
import sys,json,struct,numpy as np
import bpy
from mathutils.bvhtree import BVHTree
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def A(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5121:'u1',5123:'<u2'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
q=j['meshes'][0]['primitives'][0]; at=q['attributes']; P,N,U,Jn,W=[A(at[x]) for x in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]; F=A(q['indices']).reshape(-1,3).astype(int)
nb=int(Jn.max())+1; D=np.zeros((len(P),nb),np.float32); [np.add.at(D,(np.arange(len(P)),Jn[:,i].astype(int)),W[:,i]) for i in range(4)]
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
w_=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel()[F]; k_=connected_components(coo_matrix((np.ones(2*len(F)),(np.r_[w_[:,0],w_[:,1]],np.r_[w_[:,1],w_[:,2]])),shape=(len(P),)*2),directed=False)[1][w_[:,0]]
# single locks (small pieces) neither hide anything nor count as hidden
solid=np.nonzero(np.bincount(k_)[k_]>60)[0]; Fs=F[solid]; T=BVHTree.FromPolygons(P.tolist(),Fs.tolist()); C=P[Fs].mean(1); M=N[Fs].sum(1); M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-9; WD=D[Fs].mean(1); H=float(P[:,1].max()-P[:,1].min()); weit=float(sys.argv[3]) if len(sys.argv)>3 else .075
rg=np.random.default_rng(2); R=rg.normal(size=(9,3)); R/=np.linalg.norm(R,axis=1,keepdims=True); hid=np.zeros(len(Fs),bool)
TIEF=float(__import__('os').environ.get('AB','-9'))      # AB=1.35: nothing below that height counts as hidden (a coat that swings away from the gear on it)
for i in range(len(Fs)):
    if C[i][1]<TIEF: continue
    m=M[i]; c=C[i]+m*.0015; ok=True
    for k in range(9):
        d=m if k==0 else m*1.15+R[k]; h=T.ray_cast(c.tolist(),d.tolist(),weit*(1 if k==0 else 1.8))
        if h[2] is None or np.minimum(WD[i],WD[h[2]]).sum()<.55: ok=False; break
    hid[i]=ok
solid[hid].astype('<u4').tofile(sys.argv[2]); print(sys.argv[1],'hidden',int(hid.sum()),'of',len(Fs))
