"""Head from a painted head sheet (front, side, back at one scale): ICT scan head fitted to front landmarks and side profile at once,
then its outline is brought onto the painted outline in all views. python3 kfit.py lm|fit tam|orv"""
import sys,os,numpy as np,cv2
from scipy.spatial.transform import Rotation as R
CFG=dict(
 tam=dict(f='tamrin-koepfe',crop=(-80,30,720),cxF=281.,cxB=1405.,top=68,ear=(929,402,324,482),earF=(57,498),bot=690,skip=(335,512),neckF=[(560,109,453),(620,109,452),(660,108,453),(690,106,455)],neckS=[(690,718,1066),(730,736,1078),(780,742,1100)]),
 orv=dict(f='orvell-koepfe',crop=(-87,30,720),cxF=273.,cxB=1403.,top=52,ear=(927,393,310,476),earF=(57,490),bot=660,skip=(312,490),neckF=[(560,138,414),(620,138,414),(660,130,424),(690,112,440)],neckS=[(660,740,1030),(700,752,1038),(760,772,1070)]))
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def img(k):
    c=CFG[k]; return cv2.imread(f'/root/w/bl/{c["f"]}.png')
def crop(k):
    I=img(k); x0,y0,S=CFG[k]['crop']; J=cv2.copyMakeBorder(I,200,200,200,200,cv2.BORDER_REPLICATE); return cv2.resize(J[y0+200:y0+S+200,x0+200:x0+S+200],(1500,1500),interpolation=cv2.INTER_CUBIC)
def lm(k):
    import mediapipe as mp; from mediapipe.tasks import python as P; from mediapipe.tasks.python import vision as V
    det=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path=os.path.expanduser('~/dl/fl.task')),min_face_detection_confidence=.1)); im=crop(k); cv2.imwrite(f'{k}k_ref.png',im); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))); L=np.array([(l.x*1500,l.y*1500,l.z*1500) for l in r.face_landmarks[0]]); np.save(f'{k}k_lm.npy',L); [cv2.circle(im,(int(q[0]),int(q[1])),3,(0,255,0),-1) for q in L]; cv2.imwrite(f'{k}k_v0.png',im[::2,::2]); print('ok',L[:,0].min(),L[:,0].max()); sys.stdout.flush(); os._exit(0)
def outline(k):
    """left and right edge per row of front, side and back"""
    I=img(k).astype(float); bg=np.median(I[:20].reshape(-1,3),0); m=(np.abs(cv2.GaussianBlur(I,(0,0),1.)-bg).max(2)>17).astype(np.uint8); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,np.ones((9,9))); o={}
    for n,(a,b) in dict(F=(0,540),S=(540,1130),B=(1150,1660)).items():
        q=m[:,a:b]; o[n]=np.array([(np.argmax(r)+a,b-1-np.argmax(r[::-1])) if r.any() else (np.nan,np.nan) for r in q],float)
        for j in(0,1): z=o[n][:,j]; g=np.isfinite(z); o[n][:,j]=np.interp(np.arange(len(z)),np.flatnonzero(g),z[g])
    return o
