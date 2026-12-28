"""python3 sattel.py in.glb out.glb : gives Nara's ox a dark leather saddle front with a neck strap and a cross band, presses the wool down below it and shades the pale mane in four tones.
Works on the finished game file (all levels, no bake). Uses the free piece of the picture at x 1216..2044, y 0..500."""
import sys,io,json,struct,numpy as np,glbsicht as g
from PIL import Image,ImageFilter; from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt,map_coordinates as mc
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
rg=np.random.default_rng(3); TW,TH=3584,2048; G=g.G(sys.argv[1]); j=G.j; nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
AX=1.28                                                     # the hump is described by radius around the axis y 0, z AX
pol=lambda P:(P[:,0],np.arctan2(P[:,1],P[:,2]-AX),np.hypot(P[:,1],P[:,2]-AX)); car=lambda x,th,r:np.stack([x,r*np.sin(th),AX+r*np.cos(th)],-1)
def load(l):
    a=j['meshes'][l]['primitives'][0]; at=a['attributes']; r=lambda k:g.acc(j,G.b,at[k]); return dict(P=r('POSITION').astype(float)@g.Z.T,N=r('NORMAL').astype(float)@g.Z.T,U=r('TEXCOORD_0').astype(float),J=r('JOINTS_0').astype(int),W=r('WEIGHTS_0').astype(float),F=g.acc(j,G.b,a['indices']).reshape(-1,3).astype(int))
L=[load(l) for l in range(len(j['meshes']))]
def part(m): x=m['U']*[TW,TH]; return (x[:,0]<222)&(x[:,1]>=512)&(x[:,1]<=1272.5),(x[:,0]<508)&(x[:,1]>1276)
# ---- surface of the hump: coat and outer wool as radius over (x, angle)
gx=np.linspace(-.30,1.10,141); gt=np.linspace(-2.0,2.0,161)
def field(m,q,pc):
    f=m['F'][q[m['F']].all(1)]; T=m['P'][f]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); k=rg.choice(len(f),400000,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),len(k)); p=(T[k]*b[...,None]).sum(1); x,t,r=pol(p); i=np.round((x+.30)/.01).astype(int); h=np.round((t+2)/.025).astype(int); ok=(i>=0)&(i<141)&(h>=0)&(h<161); key=i[ok]*161+h[ok]; o=np.lexsort((r[ok],key)); key=key[o]; r=r[ok][o]; st=np.searchsorted(key,np.arange(141*161)); en=np.searchsorted(key,np.arange(141*161),'right'); R=np.full(141*161,np.nan); h_=en>st; R[h_]=r[np.minimum(st[h_]+((en-st)[h_]*pc).astype(int),en[h_]-1)]; R=R.reshape(141,161); i=edt(np.isnan(R),return_distances=False,return_indices=True); return R[tuple(i)]
lk,co=part(L[0]); RC=gf(field(L[0],co,.9),2.5); RL=gf(np.maximum(field(L[0],lk,.8),RC),(3,3)); RS=gf(np.maximum(RC+.012,.35*RC+.65*RL),2)
at=lambda R,x,t:mc(R,[(np.asarray(x)+.30)/.01,(np.asarray(t)+2)/.025],order=1,mode='nearest')
print('coat to wool cm',np.percentile((RL-RC)[30:125]*100,[10,50,90]).round(1))
# ---- the leather: half width of the neck piece over x, and the cross band
X0,X1=-.02,.985; XB,WB=.565,.062
def half(x): return np.interp(x,[-.02,.10,.20,.27,.33,.40,.50,.70,.90,.955,.985],[.30,.335,.335,.30,.225,.150,.112,.098,.092,.060,.004])
def onleather(x,t,r):
    """signed distance in metres to the leather, minus = below it"""
    a=np.abs(t)*r; d1=np.maximum(a-half(np.clip(x,X0,X1)),np.maximum(X0-x,x-X1)); d2=np.maximum(np.abs(x-XB-.02*np.cos(t*1.4))-WB,np.abs(t)-1.72); return d1,d2
