import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
def fit(name,size,fov,lam_id=.35,lam_ex=1.0,nid=60,wov=.4,yaw0=0,rbf=1.0,extra=None,maxid=2.2):
    d=np.load('ict.npz'); c=np.load('corr.npz'); L=np.load(name+'_lm.npy')[:478]; ok=c['idx'][:,0]>=0; ok[468:]=False
    ov=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
    W=np.ones(478); W[ov]=wov; idx=c['idx'][ok]; w=c['w'][ok]; T=L[ok,:2]; W=W[ok]
    ex=list(d['ex']); use=[i for i,e in enumerate(ex) if not e.startswith(('eyeLook','Pupil'))]
    S=lambda a:(a[...,idx,:]*w[...,None]).sum(-2)
    v0=S(d['v']); I=S(d['ID'][:nid]).reshape(nid,-1); E=S(d['EX'][use]).reshape(len(use),-1); ne=len(use)
    cx,cy=size[0]/2,size[1]/2; f=size[1]/2/np.tan(np.radians(fov/2)); D0=f*23/ (L[:,1].max()-L[:,1].min())/1.3
    def proj(v,p):
        q=R.from_euler('yxz',p[:3]).apply(v)+[p[3],p[4],0]; z=p[5]*10-q[:,2]; return np.stack([cx+f*q[:,0]/z,cy-f*q[:,1]/z],1)
    def res(x):
        v=v0+(x[6:6+nid]@I+x[6+nid:]@E).reshape(-1,3); r=(proj(v,x)-T)*W[:,None]; return np.concatenate([r.ravel()/ (size[1]/250),np.sqrt(lam_id)*x[6:6+nid],np.sqrt(lam_ex)*2*x[6+nid:]])
    x0=np.zeros(6+nid+ne); x0[0]=yaw0; x0[5]=D0/10; x0[1]=-.06; lo=-np.ones_like(x0)*50; hi=-lo; lo[6:6+nid]=-maxid; hi[6:6+nid]=maxid; lo[6+nid:]=-1e-6; hi[6+nid:]=1; x0[6+nid:]=.01
    s=least_squares(res,x0,bounds=(lo,hi),x_scale='jac',max_nfev=200); x=s.x
    full=d['v']+np.tensordot(x[6:6+nid],d['ID'][:nid],1)+np.tensordot(x[6+nid:],d['EX'][use],1); e=proj(S(full),x)-T
    print(name,'mean err px',np.hypot(*e.T).mean(),'pose deg',np.degrees(x[:3]),x[3:6],'ids',np.abs(x[6:6+nid]).max()); print({ex[use[i]]:round(a,2) for i,a in enumerate(x[6+nid:]) if a>.1})
    np.savez(name+'_fit.npz',v=full,pose=x[:6],f=f,size=size,ids=x[6:6+nid],exs=x[6+nid:],use=use,err=e,ok=ok); return full
if __name__=='__main__':
    fit('yrsa',(1500,1500),18)
