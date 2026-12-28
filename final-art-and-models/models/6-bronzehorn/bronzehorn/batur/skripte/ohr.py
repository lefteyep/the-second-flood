import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load('ict.npz'); c=np.load('corr.npz'); F=d['F'][np.isin(d['M'],[0,1])]
fig,ax=plt.subplots(1,2,figsize=(12,7))
for a,n in zip(ax,('batur_fit0.npz','batur_fit.npz')):
    v=np.load(n)['v']; L=(v[c['idx']]*c['w'][...,None]).sum(1); f=F[(v[F[:,0],0]>5)&(abs(v[F[:,0],1]-L[454][1])<7)]
    from matplotlib.collections import PolyCollection
    P=v[f]; o=np.argsort(P[...,0].mean(1)); P=P[o]; x=P[...,0].mean(1); a.add_collection(PolyCollection(np.stack([-P[...,2],P[...,1]],-1),array=x,edgecolors='k',linewidths=.2,cmap='viridis')); a.set_xlim(-8,12); a.set_ylim(L[454][1]-8,L[454][1]+8); a.set_aspect('equal'); a.set_title(n+str(L[454].round(1))); a.grid()
plt.colorbar(a.collections[0]); plt.savefig('/tmp/ohr.png')