H1,H2=.022,.008
def apron(nx,nt):
    s=np.linspace(0,1,nx); x=X0+(X1-X0)*(1-(1-s)**1.25); tt=np.linspace(-1,1,nt); tt=np.sign(tt)*np.abs(tt)**.8; XX,TT=np.meshgrid(x,tt,indexing='ij'); r0=at(RS,XX,0*XX); th=TT*half(XX)/r0
    for _ in range(3): th=TT*half(XX)/at(RS,XX,th*.5)
    e=1-np.abs(TT); h=H1*np.clip(e/.10,0,1)**.5+.006*np.exp(-((e-.13)/.06)**2)-.035*(e<1e-6); ends=np.minimum(s/.03,1)[:,None]; h=h*ends-.03*(1-ends); P=car(XX,th,at(RS,XX,th)+h); return P,np.stack([(TT+1)/2,np.broadcast_to(s[:,None],XX.shape)],-1)
def band(nx,nt):
    t=np.linspace(-1.72,1.72,nx); c=np.linspace(-1,1,nt); TT,CC=np.meshgrid(t,c,indexing='ij'); XX=XB+.02*np.cos(TT*1.4)+CC*WB; e=1-np.abs(CC); h=H2*np.clip(e/.2,0,1)**.5-.03*(e<1e-6); P=car(XX,TT,at(RS,XX,TT)+h); return P,np.stack([(CC+1)/2,np.abs(TT)/1.72],-1)
def grid(P,uv,box):
    n,m=P.shape[:2]; a=np.arange(n*m).reshape(n,m); F=np.r_[np.c_[a[:-1,:-1].ravel(),a[:-1,1:].ravel(),a[1:,1:].ravel()],np.c_[a[:-1,:-1].ravel(),a[1:,1:].ravel(),a[1:,:-1].ravel()]]; N=nrm(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1))); out=P-np.array([0,0,AX])*[0,0,1]; out=out*[0,1,1]; N*=np.sign((N*out).sum(-1,keepdims=True)+1e-9); V=P.reshape(-1,3); q=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); bad=(q*N.reshape(-1,3)[F].mean(1)).sum(1)<0; F[bad]=F[bad][:,::-1]; x0,y0,x1,y1=box; U=np.stack([x0+uv[...,0]*(x1-x0),y0+uv[...,1]*(y1-y0)],-1).reshape(-1,2)/[TW,TH]; return V,N.reshape(-1,3),U,F
BA=(1628,6,1884,494); BB=(1896,6,2036,494)
# ---- pictures
base,normal,orm,glow=[G.img(k).copy() for k in range(4)]; lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,None)**(1/2.4)-.055); u8=lambda x:np.clip(np.round(x*255),0,255).astype(np.uint8)
S=lin(base[512:1273,0:222,:3]/255.); y=S@[.3,.59,.11]; mean=S.mean((0,1)); hue=mean/(mean@[.3,.59,.11]); v=np.linspace(0,1,761)[:,None]; fine=y/gf(y,(60,5)); y2=y.mean()*(y/y.mean())**.45*np.clip(fine,.5,1.6)**1.2; grad=.42+.78*np.clip(v/.65,0,1)**.9; HU=hue*np.array([1.05,.97,.84]); HU/=HU@[.3,.59,.11]; wool=y2[...,None]*(.35*S/(y[...,None]+1e-6)+.65*HU)*grad[...,None]
TONE=np.array([.20,.40,.66,.98,.085]); print('strip mean',mean.round(3)); TX=[1218+81*i for i in range(5)]; Tw=77
def rs(a,w,h): return np.stack([np.asarray(Image.fromarray(a[...,k].astype('f')).resize((w,h),Image.BOX)) for k in range(a.shape[2])],-1)
for i,x0 in enumerate(TX):
    w=rs(wool*TONE[i],Tw,490); w=np.pad(w,((4,6),(2,2),(0,0)),'edge'); base[0:500,x0-2:x0+Tw+2,:3]=u8(srgb(w)); base[0:500,x0-2:x0+Tw+2,3]=0; normal[0:500,x0-2:x0+Tw+2]=np.pad(np.round(rs(normal[512:1273,:222],Tw,490)),((4,6),(2,2),(0,0)),'edge'); o=rs(orm[512:1273,:222],Tw,490); o[...,0]*=[.72,.85,.95,1,.5][i]; o[...,1]=np.maximum(o[...,1],225); o[...,2]=0; orm[0:500,x0-2:x0+Tw+2]=np.pad(np.round(o),((4,6),(2,2),(0,0)),'edge')
