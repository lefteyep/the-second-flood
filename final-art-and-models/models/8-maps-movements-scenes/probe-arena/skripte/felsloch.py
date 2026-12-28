# Schwarze Backfehler (Hohlraeume) in der Felsfarbe schliessen; feine dunkle Risse bleiben. Quelle: raus/fels_*.webp
import cv2,numpy as np
c=cv2.imread('/root/w/raus/fels_c.webp');n=cv2.imread('/root/w/raus/fels_n.webp')
g=cv2.GaussianBlur(cv2.cvtColor(c,6),(0,0),2)
K=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1))
m=cv2.dilate(cv2.morphologyEx((g<34).astype('uint8'),cv2.MORPH_OPEN,K(5)),K(9))
def fuell(a,m):
    f=a.astype(np.float32);w=(m==0).astype(np.float32);p=[(f*w[...,None],w)]
    while min(p[-1][1].shape)>4: p.append(tuple(cv2.resize(x,None,fx=.5,fy=.5,interpolation=3) for x in p[-1]))
    o=p[-1][0]/np.maximum(p[-1][1],1e-4)[...,None]
    for x,v in p[-2::-1]:
        o=cv2.resize(o,v.shape[::-1]);k=np.clip(v*4,0,1)[...,None];o=x/np.maximum(v,1e-4)[...,None]*k+o*(1-k)
    return o
C=fuell(c,m);N=fuell(n,m)
# Koernung aus unversehrter Flaeche, damit die Fuellung nicht glatt wirkt
hp=c.astype(np.float32)-cv2.GaussianBlur(c.astype(np.float32),(0,0),14);hp[m>0]=0
s=np.roll(hp,(401,733),(0,1));a=cv2.GaussianBlur(m.astype(np.float32),(0,0),3)[...,None]
C=c*(1-a)+(C+s*.8)*a;N=n*(1-a)+N*a
# Wo die Backung tiefe Loecher traegt (B = Verdeckung): Normale flach, Verdeckung aufhellen, Farbe anheben
ao=N[...,0].copy();kipp=np.hypot(N[...,1]-128,N[...,2]-128)
t=np.clip((np.maximum((205-ao)/70,(kipp-62)/30)),0,1).astype(np.float32);t=cv2.GaussianBlur(cv2.dilate(t,K(3)),(0,0),3)[...,None]
N[...,1:]=128+(N[...,1:]-128)*(1-.85*t);N[...,:1]=np.maximum(N[...,:1],170)*(1-t)+t*215
low=cv2.GaussianBlur(C,(0,0),40);C=C*(1-.7*t)+np.maximum(C,low*.72)*.7*t;print('loecher',float(t.mean()),np.percentile(ao,[1,5,20]),np.percentile(kipp,[50,95,99]))
cv2.imwrite('/root/w/site/a/fels_c.webp',np.clip(C,0,255).astype('uint8'),[64,90]);cv2.imwrite('/root/w/site/a/fels_n.webp',np.clip(N,0,255).astype('uint8'),[64,92])
print('gefuellt',m.mean())
