# Zähes Magma aus dem Mittelblock: dünne Schicht mit Fließgrenze und wärmeabhängiger Zähigkeit über Block und Bodenfugen.
# python3 magma.py <netze.json> <bahn_h.npy> <ziel.json>   schreibt Höhe, Wärme und Weg der Oberfläche für 28 Zeitpunkte (enger am Anfang)
import sys,json,base64,gzip,numpy as np,cv2,time
from numba import njit
N,L,F,K0,HM,DM=176,16.0,44,1.0,1.8,1.6; K=(F-1)/np.log(1+42/K0); dx=L/N; ax=(np.arange(N)+.5)*dx-L/2; X,Z=np.meshgrid(ax,ax)
v=json.load(open(sys.argv[1]))['stern']; q=np.frombuffer(base64.b64decode(v['p']),np.uint16).reshape(-1,3)/65535*v['s']+np.array(v['o']); I=np.frombuffer(base64.b64decode(v['i']),np.uint32 if v.get('w') else np.uint16).reshape(-1,3)
b=np.zeros((N,N)); S=4; px=lambda a:(a+L/2)/dx
for t in I:                                              # Höhenbild des Blocks
    P=q[t]; u=px(P[:,0])-.5; w=px(P[:,2])-.5; x0,x1=max(0,int(np.ceil(u.min()))),min(N-1,int(u.max())); y0,y1=max(0,int(np.ceil(w.min()))),min(N-1,int(w.max()))
    if x1<x0 or y1<y0: continue
    d=(w[1]-w[2])*(u[0]-u[2])+(u[2]-u[1])*(w[0]-w[2])
    if abs(d)<1e-9: continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); l0=((w[1]-w[2])*(gx-u[2])+(u[2]-u[1])*(gy-w[2]))/d; l1=((w[2]-w[0])*(gx-u[2])+(u[0]-u[2])*(gy-w[2]))/d; l2=1-l0-l1; m=(l0>-.01)&(l1>-.01)&(l2>-.01); h=l0*P[0,1]+l1*P[1,1]+l2*P[2,1]
    s=b[y0:y1+1,x0:x1+1]; s[m]=np.maximum(s[m],h[m])
B=16.5; H=np.load(sys.argv[2]).astype(np.float32); n=H.shape[0]; M=np.float32(((np.stack([X,Z],-1)+B)/(2*B)*n-.5)); H=cv2.GaussianBlur(H,(0,0),n/(2*B)*dx*.45); fug=cv2.remap(H,M[...,0],M[...,1],1); fug=np.clip((np.median(fug)-fug)/(np.percentile(H,50)-np.percentile(H,2)+1e-9),0,1)
grund=np.where(b>.05,b,-.42*np.clip(cv2.GaussianBlur(fug,(0,0),1.1)*1.5,0,1)); rng=np.random.default_rng(5); r=np.hypot(X,Z)
wul=sum(cv2.resize(rng.random((k,k)),(N,N),interpolation=cv2.INTER_CUBIC)*a for k,a in((5,.6),(11,.4))); 
rau=sum(cv2.resize(rng.random((k,k)),(N,N),interpolation=cv2.INTER_CUBIC)*a for k,a in((7,.40),(14,.34),(30,.26)))-.5; grund=grund+np.where(b>.05,.25,.50)*rau   # unebener Grund: der Strom bildet Zungen
ORTE=[(.1,0,.75,1.),(-1.5,.9,.4,.55),(1.35,-1.2,.4,.6),(1.2,1.5,.4,.6),(-1.3,-1.4,.4,.55),(0.,-1.7,.35,.45),(.3,1.75,.35,.5)]  # Austritte auf dem Block: x, z, Weite, Anteil
oben=np.stack([np.exp(-(((X-x)/w)**2+((Z-z)/w)**2))*(.6+wul) for x,z,w,a in ORTE]); oben=np.stack([o/(o.sum()*dx*dx)*ORTE[i][3] for i,o in enumerate(oben)])
rand=np.exp(-((r-2.9)/.45)**2)*np.clip(wul*1.6-.30,.15,1); rand/=rand.sum()*dx*dx
FU=np.clip(cv2.GaussianBlur(fug,(0,0),1.1)*1.5,0,1); zun=np.zeros((N,N))                 # Zungen: späte Ausbrüche dort, wo der Rand eine Bodenfuge trifft
for w in np.arange(10)*2*np.pi/10+.2:
    d=np.abs(np.angle(np.exp(1j*(np.arctan2(Z,X)-w)))); m_=(d<.3)&(r>3.6)&(r<4.9); j,i=np.unravel_index(np.argmax(np.where(m_,FU+.0*r,-1)),FU.shape)
    if FU[j,i]>.25: zun+=np.exp(-((X-X[j,i])**2+(Z-Z[j,i])**2)/.3**2)*rng.uniform(.5,1.2)