c=lin(base[1276:,:508,:3]/255.); base[1276:,:508,:3]=u8(srgb(c*.42*np.array([1.03,.97,.88])))          # the coat below the locks: the depth between them
def noise(h,w,s): z=gf(rg.normal(0,1,(h*2+80,w*2+80)),s)[40:40+h,40:40+w]; return z/z.std()
def leather(box,mw,ml,studs,apr):
    """mw, ml: size in metres of the piece; height field in millimetres, colour, roughness, metal"""
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; K=3; W,H=w*K,h*K; s=(np.arange(H)+.5)/H; u=(np.arange(W)+.5)/W*2-1; SS,UU=np.meshgrid(s,u,indexing='ij')
    if apr: X=X0+(X1-X0)*(1-(1-SS)**1.25); hw=half(X); d=np.minimum((1-np.abs(UU))*hw,X-X0+.02); a=np.abs(UU)*hw; along=X
    else: hw=np.full(SS.shape,WB); d=(1-np.abs(UU))*WB; a=np.abs(UU)*WB; along=SS*ml
    d=np.minimum(d,X1-X) if apr else d; z=.5*noise(H,W,2.2)+.6*noise(H,W,9); wear=gf(rg.normal(0,1,(H,W)),22); wear/=wear.std(); base_=np.array([.040,.0185,.0100]); C=base_*(1+.16*noise(H,W,1.6)+.22*wear)[...,None]
    rim=d<.017; z+=np.where(rim,3.2*np.sqrt(np.clip(1-((d-.0085)/.0085)**2,0,1)),0); C=np.where(rim[...,None],C*.55,C); groove=np.exp(-((d-.020)/.0018)**2); z-=2.*groove; C*=(1-.6*groove)[...,None]
    st=(np.abs(d-.027)<.0018)&((along%.022)<.013); z+=1.2*st; C=np.where(st[...,None],np.array([.30,.21,.12]),C)
    C*=(1+.35*np.clip(np.exp(-((d-.012)/.004)**2)*(wear>.1),0,1))[...,None]*(.25+.75*np.clip(d/.012,0,1))[...,None]; R=np.full(SS.shape,.80)-.05*wear; M=np.zeros(SS.shape)
    if apr:       # one plain stepped line pressed into the wide part, and a seam where the neck strap begins
        zz=np.abs(((a/.045)%2)-1); step=np.round(zz*3)/3; for_=np.abs(X-(.105+.055*step))<.0055; q=for_&(d>.045)&(X<.25); z-=1.6*gf(q.astype(float),1.5); C=np.where(q[...,None],np.array([.26,.165,.085]),C)
    met=np.zeros(SS.shape,bool)
    for (cx,cu,rr) in studs:
        q=((along-cx)**2+(UU*hw-cu)**2); q=np.sqrt(q)/rr; dome=q<1; z=np.where(dome,3.6*np.sqrt(np.clip(1-q*q,0,1))+1,z); C=np.where((q<1.35)[...,None]&~dome[...,None],C*.45,C); C=np.where(dome[...,None],np.array([.200,.105,.042])*(1+.12*noise(H,W,3))[...,None],C); met|=dome
    M[met]=.30; R[met]=.78; dy,dx=np.gradient(gf(z,.9)*.001); px,py=mw/W,ml/H; n=nrm(np.stack([-dx/px*.8,dy/py*.8,np.ones(SS.shape)],-1)); ao=np.clip(1-.05*(gf(z,6)-z),.45,1)*np.where(d<.006,.6,1)
    f=lambda a:rs(a,w,h); P=4; put=lambda T,A:T.__setitem__((slice(y0-P,y1+P),slice(x0-P,x1+P)),np.pad(A,((P,P),(P,P),(0,0)),'edge')); cc_=u8(srgb(f(C))); put(base,np.dstack([cc_,np.zeros(cc_.shape[:2],np.uint8)]) if base.shape[2]==4 else cc_); put(normal,u8(nrm(f(n))*.5+.5)); put(orm,u8(f(np.stack([ao,R,M],-1))))
