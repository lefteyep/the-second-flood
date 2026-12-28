"""python3 texflick.py tam|orv : repairs texels that the bake took from a layer behind (deep fold of Tamrin's coat, back of Orvell's collar). Colour comes from the full model."""
import sys,struct,numpy as np,cv2,importlib,ek,os,shutil
from PIL import Image; from scipy.spatial import cKDTree
k=sys.argv[1]; NAME=dict(tam='HE_WarPriest',orv='HE_StormMage')[k]; D=f'/root/w/ex_{k}'; only=dict(tam=['coat'],orv=['collars'])[k]
b=open(f'{D}/{NAME}.fig','rb').read(); m,nl,nb,nf=struct.unpack_from('<4sIII',b); o=16; L=[]
for l in range(nl):
    n,q=struct.unpack_from('<II',b,o); o+=8; d={}
    for key,c,t,w in(('P',n*3,'<f4',3),('J',n*3,'<f4',3),('W',n*3,'<f4',3),('F',q*3,'<i4',1),('U',q*6,'<f4',2),('N',q*9,'<f4',3)): d[key]=np.frombuffer(b,t,c,o).reshape(-1,w); o+=c*4
    L.append(d)
P=[p for p in importlib.import_module(k).make(.45,only,False) if p.name in('coat','kragen')]
if k=='orv': P=P[:1]
V=np.concatenate([p.v[:len(p.v)//2] for p in P]); Nn=np.concatenate([p.normals()[:len(p.v)//2] for p in P]); C=np.concatenate([np.broadcast_to(p.col,p.v.shape)[:len(p.v)//2] for p in P]); T=cKDTree(V)
I={c:np.array(Image.open(f'{D}/T_{NAME}_{c}.png').convert('RGBA')) for c in'CNO'}; S=I['C'].shape[0]; W0=I['C'].copy()
pos=np.zeros((S,S,3),np.float32); nor=np.zeros((S,S,3),np.float32); hit=np.zeros((S,S),bool)
for d in L[:2]:
    p=d['P'][d['F'].reshape(-1,3)]*[1,-1,1]*.01; n=d['N'].reshape(-1,3,3)*[1,-1,1]; u=d['U'].reshape(-1,3,2); c=p.mean(1); R=(c[:,0]>.05)&(c[:,1]<-.08)&(c[:,1]>-.26)&(c[:,2]>.70)&(c[:,2]<1.06) if k=='tam' else (c[:,0]<.10)&(np.abs(c[:,1])<.17)&(c[:,2]>1.62)
    dd,j=T.query(c); R&=(dd<.011)&((n.mean(1)*Nn[j]).sum(1)>.25)
    for t in np.flatnonzero(R):
        q=u[t]*S-.5; x0,y0=np.floor(q.min(0)-1).astype(int).clip(0); x1,y1=np.ceil(q.max(0)+2).astype(int).clip(0,S); X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); A=np.array([q[1]-q[0],q[2]-q[0]]).T
        if abs(np.linalg.det(A))<1e-6: continue
        w=np.einsum('ij,...j->...i',np.linalg.inv(A),np.stack([X-q[0,0],Y-q[0,1]],-1)); w=np.concatenate([1-w.sum(-1,keepdims=True),w],-1); ok=(w>-.12).all(-1); pos[Y[ok],X[ok]]=w[ok]@p[t]; nor[Y[ok],X[ok]]=w[ok]@n[t]; hit[Y[ok],X[ok]]=1
ys,xs=np.nonzero(hit); print('texels',len(ys)); dd,j=T.query(pos[ys,xs],k=4); want=C[j].mean(1); lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); sr=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055); LU=np.array([.2126,.7152,.0722])
flipv=0; have=lin(I['C'][ys,xs,:3]/255.); r=np.log(np.maximum(have@LU,1e-4)/np.maximum(want@LU,1e-4)); med=np.median(r); a=I['C'][ys,xs,3]/255.; print('ratio median',np.exp(med).round(2),'team',np.median(a))
R_=np.zeros((S,S),np.float32); R_[ys,xs]=r-med; cnt=cv2.blur(hit.astype(np.float32),(9,9)); sm=cv2.blur(R_,(9,9))/np.maximum(cnt,1e-3); lim=.22 if k=='tam' else .45; bad=hit&(np.abs(sm)>lim)
if k=='orv': tm=np.zeros((S,S),bool); tm[ys,xs]=a<.5; bad|=tm&(R_<-.2)
bad=cv2.dilate(cv2.morphologyEx(bad.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5))),np.ones((25,25)))*hit; print('repaired',bad.sum()/hit.sum()); w=cv2.GaussianBlur(bad.astype(np.float32),(0,0),3)*hit; w=np.maximum(w,cv2.erode(bad.astype(np.uint8),np.ones((9,9))).astype(np.float32)); W_=w[ys,xs][:,None]
new=sr(want*np.exp(med)).clip(0,1)*255; I['C'][ys,xs,:3]=np.rint(I['C'][ys,xs,:3]*(1-W_)+new*W_)
if k=='orv': I['C'][ys,xs,3]=np.rint(I['C'][ys,xs,3]*(1-W_[:,0])+255*W_[:,0])
g=~bad.astype(bool)&hit; flat=np.median(I['O'][g],0); I['O'][ys,xs]=np.rint(I['O'][ys,xs]*(1-W_)+flat*W_); I['N'][ys,xs,:3]=np.rint(I['N'][ys,xs,:3]*(1-W_)+np.array([128,128,255])*W_)
for c in'CNO':
    f=f'{D}/T_{NAME}_{c}.png'; os.path.exists(f+'.vor') or shutil.copy(f,f+'.vor'); Image.fromarray(I[c] if Image.open(f).mode=='RGBA' else I[c][...,:3]).save(f,compress_level=1)
