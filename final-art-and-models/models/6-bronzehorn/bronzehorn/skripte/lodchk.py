import sys,json,struct,numpy as np
from scipy.spatial import cKDTree
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,t,a['count']*c,o).reshape(-1,c)
L=[]
for m in j['meshes']:
    p=m['primitives'][0]; P=acc(p['attributes']['POSITION']).astype(float); F=acc(p['indices']).reshape(-1,3); r=np.random.default_rng(0).dirichlet([1,1,1],(6,len(F))); L.append(np.concatenate([(P[F]*q[:,:,None]).sum(1) for q in r]+[P]))
for k in range(1,len(L)):
    d,_=cKDTree(L[k]).query(L[0]); i=np.argsort(-d)[:4000]; print(k,'max mm',round(d.max()*1000),'99.9%',round(np.percentile(d,99.9)*1000),'spots',np.unique(np.round(L[0][i][::200],1),axis=0)[:8].tolist())
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as pl
f,a=pl.subplots(1,4,figsize=(16,6))
for q,(k,u) in zip(a,((0,2),(2,2),(0,0),(2,0))): 
    D=L[k]; c=cKDTree(L[2]).query(D)[0] if k==0 else 0*D[:,0]; s=slice(None,None,7 if k==0 else 1); q.scatter(D[s,u],D[s,1],s=.3,c=c[s],cmap='jet',vmax=.2); q.set_aspect('equal'); q.set_title(f'{k} {"xyz"[u]}')
pl.savefig('/tmp/l.png',dpi=70)
