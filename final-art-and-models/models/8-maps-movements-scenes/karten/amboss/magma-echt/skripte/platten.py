# Kruste des Magmas: starre Schollen treiben auf dem zähen Strom (strom.py), reißen auf, überschieben sich; in den Rissen liegt frische Glut, die abkühlt und an die Schollen anwächst.
# python3 platten.py   liest strom.npz, schreibt kruste.npy (Bilder x M x M x 2: Glut, Relief)
import numpy as np,cv2,time
from numba import njit
S=np.load('strom.npz'); VX,VY,VH,VT=S['VX'],S['VY'],S['VH'],S['VT']; DS,L,K0,K,F=float(S['DS']),float(S['L']),float(S['K0']),float(S['K']),int(S['F']); N=VX.shape[1]
M,LP=768,14.4; dx=LP/M; rng=np.random.default_rng(11); ax=((np.arange(M)+.5)*dx-LP/2+L/2)/L*N-.5; mx,my=[a.astype(np.float32) for a in np.meshgrid(ax,ax)]
hoch=lambda a:cv2.remap(a,mx,my,cv2.INTER_CUBIC)
def rau(k,s=0): 
    r=np.random.default_rng(100+k+s); return cv2.resize(r.random((k,k)).astype(np.float32),(M,M),interpolation=cv2.INTER_CUBIC)
R1=rau(24)*.55+rau(60)*.45; R2=rau(90)*.5+rau(190)*.5; R3=rau(9)
YY,XX=np.mgrid[0:M,0:M].astype(np.float32)
@njit(cache=True)
def schritt(ID,AG,HO,nID,nAG,nHO,vx,vy,nass,T,ox,oy,le,geb,dt,dx,t,R1,R2,na):
    M=ID.shape[0]
    # flüssige Haut wandert mit dem Strom
    for j in range(M):
        for i in range(M):
            nID[j,i]=-1; nHO[j,i]=0.; nAG[j,i]=0.
            if not nass[j,i]: continue
            y=j-vy[j,i]*dt/dx; x=i-vx[j,i]*dt/dx; jj=int(y); ii=int(x)
            if jj<0 or ii<0 or jj>=M-1 or ii>=M-1: continue
            fy=y-jj; fx=x-ii; s=0.
            for a in range(2):
                for b in range(2):
                    w=(fy if a else 1-fy)*(fx if b else 1-fx)
                    if nass[jj+a,ii+b] and ID[jj+a,ii+b]<0: s+=w*AG[jj+a,ii+b]
            nAG[j,i]=s+dt
    # Schollen: mittlere Strömung, ganze Bildpunkte
    sx=np.zeros(na); sy=np.zeros(na); ct=np.zeros(na)
    for j in range(M):
        for i in range(M):
            k=ID[j,i]
            if k>=0: sx[k]+=vx[j,i]; sy[k]+=vy[j,i]; ct[k]+=1
    mxs=np.zeros(na,np.int64); mys=np.zeros(na,np.int64)
    for k in range(na):
        if ct[k]>0:
            ox[k]+=sx[k]/ct[k]*dt/dx; oy[k]+=sy[k]/ct[k]*dt/dx; mxs[k]=int(np.round(ox[k])); mys[k]=int(np.round(oy[k])); ox[k]-=mxs[k]; oy[k]-=mys[k]
    for j in range(M):
        for i in range(M):
            k=ID[j,i]
            if k<0: continue
            y=j+mys[k]; x=i+mxs[k]
            if y<1 or x<1 or y>=M-1 or x>=M-1 or not nass[y,x]: continue
            q=nID[y,x]
            if q>=0 and q!=k:                       # Überschiebung: die ältere Scholle bleibt oben und wölbt sich
                if geb[q]<geb[k]: nHO[y,x]=min(1.,nHO[y,x]+.10); continue
                nHO[y,x]=min(1.,HO[j,i]+.10)
            else: nHO[y,x]=HO[j,i]
            nID[y,x]=k; nAG[y,x]=AG[j,i]+dt
    return ct
