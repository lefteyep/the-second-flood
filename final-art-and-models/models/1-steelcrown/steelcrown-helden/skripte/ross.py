"""War horse of the Steelcrown knight, measured from bilder/v3/menschen-streitross-modellblatt.png (side view faces left, ground y=622, front axis x=1077, back axis x=1402).
H(x,l,y): sheet pixels of the side view, l = to the horse's left side -> metres, X forward, Y left, Z up."""
import numpy as np, ek, arm
from ek import *
from footbase import grid,bdist,studs,g_
from foot import st,iron,feather as _f,merge,BLUE
from arm import lea,buckle,crump,blue,rag,KS
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
HS=.0034; X0=590.; G0=622.; R_=HS/KS
def H(x,l,y): x,l,y=np.broadcast_arrays(*(np.asarray(a,float) for a in(x,l,y))); return np.stack([(X0-x)*HS,l*HS,(G0-y)*HS],-1)
def iH(P): return X0-P[...,0]/HS,P[...,1]/HS,G0-P[...,2]/HS
parts=[]
def add(*p): parts.extend(p)
sw=lambda k:k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in'LR' else k
def both(*p):
    for q in p:
        m=q.mirror()
        if hasattr(q,'wfun'): fn=q.wfun; m.wfun=(lambda fn:lambda P:{sw(k):w for k,w in fn(P*[1,-1,1]).items()})(fn)
        m.bone=sw(q.bone); add(q,m)
# ---------------------------------------------------------------- joints (px) and weights
J=dict(hHips=(745,0,228),hSpine=(640,0,228),hChest=(520,0,238),hHead=(283,0,62),hJaw=(268,0,128),neck1=(442,0,235),neck2=(362,0,140),clothL=(690,96,235),hArmL=(368,48,305),hForeL=(440,45,374),hKneeL=(440,43,478),bladeL=(478,40,190),hThighL=(748,48,238),hShinL=(716,56,348),hHockL=(810,50,478),hoofFL=(448,43,565),hoofHL=(820,50,563),tail1=(824,0,214),tail2=(858,0,360),earL=(265,22,46))
PAR=dict(hHips='root',hSpine='hHips',hChest='hSpine',neck1='hChest',neck2='neck1',hHead='neck2',hJaw='hHead',clothL='hHips',bladeL='hChest',hArmL='bladeL',hForeL='hArmL',hKneeL='hForeL',hoofFL='hKneeL',hThighL='hHips',hShinL='hThighL',hHockL='hShinL',hoofHL='hHockL',tail1='hHips',tail2='tail1',earL='hHead')
CH=['hHips','hSpine','hChest','neck1','neck2','hHead']; _pl=np.array([(860,250)]+[J[k][::2] for k in CH]+[(200,185)],float); _pl[1]=(745,228)
def along(x,y):
    p=np.stack([x,y],-1); best=np.full(x.shape,1e9); s=np.zeros(x.shape); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_pl,axis=0),axis=1))]
    for a,b,l0,l1 in zip(_pl[:-1],_pl[1:],L[:-1],L[1:]):
        t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); d=np.linalg.norm(p-a-t[...,None]*(b-a),axis=-1); m=d<best; best=np.where(m,d,best); s=np.where(m,lerp(l0,l1,t),s)
    return s,L
def trunkW(P,legs=False):
    x,l,y=iH(P); s,L=along(x,y); W={}; rest=np.ones(len(x))
    for i,k in enumerate(CH[::-1]):
        j=len(CH)-i; w=sst(L[j]-38,L[j]+38,s) if j>1 else np.ones(len(x)); W[k]=rest*w; rest=rest*(1-w)
    c=sst(255,335,y)*sst(500,440,x)
    for k in W: W[k]=W[k]*(1-c)
    W['hChest']=W['hChest']+c; hd=W['hHead']*1.; W['neck2']=W['neck2']+hd*sst(262,285,x); W['hHead']=hd*(1-sst(262,285,x))
    if legs:
        for s_,k in((1,'L'),(-1,'R')):
            side=sst(-5,30,l*s_); a=.55*side*sst(300,370,y)*sst(520,470,x)*sst(380,420,x+30); b=.6*side*sst(235,330,y)*sst(660,720,x)
            for q in list(W): W[q]=W[q]*(1-a-b)
            W['hArm'+k]=a; W['hThigh'+k]=b
    return W
def legW(k):
    F_=k[0]=='F'; seq=(('hArmL',None),('hForeL',374,24),('hKneeL',478,13),('hoofFL',566,9)) if F_ else (('hThighL',None),('hShinL',352,30),('hHockL',474,16),('hoofHL',566,9))
    def fn(P):
        x,l,y=iH(P); W={}; rest=np.ones(len(x))
        for q in seq[:0:-1]: w=sst(q[1]-q[2],q[1]+q[2],y); W[q[0]]=rest*w; rest=rest*(1-w)
        t=(sst(385,335,y) if F_ else sst(330,250,y))*.9; W[seq[0][0]]=rest*(1-t); W['hChest' if F_ else 'hHips']=rest*t; return W
    return fn
one=lambda b:(lambda P:{b:np.ones(len(P))})
# ---------------------------------------------------------------- lofts
def loft(S,t,v,e=2.15,low=1.):
    """S rows: top x,y, bottom x,y, half width; v = row number (0..n-1), t = angle from the top"""
    t=np.asarray(t,float); S=np.asarray(S,float); q=PC(np.arange(len(S)),S,axis=0)(v); T,B,w=q[...,0:2],q[...,2:4],q[...,4]; C=np.sign(np.cos(t))*np.abs(np.cos(t))**(2/e); s=np.sign(np.sin(t))*np.abs(np.sin(t))**(2/e); M=(T+B)/2+(T-B)/2*C[...,None]; w=w*np.where(C<0,1-(1-low)*(-C)**1.6,1); return M[...,0],w*s,M[...,1]
