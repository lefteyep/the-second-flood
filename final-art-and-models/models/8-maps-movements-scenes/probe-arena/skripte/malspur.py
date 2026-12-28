"""Malspuren aus dem Schlachtbild: freie Bodenstellen, Licht herausgerechnet, Stueck fuer Stueck mit unsichtbarer Naht zusammengesetzt.
Ergebnis out/malspur.npy: relative Helligkeit und Farbabweichung (H,W,3 in log), 100 Pixel je Meter. Wird durch gemalte Platten ersetzbar."""
import cv2,numpy as np
a=cv2.imread('/mnt/project-files/footmen/bilder/v3/schlacht-sonnenuhr.png')[...,::-1].astype(np.float32)/255
F=[(756,96,62,112),(858,72,58,98),(1172,666,72,40),(372,745,80,54),(650,126,40,42)]
def log(p):
    l=np.log(np.clip(p,.02,1)); g=cv2.GaussianBlur(l,(0,0),9,borderType=cv2.BORDER_REFLECT); d=l-g; m=d.mean(-1,keepdims=True); d=m+(d-m)*.8; return np.clip(d,-.42,.5)
Q=[]
for x,y,w,h in F: p=cv2.resize(log(a[y-6:y+h+6,x-6:x+w+6]),None,fx=2.,fy=2.9,interpolation=cv2.INTER_CUBIC); Q+=[p,p[:,::-1]]
def netz(N,B=84,O=26,seed=3):
    r=np.random.default_rng(seed); st=B-O; n=N//st+1; Z=np.zeros((n*st+B,n*st+B,3),np.float32)
    def naht(e): # billigster Weg von oben nach unten
        c=e.copy()
        for i in range(1,len(c)): v=np.pad(c[i-1],1,constant_values=9e9); c[i]+=np.minimum(np.minimum(v[:-2],v[1:-1]),v[2:])
        j=int(c[-1].argmin()); m=np.zeros_like(c); 
        for i in range(len(c)-1,-1,-1):
            m[i,j:]=1
            if i: k=np.arange(max(0,j-1),min(c.shape[1],j+2)); j=int(k[c[i-1][k].argmin()])
        return m
    for i in range(n):
        for j in range(n):
            y,x=i*st,j*st; alt=Z[y:y+B,x:x+B]; best=None
            for _ in range(28):
                p=Q[r.integers(len(Q))]; u=r.integers(0,p.shape[0]-B+1); v=r.integers(0,p.shape[1]-B+1); q=p[u:u+B,v:v+B]; e=((q-alt)**2).sum(-1); f=(e[:,:O].sum() if j else 0)+(e[:O].sum() if i else 0)
                if best is None or f<best[0]: best=(f,q,e)
            _,q,e=best; m=np.ones((B,B),np.float32)
            if j: m[:,:O]=np.minimum(m[:,:O],naht(e[:,:O]))
            if i: m[:O]=np.minimum(m[:O],naht(e[:O].T).T)
            m=cv2.GaussianBlur(m,(0,0),1.)[...,None] if i or j else m[...,None]; Z[y:y+B,x:x+B]=alt*(1-m)+q*m
    return Z[:N,:N]
if __name__=='__main__':
    Q=[q for q in Q if min(q.shape[:2])>=84]; Z=netz(1500); Z-=Z.mean((0,1)); s0=Z.std(); lang=cv2.GaussianBlur(Z,(0,0),3.2,sigmaY=1.); kurz=cv2.GaussianBlur(Z,(0,0),1.1); Z=lang*1.15+kurz*.60; Z=np.where(Z>0,Z*.85,Z); Z*=s0/Z.std()*.95;   # lange, ruhige Zuege statt Kringel
    r=np.random.default_rng(1); print(len(Q),Z.std()); np.save('/root/w/out/malspur.npy',Z.astype(np.float16)); cv2.imwrite('/tmp/lt/malspur.png',(np.clip(np.exp(Z[:900,:900])*.42,0,1)*255).astype(np.uint8)[...,::-1])