@njit(cache=True)
def wachsen(ID,AG,HO,nass,fest,PAT,R1,rnd,vk):
    M=ID.shape[0]; n=0
    for j in range(1,M-1):
        for i in range(1,M-1):
            if nass[j,i] and ID[j,i]<0 and AG[j,i]>.22:      # Haarspalten, die nicht weiter aufgehen, sind keine Risse
                w=0
                for a,b in ((0,1),(1,0),(1,1),(1,-1)):
                    p1=ID[j+a,i+b]; p2=ID[j-a,i-b]
                    if p1>=0 and p2>=0: w=1; ID[j,i]=p1; AG[j,i]=max(AG[j,i],min(AG[j+a,i+b],AG[j-a,i-b])); HO[j,i]=HO[j+a,i+b]; break
                    if AG[j,i]>.6 and 1<j<M-3 and 1<i<M-3 and p1>=0 and ID[j-2*a,i-2*b]>=0: w=1; ID[j,i]=p1; AG[j,i]=max(AG[j,i],min(AG[j+a,i+b],AG[j-2*a,i-2*b])); break
                if w: continue
            if nass[j,i] and ID[j,i]<0 and AG[j,i]>fest[j,i]:
                k=-1; a=rnd[j,i]
                for q in range(4):
                    r=(q+a)%4; jj=j+(1 if r==0 else -1 if r==1 else 0); ii=i+(1 if r==2 else -1 if r==3 else 0)
                    if ID[jj,ii]>=0: k=ID[jj,ii]; break
                if k>=0: ID[j,i]=k; HO[j,i]=PAT[j,i]; n+=1
                elif AG[j,i]>fest[j,i]*1.12: ID[j,i]=vk[j,i]; HO[j,i]=PAT[j,i]; n+=1
    return n
ID=np.full((M,M),-1,np.int32); AG=np.zeros((M,M),np.float32); HO=np.zeros((M,M),np.float32); nID=ID.copy(); nAG=AG.copy(); nHO=HO.copy()
MAX=400000; ox=np.zeros(MAX); oy=np.zeros(MAX); le=np.zeros(MAX); geb=np.full(MAX,1e9); na=0
zeit=K0*(np.exp(np.arange(F)/K)-1); B=[]; ZT=[]; t=0.; z0=time.time(); k=0; saatzeit=-9.
def keime(d,s):                                      # Zellen für neue Schollen, zackig verzerrt
    r=np.random.default_rng(s); n=int((M/d)**2); p=r.random((n,2))*M; I=np.zeros((M,M),np.uint8)+255; ix=p.astype(int); I[ix[:,1],ix[:,0]]=0
    _,lb=cv2.distanceTransformWithLabels(I,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); w=.16*d
    return cv2.remap(lb.astype(np.float32),XX+(R1-.5)*w*5+(R2-.5)*w*2,YY+(R1.T-.5)*w*5+(R2.T-.5)*w*2,cv2.INTER_NEAREST).astype(np.int32)