def fit(k):
    from scipy.optimize import least_squares; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as g1,median_filter
    C=CFG[k]; x0,y0,S=C['crop']; d=np.load('ict.npz'); c=np.load('corr.npz'); L=np.load(f'{k}k_lm.npy')[:478]; L=np.stack([L[:,0]*S/1500+x0,L[:,1]*S/1500+y0],1)
    for a,b in((13,14),(312,317),(82,87),(311,402),(81,178),(310,318),(80,88),(415,324),(191,95)): L[a]=L[b]=(L[a]+L[b])/2
    ok=c['idx'][:,0]>=0; ok[468:]=False; O=outline(k)
    low=[397,365,379,378,400,377,152,148,176,149,150,136,172,58,288,361,132,323,93]; ov=[10,338,297,332,284,251,389,356,454,127,162,21,54,103,67,109,234]; W=np.ones(478); W[ov]=.3; W[low]=.0; idx=c['idx'][ok]; w=c['w'][ok]; T=L[ok]; W=W[ok]; nid=100; ex=list(d['ex']); use=[i for i,e in enumerate(ex) if e.startswith(('brow','eyeSquint','eyeBlink','eyeWide','mouthPress','noseSneer'))]; ne=len(use)
    Sm=lambda a:(a[...,idx,:]*w[...,None]).sum(-2); v0=d['v']; V0=Sm(v0); I=Sm(d['ID']).reshape(nid,-1); E=Sm(d['EX'][use]).reshape(ne,-1); F=d['F']; M=d['M']; sk=np.unique(F[M<=1]); sk=sk[sk>=0]; vv=v0[sk]
    mid=[];bk=[]
    for y in np.arange(-8.5,14.4,.4):
        q=np.where((np.abs(vv[:,0])<.35)&(np.abs(vv[:,1]-y)<.25))[0]
        if len(q): mid.append(sk[q[np.argmax(vv[q,2])]]); bk.append(sk[q[np.argmin(vv[q,2])]])
    mid,bk=np.unique(mid),np.unique([b for b in bk if v0[b,1]>-4]); topi=sk[np.argsort(-vv[:,1])[:20]]; band=[]
    for y in np.arange(4.5,12,1.): q=np.where(np.abs(vv[:,1]-y)<.5)[0]; band.append(sk[q[np.argsort(-vv[q,0])[:4]]])
    band=np.array(band); er=np.where((np.abs(v0[:,0])>EARX)&(np.abs(v0[:,1]-EARY)<4)&np.isin(np.arange(len(v0)),sk))[0]; erL=er[v0[er,0]>0]
    rows=np.arange(941.); SF=O['S'][:,0]; SB=O['S'][:,1]; FL,FR=O['F'].T
    def q_(v,p): return R.from_euler('yxz',p[:3]).apply(v)
    def front(v,p): q=q_(v,p); return np.stack([p[3]+p[5]*q[...,0],p[4]-p[5]*q[...,1]],-1)
    def side(v,p): q=R.from_euler('yxz',[0,p[1]+p[7],0]).apply(v); return np.stack([p[6]-p[5]*q[...,2],p[4]-p[5]*q[...,1]],-1)
    pk=lambda ii:(d['v'][ii],d['ID'][:,ii].reshape(nid,-1)); sets=[pk(i) for i in(mid,bk,topi,band.ravel(),erL)]
    ylim=(C['top']+25,430 if k=='tam' else 470)
    def res(x):
        a,e=x[8:8+nid],x[8+nid:]; P=front(V0+(a@I+e@E).reshape(-1,3),x); r=(P-T)*W[:,None]; g=lambda n:sets[n][0]+(a@sets[n][1]).reshape(-1,3); m=side(g(0),x); y=m[:,1]; rs=(m[:,0]-np.interp(y,rows,SF))*((y>ylim[0])&(y<ylim[1]))*.7; b=side(g(1),x); y=b[:,1]; rb=(b[:,0]-np.interp(y,rows,SB))*((y>ylim[0])&(y<480))*.4; t=front(g(2),x)[:,1].mean()-C['top']; z=front(g(3),x).reshape(-1,4,2).mean(1); rw=(z[:,0]-np.interp(z[:,1],rows,FR))*((z[:,1]>C['top']+30)&(z[:,1]<C['skip'][0]))*.6; u=side(g(4),x).mean(0)-np.array(C['ear'][:2]); return np.r_[r.ravel()/3,rs/3,rb/3,t,rw,u*1.,np.sqrt(.15)*a,np.sqrt(.8)*2*e,x[1]*4,x[7]*900,x[0]*20]
    s0=620/22.; x=np.r_[0,0,0,C['cxF'],340,s0,900,0,np.zeros(nid),np.full(ne,.01)]; lo=np.r_[-.3,-.4,-.3,0,0,5,0,-.2,np.full(nid,-2.4),np.full(ne,-1e-6)]; hi=np.r_[.3,.4,.3,900,900,90,1600,.2,np.full(nid,2.4),np.ones(ne)]; x=least_squares(res,x,bounds=(lo,hi),x_scale='jac',max_nfev=40).x; a,e=x[8:8+nid],x[8+nid:]; full=d['v']+np.tensordot(a,d['ID'],1)+np.tensordot(e,d['EX'][use],1)
    P=front(Sm(full),x); print('front px',np.hypot(*(P-T)[W>.5].T).mean().round(2),'pose',np.degrees(x[:3]).round(1),x[3:8].round(2),{ex[use[i]]:round(z,2) for i,z in enumerate(e) if z>.1}); s=x[5]
    # exact pass, repeated: landmarks in the picture plane; outline rows of front, side and back
    ey=np.zeros(len(v0),bool); i=np.unique(F[np.isin(M,[4,5,6,7,8,9,10,11])]); ey[i[i>=0]]=1; skin=np.zeros(len(v0),bool); skin[sk]=1; mir=cKDTree(v0).query(v0*[-1,1,1])[1]; earw=earmask(v0); rot=R.from_euler('yxz',x[:3]); v=full.copy(); mm=np.array([-1,1,1]); ys=np.arange(C['top']+6,C['bot']-4,8.)
    sideR=R.from_euler('yxz',[0,x[1],0]); eyeset=[]
    for n in([4,5],[6,7]): i=np.unique(F[np.isin(M,n)]); eyeset.append(i[i>=0])
    # one smooth pull per direction, from landmarks and from the outline points of all views
    head=skin&(earw<.05)&~ey; mid_=head&(np.abs(v0[:,0])<.12); g_=W>.3; bot=C['bot']; an=np.where(head&(v0[:,1]<-12))[0][::25]; step=11
    def rb(P,D,sm,v): P,i=np.unique(P.round(4),axis=0,return_index=True); return RBFInterpolator(P,D[i],smoothing=sm,kernel='linear')(v)
    for it in range(7):
        q=q_(v,x); X,Y=x[3]+s*q[:,0],x[4]-s*q[:,1]; Z=x[6]-s*sideR.apply(v)[:,2]; A_=Sm(v); er_=(T-front(A_,x))[g_]; Pl=q_(A_[g_],x); cx_=[Pl];dx_=[er_[:,0]/s]; cy_=[Pl];dy_=[-er_[:,1]/s]; cz_=[];dz_=[]; st=[]
        for sg,edge in((1,FR),(-1,FL)):
            for y in np.r_[C['top']+9,C['top']+17,C['top']+28,np.arange(C['top']+45,705,step)]:
                if C['skip'][0]-12<y<C['skip'][1]+12: continue
                k_=np.flatnonzero(head&(np.abs(Y-y)<(9 if y>C['top']+40 else 5)))
                if not len(k_): continue
                m_=k_[np.argmax(X[k_]*sg)]; e_=np.interp(Y[m_],rows,edge)-X[m_]; cx_.append(q[m_:m_+1]); dx_.append([e_/s]); st.append(abs(e_))
        a_=np.mean(st); st=[]
        for y in np.r_[C['top']+10,C['top']+22,np.arange(C['top']+40,760,step)]:
            k_=np.flatnonzero(mid_&(np.abs(Y-y)<9))
            if not len(k_): continue
            f_=k_[np.argmin(Z[k_])]; b_=k_[np.argmax(Z[k_])]
            if abs(Y[f_]-bot)>14: e_=np.interp(Y[f_],rows,SF)-Z[f_]; cz_.append(q[f_:f_+1]); dz_.append([-np.clip(e_,-60,60)/s]); st.append(abs(e_))
            if y<C['neckS'][0][0]+8: e_=np.interp(Y[b_],rows,SB)-Z[b_]; cz_.append(q[b_:b_+1]); dz_.append([-np.clip(e_,-60,60)/s]); st.append(abs(e_))
        b0=np.mean(st); st=[]
        k_=np.flatnonzero(head&(Y<C['top']+25)); t_=k_[np.argmin(Y[k_])]; cy_.append(q[t_:t_+1]); dy_.append([(Y[t_]-C['top'])/s])
        for t in np.arange(CH[k][0]+4,CH[k][1],12.):
            k_=np.flatnonzero(mid_&(np.abs(Z-t)<10)&(Y>480)&(Y<720))
            if len(k_): m_=k_[np.argmax(Y[k_])]; e_=np.interp(Z[m_],*BOT[k])-Y[m_]; cy_.append(q[m_:m_+1]); dy_.append([-e_/s]); st.append(abs(e_))
        u=np.array(C['ear'][:2]); ec=Z[erL].mean(); cz_.append(np.array([[7.4,q[erL,1].mean(),q[erL,2].mean()],[-7.4,q[erL,1].mean(),q[erL,2].mean()]])); dz_.append(np.full(2,-(u[0]-ec)/s)); cz_.append(q[an]); dz_.append(0*an); cy_.append(q[an]); dy_.append(0*an)
        dq=np.stack([rb(np.concatenate(p),np.concatenate(t).astype(float),sm,q) for p,t,sm in((cx_,dx_,.6),(cy_,dy_,.6),(cz_,dz_,.6))],1)
        for i in eyeset: dq[i]=dq[i].mean(0)
        v=v+rot.inv().apply(dq*.85); print(it,'landmarks',np.hypot(*er_.T).mean().round(1),'front outline',round(a_,1),'side outline',round(b0,1),'under chin',np.mean(st).round(1),'px')
    # eyeballs: iris on the painted iris, surface just behind the lid edges
    q=q_(v,x); full_=np.where(c['idx'][:478,0]>=0)[0]; rim=dict(r=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],l=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249])
    for i in eyeset:
        p=q[i]; z=np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p**2).sum(1),rcond=None)[0]; o=z[:3]; r_=np.sqrt(z[3]+o@o); lft=o[0]>0; t=L[473 if lft else 468]; o2=np.array([(t[0]-x[3])/s,(x[4]-t[1])/s,o[2]]); ii=np.array(rim['l' if lft else 'r']); ii=ii[c['idx'][ii,0]>=0]; e=(q[c['idx'][ii]]*c['w'][ii][...,None]).sum(1); h2=r_**2-((e[:,:2]-o2[:2])**2).sum(1); zz=e[:,2]-np.sqrt(np.maximum(h2,0)); o2[2]=np.percentile(zz[h2>.05*r_**2],6)-.03; print('eyeball r',r_.round(2),'moved',(o2-o).round(2)); q[i]+=o2-o
    v=rot.inv().apply(q)
    # ear onto the painted ear: size and place from side and front
    q=q_(v,x); Z=x[6]-s*q[:,2]; Y=x[4]-s*q[:,1]
    for sg in(1,-1):
        co=(earw>.9)&(q[:,0]*sg>0); bz=[Z[co].min(),Z[co].max(),Y[co].min(),Y[co].max()]; cx,cy,ya,yb=C['ear']; kx=EW[k]/(bz[1]-bz[0]); ky=(yb-ya)/(bz[3]-bz[2]); tz=cx+(Z-(bz[0]+bz[1])/2)*kx; ty=(ya+yb)/2+(Y-(bz[2]+bz[3])/2)*ky; we=earw*(q[:,0]*sg>0); e_=np.array(C['earF'])[0 if sg<0 else 1]; X=x[3]+s*q[:,0]; mxx=X[co].max() if sg>0 else X[co].min(); inn=X[co].min() if sg>0 else X[co].max(); print('ear box',np.round(bz),'x',round(inn),round(mxx),'->',e_); q[:,2]-=we*(tz-Z)/s; q[:,1]-=we*(ty-Y)/s; q[:,0]+=we*we*(e_-mxx)/s*np.clip((X-inn)/(mxx-inn),0,1)
    v=rot.inv().apply(q); f=1e5; k15=1500/S; D=f/(s*k15)/10; np.savez(f'{k}k_fit.npz',v=v,pose=np.r_[x[:3],(x[3]-x0-S/2)/s,-(x[4]-y0-S/2)/s,D],f=f,size=(1500,1500),crop=(x0,y0,S),side=x[6],s=s,pitch=x[7],earw=earw); view(k)
