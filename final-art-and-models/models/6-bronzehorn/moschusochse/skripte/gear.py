"""Everything the ox wears. Each part: dict(n name, v, f, C colour (linear), M rough/metal/glow, t team 0..1, b bone or function)"""
from base import *
import skin as sk
from skin import hp,hp0,up,HS,RH,P0,AX,FR,LAT
BR=np.array([.30,.185,.070]); BRd=np.array([.060,.036,.016]); LE=np.array([.085,.040,.020]); RO=np.array([.20,.12,.062]); AM=np.array([.80,.205,.006]); RED=np.array([.215,.012,.014]); CREAM=np.array([.60,.49,.34])
def part(n,v,f,C,rough=.8,metal=0.,glow=0.,t=0.,b='chest'):
    v=np.asarray(v,float); N=len(v); C=np.broadcast_to(C,(N,3)).copy(); g=lambda x:np.broadcast_to(x,(N,)); return dict(n=n,v=v,f=orient(v,f),C=np.clip(C,0,1),M=np.c_[g(rough),g(metal),g(glow)].copy(),t=g(t).copy(),b=b)
def mirror(p,b=None): q=dict(p); q['v']=p['v']*[1,-1,1]; q['f']=p['f'][:,::-1].copy(); q['b']=b or p['b']; return q
def bronze(v,f,worn=1.,seed=1):
    """old bronze: bright where hands and weather rub, brown-green in the hollows"""
    n=normals(v,f); t=cKDTree(v); d,j=t.query(v[::1],k=min(24,len(v))); cur=((v[j].mean(1)-v)*n).sum(1); s=np.percentile(np.abs(cur),90)+1e-9; e=np.clip(-cur/s,-1,1); q=noise(v,28,seed); a=np.clip(.50+.42*e+.22*q,0,1)[:,None]; C=BRd*(1-a)+BR*a*1.15; gr=np.clip(-e*1.2+q*.6-.55,0,1)[:,None]*.6; C=C*(1-gr)+np.array([.055,.085,.060])*gr; return C,np.clip(.52-.18*a[:,0]+.1*q,.25,.8),np.clip(.95-1.0*gr[:,0],.2,1)
def brow(vox=.0036):
    """shield over the forehead: three stacked stepped chevrons that point down, raised rim, rivets"""
    V=Vol((-.19,-.32,.02),(.30,.32,.30),vox); u,y,w=np.meshgrid(V.x,V.y,V.z,indexing='ij'); a=np.abs(y)/1.17; u=u/1.10+.004
    top=np.interp(a,[0,.05,.12,.215,.24],[-.120,-.108,-.070,-.045,-.040]); bot=np.interp(a,[0,.035,.065,.10,.15,.195,.24],[.215,.200,.165,.160,.130,.050,-.02]); side=np.interp(u,[-.06,0,.06,.13,.2],[.232,.212,.188,.166,.15]); o=np.maximum(np.maximum(top-u,u-bot),(a-side))*.85   # outline, <0 inside
    c=.203-.030*(u-.03)**2/.03-1.15*a**2-.055*np.clip(u-.10,0,1)*2; rim=.017*st(-.034,-.022,o)*1.; stp=.030; k=0; kn=np.floor((a+.004)/stp)*.030; kp=np.floor(np.maximum(a-.004,0)/stp)*.030; r=np.zeros_like(o)
    for q in (.040,.118): g=np.maximum((q-kn)-u,u-(q-kp)); r=np.maximum(r,.017*st(.0120,.0075,g)*(a<stp*4.4))
    r*=st(-.034,-.040,o); r+=.0022*(noise(np.stack([u,y,w],-1).reshape(-1,3),40,2).reshape(o.shape)); d=np.maximum(np.abs(w-c+.006)-.006,-(w-c+.012)); d=np.maximum(w-c-r-rim,c-.014-w)*.8; V.d=np.maximum(d,o).astype(F)
    for s in (1,-1):
        for uu,yy in ((-.035,.226),(.050,.200),(.125,.160)): V.ell((uu,s*yy,.203-1.15*(yy/1.17)**2+.012),(.0085,.0085,.006),.002)
    V.ell((-.112,0,.205),(.010,.010,.007),.002); V.ell((.205,0,.172),(.010,.010,.008),.002); v,f=V.mesh(); C,ro,me=bronze(v,f); hh=map_coordinates((r+rim).astype(F),((v-V.lo)/V.vox).T,order=1); tp=st(.004,.013,hh)[:,None]; C=C*(.42+.2*tp)*(1-tp)+BR*1.25*tp*(1+.25*noise(v,30,4))[:,None]; me=np.maximum(me,tp[:,0]); ro=ro+.15*st(.010,.002,hh); v=up(P0+v[:,:1]*AX+v[:,1:2]*LAT+v[:,2:]*FR); return part('brow',v,f,C,ro,me,b='head')
