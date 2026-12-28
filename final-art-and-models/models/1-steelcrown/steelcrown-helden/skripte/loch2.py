import sys,struct,numpy as np,srig
k=sys.argv[1]; J0=sys.argv[2]; N=srig.CFG[k]['name']; b=open(f'ex_{k}/{N}.fig','rb').read(); o=16; NM=srig.names(k)
n,t=struct.unpack_from('<II',b,o); o+=8; d={}
for key,c,ty,w in (('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',t*3,'<i4',3)): d[key]=np.frombuffer(b,ty,c,o).reshape(-1,w); o+=c*4
P=d['P'];F=d['F'];j=d['J'][np.arange(n),d['W'].argmax(1)].astype(int); f=F[(j[F]==NM.index(J0)).all(1)]; T=P[f]; r=np.random.default_rng(0); u=r.random((len(f),60,2)); u=np.where(u.sum(2,keepdims=True)>1,1-u,u); S=T[:,None,0]+u[...,:1]*(T[:,None,1]-T[:,None,0])+u[...,1:]*(T[:,None,2]-T[:,None,0]); S=S.reshape(-1,3); print(len(f),S.min(0),S.max(0))
# axis: line through means of slices
z=S[:,2]
for a in np.arange(z.min(),z.max(),3.):
    s=S[(z>=a)&(z<a+3)]; c=np.median(s,0); c=(s.max(0)+s.min(0))/2; an=np.degrees(np.arctan2(s[:,1]-c[1],s[:,0]-c[0])); h=np.histogram(an,36,(-180,180))[0]; print(round(float(a)),'width',np.ptp(s[:,:2],0).round(1),'empty tenths',int((h==0).sum()),np.flatnonzero(h==0)[:20])
