import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def dicht(L,names,joint=('itemR',),mx=90):
    """closes holes that the hidden-face step left in rigid iron: fan from the middle of each open edge ring, one texture place per hole"""
    F=L['F'].reshape(-1,3); P=L['P']; _,first,u=np.unique(np.round(P,3),axis=0,return_index=True,return_inverse=True); u=u.ravel(); G=u[F]; dom=L['J'][np.arange(len(P)),L['W'].argmax(1)].astype(int); on=np.isin(dom[F[:,0]],[names.index(j) for j in joint]); I=np.flatnonzero(on)
    E=np.concatenate([G[I][:,[a,b]] for a,b in((0,1),(1,2),(2,0))]); C=np.concatenate([I*3+a for a in(0,1,2)]); m=u.max()+1; h=E[:,0]*m+E[:,1]; r=E[:,1]*m+E[:,0]; op=~np.isin(h,r)&(E[:,0]!=E[:,1]); E=E[op]; C=C[op]
    k,l=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(m,m)),False); c=l[E[:,0]]; nF=[];nU=[];nN=[]; P2=[]; J2=[]; W2=[]; n=len(P); z=0
    for q in np.unique(c):
        e=E[c==q]; k_=C[c==q]
        if len(e)<3 or len(e)>mx: continue
        mid=P[first[e]].mean((0,1)); P2.append(mid); J2.append(L['J'][first[e[0,0]]]); W2.append(L['W'][first[e[0,0]]]); uv=L['U'].reshape(-1,2)[k_[0]]; no=L['N'].reshape(-1,3)[k_].mean(0); no=no/max(np.linalg.norm(no),1e-9)
        for a,b in e: nF+= [first[b],first[a],n]; nU+=[uv]*3; nN+=[no]*3
        n+=1; z+=1
    if z: L=dict(L); L['P']=np.r_[P,np.array(P2,P.dtype)]; L['J']=np.r_[L['J'],np.array(J2)]; L['W']=np.r_[L['W'],np.array(W2)]; L['F']=np.r_[L['F'].ravel(),np.array(nF,L['F'].dtype)]; L['U']=np.r_[L['U'].reshape(-1,2),np.array(nU,L['U'].dtype)]; L['N']=np.r_[L['N'].reshape(-1,3),np.array(nN,L['N'].dtype)]
    print('holes closed',z,'triangles',len(nF)//3); return L
def loeschen(L,ordner,name):
    """hair locks that lie beside a glowing spot of the texture (it bleeds into them in the half-size picture) get one quiet dark hair texel instead"""
    from PIL import Image; from scipy import ndimage as nd; Image.MAX_IMAGE_PIXELS=None
    O=np.array(Image.open(f'{ordner}/T_{name}_O.png'))[...,3]; H=O.shape[0]; g=nd.maximum_filter(O,9); F=L['F'].reshape(-1,3); Q=L['P'][F].mean(1); U=L['U'].reshape(-1,3,2).copy()
    r=(306.3-Q[:,2])/.405+84; ax=(800-np.interp(r,[84,215,300,440],[886,891,905,942]))*.405; rad=np.hypot(Q[:,0]-ax,Q[:,1]); auge=(Q[:,0]>60)&(Q[:,2]<200)
    S=np.concatenate([U,U.mean(1,keepdims=True)],1); t=(S*H).astype(int).clip(0,H-1); m=(g[t[...,1],t[...,0]]>6).any(1)&(Q[:,2]>165)&(rad>26)&~auge
    C=np.array(Image.open(f'{ordner}/T_{name}_C.png')).astype(int); ruhig=(Q[:,2]>215)&(rad>30)&(g[t[...,1],t[...,0]]==0).all(1)&(C[t[:,3,1],t[:,3,0],3]<5); c=C[t[:,3,1],t[:,3,0],:3].sum(1); k=np.flatnonzero(ruhig&(c>75)&(c<130))[0]
    cc=C[t[:,3,1],t[:,3,0]]; m&=(cc[:,3]<30)&((cc[:,:3].max(1)<78)|(O[t[:,3,1],t[:,3,0]]>6))
    U[m]=U[k].mean(0); L=dict(L); L['U']=U.reshape(L['U'].shape); print('hair locks beside glow',int(m.sum())); return L