def eyes():
    out=[]; n=48; a,b=np.meshgrid(np.linspace(0,np.pi,n),np.linspace(0,2*np.pi,2*n,endpoint=False),indexing='ij'); d=np.stack([np.cos(a),np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(2*n),indexing='ij'); q=(i*2*n+j).ravel(); e=(i*2*n+(j+1)%(2*n)).ravel(); f=np.r_[np.c_[q,e,e+2*n],np.c_[q,e+2*n,q+2*n]]
    c=hp0(*sk.EYE); look=nrm(LAT*.82+FR*.55+AX*.05); g=np.arccos(np.clip(d@look,-1,1)); side=nrm(np.cross(AX,look)); pu=np.sqrt(((d@AX)/.17)**2+((d@side)/.33)**2)<1; iris=g<.80; C=np.where(iris[:,None],np.array([.30,.115,.022])*(1.25-.95*st(.45,.80,g))[:,None],np.array([.16,.10,.08])); C=np.where((pu&(g<1))[:,None],.003,C); p=part('eye',c+d*.034,f,C,.05,b='head'); lid=[]
    for q in [p]+lid: q['v']=sk.up(q['v'])
    return [p,mirror(p)]+lid+[mirror(x) for x in lid]
def rope(P,r,n=None,strands=3,turns=None,name='rope',b='head',col=RO,seg=9):
    """plaited cord"""
    P=np.array(P,float); L=np.linalg.norm(np.diff(curve(P,80),axis=0),axis=1).sum(); n=n or int(L/.0075); C=curve(P,n); T=nrm(np.gradient(C,axis=0)); up=np.array([.02,.03,1.]); s=nrm(np.cross(T,up)); w=np.cross(s,T); q=np.linspace(0,L,n)/(r*7.5)*2*np.pi; out=[]
    for k in range(strands): h=q+2*np.pi*k/strands; out.append(tube(C+s*(np.sin(h)*r*.95)[:,None]+w*(np.sin(2*h)*r*.42)[:,None],np.full(n,r*.62),seg))
    v=np.concatenate([x[0] for x in out]); o=np.cumsum([0]+[len(x[0]) for x in out]); f=np.concatenate([x[1]+a for x,a in zip(out,o)]); d=cKDTree(C).query(v)[0]; c=col*(.35+.95*st(r*.55,r*1.45,d))[:,None]*(1+.35*noise(v,90,4))[:,None]; return part(name,v,f,c,.85,b=b)
def bridle(V):
    A=[]; u=.500; pts=[]
    for a in np.linspace(-2.05,2.05,15): pts.append(hp(u+.045*(np.abs(a)/2.05)**2,.175*np.sin(a),-.035+.165*np.cos(a)))
    pts=np.array(pts); q=V.snap(pts,.028); A.append(rope(q,.0165)); L=q[-2]; e=np.array([hp(.47,.17,-.12),hp(.36,.215,-.13),hp(.22,.235,-.10),hp(.05,.225,-.08)]); e=V.snap(e,.022); c=rope(np.r_[[L],e],.0155); A+=[c,mirror(c)]
    for s in (1,):
        v,f=tube([L+np.array([0,.030*np.cos(t),0])+np.array([.0,0,.030*np.sin(t)]) for t in np.linspace(0,2*np.pi,28)],np.full(28,.0065),10,up=(1,0,0),cap=False); C,ro,me=bronze(v,f); r=part('ring',v,f,C,ro,me,b='head'); A+=[r,mirror(r)]
        t=rope([L,L+np.array([-.02,.02,-.10]),L+np.array([-.035,.02,-.24])],.012,strands=3); A+=[t,mirror(t)]
    return A,L
def gem(c,h,r,seed,b,seg=40):
    """polished amber drop in a bronze cap with a hook"""
    t=np.linspace(0,1,36); prof=np.sqrt(np.clip(1-(2*t-1)**2,0,1))**.85*(.72+.42*t); z=-t*h; a=np.linspace(0,2*np.pi,seg,endpoint=False); v,f=tube(np.c_[0*t,0*t,z],np.maximum(prof*r,.0008),seg,up=(1,0,0)); n=noise(v,20,seed); v=v+normals(v,f)*(n*.0022)[:,None]; m=noise(v*[1,1,.45]+seed,30,seed+3,2)*.7; k=.9*st(-.35,.75,m+.5*n); C=AM*(.45+.9*(1-k))[:,None]+np.array([.25,.16,.02])*st(.4,1,-m)[:,None]; g=part('amber',v+c,f,C,.10,0.,.10,b=b); cv,cf=tube([(0,0,.030),(0,0,.022),(0,0,.010),(0,0,-.004),(0,0,-.018)],np.array([.006,.010,.020,.030,.034])*r/.045,24,up=(1,0,0)); C2,ro,me=bronze(cv,cf); cap=part('cap',cv+c,cf,C2,ro,me,b=b); q=np.linspace(0,2*np.pi,20); hv,hf=tube(np.c_[0*q,.013*np.cos(q),.043+.018*np.sin(q)],np.full(20,.0038),8,up=(1,0,0),cap=False); C3,ro,me=bronze(hv,hf); return [g,cap,part('hook',hv+c,hf,C3,ro,me,b=b)]
def strap(C,N,w,th,name='strap',b='chest',col=LE,n=None):
    """flat leather band along C, N outward"""
    k=len(C); T=nrm(np.gradient(C,axis=0)); s=nrm(np.cross(T,N)); N=np.cross(s,T); pr=np.array([(-1,-.2),(-1,.35),(-.93,.8),(-.80,1.),(-.72,.72),(0,.72),(.72,.72),(.80,1.),(.93,.8),(1,.35),(1,-.2),(0,-.4)]); m=len(pr); v=(C[:,None]+s[:,None]*(pr[:,0]*w/2)[None,:,None]+N[:,None]*(pr[:,1]*th)[None,:,None]).reshape(-1,3); i,j=np.meshgrid(np.arange(k-1),np.arange(m),indexing='ij'); a=(i*m+j).ravel(); q=(i*m+(j+1)%m).ravel(); f=np.r_[np.c_[a,q,q+m],np.c_[a,q+m,a+m]]; e=np.tile(np.array([.8,1.3,1.6,1.5,.55,.9,.55,1.5,1.6,1.3,.8,.4]),k); c=col*(e*(1+.4*noise(v,45,6)))[:,None]; return part(name,v,f,c,.55,b=b)
def collar(V):
    """leather breast band with nine ambers"""
    a=np.linspace(-1,1,29); P=np.c_[.98-.62*np.abs(a)**2.3,.60*np.sin(a*np.pi/2)**1.,.66+.50*np.abs(a)**1.8]; P=V.snap(P*[1,1,1],.112); P[:,1]=(P[:,1]-P[::-1,1])/2; P[:,[0,2]]=(P[:,[0,2]]+P[::-1][:,[0,2]])/2; C=curve(P,150); N=V.grad(C); N[:,2]*=.3; N=nrm(N); A=[strap(C,N,.052,.008)]
    for i,t in enumerate(np.linspace(.06,.94,9)):
        k=int(t*149); big=1-abs(t-.5)*1.15; c=C[k]+N[k]*.022+[0,0,-.075]; A+=gem(c,.150+.075*big,.046+.024*big,i,'chest'); v,f=tube(np.array([C[k]+N[k]*.006,C[k]+N[k]*.013,C[k]+N[k]*.016]),np.array([.013,.012,.004]),14); c3,ro,me=bronze(v,f); A.append(part('stud',v,f,c3,ro,me))
    return A
RIDGE=(.03,-.74); CZ=1.02; SMAX=1.42
def drape(V,off,ds=.0085,smax=1.42,flare=.19):
    """cloth over back and rump. returns grid points (path,along), path length and drop"""
    side=np.linspace(RIDGE[0],RIDGE[1],int((RIDGE[0]-RIDGE[1])/.0085)); m=int(np.pi*.42/.0085); fan=np.linspace(np.pi/2,3*np.pi/2,m)[1:-1]; o=[(x,0.,0.,1.) for x in side]+[(RIDGE[1],0.,np.cos(q),np.sin(q)) for q in fan]+[(x,0.,0.,-1.) for x in side[::-1]]; o=np.array(o); n=len(o); al=np.linspace(0,np.pi/2,40); G=[]
    for a in al:      # rays from the inside out
        D=np.c_[o[:,2]*np.sin(a),o[:,3]*np.sin(a),np.full(n,np.cos(a))]; r=np.full(n,.05); B=np.c_[o[:,0],o[:,1],np.full(n,CZ)]
        for _ in range(60): r+=np.maximum(off-V.at(B+D*r[:,None]),-.02)*.9*(1)
        G.append(B+D*r[:,None])
    G=np.stack(G,1); hr=np.maximum.accumulate(np.hypot(G[...,0]-o[:,None,0],G[...,1]),1); dn=np.arange(1,60)*.02; L=G[:,-1]; H=np.stack([np.c_[L[:,0]+o[:,2]*(flare*d),L[:,1]+o[:,3]*(flare*d),L[:,2]-d] for d in dn],1); G=np.concatenate([G,H],1); s=np.r_['1',np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)]; S=np.arange(0,smax,ds); R=np.stack([np.stack([np.interp(S,s[i],G[i,:,k]) for k in range(3)],-1) for i in range(n)])
    for k in range(3): R[...,k]=gaussian_filter(R[...,k],(6,2),mode='nearest')
    e=R[:,np.argmin(np.abs(S-.62))]; pl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]; return R,pl,S,o
