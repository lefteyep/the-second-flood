import numpy as np
from PIL import Image
from scipy import ndimage as N
a=np.asarray(Image.open('sheet.png').convert('RGB')).astype(int)
bg=np.median(a[:,:20].reshape(-1,3),0); print(bg)
R={'front':(25,480),'side':(515,700),'back':(745,1190),'sword':(1185,1300),'swside':(1305,1335),'helm':(1430,1565,0,205),'cloak':(1340,1660,215,900)}
import json; out={}
for k,r in R.items():
    x0,x1=r[:2]; y0,y1=(r[2],r[3]) if len(r)>2 else (0,912)
    s=a[y0:y1,x0:x1]; loc=np.median(np.r_[s[:,:3].reshape(-1,3),s[:,-3:].reshape(-1,3)],0); m=np.abs(s-loc).max(2)>14; m=N.binary_opening(N.binary_fill_holes(N.binary_closing(m,iterations=2)),iterations=1); l,n=N.label(m); m=l==(np.bincount(l.ravel())[1:].argmax()+1)
    full=np.zeros(a.shape[:2],bool); full[y0:y1,x0:x1]=m; out[k]=full
    ys=np.nonzero(m.any(1))[0]; print('\n',k,'y',ys[0]+y0,ys[-1]+y0)
    step=5 if k in('helm',) else (30 if 'sw' in k else 15)
    for y in range(ys[0],ys[-1]+1,step):
        d=np.diff(np.r_[0,m[y].astype(int),0]); st=np.nonzero(d==1)[0]+x0; en=np.nonzero(d==-1)[0]+x0-1; print(y+y0,' '.join(f'{p}-{q}' for p,q in zip(st,en) if q-p>1),end=' | ')
np.savez_compressed('masks.npz',**out)
