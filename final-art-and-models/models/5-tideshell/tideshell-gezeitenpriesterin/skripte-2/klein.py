import pickle,numpy as np,pbau as b,egame,fast_simplification as fs
from scipy.spatial import cKDTree
P=b.parts(); n=sum(len(p.f) for p in P); print('Teile',len(P),'Flaechen',n); o=[]
for p in P:
    W=egame.weights(p,b.R,b.special); f=np.asarray(p.f); f=np.r_[f[:,:3],f[:,[0,2,3]]] if f.shape[1]==4 else f
    want=max(60,len(f)*600000//(2*n)); r=1-want/len(f)
    if r>.05: v,g=fs.simplify(np.asarray(p.v,'f'),f.astype('i4'),target_reduction=min(r,.995))
    else: v,g=p.v,f
    if len(v)<4: continue
    i=cKDTree(p.v).query(v,workers=-1)[1]; q=dict(name=p.name,v=np.asarray(v,float),f=np.asarray(g),W=W[i].astype('f'))
    for a in('col','rough','metal','team','glow'):
        x=np.asarray(getattr(p,a)); q[a]=x[i] if x.ndim and len(x)==len(p.v) else x
    o.append(q)
pickle.dump(o,open('klein.pkl','wb')); print(sum(len(q['f']) for q in o))