ST=R1*.5+R2*.5; RR=np.hypot(XX-M/2,YY-M/2)*dx; spaltz=0
while k<F:
    dt=.03 if t<3 else .05 if t<9 else .1; u=min(t/DS,VX.shape[0]-1.001); a=int(u); f=u-a; mi=lambda V:hoch(V[a]*(1-f)+V[a+1]*f); vx,vy,h,T=mi(VX),mi(VY),mi(VH),np.clip(mi(VT),0,1)
    nass=h>.028+.05*(R1-.5)*(1-T)*0
    ct=schritt(ID,AG,HO,nID,nAG,nHO,vx,vy,nass,T,ox,oy,le,geb,dt,dx,t,R1,R2,na+1); ID,nID=nID,ID; AG,nAG=nAG,AG; HO,nHO=nHO,HO; 
    if t-saatzeit>.35: vk=keime(50 if t<2 else 66,int(t*100)); vk=vk+na; o=na; na=int(vk.max())+1; geb[o:na]=t; saatzeit=t
    fest=.78*(.15+1.1*R3+.35*R1+.35*R2)*(.55+.9*T**2)*(1+.25*np.exp(-t))*(.40+.60*np.clip(cv2.distanceTransform(nass.astype(np.uint8),cv2.DIST_L2,5)*dx/1.3,0,1));   # am Rand erkaltet die Haut zuerst 
    PAT=(.30*(.5+.5*np.sin(2*np.pi*(RR/.15+7*R3+2.2*R1+t*.3)))*np.clip(R3.T*3-1,0,1)+.22*R2+.12*R1).astype(np.float32)   # Seilfalten quer zum Strom, dazu grobes Korn; bleibt an der Scholle
    for _ in range(3): wachsen(ID,AG,HO,nass,fest,PAT,R1,rng.random((M,M),np.float32)*4//1,vk)
    # Seilfalten: heiße junge Haut wird quer zum Strom gefaltet
    # Schollen reißen, wenn der Strom unter ihnen auseinanderläuft
    if t>spaltz:
        spaltz=t+.15; g=ID>=0; ids=ID[g]; yy=YY[g]; xx=XX[g]; n=na; c=np.bincount(ids,minlength=n).astype(float); c1=np.maximum(c,1); m=lambda q:np.bincount(ids,q,minlength=n)/c1
        cx,cy,ux,uy=m(xx),m(yy),m(vx[g]),m(vy[g]); X_=xx-cx[ids]; Y_=yy-cy[ids]; sxx,syy,sxy=m(X_*X_)+1,m(Y_*Y_)+1,m(X_*Y_); dvx=vx[g]-ux[ids]; dvy=vy[g]-uy[ids]
        ex=(m(dvx*X_)/sxx); ey=(m(dvy*Y_)/syy); es=.5*(m(dvx*Y_)/syy+m(dvy*X_)/sxx); d=np.sqrt(((ex-ey)/2)**2+es**2); l1=(ex+ey)/2+d; w=.5*np.arctan2(2*es,ex-ey); gr=np.sqrt(c)*dx
        le[:n]+=np.maximum(l1,0)/dx*.15*gr*dx*0+np.maximum(l1/dx,0)*.15*gr       # Weg, um den die Scholle auseinandergezogen würde
        bruch=np.where((le[:n]>.15)&(gr>.62))[0]
        if len(bruch):
            neu=np.full(n,-1); neu[bruch]=np.arange(len(bruch))+na; geb[na:na+len(bruch)]=geb[bruch]; ox[na:na+len(bruch)]=ox[bruch]; oy[na:na+len(bruch)]=oy[bruch]; na+=len(bruch); le[bruch]=0
            q=neu[ids]; s=(q>=0); e=X_*np.cos(w[ids])+Y_*np.sin(w[ids])+(R1[g]-.5)*26+(R2[g]-.5)*12; ids=np.where(s&(e>0),q,ids); ID[g]=ids
            # feiner Anfangsriss
            e2=s&(np.abs(e)<1.1); G=np.zeros((M,M),bool); G[g]=e2; ID[G]=-1; AG[G]=0
        # Schollen mit gleicher Fahrt wachsen zusammen
        n=na; pa=[]
        for A_,B_ in ((ID[1:],ID[:-1]),(ID[:,1:],ID[:,:-1])):
            q=(A_!=B_)&(A_>=0)&(B_>=0); pa.append(np.stack([np.minimum(A_[q],B_[q]),np.maximum(A_[q],B_[q])],1))
        pa=np.concatenate(pa)
        if len(pa):
            kk,zz=np.unique(pa[:,0].astype(np.int64)*n+pa[:,1],return_counts=True); p0,p1=kk//n,kk%n; c=np.bincount(ID[ID>=0],minlength=n); g=ID>=0; ids=ID[g]; c1=np.maximum(c,1); ux=np.bincount(ids,vx[g],minlength=n)/c1; uy=np.bincount(ids,vy[g],minlength=n)/c1
            dv=np.hypot(ux[p0]-ux[p1],uy[p0]-uy[p1]); gm=np.sqrt(c[p0]+c[p1])*dx; kl=np.sqrt(np.minimum(c[p0],c[p1]))*dx
            ok=((dv<.012)&(gm<1.7)&(zz>8))|(dv<.004)|(kl<.13); um=np.arange(n)
            for a_,b_,in zip(p0[ok],p1[ok]):
                a_,b_=(a_,b_) if c[a_]>=c[b_] else (b_,a_)
                if um[a_]==a_ and um[b_]==b_: um[b_]=a_
            ID[g]=um[ids]
    # Schlieren der flüssigen Haut
    sx_,sy_=XX-(vx*dt/dx).astype(np.float32),YY-(vy*dt/dx).astype(np.float32); ST=cv2.remap(ST,sx_,sy_,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); ST+=(np.roll(R1*.5+R2*.5,(int(t*9)*7%M,int(t*9)*13%M),(0,1))-ST)*(.9*dt)
    t+=dt
    if t>=zeit[k]:
        offen=(ID<0)&nass; dist=cv2.distanceTransform((~offen).astype(np.uint8),cv2.DIST_L2,5)*dx; B.append((ID.copy(),AG.copy(),HO.copy(),h.astype(np.float32),T.astype(np.float32),dist.astype(np.float32),nass.copy(),ST.copy(),vx.astype(np.float32),vy.astype(np.float32))); ZT.append(t); k+=1
        if k%6==0: print(k,'t %.1f'%t,'offen %.2f'%(offen.sum()/max(1,nass.sum())),'Schollen',len(np.unique(ID)),'%.0fs'%(time.time()-z0),flush=True)
np.savez('platten.npz',ID=np.stack([b[0] for b in B]),AG=np.stack([b[1] for b in B]),HO=np.stack([b[2] for b in B]),H=np.stack([b[3] for b in B]),T=np.stack([b[4] for b in B]),D=np.stack([b[5] for b in B]),NA=np.stack([b[6] for b in B]),ST=np.stack([b[7] for b in B]),VX=np.stack([b[8] for b in B]),VY=np.stack([b[9] for b in B]),zeit=zeit,LP=LP)
