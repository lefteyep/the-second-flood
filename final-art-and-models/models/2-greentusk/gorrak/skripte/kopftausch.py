"""kopftausch.py : new head shape, paint taken over from the painted head"""
import pickle,numpy as np; from scipy.spatial import cKDTree
P=pickle.load(open('/root/w/painted_g_roh2b.pkl','rb')); N=pickle.load(open('gorrak/head.pkl','rb'))[0]; i=[k for k,p in enumerate(P) if p.name=='head'][0]; A=P[i]; T=cKDTree(A.v); d,j=T.query(N.v,4,workers=4); w=1/(d+.0006)**2; w/=w.sum(1,keepdims=True)
for k in('col','rough','metal','team','glow'): a=getattr(A,k); setattr(N,k,np.einsum('ij,ij...->i...',w,a[j]))

import gorrak as G
def ab(v):
    q=(v/G.K-G.EG)/G.HSC+G.EW; d=np.full(len(q),99.)
    for s in(1,-1):
        for a,b in((G.H(526,s*28,394),G.H(510,s*42.5,397)),(G.H(510,s*42.5,397),G.H(503,s*51.5,391.5))): e=b-a; t=np.clip((q-a)@e/(e@e),0,1); d=np.minimum(d,np.linalg.norm(q-a-t[:,None]*e,axis=1))
    return d,q
dN,qN=ab(N.v); dA,qA=ab(A.v); sat=A.col[:,1]-A.col[:,2]; ok=(dA>21)&(qA[:,2]<805-372)&(qA[:,0]<G.H(500,0,0)[0])&(A.col[:,1]>A.col[:,0]*.92)&(A.col.mean(1)<np.percentile(A.col.mean(1),90)); print('skin source',ok.sum()); I=np.flatnonzero(ok); r=np.random.default_rng(2); m=np.flatnonzero(dN<22); T2=cKDTree(A.v[I]); off=r.normal(0,1,(1,3)); _,j2=T2.query(N.v[m],40,workers=4); c=A.col[I][j2].mean(1); f=np.clip((22-dN[m])/4,0,1)[:,None]; n_=1+.35*G.noise(N.v[m]/G.K,.12,5)+.25*G.noise(N.v[m]/G.K,.5,6); N.col[m]=N.col[m]*(1-f)+c*n_[:,None]*f

g=np.full(len(qN),99.)
for s in(1,-1): c=G.H(498,s*36,401.5); a=G.nrm(G.H(494,s*50,404)-G.H(504,s*28,400)); e=(qN-c)@a; rr=np.linalg.norm(qN-c-e[:,None]*a,axis=1); g=np.minimum(g,np.hypot(e,np.minimum(np.abs(rr-13),99)*(rr>9)))

for s in(1,-1):      # ears: hide outside, dull flesh inside
    b=G.H(546,s*44,341); t=G.H(566,s*76,322); e=t-b; u=np.clip((qN-b)@e/(e@e),0,1); d=np.linalg.norm(qN-b-u[:,None]*e,axis=1); m=np.flatnonzero((d<17)&(np.abs(qN[:,1]-G.O.HC)>45)); _,j2=T2.query(N.v[m],40,workers=4); c=A.col[I][j2].mean(1); n_=np.nan_to_num(N.normals())[m]; inn=np.clip((n_@G.nrm(G.A(.86,s*.35,.10))-.35)*1.6,0,1)*np.clip((12-d[m])/4,0,1); f=np.clip((17-d[m])/4,0,1)[:,None]; c=c*(1+.3*G.noise(N.v[m]/G.K,.2,5))[:,None]; c=c*(1-inn[:,None])+c.mean(1,keepdims=True)*np.array([1.25,.80,.55])*.8*inn[:,None]; N.col[m]=N.col[m]*(1-f)+c*f
h=0
for s in(1,-1): h=np.maximum(h,np.exp(-(((qN-G.H(478,s*13.5,340))/np.array([9,6.5,6.5]))**2).sum(1)**2))
N.loch=h
N.gaumen=np.clip((9-g)/4,0,1)
P[i]=N; pickle.dump(P,open('/root/w/painted_g_roh3.pkl','wb'),4); print(len(A.v),len(N.v))