zun/=max(zun.sum()*dx*dx,1e-9); print('Fugen',FU.max(),(FU>.25).mean(),zun.max())
@njit(cache=True)
def lauf(h,T,U,V,g,qo,qr,qz,fu,t,te,dx,G,VX,VY,VH,VT,DS):
    N=h.shape[0]; fx=np.zeros((N+1,N+1)); fy=np.zeros((N+1,N+1)); hn=h.copy(); E=np.zeros((N,N)); st=0
    while t<te-1e-9:
        dm=.02; nr=int(t/DS)
        if nr<VX.shape[0] and VH[nr,0,0]<0:
            for j in range(N):
                for i in range(N): VH[nr,j,i]=h[j,i]; VT[nr,j,i]=T[j,i]
                if j<N: 
                    for i in range(N): VX[nr,j,i]=1.5*.5*(fx[j,i]+fx[j,i+1])/(h[j,i]+.03); VY[nr,j,i]=1.5*.5*(fy[j,i]+fy[j+1,i])/(h[j,i]+.03)

        for j in range(1,N):
            for i in range(1,N):
                for a in range(2):
                    jj=j-(a==1); ii=i-(a==0); s1=g[j,i]+h[j,i]; s0=g[jj,ii]+h[jj,ii]; d=(s1-s0)/dx
                    up=h[jj,ii] if d<0 else h[j,i]; tp=T[jj,ii] if d<0 else T[j,i]; hh=min(up,max(0.,max(s0,s1)-max(g[j,i],g[jj,ii]))); f=0.
                    if hh>1e-4:
                        tau=hh*abs(d); ty=(.030+.13*(1-tp)**2)*(1-.75*fu[j,i]); y=max(0.,1-ty/(tau+1e-9)); D=min(6.,G*np.exp(-5.2*(1-tp))*hh**3+.0)*y*y; f=-D*d
                        lim=.9*hh; 
                        if abs(f)>lim*2.6: f=np.sign(f)*lim*2.6
                        if D>dm: dm=D
                    if a==0: fx[j,i]=f
                    else: fy[j,i]=f
        dt=min(.2*dx*dx/dm,.02,te-t); qa=(8.0*np.exp(-t/.7))*(t<9.); qw=np.zeros(qo.shape[0]);
        for i in range(qo.shape[0]): qw[i]=qa*.45+2.6*max(0.,1-t/9.)*max(0.,np.sin(t*(1.1+.17*i)+i*2.4))**2; qb=9.*np.exp(-t/.22); qf=.42*(t>2.5)*max(0.,1-(t-2.5)/22.)
        for j in range(1,N-1):
            for i in range(1,N-1):
                o=h[j,i]*T[j,i]; q=qb*qr[j,i]+(qf*2.2*qz[j,i] if h[j,i]>.03 else 0.)
                for a in range(qo.shape[0]): q+=qw[a]*qo[a,j,i]
                q*=dt; dh=(fx[j,i]-fx[j,i+1]+fy[j,i]-fy[j+1,i])*dt/dx
                e=(fx[j,i]*(T[j,i-1] if fx[j,i]>0 else T[j,i])-fx[j,i+1]*(T[j,i] if fx[j,i+1]>0 else T[j,i+1])+fy[j,i]*(T[j-1,i] if fy[j,i]>0 else T[j,i])-fy[j+1,i]*(T[j,i] if fy[j+1,i]>0 else T[j+1,i]))*dt/dx
                hn[j,i]=max(0.,h[j,i]+dh+q); E[j,i]=o+e+q
        for j in range(1,N-1):
            for i in range(1,N-1):
                x=hn[j,i]; h[j,i]=x
                if x>1e-3: T[j,i]=min(1.,max(0.,E[j,i]/x)); T[j,i]=max(0.,T[j,i]-dt*.0095*(.35+T[j,i])/(x+.09)); U[j,i]+=dt*1.5*.5*(fx[j,i]+fx[j,i+1])/(x+.03); V[j,i]+=dt*1.5*.5*(fy[j,i]+fy[j+1,i])/(x+.03)
                else: T[j,i]=0.
        t+=dt; st+=1
    return st
