"""The painted sheet as colour source: fur colour for any point of the sculpt (head by landmarks, body straight from front, side and back view)."""
import numpy as np,cv2
from scipy.ndimage import map_coordinates
def sst(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
_d=None
def data():
    global _d
    if _d is None:
        im=cv2.imread('/root/v/ref/sheet.png')[...,::-1]/255.; L=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4).astype('f4'); mx=L.max(-1); mn=L.min(-1); sat=(mx-mn)/np.maximum(mx,1e-4)
        ground=(sat<.16)&(mx>.10)&(mx<.27); gold=(L[...,0]>L[...,2]*3.6)&(mx>.10); cloth=(L[...,0]>L[...,1]*2.6)&(L[...,2]<L[...,1]*1.1)&(sat>.72); ok=(~(ground|gold|cloth)).astype('f4'); ok=cv2.erode(ok,np.ones((2,2),'u1'))
        def fill(s): w=cv2.GaussianBlur(ok,(0,0),s); return cv2.GaussianBlur(L*ok[...,None],(0,0),s)/np.maximum(w,1e-3)[...,None],w
        a,wa=fill(.7); b,wb=fill(3.); k=np.clip(wa*1.6-.3,0,1)[...,None]; _d=(a*k+b*(1-k),np.clip(wb*1.8-.2,0,1))
    return _d
def smp(u): c,w=data(); m=lambda a:map_coordinates(a,[u[:,1],u[:,0]],order=1,mode='nearest'); return np.stack([m(c[...,i]) for i in range(3)],1),m(w)
def mix(L):
    c=sum(c*(w[:,None]) for c,w in L); t=sum(w for _,w in L); return c/np.maximum(t,1e-5)[:,None],np.clip(t*2.5,0,1)
def koerper(P,N):
    x,y,z=P.T; f,wf=smp(np.c_[241+y,443-z]); b,wb=smp(np.c_[395-y,892-z]); s,ws=smp(np.c_[790-x,443-z]); return mix([(f,wf*np.clip(N[:,0],0,1)**1.5),(b,wb*np.clip(-N[:,0],0,1)**1.5),(s,ws*np.clip(np.abs(N[:,1]),0,1)**1.5+1e-6)])
_k={}
def stoff(P,N,kind):
    """painted folds and dirt for one material (gold, red cloth, bone) from the three views"""
    if kind not in _k:
        im=cv2.imread('/root/v/ref/sheet.png')[...,::-1]/255.; L=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4).astype('f4'); mx=L.max(-1); mn=L.min(-1); r,g,b=L[...,0],L[...,1],L[...,2]; sat=(mx-mn)/np.maximum(mx,1e-4)
        ok=dict(gold=(r>b*3.6)&(g>r*.32)&(mx>.05),rot=(r>g*2.1)&(mx>.02)&(g<b*4.),knochen=(mx>.22)&(sat<.55)&(r>b*1.15))[kind].astype('u1'); ok=cv2.morphologyEx(ok,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); ok=cv2.morphologyEx(ok,cv2.MORPH_OPEN,np.ones((4,4),'u1')).astype('f4')
        w=cv2.GaussianBlur(ok,(0,0),.6); a=cv2.GaussianBlur(L*ok[...,None],(0,0),.6)/np.maximum(w,1e-3)[...,None]; _k[kind]=(a,np.clip(w*2-1,0,1))
    c,w=_k[kind]; m=lambda a,u:map_coordinates(a,[u[:,1],u[:,0]],order=1,mode='nearest'); S=lambda u:(np.stack([m(c[...,i],u) for i in range(3)],1),m(w,u)); x,y,z=P.T; f,wf=S(np.c_[241+y,443-z]); b,wb=S(np.c_[395-y,892-z]); s,ws=S(np.c_[790-x,443-z]); return mix([(f,wf*np.clip(N[:,0],0,1)**1.5),(b,wb*np.clip(-N[:,0],0,1)**1.5),(s,ws*np.clip(np.abs(N[:,1]),0,1)**1.5)])
_m=None
def kopf(P,N):
    global _m
    if _m is None: import lm,varga as VG; _m=lm.maps(VG.r2v)
    x,y,z=P.T; uf=_m[0](np.c_[y,z]); us=_m[1](np.c_[x,z]); f,wf=smp(uf); s,ws=smp(us); box=lambda u,a,b,c,d:(u[:,0]>a)*(u[:,0]<b)*(u[:,1]>c)*(u[:,1]<d)*1.; wf=wf*box(uf,188,272,80,190); ws=ws*box(us,582,706,96,186)
    eye=np.minimum(np.hypot(uf[:,0]-211,(uf[:,1]-136.4)*1.4),np.hypot(uf[:,0]-241.3,(uf[:,1]-135.8)*1.4)); n0=np.clip(N[:,0]+.12,0,1)**1.6*(eye>4.5); near=sst(26,12,np.abs(y))*sst(625,600,790-x)
    es=np.hypot(us[:,0]-615.7,(us[:,1]-142.)*1.3); nose=np.exp(-((np.hypot(us[:,0]-584,(us[:,1]-158)*.9)/5.5)**4))*(np.abs(y)<9); keep=(1-nose)*sst(3.8,6.5,np.minimum(es,eye+90*(N[:,0]<.2)))
    c,t=mix([(f,wf*(n0+near*.6)),(s,ws*np.clip(np.abs(N[:,1])+.05,0,1)**1.8)]); g=c.mean(1,keepdims=True); return c*np.clip(g/.13,.25,2.2)**.45,t*keep