BODY=[(262,30,282,140,22),(276,27,292,150,27),(300,31,300,172,28),(345,48,314,207,31),(395,81,322,247,37),(440,118,324,292,48),(474,143,326,335,62),(497,158,350,378,74),(515,165,412,395,80),(545,180,480,393,83),(590,190,560,396,86),(640,186,650,386,88),(690,173,735,350,88),(730,172,785,332,87),(775,188,812,312,77),(804,207,826,290,58),(820,226,830,268,30),(826,240,829,254,6)]
HEAD=[(268,28,300,72,20),(255,33,302,92,27),(243,45,296,120,34),(231,64,284,146,38),(219,83,266,157,35),(207,101,247,161,28.5),(195,119,232,170,23.5),(183,136,219,183,21.5),(173,151,211,194,22),(166.5,164,204,201,20),(167,179,197,203.5,15),(174,192,190,203,7)]
_T=None
def tables():
    """maps of the body: half width by side-view place, drape curves over the back and round the rump, horizontal rings round neck and chest"""
    global _T
    if _T is not None: return _T
    t,v=np.meshgrid(np.linspace(0,np.pi,700),np.linspace(0,len(BODY)-1,1700)); x,l,y=loft(BODY,t,v); W=np.zeros((460,900)); np.maximum.at(W,(np.clip(np.rint(y),0,459).astype(int).ravel(),np.clip(np.rint(x),0,899).astype(int).ravel()),l.ravel()); m=W>0; ix=distance_transform_edt(~m,return_distances=False,return_indices=True); W0=gaussian_filter(np.where(m,W,W[ix[0],ix[1]]),2.); ty=np.array([np.nonzero(m[:,c])[0].min() if m[:,c].any() else 200 for c in range(900)],float)
    a=np.arange(0,520,2.); B=np.zeros((90,len(a),2))
    def resample(r,yy): s=np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(yy)))]; return np.stack([np.interp(a,s,r),np.interp(a,s,yy)],-1)
    for i in range(90):
        c=int(np.clip(480+i*4,0,828)); yy=np.arange(ty[c],620.); r=np.maximum.accumulate(np.where(yy<420,W0[np.minimum(yy,459).astype(int),c],0)); r=gaussian_filter(r,3,mode='nearest'); r[0]=0; B[i]=resample(r,yy)
    B=gaussian_filter(B,(1.5,1.5,0),mode='nearest'); B[:,0,0]=0
    # round the rump, axis x=700; angle 0 = backwards; the thighs count too
    S=np.array(HIND,float); f=PC(S[:,0],S[:,1:],axis=0); tt,yy_=np.meshgrid(np.linspace(-np.pi,np.pi,300),np.linspace(251,470,300)); q=f(yy_); cc,ss=np.cos(tt),np.sin(tt); rr=(np.abs(cc)**2.2+np.abs(ss)**2.2)**(-1/2.2); hx=(q[...,1]-q[...,0])/2; bx,bl,by=(x,l,y); x=np.r_[bx.ravel(),((q[...,0]+q[...,1])/2-(hx+2)*rr*cc).ravel()]; l=np.r_[bl.ravel(),(q[...,3]+(q[...,2]+2)*rr*ss).ravel()]; y=np.r_[by.ravel(),yy_.ravel()]; k_=l>=0; x,l,y=x[k_],l[k_],y[k_]
    th=np.arctan2(l,x-700).ravel(); r=np.hypot(l,x-700).ravel(); yr=y.ravel(); n=73; C=np.zeros((n,len(a),2))
    for i in range(n):
        s=np.abs(th-np.pi*i/(n-1))<.05; e=np.zeros(460); np.maximum.at(e,np.clip(np.rint(yr[s]),0,459).astype(int),r[s]); y0=171; yy=np.arange(y0,620.); q=np.maximum.accumulate(np.where(yy<455,e[np.minimum(yy,459).astype(int)],0)); q=gaussian_filter(q,3,mode='nearest'); q[0]=0; C[i]=resample(q,yy)
    C=gaussian_filter(C,(1.5,2,0),mode='nearest'); C[:,0,0]=0
    # rings round neck and chest; angle 0 = forwards
    x,l,y=bx,bl,by; yr=y.ravel()
    cx=lambda y:np.interp(y,[30,60,100,150,200,250,330,460],[296,312,340,362,382,398,408,408]); th=np.arctan2(l,cx(y)-x).ravel(); r=np.hypot(l,cx(y)-x).ravel(); R=np.zeros((48,64)); np.maximum.at(R,(np.clip(np.rint(th/np.pi*47),0,47).astype(int),np.clip(np.rint(yr/7),0,63).astype(int)),r); m=R>0; ix=distance_transform_edt(~m,return_distances=False,return_indices=True); R=np.where(m,R,R[ix[0],ix[1]]); low=54; R[:,low:]=R[:,low-1:low]; R=gaussian_filter(R,(1.,1.2),mode='nearest')
    _T=dict(W=W0,B=B,C=C,R=R,cx=cx,a=a); return _T
def lat(x,y): return map_coordinates(tables()['W'],[np.asarray(y,float),np.asarray(x,float)],order=1,mode='nearest')
def look(T,i,a): a=np.asarray(a,float)/2; return [map_coordinates(T[...,k],[i,a],order=1,mode='nearest') for k in(0,1)]
def bar(x,a,o=0.):
    """x along the horse, a = way over the back from the middle line downwards, o = distance from the body"""
    x,a,o=np.broadcast_arrays(*(np.asarray(q,float) for q in(x,a,o))); B=tables()['B']; i=(x-480)/4; l,y=look(B,i,a); l2,y2=look(B,i,a+4); dl,dy=l2-l,y2-y; n=np.hypot(dl,dy)+1e-6; return H(x,l+o*dy/n,y-o*dl/n)
def arcat(x,yt):
    """way over the back at which height yt is reached"""
    B=tables()['B']; a=tables()['a']; i=np.clip(np.rint((np.atleast_1d(x)-480)/4),0,89).astype(int); return np.array([np.interp(q,np.maximum.accumulate(B[k,:,1]+np.arange(len(a))*1e-4),a) for k,q in zip(i,np.broadcast_to(yt,i.shape))])
def ring(th,y,o=0.):
    T=tables(); th,y,o=np.broadcast_arrays(*(np.asarray(q,float) for q in(th,y,o)))
    if th.ndim==0: return ring(th[None],y[None],o[None])[0]
    r=map_coordinates(T['R'],[np.abs(th)/np.pi*47,y/7],order=1,mode='nearest')+o; return H(T['cx'](y)-r*np.cos(th),r*np.sin(th),y)
def ribbon(C,N,w,th,seed,tone=1.,bone='hHead',n=260,rings=True,name='strap',col=None):
    C=spline(np.asarray(C,float),max(10,int(n*ek.Q))); N=np.asarray(N,float); N=np.stack([np.interp(np.linspace(0,1,len(C)),np.linspace(0,1,len(N)),N[:,k]) for k in range(3)],-1) if N.ndim==2 else np.broadcast_to(N,C.shape); T=nrm(np.gradient(C,axis=0)); S=nrm(np.cross(T,N)); N=np.cross(S,T); u=np.linspace(-1,1,max(8,int(26*ek.Q))); P=C[:,None]+S[:,None]*(u*w/2*HS)[None,:,None]; e=(1-np.abs(u))*w/2; d=(.5*sst(2.,1.,e)-.35*g_(e-2.4,.5))*HS*.6; p=sheet(P,th*HS,np.broadcast_to(d,P.shape[:2]),bone=bone,name=name); 
    if ((p.v[:len(C)*len(u)].reshape(len(C),len(u),3)-P)*N[:,None]).sum()<0: p=sheet(P,th*HS,np.broadcast_to(d,P.shape[:2]),flip=True,bone=bone,name=name)
    return lea(p,seed,tone)
