"""runde2.py : roh4 -> roh5: new cloak and anvil with the paint of the old ones, calmer skin, arm scars, nose and lips fuller, feet broader"""
import pickle,numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix,diags; from sd import K,noise
S=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
P=pickle.load(open('/root/w/painted_g_roh4.pkl','rb')); L=lambda k:pickle.load(open(f'gorrak/{k}.pkl','rb'))
def erbe(N,A):
    V=np.concatenate([p.v for p in A]); T=cKDTree(V)
    for p in N:
        d,i=T.query(p.v,4,workers=4); w=1/(d+.0008)**2; w/=w.sum(1,keepdims=True)
        for k in('col','rough','metal','team','glow'): a=np.concatenate([getattr(q,k) for q in A]); setattr(p,k,np.einsum('ij,ij...->i...',w,a[i]))
cl=[i for i,p in enumerate(P) if p.name in('cape','capelang')]; N=L('cape')+L('cape2'); assert len(cl)==len(N); erbe(N,[P[i] for i in cl])
for i,p in zip(cl,N): P[i]=p
an=[i for i,p in enumerate(P) if p.name=='anvil' and str(p.bone)=='armL']; N=L('anvil'); assert len(an)==len(N)==1; erbe(N,[P[an[0]]]); P[an[0]]=N[0]
def glatt(v,f,n,s=.6):
    e=np.concatenate([f[:,[i,(i+1)%f.shape[1]]] for i in range(f.shape[1])]); e=np.concatenate([e,e[:,::-1]]); e=e[e[:,0]!=e[:,1]]; W=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),)*2).tocsr(); W=diags(1/np.maximum(np.asarray(W.sum(1)).ravel(),1))@W; x=v.astype(float)
    for _ in range(n): x=x+s*(W@x-x)
    return x
cy={s:np.mean([p.v[:,1].mean() for p in P if p.name=='claw' and str(p.bone)=='toes'+'LR'[s<0]]) for s in(1,-1)}; print('feet',cy)
def fuss(v):
    v=v.copy(); s=np.where(v[:,1]>=0,1,-1); c=np.where(s>0,cy[1],cy[-1]); w=1-S(.12,.36,v[:,2]); v[:,1]+=(v[:,1]-c)*.16*w; v[:,0]+=np.maximum(v[:,0]-.05,0)*.10*w; return v
NARBE=[('v',(100,392),(118,447)),('v',(92,440),(120,402)),('v',(52,478),(98,508)),('v',(415,442),(450,418)),('v',(455,508),(490,470)),('s',(712,458),(787,405))]
for p in P:
    if p.name in('arm','body'):
        g=glatt(p.v,p.f,30); p.v=(p.v+(g-p.v)*.36).astype(p.v.dtype)
        r=np.random.default_rng(1).integers(0,len(p.v),60000); c=np.maximum(p.col,1e-4); b=np.exp(np.stack([np.log(c[r])[cKDTree(p.v[r]).query(p.v,160,workers=4)[1],k].mean(1) for k in range(3)],1)); m=np.exp(np.log(b).mean(0)); b=m*(b/m)**.6; p.col=b*np.clip(c/np.maximum(b,1e-4),.3,2.2)**.5
        rr=np.random.default_rng(2).integers(0,len(p.v),30000); i=cKDTree(p.v[rr]).query(p.v,130,workers=4)[1]; h=((p.v-p.v[rr][i].mean(1))*np.nan_to_num(p.normals())).sum(1); h=(h-np.median(h))/(h.std()+1e-9); p.col=p.col*np.exp(.24*np.clip(h,-2.2,1.6))[:,None]*np.array([1.07,1.,.86])      # muscles stand out: tops lighter, hollows darker
        n=np.nan_to_num(p.normals()); q=p.v/K; tief=np.zeros(len(q))
        if p.name=='arm':
            for a,A,B in NARBE:
                X=np.stack([q[:,1]+270 if a=='v' else 790-q[:,0],850-q[:,2]],1); A,B=np.array(A,float),np.array(B,float); e=B-A; t=np.clip((X-A)@e/(e@e),0,1); d=np.linalg.norm(X-A-t[:,None]*e+2.2*noise(q,.07,9)[:,None],axis=1); w=np.exp(-(d/(3.6*np.sin(np.pi*np.clip(t,.12,.88))+.6))**2)*S(.15,.45,n[:,0] if a=='v' else n[:,1]); tief=np.maximum(tief,w)
        p.narbe=tief; p.v=(p.v+n*(tief*.0022)[:,None]).astype(p.v.dtype)
    if p.name=='body' or (p.name=='claw' and str(p.bone).startswith('toes')): p.v=fuss(p.v).astype(p.v.dtype)
    if p.name=='head':
        x,y,z=p.v.T; f=S(.62,.72,x); d=.030*np.exp(-(y/.075)**2-((z-1.612)/.048)**2)+.012*np.exp(-(y/.10)**2-((z-1.53)/.05)**2); p.v[:,0]+=f*d
pickle.dump(P,open('/root/w/painted_g_roh5.pkl','wb'),4)
