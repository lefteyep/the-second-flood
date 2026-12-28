"""Shared game step for the Bronzehorn people: solid parts are reduced and baked (egame.py), fur and hair become slim solid locks with an own strand strip in the same texture.
python spiel.py FIGUR backen|glb ... ; FIGUR = module with M (sculpt module), rig(), special(p), keep(p), Moves, NAME"""
import sys,os,io,json,struct,pickle,importlib,numpy as np
from PIL import Image
from ek import *
import bk
GRAU=[(),None]      # names of locks that take the fourth strand colour, and that colour
STR=dict(filz=(0,2),fur=(2,7),hair=(9,5),red=(14,2),brown=(16,3)); NS_=19
def solid(P): return [p for p in P if not hasattr(p,'lk')]
def single(p):
    """cloth as one surface (seen from both sides): no inner layer that could shine through"""
    if not hasattr(p,'sh'): return p
    n=p.sh[0]*p.sh[1]; m=(p.sh[0]-1)*(p.sh[1]-1); N=len(p.v); q=p.copy(); 
    for k,a in list(vars(q).items()):
        if isinstance(a,np.ndarray) and len(a)==N: setattr(q,k,a[:n])
    q.f=p.f[:m].copy(); return q
def grob(p,sm=5.):
    """calm base for the game mesh: the stitches and scratches go into the texture, not into the triangles"""
    from scipy.ndimage import gaussian_filter; from scipy.sparse import coo_matrix
    if hasattr(p,'sh') and len(p.v)==p.sh[0]*p.sh[1] and min(p.sh)>9:
        a,b=p.sh; G_=p.v.reshape(a,b,3); du=np.linalg.norm(np.diff(G_,axis=0),axis=-1).mean()/bk.K; dv=np.linalg.norm(np.diff(G_,axis=1),axis=-1).mean()/bk.K; q=np.stack([gaussian_filter(G_[...,i],(sm/du,sm/dv),mode='nearest') for i in range(3)],-1); w=np.minimum(np.minimum(np.arange(a),np.arange(a)[::-1])[:,None]*du,np.minimum(np.arange(b),np.arange(b)[::-1])[None]*dv)/(sm*1.6); w=np.clip(w,0,1)[...,None]; q=q*w+G_*(1-w); iu=np.unique(np.round(np.linspace(0,a-1,max(6,int(a*du/4.5)))).astype(int)); iv=np.unique(np.round(np.linspace(0,b-1,max(4,int(b*dv/4.5)))).astype(int)); id_=(iu[:,None]*b+iv).ravel(); o=p.copy(); N=len(p.v)
        for k,x in list(vars(o).items()):
            if isinstance(x,np.ndarray) and len(x)==N: setattr(o,k,x[id_])
        o.v=q.reshape(-1,3)[id_]; f=grid_f(len(iu),len(iv)); n0=np.cross(p.v[p.f[:,1]]-p.v[p.f[:,0]],p.v[p.f[:,2]]-p.v[p.f[:,0]]).sum(0); m0=G_[a//2,b//2]; n1=lambda v,f:np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); r0=grid_f(a,b); s=np.sign((n1(p.v,r0)*n1(p.v,p.f)).sum()); o.f=f if s>0 else f[:,::-1]; return o
    if p.name in GLATT and len(p.v)>3000:
        n=len(p.v); f=p.f; e=np.concatenate([f[:,[i,(i+1)%f.shape[1]]] for i in range(f.shape[1])]); A_=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A_.data[:]=1; d=np.maximum(np.asarray(A_.sum(1)).ravel(),1); o=p.copy(); v=p.v.copy()
        for k in range(GLATT[p.name]): v=v+.6*((A_@v)/d[:,None]-v); v=v-.62*((A_@v)/d[:,None]-v)
        o.v=v; return o
    return p.copy()
WELLE=.12; BREIT=.72
GLATT=dict(maske=6,tunic=12,aermel=12,hose=12,stiefel=10,collar=6,kappe=8,sohle=4,schiene=8,haarkern=6,kopf=3,hand=2,klinge=2,ochse=2)
FELLTON=[1.]      # brightness of the fur strands (linear)
STRAEHNE=[]      # locks that take the straight strand picture instead of curled wool
def kinds(p):
    if p.name in STRAEHNE: return np.ones(p.lk[0],int)
    n,m,s=p.lk; c=p.col.reshape(n,m*s,3).mean(1); t=p.team.reshape(n,m*s).mean(1)>.5; l=c.mean(1); r=c[:,0]/np.maximum(c[:,2],1e-4); q=c/np.maximum(l,1e-6)[:,None]; k=np.where(l>.13,0,np.where((l>.035)&(r>2.),3,1)); return np.where(t,2,np.where(l>=0,3,0) if p.name in GRAU[0] else k)
def strips(size,h):
    """strand pictures: colour+team, occlusion/roughness/metal, normal (glTF, green up)"""
    rg=np.random.default_rng(5); W=size; H=h*2; w=W/NS_; C=np.zeros((H,W,4)); N=np.zeros((H,W,3)); O=np.zeros((H,W,3)); y=np.linspace(0,1,H)[:,None]; srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055)
    base=dict(filz=bk.FUR*[1.0,.95,.84],fur=bk.FUR*(WTON if WOLLE else np.array([1.0,.96,.86])*FELLTON[0]),hair=bk.HAIR*1.0,red=np.array([.27]*3),brown=bk.hexc('#6a4024') if GRAU[1] is None else np.array(GRAU[1]))
    for k,(a,n) in STR.items():
        for i in range(n):
            x0,x1=int((a+i)*w),int((a+i+1)*w); u=np.linspace(-1,1,x1-x0)[None]; hgt=np.zeros((H,x1-x0)); cen=u*(1.0-.15*y)
            soft=k in('fur','filz'); fz=k=='filz'
            for j in range(26):      # single hairs that run together at the tip
                c0=rg.uniform(-1,1); wob=(.30*np.sin(y*rg.uniform(9,12)+i*1.7+rg.normal(0,.5)) if soft else .10*np.sin(y*rg.uniform(2,6)+rg.uniform(0,6))); d=np.abs(cen-c0-wob)/(rg.uniform(.10,.24) if soft else rg.uniform(.05,.13)); hgt=np.maximum(hgt,np.clip(1-d*d,0,1)**.5*rg.uniform(.45,1.)*(y>rg.uniform(-.4,.25)))
            if soft:      # wool: a ribbon shows five or six thin curled strands with dark gaps between them, so it never reads as one leaf
                hgt=np.zeros((H,x1-x0)); hell=np.zeros_like(hgt)+.16; ph0=rg.uniform(0,6.3); nz=(10 if fz else 6)+i%2
                for j in rg.permutation(nz+3):
                    c0=((j+.5)/nz*2-1)*.86 if j<nz else rg.uniform(-.8,.8); ph1=ph0+rg.normal(0,.55); fr=2*np.pi*rg.uniform(1.25,1.75); amp=rg.uniform(.10,.19)*np.clip(y*2.5,.25,1); d=(u-c0-amp*np.sin(y*fr+ph1)-.05*np.sin(y*fr*2.3+ph1*2))/(rg.uniform(.15,.21)*(.62 if fz else 1-.35*y)); r_=np.clip(1-d*d,0,1)**.5; lay=r_*(.72+.28*rg.uniform())+(.0 if j<nz else .10)*(r_>0)
                    fine=1+.13*np.sin(d*7+3*np.sin(y*5+j))+.10*np.sin(d*13+j*2+4*y); g_=(.30+.62*r_)*fine*(rg.uniform(.86,1.14)); m_=lay>hgt; hgt=np.where(m_,lay,hgt); hell=np.where(m_,g_,hell)
            tone=np.exp((((i+.5)/n)-.5)*(.60 if soft else .75)) if n>3 else rg.uniform(.88,1.10); f=((.56*hell/.80 if fz else (.62+.62*np.clip(y*1.15,0,1)**.8)*(hell/.80)) if soft else (SPITZE[k][0]+SPITZE[k][1]*np.clip(y*1.08,0,1)**SPITZE[k][2] if k in SPITZE else .60+.52*np.clip(y*1.15,0,1)**.8)*(.55+.62*hgt))*tone; hue=1+rg.normal(0,.035,3); c=base[k]*hue*f[...,None]; C[:,x0:x1,:3]=srgb(np.clip(c,0,1)); C[:,x0:x1,3]=1. if k=='red' else 0
            gx=np.gradient(hgt,axis=1)*(1.7 if soft else 3.2); gy=np.gradient(hgt,axis=0)*1.5; q=nrm(np.stack([-gx,gy,np.ones_like(gx)],-1)); N[:,x0:x1]=q*.5+.5; O[:,x0:x1]=np.stack([(.80 if fz else np.clip(.50+.55*y+.0*u,0,1))*(.75+.25*hgt),(.82 if k in('filz','fur','red') else SPITZE[k][3]-SPITZE[k][4]*np.clip(y,0,1) if k in SPITZE else .66)-.12*hgt,0*hgt],-1)
    f=lambda a:np.asarray([np.asarray(Image.fromarray((np.clip(a[...,i],0,1)*255).astype(np.uint8)).resize((size,h),Image.BOX)) for i in range(a.shape[-1])]).transpose(1,2,0); return f(C),f(O),f(N)
