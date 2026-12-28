"""outline of the model against heldin-final-c.png (front, her left side, back)"""
import iva, kopf, ek, numpy as np, cv2; from iva import K, GROUND
from scipy.ndimage import binary_fill_holes
ek.Q=.3; P=iva.make(.3,None,'sheet',False)+kopf.parts(); I=cv2.imread('/root/w/heldin-final-c.png').astype(int); bg=np.median(I[:60,300:440].reshape(-1,3),0); out=[]
for nm,x0,x1,cx,ax in (('front',25,385,207,(1,1)),('side',435,680,557,(0,-1)),('back',752,1108,931,(1,-1))):
    m=np.abs(I-bg).max(2)>24; m[:,:x0]=0; m[:,x1:]=0; m[905:]=0; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); M=np.zeros((941,1672),np.uint8)
    for p in P:
        x=cx+ax[1]*p.v[:,ax[0]]/K; y=GROUND-p.v[:,2]/K; f=p.f; q=np.stack([x,y],1)[f].reshape(-1,f.shape[1],2); 
        for t in np.array_split(np.round(q*16).astype(np.int32),max(1,len(q)//20000)): 
            c=t.reshape(-1,2)/16; M[np.clip(c[:,1].round().astype(int),0,940),np.clip(c[:,0].round().astype(int),0,1671)]=1
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3))); m=binary_fill_holes(m); M=binary_fill_holes(M); best=max(((np.roll(M,s,1)&m).sum()/(np.roll(M,s,1)|m).sum(),s) for s in range(-10,11)); print(nm,'overlap',round(best[0],3),'shift',best[1]); M=np.roll(M,best[1],1); v=np.zeros((941,1672,3),np.uint8); v[...,2]=m*255; v[...,1]=M*255; out.append(v[:,x0:x1])
cv2.imwrite('u.png',np.hstack(out)); 
import os; os._exit(0)