def locks(C,r,up,m=7,col='#1b1714',seed=0,name='mane',tone=.35,flat=.38):
    """many tapering strands at once: C[N,n,3]"""
    N,n=C.shape[:2]; T=nrm(np.gradient(C,axis=1)); U=np.broadcast_to(np.asarray(up,float),(N,3))[:,None]; S=nrm(np.cross(T,U)); U=np.cross(S,T); a=np.arange(m)*2*np.pi/m; t=np.linspace(0,1,n); rr=np.asarray(r)[:,None]*np.interp(t,[0,.12,.55,.85,1],[.55,1,.9,.5,.04]); V=C[:,:,None]+(S[:,:,None]*np.cos(a)[None,None,:,None]+U[:,:,None]*(np.sin(a)*flat)[None,None,:,None])*rr[:,:,None,None]; f=np.concatenate([grid_f(n,m,False,True,o=i*n*m) for i in range(N)]); p=Part(V.reshape(-1,3),f,hexc(col),.55,0.,bone='hHead',name=name)
    k=p.normals(); 
    if (k*(V-C[:,:,None]).reshape(-1,3)).sum()<0: p.f=p.f[:,::-1]
    rg=np.random.default_rng(seed); g=np.repeat(1+tone*rg.normal(size=N).clip(-1.6,1.8),n*m)*np.tile(np.repeat(np.interp(t,[0,.3,1],[.7,1.,1.25]),m),N); p.col=np.broadcast_to(hexc(col),p.v.shape)*g[:,None].clip(.3); p.rough[:]=.55; p.mat='hair'; return p
COAT,BLK=hexc('#4a2c1c'),hexc('#1d1714')
def coat(p,seed,dark):
    n=p.normals(); h=noise(p.v*[1,1,.35],170,seed)*.0005; p.v=p.v+n*h[:,None]; k=sst(-.25,.25,dark+.25*fbm(p.v,9,4,seed))[:,None]; p.col=lerp(COAT,BLK,k)*(1+.22*fbm(p.v,14,4,seed+1)+.10*noise(p.v*[1,1,.3],220,seed+2))[:,None]; p.rough=.62+.08*fbm(p.v,30,3,seed); p.metal[:]=0; p.mat='coat'; return p
def fade_(p,k=.3,s=0): from foot import fade; fade(p,k,s)
# ---------------------------------------------------------------- the animal
def body():
    t,v=grid(760,1300,-np.pi,np.pi,0,len(BODY)-1,wrap=True); x,l,y=loft(BODY,t,v); p=sheet(H(x,l,y),4*HS,wu=True,c=H(560,0,290),bone='hSpine',name='coat'); 
    k=len(p.v)//2; p.v=p.v[:k]; p.f=p.f[(p.f<k).all(1)]; [setattr(p,q,getattr(p,q)[:k]) for q in('col','rough','metal','team','glow')]
    px_,lx,yy=iH(p.v); n=p.normals(); mus=(3.5*np.exp(-(((px_-455)/26)**2+((yy-352)/34)**2))-2.5*g_(px_-492-.15*(yy-350),9)*sst(300,340,yy)+2*np.sin(px_*.16)*sst(500,530,px_)*sst(610,560,px_)*g_(yy-340,45))*(np.abs(lx)>25); p.v=p.v+n*(mus*HS)[:,None]; coat(p,3,sst(330,400,yy)*.25-.3); p.wfun=lambda P:trunkW(P,True); add(p)
FORE=[(330,398,480,32,50),(360,400,472,29,48),(385,402,464,25,45),(410,407,460,22.5,43.5),(430,413,459,19,43),(450,418,459,17.5,43),(468,419,460.5,19.5,43),(482,420,460,19,43),(497,425,459,15.5,43),(515,430,459,13,43),(535,432.5,460,12.5,43),(550,433,463,14.5,43),(562,431,465,17,43),(574,427,463,16.5,43),(586,422,459,17,43),(599,417,459,19.5,43)]
HIND=[(250,690,812,40,46),(300,692,824,44,48),(340,702,829,42,50),(380,722,830,36,51),(410,745,830,29,51),(435,762,829,24,50),(455,776,829,21.5,50),(472,787,830,20.5,50),(488,795.5,830,18.5,50),(505,799.5,830,16,50),(525,802,832,14,50),(542,803,835,14.5,50),(557,801,837,17.5,50),(570,799,835,17,50),(583,793,831,17.5,50),(600,789,831,20,50)]
def legs():
    for nm,S,hoof in (('F',FORE,(599,417,459,403,457,19.5,25.5,43)),('H',HIND,(600,789,830,777,830,20,26,50))):
        S=np.array(S,float); f=PC(S[:,0],S[:,1:],axis=0); t,v=grid(420,1000,-np.pi,np.pi,wrap=True); y=lerp(S[0,0],S[-1,0]+2,v); q=f(np.clip(y,S[0,0],S[-1,0])); xc=(q[...,0]+q[...,1])/2; hx=(q[...,1]-q[...,0])/2; e=2.2; c,s=np.cos(t),np.sin(t); r=(np.abs(c)**e+np.abs(s)**e)**(-1/e); d=0*y
        if nm=='F': kn=g_(y-474,13); d+=1.6*kn*g_(t,.75)-1.6*g_(y-456,4)*np.cos(t)*(c>0)-1.4*g_(y-492,4)*(c>0)*c+1.7*g_(np.abs(t)-2.05,.22)*sst(495,515,y)*sst(552,535,y)-1.6*g_(np.abs(t)-1.65,.2)*sst(495,515,y)*sst(552,535,y)+2.2*g_(np.abs(t)-1.2,.35)*g_(y-415,24)-1.8*g_(np.abs(t)-1.75,.2)*g_(y-425,26)
        else: d+=2.4*g_(np.abs(t)-3.1,.35)*g_(y-466,14)-3.*g_(np.abs(t)-2.2,.35)*g_(y-448,24)+1.7*g_(np.abs(t)-2.05,.22)*sst(500,515,y)*sst(550,535,y)-1.6*g_(np.abs(t)-1.65,.2)*sst(498,515,y)*sst(550,535,y)+1.4*g_(t,.6)*g_(y-486,12)
        P=H(xc-(hx+d)*r*c,q[...,3]+(q[...,2]+d)*r*s,y); p=sheet(P,3*HS,wu=True,c=H(xc.mean(),q[0,0,3],470),bone='hForeL',name='coat'); k=len(p.v)//2; p.v=p.v[:k]; p.f=p.f[(p.f<k).all(1)]; [setattr(p,a_,getattr(p,a_)[:k]) for a_ in('col','rough','metal','team','glow')]; yy=iH(p.v)[2]; coat(p,20 if nm=='F' else 30,sst(395,470,yy)*1.4-.6); p.wfun=legW(nm); both(p)
        y0,a0,a1,b0,b1,w0,w1,lc=hoof; t,v=grid(300,150,-np.pi,np.pi,wrap=True); c,s=np.cos(t),np.sin(t); r=(np.abs(c)**2.3+np.abs(s)**2.3)**(-1/2.3); sl=v; xa,xb=lerp(a0,b0,sl)-1.5,lerp(a1,b1,sl)+1; yt=y0-3+4*(1-c)/2; y=lerp(yt,G0,v); P=H((xa+xb)/2-(xb-xa)/2*r*c,lc+lerp(w0,w1,v)*r*s*(1+.0*c),y); p=sheet(P,4*HS,(1.*g_(v-.05,.06)+.22*np.sin(v*23+np.sin(t*3)+1.5*np.sin(v*9))+.3*np.sin(t*60)*v)*HS*.7,wu=True,c=H((b0+b1)/2,lc,610),bone='hoof'+nm+'L',name='hoof'); lea(p,40,.95,hexc('#5a4a3b')); p.rough[:]=.6; both(p)
        u,a=grid(60,200,0,1,0,2*np.pi); p=Part(H((b0+b1)/2+(b1-b0)/2*u*np.cos(a),lc+w1*u*np.sin(a),G0-1+0*u).reshape(-1,3),grid_f(*u.shape),hexc('#2a231d'),.8,bone='hoof'+nm+'L',name='hoof').orient()
        p.f=p.f[:,::-1] if p.normals()[:,2].mean()>0 else p.f; p.mat='leather'; both(p)
        rg=np.random.default_rng(5 if nm=='F' else 6); N=240; an=rg.uniform(1.5,np.pi,N)*rg.choice([-1,1],N); y=rg.uniform(538,584,N); q=f(y); hx=(q[:,1]-q[:,0])/2; xc=(q[:,1]+q[:,0])/2; n_=14; tt=np.linspace(0,1,n_)[None]; L=rg.uniform(20,40,N)[:,None]*sst(530,560,y)[:,None].clip(.5); out=(1.5+5*np.sin(np.pi*tt*.8))*rg.uniform(.6,1.2,N)[:,None]; r=np.stack([-np.cos(an),np.sin(an)],-1); yy=y[:,None]+L*tt; Cc=H(xc[:,None]+(hx[:,None]*.93+out)*r[:,:1]+rg.normal(0,2,N)[:,None]*tt,lc+(q[:,2:3]*.93+out*.6)*r[:,1:],np.minimum(yy,G0-4)); U=np.c_[-r[:,0],r[:,1],0*an]; p=locks(Cc,rg.uniform(1.,2.1,N)*HS,U,5,'#201a16',7,'fessel'); p.wfun=legW(nm); both(p)
