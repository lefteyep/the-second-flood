"""Rauschen (2D/3D) in numpy, float32."""
import numpy as np, cv2
def _h(x,y,z,s):
    n=(x.astype(np.uint32)*np.uint32(374761393))^(y.astype(np.uint32)*np.uint32(668265263))^(z.astype(np.uint32)*np.uint32(2147483647-58))^np.uint32((s*1274126177)&0xffffffff)
    n=(n^(n>>np.uint32(13)))*np.uint32(1274126177); n^=n>>np.uint32(16); n*=np.uint32(2246822519); n^=n>>np.uint32(13)
    return (n&np.uint32(0xffffff)).astype(np.float32)/16777215.
def noise3(p,s=0):
    """Wertrauschen -1..1, p (N,3)"""
    i=np.floor(p); f=(p-i).astype(np.float32); i=i.astype(np.int64); u=f*f*f*(f*(f*6-15)+10); r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                r=r+_h(i[:,0]+a,i[:,1]+b,i[:,2]+c,s)*(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2])
    return r*2-1
def fbm3(p,o=5,s=0,g=.5):
    a=1.;r=0;t=0
    for k in range(o): r=r+a*noise3(p*(2.03**k)+17.3*k,s+k); t+=a; a*=g
    return r/t
def grid(shape,cells,s,off=(0,0)):
    """glattes Rauschen -1..1 auf Bildgroesse; cells=(cy,cx) Zellen"""
    cy,cx=max(2,int(cells[0])),max(2,int(cells[1])); r=np.random.default_rng(s).random((cy+3,cx+3),np.float32)*2-1
    H,W=shape; my=np.linspace(1,cy+1,H,dtype=np.float32)[:,None]; mx=np.linspace(1,cx+1,W,dtype=np.float32)[None]
    return cv2.remap(r,np.broadcast_to(mx,shape).copy(),np.broadcast_to(my,shape).copy(),cv2.INTER_CUBIC)
def fbm(shape,cells,o=5,s=0,g=.5):
    a=1.;r=np.zeros(shape,np.float32);t=0
    for k in range(o): r+=a*grid(shape,(cells[0]*2**k,cells[1]*2**k),s*31+k); t+=a; a*=g
    return r/t*1.6
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)/255
