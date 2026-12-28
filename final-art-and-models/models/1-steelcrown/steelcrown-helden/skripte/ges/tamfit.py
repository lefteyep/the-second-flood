import sys,os,numpy as np,cv2
X0,Y0,S=146,70,240
def lm():
    import mediapipe as mp; from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
    det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=os.path.expanduser('~/dl/fl.task')),min_face_detection_confidence=.1))
    a=cv2.imread('/root/w/n_tamrin.png')[Y0:Y0+S,X0:X0+S]; im=cv2.resize(a,(1500,1500),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite('tam_ref.png',im)
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); L=np.array([(l.x*1500,l.y*1500,l.z*1500) for l in r.face_landmarks[0]]); np.save('tam_lm.npy',L); print('lm',len(L)); d=im.copy(); [cv2.circle(d,(int(q[0]),int(q[1])),4,(0,255,0),-1) for q in L]; cv2.imwrite('v0.png',d[::2,::2]); sys.stdout.flush(); os._exit(0)
def fit():
    from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as R; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
    d=np.load('ict.npz'); c=np.load('corr.npz'); L=np.load('tam_lm.npy')[:478]; ok=c['idx'][:,0]>=0; ok[468:]=False
    low=[397,365,379,378,400,377,152,148,176,149,150,136,172,58,288]; ov=[10,338,297,332,284,251,389,356,454,323,361,132,93,234,127,162,21,54,103,67,109]
    W=np.ones(478); W[ov]=.4; W[low]=.15; idx=c['idx'][ok]; w=c['w'][ok]; T=L[ok,:2]; W=W[ok]; nid=100; ex=list(d['ex']); use=[i for i,e in enumerate(ex) if e.startswith(('brow','eyeSquint','eyeBlink','eyeWide'))]
    s=lambda a:(a[...,idx,:]*w[...,None]).sum(-2); v0=s(d['v']); I=s(d['ID']).reshape(nid,-1); E=s(d['EX'][use]).reshape(len(use),-1); ne=len(use); f=750/np.tan(np.radians(4))
    def pr(v,p): q=R.from_euler('yxz',p[:3]).apply(v)+[p[3],p[4],0]; z=p[5]*10-q[:,2]; return np.stack([750+f*q[:,0]/z,750-f*q[:,1]/z],1),q
    # extra: crown of the bald skull and ears seen in the picture (crop pixels)
    F0=np.unique(d['F'][d['M']<=1]); F0=F0[F0>=0]; vv=d['v'][F0]
    k=1500/S; crown=(97-Y0)*k; wl,wr=(198-X0)*k,(322-X0)*k   # skull width above the ears (y 160)
    it=F0[np.argsort(-vv[:,1])[:40]]; band=F0[(np.abs(vv[:,1]-6.)<.8)]; bl=band[np.argsort(-d['v'][band,0])[:12]]; br=band[np.argsort(d['v'][band,0])[:12]]
    kk=np.r_[it,bl,br]; K0=d['v'][kk]; KI=d['ID'][:,kk].reshape(nid,-1)
    def res(x):
        a,e=x[6:6+nid],x[6+nid:]; P,_=pr(v0+(a@I+e@E).reshape(-1,3),x); r=(P-T)*W[:,None]; Q,_=pr(K0+(a@KI).reshape(-1,3),x); g=np.r_[(Q[:40,1].mean()-crown)*3,(Q[40:52,0].mean()-wr)*2,(Q[52:,0].mean()-wl)*2]
        return np.r_[r.ravel()/6,g/6,np.sqrt(.25)*a,np.sqrt(.8)*2*e]
    x0=np.zeros(6+nid+ne); x0[5]=f*17/(L[:,1].max()-L[:,1].min())/10; x0[6+nid:]=.01; lo=-np.ones_like(x0)*900; hi=-lo; lo[6:6+nid]=-2.2; hi[6:6+nid]=2.2; lo[6+nid:]=-1e-6; hi[6+nid:]=1
    x=least_squares(res,x0,bounds=(lo,hi),x_scale='jac',max_nfev=50).x; a,e=x[6:6+nid],x[6+nid:]; full=d['v']+np.tensordot(a,d['ID'],1)+np.tensordot(e,d['EX'][use],1); P,q=pr(s(full),x)
    print('err',np.hypot(*(P-T).T).mean().round(2),'pose',np.degrees(x[:3]).round(2),x[3:6].round(2),{ex[use[i]]:round(z,2) for i,z in enumerate(e) if z>.1}); 
    # exact pass in the picture plane, mirrored so the face stays symmetric; not on the hidden jaw
    r=R.from_euler('yxz',x[:3]); z=x[5]*10-q[:,2]; er=T-P; g=(np.hypot(*er.T)<np.percentile(np.hypot(*er.T),96))&(W>.3); dv=r.inv().apply(np.stack([er[:,0]*z/f,-er[:,1]*z/f,0*z],1))[g]; A=s(full)[g]; m=np.array([-1,1,1]); Pa=np.r_[A,A*m]; Dv=np.r_[dv,dv*m]; D=RBFInterpolator(Pa,Dv,smoothing=2.,kernel='linear')(full); ds=cKDTree(Pa).query(full)[0]; out=full+D*np.exp(-(np.maximum(ds-.6,0)/2.2)**2)[:,None]
    for n in([4,5],[6,7]): i=np.unique(d['F'][np.isin(d['M'],n)]); i=i[i>=0]; out[i]=full[i]+(out-full)[i].mean(0)
    P2,_=pr(s(out),x); print('refined',np.hypot(*(P2-T).T).mean().round(2)); np.savez('tam_fit.npz',v=out,pose=x[:6],f=f,size=(1500,1500),crop=(X0,Y0,S)); im=cv2.imread('tam_ref.png'); Q,_=pr(out[F0],x); [cv2.circle(im,(int(i),int(j)),2,(0,255,0),-1) for i,j in Q]; cv2.imwrite('v.png',im[::2,::2]); print('bbox',out[F0].min(0),out[F0].max(0))
if __name__=='__main__': dict(lm=lm,fit=fit)[sys.argv[1]]()
