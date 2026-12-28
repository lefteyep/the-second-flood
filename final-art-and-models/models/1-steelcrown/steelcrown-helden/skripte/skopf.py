"""Heads of the Steelcrown heroes: ICT scan head fitted to the painted face (ges/tamfit.py), placed so that the front view covers the picture, painted from it.
A head keeps figure centimetres: f forward, d to his left, z up (see tam.C)."""
import os,sys,subprocess,numpy as np,cv2,ek
from ek import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter
LOW=False; GAME=False     # game export: the short hairs are baked onto the skin, a few hundred locks stay as shape
GES='/root/w/ges'; X0=-1.2
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
LUM=A(.2126,.7152,.0722)
def G2(I,s): return cv2.GaussianBlur(I.astype(np.float32),(0,0),s)
def neckw(P):
    z=P[:,2]*100; b=sst(164,170.5,z); c=sst(160.5,156.5,z); return {'head':b,'neck':(1-b)*(1-c),'chest':(1-b)*c}
class Head:
    def __init__(h,name,cx,top,zt,K=.1223,off=0.,pitch=1.):
        q=np.load(f'{GES}/{name}_fit.npz'); h.n=name; h.fit=q['v']; h.po=q['pose']; h.f=float(q['f']); x0,y0,S=q['crop']; h.k=S/1500.; h.K=K; h.off=off; h.X=(x0-cx)*K; h.Z=zt-(y0-top)*K; h.s=h.f/(h.po[5]*10)*h.k*K; h.ict=np.load(GES+'/ict.npz'); c=np.load(GES+'/corr.npz'); h.lm=(h.fit[c['idx']]*c['w'][...,None]).sum(1); h.I=lin(cv2.imread(f'{GES}/{name}_ref.png')[:,:,::-1].astype(np.float32)/255).astype(np.float32)
    def pix(h,v): q=Ro.from_euler('yxz',h.po[:3]).apply(v)+[h.po[3],h.po[4],0]; z=h.po[5]*10-q[:,2]; return 750+h.f*q[:,0]/z,750-h.f*q[:,1]/z,q[:,2]
    def cm(h,v):
        """scan centimetres -> figure metres; front view = the picture"""
        sh=np.shape(v); x,y,z=h.pix(np.asarray(v,float).reshape(-1,3)); return (np.stack([z*h.s+h.off+X0,x*h.k*h.K+h.X,h.Z-y*h.k*h.K],-1)*.01).reshape(sh)
    def dirs(h,n): r=Ro.from_euler('yxz',h.po[:3]).apply(n); return np.stack([r[:,2],r[:,0],r[:,1]],1)
    def at(h,I,x,y):
        x,y=x.astype(np.float32),y.astype(np.float32); o=[cv2.remap(I,a.reshape(-1,1),b.reshape(-1,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[:,0] for a,b in zip(np.array_split(x,len(x)//30000+1),np.array_split(y,len(y)//30000+1))]; return np.concatenate(o)
    def sub(h,lv):
        f=f'{GES}/{h.n}_sub{lv}.npz'; src=f'{GES}/{h.n}_fit.npz'
        if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(src): subprocess.run([sys.executable,'-c',f"import geo; geo.subdivide('{h.n}',{lv})"],cwd=GES,check=True,stdout=subprocess.DEVNULL)
        s=np.load(f); V,N,F=s['v'],s['n'],s['F']; k=np.unique(F); mp=np.zeros(len(V),int); mp[k]=np.arange(len(k)); V,N=V[k],N[k]; return np.stack([V[:,0],V[:,2],-V[:,1]],1),np.stack([N[:,0],N[:,2],-N[:,1]],1),mp[F],s['mi']
    def skin(h,mask,keep,tone,flat=.75,hairy=None):
        """mask: where the picture shows clean skin (0..1, 1500 px); keep: eyes, brows, lips; tone: linear skin colour elsewhere"""
        c,n,F,mi=h.sub(3 if ek.Q>.6 and not GAME else 2); x,y,_=h.pix(c); d=h.dirs(n); I=h.I; m=mask.astype(np.float32); lo=np.stack([G2(I[...,i]*m,34) for i in range(3)],-1)/np.maximum(G2(m,34),1e-3)[...,None]; w=np.clip(np.maximum(m,keep),0,1)
        T=np.asarray(tone); C0,L0,W0=h.at(I,x,y),h.at(lo,x,y),h.at(w,x,y).clip(0,1); XM=1500-x; mx=2*(h.pix(np.array([[0,2.,8.]]))[0][0])-x; L1=h.at(lo,mx,y); L=((L0+L1)/2).clip(1e-4); fr=sst(.12,.45,d[:,0]); E0=G2((mask>.5).astype(np.float32),26); edge=h.at(sst(.50,.80,E0).astype(np.float32),x,y); conf=(np.maximum(W0*edge,h.at(keep.astype(np.float32),x,y))*fr).clip(0,1)[:,None]
        l=(L@LUM)[:,None]; lt=T@LUM; Lf=lerp(L,L/l*lt,flat); det=np.clip(C0/np.maximum(L0,1e-3),.02,2.6); col=Lf*det; P=h.cm(c); full=(conf[:,0]>.9)&(h.at(keep.astype(np.float32),x,y)<.05); T=np.median(col[full],0) if full.sum()>50 else T; h.tone=T; blot=fbm(P,9,4,8); base=T*(1+.10*blot+.05*fbm(P,300,2,9))[:,None]*(1+.10*fbm(P,24,4,3)+.05*fbm(P,110,3,5))[:,None]; K=h.at(keep.astype(np.float32),x,y).clip(0,1)[:,None]; col=lerp(base,col,conf); p=Part(P,F,np.clip(col*getattr(h,'dark',1.),.0015,1),.46,0.,bone='head',name='skin'); p.mat='skin'; p.c=c; p.nn=d; p.px=np.stack([x,y],1); p.mi=mi; p.conf=conf[:,0]
        po=ridged(P,560,2,5); g=(G2((I@LUM),1.6)-G2((I@LUM),9))/np.maximum(G2((I@LUM),9),.01); rel=h.at(g,x,y).clip(-.35,.35)*conf[:,0]; nn=p.normals(); p.v=p.v+nn*(rel*.00085-.00007*sst(.5,.88,po))[:,None]; p.rough=np.clip(.56+.08*fbm(P,80,3,3),.36,.75); p.wfun=neckw; return p
    def eyes(h,iris='#24150c',rim='#0f0906',inn='#38220f',white='#8f8175'):
        out=[]; M=h.ict['M']
        for m in(4,6):
            i=np.unique(h.ict['F'][M==m]); i=i[i>=0]; v=h.fit[i]; s=np.linalg.lstsq(np.c_[2*v,np.ones(len(v))],(v**2).sum(1),rcond=None)[0]; c=s[:3]; r=np.sqrt(s[3]+c@c); k=int(300*ek.Q)+60; th,ph=np.meshgrid(np.linspace(0,1.9,k),np.linspace(0,2*np.pi,k,endpoint=False),indexing='ij'); g=Ro.from_euler('yxz',h.po[:3]).inv().apply(nrm(A(0,0,1) if hasattr(h,'iris') else A(-.02*np.sign(c[0]),-.01,1))); x=nrm(np.cross([0,1,0],g)); y=np.cross(g,x); ri=float(np.arcsin(np.clip(h.iris.mean()*h.K/(r*h.s),.2,.9))) if hasattr(h,'iris') else .50; q=th/ri; rr=r*(1+.030*np.clip(1-q*q,0,1)); D=x*(np.sin(th)*np.cos(ph))[...,None]+y*(np.sin(th)*np.sin(ph))[...,None]+g*np.cos(th)[...,None]; P=c+D*rr[...,None]
            f=sum(a*np.sin(ph*n+o+1.6*np.sin(ph*5+o)+3*np.sin(q*4+o)) for n,a,o in((34,.5,1),(61,.4,3),(97,.3,5))); I=hexc(iris)*(1+.40*f)[...,None]; I=lerp(I,hexc(inn),(.6*np.exp(-((q-.52)/.13)**2))[...,None]); I=lerp(I,hexc(rim),sst(.70,1.,q)[...,None]); I=lerp(hexc('#040302'),I,sst(.36,.42,q)[...,None]); W=lerp(hexc(white),hexc('#8a5644'),sst(1.4,2.7,q)[...,None]*.6); C=lerp(I,W,sst(.95,1.06,q)[...,None]); C=C*(1-getattr(h,'lidsh',.75)*sst(.06,.36,(P[...,1]-c[1])/r))[...,None]
            if hasattr(h,'iris'):
                ex,ey,_=h.pix(P.reshape(-1,3)); sx=ex*h.k+h.crop0[0]; sy=ey*h.k+h.crop0[1]; a_=h.augm(sx,sy).reshape(C.shape[:2])[...,None]*(q<3.2)[...,None]; C=lerp(C*.55,h.augc(sx,sy).reshape(C.shape),a_)
            p=Part(h.cm(P).reshape(-1,3),grid_f(k,k,False,True),C.reshape(-1,3),.30 if hasattr(h,'iris') else .09,bone='head',name='eye'); p.f=p.f if (p.normals()*(p.v-h.cm(c))).sum()>0 else p.f[:,::-1]; p.mat='eye'; out.append(p)
        return out
    def lashes(h,col='#0d0906',width=.028):
        cw=os.getcwd(); os.chdir(GES); sys.path.append(GES)
        try:
            import eyes as E; V,F=E.lashes(h.n,None,scale=.8,width=width,per=.9)
        finally: os.chdir(cw)
        p=Part(h.cm(np.stack([V[:,0],V[:,2],-V[:,1]],1)),F,hexc(col),.55,bone='head',name='lash'); p.mat='hair'; return p
    def hairs(h,sk,mask,n,ln,wd,dirf,col,seed,curl=.5,up=.5,seg=9,sides=5,name='hair',z0=0.,bone='head'):
        """short single tufts growing out of the skin. mask per skin point 0..1; dirf(P,N)->growth direction; ln,wd cm"""
        rg=np.random.default_rng(seed); nn=sk.normals(); tr=sk.f[:,[0,1,2]]; a=np.linalg.norm(np.cross(sk.v[tr[:,1]]-sk.v[tr[:,0]],sk.v[tr[:,2]]-sk.v[tr[:,0]]),axis=1); w=a*mask[tr].mean(1); ok=np.flatnonzero(w>0); pr=w[ok]/w[ok].sum(); i=rg.choice(ok,int(n),p=pr); b=rg.dirichlet((1,1,1),len(i)); P=(sk.v[tr[i]]*b[...,None]).sum(1); N=nrm((nn[tr[i]]*b[...,None]).sum(1)); mm=(mask[tr[i]]*b).sum(1); D=dirf(P,N); D=nrm(D-N*(D*N).sum(1,keepdims=True)); S=np.cross(N,D)
        L=ln*c_*rg.uniform(.6,1.15,len(i))*(.45+.55*mm); ph=rg.uniform(0,6.28,len(i)); cr=curl*rg.uniform(.5,1.4,len(i)); t=np.linspace(0,1,seg); D=nrm(D+S*rg.normal(0,.35,len(i))[:,None]); U=up*rg.uniform(.6,1.3,len(i)); base=(z0*c_*mm)[:,None]*N
        path=(P+base)[:,None]+D[:,None]*(L[:,None]*(t-.12*np.sin(t*np.pi)))[...,None]+N[:,None]*(L[:,None]*U[:,None]*np.sin(t*2.2)*.75)[...,None]+S[:,None]*(L[:,None]*cr[:,None]*.32*np.sin(t*6.5+ph[:,None]))[...,None]+N[:,None]*(L[:,None]*cr[:,None]*.22*np.cos(t*6.5+ph[:,None]))[...,None]
        T=nrm(np.gradient(path,axis=1)); B=nrm(np.cross(T,N[:,None])); M=np.cross(B,T); r=wd*c_*.5*rg.uniform(.7,1.25,len(i))[:,None]*np.clip(1.05-t**2.2,.10,1); an=np.linspace(0,2*np.pi,sides,endpoint=False); V=path[:,:,None]+(B[:,:,None]*np.cos(an)[:,None]+M[:,:,None]*np.sin(an)[:,None])*r[...,None,None]; m=len(i); id_=np.arange(m*seg*sides).reshape(m,seg,sides); a_,b_=id_[:,:-1],id_[:,1:]; f=np.stack([a_,np.roll(a_,-1,2),np.roll(b_,-1,2),b_],-1).reshape(-1,4)
        C=col(P,rg); C=(C[:,None,None]*np.linspace(.65,1.25,seg)[None,:,None,None]*np.ones((1,1,sides,1))).reshape(-1,3); p=Part(V.reshape(-1,3),f,C,.52,0.,bone=bone,name=name); q=p.normals(); ctr=np.repeat(path[:,:,None],sides,2).reshape(-1,3); p.f=p.f if ((p.v-ctr)*q).sum()>0 else p.f[:,::-1]; p.mat='hair'; p.wfun=neckw; return p
c_=.01
def bake_merge(h,out,p,B):
    """game export: skin and short hairs become one part, so that they are baked together; the light mesh is the skin, lifted a little under the hair"""
    if not GAME: return out
    if LOW: p.v=p.v+p.normals()*(.0016*sst(.35,.9,B))[:,None]; return [p]
    o=0; V=[];F=[]
    for x in out: g=x.f if x.f.shape[1]==4 else np.c_[x.f,x.f[:,2:3]]; F.append(g+o); V.append(x.v); o+=len(x.v)
    cat=lambda k:np.concatenate([getattr(x,k) for x in out]); m=Part(np.concatenate(V),np.concatenate(F),cat('col'),cat('rough'),0.,bone='head',name='skin'); m.mat='skin'; m.wfun=neckw; return [m]