SPITZE={}      # strand strip: brightness at the root, gain to the tip, curve, roughness at the root, less towards the tip (sheen on the tips)
WEICH=[0.]      # radius in metres: strands take their normals from the smoothed surface under them, so fur and beard shade as one soft volume; 0 = one normal per lock
def feld(p,c,sn):
    if not WEICH[0]: return np.broadcast_to(sn[:,None],c.shape)
    from scipy.spatial import cKDTree
    n,m,s=p.lk; q=p.v.reshape(n,m*s,3); A_=np.concatenate([q[:,0],q[:,m*s//2]]); u=nrm(p.sn.reshape(n,m*s,3)[:,0] if hasattr(p,'sn') else p.up); u=np.concatenate([u,u]); r=WEICH[0]
    k=np.random.default_rng(4).permutation(len(A_))[:12000]; A_,u=A_[k],u[k]; d,i=cKDTree(A_).query(c.reshape(-1,3),k=min(48,len(A_))); w=np.exp(-(d/r)**2*2)+1e-6; f=nrm((u[i]*w[...,None]).sum(1)).reshape(c.shape); e=nrm(sn)[:,None]; return nrm(f*.88+e*.12)
def lowlocks(P,rig,special,share,wide,rows0,seed=1,want=None,more={},band=False):
    """slim solid locks: 3 points per row (full model) or soft curled ribbons with 2 points per row (battle), body normals, whole lock on the joints of its root"""
    import egame; rg=np.random.default_rng(seed); out=dict(P=[],N=[],U=[],W=[],F=[]); o=0; tot=0
    for p,lage in [(p,q) for p in P if hasattr(p,'lk') for q in((1,2) if band and share>UNTER[3] and p.name.startswith(('fur','trim')) and not WOLLE else (3,) if band and share>UNTER[3] and p.name.startswith(('fur','trim')) else (0,))]:
        n,m,s=p.lk; rows=more.get(p.name,rows0); sh=np.clip(share*SHARE.get(p.name,1.),0,1); wd=wide*WIDE.get(p.name,1.); ix=np.nonzero(rg.uniform(0,1,n)<sh)[0]; 
        if lage==1:      # undercoat: broad flat ribbons, evenly spread, so no skin shows between the curls
            rows=3; wd*=UNTER[1]; q0=p.v.reshape(n,m*s,3)[:,0]; want_=max(8,sh*UNTER[0]*n); lo_,hi_=.002,.30
            for _ in range(18):
                ce_=(lo_*hi_)**.5; _,ix=np.unique(np.floor(np.c_[q0,.6*ce_*p.up*0]/ce_).astype(int)[:,:3],axis=0,return_index=True); lo_,hi_=(ce_,hi_) if len(ix)>want_ else (lo_,ce_)
        elif lage==2: rows=OBER[2]; wd*=OBER[1]; ix=np.nonzero(rg.uniform(0,1,n)<sh*OBER[0])[0]
        elif lage==3: rows=OBER3[2]; wd*=OBER3[1]; ix=np.nonzero(rg.uniform(0,1,n)<sh*OBER3[0])[0]
        if len(ix)==0: continue
        V_=p.v.reshape(n,m,s,3)[ix]; r=np.round(np.linspace(0,m-1,rows)).astype(int); R=V_[:,r]; cf=V_.mean(2); cs=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d(cf,max(.35,m/rows*.55),axis=1,mode='nearest'); cs=cs+(cf[:,:1]-cs[:,:1])*np.linspace(1,0,m)[None,:,None]; R=R+(cs-cf)[:,r][:,:,None]; c=R.mean(2); fell=(p.name.startswith(('fur','trim')));  c=c+(p.up[ix][:,None]*np.array([.006]*rows)[None,:,None] if p.name=='haarL' else 0); a=(R[:,:,0]-c)*wd; b=(R[:,:,s//2]-c)*wd; up=p.up[ix]
        if fell:      # wool: one soft wave per lock, neighbours share its phase, blunt round tips
            t_=np.linspace(0,1,rows)[None,:]; Ln=np.linalg.norm(np.diff(c,axis=1),axis=-1).sum(1); X_=c[:,0]; WL=WELLE*(.25 if lage==1 else 1.05 if lage==2 else 1.25 if lage==3 else 1); FQ_=1.55 if lage==2 else 1.0 if lage==3 else .95; ph=2.2*np.sin(X_@np.array([31.,17,23]))+2.2*np.sin(X_@np.array([-13.,29,19])+1.3)+rg.normal(0,.55,len(ix)); sd_=nrm(a[:,0]-b[:,0]); up_=nrm(up); w_=np.sin(2*np.pi*(FQ_*t_)+ph[:,None])-np.sin(ph)[:,None]; w2=np.cos(2*np.pi*(FQ_*t_)+ph[:,None])-np.cos(ph)[:,None]; en=(np.clip(t_*2.2,0,1)*Ln[:,None]*(WL*(.75 if band else 1)))[...,None]
            from scipy.spatial import cKDTree       # tufts: about fourteen locks follow one of them and run together at the tip
            ce=rg.choice(len(ix),max(1,len(ix)//(9 if band else 14)),replace=False); dd,near=cKDTree(X_[ce]).query(X_); m_=ce[near]; d0=X_-X_[m_]; same=((up_*up_[m_]).sum(1)>.6)&(dd<np.median(dd)*3+1e-6); cc=c[ce]-c[ce][:,:1]; nb=cKDTree(np.c_[X_[ce],up_[ce]*.03]).query(np.c_[X_[ce],up_[ce]*.03],k=min(9,len(ce)))[1].reshape(len(ce),-1); cc=.35*cc+.65*cc[nb].mean(1); cc=cc*(np.linalg.norm(c[ce][:,-1]-c[ce][:,0],axis=1)/np.maximum(np.linalg.norm(cc[:,-1],axis=1),1e-6))[:,None,None]; fo=cc[near]; fo=fo*rg.uniform(.82,1.08,len(ix))[:,None,None]; cl=X_[m_][:,None]+fo+d0[:,None]*(1-.78*t_**.9)[...,None]+rg.normal(0,.0016,(len(ix),1,3))*t_[...,None]; same=same&(lage!=1); c=np.where(same[:,None,None],cl,c); k_=np.where(same,m_,np.arange(len(ix))); sd_=nrm(np.cross(up_,c[:,-1]-c[:,0]))[k_]; w_=w_[k_]; w2=w2[k_]; c=c+sd_[:,None]*w_[...,None]*en+up_[:,None]*(np.abs(w2)*.45)[...,None]*en
            if lage==3: gl=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter1d(c,.75,axis=1,mode='nearest'); c=gl+(c[:,:1]-gl[:,:1])*np.linspace(1,0,rows)[None,:,None]      # one more smoothing after placing takes the straw look away
            dq=nrm(np.gradient(c,axis=1)); h0=np.linalg.norm(a[:,:2],axis=-1).max(1); pr=np.interp(t_[0],[0,.12,.55,.85,1],[.9,1.,1.,.8,.3] if lage==1 else [.75,1.,.90,.50,.06]); sq=nrm(np.cross(dq,up_[:,None])); sg0=np.sign((sq*a).sum(-1,keepdims=True)); a=sq*sg0*(h0[:,None]*pr[None])[...,None]*BREIT; b=-a
        sn=(p.sn.reshape(n,m*s,3)[ix,0] if hasattr(p,'sn') else up); hw=np.linalg.norm(a,axis=-1)
        X=nrm(a); top=c+sn[:,None]*hw[...,None]*.28; B=np.stack([c+a,top,c+b],2); B[:,-1]=c[:,-1][:,None]; g_=2 if band else 3; B=B[:,:,[0,2]] if band else B
        NK=.42 if lage==2 else .12; sm_=feld(p,c,nrm(sn)); ns=nrm(np.stack([sm_+NK*X,sm_,sm_-NK*X],2)); ns=ns[:,:,[0,2]] if band else ns; k=kinds(p)[ix]; st=np.array([STR[q][0] for q in STR]); nn=np.array([STR[q][1] for q in STR]); st=np.array([STR[q][0] for q in('fur','hair','red','brown')])[k]; nn=np.array([STR[q][1] for q in('fur','hair','red','brown')])[k]; tz=(.30*np.sin(c[:,0]@np.array([61.,33,47]))*np.sin(c[:,0]@np.array([-29.,57,38])+.7) if lage==3 else 0); ti=np.clip((np.log(np.maximum(p.ton[ix],.05))/1.1+.5+tz+rg.normal(0,.05,len(ix))),0,.999) if hasattr(p,'ton') else np.clip(rg.uniform(.25,.75,len(ix))+tz,0,.999) if lage==3 else rg.uniform(0,1,len(ix)); var=st+(ti*nn).astype(int); var=np.where((k==0)&(lage==1),STR['filz'][0]+rg.integers(0,STR['filz'][1],len(ix)),var)
        u=(var[:,None,None]+np.array([.04,.96] if band else [.04,.5,.96])[None,None])/NS_; u=np.broadcast_to(u,(len(ix),rows,g_)); v=np.broadcast_to(np.linspace(.015,.985,rows)[None,:,None],u.shape)
        f=[]
        for i in range(rows-1):
            for j in range(g_-1):
                q=np.array([i*g_+j,i*g_+j+1,(i+1)*g_+j+1,(i+1)*g_+j]); f.append([q[0],q[1],q[2]]); 
                if i<rows-2: f.append([q[0],q[2],q[3]])
        f=np.array(f); fn=np.cross(B.reshape(len(ix),-1,3)[:,f[:,1]]-B.reshape(len(ix),-1,3)[:,f[:,0]],B.reshape(len(ix),-1,3)[:,f[:,2]]-B.reshape(len(ix),-1,3)[:,f[:,0]]); sg=(fn*sn[:,None]).sum((1,2))<0; Fq=np.where(sg[:,None,None],f[None][...,::-1],f[None]); Fq=Fq+(np.arange(len(ix))*rows*g_)[:,None,None]+o
        long_=p.name in('haarL','haarW')+(('bart',) if STRAEHNE else ()) or lage==3; root=p.copy(c.reshape(-1,3) if long_ else c[:,0]); W=egame.weights(root,rig,special); W=np.repeat(W,g_ if long_ else rows*g_,0)   # long hair bends with the collar it lies on
        for key,val in(('P',B.reshape(-1,3)),('N',ns.reshape(-1,3)),('U',np.stack([u,v],-1).reshape(-1,2)),('W',W),('F',Fq.reshape(-1,3))): out[key].append(val)
        o+=len(ix)*rows*g_; tot+=len(f)*len(ix)
    return {k:np.concatenate(v) for k,v in out.items()},tot
OBER3=[float(os.environ.get('OB','.72')),.56,7]      # slender curls over the painted coat: share, width, rows
SHARE={}; WIDE={}; WOLLE=float(os.environ.get('WOLLE','.5')); WTON=np.array([1.12,1.08,1.])
UNTER=[.34,2.1,0,.02]; OBER=[.75,.66,10]      # undercoat and curls of the battle file: share, width, rows (first: least share for two layers)
def top3(W): j=np.argsort(-W,1)[:,:3]; w=np.take_along_axis(W,j,1); return j,w/np.maximum(w.sum(1,keepdims=True),1e-9)
def bronze(c,o,size,nm=None):
    """browner, worn bronze: less yellow, dark patina in soft patches, rougher there"""
    from scipy.ndimage import gaussian_filter as gf, zoom
    m=np.clip(o[:size,:,2]/255.*1.3-.15,0,1); rg=np.random.default_rng(5); r=lambda s: (lambda a:(a-a.mean())/a.std())(gf(rg.normal(size=(size//2,size//2)).astype(np.float32),s,mode='wrap')).repeat(2,0).repeat(2,1); p=np.clip(.30+.17*r(9)+.10*r(2.5),0,1)*m; a=c[:size,:,:3].astype(np.float32); y=(a@np.array([.3,.59,.11],np.float32))[...,None]; y=34+.86*y; b=y*np.array([1.20,.955,.68],np.float32)*(1-.38*p[...,None])
    if nm is not None:     # worn bright edges, dark patina in the hollows, read from the relief
        q=nm[:size,:,:2].astype(np.float32)/127.5-1; cv=lambda s:np.gradient(gf(q[...,0],s),axis=1)-np.gradient(gf(q[...,1],s),axis=0); w=np.clip(cv(.8)*3.2,-1,1)*.55+np.clip(cv(2.2)*7,-1,1)*.45; hi=np.clip(w,0,1)*m; lo=np.clip(-w,0,1)*m; b=b*1.16*(1+.70*hi-.40*lo)[...,None]*np.stack([1+0*hi,1-.02*lo,1-.10*hi],-1)
    else: hi=lo=0*p
    k=(.8*m)[...,None]
    c=c.copy(); o=o.copy(); c[:size,:,:3]=np.clip(a*(1-k)+b*k,0,255); o[:size,:,1]=np.clip(o[:size,:,1]+(18+50*p-42*hi+40*lo)*m,0,255); return c,o
def aussen(P,N,tri):
    """pieces whose faces look inwards are turned (the game draws one-sided figures without them, two-sided ones with the wrong light)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel()[tri]; c=connected_components(coo_matrix((np.ones(2*len(tri)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(P),)*2),directed=False)[1][q[:,0]]
    a=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); ar=np.bincount(c,np.linalg.norm(a,axis=1)/2); m=np.stack([np.bincount(c,P[tri].mean(1)[:,i]) for i in range(3)],1)/np.maximum(np.bincount(c),1)[:,None]; vol=np.bincount(c,((P[tri[:,0]]-m[c])*a).sum(1)/6); f=(vol<-.02*ar**1.5)[c]
    if f.any(): tri=np.where(f[:,None],tri[:,::-1],tri); N=N.copy(); N[np.unique(tri[f])]*=-1; print('  turned outwards:',int(f.sum()),'triangles, area %.2f'%ar[vol<-.02*ar**1.5].sum())
    return N,tri
def aermel(P,tri,j,w,names,Pall):
    """the end of a sleeve that pokes out through the fur collar is cut away where curls grow (P in model metres)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    X=[p for p in Pall if hasattr(p,'lk') and p.name.startswith('fur')]
    if not X: return tri
    R_=np.concatenate([p.v.reshape(p.lk[0],-1,3)[:,0] for p in X]); Up=np.concatenate([p.up for p in X]); T=cKDTree(R_); m=P[tri].mean(1); d,i=T.query(m,k=4); q=np.unique(np.round(P,5),axis=0,return_inverse=True)[1].ravel()[tri]; c=connected_components(coo_matrix((np.ones(2*len(tri)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(P),)*2),directed=False)[1][q[:,0]]
    a=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); ar=np.linalg.norm(a,axis=1)+1e-12; near=d[:,0]<.03; coat=np.bincount(c,ar*(near&((a/ar[:,None]*Up[i[:,0]]).sum(1)>.6)))/np.maximum(np.bincount(c,ar),1e-9)
    dom=np.take_along_axis(j,w.argmax(1)[:,None],1)[:,0]; arm=np.isin(dom,[k for k,n in enumerate(names) if n in('armL','armR')])[tri].sum(1)>=2; weg=arm&(coat[c]<.4)&(d[:,3]<.017)&(((m-R_[i[:,0]])*Up[i[:,0]]).sum(1)>-.012); C_=m[coat[c]>=.4]; weg&=cKDTree(C_).query(m,k=8)[0][:,-1]<.045 if len(C_)>8 else False      # only where the coat itself lies behind
    print('  sleeve in the collar cut:',int(weg.sum()),'triangles'); return tri[~weg]
def stutzen(v,n,f,u,rand=.011,flaeche=.035):
    """the plain sheets under long hair end where the strands over them end, instead of standing out below as a smooth shield"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    q=np.unique(np.round(v,5),axis=0,return_inverse=True)[1].ravel()[f]; c=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(v),)*2),directed=False)[1][q[:,0]]
    ar=.5*np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); blatt=np.bincount(c,ar)[c]>flaeche; S=v[f[~blatt]]; rg=np.random.default_rng(3); k=rg.choice(len(S),60000,p=ar[~blatt]/ar[~blatt].sum()); w=rg.dirichlet((1,1,1),60000); T=cKDTree((S[k]*w[...,None]).sum(1)); B=f[blatt]
    for _ in range(2 if len(B)>2000 else 1):      # finer near the hem only
        m=v[B].mean(1); d=T.query(m)[0]; tief=m[:,2]<np.quantile(m[:,2],.6); X=B[tief]; a,b_,e=X.T; o=len(v); M=np.concatenate([(a,b_),(b_,e),(e,a)],1)
        v=np.r_[v,v[M].mean(0)]; n=np.r_[n,nrm(n[M].mean(0))]; u=np.r_[u,u[M].mean(0)]; r=np.arange(len(X)); x,y,z=o+r,o+len(X)+r,o+2*len(X)+r; B=np.r_[B[~tief],np.c_[a,x,z],np.c_[x,b_,y],np.c_[z,y,e],np.c_[x,y,z]]
    m=v[B].mean(1); near=(T.query(m,k=12)[0][:,-1]<rand)|(m[:,2]>1.72); f=np.r_[f[~blatt],B[near]]; i,g=np.unique(f,return_inverse=True); print('  sheet under the hair:',int(blatt.sum()),'->',int(near.sum()),'triangles'); return v[i],n[i],g.reshape(-1,3),u[i]
def haarteil(g,Pall,lv):
    """hair, beard and brows built as closed combed meshes with their own picture (right half of the strand strip)"""
    import egame; d=np.load(f'{g.HAAR}/haar_{lv}.npz'); T=[p for p in Pall if p.name=='haarL'][0]; nb=len(g.R.names); ix=list(g.R.names).index; out=dict(P=[],N=[],U=[],W=[],F=[]); o=0
    for t in('kopfhaar','langhaar','bart'):
        v,n,f,u=[d[f'{t}_{q}'] for q in('v','n','f','uv')]; v=v.astype(float)
        if t=='langhaar': v,n,f,u=stutzen(v,n,f,u)
        if t=='langhaar' and hasattr(g,'lage'): v=g.lage(v,Pall)
        W=np.zeros((len(v),nb))
        if t=='langhaar': W=egame.weights(T.copy(v),g.R,g.special)
        elif t=='kopfhaar': W[:,ix('head')]=1
        else: W[np.arange(len(v)),np.where(v[:,2]>1.89,ix('head'),ix('jaw'))]=1
        for k,a in(('P',v),('N',n),('U',np.stack([.5+.5*u[:,0],1-u[:,1]],-1)),('W',W),('F',f+o)): out[k].append(a)
        o+=len(v)
    return {k:np.concatenate(v) for k,v in out.items()}
def write(g,out,size,levels,clips=None,q=88,scale=1.):
    """levels: list of (fig level or None, lock share, width factor, rows)"""
    import fig2glb as f2, kit; OUTD=g.OUTD; name=g.NAME; f2.OUT=OUTD; Pall0=pickle.load(open(f'{OUTD}/locks.pkl','rb')); HAAR=getattr(g,'HAAR',None); Pall=[p for p in Pall0 if not(HAAR and p.name in('haarL','bart','braue'))]; R0=g.R; names=R0.names; nb=len(names); H=np.array([R0.head[b] for b in names]); G2=lambda a:a[...,[1,2,0]]; Hg=G2(H)*scale
    bin_=bytearray(); views=[]; acc=[]; C=f2.C
    def view(raw,t=None):
        while len(bin_)%4: bin_.append(0)
        views.append({'buffer':0,'byteOffset':len(bin_),'byteLength':len(raw),**({'target':t} if t else {})}); bin_.extend(raw); return len(views)-1
    def ac(a,ty,co,t=None,mm=False): acc.append({'bufferView':view(a.tobytes(),t),'componentType':co,'count':len(a),'type':ty,**({'min':np.atleast_1d(a.min(0)).tolist(),'max':np.atleast_1d(a.max(0)).tolist()} if mm else {})}); return len(acc)-1
    meshes=[]; info=[]; SOL=.8
    for n,(lv,sh,wd,rows) in enumerate(levels):
        L,_=f2.read(f'{OUTD}/{name}.fig',lv); P=L['P']@C.T/100*scale; N=L['N']@C.T; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); F=L['F'].reshape(-1,3); p=P[F]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12); sg=np.sign(np.sign((fn*N.reshape(-1,3,3).sum(1)).sum(1)).sum()) or 1; fr=np.repeat(fn*sg,3,0); bad=((fr*N).sum(1)<.15)&(np.abs(fr).sum(1)>0); N=np.where(bad[:,None],fr,N)
        key=np.c_[F.reshape(-1),np.round(L['U']*8192),np.round(N*60)].astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); tri=inv.ravel().reshape(-1,3); vi=F.reshape(-1)[first]; tri=tri if sg>0 else tri[:,::-1]
        w=L['W'][vi]; j=np.where(w>0,L['J'][vi].astype(int),0); U=L['U'][first]*[1,SOL]; P=P[vi]; N=N[first]; N,tri=aussen(P,N,tri); tri=aermel(P[:,[2,0,1]]/scale,tri,j,w,names,Pall) if getattr(g,'AERMEL',False) else tri; ns=len(tri)
        if hasattr(g,'nach'): j,w=g.nach(P[:,[2,0,1]]/scale,names,j,w)      # joints corrected after the bake
        if hasattr(g,'lage'):      # the braid and rings on the back lie in the solid part
            from scipy.spatial import cKDTree
            if n==0: Z_=cKDTree(np.concatenate([p.v for p in g.prep([single(p) for p in solid(g.M.load())]) if p.name.startswith('zopfH') or (p.name.startswith('ringb') and p.v[:,0].mean()<-.15)]))
            ql_=P[:,[2,0,1]]/scale; m_=(Z_.query(ql_)[0]<.012)&(ql_[:,0]<-.11); ql_[m_]=g.lage(ql_[m_],Pall0); P=ql_[:,[1,2,0]]*scale; print('  braid laid down:',int(m_.sum()),'points')
        if n==0: L0_=(P[:,[2,0,1]]/scale,N[:,[2,0,1]],U/[1,SOL],tri.copy())
        k,nt=lowlocks(Pall,R0,g.special,sh,wd,rows,more=getattr(g,'ROWS',lambda n:{})(n if clips is None else -1),band=clips is None or sys.argv[2]=='szene')
        if HAAR: k['U']=k['U']*[.5,1]; q_=haarteil(g,Pall0,'voll' if clips is not None else n); q_['F']=q_['F']+len(k['P']); nt+=len(q_['F']); k={a:np.concatenate([k[a],q_[a]]) for a in k}
        t_=k['F']; q_=k['P'][t_]; fl_=(np.cross(q_[:,1]-q_[:,0],q_[:,2]-q_[:,0])*k['N'][t_].sum(1)).sum(1)<0; k['F']=np.where(fl_[:,None],t_[:,::-1],t_)     # a face that looks away from its own shading normal turns black
        J2,W2=top3(k['W']); P=np.r_[P,G2(k['P'])*scale]; N=np.r_[N,G2(k['N'])]; tri=np.r_[tri,k['F']+len(vi)]; U=np.r_[U,k['U']*[1,1-SOL]+[0,SOL]]; j=np.r_[j,np.where(W2>0,J2,0)]; w=np.r_[w,W2]
        at={'POSITION':ac(P.astype('<f4'),'VEC3',5126,34962,True),'NORMAL':ac(N.astype('<f4'),'VEC3',5126,34962),'TEXCOORD_0':ac(U.astype('<f4'),'VEC2',5126,34962),'JOINTS_0':ac(np.c_[j,0*j[:,:1]].astype(np.uint8),'VEC4',5121,34962),'WEIGHTS_0':ac(np.c_[w,0*w[:,:1]].astype('<f4'),'VEC4',5126,34962)}
        nt_=len(tri); fm=round(float(np.exp(np.interp(np.log(nt_),np.log([15015,29967,51995,94958,167594]),np.log([15.,8.,5.3,2.,.9])))),1); meshes.append({'name':f'LOD{n}','extras':{'fehlerMm':fm if clips is None else 0.5,'dreiecke':nt_},'primitives':[{'attributes':at,'indices':ac(tri.astype('<u4').ravel(),'SCALAR',5125,34963),'material':0}]}); info.append((len(tri),'solid',ns,'locks',nt,'points',len(P)))
    Image.MAX_IMAGE_PIXELS=None; rs=lambda x:np.asarray(x.resize((size,size),Image.BOX)); T={k:np.dstack([rs(x) for x in Image.open(f'{OUTD}/T_{name}_{k}.png').convert('RGBA').split()]) for k in 'CON'}; sc,so,sn=strips(size,size//4)
    if HAAR:
        h2=lambda a:np.dstack([np.asarray(Image.fromarray(a[...,i]).resize((size//2,size//4),Image.LANCZOS)) for i in range(a.shape[-1])]); f_=lambda k:np.asarray(Image.open(f'{HAAR}/T_ChiefHaar_{k}.png').convert('RGB')); hc=(h2(f_('C'))*getattr(g,'HAARTON',1.)).astype(np.uint8); sc=np.concatenate([h2(sc),np.dstack([hc,0*hc[...,:1]])],1); so=np.concatenate([h2(so),h2(f_('O'))],1); sn=np.concatenate([h2(sn),h2(f_('N'))],1)
    c=np.r_[T['C'],sc]; o=np.r_[T['O'][...,:3],so]; nn=T['N'][...,:3].copy(); nn[...,1]=255-nn[...,1]; nn=np.r_[nn,sn]; images=[]
    c,o=bronze(c,o,size,nn)
    if WOLLE:
        import wolle; S_=pickle.load(open(f'{OUTD}/fellgrund.pkl','rb')); P_,N_,U_,t_=L0_; fl=[p for p in Pall if p.name.startswith(('fur','trim'))]; k_,_=lowlocks(fl,R0,g.special,WOLLE,1.,12,seed=9); ce_=k_['P'].reshape(-1,12,3,3)[:,:,1]
        vi_=(k_['U'].reshape(-1,12,3,2)[:,0,1,0]*NS_).astype(int); cl_=np.where((vi_<STR['hair'][0])[:,None],bk.FUR*WTON,np.where((vi_<STR['red'][0])[:,None],bk.HAIR*1.5,bk.hexc('#6a4024')))
        c,o,nn=wolle.male(P_[t_],N_[t_],U_[t_],S_['fur'],S_['rest'],ce_,c,o,nn,cl_,size)
    if hasattr(g,'grade'): c,o,nn=g.grade(c,o,nn,size)
    glow=T['O'][...,3]
    if WOLLE and S_.get('amber'): c,o,glow=wolle.bernstein(P_[t_],N_[t_],U_[t_],S_['amber'],S_['ohne'],c,o,glow,size)
    em=np.zeros((size+size//4,size,3),np.uint8); em[:size]=(c[:size,:,:3]*(glow[...,None]/255.)).astype(np.uint8)
    def img(a,nm,ql): b=io.BytesIO(); Image.fromarray(a).save(b,'WEBP',quality=ql,method=4,exact=True); images.append({'name':nm,'mimeType':'image/webp','bufferView':view(b.getvalue())})
    img(c,'base',q); img(nn,'normal',q); img(o,'orm',q-4); img(c[...,3],'team',80); img(np.asarray(Image.fromarray(em).resize((size//2,(size+size//4)//2),Image.BOX)),'glow',80)
    if '--png' in sys.argv: [Image.fromarray(a).save(f'{OUTD}/fertig_{k}.png') for k,a in(('C',c),('O',o),('N',nn))]
    tex=[{'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}} for i in range(5)]; mat={'name':name,'extras':{'baseColorAlpha':'teamMask','teamMask':3},'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2},'emissiveTexture':{'index':4},'emissiveFactor':[1,1,1]}
    I=np.tile(np.eye(4),(nb,1,1)); I[:,:3,3]=-Hg; ibm=ac(I.transpose(0,2,1).reshape(nb,16).astype('<f4'),'MAT4',5126); S=np.diag([1,-1,1.]); M=kit.bake_clips(g.Moves(R0)) if clips!=() else None; an=[]
    if M is not None:
        # model -> glTF is the turn G2
        E=np.eye(3)[[1,2,0]]; Mr=M[...,:3]; Mt=M[...,3]; Rg=E@Mr@E.T; W_=(np.einsum('fbij,bj->fbi',Mr,H)+Mt)@E.T*scale; Q=f2.quat(Rg)
        if g.MIRR: raise SystemExit
        for f in range(1,len(Q)): Q[f][(Q[f]*Q[f-1]).sum(-1)<0]*=-1
        for cl,(s,m) in kit.CLIPS.items():
            if clips and cl not in clips: continue
            t=ac((np.arange(m)/30).astype('<f4'),'SCALAR',5126,mm=True); sm=[];cc=[]
            for b in range(nb):
                for path,a,ty in(('translation',W_[s:s+m,b],'VEC3'),('rotation',Q[s:s+m,b],'VEC4')): sm.append({'input':t,'output':ac(a.astype('<f4'),ty,5126),'interpolation':'LINEAR'}); cc.append({'sampler':len(sm)-1,'target':{'node':b,'path':path}})
            an.append({'name':cl,'samplers':sm,'channels':cc})
    nodes=[{'name':f'b{i}','extras':{'joint':b},'translation':Hg[i].tolist()} for i,b in enumerate(names)]; ms=[{'name':f'LOD{i}','mesh':i,'skin':0} for i in range(len(levels))]
    js={'asset':{'version':'2.0','generator':'bronzehorn spiel.py'},'scene':0,'scenes':[{'nodes':list(range(nb+len(ms)))}],'nodes':nodes+ms,'meshes':meshes,'skins':[{'joints':list(range(nb)),'inverseBindMatrices':ibm}],'materials':[mat],'textures':tex,'samplers':[{'magFilter':9729,'minFilter':9987}],'images':images,**({'animations':an} if an else {}),'accessors':acc,'bufferViews':views,'extensionsUsed':['EXT_texture_webp'],'extensionsRequired':['EXT_texture_webp']}
    while len(bin_)%4: bin_.append(0)
    js['buffers']=[{'byteLength':len(bin_)}]; J=json.dumps(js,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x004E4942)+bytes(bin_)); print(out,f'{(28+len(J)+len(bin_))/1e6:.1f} MB'); [print('  level',i,*x) for i,x in enumerate(info)]
if __name__=='__main__':
    g=importlib.import_module(sys.argv[1]); os.makedirs(g.OUTD,exist_ok=True)
    if sys.argv[2]=='locken':      # only hair and fur changed: no new bake
        L=[p for p in g.M.load() if hasattr(p,'lk')]; pickle.dump(L,open(f'{g.OUTD}/locks.pkl','wb'),4); print('locks',len(L))
    elif sys.argv[2]=='grund':       # points of the wool base and of everything else, for wolle.py
        S=solid(g.M.load()); f=lambda p:p.name[-1]=='0' or p.name in('collar',); rg_=np.random.default_rng(1)
        def fl(p):      # points spread evenly over the surface, so a coarse arm counts as much as fine fur
            F=np.asarray(p.f); T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F; t=p.v[T]; ar=.5*np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); n=int(np.clip(ar.sum()/.004**2,50,120000)); i=rg_.choice(len(t),n,p=ar/ar.sum()); q=np.sort(rg_.uniform(0,1,(n,2)),1); return t[i,0]*q[:,:1]+t[i,1]*(q[:,1:]-q[:,:1])+t[i,2]*(1-q[:,1:])
        q=lambda w:np.concatenate([fl(p) for p in S if f(p)==w]).astype(np.float32); pickle.dump(dict(fur=q(True),rest=q(False),amber=[p.v.astype(np.float32) for p in S if p.name=='amber'],ohne=np.concatenate([fl(p) for p in S if not f(p) and p.name!='amber']).astype(np.float32)),open(f'{g.OUTD}/fellgrund.pkl','wb'),4); print([p.name for p in S if f(p)])
    elif sys.argv[2]=='backen':
        import egame,kit; P=g.M.load(); L=[p for p in P if hasattr(p,'lk')]; pickle.dump(L,open(f'{g.OUTD}/locks.pkl','wb'),4); S=[single(p) for p in solid(P)]; S=g.prep(S) if hasattr(g,'prep') else S; print('solid',len(S),sum(len(p.v) for p in S),'locks',sum(p.lk[0] for p in L)); egame.DENSITY.update(g.DENS); T=int(os.environ.get('TRIS','260000')); egame.SMALL|=g.SMALL
        egame.export(g.NAME,lambda q:[p.copy() for p in S] if q>.5 else [grob(p) for p in S],g.R,g.Moves(g.R),g.special,g.keep,tris=T,size=int(os.environ.get('SIZE','2048')),qh=1.,ql=.3,fast='fast' in sys.argv,detail=lambda p:p.name in g.DETAIL,lods=tuple(n*1000/T for n in g.LODS),out=g.OUTD,gain=1.)
    else:
        WTON[:]=getattr(g,'WTON',WTON); import wolle; wolle.GRUND=getattr(g,'GRUND',wolle.GRUND); wolle.SCHMUTZ=getattr(g,'SCHMUTZ',0.); SHARE.update(g.SHARES); GRAU[:]=getattr(g,'GRAU',GRAU); STRAEHNE[:]=getattr(g,'STRAEHNE',()); FELLTON[:]=[getattr(g,'FELLTON',1.)]; WEICH[:]=[getattr(g,'WEICH',0.)]; SPITZE.update(getattr(g,'SPITZE',{})); WOLLE=getattr(g,'WOLLE',WOLLE); WIDE.update(getattr(g,'WIDE',{})); (SHARE.update(g.S_SHARES),WIDE.update(g.S_WIDE)) if sys.argv[2]=='szene' else 0; WIDE.update({k:v*2.1 for k,v in WIDE.items() if k in('haarL','haar','haarW') and sys.argv[2]=='glb'}); write(g,sys.argv[3],int(sys.argv[4]),g.LEVELS if sys.argv[2]=='glb' else g.SZENE if sys.argv[2]=='szene' else g.FULL,None if sys.argv[2]=='glb' else ('idle','ready'),q=88 if sys.argv[2]=='glb' else 93,scale=g.SCALE)