def headf(t,v,o=0.):
    """surface of the head by angle from the forehead line and station"""
    S=np.asarray(HEAD,float); x,l,y=loft(HEAD,t,v,2.35,.62); 
    # features that need the place in the side view
    a=np.abs(l); side=sst(8,18,a); dx,dy=x-237,y-90; e1=(dx*.86+dy*.5)/9.5; e2=(-dx*.5+dy*.86)/6.; q=np.hypot(e1,e2); d=2.4*np.exp(-((q-1.25)/.38)**2)*side-3.4*sst(1.05,.75,q)*side; d+=2.6*np.exp(-(((x-268)/20)**2+((y-122)/24)**2))*side; crest=np.interp(x,[205,245,262],[128,112,106]); d+=1.8*g_(y-crest,4.)*sst(196,212,x)*sst(262,240,x)*side-1.6*g_(y-crest-11,6)*sst(200,215,x)*sst(255,235,x)*side; d-=2.2*g_(y-crest+15,8)*sst(200,212,x)*sst(235,222,x)*side
    nx,ny=x-181,y-172; r1=nx*.80+ny*.6; r2=-nx*.6+ny*.80; nq=np.hypot(r1/3.6,r2/7.2+.22*(r1/3.6)**2); d+=(2.*np.exp(-((nq-1.3)/.4)**2)-6*sst(1.05,.55,nq))*sst(5,10,a); my=np.interp(x,[188,196,203,210],[200,195.5,189,182]); d-=2.4*g_(y-my,1.5)*sst(213,208,x)*sst(184,190,x); d+=1.5*g_(y-my-6,4)*sst(212,205,x)*sst(184,194,x); return x,l,y,d+o
def headP(t,v,o=0.):
    x,l,y,d=headf(t,v,o); P=H(x,l,y); n=np.nan_to_num(gnormals(P)); c=H(238,0,115); n=n*np.where(((P-c)*n).sum(-1)[...,None].mean()<0,-1,1); return P+n*d[...,None]*HS
def headat(x,y,o=0.):
    """place and normal on the left side of the head for side-view pixels"""
    global _HT
    if '_HT' not in globals():
        from scipy.spatial import cKDTree
        t,v=np.meshgrid(np.linspace(.02,np.pi-.02,360),np.linspace(0,len(HEAD)-1,700),indexing='ij'); a,l,b=loft(HEAD,t,v,2.35,.62); P=H(a,l,b); n=gnormals(P); n=n*np.sign((n[...,1]).sum()); _HT=(cKDTree(np.c_[a.ravel(),b.ravel()]),P.reshape(-1,3),n.reshape(-1,3))
    T,P,N=_HT; d,i=T.query(np.c_[np.atleast_1d(x),np.atleast_1d(y)],k=6); n=nrm(N[i].mean(1)); return P[i].mean(1)+n*o*HS,n
