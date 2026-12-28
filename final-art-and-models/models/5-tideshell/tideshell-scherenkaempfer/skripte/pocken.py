"""barnacle groups always held two big open ones side by side, which read as eyes or a skull. Every big neighbour of an open one is closed to a low bump; one open hole per group stays. The thick crust on the big claw stays open, it reads as a crust."""
import numpy as np
def choose(Q):
    B=[p for p in Q if p.name=='barn']; I=[]
    for p in B:
        g=p.v.reshape(12,26,3); a=g[0].mean(0); t=g[6].mean(0)-a; h=np.linalg.norm(t); r=np.linalg.norm(g[2]-g[2].mean(0),axis=1).mean(); I.append((a,t/h,h,r))
    o=sorted(range(len(B)),key=lambda i:-I[i][3]); op=[]; cl=[]
    for i in o: (cl if str(B[i].bone) not in('handR','itemR') and any(np.linalg.norm(I[i][0]-I[j][0])<.075 and I[i][3]>.42*I[j][3] for j in op) else op).append(i)
    return B,I,set(cl)
def close(P,N,F,Q):
    """P metres, N per corner: closed ones become a low dome; returns moved points"""
    from scipy.spatial import cKDTree
    B,I,cl=choose(Q); v=np.concatenate([p.v for p in Q if p.name!='barn'][:0]+[p.v for p in B]); ow=np.repeat(np.arange(len(B)),312); T=cKDTree(v); d,j=T.query(P); m=(d<.0035)&np.isin(ow[j],list(cl)); P=P.copy(); N=N.copy(); c=F.ravel()
    for i in cl:
        a,t,h,r=I[i]; s=np.flatnonzero(m&(ow[j]==i))
        if not len(s): continue
        w=P[s]-a; z=w@t; rd=w-z[:,None]*t; q=np.linalg.norm(rd,axis=1); H=.50*h; zn=H*(1-np.clip(q/(1.2*r),0,1)**2); b=(q<1.22*r)&(z>-.3*h); nz=np.where(q<.62*r,zn,np.minimum(z,zn)); P[s]=np.where(b[:,None],a+rd+nz[:,None]*t,P[s]); s=s[b]
        k=np.flatnonzero(np.isin(c,s)); w=P[c[k]]-a; rd=w-(w@t)[:,None]*t; n=t+rd*2*H/(1.2*r)**2; N[k]=n/np.linalg.norm(n,axis=1,keepdims=True)
    return P,N,len(cl),len(B)
