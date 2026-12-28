"""texkarte.py : for every texel of a game figure its place, normal and joint weights (read from the .fig). map_(fig, size, level) -> P (metres, faces +X, left +Y), N, J (strongest joint), hit"""
import struct,numpy as np
def map_(fig,size=4096,level=0):
    b=open(fig,'rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16
    for l in range(nl):
        n,k=struct.unpack_from('<II',b,o); o+=8; t=lambda c,ty:np.frombuffer(b,ty,c,o)
        V=t(n*3,'<f4').reshape(-1,3)/100*[1,-1,1]; o+=n*12; J=t(n*3,'<f4').reshape(-1,3); o+=n*12; W=t(n*3,'<f4').reshape(-1,3); o+=n*12; F=t(k*3,'<i4').reshape(-1,3); o+=k*12; U=t(k*6,'<f4').reshape(-1,3,2); o+=k*24; N=t(k*9,'<f4').reshape(-1,3,3)*[1,-1,1]; o+=k*36
        if l==level: break
    j=J[np.arange(len(J)),W.argmax(1)].astype(np.int16); P=np.zeros((size,size,3),np.float32); M=np.zeros((size,size,3),np.float32); Q=np.full((size,size),-1,np.int16)
    u=U*size; e=np.maximum(np.maximum(np.linalg.norm(u[:,0]-u[:,1],axis=1),np.linalg.norm(u[:,1]-u[:,2],axis=1)),np.linalg.norm(u[:,2]-u[:,0],axis=1)); nn=np.clip(np.ceil(e*1.5).astype(int)+1,2,400); cls=np.unique(np.r_[2,3,4,5,6,8,10,13,17,22,30,40,60,90,140,220,400]); nn=cls[np.searchsorted(cls,nn)]
    for c in np.unique(nn):
        s=np.flatnonzero(nn==c); a,bb=np.meshgrid(np.arange(c+1)/c,np.arange(c+1)/c,indexing='ij'); ok=a+bb<=1+1e-6; w=np.stack([a[ok],bb[ok],1-a[ok]-bb[ok]],1).astype(np.float32)
        for q in np.array_split(s,max(1,len(s)*len(w)//6000000+1)):
            x=np.einsum('kc,fcd->fkd',w,u[q]).reshape(-1,2); ix=np.clip(x[:,0].astype(int),0,size-1); iy=np.clip(x[:,1].astype(int),0,size-1); P[iy,ix]=np.einsum('kc,fcd->fkd',w,V[F[q]]).reshape(-1,3); M[iy,ix]=np.einsum('kc,fcd->fkd',w,N[q]).reshape(-1,3); Q[iy,ix]=np.repeat(j[F[q,0]],len(w))
    return P,M/np.maximum(np.linalg.norm(M,axis=2,keepdims=True),1e-6),Q,Q>=0
