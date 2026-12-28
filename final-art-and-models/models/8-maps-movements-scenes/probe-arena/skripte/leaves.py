"""Blattbueschel malen: 2x2-Tafel (Laub, Nadelzweig, Gras, Efeu/Busch), 2048 px, RGBA"""
import numpy as np,cv2
from nz import *
SS=2;N=1024
def leaf(im,al,x,y,a,L,w,c,r,kind=0):
    n=11; t=np.linspace(0,1,n); prof=np.sin(np.pi*t**.75)**.9*w if kind==0 else (1-t)**.8*w; b=(r.random()-.5)*.5
    def P(o): 
        cx=t*L; cy=o*prof+b*L*t*t; return np.stack([x+cx*np.cos(a)-cy*np.sin(a),y+cx*np.sin(a)+cy*np.cos(a)],1)
    A,M,B=P(-1),P(0),P(1); I=lambda p:np.round(p*SS*8).astype(np.int32)
    cv2.fillPoly(al,[I(np.concatenate([A,B[::-1]]))],255,cv2.LINE_AA,3)
    lit=r.uniform(.86,1.16); c=np.array(c)*lit
    cv2.fillPoly(im,[I(np.concatenate([A,M[::-1]]))],(c*1.17).tolist(),cv2.LINE_AA,3); cv2.fillPoly(im,[I(np.concatenate([M,B[::-1]]))],(c*.80).tolist(),cv2.LINE_AA,3)
    if w>9: cv2.polylines(im,[I(M)],False,(c*1.4).tolist(),SS,cv2.LINE_AA,3)
def tile(k,seed):
    r=np.random.default_rng(seed); im=np.zeros((N*SS,N*SS,3),np.float32); al=np.zeros((N*SS,N*SS),np.uint8)
    H=lambda h:hexc(h)[::-1]
    if k in(0,3):
        cols=[['#2e3a1c','#435026','#5b6530','#7a7c3c'],['#2d3a22','#3f4e2a','#586334','#6d7440']][k==3]; m=150 if k==0 else 120
        ps=[(N/2+r.normal(0,.19)*N,N/2+r.normal(0,.19)*N) for _ in range(m)]
        for i,(x,y) in enumerate(ps):
            d=np.hypot(x-N/2,y-N/2); 
            if d>N*.38: continue
            a=np.arctan2(y-N/2,x-N/2)+r.normal(0,.7); q=min(3,int(i/m*3+r.random()*1.1)); leaf(im,al,x,y,a,r.uniform(100,150),r.uniform(26,38),H(cols[q]),r)
    if k==1:
        cv2.line(im,(N*SS//2,N*SS-10),(N*SS//2,60),(.10,.14,.20),14); cv2.line(al,(N*SS//2,N*SS-10),(N*SS//2,60),255,14)
        cols=['#1f2f22','#2c4029','#3d5130','#56653a']
        for i in range(1100):
            t=r.random(); y=N-20-t*(N-90); w=(1-t)**.8*N*.40+30; s=r.choice([-1,1]); u=r.random(); x=N/2+s*u*w; yy=y-u*w*.42; a=-np.pi/2+s*r.uniform(.35,1.05); leaf(im,al,x,yy+20,a,r.uniform(50,85),r.uniform(5,8),H(cols[min(3,int(i/1100*3+r.random()))]),r,1)
    if k==2:
        cols=['#333a1d','#4b5327','#696b32','#8a8344']
        for i in range(95):
            x=N/2+r.normal(0,.10)*N; a=-np.pi/2+(x-N/2)/N*2.2+r.normal(0,.18); leaf(im,al,x,N-6,a,r.uniform(.42,.93)*N*(1-abs(x-N/2)/N),r.uniform(10,17),H(cols[min(3,int(i/95*3+r.random()))]),r,1)
    im=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA); a=cv2.resize(al,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    im=im/np.maximum(a,.02)[...,None]; b=im.copy(); w=a.copy()  # Rand fuellen gegen dunkle Saeume
    for s in (3,9,27): g=cv2.GaussianBlur(im*a[...,None],(0,0),s); gw=cv2.GaussianBlur(a,(0,0),s)[...,None]; b=np.where((w<.5)[...,None]&(gw>1e-3),g/np.maximum(gw,1e-3),b); w=np.maximum(w,(gw[...,0]>1e-3)*1.)
    return np.dstack([np.clip(b,0,1),a])
T=[tile(0,1),tile(1,2),tile(2,3),tile(3,4)]; A=np.vstack([np.hstack(T[:2]),np.hstack(T[2:])]); cv2.imwrite('/root/w/out/T_leaves.png',(A*255).astype(np.uint8))
# Flamme
n=256; y,x=np.mgrid[0:n,0:n]/n; fl=np.zeros((n,n),np.float32); q=np.stack([x.ravel()*5,y.ravel()*3.2,0*x.ravel()],1); w=fbm3(q,4,3).reshape(n,n); h=1-y; X=(x-.5)+(w-w.mean())*.10*h; W=.30*np.sqrt(np.clip(h*3.2,0,1))*(1-h)**.75; fl=np.clip(1-np.abs(X)/np.maximum(W,1e-3),0,1); cv2.imwrite('/root/w/out/T_flame.png',(sm(0,1.,fl)*255).astype(np.uint8))
