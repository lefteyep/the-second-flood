from skin import *
def eye_tex(path,iris=((.045,.058,.062),(.200,.232,.222),(.21,.17,.10)),res=1024,seed=2,vein=.45,scl=(.43,.36,.32)):
    y,x=np.mgrid[0:res,0:res].astype(np.float32); dx,dy=(x+.5)/res-.5,(y+.5)/res-.5; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); ri=.5*(.125/.5)**.6; rp=ri*.45; q=r/ri; rg=np.random.default_rng(seed)
    C=np.ones((res,res,3),np.float32)*np.array(scl,np.float32); C*=(1-.10*np.clip(noise(res,200,seed),-1,1))[...,None]
    # veins
    V=np.zeros((res,res),np.float32)
    for i in range(70):
        t=rg.uniform(0,2*np.pi); rr=.5; w=rg.uniform(.5,1.6); p=[]
        while rr>ri*rg.uniform(1.2,1.7): p.append((res*(.5+rr*np.cos(t)),res*(.5+rr*np.sin(t)))); rr-=.012; t+=rg.normal(0,.035)
        if len(p)>2: cv2.polylines(V,[np.round(np.array(p)*8).astype(np.int32)],False,float(rg.uniform(.3,1)),max(1,int(w)),cv2.LINE_AA,3)
    V=G(V,.8)*np.clip((q-1.1)/1.2,0,1); C*=1-vein*V[...,None]*np.array([.15,.62,.62]); C*=1-np.clip((q-1.4)/1.0,0,1)[...,None]*np.array([.10,.32,.34])
    # iris
    f=np.zeros_like(r); 
    for n_,am in ((60,.5),(113,.35),(190,.25)): ph=rg.uniform(0,6.28); f+=am*np.sin(a*n_+ph+1.8*np.sin(a*7+ph)+3*np.sin(q*4+ph))
    g=noise(res,14,seed+3,3)*.3; mid=np.array(iris[1])*(1+.38*f+g)[...,None]; dark=np.array(iris[0])*(1+.3*f+g)[...,None]; inner=np.array(iris[2])*(1+.3*f)[...,None]
    k=np.clip((q-.55)/.40,0,1)[...,None]; I=mid*(1-k)+dark*k; k=np.exp(-((q-.56)/.09)**2)[...,None]*.75; I=I*(1-k)+inner*k; I*=(1-.5*np.clip((q-.80)/.2,0,1))[...,None]
    pup=np.clip((r-rp)/(.03),0,1)[...,None]; I=I*pup+.003; lim=np.clip((1.05-q)/.09,0,1); lim=(lim*lim*(3-2*lim))[...,None]; C=C*(1-lim)+I*lim; C*=(1-.25*np.exp(-((q-1.07)/.09)**2))[...,None]
    C=np.clip(C,.002,1); cv2.imwrite(path,(np.clip(1.055*C**(1/2.4)-.055,0,1)*255).astype(np.uint8)[:,:,::-1])
def eyes(name,gaze=(0,0)):
    """list of (points cm Blender axes, faces, uv, centre) for both eyes; gaze degrees (to her left, up)"""
    from scipy.spatial.transform import Rotation as R
    d=ict(); q=np.load(name+'_fit.npz'); out=[]
    for m in (4,6):
        k=d['M']==m; F=d['F'][k]; T=d['T'][k]; i=np.unique(F[F>=0]); mp=np.zeros(len(d['v']),int); mp[i]=np.arange(len(i)); v=q['v'][i]; u=np.where(T[...,None]>=0,d['vt'][T],.5)-.5; r=np.linalg.norm(u,axis=-1,keepdims=True); uv=.5+u/np.maximum(r,1e-6)*.5*(r/.5)**.6
        A=np.c_[2*v,np.ones(len(v))]; s=np.linalg.lstsq(A,(v**2).sum(1),rcond=None)[0]; c=s[:3]; rad=np.sqrt(s[3]+c@c); v=R.from_euler('yx',[gaze[0],-gaze[1]],degrees=True).apply(v-c)+c; out.append((b(v),np.where(F>=0,mp[F],-1),uv,b(c),rad))
    return out
UP_R=[33,246,161,160,159,158,157,173,133]; LO_R=[33,7,163,144,145,153,154,155,133]; UP_L=[263,466,388,387,386,385,384,398,362]; LO_L=[263,249,390,373,374,380,381,382,362]
def slivers(P,W_,N,name,col):
    """thin tapering ribbons. P (n,k,3) paths, W_ (n,) widths, N (n,3) facing"""
    n,k,_=P.shape; t=np.gradient(P,axis=1); s=np.cross(t,N[:,None]); s/=np.linalg.norm(s,axis=-1,keepdims=True)+1e-9; w=W_[:,None,None]*np.clip(1.05-np.linspace(0,1,k)**1.6,.08,1)[None,:,None]*.5
    # cross section of a shallow roof, so that light catches it
    mid=P+np.cross(s,t/np.linalg.norm(t,axis=-1,keepdims=True))*w*.7; V=np.stack([P-s*w,mid,P+s*w],2).reshape(-1,3); a=np.arange(n)[:,None,None]*k*3+np.arange(k-1)[None,:,None]*3+np.array([0,1])[None,None]; a=a.ravel(); F=np.stack([a,a+1,a+4,a+3],1); return V,F