def head():
    B='hHead'; t,v=grid(900,1100,-np.pi,np.pi,0,len(HEAD)-1.001); P=headP(t,v); p=sheet(P,3*HS,c=H(238,0,115),bone=B,name='kopf'); k=len(p.v)//2; p.v=p.v[:k]; p.f=p.f[(p.f<k).all(1)]; [setattr(p,q,getattr(p,q)[:k]) for q in('col','rough','metal','team','glow')]; x,l,y=iH(p.v); q=np.hypot(((x-237)*.86+(y-90)*.5)/9.5,(-(x-237)*.5+(y-90)*.86)/6.)
    n=p.normals(); vein=ridged(p.v,16,2,8); p.v=p.v+n*(.0010*sst(.8,.97,vein)*sst(270,250,x)*sst(196,206,x))[:,None]; coat(p,50,sst(214,190,x)*1.5-.55); eye=sst(1.5,.95,q)*(np.abs(l)>12); p.col=lerp(p.col,BLK*.6,(.85*eye)[:,None]); nq=np.hypot((x-181)/6,(y-172)/8); p.col=p.col*(1-.75*sst(1.,.5,nq)*(np.abs(l)>5))[:,None]
    my=np.interp(x,[188,196,203,210],[200,195.5,189,182]); jaw=lambda P:(lambda x,l,y:(lambda j:{'hJaw':j,'hHead':1-j})(sst(-1,3,y-np.interp(x,[188,196,203,210,240,275],[200,195.5,189,182,158,140]))*sst(285,262,x)))(*iH(P)); p.wfun=jaw; add(p)
    c,n=headat(237,90,-4.6); g=ek.G(c[0]-.045,c[0]+.045,.0015); g.add(g.ball(c[0])-7.*HS); e=g.mesh(bone=B,name='auge'); e.col[:]=hexc('#120c08'); d_=nrm(e.v-c[0])@nrm(n[0]+A(.25,0,.05)); e.col=lerp(e.col,hexc('#4a2a14'),(sst(.62,.80,d_)*sst(.985,.95,d_))[:,None]*.8); e.rough[:]=.08; e.mat='eye'; both(e)
    # ears
    u,v=grid(150,260,-1,1); w=crv(v,[0,.15,.4,.7,.9,1],[7.5,9.,10.,7.,3.,.3]); ax=np.stack([lerp(265,250.5,v)+4*np.sin(v*np.pi)*.6,lerp(22,25,v)+3*np.sin(np.pi*v),lerp(47,5,v)],-1); curl=1.25*(1-v*.55); ang=u*curl*1.25; f=nrm(A(.80,.60,.12)); s=nrm(np.cross(A(.1,.05,1.),f)); rr=(w/np.maximum(np.sin(np.minimum(curl*1.25,1.45)),.3)); P=H(ax[...,0],ax[...,1],ax[...,2])+(s*(np.sin(ang)*rr)[...,None]-f*((np.cos(ang)-.35)*rr*.75)[...,None])*HS; p=sheet(P,2.6*HS,c=H(265,22,30)+f*.05,bone='earL',name='ohr'); coat(p,60,-.1+0*p.v[:,0]); k=len(p.v)//2; inn=(p.normals()@f>.25); p.col=lerp(p.col,BLK*.9,(.7*inn)[:,None]); p.wfun=lambda P:(lambda k:{'earL':k,'hHead':1-k})(sst(52,40,iH(P)[2])); both(p)
def chanfron():
    # steel plate over the face: angle limits along the head, with the lobe over the eye
    t,v=grid(520,900,-1,1,1.35,8.62); lim=np.interp(v,[1.35,1.7,2.1,2.5,2.72,2.9,3.15,3.6,4.2,6,7.6,8.1,8.62],[.10,.50,.95,1.36,1.40,1.18,.80,.74,.74,.72,.70,.50,.03]); P=headP(t*lim,v,3.2+2.2*g_(t*lim,.09)+3.*sst(2.4,2.8,v)*sst(3.3,3.0,v)*sst(.8,1.3,np.abs(t*lim))); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/HS; p=sheet(P,2.6*HS,(.9*sst(2.6,1.8,e)-.5*g_(e-3.3,.6))*HS,c=H(238,0,115),bone='hHead',name='stirn'); add(st(p,70,1.15)); Q=np.array([H(*[np.asarray(a).ravel()[0] for a in loft(HEAD,A(0.),A(vv),2.35)])for vv in(1.75,8.15)])+A(.7,0,.7)*5.5*HS; add(studs(Q,nrm(np.array([A(.7,0,.7)]*2)),4.6,'hHead',71,iron))
def bridle():
    B='hHead'
    for k,(pts,w) in enumerate((([(281,34),(279,54),(274,72),(262,98),(247,124),(233,146),(223,160)],8.5),([(274,72),(281,92),(285,116),(283,138),(276,150)],7),([(246,50),(258,62),(274,72)],7),([(200,132),(212,142),(226,152)],7))):
        pts=np.array(pts,float); C,N=headat(pts[:,0],pts[:,1],2.2+.5*k)
        if k==0: C=np.r_[H(278,0,24)[None],H(280,16,27)[None],C]; N=np.r_[A(0,0,1)[None],nrm(A(0,.7,1))[None],N]
        if k==1: C=np.r_[C,H(272,0,156)[None]]; N=np.r_[N,A(0,0,-1)[None]]
        both(ribbon(C,N,w,2.2,80+k,1.25,B))
    for k,(x,y,w,h) in enumerate(((277,71,11,12),(279,90,8,11),(264,95,9,11),(243,130,9,11),(226,154,8,9))): c,n=headat(x,y,4.4); n=n[0]; dv=nrm(A(.55,0,1.) if k!=1 else A(0,0,1)); up=nrm(dv-n*(dv@n)); [both(q) for q in buckle(c[0],np.cross(up,n),up,n,w*R_,h*R_,1.5*R_,B,85+k)]
    c,n=headat(219,171,4.); a=np.linspace(0,2*np.pi,40); x=A(1,0,0); z=nrm(np.cross(x,n[0])); x=np.cross(n[0],z); q=tube(c[0]+(x*np.cos(a)[:,None]+z*np.sin(a)[:,None])*9.5*HS,1.5*HS,160,12,raw=False,bone=B,name='ring'); both(st(q,95,.6)); add(st(tube(np.stack([H(212,-20,176),H(208,0,179),H(212,20,176)]),1.6*HS,60,10,bone=B,name='ring'),96,.55))
