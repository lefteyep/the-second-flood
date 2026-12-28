"""Bronzehorn wardrobe: one builder per garment, measured in sheet pixels, used by every figure after the mask warrior"""
from krieger import *
import kopf as H
from scipy.ndimage import gaussian_filter
def kopfort(name,cx,row):
    """centre between the eyes in figure px (y,z) and px per cm, from the fitted face"""
    b=np.load(name+'_box.npy'); q=np.load(name+'_fit.npz'); L=np.load(name+'_lm.npy'); e=L[[33,133,263,362],:2].mean(0); k=(b[2]-b[0])/1000.; return b[0]+e[0]*k-cx,row-(b[1]+e[1]*k),float(q['f'])/(q['pose'][5]*10-5)*k
def tuch(R,ph,L,H_,bone,name,pat=None,fold=(8,1.,8.,90,330),kn=120,col=CLOTH,team=1.,edge=0,sd=11,th=5.,rib=1.,flip=False,noise_=1.):
    """knitted woollen cloth on a robe grid; fold=(count, top px, bottom px, from L, to L)"""
    P=R.at(ph,L); N=nor(P,(R.x0,0)); n,a,b,l0,l1=fold; t=S_(l0,l1,L); cr=pat(P,ph,L,H_).astype(float) if pat else np.zeros(L.shape); c=gaussian_filter(cr,1.6/V); kk=knit(P,ph*kn,L); d=folds(P,ph,L,n,sd)*(a+b*t)+folds(P,ph,L,n*2.2,sd+3)*(.2*a+.22*b*t)+2.*noise_*noise(P,.02,sd+5)+kk*rib+.4*noise(P,.3,sd+2)+1.7*c
    if edge: ed=S_(edge,edge-5,H_-L); d=d+2.2*ed; c=np.maximum(c,ed)
    cc=lerp(col*(1+.3*noise(P,.12,8)+.45*kk*rib)[...,None],CREAM*.74*(1+.15*noise(P*[1,1,2],.4,4)+.25*kk)[...,None],c[...,None]); return cloth(P,N,th,d,cc,team*(1-c),bone,name),P+N*d[...,None],N
def saum(Q,N,L,r,bone,name,sd,rows=4,dens=.5,out=.45,both=False,j=-1,**k):
    C=Q[:,j]; dn=nrm(Q[:,j]-Q[:,j-8] if j<0 else Q[:,j]-Q[:,j+8]); o=fringe(C,N[:,j],dn,L,r,bone,name,sd,rows,dens,out,**k); return o+(fringe(C,-N[:,j],dn,L*.85,r,bone,name,sd+1,2,dens*.8,out*.5,**k) if both else [])
