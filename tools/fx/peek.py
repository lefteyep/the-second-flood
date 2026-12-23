import numpy as np, sys
from PIL import Image
D=__file__.rsplit('/',1)[0]+'/cache/'
rows=[]
for k in ['explosion','puff','flame']:
    a=np.load(D+k+'.npy'); n=len(a); print(k,a.shape,a.reshape(n,3,-1).max(2)[::8])
    row=[]
    for i in np.linspace(0,n-1,12).astype(int):
        S,H,A=a[i]; fire=np.clip(H/ (3.5 if k!='flame' else 6),0,1)[...,None]
        c=np.array([90,85,80])*S[...,None]*1.6*(1-fire)+fire**.5*np.stack([np.clip(fire*3,0,1),np.clip(fire*1.6-.1,0,1),np.clip(fire*1.3-.6,0,1)],-1)[...,0,:]*255
        al=np.clip(A[...,None]+fire,0,1); row.append(np.clip(c*al+np.array([60,62,60])*(1-al),0,255).astype('u1'))
    rows.append(np.hstack(row))
Image.fromarray(np.vstack(rows)).save('/root/fw/shots/vfx/sim.png')