def hair():
    rg=np.random.default_rng(11); n=20; tt=np.linspace(0,1,n)[None]
    for s_,N in((1,420),(-1,340)):
        s=np.sort(rg.uniform(.0,1,N)); cx,cy=np.interp(s,np.linspace(0,1,7),[264,300,345,395,440,474,500]),np.interp(s,np.linspace(0,1,7),[30,30,47,80,117,142,160]); L=rg.uniform(34,62,N)*np.interp(s,[0,.1,.8,1],[.8,1,1,.55]); an=rg.normal(.95,.13,N); hx=cx[:,None]+(np.cos(an)*L)[:,None]*tt; hy=cy[:,None]-7*np.sin(np.pi*np.minimum(tt*3,1))*(1-tt)+(np.sin(an)*L)[:,None]*tt**1.15; l=np.maximum(lat(hx,hy)*sst(0,.32,tt),0)+rg.uniform(6,13,N)[:,None]*sst(0,.25,tt)+3*np.sin(tt*np.pi*2+rg.uniform(0,6,N)[:,None])*tt; p=locks(H(hx,s_*l,hy),rg.uniform(2.,5.,N)*HS,A(0,s_,.25),7,'#1b1714',12+s_,'mane'); p.wfun=lambda P:trunkW(P); add(p)
    N=26; hx=lerp(258,234,tt)+rg.normal(0,2,N)[:,None]; hy=26+rg.uniform(20,34,N)[:,None]*tt**1.3-5*np.sin(np.pi*tt); p=locks(H(hx-4,rg.uniform(-14,14,N)[:,None]*(1+.4*tt),hy-3),rg.uniform(3,5,N)*HS,A(.7,0,.7),7,'#1b1714',13,'mane'); p.bone='hHead'; add(p)
    N=520; n=34; tt=np.linspace(0,1,n)[None]; end=rg.uniform(400,572,N); y=212+(end-212)[:,None]*tt; yy=[205,222,240,300,400,480,540,575]; cx=np.interp(y,yy,[818,834,845,853,861,863,865,866]); wl=np.interp(y,yy,[8,12,19,28,36,35,24,8]); wx=np.interp(y,yy,[6,8,12,19,23,22,15,6]); r=np.sqrt(rg.uniform(0,1,N))[:,None]; a=rg.uniform(0,2*np.pi,N)[:,None]; wob=rg.uniform(0,6,N)[:,None]; hx=cx+wx*r*np.cos(a)+2.*np.sin(y*.035+wob); l=wl*r*np.sin(a)+2.2*np.sin(y*.04+wob*2); p=locks(H(hx,l,y),rg.uniform(2.6,6,N)*HS,np.c_[-np.cos(a),np.sin(a),0*a],7,'#1a1613',14,'tail'); p.wfun=lambda P:(lambda y:(lambda k:{'tail1':1-k,'tail2':k})(sst(300,420,y)))(iH(P)[2]); add(p)
# ---------------------------------------------------------------- feather armour of neck and chest
def barding():
    qs=ek.Q; rg=np.random.default_rng(21); L=[]
    yr=np.arange(36,368,30.); bott=lambda th:np.interp(np.abs(th),[0,.35,.8,1.3,1.9,2.5,3.1],[438,418,392,372,338,300,262]); T=tables()
    ek.Q=qs*.62
    for k,y0 in enumerate(yr[::-1]):
        ths=np.linspace(0,np.pi,400); Pp=ring(ths,y0+0*ths,0); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pp,axis=0),axis=1))]/HS; n=int(s[-1]/23); pos=(np.arange(n)+(.5 if k%2 else 0.))*23.
        for i,a in enumerate(pos):
            th=np.interp(a,s,ths); x=T['cx'](y0)-map_coordinates(T['R'],[[th/np.pi*47],[y0/7]],order=1)[0]*np.cos(th)
            if x>502-.10*max(y0-160,0) or th>2.98: continue
            if y0<150 and th<np.interp(y0,[30,60,100,150],[1.25,1.0,.75,.45]): continue      # bare throat
            ln=rg.uniform(54,64)*np.interp(y0,[36,120,340],[.78,.95,1.08]); y1=min(y0+ln,bott(th)+6); 
            if y1-y0<34: continue
            for s_ in((1,) if th<.02 else(1,-1)):
                j=rg.uniform(-.02,.02); lay=9.5; xr=T['cx'](y1)-map_coordinates(T['R'],[ths/np.pi*47,0*ths+y1/7],order=1)*np.cos(ths); t1_=th if th<.42 else np.interp(x+.30*(y1-y0),np.maximum.accumulate(xr),ths); t1_=lerp(th,t1_,float(sst(.42,.9,th))); a_=ring(s_*th,y0,lay-6.5)[()]; b_=ring(s_*(t1_+j),y1,lay+rg.uniform(-.8,1.4))[()]; c_=H(T['cx']((y0+y1)/2),0,(y0+y1)/2); inv=lambda q:(q[0]/K_+668,q[1]/K_,890-q[2]/K_); q=arm.blade(inv(a_),inv(b_),rg.uniform(33,40)*HS/K_,5.,3000+k*60+i*2+(s_<0),rg.uniform(.9,1.1),0.,bone='neck1',cen=inv(c_),spitz=1.); q.name='feather'; q.row=8.+rg.uniform(-3,7); q.wfun=(lambda w:lambda P:{n:np.full(len(P),float(v[0])) for n,v in w.items()})(trunkW(((a_+b_)/2)[None])); L.append(q)
    ek.Q=qs; add(*L); print('horse feathers',len(L))
    # collar plate in front of the chest
    t,v=grid(520,200,-1.,1.); th=t*1.25; a=np.abs(t); y=lerp(np.interp(a,[0,.06,.2,.5,1],[246,236,222,206,176]),np.interp(a,[0,.1,.5,1],[268,262,240,196]),v); P=ring(th,y,12.5+3*np.sin(np.pi*v)); lu,lv=bdist(P); e=np.minimum(np.minimum(lv,lv[:,-1:]-lv),np.minimum(lu,lu[-1:]-lu))/HS; p=sheet(P,3*HS,(.9*sst(2.8,2.,e)-.5*g_(e-3.6,.6))*HS,c=H(400,0,240),bone='neck1',name='stirn'); st(p,90,1.05); p.wfun=lambda P:trunkW(P); add(p); q=studs(ring(A(0.,.55,-.55,1.1,-1.1),A(259.,238,238,206,206),17.),nrm(ring(A(0.,.55,-.55,1.1,-1.1),A(259.,238,238,206,206),17.)-H(400,0,240)),4.2,'neck1',92,iron); q.wfun=lambda P:trunkW(P); add(q)