def lashes(name,lm,seed=1,scale=1.0,width=.024,per=1.0):
    """lashes grow along the lash strips of the ICT head, root at the lid"""
    from scipy.interpolate import LinearNDInterpolator; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    r=np.random.default_rng(seed); d=ict(); q=np.load(name+'_fit.npz')['v']; k=d['M']==11; F=d['F'][k]; T=d['T'][k]; n=len(d['vt']); e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,3]]]); _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); Ps=[];Ws=[]
    zz={c:(np.sign(b(q[F[lab[T[:,0]]==c].ravel()])[:,0].mean()),b(q[F[lab[T[:,0]]==c].ravel()])[:,2].mean()) for c in np.unique(lab[T[:,0]])}
    for c in np.unique(lab[T[:,0]]):
        m=lab[T[:,0]]==c; tt=T[m].ravel(); ff=F[m].ravel(); u,i=np.unique(tt,return_index=True); uv=d['vt'][u]-[6,0]; p=q[ff[i]]; a,b1=uv.min(0),uv.max(0)
        if b1[0]-a[0]<.2: continue
        f=LinearNDInterpolator(uv,p); top=p[uv[:,1]>b1[1]-.02][:,2].mean(); bot=p[uv[:,1]<a[1]+.02][:,2].mean(); s0,s1=(b1[1],a[1]) if top<bot else (a[1],b1[1])
        low=zz[c][1]<np.mean([z for g,z in zz.values() if g==zz[c][0]]); print('strip',zz[c],low); N=int((26 if low else 90)*per) if not(low and per<1) else 0
        if N<1: continue
       
        for x in np.sort(r.uniform(a[0]+.01,b1[0]-.01,N)):
            L=r.uniform(.6,1.0)*min(1,scale); vv=s0+(s1-s0)*np.linspace(.03,.97*L,6); lean=(x-(a[0]+b1[0])/2)*.06+r.normal(0,.008); pa=f(np.stack([np.clip(x+lean*np.linspace(0,1,6)**1.5,a[0]+.002,b1[0]-.002),vv],1))
            if np.isfinite(pa).all(): Ps.append(b(pa)); Ws.append(width*r.uniform(.7,1.1)*(.34 if low else 1.15))
    P=np.array(Ps); print('lashes',P.shape); return slivers(P,np.array(Ws),np.tile([0,-.3,1.],(len(P),1)),'lash',None)
def brows(name,lm,sub,n=420,seed=1,ln=.75,width=.016,thick=1.0,bend=1.0,curves=None):
    """hairs lying on the skin along the brow; sub = subdivided head npz"""
    r=np.random.default_rng(seed); t=cKDTree(sub['v']); Ps=[];Ws=[];Ns=[]
    from scipy.interpolate import make_interp_spline
    sets=curves or [(lm[up],lm[lo]) for up,lo in (([107,66,105,63,70],[55,65,52,53,46]),([336,296,334,293,300],[285,295,282,283,276]))]
    for cu,cl in sets:
        A=make_interp_spline(np.linspace(0,1,len(cu)),cu,k=2); B=make_interp_spline(np.linspace(0,1,len(cl)),cl,k=2)
        up=lo=None
        for u in r.beta(1.0,1.15,n):
            h=np.clip(r.normal(.5,.27*thick),-.15,1.1); p=A(u)*h+B(u)*(1-h); along=(A(min(u+.08,1))+B(min(u+.08,1)))/2-(A(max(u-.08,0))+B(max(u-.08,0)))/2; along/=np.linalg.norm(along); upv=A(u)-B(u); upv/=np.linalg.norm(upv); k=np.clip(1-u*2.2,0,1); dr=along*(1-.55*k)+upv*(.42*k+bend*(.22-.62*h)*(1-k))+r.normal(0,.10,3); dr/=np.linalg.norm(dr); L=ln*r.uniform(.5,1.1)*(1-.35*u); path=[]
            q=p.copy()
            for j in range(6): i=t.query(q)[1]; nn=sub['n'][i]; q=q-nn*((q-sub['v'][i])@nn); path.append(q+nn*(.012+.05*np.sin(j/5*2.2)*r.uniform(.4,1.2))); q=q+(dr+along*.10*j-upv*.05*j)*L/5
            Ps.append(path); Ws.append(width*r.uniform(.7,1.2)); Ns.append(nn)
    return slivers(np.array(Ps),np.array(Ws),np.array(Ns),'brow',None)

def lift(name,sub,pts):
    """points of the portrait -> points on the head"""
    from project import toimg,facing
    u,z=toimg(name,sub['v']); f=facing(name,sub['v'],unitn(sub['n']))>.2; i=np.where(f)[0]; return np.array([sub['v'][i[np.argmin(((u[i]-p)**2).sum(1)+ (z[i]-z[i].min())*.0)]] for p in np.array(pts,float)])
unitn=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
def yrsa_brows(sub):
    f=lambda P:lift('yrsa',sub,[((x/2.6+250)*1500/1005,(y/2.6+400)*1500/1005) for x,y in P]); A=f([(655,150),(760,122),(880,104),(1000,80),(1075,102),(1140,158)]); B=f([(655,205),(760,186),(880,158),(1000,116),(1075,130),(1142,168)]); m=np.array([-1,1,1]); return [(A,B),(A*m,B*m)]
