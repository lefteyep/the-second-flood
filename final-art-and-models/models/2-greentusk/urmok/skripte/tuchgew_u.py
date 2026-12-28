"""Urmok's mantle: share of the arm above Z0 by place, below it every strip swings with the piece it hangs on (harmonic continuation, as sh/tuchgew.py). python tuchgew_u.py painted.pkl [Z0] -> tuchgew_u.npz"""
import sys,os,pickle,numpy as np,game_u as g; from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import spsolve; from scipy.sparse.csgraph import connected_components
Z0=float(sys.argv[2]) if len(sys.argv)>2 else 470.; K=g.K; CC,WW=[],[]
for p in pickle.load(open(sys.argv[1],'rb')):
    if p.name!='mantel': continue
    q=p.v/K; _,u=np.unique(np.floor(q/4.5).astype(int),axis=0,return_inverse=True); u=u.ravel(); n=u.max()+1; k=np.bincount(u); c=np.stack([np.bincount(u,q[:,i])/k for i in range(3)],1)
    e=np.concatenate([p.f[:,:2],p.f[:,1:]]); e=u[e]; e=e[e[:,0]!=e[:,1]]; A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float)
    a=g.arm_anteil(c); W=np.stack([a*(c[:,1]>0),a*(c[:,1]<=0)],1); fest=c[:,2]>=Z0; _,l=connected_components(A,False); fest|=~(np.bincount(l,fest)>0)[l]; f=~fest; print('points',n,'below',int(f.sum()))
    L=(diags(np.asarray(A.sum(1)).ravel())-A).tocsr(); W[f]=np.stack([spsolve(L[f][:,f].tocsc(),-(L[f][:,fest]@W[fest,i])) for i in(0,1)],1); CC.append(c*K); WW.append(np.clip(W,0,1))
np.savez('/root/w/um/tuchgew_u.npz',c=np.concatenate(CC),W=np.concatenate(WW).astype(np.float32))