def stairs(p,per=1.26,step=.21,rise=.150):
    """height of the stepped band along the hem"""
    t=np.abs(((p/per+.5)%1)-.5)*2; k=np.floor(t*per/2/step+.5); return k*rise
def pattern(P,SS,pmin,pmax):
    """woven cloth: hem line, cream mask, colour, team mask, relief at path P and drop SS (metres)"""
    sh=P.shape; q3=np.stack([P,SS,0*P],-1).reshape(-1,3); hem=1.27+.045*np.sin(P*5+.6)+.08*noise(np.c_[P.ravel()*9,0*P.ravel(),0*P.ravel()],1.,8).reshape(sh); w=.046; h1,h2=stairs(P-w),stairs(P+w); hi_,lo_=np.maximum(h1,h2),np.minimum(h1,h2); b=(SS>1.05-hi_-w)&(SS<1.05-lo_+w); top=np.abs(SS-.335)<.012; e=np.minimum(P-pmin,pmax-P); edge=e<.05; cream=b|edge|top; wv=noise(q3,60,5).reshape(sh); wear=noise(q3,5,9).reshape(sh); C=np.where(cream[...,None],CREAM*.92,RED)*(1+.30*wv+.22*wear)[...,None]
    dirt=st(.75,1.25,SS)*np.clip(.5+wear,0,1)*.45; C=C*(1-dirt[...,None])+np.array([.075,.045,.028])*dirt[...,None]; team=np.where(cream,0.,1-dirt*.8); return hem,cream,C,team,wv