xs=np.arange(.40,.94,.075); leather(BA,.60,X1-X0,[(x,0.,.017) for x in xs]+[(x,s*(half(x)-.052),.0125) for x in (.03,.09,.15,.21) for s in (1,-1)],True); LB=.95; leather(BB,2*WB,LB,[(t,0.,.015) for t in np.arange(.16,.93,.085)],False)
# ---- every level
RES=[((110,33),(150,13)),((70,23),(90,11)),((46,17),(60,9)),((30,13),(40,7)),((20,11),(28,5)),((14,9),(20,5)),((8,5),(12,3))]
P0,W0,J0=L[0]['P'][co],L[0]['W'][co],L[0]['J'][co]; nj=len(G.ib); D0=np.zeros((len(P0),nj)); np.put_along_axis(D0,J0,W0,1) if False else [D0.__setitem__((np.arange(len(P0)),J0[:,k]),D0[np.arange(len(P0)),J0[:,k]]+W0[:,k]) for k in range(4)]; TR=cKDTree(P0)
def weights(V):
    d,i=TR.query(V,16); w=np.exp(-(d/(.6*d[:,-1:]+1e-6))**2); D=(D0[i]*w[...,None]).sum(1); D/=D.sum(1,keepdims=True); jj=np.argsort(-D,1)[:,:4]; ww=np.take_along_axis(D,jj,1); ww[ww<.01]=0; ww/=ww.sum(1,keepdims=True); return np.where(ww>0,jj,0),ww
def tips(l):
    """short wool strands that start in the fur beside the leather and lie over its edge"""
    r=np.random.default_rng(11); keep,wide=[(1,1),(.6,1.35),(.35,1.8),(.18,2.4),(.10,3.)][l]; E=[]
    for s in (1,-1):
        x=np.arange(X0+.10,X1-.02,.0075); E.append(np.c_[x,s*half(x)/at(RS,x,0*x),0*x,-s*np.ones(len(x))])
        for e in (1,-1): t=np.arange(.20,1.66,.0085); E.append(np.c_[XB+.02*np.cos(t*1.4)+e*WB,s*t,-e*np.ones(len(t)),0*t])
    E=np.concatenate(E); E=E[(np.arange(len(E))*keep%1)<keep]; E=E[r.random(len(E))<.62*(.35+.65*(np.sin(E[:,0]*47+E[:,1]*29+1.3*np.sin(E[:,1]*13))>-.25))]; k=len(E); ov=np.where(E[:,2]!=0,.74,.64)+r.normal(0,.05,k); cl=np.sin(E[:,0]*61+E[:,1]*43); L_=(.058+.034*r.random(k)+.012*cl); t=np.linspace(0,1,5); P=[]; al=.75+r.normal(0,.28,k)+.25*cl; rr=at(RS,E[:,0],E[:,1]); dx=E[:,2]*np.cos(al)+np.where(E[:,3]!=0,.8,0)*np.sin(al); dt=np.where(E[:,3]!=0,E[:,3]*np.cos(al),np.sign(E[:,1])*np.abs(np.sin(al))*1.15); C=[]
    for a in t: x=E[:,0]+dx*L_*(a-ov); th=E[:,1]+dt*L_*(a-ov)/rr; hh=np.interp(a,[0,.3,.6,1],[-.006,.020,.031,.025])-(.012*(E[:,2]!=0)); C.append(car(x,th,at(RS,x,th)+hh+.004*cl))
    C=np.stack(C,1); T=nrm(np.gradient(C,axis=1)); O=nrm((C-np.array([0,0,AX]))*[0,1,1]); O=nrm(O-(O*T).sum(-1,keepdims=True)*T); S=np.cross(T,O); w=(.0085+.004*r.random(k))[:,None]*wide*np.array([.9,1.,.9,.6,.05])[None]; V=np.stack([C-S*w[...,None],C+S*w[...,None]],2).reshape(k,10,3); N=nrm(O[:,:,None]+S[:,:,None]*np.array([-.35,.35])[None,None,:,None]).reshape(k,10,3); b=r.integers(0,7,k); to=np.where(r.random(k)<.45,1,np.where(r.random(k)<.6,2,0)); u0=np.array(TX)[to]+(b+.12)*Tw/7; U=np.stack([np.broadcast_to(np.stack([u0,u0+.76*Tw/7],-1)[:,None],(k,5,2)),np.broadcast_to((4+490*(.35+.6*t))[None,:,None],(k,5,2))],-1).reshape(k,10,2)/[TW,TH]
    q=np.array([[2*i,2*i+1,2*i+3,2*i,2*i+3,2*i+2] for i in range(4)]).reshape(-1,3); F=(q[None]+10*np.arange(k)[:,None,None]).reshape(-1,3); print('   tips',k); return V.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),F
