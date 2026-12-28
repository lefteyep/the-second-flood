# Kerzenschein der Untoten fest in die Bodenfarbe malen. Liest kerzen.json (Name, u, Hoehe, v aus der fertigen Szene) nach ablegen.py
import cv2,json,numpy as np
f='/root/w/site/a/land_untote_c.webp'; c=cv2.imread(f).astype(np.float32); N=c.shape[0]; m=N/84
g=np.zeros((N//4,N//4),np.float32); q=m/4
seen=set(); n=0
for name,u,h,v in json.load(open('/root/w/kerzen.json')):
    if 'halle' in name or 'ruine' in name: continue
    gross='kerze' in name; r=(5.5 if h>9 else 3.4) if gross else 1.55; s=(.75 if h>9 else .5) if gross else .85
    x=u*84*q; y=(1-v)*84*q; R=int(r*2.6*q); a,b=max(0,int(x)-R),min(g.shape[1],int(x)+R); e,d=max(0,int(y)-R),min(g.shape[0],int(y)+R)
    if b<=a or d<=e: continue
    Y,X=np.mgrid[e:d,a:b].astype(np.float32); t=np.hypot(X-x,Y-y)/(r*q); k=s*(np.exp(-t*t*1.6)*.75+np.exp(-t*2.2)*.35)*np.clip((2.5-t)/1.2,0,1); g[e:d,a:b]=1-(1-g[e:d,a:b])*(1-np.clip(k,0,.95)); n+=1
g=cv2.resize(g,(N,N))[...,None]; l=c.mean(-1,keepdims=True)/255
w=np.array([.36,.74,1.12],np.float32)*(l*1.9+.10)   # BGR, warm
c=c/255*(1-g*.80)+np.clip(w,0,1)*g*.80
cv2.imwrite(f,np.clip(c*255,0,255).astype('uint8'),[64,88]); print('Kerzen',n,float(g.mean()))
