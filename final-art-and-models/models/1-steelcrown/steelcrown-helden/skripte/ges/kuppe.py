"""skull above the ears as in the painted front view: small dents smoothed without shrinking, then the outline is matched by angle. After schaedel.py. python3 kuppe.py tam"""
import sys,os,numpy as np,cv2; os.chdir(os.path.dirname(os.path.abspath(__file__))); from sicht import *; import kfit; from scipy.ndimage import gaussian_filter1d as g1; import scipy.sparse as sp
k=sys.argv[1]; q=dict(np.load(f'{k}k_fit.npz')); v=q['v'].copy(); C=kfit.CFG[k]; sst=kfit.sst; v0=d['v']; I=kfit.img(k).astype(float); bg=np.median(I[:20].reshape(-1,3),0); mk=(np.abs(cv2.GaussianBlur(I,(0,0),1.)-bg).max(2)>17)[:,:600]; cx=C['cxF']; O=np.array([cx,270.]); e=1-kfit.earmask(v0)
sk=np.unique(F[M<=1]); sk=sk[sk>=0]; head=np.zeros(len(v),bool); head[sk]=1; f_=F[np.isin(M,[0,1])]; f_=f_[(f_>=0).all(1)]; e_=np.r_[f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,3]],f_[:,[3,0]]]
_,wi=np.unique(v0.round(4),axis=0,return_inverse=True); wi=wi.reshape(-1); m=wi.max()+1; ew=wi[e_]; AD=sp.coo_matrix((np.ones(2*len(e_)),(np.r_[ew[:,0],ew[:,1]],np.r_[ew[:,1],ew[:,0]])),(m,m)).tocsr(); AD.data[:]=1; D=sp.diags(1/np.maximum(np.asarray(AD.sum(1)).ravel(),1))@AD; cnt=np.maximum(np.bincount(wi,minlength=m),1); grp=lambda a:np.stack([np.bincount(wi,a[:,i],m)/cnt for i in range(3)],1)
th=np.radians(np.arange(-88,88.1,2)); fg=tri(F[np.isin(M,[0,1])])      # 0 = straight up
def rad(mask,s): t=np.arange(60,260,.25); X=(O[0]+np.sin(th)[:,None]*t)*s; Y=(O[1]-np.cos(th)[:,None]*t)*s; h=cv2.remap(mask.astype(np.float32),X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR)>.5; return t[h.shape[1]-1-h[:,::-1].argmax(1)]
def sil(p): Mk=np.zeros((1882,1200),np.uint8); P=(p[:,:2]*2*16).round().astype(np.int32); [cv2.fillConvexPoly(Mk,t,1,shift=4) for t in P[fg]]; return rad(Mk,2)
rp=g1(rad(mk,1),1.2,mode='nearest'); P=proj(q,v); fy=sst(215,150,P[:,1]); s0=np.percentile(P[head,2],99.5); back=sst(s0-130,s0-230,P[:,2]); w0=head*e*np.maximum(fy,back*sst(300,240,P[:,1])); Ww=(np.bincount(wi,w0,m)/cnt)[:,None]
for it in range(7):
    V=grp(v)
    for _ in range(40 if it<3 else 0): V=V+(D@V-V)*Ww*.6; V=V-(D@V-V)*Ww*.63
    v=np.where(w0[:,None]>0,V[wi],v); p=proj(q,v); r=rad_=sil(p); dr=(rp-r); print(it,np.round(dr[::4],1).tolist()) if it in(0,3,6) else 0
    c=p[:,:2]-O; t=np.arctan2(c[:,0],-c[:,1]); rr=np.hypot(*c.T); a=np.interp(t,th,g1(dr,1.5,mode='nearest').clip(-12,12)); R0=np.interp(t,th,r); w=head*e*sst(np.radians(88),np.radians(70),np.abs(t))*sst(.45,.9,rr/R0); p[:,:2]+=c/np.maximum(rr,1)[:,None]*(w*a*.9)[:,None]; v=np.where((w>0)[:,None],unproj(q,p),v)
q['v']=v; np.savez(f'{k}k_fit.npz',**q)
z=proj(q,v); z0=proj(q,np.load(f'{k}k_fit_v3.npz')['v']) if os.path.exists(f'{k}k_fit_v3.npz') else z; print('moved px median/max',np.round(np.percentile(np.linalg.norm(z-z0,axis=1)[head],[50,95,100]),1))
