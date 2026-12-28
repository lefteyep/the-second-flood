"""python3 glatze.py : after loecher.py tam. Tamrin's bald crown: the lighter levels left small notches; every point is set onto a locally smooth surface, normals with it. Starts from .fig.gl ('neu' takes a new start)."""
import struct,numpy as np,sys,os,shutil; from scipy.spatial import cKDTree
f='/root/w/ex_tam/HE_WarPriest.fig'
if 'neu' in sys.argv or not os.path.exists(f+'.gl'): shutil.copy(f,f+'.gl')
b=open(f+'.gl','rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; out=[struct.pack('<4sIII',m,nl,nb,nf)]; ref=None; ce=np.array([2.,0,182.]); sst=lambda a,c,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1))
for l in range(nl):
    n,k=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,t,ty in(('P',3,n,'<f4'),('J',3,n,'<f4'),('W',3,n,'<f4'),('F',3,k,'<i4'),('U',6,k,'<f4'),('N',9,k,'<f4')): d[key]=np.frombuffer(b,ty,t*c,o).reshape(-1,c).copy(); o+=t*c*4
    P=d['P']; w=sst(185.5,187.5,P[:,2])*sst(9.0,7.2,P[:,0]); g=np.flatnonzero(w>0)
    if ref is None:
        r_=P[(P[:,2]>184.5)&(P[:,0]<10.5)]; s=r_-ce; R=np.linalg.norm(s,axis=1); D=s/R[:,None]; T=cKDTree(D); ref=(D,R,T)
    D,R,T=ref; s=P[g]-ce; r=np.linalg.norm(s,axis=1); u=s/r[:,None]; _,i=T.query(u,k=90); e=np.cross(u,[0,1.,.01]); e/=np.linalg.norm(e,axis=1)[:,None]; h=np.cross(u,e); q=D[i]-u[:,None]; a=np.einsum('nkj,nj->nk',q,e); c=np.einsum('nkj,nj->nk',q,h); A=np.stack([np.ones_like(a),a,c,a*a,a*c,c*c],-1); y=R[i]; W=np.ones_like(y)
    for _ in range(4):
        AW=A*W[...,None]; x=np.linalg.solve(np.einsum('nki,nkj->nij',AW,A)+1e-9*np.eye(6),np.einsum('nki,nk->ni',AW,y)[...,None])[...,0]; res=np.einsum('nki,ni->nk',A,x)-y; sg=np.median(np.abs(res),1)[:,None]*2.5+.01; W=1/(1+(res/sg)**2)**2
    dr=(x[:,0]-r).clip(-.6,.6); P[g]+=u*(dr*w[g])[:,None]; no=u-(e*x[:,1:2]+h*x[:,2:3])/x[:,:1]; no/=np.linalg.norm(no,axis=1)[:,None]; NV=np.zeros_like(P); NV[g]=no; ww=w[d['F']]; N=d['N'].reshape(-1,3,3); same=np.sign((N*NV[d['F']]).sum(-1).mean()) or 1; N=N*(1-ww[...,None])+same*NV[d['F']]*ww[...,None]; d['N']=(N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9)).reshape(-1,9).astype('<f4')
    print('level',l,len(g),'points, moved mm p50/p99/max',np.round(np.percentile(np.abs(dr)*10,[50,99,100]),2)); out.append(struct.pack('<II',n,k)); out+=[d[q_].astype('<i4' if q_=='F' else '<f4').tobytes() for q_ in'PJWFUN']
open(f,'wb').write(b''.join(out)+b[o:])