def zickzack(cell,amp,base,per=8,shift=0,k=150,w1s=71,cond=None):
    """one stepped zigzag line above the hem"""
    def f(P,ph,L,H_):
        w0,w1=warp(P,ph,L,w1s); u=(ph-np.pi)*k+w0; m=stair(u+shift,H_-L+w1-base,cell,lambda c:np.abs(((c+per//2)%per)-per//2)*amp); return m if cond is None else m&cond(P,ph,L,H_)
    return f
def winkel(cell,zs,slope=1.,lim=200,cy=0.):
    """stepped V signs one above the other on the back; zs = heights of the tips"""
    def f(P,ph,L,H_):
        w0,w1=warp(P,ph,L,61); y=np.abs(P[...,1]-cy+w0); o=np.zeros(L.shape,bool)
        for z0 in zs: o|=stair(y+cell*.25,P[...,2]+w1-z0,cell,lambda c:np.round(np.maximum(c,0)*slope))&(y<lim)
        return o&(np.cos(ph)<.25)
    return f
def pelz(R,hem,y0,L0,bone,name,n=(8500,7500,4500),l=(29,32,27),r=(2.3,1.9,1.4),lift=(.22,.28,.38),th=13,sd=4,curl=.09,wav=1.,phm=None,nu=900,nv=260,col=FUR,down=.18,side=None,clump=.9,wd=13.):
    """thick soft fleece on a robe: modelled curled tufts plus lying curled locks; the edge is a soft roll, no spikes"""
    ph,L,H_=grid(R,y0,hem,int(nu/V),int(nv/V),L0,phm) if side is None else side; P=R.at(ph,L); N=nor(P,(R.x0,0)); e=np.minimum(H_-L,60); u=np.linspace(0,1,len(P))[:,None]; se=np.minimum(u,1-u)*nu; ed=np.sqrt(np.clip(S_(-2,26,e)*S_(-2,22,se),0,1)); arc=np.cumsum(np.r_[np.zeros((1,P.shape[1])),np.linalg.norm(np.diff(P,axis=0),axis=-1)],0); arc=arc-arc[len(arc)//2]; hh,tn=fell(arc,L,sd,52.,wd*1.7); big=4.5*noise(P,.030,3)+3.*noise(P,.06,4); d=2+(th+5+big)*ed+8.5*hh*(.35+.65*ed); Q=P+N*d[...,None]
    out=[sheet(Q*K,6*K,col=fellcol(col,tn*(.78+.22*ed)),rough=.92,bone=bone,name=name[0])]; out[0].sh=Q.shape[:2]; rg=np.random.default_rng(sd); Q2=np.stack([gaussian_filter(Q[...,i],5/V) for i in range(3)],-1); NQ=nor(Q2,(R.x0,0)); fur=[]
    for lay,(m,l0,r0,lf) in enumerate(zip(n,l,r,lift)):
        m=int(m*FQ*1.25); b=rg.uniform(0,1,m); a=rg.uniform(0,.985,m); X=bil(Q,b,a); nn=nrm(bil(NQ,b,a)); dn=nrm(bil(Q2,b,np.minimum(a+.04,1))-bil(Q2,b,np.maximum(a-.04,0))); s_=nrm(np.cross(nn,dn)); cl=noise(X,.040,50+lay)[:,None]+.8*noise(X,.09,58+lay)[:,None]; lf=lf*.95+.04; ll=l0*1.10*rg.uniform(.75,1.2,m); ce=X[rg.choice(m,max(8,m//13),replace=False)]; ix=__import__('scipy.spatial',fromlist=['x']).cKDTree(ce).query(X)[1]; ck=rg.normal(0,1,len(ce)); zug=(ce[ix]-X)*.30/ll[:,None]+s_*(ck[ix]*.30)[:,None]
        fur.append(locks(X+nn*1.5,dn+nn*lf+s_*(cl*1.0+rg.normal(0,.22,(m,1))),ll,r0*1.05*rg.uniform(.7,1.4,m),zug-nn*(lf+.16)+A(0,0,-down)*.8-s_*cl*.95+rg.normal(0,.07,(m,3)),bone,name[1],col,seed=60+lay+sd,seg=8,flat=.34,root=.80,curl=.24+.03*lay,tone=(.90,1.12),N=nn))
    out+=fur
    for C,Ni,dn,on in((Q2[0],NQ[0],nrm(Q2[0]-Q2[5]),y0 is not None),(Q2[-1],NQ[-1],nrm(Q2[-1]-Q2[-6]),y0 is not None)):
        if on: out+=fringe(C-Ni*4,Ni,dn*.6+A(0,0,-1)*.7,24,3.8,bone,name[1],int(80+Ni[0,1]*9),2,.6,.5,col=col)
    return out,Q2+NQ*2,NQ
def bein(s,n,hip,knee,ank,foot,turn=7,col='#2b211d',hem=126,cuff=152,cufr=(50,45),puff=1.,fur=True,boot=LEA,top=146,sc=1.,cufL=25,bz=0.,strap=True,sh=1.):
    """trousers with a deep fold over the boot, boot with toe cap, strap, sole and a fur cuff. hip, knee, ank: (x,y,z,rx,ry)"""
    out=[]; pt=lambda q:(A(q[0],s*q[1],q[2]),q[3],q[4]); h,k,a=pt(hip),pt(knee),pt(ank); m1=(lerp(h[0],k[0],.55),lerp(h[1],k[1],.6),lerp(h[2],k[2],.6)); m2=(lerp(k[0],a[0],.5)+A(0,0,0),k[1]*.98,k[2]*.98); y=k[0][1]; lo=A(-90,min(h[0][1],y,a[0][1])-75,hem-8); hi=A(90,max(h[0][1],y,a[0][1])+75,h[0][2]+20); g=S3(lo,hi,V); g.limb([h,m1,k,m2,a],12); zt=k[0][2]
    def f(P): z=P[:,2]; an=np.arctan2(P[:,1]-y,P[:,0]); return puff*(4.2*(np.abs(np.sin((z-150)*.075+1.4*np.cos(an*2+s)+1.5*noise(P,.02,7)))**.55-.6)*S_(zt+85,zt,z)+2.6*np.sin(an*9+2*noise(P,.03,9))*S_(195,150,z))+leather(P,13,.7)+.35*noise(P,.5,3)
    g.band(f,14); g.cut(lambda P:hem-P[:,2]); p=g.mesh('hose','shin'+n,hexc(col),1,1,rough=.85); p.mott(.4,7); out.append(p); out+=stiefel(s,n,a[0],foot,turn,top,boot,sc,strap,sh)
    if fur: t=np.linspace(0,2*np.pi,90); C=np.stack([a[0][0]+cufr[0]*np.cos(t),a[0][1]+cufr[1]*np.sin(t),0*t+cuff],-1); out+=fringe(C,nrm(np.stack([np.cos(t),np.sin(t),0*t],-1)),np.tile(A(0,0,-1.),(90,1)),cufL,4.2,'shin'+n,'furB',50+s,4,.55,.40,col=CREAM)
    return out
def stiefel(s,n,a,foot,turn,top,boot=LEA,sc=1.,strap=True,sh=1.):
    out=[]; R=rot('z',s*turn); o=A(foot[0],s*foot[1],0); Lx=lambda x,y,z:o+R@(A(x,y,z)*sc); d=a-o; m=lambda t,x=0:o+A(d[0]*t+x,d[1]*t,0); ya=a[1]; g=S3(np.minimum(o,a*[1,1,0])+A(-62,-66,-2)*sc,np.maximum(o,a*[1,1,0])+A(112,66,0)*sc+A(0,0,top+8),V*.62); H_=top
    P=lambda t,z:o+A(d[0]*t,d[1]*t,z); r=lambda a_,b_:(a_*sc,b_*sc)
    g.limb([(P(1.,H_),*r(41*sh,37*sh)),(P(.8,H_*.8),*r(38*sh,33.5*sh)),(P(.45,H_*.57),*r(33*(.4+.6*sh),29*(.4+.6*sh))),(P(.1,H_*.40),*r(30,27.5)),(Lx(-2,0,34),*r(31,27))],10); g.ell(Lx(-10,0,26),A(30,25,24)*sc,12); g.cap(Lx(2,0,36),Lx(44,0,25),25*sc,21*sc,18,.86); g.ell(Lx(55,s*1.5,18),A(29,27,16)*sc,18)
    for z,k in((66,3.4),(56,3.),(76,2.6)):
        t=np.linspace(0,2*np.pi,13); q=lambda a_:Lx(-2+30*np.cos(a_),29*np.sin(a_),z+3*np.sin(a_+z)); [g.cap(q(i),q(j),k*sc,k*sc,6) for i,j in zip(t[:-1],t[1:])]
    def f(X): L=(X-o)@R/sc; seam=np.exp(-((L[:,1]*s)/1.6)**2)*(X[:,2]>80*sc)*(L[:,0]>0); return leather(X,23,.9)+1.6*S_(37,40,L[:,0]+.012*L[:,1]**2)*(L[:,2]<52)-1.3*seam+1.2*S_(-14,-17,L[:,0])*(L[:,2]<56)
    g.band(f); g.cut(lambda X:np.maximum(9*sc-X[:,2],X[:,2]-(H_-3))); p=g.mesh('stiefel','foot'+n,boot,1,1,rough=.66); Lp=(px(p)-o)@R/sc; p.mott(.45,9); p.col=lerp(p.col,TRIM*.7,(.28*S_(37,42,Lp[:,0]+.012*Lp[:,1]**2)*(Lp[:,2]<52))[:,None]); out.append(p)
    g=S3(o+A(-62,-66,-2)*sc,o+A(114,66,20)*sc,V*.6); g.ell(Lx(-10,0,6),A(34,29,26)*sc,1); g.ell(Lx(54,s*1.5,6),A(37,34,26)*sc,1); g.cap(Lx(-10,0,6),Lx(54,0,6),27*sc,30*sc,12); g.cut(lambda X:np.maximum(np.maximum(-X[:,2],X[:,2]-12.5*sc),np.minimum(5*sc-X[:,2],8*sc-np.abs((X-o)@R[:,0]-17*sc)))); g.band(lambda X:.5*np.sin(X[:,2]*1.2)+.5*noise(X,.2,3)); out.append(g.mesh('sohle','foot'+n,hexc('#5a3c25'),1,1,rough=.8))
    if strap:
        fs=S3(o+A(-62,-66,-2)*sc,o+A(112,66,100)*sc,2.5); fs.limb([(P(.45,H_*.57),*r(33,29)),(P(.1,H_*.40),*r(30,27.5)),(Lx(-2,0,34),*r(31,27))],10); fs.ell(Lx(-10,0,26),A(30,25,24)*sc,12); fs.cap(Lx(2,0,36),Lx(44,0,25),25*sc,21*sc,18,.86); a_=np.linspace(-2.2,2.2,90); D=np.stack([np.cos(a_)*.35+.15,np.sin(a_),.75*np.cos(a_*.6)],-1); X=np.array([Lx(14,0,14)+R@q*60 for q in nrm(D)]); X=fs.snap(X,3.); T=nrm(np.gradient(X,axis=0)); Nn=fs.grad(X); W=np.cross(T,Nn); w_=np.linspace(-1,1,9); G_=X[:,None]+W[:,None]*(w_*6.5*sc)[None,:,None]; ns=np.broadcast_to(Nn[:,None],G_.shape); out.append(cloth(G_,ns,3.5,.6*(np.abs(w_)>.7)[None]+0*G_[...,0],np.where((np.abs(w_)>.7)[None,:,None],TRIM,LEA*1.2)+0*G_,0,'foot'+n,'riemen',.6)); out+=[rivet(X[i]+Nn[i]*2,Nn[i],2.4,'foot'+n) for i in(20,45,70)]
    return out
def hammer(P,s=0,a=1.): return a*(1.1*np.abs(noise(P,.11,s+2))**.7-.6+.35*noise(P,.35,s+4))       # beaten bronze
def patina(p,s=0,dark=.95):
    """old bronze: dark hollows, bright worn high spots, brown-green film"""
    q=px(p); n=noise(q,.06,s)+.6*noise(q,.17,s+1); c=np.clip(p.curv(3)*4,-1,1); k=np.clip(dark*(.46-.55*n)-1.1*c,0,.9); p.col=lerp(p.col*.9,BRD*[.80,.86,.86],k[:,None])*(1+.10*noise(q,.4,s+2))[:,None]; p.rough=np.clip(p.rough+.26*k+.04,.25,.75); return p
def rohr(pts,bone,name,fn=None,col=BRZ,metal=.95,rough=.38,m=120,th=0,team=0.,cf=None,n=None,sector=None,flat=1.,up=(1,0,0)):
    """tube through pts [(point, r)] with relief fn(t,a) px; a = 0 is the front"""
    C=np.array([p for p,_ in pts],float); r=np.array([q for _,q in pts],float); L=np.linalg.norm(C[-1]-C[0]); n=n or int(L/1.1)+6; s=np.linspace(0,1,len(pts)); t=np.linspace(0,1,n); c=np.stack([np.interp(t,s,C[:,i]) for i in range(3)],-1); T=nrm(np.gradient(c,axis=0)); u=np.asarray(up,float); X=nrm(u-T*(T@u)[:,None]); Y=np.cross(T,X); Y=Y*(1 if (Y[:,1].mean()>0) else -1); a=np.linspace(-np.pi,np.pi,m) if sector is None else np.linspace(sector[0],sector[1],m); tt,aa=np.meshgrid(t,a,indexing='ij'); d=np.zeros(tt.shape) if fn is None else fn(tt,aa,L); R_=np.interp(t,s,r)[:,None]+d; G_=c[:,None]+X[:,None]*(np.cos(aa)*R_)[...,None]+Y[:,None]*(np.sin(aa)*R_*flat)[...,None]
    k=np.clip((d-d.min())/max(np.ptp(d),1e-6),0,1); cc=lerp(BRD,np.asarray(col),(.3+.7*k)[...,None]) if (fn is not None and metal>.5) else np.broadcast_to(np.asarray(col),G_.shape); cc=cc if cf is None else cf(tt,aa,cc); c0=c[:,None]+0*G_; p=sheet(G_*K,3*K,col=cc,metal=metal,rough=rough,team=team,bone=bone,name=name,c=c0*K); p.sh=G_.shape[:2]; return p
def stufen(u,v,cell,per=6,h=2): return stair(u,v,cell,lambda c:np.minimum(np.abs(((c+per//2)%per)-per//2),h))    # one plain row of steps
_KEY=np.array([[1,1,1,1,1,1,0],[1,0,0,0,0,1,0],[1,0,0,0,0,1,0],[1,0,1,0,0,1,0],[1,0,1,1,1,1,0],[1,0,0,0,0,0,0],[1,1,1,1,1,1,1]],float)[::-1]    # one open running key, bottom row first; lines never cross
def key(u,v,cell,soft=.35):
    """height 0..1 of a running key band; u along, v from the lower edge (band height 7 cells)"""
    a=(u/cell)%7; b=v/cell; i=np.floor(a).astype(int)%7; j=np.floor(b).astype(int); ok=(j>=0)&(j<7); g=lambda ii,jj:np.where((jj>=0)&(jj<7),_KEY[np.clip(jj,0,6),ii%7],0.); fx,fy=a-np.floor(a),b-np.floor(b); h=g(i,j); 
    ex=np.minimum(np.where(g(i-1,j)<h,fx,1),np.where(g(i+1,j)<h,1-fx,1)); ey=np.minimum(np.where(g(i,j-1)<h,fy,1),np.where(g(i,j+1)<h,1-fy,1)); return h*S_(0,soft,np.minimum(ex,ey))*ok
def relief(d,lo,hi,col=BRZ,dirt=BRD):
    """cast bronze: dark patina in the hollows, bright worn raised metal"""
    k=np.clip((d-lo)/(hi-lo),0,1)[...,None]; return lerp(np.asarray(dirt)*[.62,.62,.64],np.asarray(col)*1.02,k**1.1)
def strecke(P,J=None,z=((0,210,450,520,640,690,900),(0,222,473,540,649,691,901)),schmal=.995,kopf=1.09,hoch=8.,c=(-8,0,690),rig=()):
    """hero proportions: longer legs, higher hips, narrower trunk, larger head on a free neck. P: parts (copied) or a point"""
    c=A(*c)
    def f(q,head):
        q=np.asarray(q,float).copy()
        if head: return c+(q-c)*kopf+A(0,0,hoch)
        y=q[...,1]*(1+(schmal-1)*S_(240,470,q[...,2])); q[...,2]=np.interp(q[...,2],*z); q[...,1]=y; return q
    if J is not None: return {k:f(v,k in('head','jaw','braid')) for k,v in J.items()}
    if not isinstance(P,list): return f(P,False)
    out=[]
    for p in P:
        if p.bone in rig: g,h=rig[p.bone]; out.append(p.copy(p.v+(np.asarray(h)-np.asarray(g))*K)); continue
        q=f(p.v/K,p.bone=='head')*K; o=p.copy(q); out.append(o)
    return out
def ochse(c,sc,bone,X=(1,0,0),horn_=None):
    """cast bronze ram and ox head as a buckle: long muzzle, heavy brow, curled forelock, thick ringed horns that roll down beside the cheeks"""
    c=A(*c); q=lambda x,y,z:c+A(x,y,z)*sc; g=S3(q(-14,-54,-44),q(40,54,36),V*.36); g.ell(q(4,0,9),A(16,19,18)*sc,2); g.cap(q(9,0,4),q(18,0,-22),14*sc,9.6*sc,6); g.ell(q(20,0,-26),A(10,11.5,8)*sc,4); g.ell(q(10,0,22),A(13,16,9)*sc,5)
    for s in(1,-1):
        H_=horn_ or [(8,8,20,8.5),(7,21,23,9.4),(6,34,15,9.2),(8,41,1,8.2),(13,38,-13,7.),(19,29,-19,5.6),(23,21,-14,4.),(24,19,-6,2.2)]; g.limb([(q(x,s*y,z),r*sc,r*sc) for x,y,z,r in H_],2)
        g.cap(q(15,s*4,10),q(13,s*14,9),4.2*sc,3.2*sc,3); g.ell(q(15.5,s*10.5,3),A(5,4.6,3.2)*sc,1.5); g.ell(q(18.5,s*11,3),A(3.2,2.8,1.9)*sc,.6,op='-'); g.ell(q(29,s*4.8,-25),A(4,2.4,2.6)*sc,.8,op='-'); g.limb([(q(5,s*17,4),4*sc,4*sc),(q(5,s*24,-4),1.8*sc,1.8*sc)],2)
    g.cap(q(27,-6,-31.5),q(27,6,-31.5),1.1*sc,1.1*sc,.6)
    def f(P):
        p=(P-c)/sc; y=np.abs(p[:,1]); cx=np.arctan2(p[:,2]-2,y-25); horn=S_(16,20,y); lock=(p[:,2]>13)*(y<15); return sc*(.8*np.sin(cx*15)*horn+1.7*np.abs(np.sin(p[:,1]*.62+1.6*np.sin(p[:,2]*.33)+1.*noise(P,.10,3)))**.6*lock-.9*np.exp(-((p[:,2]-9)/1.4)**2)*(y<13)*(y>3)+.35*noise(P,.25,4))
    g.band(f,4); m=g.mesh('ochse',bone,BRZ*.95,1,1,rough=.36,metal=.95); return patina(m,4,1.1)
def blatt(sheetfile,box,cx,cz,bone,th=5.,bev=14,name='klinge',inv=None,vox=.55,keep=None):
    """blade whose outline is read from the sheet; x across, z up; bevelled towards every edge"""
    im=np.asarray(Image.open(sheetfile).convert('RGB').crop(box).resize(((box[2]-box[0])*4,(box[3]-box[1])*4),Image.LANCZOS)).astype(float); bg=np.median(im[:8].reshape(-1,3),0); M=np.abs(im-bg).max(-1)>26; from scipy.ndimage import binary_fill_holes,binary_opening,label
    M=binary_fill_holes(binary_opening(M,iterations=2)); 
    if keep is not None: M&=keep(np.arange(M.shape[1])[None]/4+box[0],np.arange(M.shape[0])[:,None]/4+box[1])
    lb,_=label(M); M=lb==np.argmax(np.bincount(lb.ravel())[1:])+1; D=(distance_transform_edt(M)-distance_transform_edt(~M))/4.; D=gaussian_filter(D,2.); g=S3((box[0]-cx-6,-th-6,cz-box[3]-6),(box[2]-cx+6,th+6,cz-box[1]+6),vox); X,Y,Z_=np.meshgrid(*g.ax,indexing='ij'); d=map_coordinates(D,[(cz-Z_-box[1])*4,(X+cx-box[0])*4],order=1,mode='constant',cval=-9.); h=np.interp(d,[-2,0,bev,bev+3],[.3,.5,th*.8,th]); g.d=np.maximum((np.abs(Y)-h)*.95,-d*.9).astype(F); g.outline=D; lu=im.mean(-1); wt=gaussian_filter((D>5).astype(float),45)+1e-3; mu=gaussian_filter(lu*(D>5),45)/wt; q=gaussian_filter(lu-mu,2.6); g.bild=np.clip(.5+q/(2.2*q[D>7].std()),0,1); return g
def quaste(c,l,r,n,bone,name,col,sd=1,team=0.):
    rg=np.random.default_rng(sd); n=int(n*max(FQ,.6)); a=rg.uniform(0,6.28,n); q=np.sqrt(rg.uniform(0,1,n)); p=locks(A(*c)+np.stack([np.cos(a)*r*q,np.sin(a)*r*q,0*a],-1),np.stack([np.cos(a)*.16,np.sin(a)*.16,0*a-1],-1),l*rg.uniform(.8,1.1,n),max(1.1,r*.42)*rg.uniform(.7,1.2,n),np.stack([-np.cos(a)*.1,-np.sin(a)*.1,0*a],-1),bone,name,col,sd,4,5,.7,.7,.03); p.team[:]=team; return p
def stroemen(m,g,n,mask,flow,Lc,r,bone,name,col,sd,steps=16,off=(0.,3.),wave=0.,wl=1.,sides=5,flat=.55,root=.6,tone=(.65,1.35),prof=None,team=None,bones=None,push=1.,start=.6,wmax=1.):
    """hair that grows from the scalp of head m and flows over the volume g. mask(P cm)->density; flow(p px, t, seedrow)->direction; Lc px length"""
    rg=np.random.default_rng(sd); w=mask(m.P0)*1.; i=rg.choice(len(w),n,p=w/w.sum()); v=m.v/K; N=m.normals(); p=v[i]+N[i]*start; Li=np.broadcast_to(Lc(m.P0[i]) if callable(Lc) else Lc,(n,))*rg.uniform(.75,1.12,n); of=rg.uniform(*off,n); C=np.zeros((n,steps,3)); C[:,0]=p; h=Li/(steps-1); d=nrm(N[i]*.5+flow(p,0.,i)); rd=rg.normal(0,1,(n,3)); ph=rg.uniform(0,6.28,n)
    for j in range(1,steps):
        t=j/(steps-1); cl=np.stack([noise(p,.018,sd+k) for k in(1,2,3)],-1); d=nrm(d*.45+nrm(flow(p,t,i))*.75+cl*.22+rd*.035); p=p+d*h[:,None]; s=g.at(p); q=g.grad(p); k=np.clip(of*min(1,j/2.5)-s,0,9)*push; p=p+q*k[:,None]; C[:,j]=p
    if wave:
        T=nrm(np.gradient(C,axis=1)); U=nrm(np.cross(T,np.broadcast_to(A(.3,.2,1.),T.shape))); W=np.cross(T,U); s=np.arange(steps)[None]*h[:,None]; cp=noise(C[:,2],.03,sd+9)*2.5; q=s/wl+cp[:,None]*2+ph[:,None]*.35; amp=wave*np.minimum(s/(wl*3.5),wmax); C=C+U*(np.sin(q)*amp)[...,None]+W*(np.cos(q)*amp*.8)[...,None]
    o=nrm(np.stack([g.grad(C[:,j]) for j in range(0,steps)],1)); t=np.linspace(0,1,steps); pr=prof or ([0,.12,.6,.85,1],[.5,1,.9,.5,.04]); c=col if np.ndim(col)==1 else col[rg.integers(0,len(col),n)]
    b=sweepn(C,r*rg.uniform(.6,1.4,n),np.interp(t,*pr),bone,name,c,rg,sides,flat,root,tone,o); 
    b.rough[:]=.55; b.C=C; return b
class Huelle2:
    """what hair must stay outside of: an ellipsoid skull (c, r) and a fur collar PQ=(points, normals) on a grid"""
    def __init__(h,PQ,c,r,lift=12):
        from scipy.spatial import cKDTree
        Q,N=PQ; h.G=PQ; h.Q=(Q+N*lift)[::3,::3].reshape(-1,3); h.N=N[::3,::3].reshape(-1,3); h.t=cKDTree(h.Q); h.c=A(*c); h.r=A(*r)
    def _k(h,P):
        d,i=h.t.query(P,k=6); w=1/(d+4)**2; w/=w.sum(1,keepdims=True); n=nrm((h.N[i]*w[...,None]).sum(1)); a=((P-(h.Q[i]*w[...,None]).sum(1))*n).sum(1); a=np.where(d[:,0]>24,np.minimum(d[:,0],60.),a); q=(P-h.c)/h.r; b=(np.linalg.norm(q,axis=1)-1)*h.r.min(); m=nrm(q/h.r); u=a<b; return np.where(u,a,b),np.where(u[:,None],n,m)
    def at(h,P): return h._k(P)[0]
    def grad(h,P): return h._k(P)[1]
def _buendel(G,R0,n,r,bone,name,cols,rg,g,wave,wl,sides=5,tw=1.,am=None):
    """n strands per guide curve: they start spread out and run together into soft wavy locks"""
    m,k=G.shape[:2]; t=np.linspace(0,1,k); T=nrm(np.gradient(G,axis=1)); o=nrm(np.stack([g.grad(G[:,j]) for j in range(k)],1)); U=nrm(np.cross(T,o)); W=np.cross(U,T); h=np.linalg.norm(np.diff(G,axis=1),axis=-1).mean(1); s=np.arange(k)[None]*h[:,None]
    a=np.sqrt(rg.uniform(0,1,(m,n)))[...,None]; f=rg.uniform(0,6.28,(m,n))[...,None]; sp=np.interp(t,[0,.15,.5,.8,1],[1,1,.80,.55,.16])[None,None]; fz=1+.35*rg.normal(0,1,(m,n,1)); q=s[:,None]/(wl*rg.uniform(.8,1.25,(m,1,1)))*6.28+rg.uniform(0,6.28,(m,1,1))+rg.normal(0,.28,(m,n,1)); A_=wave*np.interp(t,[0,.12,.45,1],[.05,.35,1,1.15])[None,None]*rg.uniform(.6,1.3,(m,1,1))*(fz if am is None else am)
    rr=R0[:,None,None]*sp*a; x=np.cos(f+.6*t)*rr+np.sin(q)*A_; y=np.sin(f+.6*t)*rr*.55+np.cos(q)*A_*.55; e=np.interp(rg.uniform(.84,1.,(m,n)),[0,1],[0,1]); C=G[:,None]+U[:,None]*x[...,None]+W[:,None]*np.abs(y+R0[:,None,None]*.2)[...,None]
    C=C.reshape(-1,k,3); N=m*n; c=np.asarray(cols)[rg.integers(0,len(cols),N)]; b=sweepn(C,r*rg.uniform(.6,1.4,N),np.interp(t,[0,.1,.6,.88,1],[.7,1,.9,.55,.05]),bone,name,c,rg,sides,.55,.62,(.66,1.3),np.repeat(o,n,0)); b.rough[:]=.5; return b
WEITER=0.
def gleiten(g,p,a,ziel,auf_,o,L,k,c,weiter=True):
    """path of a lock: from p at angle a over the edge of the collar and down along it; ziel: angle on the collar"""
    QG,NG=g.G; mid=QG[:,QG.shape[1]//3]; az=np.unwrap(np.arctan2(mid[:,1],mid[:,0]-c[0])); az=az-2*np.pi*np.round((az[len(az)//2]-np.pi)/(2*np.pi)); od=np.argsort(az); q=int(np.interp(ziel,az[od],od)); u=A(np.cos(a),np.sin(a),0); C_=QG[q]+NG[q]*auf_; C_=C_[int(len(C_)*.10):]; w=p+A(0,0,-14)+u*(3+o*.8); w2=lerp(w,C_[0],.55)+u*(4+o*.6)+A(0,0,3); l=np.vstack([p,w,w2,C_[::4]])
    if weiter is not None and WEITER: ou=np.array([np.cos(ziel),np.sin(ziel),0]); l=np.vstack([l,l[-1]+np.arange(1,14)[:,None]*12*nrm(ou*WEITER+A(0,0,-1))])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))]; x=np.linspace(0,min(L,s[-1]),k); F=np.stack([np.interp(x,s,l[:,b]) for b in range(3)],-1); F=gaussian_filter(F,(1.6,0),mode='nearest'); F[0]=p; return F
def maehne(g,c,rx,ry,z0,top,L,col,bone='head',name='haarL',sd=3,von=1.72,dichte=1.,wave=6.2,wl=56.,weit=.35,auf_=5.,eng=.44,oben=True,stirn=None,hoch=8.):
    """long wavy hair as on the head sheet: combed back under the band, then falling behind the ears in wavy locks that lie on the collar. c,rx,ry,z0: band ellipse; top: height of the skull; L(phi): length"""
    rg=np.random.default_rng(sd); c=A(*c); cols=np.array([col,col*1.35,col*[1.7,1.45,1.25]]); out=[]; k=34; ns=int(30*max(FQ,.45)*dichte)
    for lay,(m,o,zs) in enumerate(((46,2.,(-34,-16)),(54,7.,(-24,-13)),(58,13.,(-17,-11)),(44,0.,(-60,-42)),(40,-3.,(-86,-64)))):
        a=np.sort(np.linspace(von+.06*lay,2*np.pi-von-.06*lay,m)+rg.normal(0,.03,m)); nk=.93 if lay<3 else .84 if lay==3 else .72; p=np.stack([c[0]+rx*np.cos(a)*nk,ry*np.sin(a)*nk,z0+rg.uniform(*zs,m)],-1); Li=L(np.abs(a-np.pi))*rg.uniform(.82,1.1,m)*(1-.06*lay if lay<3 else .62); out_=np.stack([np.cos(a),np.sin(a),0*a],-1); G=np.zeros((m,k,3)); G[:,0]=p; d=nrm(out_*.75+A(0,0,-1)); h=Li/(k-1); rd=rg.normal(0,1,(m,3))*[1,1,.2]
        for ii in range(m): G[ii]=gleiten(g,p[ii],a[ii],np.pi+(a[ii]-np.pi)*eng+.06*rg.normal(),auf_+o+rg.uniform(0,3),o,Li[ii],k,c); G[ii]+=np.stack([noise(G[ii],.017,sd+b_+lay*5) for b_ in(1,2,3)],-1)*np.linspace(0,1,k)[:,None]*[5,13,5]
        if lay==0:
            m2=34; a2=np.linspace(von+.1,2*np.pi-von-.1,m2); p2=np.stack([c[0]+rx*np.cos(a2)*.93,ry*np.sin(a2)*.93,0*a2+z0-20],-1); G2=p2[:,None]+np.linspace(0,1,k)[None,:,None]*A(0,0,-88.)+np.stack([np.cos(a2),np.sin(a2),0*a2],-1)[:,None]*(3*np.sin(np.linspace(0,3.1,k)))[None,:,None]; out.append(_buendel(G2,np.full(m2,8.),ns//2,2.,bone,name,cols*.7,rg,g,2.,wl))
        for _ in range(2): G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,:-2]+G[:,2:])
        out.append(_buendel(G,rg.uniform(5.5,9.,m),ns,1.55-.15*min(lay,2),bone,name,cols,rg,g,wave*(1+.15*min(lay,2)),wl))
        if lay==2: out.append(_buendel(G[::2],rg.uniform(9,15.,len(G[::2])),max(4,ns//5),.8,bone,name,cols,rg,g,wave*1.6,wl*.8,am=1.))
    if oben:
        m=120; a=np.r_[rg.uniform(-1.55,1.55,m//2),rg.uniform(-3.14,3.14,m-m//2)]; el=np.r_[rg.uniform(.10,.35,m//2),rg.uniform(.35,1.35,m-m//2)]; ae=np.sign(a+1e-6)*np.maximum(np.pi-(np.pi-np.abs(a))*.42,1.75); ce=c+A(0,0,z0-c[2]); u0=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],-1); u1=np.stack([np.cos(ae),np.sin(ae),0*ae-.02],-1); G=np.zeros((m,k,3)); om=np.arccos(np.clip((u0*u1).sum(1),-.999,.999)); tt=np.linspace(0,1,k); lift=rg.uniform(min(1.5,hoch*.25),hoch,m)
        for j,q in enumerate(tt):
            w=(np.sin((1-q)*om)[:,None]*u0+np.sin(q*om)[:,None]*u1)/np.sin(om)[:,None]; w=nrm(w+A(0,0,.35)*np.sin(np.pi*q)*(om>1.2)[:,None]); R_=np.full(m,30.); of=np.interp(q,[0,.12,.5,.85,1],[0,.7,1,.8,-.1])*lift+.8
            for _ in range(26): R_=R_+np.clip(of-g.at(ce+w*R_[:,None]),-6,6)*.8
            G[:,j]=ce+w*R_[:,None]
        out.append(_buendel(G,rg.uniform(5.,8.,m),ns,1.5,bone,name,cols,rg,g,wave*.42,wl*1.1)); out.append(_buendel(G[::2],rg.uniform(8,12.,m//2),max(3,ns//6),.7,bone,name,cols,rg,g,wave*.9,wl*.8,am=1.))
    return out
def auf(g,y,z,o=0.,x0=140.,it=80):
    """point on the front of volume g at (y,z) and its normal"""
    y=np.atleast_1d(np.asarray(y,float)); z=np.broadcast_to(np.asarray(z,float),y.shape); X=np.full(y.shape,x0,float)
    for _ in range(it): X-=np.clip(g.at(np.stack([X,y,z],-1).reshape(-1,3)).reshape(y.shape)-o,-3,4)*.8
    P=np.stack([X,y,z],-1); return P,g.grad(P.reshape(-1,3)).reshape(P.shape)
def panzer(g,Y,Z,o,fn,bone,name,col=BRZ,metal=.95,rough=.38,th=4,cf=None):
    """plate that follows the front of volume g on a (Y,Z) grid with relief fn"""
    P,N=auf(g,Y,Z,o); d=fn(P,Y,Z) if fn else 0*Y; k=np.clip((d-d.min())/max(np.ptp(d),1e-6),0,1); c=lerp(BRD,np.asarray(col),(.3+.7*k)[...,None]) if metal>.5 else np.broadcast_to(np.asarray(col),P.shape); c=c if cf is None else cf(P,c); return cloth(P,N,th,d,c,0.,bone,name,rough,metal=metal),P+N*d[...,None],N
def faust(w,s,sc=.9,col=SKIN,n='L'):
    h=hand(w,s,V*.45,True,sc); m=h.mesh('hand','hand'+n,col,1,1,rough=.6); q=px(m); m.col=m.col*(1+.25*noise(q,.08,2)+.12*noise(q,.4,3))[:,None]; return m
def zurechnen(p,O,G,R):
    for q in p: q.v=((q.v/K-A(*O))@R.T+G)*K
    return p
AXTR=np.stack([A(0,0,1.),A(0,1.,0),A(1.,0,0)],1)
def anlegen(P,O,G,edge_forward=True):
    """lay a weapon drawn in its sheet axes (x across, y thick, z up along the haft) into the hand: haft along +X, blade edge down"""
    R=np.stack([A(0,0,-1.),A(0,1.,0),A(1.,0,0)],1); return zurechnen(P,O,G,R)

def anlegen_haar(P,ziel=5.,x0=-34.,x1=-72.):
    """lays the hair on the back, its braids, rings and beads down on the fur collar: the whole layer moves by the local gap, so its thickness stays"""
    from scipy.spatial import cKDTree
    C=[p for p in P if p.name=='collar']
    if not C: return P
    F_=[p for p in P if p.name=='furC']; q=np.concatenate([p.v[:len(p.v)//2] for p in C])/K; N=np.concatenate([p.normals()[:len(p.v)//2] for p in C]); k=q[:,0]<20; q,N=q[k],N[k]; t=cKDTree(q); f=np.concatenate([p.v[::9] for p in F_])/K; d,i=t.query(f); h=((f-q[i])*N[i]).sum(1); top=np.percentile(h[d<25],70)
    H=[p for p in P if p.name=='haarL']; S=np.concatenate([p.v[::23] for p in H])/K; S=S[(S[:,0]<x0)]; d,i=t.query(S); g=((S-q[i])*N[i]).sum(1); ts=cKDTree(S); rg=np.random.default_rng(1); A_=S[rg.choice(len(S),min(1500,len(S)),replace=False)]; nb=ts.query_ball_point(A_,24.); lo=np.array([np.percentile(g[j],12) for j in nb]); dn=np.stack([nrm(N[i[j]].mean(0)) for j in nb]); mv=-dn*np.maximum(lo-top-ziel,0)[:,None]; ta=cKDTree(A_); print('hair gap median',round(float(np.median(lo-top)),1),'max',round(float((lo-top).max()),1))
    for p in P:
        if p.name in('haarL','zopfH') or (p.name in('ringb','amber','reif','perle') and p.v[:,0].mean()/K<-60 and p.v[:,2].mean()/K>480):
            v=p.v/K; dd,j=ta.query(v,k=12); w=np.exp(-(dd/20.)**2)+1e-9; m=(mv[j]*w[...,None]).sum(1)/w.sum(1)[:,None]; p.v=p.v+m*sst(-x0,-x1,-v[:,0])[:,None]*K
    return P
