"""Malt eine gerechnete Farbtextur Pinselstrich fuer Pinselstrich nach (grob nach fein), Striche folgen Kanten und Fugen.
Ergebnis: Farbe und Farbauftrag (Hoehe der Borstenspuren) fuer die Normalkarte. Aufruf: malen.py <name> [Ausschnitt]"""
import sys,os,cv2,numpy as np
OUT='/root/w/out/'
def pinsel(L,B,n=36,arten=4,seed=0):
    """Stempel: Deckung und Borstenrelief, je Richtung und Art"""
    r=np.random.default_rng(seed); S=int(np.ceil(np.hypot(L,B)))+3; S+=1-S%2; c=S//2; yy,xx=np.mgrid[-c:c+1,-c:c+1].astype(np.float32); T=[]
    for a in range(n):
        w=a/n*np.pi; u=xx*np.cos(w)+yy*np.sin(w); v=-xx*np.sin(w)+yy*np.cos(w); Z=[]
        for k in range(arten):
            q=np.random.default_rng(seed+k*7+1); vv=v+.12*B*np.sin(u/L*3+k*2); bor=np.interp(vv,np.linspace(-B/2,B/2,max(5,int(B/1.3))),q.uniform(0,1,max(5,int(B/1.3)))); e=L/2*(.80+.32*bor); al=np.clip((B/2-np.abs(vv))/1.1+.2,0,1)*np.clip((e-np.abs(u))/(L*.10)+.1,0,1); tr=np.clip(1-(u/L+.5)*.55*(1-bor),0,1); al=al*np.where(u>0,tr,1); h=(bor-.5)*al+.35*np.exp(-((np.abs(vv)-B*.40)/(B*.10+.4))**2)*al; Z.append((al.astype(np.float32)[...,None],h.astype(np.float32)))
        T.append(Z)
    return T,c
def malen(C,res,seed=1,lagen=((.62,.20,1.),(.34,.115,.8),(.17,.06,.55)),wert=.055,ton=.022,rest=.18):
    """C float RGB 0..1, res Meter je Pixel"""
    r=np.random.default_rng(seed); H,W=C.shape[:2]; g=cv2.cvtColor(C,cv2.COLOR_RGB2GRAY); k=.05/res; gb=cv2.GaussianBlur(g,(0,0),max(1,k)); gx=cv2.Sobel(gb,cv2.CV_32F,1,0); gy=cv2.Sobel(gb,cv2.CV_32F,0,1); s=max(1.5,.10/res); J=[cv2.GaussianBlur(q,(0,0),s) for q in(gx*gx,gy*gy,gx*gy)]; th=.5*np.arctan2(2*J[2],J[0]-J[1])+np.pi/2; koh=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/(J[0]+J[1]+1e-7)
    n=cv2.resize(r.normal(0,1,(max(4,int(H*res/1.1)),max(4,int(W*res/1.1)))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*1.3; P=cv2.GaussianBlur(C,(0,0),.10/res); D=np.zeros((H,W),np.float32)
    for li,(L,B,dichte) in enumerate(lagen):
        lp,bp=L/res,max(2.2,B/res); T,c=pinsel(lp,bp,seed=seed+li); Q=cv2.GaussianBlur(C,(0,0),max(.6,bp*.22)); N=int(H*W/(lp*bp)*2.3*dichte)
        if li: # feine Striche nur dort, wo das Bild noch abweicht
            F=cv2.GaussianBlur(np.abs(Q-P).mean(-1),(0,0),max(1,bp*.5)); t=np.quantile(F[::8,::8],.45)
        Y=r.integers(0,H,N); X=r.integers(0,W,N)
        if li: m=F[Y,X]>t*r.uniform(.6,1.5,N); Y=Y[m];X=X[m]
        a=np.where(r.random(len(X))<np.clip(koh[Y,X]*1.5-.2,0,1),th[Y,X],n[Y,X]*1.2)+r.normal(0,.16,len(X)); ai=np.round(a/np.pi*36).astype(int)%36; ar=r.integers(0,4,len(X)); col=Q[Y,X]*(1+r.normal(0,wert,(len(X),1)))*(1+np.outer(r.normal(0,ton,len(X)),[1,.1,-1.1])); col=col.astype(np.float32); st=.88 if li else .95; ho=B*.5
        for y,x,i,k_,q in zip(Y.tolist(),X.tolist(),ai.tolist(),ar.tolist(),col):
            y0,y1,x0,x1=y-c,y+c+1,x-c,x+c+1; A,h=T[i][k_]
            if y0<0 or x0<0 or y1>H or x1>W: a0,b0=max(0,-y0),max(0,-x0); A=A[a0:A.shape[0]-max(0,y1-H),b0:A.shape[1]-max(0,x1-W)]; h=h[a0:h.shape[0]-max(0,y1-H),b0:h.shape[1]-max(0,x1-W)]; y0=max(0,y0);x0=max(0,x0);y1=min(H,y1);x1=min(W,x1)
            A=A*st; p=P[y0:y1,x0:x1]; p+=(q-p)*A; d=D[y0:y1,x0:x1]; d+=(h-d)*A[...,0]
    return np.clip(P*(1-rest)+C*rest,0,1),D
if __name__=='__main__':
    n=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 0; res={'disc':34.4/4096}.get(n,84/4096); 
