"""python3 klicht.py tam|orv : clay pictures of the head in the comparison light -> licht_*.npz (irradiance per sheet pixel, x2)"""
import os,sys; os.environ['OHNELICHT']='1'; import numpy as np,ek,cv2,tv,kopfk,kb2; from PIL import Image
k=sys.argv[1]; ek.Q=.5; P=[p for p in getattr(kopfk,k)() if p.name in('skin','eye')]
for p in P: p.team=0*p.team
tv.setup(P,clay=True); kb2.welt(); I=cv2.imread(f'/root/w/bl/{kopfk.C[k]["sheet"]}.png'); E=np.full(I.shape[:2],np.nan,np.float32)
for v,(m,sx) in kb2.bilder(k,1.).items():
    m=m.astype(np.float32)/255; a=m[...,3]; l=kopfk.lin(m[...,1])/np.float32(.32); g=lambda q:cv2.GaussianBlur(q.astype(np.float32),(0,0),5); b=g(l*(a>.98))/np.maximum(g((a>.98)),1e-3); h,w=a.shape; x=int(sx-w/2); X0=max(x,0); T=E[20:20+h,X0:x+w]; S=b[:, X0-x:][:T.shape[0],:T.shape[1]]; ok=(cv2.erode((a>.5).astype(np.uint8),np.ones((3,3)))>0)[:,X0-x:][:T.shape[0],:T.shape[1]]; T[ok&np.isnan(T)]=S[ok&np.isnan(T)]
from scipy.ndimage import distance_transform_edt as edt
_,i=edt(np.isnan(E),return_indices=True); E=E[i[0],i[1]]; print('light 5/50/95 %',np.percentile(E,[5,50,95]).round(2)); E=np.clip(E,.34,1.9); np.savez(f'licht_{k}.npz',E=np.repeat(np.repeat(E,2,0),2,1))
