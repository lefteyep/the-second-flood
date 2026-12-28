"""python voll.py <Name> <Ordner mit P N U J W F .bin aus voll_aus.mjs> [Ziel 340000] : Kampfnetz fuer Szenen verfeinern. Kanten halbieren (laengste zuerst, an gleichen Orten gleich, darum keine Risse)
und alle Punkte auf die Skulptur legen. Bildplaetze, Gewichte und Normalen werden dazwischen gemittelt, Bilder und Normalenbild des Kampfmodells passen also weiter. SKULPTUR=Pfad fuer eine andere pkl. FEST=teil=.02,teil2=.004 : Punkte so nah (m) an diesen Teilen bleiben liegen (Augenglimmen, Haar)."""
import sys,os,re,pickle,numpy as np
from scipy.spatial import cKDTree
name,D=sys.argv[1:3];ZIEL=int(sys.argv[3]) if len(sys.argv)>3 else 340000;B=os.path.expanduser('~/un');F4=np.float32
lies=lambda k,z,t=F4:np.fromfile(f'{D}/{k}.bin',t).reshape(-1,z)
P,N,U,J,W,F=lies('P',3),lies('N',3),lies('U',2),lies('J',4),lies('W',4),lies('F',3,np.uint32).astype(np.int64)
SK=list(pickle.load(open(os.environ.get('SKULPTUR',f'{B}/cache/{name}_1.8.pkl'),'rb')).values());m=re.search(r'^MASS=([.\d]+)',open(f'{B}/skripte/fig_{name}.py').read(),re.M);M=float(m[1]) if m else 1.
sv,sn=[],[];FE=[(np.concatenate([np.asarray(q[3][0],F4) for q in SK if q[0].startswith(t.split('=')[0])])*M,float(t.split('=')[1])) for t in filter(None,os.environ.get('FEST','').split(','))]
for q in SK:
    v,f=np.asarray(q[3][0],F4)*M,np.asarray(q[3][1])
    if not len(f): continue
    f=f[:,:3];c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);vol=np.einsum('ij,ij->',v[f[:,0]]-v.mean(0),c)
    n=np.stack([np.bincount(f.ravel(),np.repeat(c[:,a],3),len(v)) for a in range(3)],1)*(1 if vol>0 else -1);l=np.linalg.norm(n,axis=1);g=l>1e-12;sv.append(v[g]);sn.append((n[g]/l[g,None]).astype(F4))
sv=np.concatenate(sv);sn=np.concatenate(sn)
# Achsen der glb: (x,y,z) der Skulptur -> y oben; Vorzeichen und Reihenfolge durch Abstand suchen
import itertools
i=np.random.default_rng(1).choice(len(P),1500);best=None;T0=cKDTree(sv[::23])
for pe in itertools.permutations(range(3)):
    for s in itertools.product((1,-1),repeat=3):
        A=np.zeros((3,3),F4);A[range(3),pe]=s
        if np.linalg.det(A)<0: continue
        d=np.median(T0.query(P[i]@A)[0])
        if best is None or d<best[0]: best=(d,A)
print('Achsen',best[1].tolist(),'Abstand mm',round(best[0]*1000,2));A=best[1];sv=sv@A.T;sn=sn@A.T;T=cKDTree(sv);FE=[(cKDTree(a@A.T),r) for a,r in FE]
schweiss=lambda P:np.unique(np.round(P*2e4).astype(np.int64),axis=0,return_inverse=True)[1].ravel()
def lege(P,N,grenze):
    w=schweiss(P);k=w.max()+1;z=np.bincount(w,minlength=k);p=np.stack([np.bincount(w,P[:,a],k) for a in range(3)],1)/z[:,None];n=np.stack([np.bincount(w,N[:,a],k) for a in range(3)],1);l=np.linalg.norm(n,axis=1);n/=np.maximum(l,1e-9)[:,None]
    d,j=T.query(p,k=8,workers=4);c=np.einsum('ikj,ij->ik',sn[j],n);wahl=np.argmin(d+(c<.5)*1.,1);r=np.arange(k);j=j[r,wahl];ok=(c[r,wahl]>=.5)&(l>.3*z)&(d[r,wahl]<np.maximum(grenze*2,.012))
    h=np.einsum('ij,ij->i',sv[j]-p,sn[j])*ok;h=np.where(np.abs(h)<=grenze,h,0)
    for t,r_ in FE: h[t.query(p,workers=4)[0]<r_]=0
    print('  gelegt',f'{(h!=0).mean():.0%}','Mittel mm',round(float(np.abs(h).mean()*1000),2));q=p+sn[j]*h[:,None];return q[w].astype(F4)
