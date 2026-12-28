"""Heroine's head: ICT scan head fitted to the portrait, front (landmarks) and exact side (profile line) together."""
from fit import *; import cv2
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter,gaussian_filter1d
SZ=1500
def profile():
    s=cv2.imread('iva_side.png').astype(float); bg=np.median(s[:300,:60].reshape(-1,3),0); m=np.abs(s-bg).max(2)>26; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7))); x=np.array([np.argmax(r) if r.any() else -1 for r in m],float); return gaussian_filter1d(median_filter(x,9),2)
def main(show=True):
    d=np.load('ict.npz'); c=np.load('corr.npz'); L=np.load('iva_lm.npy')[:478]; ok=c['idx'][:,0]>=0; ok[468:]=False; X=profile(); print('profile x at rows',{y:int(X[y]) for y in range(420,1320,60)})
    ov=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]; W=np.ones(478); W[ov]=.35; idx=c['idx'][ok]; w=c['w'][ok]; T=L[ok,:2]; W=W[ok]; nid=100
    ex=list(d['ex']); use=[i for i,e in enumerate(ex) if not e.startswith(('eyeLook','Pupil','jawOpen','mouthFunnel'))]; S=lambda a:(a[...,idx,:]*w[...,None]).sum(-2); v0=S(d['v']); I=S(d['ID']).reshape(nid,-1); E=S(d['EX'][use]).reshape(len(use),-1); ne=len(use)
    F0=np.unique(d['F'][d['M']==0]); F0=F0[F0>=0]; vv=d['v'][F0]; mid=[]
    for y in np.arange(-10.6,5.2,.22):
        k=np.where((np.abs(vv[:,0])<.25)&(np.abs(vv[:,1]-y)<.16))[0]
        if len(k): mid.append(F0[k[np.argmax(vv[k,2])]])
    mid=np.unique(mid); f=SZ/2/np.tan(np.radians(9)); ys=np.arange(SZ)
    def pose(v,p): q=R.from_euler('yxz',p[:3]).apply(v)+[p[3],p[4],0]; z=p[5]*10-q[:,2]; return np.stack([SZ/2+f*q[:,0]/z,SZ/2-f*q[:,1]/z],1),q
    def side(v,p): q=R.from_euler('yxz',[0,p[1],0]).apply(v)+[0,p[4],0]; k=f/(p[5]*10); return p[6]-k*q[:,2],SZ/2-k*q[:,1]
    m0=d['v'][mid]; mI=d['ID'][:,mid].reshape(nid,-1); mE=d['EX'][use][:,mid].reshape(ne,-1)
    def res(x):
        a,e=x[7:7+nid],x[7+nid:]; P,_=pose(v0+(a@I+e@E).reshape(-1,3),x); r=(P-T)*W[:,None]; u,y=side(m0+(a@mI+e@mE).reshape(-1,3),x); rs=(u-np.interp(y,ys,X))*.8*((y>455)&(y<1310)); return np.r_[r.ravel()/6,rs/6,np.sqrt(.10)*a,np.sqrt(.8)*2*e]
    x0=np.zeros(7+nid+ne); x0[5]=f*17/(L[:,1].max()-L[:,1].min())/10; x0[6]=600; x0[7+nid:]=.01; lo=-np.ones_like(x0)*50; hi=-lo; hi[6]=3000; lo[6]=-500; hi[5]=500; lo[7:7+nid]=-2.4; hi[7:7+nid]=2.4; lo[7+nid:]=-1e-6; hi[7+nid:]=1
    x=least_squares(res,x0,bounds=(lo,hi),x_scale='jac',max_nfev=60).x; a,e=x[7:7+nid],x[7+nid:]; full=d['v']+np.tensordot(a,d['ID'],1)+np.tensordot(e,d['EX'][use],1); P,q=pose(S(full),x); u,y=side(full[mid],x)
    print('front err px',np.hypot(*(P-T).T).mean().round(2),'side',np.abs(u-np.interp(y,ys,X))[(y>455)&(y<1310)].mean().round(2),'pose',np.degrees(x[:3]).round(2),x[3:7].round(2),{ex[use[i]]:round(z,2) for i,z in enumerate(e) if z>.1})
    # exact pass: landmarks in the picture plane, profile in depth
    r=R.from_euler('yxz',x[:3]); z=x[5]*10-q[:,2]; er=T-P; good=np.hypot(*er.T)<np.percentile(np.hypot(*er.T),97); dv=r.inv().apply(np.stack([er[:,0]*z/f,-er[:,1]*z/f,0*z],1)); A=S(full)[good]; dv=dv[good]; k=f/(x[5]*10); g=(y>455)&(y<1310); ds=-(np.interp(y,ys,X)-u)[g]/k; B=full[mid][g]
    mir=np.array([-1,1,1]); Pa=np.r_[A,A*mir]; Dv=np.r_[dv,dv*mir]; fx=RBFInterpolator(Pa[:,:],Dv[:,:2],smoothing=1.5,kernel='linear'); fz=RBFInterpolator(np.r_[B,[[s*7,yy,-2] for s in(-1,1) for yy in(-6,-2,2,5)]],np.r_[ds,np.zeros(8)],smoothing=.6,kernel='linear'); D=np.c_[fx(full),fz(full)]; dist=cKDTree(np.r_[Pa,B]).query(full)[0]; kk=np.exp(-(np.maximum(dist-.8,0)/2.6)**2); out=full+D*kk[:,None]
    for n in ([4,5],[6,7]): i=np.unique(d['F'][np.isin(d['M'],n)]); i=i[i>=0]; out[i]=full[i]+(D*kk[:,None])[i].mean(0)
    P2,_=pose(S(out),x); u2,y2=side(out[mid],x); print('refined front',np.hypot(*(P2-T).T).mean().round(2),'side',np.abs(u2-np.interp(y2,ys,X))[g].mean().round(2)); np.savez('iva_fit.npz',v=out,pose=x[:7],f=f,size=(SZ,SZ),ok=ok)
    a=cv2.imread('iva_ref.png'); s=cv2.imread('iva_side.png'); vis=out[F0]; Q,_=pose(vis,x); 
    for q_ in Q: cv2.circle(a,(int(q_[0]),int(q_[1])),2,(0,255,0),-1)
    U,Y=side(vis,x); [cv2.circle(s,(int(i),int(j)),2,(0,255,0),-1) for i,j,z_ in zip(U,Y,vis[:,0]) if z_>-.2]
    cv2.imwrite('v.png',np.hstack([a,s])[::2,::2])
if __name__=='__main__': main()
