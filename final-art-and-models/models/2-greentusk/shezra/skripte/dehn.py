"""stretch of the cloth over all movements: how many edges get longer than 3x, 6x"""
import sys,pickle,json,numpy as np
import game_shezra as g,egame,fig2glb as f2
P=pickle.load(open('/tmp/tuch.pkl','rb')); b=json.load(open('/root/w/sh/bew/out/shezra.json')); D=np.fromfile('/root/w/sh/bew/out/shezra.bin','<f4').reshape(-1,30,3,4).astype(float); ix=[g.R.names.index(n) for n in b['names']]; assert ix==list(range(30)); C=np.array(f2.C,float)
fr=[]
for c in b['clips']: fr+=[(c['name'],c['start']+int(i)) for i in np.linspace(0,c['frames']-1,6)]
def pose(p,W,M): T=np.einsum('nb,bij->nij',W,M); q=(p.v*[1,-1,1])@C.T; return np.einsum('nij,nj->ni',T[...,:3],q)+T[...,3]
def edges(p): e=np.concatenate([p.f[:,:2],p.f[:,1:]]); return e[::3]
if __name__=='__main__':
    from scipy.spatial import cKDTree
    for p in P:
        W=egame.weights(p,g.R,g.special); rng=np.random.default_rng(1)
        # pairs about 6 units apart on the cloth: neighbour through the mesh, coarser than its edges
        t=cKDTree(p.v); i=rng.choice(len(p.v),12000,False); d,j=t.query(p.v[i],k=24,distance_upper_bound=.012); ok=np.isfinite(d[:,-1]); i=i[ok]; j=j[ok,-1]; d=d[ok,-1]; bad=[]
        w=W[np.r_[i,j]]; q=p.copy(p.v[np.r_[i,j]]); 
        for n,f in fr: V=pose(q,w,D[f]); s=np.linalg.norm(V[:len(i)]-V[len(i):],axis=1)/d; bad.append((float(s.max()),int((s>4).sum()),n,f)); 
        bad.sort(reverse=True); print(p.name,[(round(a,1),n,c,f) for a,n,c,f in bad[:7]])
        f=bad[0][3]; V=pose(q,w,D[f]); s=np.linalg.norm(V[:len(i)]-V[len(i):],axis=1)/d; m=s>4; print('  where (sheet units) p10/50/90',np.round(np.percentile(p.v[i[m]]/g.K,[10,50,90],axis=0)).tolist() if m.any() else '-')
