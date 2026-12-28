"""Abziehbilder (RGBA, 1024): Risse, Pfuetze, Moos, Russ, Bruchstelle. Farbe aus den gemalten Platten, Form aus Rauschen."""
import cv2,numpy as np,os,sys
sys.path.insert(0,'/root/w/src'); import platten
Z='/root/w/vorrat/'; os.makedirs(Z,exist_ok=True); n=1024
yy,xx=np.mgrid[0:n,0:n].astype(np.float32)/n*2-1; r=np.hypot(xx,yy); w=np.arctan2(yy,xx)
def ra(k,seed,okt=5):
    g=np.random.default_rng(seed); a=np.zeros((n,n),np.float32); s=0
    for i in range(okt):
        q=k*2**i+3; a+=cv2.resize(g.standard_normal((q,q)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)*.55**i; s+=.55**i
    return a/s
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rand=lambda x:x*(1-sm(.8,.97,r))  # laeuft vor dem Bildrand aus
pl=lambda nm,m=3.: cv2.resize(platten.lade(nm,m,400),(n,n),interpolation=cv2.INTER_CUBIC)
def leg(name,rgb,a,h):
    rgb=np.clip(rgb,0,1); a=np.clip(rand(a),0,1); im=np.dstack([rgb[...,::-1],a]); cv2.imwrite(Z+'abzieh_'+name+'.webp',(im*255+.5).astype(np.uint8),[64,88])
    gx=cv2.Sobel(h.astype(np.float32),5,1,0)*n/900; gy=cv2.Sobel(h.astype(np.float32),5,0,1)*n/900
    N=np.dstack([-gx,gy,np.ones_like(gx)]); N/=np.linalg.norm(N,axis=-1,keepdims=True); cv2.imwrite(Z+'abzieh_'+name+'_n.webp',((N*.5+.5)[...,::-1]*255+.5).astype(np.uint8),[64,88])
def risse(seed,k):
    """Bruchlinien: Grenzen zwischen eckigen Schollen, in der Mitte dicht, nach aussen duenn und lueckig"""
    g=np.random.default_rng(seed); m=k*9; R=g.random(m)**.8*1.15; W=g.random(m)*2*np.pi; P=np.stack([R*np.cos(W),R*np.sin(W)],-1)
    X=xx+ra(10,seed+5,4)*.028; Y=yy+ra(10,seed+6,4)*.028; d1=np.full((n,n),9.,np.float32); d2=d1.copy(); i1=np.zeros((n,n),int); i2=i1.copy()
    for q,(a,b) in enumerate(P):
        d=np.hypot(X-a,Y-b); v=d<d1; z=(~v)&(d<d2); d2=np.where(v,d1,np.where(z,d,d2)); i2=np.where(v,i1,np.where(z,q,i2)); d1=np.where(v,d,d1); i1=np.where(v,q,i1)
    lo=np.minimum(i1,i2)*m+np.maximum(i1,i2); da=g.random(m*m)[lo]; br=np.clip(.010*(1-r)*(.4+da),0,1)+.0012
    return (sm(br+.004,br,(d2*d2-d1*d1)/(2*np.hypot(*np.moveaxis(P[i1]-P[i2],-1,0))+1e-4))*(da>.12+.5*r)*sm(.92,.6,r)).astype(np.float32)
st=pl('pflasterstein')
for i,(s,k) in enumerate(((3,6),(9,3))):
    m=risse(s,k); licht=np.clip(np.roll(m,(3,3),(0,1))-m,0,1); br=sm(.32,.05,r+ra(6,s)*.12)*.55
    leg(f'riss{i}',st*.22*(1-licht[...,None])+np.array([.80,.72,.60])*licht[...,None]*.9,np.maximum(np.maximum(m*.95,licht*.45),br*sm(-.1,.5,ra(24,s+1))*.6),-cv2.GaussianBlur(m,(0,0),1.5)*.5)
f=r+ra(3,21,4)*.20; p=sm(.62,.56,f); nass=sm(.80,.58,f)
leg('pfuetze',st*np.array([.30,.33,.38]),nass*.45+p*.35,np.zeros((n,n)))
cv2.imwrite(Z+'abzieh_pfuetze_glatt.webp',(rand(p)*255).astype(np.uint8),[64,90])  # wo Wasser steht: Rauheit ~.05
mo=ra(5,31)*.5+ra(40,32,3)*.5; a=sm(.0,.5,mo+.55-r*.95); gr=pl('gras-reif',2.)
leg('moos',(gr*.45+gr.mean(-1,keepdims=True)*.55)*np.array([.66,.72,.42]),a*.95,a*(.5+ra(90,33,2)*.25)*.6)
s=ra(4,41)*.5+ra(14,42)*.3; strahl=np.cos(w*9+ra(3,43)*3)*.06; a=sm(.95,.1,r+s*.35+strahl)
leg('russ',pl('schlacke-eisen')*.28,a*.82,np.zeros((n,n)))
a=sm(.62,.52,r+ra(9,51)*.22); e=np.clip(a-np.roll(a,(5,5),(0,1)),0,1); leg('bruch',st*.62+np.array([.8,.7,.58])*e[...,None]*.6,np.maximum(a*.8,e),-a*.5+ra(20,52)*a*.25)
v=[]
B=np.clip(st*255,0,255)[...,::-1]
for k in('riss0','riss1','pfuetze','moos','russ','bruch'):
    q=cv2.imread(Z+f'abzieh_{k}.webp',-1).astype(np.float32); al=q[...,3:]/255; v.append(cv2.resize(B*(1-al)+q[...,:3]*al,(640,640),interpolation=3))
cv2.imwrite('/root/w/v.jpg',np.vstack([np.hstack(v[:3]),np.hstack(v[3:])]))
