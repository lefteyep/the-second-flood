"""fit to a front sheet, a portrait at an angle and a side view at the same time. views: (name, fov, weight, weight of the outline, start yaw)"""
import sys, cv2; from fit2 import *
OV=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
def contour(img,y0,y1,skip,thr=22):
    im=cv2.imread(img).astype(float); a=cv2.GaussianBlur(im,(0,0),3); m=(a.max(2)-a.min(2)>thr); ys=np.array([y for y in range(y0,y1,10) if not skip[0]<y<skip[1]]); return np.stack([[np.argmax(m[y]) for y in ys],ys],1).astype(float)
def fit3v(out,views,sname,fovs,C,pts,lam_id=.12,lam_ex=4,nid=100,wside=1.2,nfev=150,maxid=2.2,ban=('mouthShrug','mouthFrown','noseSneer','cheekPuff','mouthStretch','mouthFunnel','mouthRoll')):
    d=np.load('ict.npz'); c=np.load('corr.npz'); ok=c['idx'][:,0]>=0; ok[468:]=False; idx=c['idx'][ok]; w=c['w'][ok]; ii=np.where(ok)[0]; pos={k:i for i,k in enumerate(ii)}; ex=list(d['ex']); use=[i for i,e in enumerate(ex) if not e.startswith(('eyeLook','Pupil'))]; ne=len(use)
    S=lambda a:(a[...,idx,:]*w[...,None]).sum(-2); v0=S(d['v']); I=S(d['ID'][:nid]).reshape(nid,-1); E=S(d['EX'][use]).reshape(ne,-1); nv=len(views)+1; n6=6*nv
    T=[];Ws=[];fs=[]
    for n,fov,wt,wo,yaw in views: L=np.load(n+'_lm.npy')[:478]; W=np.full(478,wt); W[OV]=wt*wo; T.append(L[ok,:2]); Ws.append(W[ok][:,None]); fs.append(750/np.tan(np.radians(fov/2)))
    fs.append(750/np.tan(np.radians(fovs/2))); mid=[pos[k] for k in (151,9,8,168,6,197,195,5,4,1,19,94,2,164,0,11,12,15,16,17,18,200,199,175) if k in pos]; pk=[k for k in pts if k in pos]; pi=[pos[k] for k in pk]; pt=np.array([pts[k] for k in pk],float)
    def proj(v,p,f): q=R.from_euler('yxz',p[:3]).apply(v)+[p[3],p[4],0]; z=p[5]*10-q[:,2]; return np.stack([750+f*q[:,0]/z,750-f*q[:,1]/z],1)
    tr=cKDTree(C); t=np.gradient(C,axis=0); nn=np.stack([t[:,1],-t[:,0]],1); nn/=np.linalg.norm(nn,axis=1)[:,None]
    def res(x):
        v=v0.ravel()+x[n6:n6+nid]@I+x[n6+nid:]@E; v=v.reshape(-1,3); r=[((proj(v,x[6*k:6*k+6],fs[k])-T[k])*Ws[k]).ravel()/6 for k in range(nv-1)]; s=proj(v,x[n6-6:n6],fs[-1]); j=tr.query(s[mid])[1]; r+=[wside*2*((s[mid]-C[j])*nn[j]).sum(1)/6,wside*1.5*(s[pi]-pt).ravel()/6,np.sqrt(lam_id)*x[n6:n6+nid],np.sqrt(lam_ex)*2*x[n6+nid:]]; return np.concatenate(r)
    x0=np.zeros(n6+nid+ne)
    for k,(n,fov,wt,wo,yaw) in enumerate(views): x0[6*k]=yaw; x0[6*k+5]=fs[k]*23/np.ptp(T[k][:,1])/1.3/10
    x0[n6-6]=-np.pi/2; x0[n6-1]=fs[-1]*18/1100/10*1.; x0[n6-3]=6
    lo=-np.ones_like(x0)*50; hi=-lo
    for k in range(nv): hi[6*k+5]=300
    lo[n6:n6+nid]=-maxid; hi[n6:n6+nid]=maxid; lo[n6+nid:]=-1e-6; hi[n6+nid:]=1; x0[n6+nid:]=.01
    for i,u in enumerate(use):
        if ex[u].startswith(ban): hi[n6+nid+i]=.04
    s=least_squares(res,x0,bounds=(lo,hi),x_scale='jac',max_nfev=nfev); x=s.x; a_id,a_ex=x[n6:n6+nid],x[n6+nid:]
    full=d['v']+np.tensordot(a_id,d['ID'][:nid],1)+np.tensordot(a_ex,d['EX'][use],1); neu=d['v']+np.tensordot(a_id,d['ID'][:nid],1); print('cost',s.cost.round(1),'nfev',s.nfev)
    for k,(n,*_) in enumerate(views):
        e=proj(S(full),x[6*k:6*k+6],fs[k])-T[k]; print(n,'err',np.hypot(*e.T).mean().round(1),'pose',np.degrees(x[6*k:6*k+3]).round(1),'dist',x[6*k+5].round(1)); np.savez(f'{out}_{n}_fit.npz',v=full,pose=x[6*k:6*k+6],f=fs[k],size=(1500,1500),err=e,ok=ok)
    q=proj(S(full),x[n6-6:n6],fs[-1]); j=tr.query(q[mid])[1]; print('side pose',np.degrees(x[n6-6:n6-3]).round(1),x[n6-3:n6].round(1),dict(zip(pk,(q[pi]-pt).round().tolist())),'profile',((q[mid]-C[j])*nn[j]).sum(1).round()); print({str(ex[use[i]]):round(a,2) for i,a in enumerate(a_ex) if a>.08},'ids',np.abs(a_id).max().round(2))
    np.savez(f'{out}_s_fit.npz',v=full,pose=x[n6-6:n6],f=fs[-1],size=(1500,1500)); np.savez(f'{out}_form.npz',v=full,neutral=neu,ids=a_id,exs=a_ex,use=use); return full
if __name__=='__main__':
    C=contour('y5_s_ref.png',290,1330,(540,640)); im=cv2.imread('y5_s_ref.png'); P={263:(313,675),291:(261,1107),4:(30,848),0:(110,1072),17:(124,1160),152:(225,1356),358:(191,915)}
    for x,y in C: cv2.circle(im,(int(x),int(y)),5,(0,255,0),-1)
    for x,y in P.values(): cv2.circle(im,(x,y),7,(0,0,255),-1)
    cv2.imwrite('o2.jpg',im[::2,::2])
    fit3v('y5',[('y5',5,.8,.7,0.),('yrsa',18,1.,.4,.1)],'y5_s',5,C,P)
