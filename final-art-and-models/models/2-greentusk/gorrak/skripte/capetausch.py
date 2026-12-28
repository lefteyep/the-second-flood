"""capetausch.py : new cape shape, paint taken over from the already painted cape (nearest painted points)"""
import pickle,numpy as np; from scipy.spatial import cKDTree
P=pickle.load(open('/root/w/painted_g_roh.pkl','rb')); N=sum((pickle.load(open(f'gorrak/{k}.pkl','rb')) for k in('cape','cape2')),[])
A=[p for p in P if p.name in('cape','capelang')]; V=np.concatenate([p.v for p in A]); T=cKDTree(V); Q={k:np.concatenate([getattr(p,k) for p in A]) for k in('col','rough','metal','team','glow')}
print([(p.name,len(p.v)) for p in A],[(p.name,len(p.v)) for p in N])
for p in N:
    d,i=T.query(p.v,4,workers=4); w=1/(d+.0008)**2; w/=w.sum(1,keepdims=True)
    for k,a in Q.items(): setattr(p,k,np.einsum('ij,ij...->i...',w,a[i]))
i0=P.index(A[0]); R=[p for p in P if p not in A]; pickle.dump(N+R,open('/root/w/painted_g_roh2.pkl','wb'),4)
