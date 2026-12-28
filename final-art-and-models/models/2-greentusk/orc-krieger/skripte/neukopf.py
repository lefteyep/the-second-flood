"""neukopf.swap(P): the second, more detailed painted head (faces thread) in place of the first; everything on head/jaw plus the whole mane"""
import pickle,numpy as np
D='/root/w/kopf2/'
def swap(P):
    keep=[p for p in P if not(str(p.bone) in('head','jaw') or p.name in('mane','beard'))]; Q=sum((pickle.load(open(D+f+'.pkl','rb')) for f in('head','face','hair')),[])
    for p in Q:      # faces that use a point twice make the simplifier hang
        p.neu=True; s=np.sort(p.f,1); p.f=p.f[(s[:,1:]!=s[:,:-1]).all(1)] if p.f.shape[1]==3 else p.f
        z=p.v[p.f]; k=np.linalg.norm(np.cross(z[:,1]-z[:,0],z[:,2]-z[:,0]),axis=1)>1e-13 if p.f.shape[1]==3 else np.ones(len(p.f),bool); p.f=p.f[k]
    from scipy.spatial import cKDTree      # fang colour that landed on the lips behind the fangs: replaced by the skin around it
    h=[p for p in Q if p.name=='head'][0]; T=np.concatenate([p.v for p in Q if p.name in('tusk','tooth')]); d,_=cKDTree(T).query(h.v,distance_upper_bound=.012); near=np.isfinite(d); y=h.col.mean(1); warm=h.col[:,0]/(h.col[:,2]+1e-4); lip=near&((y>1.7*np.median(y[near]))|(warm>4.5)); good=near&~lip; good=~lip&(cKDTree(h.v[lip]).query(h.v,distance_upper_bound=.03)[0]<.03); k,i=cKDTree(h.v[good]).query(h.v[lip],60); G=h.col[good]; h.col=h.col.copy(); q=np.random.default_rng(2).integers(0,60,len(i)); h.col[lip]=.5*G[i].mean(1)+.5*G[i[np.arange(len(i)),q]]; print('lip points repaired',int(lip.sum()),'of',int(near.sum()),[ (p.name,round(float(p.v[:,2].max()),3)) for p in Q if p.name=='band'])
    Q=[thin(p) if p.name in('mane','beard') and str(p.bone)!='chest' else p for p in Q]
    B=[p for p in Q if p.name=='band']
    for p in Q:      # the tusk goes back under its iron, so no bone shows through the cap in the lighter levels
        if p.name=='tusk':
            d=np.min([cKDTree(b.v).query(p.v,distance_upper_bound=.02)[0] for b in B],0); w=np.clip((.013-d)/.008,0,1); z=np.concatenate([b.v for b in B])[:,2].min(); w=np.maximum(w,np.isfinite(d)*(p.v[:,2]>z+.03)); p.v=p.v-np.nan_to_num(p.normals())*(.007*w)[:,None]; print('tusk under iron',round(float((w>.5).mean()),2))
    CT=cKDTree(np.concatenate([p.v[::3] for p in P if p.name=='cape'])); c0=sum(len(p.v) for p in Q)//18
    for p in Q:      # strands that touch the cape would show through it as grey patches
        if p.name in('mane','beard') and str(p.bone)!='chest':
            m=len(p.v)//18; near=(CT.query(p.v)[0]<.018).reshape(m,18).any(1); k=np.flatnonzero(~near); f0=p.f.reshape(m,15,4); idx=(k[:,None]*18+np.arange(18)).ravel(); n0=len(p.v); f1=(f0[k]-k[:,None,None]*18+np.arange(len(k))[:,None,None]*18).reshape(-1,4); print(p.name,p.bone,'strands',m,'->',len(k))
            for at,v in list(vars(p).items()):
                if isinstance(v,np.ndarray) and len(v)==n0 and at!='f': setattr(p,at,v[idx].copy())
            p.f=f1
    print('head swapped:',len(P)-len(keep),'parts out,',len(Q),'in; metal of the bands',[round(float(np.mean(p.metal)),2) for p in Q if p.name=='band']); return keep+Q

def thin(p,part=.32,thick=1.75):
    """fewer, thicker strands (18 points each: 6 rings of 3), so every strand survives in the game levels"""
    m=len(p.v)//18; assert m*18==len(p.v) and len(p.f)==m*15; S=p.v.reshape(m,18,3); ringA=S.reshape(m,6,3,3); a=np.linalg.norm(ringA-ringA.mean(2,keepdims=True),axis=-1).mean(); ringB=S.reshape(m,3,6,3).transpose(0,2,1,3); b=np.linalg.norm(ringB-ringB.mean(2,keepdims=True),axis=-1).mean()
    R=ringA if a<b else ringB; c=R.mean(2,keepdims=True); R=c+(R-c)*thick; S=(R if a<b else R.transpose(0,2,1,3)).reshape(m,18,3); k=np.sort(np.random.default_rng(3).permutation(m)[:int(m*part)]); idx=(k[:,None]*18+np.arange(18)).ravel()
    q=p.copy(S.reshape(-1,3)); n=len(p.v); f0=p.f.reshape(m,15,4); assert (f0//18==np.arange(m)[:,None,None]).all(); q.f=(f0[k]-k[:,None,None]*18+np.arange(len(k))[:,None,None]*18).reshape(-1,4)
    for at,v in list(vars(p).items()):
        if isinstance(v,np.ndarray) and len(v)==n and at!='f': setattr(q,at,v[idx].copy())
    q.v=S.reshape(-1,3)[idx]; q.neu=True; return q