EARX,EARY=7.55,0.; CH=dict(tam=(566,722),orv=(604,738)); EW=dict(tam=108,orv=106)
BOT=dict(tam=([566,580,600,640,680,712,722],[620,655,672,684,683,674,668]),orv=([604,615,640,680,715,738],[622,640,652,653,650,648]))
def earmask(v0):
    """1 on the ear, fading out over the skin around it (template)"""
    ax=np.abs(v0[:,0]); return sst(6.6,7.6,ax+.0*v0[:,1])*sst(5.2,3.6,np.abs(v0[:,1]-EARY))*sst(-6.,-4.,v0[:,2])*sst(3.4,1.8,v0[:,2])
def view(k):
    d=np.load('ict.npz'); q=np.load(f'{k}k_fit.npz'); C=CFG[k]; I=img(k); v=q['v']; F=d['F'][np.isin(d['M'],[0,1])]; F=F[(F>=0).all(1)]; r=R.from_euler('yxz',q['pose'][:3]).apply(v); s=float(q['s']); x0,y0,S=q['crop']; cx=q['pose'][3]*s+x0+S/2; cy=y0+S/2-q['pose'][4]*s; J=I.copy()
    n=np.cross(r[F[:,1]]-r[F[:,0]],r[F[:,2]]-r[F[:,0]]); H=np.full_like(I,120)
    for a,u in((0,cx+s*r[:,0]),(1,float(q['side'])-s*r[:,2]),(2,C['cxB']-s*r[:,0])):
        dr=np.array([[0,0,1.],[1,0,0],[0,0,-1]])[a]; nn=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); L=nn@(dr*.8+np.array([.0,.5,0])*1+np.array([.35,0,0])*(a!=1)+np.array([0,0,.35])*(a==1)); z=(r@dr)[F].mean(1); P=np.stack([u,cy-s*r[:,1]],1); vis=(nn@dr)>0
        for i in np.argsort(z):
            if vis[i]: cv2.fillConvexPoly(H,(P[F[i]]*16).round().astype(np.int32),(int(np.clip(L[i],0.05,1)*235),)*3,cv2.LINE_8,4)
    m=(np.abs(H.astype(int)-120).max(2)>0).astype(np.uint8); e=m-cv2.erode(m,np.ones((3,3))); J[e>0]=(60,60,255); cv2.imwrite(f'{k}k_v.png',np.vstack([J[:800],H[:800]]))
if __name__=='__main__': dict(lm=lm,fit=fit,view=view)[sys.argv[1]](sys.argv[2])
