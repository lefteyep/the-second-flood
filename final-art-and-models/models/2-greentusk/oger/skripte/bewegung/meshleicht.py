import sys,json,numpy as np; sys.path[0]='/root/o'; import game_oger as g, fast_simplification as fs
from egame import weights
C=np.array([[0,1,0],[0,0,1],[1,0,0.]]); VV=[]; JJ=[]; WW=[]; FF=[]; n0=0; names=g.R.names
for p in g.make(1):
    if p.name in('rivet','stud','eye','tooth','band'): continue
    f=p.f; f=np.r_[f[:,:3],f[:,[0,2,3]]] if f.shape[1]==4 else f; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    if p.name=='mane': k=len(p.v); sel=np.random.default_rng(1).permutation(len(f)//200)[:260]; continue
    goal={'body':5000,'arm':2600,'head':2200,'cape':3500,'loinF':1200,'loinB':1200,'unterfell':1500,'kamin':1200,'amboss':700,'haft':200}.get(p.name,500)
    v,f=fs.simplify(p.v.astype('f4'),f.astype('i4'),target_reduction=max(0,1-goal/len(f))) if len(f)>goal else (p.v,f); q=p.copy(v.astype(float)); W=weights(q,g.R,g.special); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); VV.append(v@C.T); JJ.append(np.where(w>0,o,0)); WW.append(w); FF.append(f+n0); n0+=len(v)
P=np.concatenate(VV); J=np.concatenate(JJ); W=np.concatenate(WW); Hg=np.array([g.R.head[b] for b in names])@C.T; I=np.tile(np.eye(4),(len(Hg),1,1)); I[:,3,:3]=-Hg; il=names.index('itemL')
V=np.vstack([np.c_[P,J,W],np.r_[Hg[names.index('foreL')],il,0,0,0,1,0,0,0]]); json.dump(dict(v=V.tolist(),ib=I.ravel().tolist()),open('/root/o/bew/mesh.json','w')); np.savez('/root/o/bew/mesh.npz',P=P,J=J,W=W,F=np.concatenate(FF)); print(len(P),sum(map(len,FF)),P.min(0),P.max(0))
