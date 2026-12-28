"""neukopf.swap(P): the second, more detailed painted head (faces thread) in place of the first; everything on head/jaw plus the whole mane"""
import pickle,numpy as np
D='/root/w/kopf2/'
def swap(P):
    import os
    if os.path.exists('/root/w/kopf3/kopf.pkl') and not os.environ.get('ALTKOPF'):      # the head after the head sheet; the long mane on the back stays
        keep=[p for p in P if not(str(p.bone) in('head','jaw') or p.name in('mane','beard'))]; M=[p for p in pickle.load(open(D+'hair_neu.pkl','rb')) if str(p.bone)=='chest']
        for i,p in enumerate(M):
            p.neu=True
            if p.name=='mane' and len(p.f)*18!=len(p.v)*15: p.name='unterfell'
            elif p.name=='mane': M[i]=fein(p,i)
        M=[p for p in M if p.name!='mane']+ruecken([p for p in pickle.load(open(D+'hair_neu.pkl','rb')) if str(p.bone)=='chest' and p.name=='mane' and len(p.f)*18==len(p.v)*15])
        return keep+M+pickle.load(open('/root/w/kopf3/kopf.pkl','rb'))
    keep=[p for p in P if not(str(p.bone) in('head','jaw') or p.name in('mane','beard'))]; Q=sum((pickle.load(open(D+f+'.pkl','rb')) for f in('head','face','hair_neu')),[])
    for p in Q:      # the closed fur under the locks is a surface, not strands: own name, so that no level drops it
        if p.name=='mane' and len(p.f)*18!=len(p.v)*15: p.name='unterfell'
    for p in Q:      # faces that use a point twice make the simplifier hang
        p.neu=True; s=np.sort(p.f,1); p.f=p.f[(s[:,1:]!=s[:,:-1]).all(1)] if p.f.shape[1]==3 else p.f
        z=p.v[p.f]; k=np.linalg.norm(np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]),axis=1)>1e-13 if p.f.shape[1]==3 else np.ones(len(p.f),bool); p.f=p.f[k]
    from scipy.spatial import cKDTree      # fang colour that landed on the lips behind the fangs: replaced by the skin around it
    h=[p for p in Q if p.name=='head'][0]; T=np.concatenate([p.v for p in Q if p.name in('tusk','tooth')]); d,_=cKDTree(T).query(h.v,distance_upper_bound=.012); near=np.isfinite(d); y=h.col.mean(1); warm=h.col[:,0]/(h.col[:,2]+1e-4); lip=near&((y>1.7*np.median(y[near]))|(warm>4.5)); good=near&~lip; good=~lip&(cKDTree(h.v[lip]).query(h.v,distance_upper_bound=.03)[0]<.03); k,i=cKDTree(h.v[good]).query(h.v[lip],60); G=h.col[good]; h.col=h.col.copy(); q=np.random.default_rng(2).integers(0,60,len(i)); h.col[lip]=.5*G[i].mean(1)+.5*G[i[np.arange(len(i)),q]]; print('lip points repaired',int(lip.sum()),'of',int(near.sum()),[ (p.name,round(float(p.v[:,2].max()),3)) for p in Q if p.name=='band'])
    for i,p in enumerate(Q):
        if p.name=='mane': Q[i]=fein(p,i)
    B=[p for p in Q if p.name=='band']
    for p in Q:      # the tusk goes back under its iron, so no bone shows through the cap in the lighter levels
        if p.name=='tusk':
            d=np.min([cKDTree(b.v).query(p.v,distance_upper_bound=.02)[0] for b in B],0); w=np.clip((.013-d)/.008,0,1); z=np.concatenate([b.v for b in B])[:,2].min(); w=np.maximum(w,np.isfinite(d)*(p.v[:,2]>z+.03)); p.v=p.v-np.nan_to_num(p.normals())*(.007*w)[:,None]; print('tusk under iron',round(float((w>.5).mean()),2))
    CT=cKDTree(np.concatenate([p.v[::3] for p in P if p.name=='cape'])); c0=sum(len(p.v) for p in Q)//18
    for p in Q:      # strands that touch the cape would show through it as grey patches
        if p.name in('mane','beard') and str(p.bone)!='chest':
            m=len(p.v)//18; near=(CT.query(p.v)[0]<.005).reshape(m,18).sum(1)>2; k=np.flatnonzero(~near); f0=p.f.reshape(m,15,4); idx=(k[:,None]*18+np.arange(18)).ravel(); n0=len(p.v); f1=(f0[k]-k[:,None,None]*18+np.arange(len(k))[:,None,None]*18).reshape(-1,4); print(p.name,p.bone,'strands',m,'->',len(k))
            for at,v in list(vars(p).items()):
                if isinstance(v,np.ndarray) and len(v)==n0 and at!='f': setattr(p,at,v[idx].copy())
            p.f=f1
    print('head swapped:',len(P)-len(keep),'parts out,',len(Q),'in; metal of the bands',[round(float(np.mean(p.metal)),2) for p in Q if p.name=='band']); return keep+Q