K_=1.92/868
# ---------------------------------------------------------------- cloth over the rump
def decke():
    T=tables(); C=T['C']; a_=T['a']; u,v=grid(900,900); hem=lambda x:np.interp(x,[590,640,700,750,800,830],[490,480,462,446,436,452]); th=lerp(.0,np.pi,u); y=0*u+300; r=0*u+100
    thk=np.linspace(0,np.pi,len(C)); hyk=455.; endk=np.array([np.interp(hyk,np.maximum.accumulate(C[k,:,1]+np.arange(len(a_))*1e-4),a_) for k in range(len(C))]); xk=700+C[:,:,0]*np.cos(thk)[:,None]; t1a=np.full(len(a_),np.pi)
    for k in range(len(a_)):
        z=np.nonzero(xk[:,k]<600)[0]
        if len(z): m=z[0]; t1a[k]=np.interp(-600,[-xk[m-1,k],-xk[m,k]],[thk[m-1],thk[m]]) if m else 0
    t1a=gaussian_filter(t1a,2.)
    for it in range(9):
        op=np.interp(y,[215,221,232,250,300,360,480],[0,3.,13,20,27,33,37]); t0=np.arcsin(np.clip(op/np.maximum(r,1.),0,1)); a=v*(map_coordinates(endk,[th/np.pi*(len(C)-1)],order=1,mode='nearest')); t1=np.interp(a,a_,t1a); th=.5*th+.5*lerp(t0,t1,u); x=700+r*np.cos(th); hb=hem(x)+rag(u*150+5,1.,1.5); i=th/np.pi*(len(C)-1); a=v*(map_coordinates(endk,[i],order=1,mode='nearest')+hb-hyk); r,y=look(C,i,a)
    x=700+r*np.cos(th); wv=sst(232,420,y); fo=(5.5*np.cos(th*13+.9*np.sin(y*.013)+.6)+2.4*np.cos(th*31+y*.01)+1.2*np.sin(th*57))*wv+1.0*fbm(np.stack([x*.02,r*np.sin(th)*.02,y*.02],-1).reshape(-1,3),1.,3,8).reshape(x.shape)*2; r2=r+5+fo+4*wv; P=H(700+r2*np.cos(th),r2*np.sin(th),y-5*sst(60,0,a)); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),9e9)/HS; p=sheet(P,2.6*HS,(.9*sst(3.2,2.2,e)-.5*g_(e-4.,.7))*sst(180,215,y)*HS,c=H(700,0,330),bone='hHips',name='decke'); blue(p,120,sst(hb-42,hb-6,y)); p.wfun=lambda P:(lambda x,l,y:(lambda c:{'clothL':c,'hHips':(1-c)*sst(610,690,x),'hSpine':(1-c)*(1-sst(610,690,x))})(.9*sst(225,330,y)))(*iH(P)); both(p)
    xs=np.linspace(686,818,24); S=np.array([(x_,0,PC(np.array(BODY)[:,0],np.array(BODY)[:,1])(x_)-7.5) for x_ in xs]); q=ribbon(H(*S.T),A(0,0,1),10,2.,121,1.1,'hHips'); add(q)
# ---------------------------------------------------------------- saddle
def flap(x0,x1,yb,o,seed,tone,n=(360,420),front=26,back=40,name='sattel',bul=0.):
    u,v=grid(*n); x=lerp(x0,x1,u); full=arcat(np.linspace(x0,x1,60),yb); A1=np.interp(x,np.linspace(x0,x1,60),full); df,db=(x-x0),(x1-x); cr=lambda d,r:r*(1-np.sqrt(np.clip(1-(1-np.clip(d/r,0,1))**2,0,1))); A1=A1-cr(df,front)-cr(db,back); P=bar(x,v*A1,o+bul*np.sin(np.pi*u)*sst(.2,.6,v)); lu,lv=bdist(P); e=np.minimum(np.minimum(lu,lu[-1:]-lu),lv[:,-1:]-lv)/HS; st_=np.sin((np.where(np.minimum(lu,lu[-1:]-lu)<lv[:,-1:]-lv,lv,lu))/HS*1.7); p=sheet(P,3.2*HS,(1.*sst(3.6,2.6,e)-.7*g_(e-4.2,.7)+.55*sst(.0,.5,st_)*g_(e-7.,.8))*HS,c=H((x0+x1)/2,0,300),bone='hSpine',name=name); return lea(p,seed,tone)
def saddle():
    both(flap(504,600,291,4.,130,.95,front=24,back=10),flap(507,687,250,8.5,131,1.1,front=26,back=62),flap(538,640,231,16.5,132,1.35,front=30,back=30,bul=2.),flap(600,672,224,13.,133,1.15,front=8,back=36))
    # seat
    x_,u=grid(420,460,520,674,-1,1); yc=np.interp(x_,np.linspace(520,674,12),PC([520,542,560,590,615,632,648,660,668,674],[158,160,166,172,168,160,148,140,146,170])(np.linspace(520,674,12))); hw=crv(x_,[520,545,590,625,650,674],[26,40,58,64,62,58]); low=np.interp(x_,[520,560,640,674],[196,199,199,196]); y=yc+(low-yc)*np.abs(u)**np.interp(x_,[520,590,640,660,674],[2.2,2.6,2.6,2.2,2.]); P=H(x_,hw*np.sign(u)*np.abs(u)**.8,y); p=sheet(P,4*HS,(.9*fbm(P.reshape(-1,3),22,3,9).reshape(u.shape))*HS*.6,c=H(595,0,260),bone='hSpine',name='sattel'); add(lea(p,134,1.4))
    g=ek.G(H(700,-90,230),H(490,90,104),.0032); c=lambda x,l,y:H(x,l,y); 
    for s in(1,-1):
        g.add(g.cap(c(527,8*s,148),c(526,36*s,172),14*HS,15*HS),.02); g.add(g.cap(c(526,36*s,172),c(528,52*s,200),15*HS,9*HS),.015)
        an=np.linspace(0,1,7)
        Cq=[c(667-8*a**1.5-10*a*a,s*66*np.sin(a*np.pi/2),139+44*(1-np.cos(a*np.pi/2))+6*a*a) for a in an]
        for a,b in zip(Cq[:-1],Cq[1:]): g.add(g.cap(a,b,7.5*HS),.006)
    g.add(g.cap(c(520,0,148),c(518,0,126),7*HS,6.5*HS),.02); g.add(g.ell(c(513,0,121),(12*HS,11*HS,5.5*HS),rot('y',-14)),.012); p=g.mesh(bone='hSpine',name='knauf'); lea(p,135,1.25); add(p)
    # girth with buckle, stirrup strap and iron
    a=np.linspace(40,330,16); l_=arcat(537,392.)[0]; way=np.linspace(arcat(541,236)[0],l_,12); xs=np.interp(way,[way[0],way[-1]],[543,522]); C=bar(xs,way,13.); ly=iH(C); C[:,1]=np.where(ly[2]>330,np.minimum(C[:,1],(lat(ly[0],np.minimum(ly[2],385))+4)*HS),C[:,1]); C=np.r_[C,H(520,30,402)[None],H(520,0,403)[None]]; N=nrm(np.c_[0*C[:,0],np.maximum(C[:,1],0),np.r_[0*C[:-2,2],-.5,-1]]); both(ribbon(C,N,15,2.4,140,1.05,'hSpine',360)); c_=C[5]+A(0,1,0)*3*HS; [both(q) for q in buckle(c_,A(1,0,0),nrm(A(-.12,0,1)),A(0,1,0),19*R_,24*R_,2.*R_,'hSpine',141)]