def teile(P,N,U,J,W,F,L):
    w=schweiss(P);E=F[:,[0,1,1,2,2,0]].reshape(-1,3,2);len_=np.linalg.norm(P[E[...,0]]-P[E[...,1]],axis=2);wa,wb=np.sort(w[E],2).transpose(2,0,1);key=wa*(w.max()+1)+wb
    uk,inv=np.unique(key,return_inverse=True);inv=inv.reshape(key.shape);ml=np.zeros(len(uk));np.maximum.at(ml,inv.ravel(),len_.ravel());s=(ml[inv]>L)&(wa!=wb)
    e=np.sort(E,2);ek=e[...,0]*len(P)+e[...,1];us,first=np.unique(ek[s],return_index=True);ea=us//len(P);eb=us%len(P);mid=np.full(ek.shape,-1);mid[s]=np.searchsorted(us,ek[s])+len(P)
    # Gewichte beider Enden zusammenlegen, die vier staerksten behalten
    JJ=np.concatenate([J[ea],J[eb]],1);WW=np.concatenate([W[ea],W[eb]],1)/2
    for a in range(1,8):
        for b in range(a): g=(JJ[:,a]==JJ[:,b])&(WW[:,a]>0)&(WW[:,b]>0);WW[g,b]+=WW[g,a];WW[g,a]=0
    o=np.argsort(-WW,1)[:,:4];JN=np.take_along_axis(JJ,o,1);WN=np.take_along_axis(WW,o,1);WN/=np.maximum(WN.sum(1,keepdims=True),1e-9);JN[WN<=0]=0
    nn=N[ea]+N[eb];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    n0=len(P);P=np.concatenate([P,(P[ea]+P[eb])/2]);N=np.concatenate([N,nn.astype(F4)]);U=np.concatenate([U,(U[ea]+U[eb])/2]);J=np.concatenate([J,JN]);W=np.concatenate([W,WN])
    out=[F[~s.any(1)]];c=s.sum(1)
    for k in range(3):
        a,b,c_=F[:,k],F[:,(k+1)%3],F[:,(k+2)%3];m0,m1,m2=mid[:,k],mid[:,(k+1)%3],mid[:,(k+2)%3]
        g=(c==1)&s[:,k];out+=[np.stack([a,m0,c_],1)[g],np.stack([m0,b,c_],1)[g]]
        g=(c==2)&~s[:,k];out+=[np.stack([m1,c_,m2],1)[g],np.stack([a,b,m1],1)[g],np.stack([a,m1,m2],1)[g]]
    g=c==3;a,b,c_=F[g].T;m0,m1,m2=mid[g].T;out+=[np.stack(x,1) for x in((a,m0,m2),(m0,b,m1),(m2,m1,c_),(m0,m1,m2))]
    return P,N,U,J,W,np.concatenate(out)
P=lege(P,N,.004)
L=np.quantile(np.linalg.norm(P[F[:,0]]-P[F[:,1]],axis=1),.97)
while len(F)<ZIEL:
    n0=len(F);r=teile(P,N,U,J,W,F,L)
    if len(r[5])>ZIEL*1.12: L*=1.06;continue
    if len(r[5])<n0*1.02: L*=.85;continue
    neu=len(P);P,N,U,J,W,F=r;Q=lege(P,N,min(.010,L*.5));P=Q;L*=.8;print(len(F),'Dreiecke, laengste Kante',round(L*1000,1),'mm')
for k,a in(('P',P),('N',N),('U',U),('J',J),('W',W)): a.astype(F4).tofile(f'{D}/{k}n.bin')
F.astype(np.uint32).tofile(f'{D}/Fn.bin');print('fertig',len(F),len(P))