def ruecken(Q,bone='chest',ng=140,ns=(800,800,260),rs=(5.,3.3,1.7),lang=(1.,1.35),seed=300):
    """long mane on the back: the old single strands give place and direction, new solid locks run together into tufts"""
    import maehne as M; from orc import K; from scipy.spatial import cKDTree; C=[]
    for p in Q:
        S=p.v.reshape(-1,18,3); a,b=S.reshape(-1,6,3,3),S.reshape(-1,3,6,3).transpose(0,2,1,3); sp=lambda R:np.linalg.norm(R-R.mean(2,keepdims=True),axis=-1).mean(); R=a if sp(a)<sp(b) else b; c=R.mean(2); w=np.linalg.norm(R-c[:,:,None],axis=-1).max(-1); fl=w[:,1]<w[:,4]; c[fl]=c[fl][:,::-1]; C.append(c)
    C=np.concatenate(C)/K; rg=np.random.default_rng(12); x=np.linspace(0,5,14); i=np.floor(x).astype(int).clip(0,4); f=(x-i)[None,:,None]; C=C[:,i]*(1-f)+C[:,i+1]*f; g=[0]; d=np.linalg.norm(C[:,0]-C[0,0],axis=1)
    for _ in range(ng-1): j=int(d.argmax()); g.append(j); d=np.minimum(d,np.linalg.norm(C[:,0]-C[j,0],axis=1))
    T=cKDTree(C[g,0]); G=np.stack([C[T.query(C[:,0])[1]==k].mean(0) for k in range(ng)]); G=G[:,:1]+(G-G[:,:1])*rg.uniform(*lang,ng)[:,None,None]; tone=rg.uniform(.78,1.22,ng); P=[]
    for lay,(n,r) in enumerate(zip(ns,rs)): q=rg.integers(0,len(C),n); k=T.query(C[q,0])[1]; X=M.bueschel(G,k,C[q,0]-G[k,0],rg.uniform(.6,1.02,n),.5,rg,(5,8,12)[lay]); p=M.strang(X,r*rg.uniform(.75,1.25,n),bone,seed+lay,tone[k]*rg.uniform(.85,1.18,n),(10,7,4)[lay],(.5,.6,.8)[lay],(1,1,0)[lay]); p.neu=True; P.append(p)
    print('back mane',len(C),'strands ->',sum(len(p.v) for p in P),'points'); return P
def thin(p,part=.32,thick=1.75):
    """fewer, thicker strands (18 points each: 6 rings of 3), so every strand survives in the game levels"""
    m=len(p.v)//18; assert m*18==len(p.v) and len(p.f)==m*15; S=p.v.reshape(m,18,3); ringA=S.reshape(m,6,3,3); a=np.linalg.norm(ringA-ringA.mean(2,keepdims=True),axis=-1).mean(); ringB=S.reshape(m,3,6,3).transpose(0,2,1,3); b=np.linalg.norm(ringB-ringB.mean(2,keepdims=True),axis=-1).mean()
    R=ringA if a<b else ringB; c=R.mean(2,keepdims=True); R=c+(R-c)*thick; S=(R if a<b else R.transpose(0,2,1,3)).reshape(m,18,3); k=np.sort(np.random.default_rng(3).permutation(m)[:int(m*part)]); idx=(k[:,None]*18+np.arange(18)).ravel()
    q=p.copy(S.reshape(-1,3)); n=len(p.v); f0=p.f.reshape(m,15,4); assert (f0//18==np.arange(m)[:,None,None]).all(); q.f=(f0[k]-k[:,None,None]*18+np.arange(len(k))[:,None,None]*18).reshape(-1,4)
    for at,v in list(vars(p).items()):
        if isinstance(v,np.ndarray) and len(v)==n and at!='f': setattr(q,at,v[idx].copy())
    q.v=S.reshape(-1,3)[idx]; q.neu=True; return q

def fein(p,seed,n=3,w=.60):
    """every broad lock becomes n thinner, slightly curled ones of different length: grown-together fur instead of stiff cones"""
    m=len(p.v)//18; rg=np.random.default_rng(100+seed); S=p.v.reshape(m,18,3); f0=p.f.reshape(m,15,4); A=S.reshape(m,6,3,3); B=S.reshape(m,3,6,3).transpose(0,2,1,3); sp=lambda R:np.linalg.norm(R-R.mean(2,keepdims=True),axis=-1).mean(); isA=sp(A)<sp(B); R=A if isA else B; c=R.mean(2,keepdims=True); wd=np.linalg.norm(R-c,axis=-1).max(-1); root=wd[:,1]>=wd[:,4]; t=np.linspace(0,1,6); t=np.where(root[:,None],t,1-t)
    side=R[:,:,0]-c[:,:,0]; side/=np.maximum(np.linalg.norm(side,axis=-1,keepdims=True),1e-9); out=[]
    for k in range(n):
        L=rg.uniform(.72,1.08,m) if k else np.ones(m); base=np.where(root[:,None,None,None],c[:,:1],c[:,5:]); cc=base+(c-base)*L[:,None,None,None]; o=(k-(n-1)/2)*.75+rg.normal(0,.12,m); ph=rg.uniform(0,6.28,m); q=side*(wd.max(1)[:,None]*(o[:,None]*(.55+.6*t)+.55*np.sin(ph[:,None]+t*4.2)*t))[...,None]; W=cc+q[:,:,None]+(R-c)*w; W=W if isA else W.transpose(0,2,1,3); out.append(W.reshape(m*18,3))
    r=p.copy(np.concatenate(out)); r.f=np.concatenate([f0.reshape(-1,4)+k*m*18 for k in range(n)])
    for at,v in list(vars(p).items()):
        if isinstance(v,np.ndarray) and len(v)==len(p.v) and at!='f': setattr(r,at,np.concatenate([v]*n))
    r.v=np.concatenate(out); r.neu=True; return r