# ---- Nara's hair: ribbons run out into thin ends. Moves worked out on the finest level, lighter levels look their points up there
def _hair():
    m=L[0]; x=m['U']*[TW,TH]; h=(x[:,0]>=3340)&(x[:,1]>1536)&(x[:,1]<1920); F=m['F']; n,c=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(x),)*2),directed=False); k=np.flatnonzero(h); v=(x[k,1]-1542)/372; key=c[k].astype(np.int64)*1000+np.round(v*200).astype(int); _,g_=np.unique(key,return_inverse=True); g_=g_.ravel(); cn=np.bincount(g_); C=np.stack([np.bincount(g_,m['P'][k][:,a])/cn for a in range(3)],1)[g_]; hw=np.linalg.norm(m['P'][k]-C,axis=1); print('hair points',len(k),'half width mm',np.percentile(hw[cn[g_]==2]*1000,[10,50,90]).round(1),'at tip',np.median(hw[(v>.9)&(cn[g_]==2)]*1000 if ((v>.9)&(cn[g_]==2)).any() else [0]).round(1)); return m['P'][k].copy(),C,v,cKDTree(np.c_[m['P'][k],x[k]/300]),k,c
HP,HC,HV,HT,HK,HCc=_hair()
def hair(m,l):
    x=m['U']*[TW,TH]; k=np.flatnonzero((x[:,0]>=3340)&(x[:,1]>1536)&(x[:,1]<1920)); d,i=HT.query(np.c_[m['P'][k],x[k]/300]); ok=d<1e-3; low=[.10,.12,.2,.35,.5,.7,1][l]; f=np.interp(HV[i],[0,.35,.7,1],[1,.95,.60,low]); f=np.where(HV[i]>.35,np.maximum(f,low),f); m['P'][k[ok]]=HC[i[ok]]+(m['P'][k[ok]]-HC[i[ok]])*f[ok][:,None]; print('   hair matched',ok.mean().round(3))
def hairline():
    """soft hairline: fine dark strokes on the skin below the first centimetres of the hair"""
    m=L[0]; x=m['U']*[TW,TH]; F=m['F']; root=HP[(HV<.45)&(HP[:,2]>2.38)]; tr=cKDTree(root); hj=[i for i,q in enumerate(j['nodes']) if q.get('extras',{}).get('joint')=='head'][0]; w=(m['W']*(m['J']==hj)).sum(1); ctr=HP.mean(0); f=F[(w[F]>.6).all(1)&(x[F][:,:,0]>=2048).all(1)&(x[F][:,:,1]<1536).all(1)]; d0=tr.query(m['P'][f].mean(1))[0]; f=f[d0<.05]; cnt=0; D=np.full((TH,TW),9.,'f'); 
    for t in f:
        a=x[t]; lo=np.floor(a.min(0)).astype(int); hi=np.ceil(a.max(0)).astype(int)
        if (hi-lo).max()>120: continue
        X_,Y_=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); q=np.stack([X_+.5,Y_+.5],-1).reshape(-1,2); A=np.c_[a[1]-a[0],a[2]-a[0]]; de=np.linalg.det(A)
        if abs(de)<1e-6: continue
        b=(q-a[0])@np.linalg.inv(A).T; e=.6/max(np.sqrt(abs(de)),1); s=(b[:,0]>-e)&(b[:,1]>-e)&(b.sum(1)<1+e); b=b[s]; q=q[s].astype(int); p=m['P'][t[0]]+b[:,:1]*(m['P'][t[1]]-m['P'][t[0]])+b[:,1:]*(m['P'][t[2]]-m['P'][t[0]]); dd=tr.query(p)[0]; ok=(q[:,0]<TW)&(q[:,1]<TH); D[q[ok,1],q[ok,0]]=dd[ok]
    rn=np.random.default_rng(4); nz=gf(rn.normal(0,1,(TH,TW)).astype('f'),(1.1,1.1)); nz=np.clip(nz/nz.std(),-1.2,1.2); a=np.where(D<.05,np.clip(1.1-(D/(.019*(1+.28*nz))),0,1),0)*.85; c_=lin(base[...,:3]/255.); sk=(c_[...,0]>.10)&(c_[...,0]>1.5*c_[...,2]); a=(a*sk)[...,None]; print('hairline texels',(a>.05).sum()); y_=a[...,0]>.01; base[y_,:3]=u8(srgb(c_*(1-a)+a*np.array([.035,.018,.012])))[y_]
