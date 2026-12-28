"""Umriss des Modells ueber das Blatt: rot = Modell, Fuellung = nur auf dem Blatt (blau) / nur am Modell (orange)"""
import pickle,sys,numpy as np; from PIL import Image; from scipy.ndimage import binary_closing,binary_erosion,binary_fill_holes
P=pickle.load(open('alles.pkl','rb')); V=np.concatenate([p.v[::3] for p in P]); im=np.asarray(Image.open('sheet.png').convert('RGB')).astype(int); s=1/.0053; H,W=im.shape[:2]
bg=np.abs(im-np.median(im[:20,:],axis=(0,1))).max(-1)>16; q=2**-.5; x,y,z=V.T
VW={'vorn':(420+y*s,440-z*s,(0,745,0,470)),'links':(1295-x*s,440-z*s,(755,1672,0,470)),'hinten':(415-y*s,915-z*s,(60,745,430,941)),'oben':(1240+y*s,None,(860,1560,450,941))}
O=im.astype(float).copy()
for n,(a,b,(x0,x1,y0,y1)) in VW.items():
    if b is None: b=770-(z*q-x*q)*s-(-.55)*s*q
    B=np.zeros((H,W),bool); B[y0:y1,x0:x1]=bg[y0:y1,x0:x1]; best=None
    for dx in range(-24,25,6):
        for dy in range(-48,49,6) if n=='oben' else (0,):
            i=np.round(b+dy).astype(int); j=np.round(a+dx).astype(int); k=(i>=y0)&(i<y1)&(j>=x0)&(j<x1); m=np.zeros((H,W),bool); m[i[k],j[k]]=1; sc=(m&B).sum()/(m|B).sum()
            if best is None or sc>best[0]: best=(sc,m,dx,dy)
    m=binary_closing(best[1],iterations=2)
    print(n,best[2:],'Deckung',round((m&B).sum()/(m|B).sum(),3),'nur Blatt',int((B&~m).sum()),'nur Modell',int((m&~B).sum()),'Kasten Modell',np.flatnonzero(m.any(0))[[0,-1]],np.flatnonzero(m.any(1))[[0,-1]],'Blatt',np.flatnonzero(B.any(0))[[0,-1]],np.flatnonzero(B.any(1))[[0,-1]])
    O[B&~m]=O[B&~m]*.45+np.array([40,90,255])*.55; O[m&~B]=O[m&~B]*.45+np.array([255,150,30])*.55; O[m&~binary_erosion(m,iterations=2)]=(255,20,20)
pass; Image.fromarray(O.clip(0,255).astype('uint8')).save('out/ueber.png')
