import pickle,numpy as np,tide
from scipy.spatial import cKDTree
K=tide.K; f='cache/arms.pkl'; P=pickle.load(open(f,'rb')); 
for n in 'LR':
    v=[p for p in P if p.name=='vambrace' and p.bone=='fore'+n][0]; N=np.nan_to_num(v.normals()); c=v.v.mean(0); ax=np.array([(tide.armpts(1 if n=='L' else -1)[i][0]) for i in(3,5)])*K; d=ax[1]-ax[0]; t=((v.v-ax[0])@d)/(d@d); rad=v.v-(ax[0]+t[:,None]*d); o=(rad*N).sum(1)>.4*np.linalg.norm(rad,axis=1); T=cKDTree(v.v[o]); No=N[o]; Vo=v.v[o]
    for p in P:
        if p.name in('sleeve','strap') and p.bone=='fore'+n:
            for _ in range(3):
                dd,i=T.query(p.v,distance_upper_bound=9*K); ok=np.isfinite(dd); i=np.where(ok,i,0); h=((p.v-Vo[i])*No[i]).sum(1); lat=np.sqrt(np.maximum(dd**2-h**2,0)); m=ok&(h>-2.5*K)&(lat<1.6*K); p.v[m]-=No[i][m]*(h[m]+2.6*K)[:,None]; print(p.name,m.sum())
pickle.dump(P,open(f,'wb'))
