"""runde3.py : roh5 -> roh6 after the outside critique: new layered cloak, flat torn shoulder iron, glowing door, swept-back mane; paint of the old parts carried over"""
import pickle,numpy as np; from scipy.spatial import cKDTree
OLD='cape cape2 body arms claws head face helm cloth anvil shard hatch bracers cleaver chains hair'.split(); W='/root/w/'
P=pickle.load(open(W+'painted_g_roh5.pkl','rb')); O=sum((pickle.load(open(f'gorrak_frozen/{k}.pkl','rb')) for k in OLD),[]); L=lambda *k:sum((pickle.load(open(f'gorrak/{q}.pkl','rb')) for q in k),[]); assert len(P)==len(O)
def erbe(N,A):
    V=np.concatenate([p.v for p in A]); s=max(1,len(V)//400000); T=cKDTree(V[::s]); a_={k:np.concatenate([getattr(q,k) for q in A])[::s] for k in('col','rough','metal','team','glow')}
    for p in N:
        d,i=T.query(p.v,4,workers=4); w=1/(d+.0008)**2; w/=w.sum(1,keepdims=True)
        for k,a in a_.items(): setattr(p,k,np.einsum('ij,ij...->i...',w,a[i]))
    return N
drop=lambda p:p.name in('cape','capelang','anvil','ofentuer','glut','mane','chain') or (p.name=='rivet' and str(p.bone)=='belly')
nm=lambda *n:[p for p in P if p.name in n]
N=erbe(L('cape','cape2','tier0','tier1','tier2'),nm('cape','capelang'))+erbe(L('anvil'),[p for p in nm('anvil') if str(p.bone)=='armL'])+erbe(L('shard'),[p for p in nm('anvil') if str(p.bone)=='armR'])
H=L('hatch'); d=[p for p in H if p.name=='ofentuer']; r=[p for p in H if p.name=='rivet']; erbe(d,nm('ofentuer')); erbe(r,[p for p in P if p.name=='rivet' and str(p.bone)=='belly']); N+=d+r; C=L('chains'); own_c=[{k:getattr(p,k).copy() for k in('glow',)} for p in C]; erbe(C,nm('chain')); N+=C
X=[p for p in H if p.name=='glut']+L('hair')
keep=[i for i,p in enumerate(P) if not drop(p)]; Q=[P[i] for i in keep]+N+X; own=[O[i] for i in keep]+N+X; print(len(P),len(Q),{p.name for p in Q})
pickle.dump(Q,open(W+'painted_g_roh6.pkl','wb'),4); pickle.dump(own,open(W+'own6.pkl','wb'),4)
