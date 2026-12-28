import numpy as np, cv2, os, mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
from scipy.spatial import cKDTree
det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=os.path.expanduser('~/dl/fl.task'))))
im=cv2.imread('neutral.png'); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)))
L=np.array([(l.x*1000,l.y*1000) for l in r.face_landmarks[0]])
d=np.load('ict.npz'); v=d['v']; F=d['F'][d['M']<1]; f=500/np.tan(np.radians(12.5))
def proj(v): z=90-v[:,2]; return np.stack([500+f*v[:,0]/z,500-f*v[:,1]/z],1)
p=proj(v); tri=np.concatenate([F[:,:3],F[:,[0,2,3]][F[:,3]>=0]]); a,b_,c=p[tri[:,0]],p[tri[:,1]],p[tri[:,2]]
ar=(b_-a)[:,0]*(c-a)[:,1]-(b_-a)[:,1]*(c-a)[:,0]
idx=np.full((478,3),-1); w=np.zeros((478,3))
for i,q in enumerate(L[:478]):
    A=ar+1e-12; w1=((q-a)[:,0]*(c-a)[:,1]-(q-a)[:,1]*(c-a)[:,0])/A; w2=((b_-a)[:,0]*(q-a)[:,1]-(b_-a)[:,1]*(q-a)[:,0])/A
    k=np.where((w1>=-.001)&(w2>=-.001)&(w1+w2<=1.001)&(ar<0))[0]
    if len(k)==0: continue
    zz=[(1-w1[j]-w2[j])*v[tri[j,0],2]+w1[j]*v[tri[j,1],2]+w2[j]*v[tri[j,2],2] for j in k]; j=k[np.argmax(zz)]; idx[i]=tri[j]; w[i]=(1-w1[j]-w2[j],w1[j],w2[j])
print((idx[:,0]>=0).sum()); np.savez('corr.npz',idx=idx,w=w)
for q in L: cv2.circle(im,(int(q[0]),int(q[1])),2,(0,255,0),-1)
cv2.imwrite('vn.png',im); os._exit(0)
