# Probebild ohne Spiel: python3 ton.py
import numpy as np,math; from PIL import Image
Z=np.load('/tmp/falke.npz'); P,I,N,D=Z['P'],Z['I'],Z['N'],Z['D']
def bild(cam,pitch,yaw=0,W=900,H=650,fov=38):
    p,y=math.radians(pitch),math.radians(yaw); f=np.array([-math.sin(y)*math.cos(p),-math.sin(p),-math.cos(y)*math.cos(p)]); r=np.array([math.cos(y),0,-math.sin(y)]); u=np.cross(r,f)
    q=P-np.array(cam); x,yy,z=q@r,q@u,q@f; k=H/2/math.tan(math.radians(fov/2)); sx,sy=W/2+x/z*k,H/2-yy/z*k; zb=np.full((H,W),1e9); im=np.full((H,W,3),(150,165,185),np.uint8)
    L=np.array([-.55,.62,.55]); L/=np.linalg.norm(L)
    for t in I:
        X,Y,ZZ=sx[t],sy[t],z[t]
        if ZZ.min()<1: continue
        x0,x1,y0,y1=int(max(0,X.min())),int(min(W-1,X.max()+1)),int(max(0,Y.min())),int(min(H-1,Y.max()+1))
        if x0>x1 or y0>y1: continue
        d=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(d)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/d; b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/d; c=1-a-b; m=(a>=0)&(b>=0)&(c>=0)
        zz=a*ZZ[0]+b*ZZ[1]+c*ZZ[2]; m&=zz<zb[y0:y1+1,x0:x1+1]
        if not m.any(): continue
        n=a[...,None]*N[t[0]]+b[...,None]*N[t[1]]+c[...,None]*N[t[2]]; n/=np.linalg.norm(n,axis=2)[...,None]+1e-9; dd=a[...,None]*D[t[0]]+b[...,None]*D[t[1]]+c[...,None]*D[t[2]]
        l=(np.abs(n@L)*.0+np.clip(n@L,0,1))*.75+.25; s=np.clip(n@((L-f)/np.linalg.norm(L-f)),0,1)**20*.4; col=np.where(dd[...,1:2]>.9,[[ [255,190,60] ]],np.where(dd[...,1:2]>.3,[[[95,85,75]]],[[[125,132,145]]]))*(l*np.clip(dd[...,0],.2,1))[...,None]+255*s[...,None]
        rand=(np.minimum(dd[...,3],1-dd[...,3])<.07)&(dd[...,2]>0); col=np.where(rand[...,None],col*1.45,col)
        zb[y0:y1+1,x0:x1+1][m]=zz[m]; im[y0:y1+1,x0:x1+1][m]=np.clip(col[m],0,255)
    return im
Image.fromarray(np.vstack([np.hstack([bild((0,30,2),50),bild((0,14,14),16)]),np.hstack([bild((26,8,0),14,38),bild((0,46,24),50)])])).save('/tmp/ton.png')