hairline()
cell=lambda p,s:np.floor(p/s).astype(int)
for l,m in enumerate(L):
    lk,co_=part(m); n,c=cc(coo_matrix((np.ones(len(m['F'])*2),(np.r_[m['F'][:,0],m['F'][:,1]],np.r_[m['F'][:,1],m['F'][:,2]])),(len(m['P']),)*2),directed=False)
    x,t,r=pol(m['P']); q=lk|co_; d1,d2=onleather(x,t,r); lim=np.where(d1<.012,at(RS,x,t)+H1-.022,np.where(d2<.012,at(RS,x,t)+H2-.020,9)); hit=q&(r>lim); m['P'][hit]=car(x[hit],t[hit],lim[hit]); 
    ids=c[lk]; cnt=np.bincount(ids,minlength=n); M=np.stack([np.bincount(ids,m['P'][lk][:,k],n)/np.maximum(cnt,1) for k in range(3)],1); X,T,R=pol(M); a,b=onleather(X,T,R); near=np.minimum(a,b); h=np.sin(cell(M+[.02,.03,.01],.085)@[12.99,78.23,37.72])*43758.55; h=h-np.floor(h); h2=np.sin(np.floor(M*900)@[3.1,7.7,5.3])*9143.3; h2=h2-np.floor(h2)
    val=1.15+1.35*np.clip((M[:,2]-1.35)/.55,0,1)-1.5*np.exp(-(np.clip(near,0,None)/.055)**2)-1.0*np.exp(-((X-.95)/.10)**2)-.9*np.clip((.16-X)/.2,0,1)+1.25*(h-.5)+.55*(h2-.5); tone=np.clip(np.round(val),0,3).astype(int); tone[near<-.012]=0; tone[(near<.016)&(near>-.022)&(h2<.55)]=4
    # the light neck wool and the dark coat run into each other: some light locks at the border get dark, some dark ones beside it get a middle tone
    x_=m['U']*[TW,TH]; dk=(x_[:,0]>=222)&(x_[:,0]<500)&(x_[:,1]>=512)&(x_[:,1]<=1272.5); idd=c[dk]; cd=np.bincount(idd,minlength=n); Md=np.stack([np.bincount(idd,m['P'][dk][:,k],n)/np.maximum(cd,1) for k in range(3)],1); A_=np.flatnonzero(cnt); B_=np.flatnonzero(cd); dA=cKDTree(Md[B_]).query(M[A_])[0]; dB=cKDTree(M[A_]).query(Md[B_])[0]; q1=rg.random(len(A_)); q2=rg.random(len(B_)); tone[A_[(q1<.70*np.exp(-(dA/.09)**2)*np.clip((1.36-M[A_,2])/.22,0,1))]]=0; s_=q2<.80*np.exp(-(dB/.13)**2); use=np.zeros(n,bool); use[B_[s_]]=True; tone[B_[s_]]=np.where(rg.random(s_.sum())<.6,0,1); mv=dk&use[c]
    # the wool swells up between the straps and stands off in tufts, so the outline is no longer a smooth ball
    along=np.clip((m['U'][:,1]*TH-512)/760,0,1); k=np.flatnonzero(lk); xx,th_,rr=pol(m['P'][k]); e1,e2=onleather(xx,th_,rr); fr=np.clip((np.minimum(e1,e2)-.006)/.045,0,1); w_=np.sin(xx*31+2.1*np.sin(th_*5.))*np.sin(th_*11+1.7*np.sin(xx*17)+.8); up=fr*np.clip((M[c[k],2]-1.05)/.35,0,1)*(.026+.030*w_+.050*along[k]*np.clip(h[c[k]]-.25,0,1)); m['P'][k]=car(xx,th_,rr+up)
    u=m['U']*[TW,TH]; tt=tone[c]; u2=np.stack([np.array(TX)[tt]+u[:,0]/222*Tw,4+np.clip(u[:,1]-512,0,760)/761*490],1)/[TW,TH]; m['U'][lk]=u2[lk]; u3=np.stack([np.array(TX)[tt]+(u[:,0]-222)/278*Tw,4+np.clip(u[:,1]-512,0,760)/761*490],1)/[TW,TH]; m['U'][mv]=u3[mv]; print('   border locks',s_.sum()); print(l,'pressed',hit.sum(),'tones',np.bincount(tone[cnt>0],minlength=4))
    for (V,N,U,F) in (grid(*apron(*RES[l][0]),BA),grid(*band(*RES[l][1]),BB)):
        jj,ww=weights(V); k=len(m['P']); 
        for a_,z in (('P',V),('N',N),('U',U),('J',jj),('W',ww)): m[a_]=np.r_[m[a_],z]
        m['F']=np.r_[m['F'],F+k]
    if l<5: V,N,U,F=tips(l); jj,ww=weights(V); k=len(m['P']); [m.__setitem__(a_,np.r_[m[a_],z]) for a_,z in (('P',V),('N',N),('U',U),('J',jj),('W',ww))]; m['F']=np.r_[m['F'],F+k]
    hair(m,l); print('   triangles',len(m['F']))