DS=.1; NS=430; VX,VY,VT=[np.zeros((NS,N,N),np.float32) for _ in range(3)]; VH=np.full((NS,N,N),-1.,np.float32)
h=np.zeros((N,N)); T=np.zeros((N,N)); t=0.; A=np.zeros((F,N,N,4),np.uint8); z=time.time(); alt=None
for k in range(F):
    te=K0*(np.exp(k/K)-1); U=np.zeros((N,N)); V=np.zeros((N,N)); st=lauf(h,T,U,V,grund,oben,rand,zun,FU,t,te,dx,75.,VX,VY,VH,VT,DS) if k else 0; t=te
    w=lambda a:cv2.GaussianBlur(a,(0,0),.8)
    A[k,...,0]=np.clip(np.sqrt(np.maximum(w(h),0)/HM)*255,0,255); A[k,...,1]=np.clip(w(np.where(h>.004,T,0))*255,0,255)
    if k:                                                # Weg von Bild k-1 nach k steht in Bild k-1
        A[k-1,...,2]=np.clip(w(U)/DM*127+128,0,255); A[k-1,...,3]=np.clip(w(V)/DM*127+128,0,255)
    print(k,'t %.2f'%t,'Schritte',st,'Menge %.1f'%(h.sum()*dx*dx),'r %.1f'%(r[h>.03].max() if (h>.03).any() else 0),'hmax %.2f'%h.max(),'Boden %.2f'%(h[(r>3.4)&(h>.03)].mean() if ((r>3.4)&(h>.03)).any() else 0),'T %.2f'%(T[h>.03].mean() if (h>.03).any() else 0),'Weg %.2f'%np.hypot(U,V).max(),'%.0fs'%(time.time()-z),flush=True)
A[-1,...,2:]=128
json.dump(dict(n=N,f=F,l=L,k0=K0,k=K,hm=HM,dm=DM,g=base64.b64encode(np.clip(b/2.5*255,0,255).astype(np.uint8).tobytes()).decode(),d=base64.b64encode(gzip.compress(A.tobytes(),9)).decode()),open(sys.argv[3],'w'))
np.savez('/root/lava/strom.npz',VX=VX,VY=VY,VH=VH,VT=VT,A=A,b=b,DS=DS,L=L,K0=K0,K=K,F=F,HM=HM,DM=DM); P=[np.hstack([cv2.applyColorMap(A[k,...,1],cv2.COLORMAP_INFERNO)//2+A[k,...,:1]//2 for k in range(i,i+7)]) for i in range(0,42,7)]; cv2.imwrite('/tmp/mag.png',np.vstack(P))