def blanket(V,off=.075):
    R,pl,S,o=drape(V,off); n,m,_=R.shape; P=pl[:,None]-pl[-1]/2; P=np.broadcast_to(P,(n,m)); SS=np.broadcast_to(S,(n,m)); hem,cream,C,team,wv=pattern(P,SS,P.min(),P.max()); fold=st(.45,1.15,SS)*(.036*np.sin(P*12+1.4*np.sin(P*4))+.014*np.sin(P*27+2))+.012*st(.35,.6,SS)*np.sin(SS*19+2.*np.sin(P*3)); N=np.cross(np.gradient(R,axis=0),np.gradient(R,axis=1)); N=nrm(N); N*=np.sign((N*np.stack([R[...,0]+.35,R[...,1],R[...,2]-1.],-1)).sum(-1,keepdims=True)); R=R+N*(fold[...,None]); GR=R.copy()
    R=R+N*((cream*.006+.0025*wv)[...,None]); keep=SS<hem; I=R-N*.014; i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij'); q=keep[1:,1:]&keep[:-1,1:]; a=(i*m+j)[q]; f=np.r_[np.c_[a,a+1,a+m+1],np.c_[a,a+m+1,a+m]]; k=n*m; back=f[:,::-1]+k
    e_=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],1); u,c=np.unique(e_,axis=0,return_counts=True); u=u[c==1]; wall=np.r_[np.c_[u,u[:,1]+k],np.c_[u[:,0],u[:,1]+k,u[:,0]+k]]; v=np.r_[R.reshape(-1,3),I.reshape(-1,3)]; F_=np.r_[f,back,wall]; use=np.unique(F_); mp=np.zeros(len(v),int); mp[use]=np.arange(len(use)); C=np.r_[C.reshape(-1,3),C.reshape(-1,3)*.5]; t=np.r_[team.ravel(),team.ravel()]; p=part('blanket',v[use],mp[F_],C[use],.92,t=t[use],b='cloth'); n0=normals(p['v'],p['f']); 
    if (n0[:len(use)//2]*N.reshape(-1,3)[use[:len(use)//2]]).sum()<0: p['f']=p['f'][:,::-1].copy()
    hi=np.array([np.searchsorted(S,x)-2 for x in hem[:,0]]); H=R[np.arange(n),hi]; return p,dict(G=GR,hemS=hem,R=R,N=N,S=S,P=pl-pl[-1]/2,hem=H,hemN=N[np.arange(n),hi],o=o)
SEAT=np.array([-.13,0,0])
def saddle(V,off=.10):
    """leather seat with pommel and cantle; narrow where the thighs go"""
    x0=SEAT[0]; W=Vol((x0-.42,-.36,1.2),(x0+.40,.36,2.05),.0075); X,Y,Z=np.meshgrid(W.x,W.y,W.z,indexing='ij'); d=V.at(np.stack([X,Y,Z],-1).reshape(-1,3)).reshape(X.shape); r=X-x0; hw=.235-.045*np.exp(-((r-.05)/.13)**2)+.03*st(.1,-.25,r); o=np.sqrt((r/.30)**4+(Y/hw)**4)**.5-1; top=off+.030+.075*st(-.10,-.29,r)*(1-(Y/.30)**2*.5)-.045*st(.0,.28,r)-.010*np.exp(-(r/.1)**2); s=np.maximum(np.maximum(d-top,off-.03-d),o*.17); W.d=gaussian_filter(s.astype(F),1.4); v,f=W.mesh(); q=noise(v,22,7); e=(v[:,2]-v[:,2].min()); C=LE*(1.05+.5*q)[:,None]; p=part('saddle',v,f,C,np.clip(.42+.2*q,.25,.8),b='spine'); A=[p]
    n=normals(v,f); d_=V.at(v); 
    for sg,lab in ((-1,'cantle'),):     # bronze roll along the upper edge
        y=np.linspace(-.165,.165,31) if sg>0 else np.linspace(-.20,.20,31); xx=x0+(.262 if sg>0 else -.268)+0*y-sg*.35*y**2; z=[]
        for a,b in zip(xx,y): m=(np.hypot(v[:,0]-a,v[:,1]-b)<.022); z.append(v[m,2].max() if m.any() else np.nan)
        z=np.array(z); z=np.where(np.isfinite(z),z,np.nanmin(z)); z=(z+z[::-1])/2; z=gaussian_filter(z,1.5)+.004; t,g=tube(np.c_[xx,y,z],np.full(31,.0165)*(1-.35*np.abs(y/.2)**3),16); c,ro,me=bronze(t,g); A.append(part(lab,t,g,c,ro,me,b='spine'))
    m=np.hypot((v[:,0]-x0)/.05,v[:,1]/.05)<1; SEAT[2]=v[m,2].max(); return A