# ---- write: same file, new meshes and pictures
chunks=[]; views=[]; old=j['bufferViews']; keep={}
def addv(b,**k): o=sum(map(len,chunks)); chunks.append(b+b'\0'*(-len(b)%4)); views.append(dict(buffer=0,byteOffset=o,byteLength=len(b),**k)); return len(views)-1
imgs=[]
for a,q in ((base,95),(normal,95),(orm,92),(glow,95)): f=io.BytesIO(); Image.fromarray(a).save(f,'WEBP',quality=q,method=5,exact=True); imgs.append(f.getvalue()); print('picture',len(imgs[-1]))
for k,b in enumerate(imgs): j['images'][k]['bufferView']=addv(b)
used=set(); [used.update([s['input'],s['output']]) for an in j['animations'] for s in an['samplers']]; used.add(j['skins'][0]['inverseBindMatrices']); newa=[]; mp={}
for i in sorted(used):
    A=dict(j['accessors'][i]); v=A['bufferView']
    if v not in keep: o=old[v]; keep[v]=addv(bytes(G.b[o.get('byteOffset',0):o.get('byteOffset',0)+o['byteLength']]),**{k:o[k] for k in ('byteStride','target') if k in o})
    A['bufferView']=keep[v]; mp[i]=len(newa); newa.append(A)
for an in j['animations']:
    for s in an['samplers']: s['input']=mp[s['input']]; s['output']=mp[s['output']]
j['skins'][0]['inverseBindMatrices']=mp[j['skins'][0]['inverseBindMatrices']]
def acc(a,ty,ct,tg,mm=False):
    v=addv(a.tobytes(),target=tg); d=dict(bufferView=v,componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
    if mm: d['min']=a.min(0).tolist(); d['max']=a.max(0).tolist()
    newa.append(d); return len(newa)-1
for l,m in enumerate(L):
    pr=j['meshes'][l]['primitives'][0]; back=lambda a:(a@g.Z).astype('<f4'); pr['attributes']=dict(POSITION=acc(back(m['P']),'VEC3',5126,34962,True),NORMAL=acc(back(nrm(m['N'])),'VEC3',5126,34962),TEXCOORD_0=acc(m['U'].astype('<f4'),'VEC2',5126,34962),JOINTS_0=acc(m['J'].astype(np.uint8),'VEC4',5121,34962),WEIGHTS_0=acc(m['W'].astype('<f4'),'VEC4',5126,34962)); pr['indices']=acc(m['F'].astype('<u4').ravel(),'SCALAR',5125,34963); j['meshes'][l]['extras']['dreiecke']=len(m['F'])
B=b''.join(chunks); j['bufferViews']=views; j['accessors']=newa; j['buffers']=[dict(byteLength=len(B))]; J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(sys.argv[2],'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(B))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x004E4942)+B); print('ok',len(B)/1e6,'MB')