STX,STL,STY=572.,109.,398.       # stirrup: middle of the tread
def stirrup():
    way=np.linspace(arcat(578,214)[0],arcat(578,300)[0],8); C=bar(np.full(8,578.),way,15.); C=np.r_[C,H(576,lerp(iH(C[-1])[1],STL,.6),335)[None],H(STX,STL,352)[None]]; N=np.tile(A(.0,1,.12),(len(C),1)); w=one('hSpine'); p=ribbon(C,N,13,2.4,145,1.35,'hSpine',360); p.wfun=w; both(p); q=buckle(C[-2]+A(0,2.5,0)*HS,A(1,0,0),A(0,0,1),A(0,1,0),15*R_,9*R_,1.6*R_,'hSpine',146); both(*q)
    f=nrm(A(np.cos(.2),np.sin(.2),0)); s=A(-f[1],f[0],0); o=H(STX,STL,STY); Q=[o+(s*a+A(0,0,1)*b)*HS for a,b in((-25,0),(-24.5,14),(-20,34),(-10,46),(0,49),(10,46),(20,34),(24.5,14),(25,0))]; p=tube(Q,lambda t:np.interp(t,[0,.2,.5,.8,1],[3.6,3.,2.6,3.,3.6])*HS,220,14,flat=1.35,up=f,bone='hSpine',name='buegel'); both(st(p,147,.55)); u,v=grid(120,60,-1,1,-1,1); P=o+(s*(u*26)[...,None]+f*(v*12*(1-.12*u*u))[...,None]+A(0,0,1)*(0*u)[...,None])*HS; both(st(sheet(P,6*HS,(.8*np.sin(v*26))*HS*.6*sst(.95,.8,np.abs(v)),c=o-A(0,0,.1),bone='hSpine',name='buegel'),148,.5))
def reins(hand):
    """from the bit ring to the left hand; both ends follow their joint"""
    for s in(1,-1):
        c,n=headat(222,181,3.); a=c[0]*[1,s,1]; b=np.asarray(hand,float); C=[a,lerp(a,b,.12)+A(-.01,s*.03,-.10),H(330,s*60,215 if s>0 else 208),H(400,s*78,172 if s>0 else 165),H(470,s*62,118 if s>0 else 108),b+A(.05,.0,.02),b-A(.02,0,.05)]
        p=ribbon(C,A(0,s,.35),6.5,2.2,150+s,1.3,'hHead',420,name='strap'); L=nrm(b-a); d=np.linalg.norm(b-a); p.wfun=(lambda a,L,d:lambda P:(lambda k:{'hHead':1-k,'hSpine':k*k,'neck1':k*(1-k)})(np.clip((P-a)@L/d,0,1)))(a,L,d); add(p); [add(q) for q in buckle(C[1],A(1,0,0),A(0,0,1),A(0,s,0),8*R_,10*R_,1.4*R_,'hHead',152)] if 0 else None
def masks(raw,fg,bl,box):
    from PIL import Image,ImageDraw
    def poly(*Q):
        im=Image.new('L',(1672,941),0); d=ImageDraw.Draw(im); [d.polygon(q,fill=255) for q in Q]; return np.asarray(im)>0
    lum=raw.mean(2); neck=poly([(300,62),(330,78),(360,105),(395,135),(430,160),(470,180),(493,190),(497,300),(450,350),(395,398),(352,450),(312,330),(320,240),(302,160)],[(985,280),(1025,215),(1130,215),(1170,280),(1165,380),(1077,442),(985,380)],[(1355,100),(1400,60),(1448,100),(1452,150),(1350,150)],[(450,690),(720,690),(720,735),(450,742)],[(450,815),(720,820),(720,875),(450,870)]); sad=poly([(497,110),(690,110),(690,255),(604,296),(604,410),(500,410),(497,190)],[(730,640),(965,640),(965,920),(730,920)],[(965,160),(1000,160),(985,280),(960,280)],[(1290,120),(1516,120),(1516,290),(1480,200),(1330,200),(1290,290)]); face=poly([(162,165),(162,150),(232,40),(247,34),(262,70),(264,88),(222,92),(192,150)],[(1034,85),(1077,33),(1118,85),(1095,155),(1077,162),(1060,155)],[(293,740),(420,735),(420,825),(293,820)]); hf=poly([(355,592),(465,592),(465,628),(355,628)],[(705,592),(845,592),(845,628),(705,628)],[(1000,596),(1150,596),(1150,628),(1000,628)],[(1320,596),(1490,596),(1490,628),(1320,628)])
    warm=(raw[...,0]>raw[...,2]*1.12); tail=poly([(832,190),(900,190),(900,580),(832,580)],[(1365,215),(1440,215),(1445,580),(1360,580)],[(1125,735),(1340,735),(1340,830),(1125,830)]); mane=poly([(275,25),(340,20),(505,140),(495,175),(430,150),(330,70)],[(440,740),(725,745),(725,810),(440,815)])
    base=fg&~bl; co=base&~neck&~sad&~face&~tail&~mane&~hf; return {'blue':fg&bl,'steel':base&neck&(lum>.17),'stirn':base&face&(lum>.27),'sattel':base&sad,'coat':co&~poly([(985,150),(1170,150),(1170,215),(985,215)]),'hair':base&(tail|mane)&(lum<.33),'huf':base&hf,'alles':fg}
KL={'feather':'steel','decke':'blue','sattel':'sattel','coat':'coat','kopf':'coat','ohr':'coat','stirn':'stirn','mane':'hair','tail':'hair','hoof':'huf','fessel':'coat','strap':'sattel'}
def top_(x): return np.interp(x,[166,275,500,688,828,885],[295,430,735,960,1165,1335])
def cfg():
    import blau; blau.CFG.clear(); blau.CFG.update(bl=(.02,.20),rel=dict(coat=.28,kopf=.45,decke=.45,sattel=.6),sheet='/root/w/horse.png',art='horse',KS=HS,ground=G0,wide=True,masks=masks,klass=lambda p:KL.get(p.name,'sattel'),skip=('feather','ring','buckle','rivets','auge','buegel','strap'),views=[('f',A(0,1,0),A(1,0,0),1077.,('feather','kopf','ohr','stirn','coat','hoof')),('s',A(-1,0,0),A(0,1,0),X0,None),('r',A(-1,0,0),A(0,-1,0),X0,None),('b',A(0,-1,0),A(-1,0,0),1402.,('decke','tail','coat','hoof','mane')),('t',None,A(0,0,1),0.,('decke','sattel','mane','stirn','feather'))],topf=lambda v:(top_(iH(v)[0]),778+iH(v)[1]*1.17)); blau.BLUEP=('decke',); return blau
def make(q=1.,only=None,fitted=True,weapon=True,hand=None):
    ek.Q=q; parts.clear(); F_=dict(body=body,legs=legs,head=head,chanfron=chanfron,bridle=bridle,hair=hair,barding=barding,decke=decke,saddle=saddle,stirrup=stirrup)
    for k,f in F_.items():
        if only is None or k in only: f()
    if hand is not None: reins(hand)
    P=list(parts); parts.clear(); return P
def voll(q=1.):
    P=make(q,hand=A(.22,.10,1.93)); b=cfg(); b.project(P); b.relief(P); import arm; arm.fertig(P); return P
