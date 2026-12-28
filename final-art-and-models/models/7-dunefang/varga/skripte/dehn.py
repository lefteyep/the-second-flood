"""which triangles stretch in a movement picture.  python dehn.py NAME clip frame"""
import sys,json,numpy as np; from rigv import NAMES
N,cl,q=sys.argv[1:4]; q=int(q); bk='/root/v/anim/un/out/alle.json'; B=json.load(open(bk)); D=np.fromfile(bk[:-4]+'bin','<f4').reshape(-1,B['joints'],3,4); G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
d=np.load(N+'.npz',allow_pickle=True); P,F,W=d['P'].astype('f8'),d['F'],d['W'].astype('f8'); c=[x for x in B['clips'] if x['name']==cl][0]; M=D[c['start']+q].astype('f8'); A=np.einsum('ba,jbc,cd->jad',G,M[:,:,:3],G); T=M[:,:,3]@G; Q=np.einsum('vj,vja->va',W,np.einsum('jab,vb->vja',A,P)+T)
e=lambda X:np.stack([np.linalg.norm(X[F[:,i]]-X[F[:,(i+1)%3]],axis=1) for i in range(3)],1); a,b=e(P).max(1),e(Q).max(1); s=b/a; nm=np.array([str(x) for x in d['names']]); pt=d['part']; bad=(s>1.9)&(b>.02); print('stretched',bad.sum())
i0=np.cumsum(np.r_[0,d['info']]); grp=np.searchsorted(i0,np.arange(len(F)),'right')-1
for g in range(4):
    for p in np.unique(pt[bad&(grp==g)]):
        m=bad&(grp==g)&(pt==p)
        if m.sum()>25: w=W[F[m]].mean((0,1)); t=np.argsort(-w)[:5]; print(g,p,nm[p],m.sum(),'max %.1f'%s[m].max(),'at',P[F[m]].mean((0,1)).round(2),'to',Q[F[m]].mean((0,1)).round(2),[(NAMES[k],round(float(w[k]),2)) for k in t])
