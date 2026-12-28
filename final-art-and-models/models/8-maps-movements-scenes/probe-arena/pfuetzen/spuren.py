"""Gebrauchsspuren auf Scheibe und Brücken: ausgetretene Wege, Schmutz in den Ecken, Pfützen, Kratzer.
Arbeitet auf den fertigen Bodenbildern (raus/n0215), kostet im Spiel nichts. Aufruf: python3 src/spuren.py <ziel-ordner>"""
import cv2,sys,numpy as np
Q='/root/w/raus/n0215/'; W=sys.argv[1]+'/'
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fbm(h,w,m,res,seed,okt=4):
    r=np.random.default_rng(seed); s=np.zeros((h,w),np.float32); g=0
    for o in range(okt):
        z=m/2**o/res; k=r.random((int(h/z)+4,int(w/z)+4)).astype(np.float32); M=np.float32([[z,0,-z],[0,z,-z]]); s+=cv2.warpAffine(k,M,(w,h),flags=cv2.INTER_CUBIC)*.5**o; g+=.5**o
    s/=g; return (s-s.mean())/s.std()          # Mittel 0, Streuung 1
def spuren(n,c,N,res,weg,ecke,schutz,seed):
    h,w=c.shape[:2]; f=c.astype(np.float32); F=lambda m,s,o=4:fbm(h,w,m,res,seed+s,o)
    g=F(3.2,1); fein=F(.5,2); weg=np.clip(sm(-.55,.75,weg+g*.38+fein*.10),0,1)
    lum=f.mean(-1); fuge=np.clip(1-lum/(cv2.GaussianBlur(lum,(0,0),.12/res)+1),0,1)          # dunkle Fugen
    t=.83*(.80+.30*weg)[...,None]*(1+np.stack([-.055*weg+.05*(1-weg),0*weg,.045*weg-.045*(1-weg)],-1)); f*=t
    f+=(fuge*weg*38)[...,None]*np.array([.62,.80,.95],np.float32)                               # Fugen im Weg mit Staub gefüllt
    s=sm(.35,1.55,F(2.3,3)+ecke*1.5+fein*.35-weg*1.3); erde=np.array([34,46,56],np.float32)*(1+.16*F(.16,4,3))[...,None]
    f=f*(1-.62*s[...,None])+erde*.62*s[...,None]
    # Pfützen: in Senken neben den Wegen, dunkler nasser Rand, ruhige Fläche mit Himmel darin
    p=F(2.6,5,3)+fein*.07-weg*.9+ecke*.25-schutz*9; rel=np.clip((lum-cv2.GaussianBlur(lum,(0,0),.10/res))/22,-1,1); p=p-.16*rel; nass=sm(1.00,1.55,p); wa=sm(1.60,1.70,p)   # Wasser läuft zuerst in die Fugen, Steinköpfe schauen heraus
   
    f*=(1-.40*nass)[...,None]; tief=sm(1.62,2.3,p)[...,None]                       # Wasser malt keinen Himmel mehr: nur nasser, dunkler Stein; Spiegelung rechnet das Spiel (Maske _p)
    f=f*(1-wa[...,None]*(.30+.35*tief))
    cv2.imwrite(W+n+'_p.webp',(cv2.resize(np.clip((p-1)/1.2,0,1).astype(np.float32),(2048,int(round(2048*h/w/4))*4),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8),[64,90])
    r=np.random.default_rng(seed+9); K=np.zeros((h,w),np.uint8)
    for _ in range(int(h*w*res*res*.16)):
        x,y=r.uniform(0,w),r.uniform(0,h); a=r.uniform(0,np.pi); l=r.uniform(.15,.55)/res/2; b=(np.cos(a)*l,np.sin(a)*l); cv2.line(K,(int(x-b[0]),int(y-b[1])),(int(x+b[0]),int(y+b[1])),int(r.uniform(70,190)),1,cv2.LINE_AA)
    f+=(cv2.GaussianBlur(K,(0,0),.8).astype(np.float32)*.16*(1-wa))[...,None]
    z=schutz[...,None]; f=f*(1-z)+c*z; cv2.imwrite(W+n+'_c.webp',np.clip(f,0,255).astype(np.uint8),[64,86])
    wn=cv2.resize(wa,N.shape[1::-1],interpolation=cv2.INTER_AREA)[...,None]*.35; sn=cv2.resize(s,N.shape[1::-1],interpolation=cv2.INTER_AREA)[...,None]*.45; k=1-(1-wn)*(1-sn)
    cv2.imwrite(W+n+'_n.webp',np.clip(N*(1-k)+np.array([255,128,128],np.float32)*k,0,255).astype(np.uint8),[64,86])
    print(n,'Helligkeit',round(c.mean()/255,3),'->',round(np.clip(f,0,255).mean()/255,3),'Pfützen %.1f %%'%(100*wa.mean())); return wa
c=cv2.imread(Q+'disc_c.webp'); N=cv2.imread(Q+'disc_n.webp').astype(np.float32); e=cv2.imread(Q+'disc_e.webp'); n=c.shape[0]; res=33/n; a=(np.arange(n,dtype=np.float32)+.5)*res-16.5; X,Y=np.meshgrid(a,-a); R=np.hypot(X,Y)
A=np.arctan2(Y,X); quer=np.minimum(np.abs(X-Y),np.abs(X+Y))/2**.5
weg=np.maximum(1.3-quer/1.9,1.3-np.abs(R-5.6)/1.5); ecke=sm(11.5,15.5,R)*sm(4.2,6.5,quer)*1.1
spuren('disc',c,N,res,weg,ecke,cv2.dilate(cv2.resize(e[...,2],(n,n)),np.ones((9,9),np.uint8)).astype(np.float32)/255,300)
c=cv2.imread('/root/w/raus/n0215/arm_c.webp') ; N=cv2.imread('/root/w/raus/n0215/arm_n.webp').astype(np.float32); h,w=c.shape[:2]; res=31/w; y=6.2-(np.arange(h,dtype=np.float32)+.5)*12.4/h; x=15+(np.arange(w,dtype=np.float32)+.5)*res; X,Y=np.meshgrid(x,y)
spuren('arm',c,N,res,1.3-np.abs(Y+.5*np.sin(X*.28))/1.9,sm(3.4,5.6,np.abs(Y))*1.1,np.zeros((h,w),np.float32),400)
