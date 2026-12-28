"""battle net: about one body height on the ground, flatter folds.  python kurz.py IN OUT"""
import sys,os,numpy as np; from rigv import IX
a,o=sys.argv[1:3]; d=dict(np.load(a+'.npz',allow_pickle=True)); P,F,N,W=d['P'],d['F'],d['N'],d['W']; nw=W[:,IX['net1']:].sum(1)
# thigh share on chest and belly fur removed (fault of the first bake)
from rigv import w_tor; from varga import K
b0=np.zeros(len(P),bool); b0[F[np.array([str(q) for q in d['names']])[d['part']]=='body']]=1; from rigv import H as HH; b0|=(nw<.01)&(P[:,2]>(HH['thighL'][2]*K+.10))&((W[:,IX['thighL']]+W[:,IX['thighR']])>.01); low=np.clip(1.5*w_tor(P[b0].astype(float)/K)['hips'],0,1); w=W[b0].astype(float)
for n in ('thighL','thighR'): w[:,IX[n]]*=low
r=w.sum(1,keepdims=True); print('thigh share taken from',(r<.97).sum(),'points'); w/=r; W[b0]=w
# the scarf moves with the neck and shoulders below it, or the neck fur comes out through it
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix
nm=np.array([str(q) for q in d['names']]); pf=d['part']; vb=np.zeros(len(P),bool); vs=vb.copy(); nmain=int(d['info'][0]); fi=np.arange(len(F)); named=nm[pf]; vb[F[(fi<nmain)&(named=='body')]]=1; vs[F[named=='scarf']]=1; print('scarf points',vs.sum(),'body',vb.sum())
B=W[vb].copy(); ok=[IX[q] for q in ('hips','spine','chest','neck','head','armL','armR')]; Z=np.zeros_like(B); Z[:,ok]=B[:,ok]; Z/=Z.sum(1,keepdims=True)+1e-9; T=cKDTree(P[vb]); e,i=T.query(P[vs],60); g=np.exp(-(e-e[:,:1]*.6)**2/(2*.05**2)); g/=g.sum(1,keepdims=True); n_=np.einsum('vk,vkj->vj',g,Z[i]); n_[:,IX['armL']]*=.5; n_[:,IX['armR']]*=.5; n_/=n_.sum(1,keepdims=True); W[vs]=.85*n_+.15*W[vs]
x=P[:,0]; s=np.clip((-1.0-x)/.9,0,1); s=s*s*(3-2*s); k=1-.55*s*(nw>.5); P[:,2]*=k; N[:,2]/=k; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; N[np.linalg.norm(N,axis=1)<.5]=[0,0,1]
c=P[F].mean(1); edge=-2.62+.10*np.sin(c[:,1]*23)+.06*np.sin(c[:,1]*61+1); q=(nw[F].min(1)>.5)&(c[:,0]<edge); F=F[~q]
# crumbs left hanging at the cut
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
key=np.unique((P*2e4).round().astype(np.int64),axis=0,return_inverse=True)[1].ravel(); G=sp.coo_matrix((np.ones(len(F)*2),(np.r_[key[F[:,0]],key[F[:,1]]],np.r_[key[F[:,1]],key[F[:,2]]])),shape=(key.max()+1,)*2); n,l=cc(G,False); lf=l[key[F[:,0]]]; m=np.bincount(lf,minlength=n); mx=np.full(n,-9.); np.maximum.at(mx,lf,P[F[:,0],0]); small=(m[lf]<60)&(mx[lf]<-2.45); print('cut',q.sum(),'crumbs',small.sum(),'left',len(F)-small.sum()); F=F[~small]
u,i=np.unique(F,return_inverse=True); nv=len(P); F=i.reshape(-1,3)
for k_ in d:
    if getattr(d[k_],'shape',()) and len(d[k_])==nv: d[k_]=d[k_][u]
d['P'],d['N'],d['W']=P[u],N[u],W[u]; d['F']=F
if 'part' in d and len(d['part'])==len(q): r=np.flatnonzero(~q)[~small]; d['part']=d['part'][r]
np.savez(o+'.npz',**d)
for e in 'CON':
    if os.path.lexists(f'{o}_{e}.npy'): os.remove(f'{o}_{e}.npy')
    os.symlink(os.path.abspath(f'{a}_{e}.npy'),f'{o}_{e}.npy')
