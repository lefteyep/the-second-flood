"""The ram ox: siege beast of the Bronzehorn. Body of the giant ox (tent.py) without platform and tent: natural back, a heavy forged forehead plate down to the nose,
blunt bronze shoes on the horn tips, red woven cloth over the back held down by stepped bronze plates. No saddle.   python ram.py DENSITY -> /root/w/tentram.pkl"""
import sys,pickle; from base import *; import skin as sk,gear as ge,wool as wo,types,os
_s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tent.py')).read()      # the giant ox, with wool on its whole back
for _a,_b in (('under=(z>1.44)&(x<.05)|(x<-.95)&(z>1.5)','under=z>9'),('((z>FLOOR_-.10)&','((z>9)&')): assert _a in _s; _s=_s.replace(_a,_b)
tn=types.ModuleType('tent'); sys.modules['tent']=tn; exec(compile(_s.split("if __name__")[0],'tent.py','exec'),tn.__dict__)
from gear import part,mirror,bronze,strap,gem,RED,CREAM,BR
LO=(.02,-1.00); ZC=1.06; SM=1.02      # cloth from LO[0] back to LO[1]; SM = path from the spine to the hem
def torso(vox=.012):
    V=Vol((-1.5,-.78,.25),(1.30,.78,2.15),vox); x,y,z=V.grid()
    T=np.array([[-1.16,1.03,.12,.13],[-1.08,1.05,.33,.30],[-.85,1.07,.46,.42],[-.5,1.06,.50,.46],[-.1,1.09,.53,.47],[.22,1.20,.60,.48],[.50,1.36,.69,.48],[.72,1.44,.64,.44],[.92,1.43,.47,.34],[1.04,1.41,.16,.15]])
    q=[PchipInterpolator(T[:,0],T[:,i],extrapolate=True)(np.clip(V.x,-1.16,1.04))[:,None,None].astype(F) for i in (1,2,3)]
    a=np.sqrt((y/q[2])**2+((z-q[0])/q[1])**2); d=(a-1)*np.minimum(q[1],q[2]); ex=np.maximum(np.maximum(-1.16-V.x,V.x-1.04),0)[:,None,None]; V.d=(np.sqrt(np.maximum(d,0)**2+ex**2)+np.minimum(d,0)).astype(F); V.d=gaussian_filter(V.d,2.2); return V
def plate(vox=.0034):
    """forged forehead plate: three thick stepped tiers, a keel down the nose, raised rim, big rivets, dents from old gates"""
    V=Vol((-.21,-.36,-.02),(.52,.36,.40),vox); u,y,w=np.meshgrid(V.x,V.y,V.z,indexing='ij'); a=np.abs(y); P3=np.stack([u,y,w],-1).reshape(-1,3)
    half=PchipInterpolator([-.21,-.12,-.02,.05,.10,.15,.19,.24,.32,.42,.47,.52],[.22,.262,.278,.262,.222,.160,.114,.096,.094,.102,.096,.066])(V.x)[:,None,None]; top=np.interp(a,[0,.06,.14,.26,.32],[-.155,-.150,-.120,-.075,-.05]); o=np.maximum(np.maximum(top-u,(a-half)*.80),np.maximum(u-(.475-.35*a),np.where(a>.14,(a+.9*(u-.05)-.236)*.74,-1.))).astype(F); o=gaussian_filter(o,1.)
    c=PchipInterpolator([-.21,-.10,0,.08,.16,.25,.36,.52],[.165,.195,.207,.203,.182,.152,.128,.098])(V.x)[:,None,None]-(.80+1.3*st(.12,.26,u))*a**2; q=.052; kn=np.floor((a+.004)/q)*q; e=lambda d,b=.0045:st(b,-b,d)
    rim=.016*st(-.030,-.020,o); t1=np.maximum(np.maximum(u-(.205-.85*kn),a-.212),(-.100+.10*a)-u); t2=np.maximum(np.maximum(u-(.125-.85*kn),a-.160),(-.082)-u); t3=np.maximum(np.maximum(u-(.045-.85*kn),a-.108),(-.064)-u); keel=np.maximum(np.maximum(a-.030,u-.430),.02-u)
    r=np.maximum(rim,.026*e(t1)+.028*e(t2)+.034*e(t3)); r=np.maximum(r,.030*st(.0,-.024,keel)+.0*u); dent=np.zeros_like(r); rg=np.random.default_rng(11)
    for _ in range(11): p=rg.uniform((-.12,-.22),(.42,.22)); k=rg.uniform(.012,.034); dent-=rg.uniform(.10,.20)*k*np.exp(-((u-p[0])**2+(y-p[1])**2)/(2*(k*.55)**2))
    for _ in range(9):   # gouges
        p=rg.uniform((-.10,-.16),(.30,.16)); g=rg.uniform(-.9,.9); dx,dy=np.cos(g),np.sin(g); s=(u-p[0])*dx+(y-p[1])*dy; t=-(u-p[0])*dy+(y-p[1])*dx; dent-=.0042*np.exp(-(t/.0032)**2)*st(.06,.02,np.abs(s))
    n1=noise(P3*[1,1,0],26,2).reshape(o.shape); ham=.0024*np.minimum(n1,0)+.0012*noise(P3,60,4).reshape(o.shape); h=r+dent+ham; d=np.maximum(w-c-h,c-.022-w)*.8; V.d=np.maximum(d,o).astype(F)
    for s in (1,-1):
        for uu,yy in ((-.075,.226),(.010,.246),(.075,.212),(.128,.156),(.300,.070),(.395,.074),(-.125,.110)):
            i=np.searchsorted(V.x,uu); cc=float(PchipInterpolator([-.21,-.10,0,.08,.16,.25,.36,.52],[.165,.195,.207,.203,.182,.152,.128,.098])(uu)-(.80+1.3*st(.12,.26,uu))*yy**2); V.ell((uu,s*yy,cc+.014),(.0135,.0135,.012),.003)
    V.d=gaussian_filter(V.d,.4); v,f=V.mesh(); C,ro,me=bronze(v,f,seed=5); at=lambda A:map_coordinates(np.broadcast_to(A,V.n).astype(F),((v-V.lo)/V.vox).T,order=1); hh=at(r); T=(at(e(t1)),at(e(t2)),at(e(t3))); edge=np.maximum.reduce([np.exp(-(at(np.clip(t,-.1,.1))+.009)**2/(2*.006**2)) for t in (t1,t2,t3)]+[np.exp(-(at(np.clip(o,-.1,.1))+.010)**2/(2*.006**2))]); low=np.exp(-hh/.010); C=C*(1-.45*low)[:,None]*(.86+.10*sum(T))[:,None]; k=(edge*np.clip(.55+.7*noise(v,18,8),0,1))[:,None]; C=C*(1-k)+BR*1.45*k; g=np.clip(-at(dent)/.004,0,1)[:,None]*.45; C=C*(1-g)+BR*.35*g; ro=np.clip(ro+.10-.12*k[:,0],.40,.85); v=sk.up(sk.P0+v[:,:1]*sk.AX+v[:,1:2]*sk.LAT+v[:,2:]*sk.FR); return part('brow',v,f,C,ro,me,b='head')
def horngear():
    """two bronze bands at the root, blunt shoes on the tips"""
    C=curve(sk.HORN,260); r=PchipInterpolator([0,.12,.3,.55,.8,.95,1],[.108,.110,.094,.071,.044,.016,.002]); out=[]
    def band(t,w,cap=True): c=C[np.clip((t*259).round().astype(int),0,259)].copy(); v,f=tube(c,np.c_[r(t)+w,(r(t)*(1.18-.18*st(.1,.4,t))+w)],64); return v,f
    for q,(a,b) in enumerate(((.195,.255),(.275,.325))): t=np.linspace(a,b,16); v,f=band(t,np.interp(np.linspace(0,1,16),[0,.06,.14,.2,.8,.86,.94,1],[.004,.018,.018,.010,.010,.018,.018,.004])); h=np.minimum(noise(v,34,q),0); v=v+normals(v,f)*(h*.003)[:,None]; out.append(part('wrap',v,f,*bronze(v,f),b='head'))
    t=np.linspace(.76,1.,40); c=C[(t*259).round().astype(int)]; k=np.linspace(0,1,40); R=np.interp(k,[0,.03,.09,.13,.30,.33,.39,.42,.90,.96,1],[.050,.064,.064,.055,.049,.057,.057,.047,.034,.027,.004]); v,f=tube(c,R,56); h=np.minimum(noise(v,30,9),0); v=v+normals(v,f)*(h*.003)[:,None]; out.append(part('tip',v,f,*bronze(v,f,seed=3),b='head')); return out+[mirror(x) for x in out]
def cloth(U,ds=.0085):
    X=np.arange(LO[0],LO[1],-ds); n=len(X); W=Vol(U.lo,U.lo+(U.n-1)*U.vox,U.vox); W.d=gaussian_filter(U.d,(4,2,2)); al=np.linspace(0,np.pi/2,46); S=np.arange(0,SM+.10,ds); H=[]
    for s in (1,-1):
        G=[]
        for a in al:
            D=np.c_[np.zeros(n),np.full(n,s*np.sin(a)),np.full(n,np.cos(a))]; B=np.c_[X,np.zeros(n),np.full(n,ZC)]; r=np.full(n,.30)
            for _ in range(70): r+=np.clip(.088-W.at(B+D*r[:,None]),-.02,.02)*.9
            G.append(B+D*r[:,None])
        G=np.stack(G,1); y=np.maximum.accumulate(np.abs(G[...,1]),1); G[...,1]=s*y; L=G[:,-1]; dn=np.arange(1,40)*.02; G=np.concatenate([G,np.stack([L+np.c_[0*X,np.full(n,s*.13*d),np.full(n,-d)] for d in dn],1)],1); l=np.c_[np.zeros(n),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)]; H.append(np.stack([np.stack([np.interp(S,l[i],G[i,:,k]) for k in range(3)],-1) for i in range(n)]))
    R=np.concatenate([H[1][:,:0:-1],H[0]],1); Sg=np.r_[-S[:0:-1],S]
    for k in range(3): R[...,k]=gaussian_filter(R[...,k],(5,2),mode='nearest')
    P=(X[0]-X)[:,None]*np.ones((1,len(Sg))); SS=np.broadcast_to(Sg,P.shape); A=np.abs(SS); hem=SM-.030+.022*np.sin(P*13+np.sign(SS))+.016*np.sin(P*29+1.); k=np.clip(A/hem,0,1)      # the grid is squeezed so that its rim is the hem
    R2=np.empty_like(R)
    for i in range(n):
        want=np.sign(Sg)*np.abs(Sg)/Sg[-1]*np.where(Sg>0,hem[i,-1],hem[i,0])
        for c in range(3): R2[i,:,c]=np.interp(want,Sg,R[i,:,c])
        SS=np.array(SS); SS[i]=want
    R=R2; A=np.abs(SS); N=nrm(np.cross(np.gradient(R,axis=0),np.gradient(R,axis=1))); N*=np.sign((N*(R-[-.45,0,.9])).sum(-1,keepdims=True)); fold=st(.42,.95,A)*(.034*np.sin(P*21+1.5*np.sin(P*7+np.sign(SS)))+.012*np.sin(P*47+2))+.010*st(.3,.55,A)*np.sin(A*21+2*np.sin(P*5)); R=R+N*fold[...,None]; cr,C,t,h=art(P,SS); p=tn.sheet('cape',R+N*h[...,None],C,t,'cloth',.009); return p,dict(R=R,N=N,P=P,S=SS)
def art(P,S):
    """woven red cloth: one unbroken stepped mountain line on each side, plain border. -> cream mask, linear colour, team, height"""
    A=np.abs(S); L=LO[0]-LO[1]; per=L/3; step=per/12; rise=.034; w=.022; z=lambda p:np.floor(np.abs(((p/per)%1)-.5)*2*(per/2)/step+.5)*rise; h1,h2=z(P-w*.6),z(P+w*.6); hi,lo=np.maximum(h1,h2),np.minimum(h1,h2); m=.80; band=(A>m-hi-w)&(A<m-lo+w); e=np.minimum(P,L-P); edge=(np.abs(e-.045)<.013)|(np.abs(A-.905)<.013); cr=(band&(e>.075))|edge; q=np.stack([P,S,0*P],-1).reshape(-1,3); sh=P.shape
    wx,wy=.017,.0135; xx=P/wx+.10*noise(q*2,1.5,6).reshape(sh); fx=np.abs((xx%1)-.5)*2; ph=(A/wy-.55*(1-fx)+.13*np.sin(np.floor(xx)*2.4))%1; loop=np.sqrt(np.clip(1-(2*ph-1)**2,0,1)); knit=np.clip(loop*.6+.4,0,1)*np.clip(1-((fx-.52)/.52)**2,0,1)**.7
    big=noise(q,3.,9).reshape(sh); mid=noise(q,11,5).reshape(sh); C=np.where(cr[...,None],np.array([.611,.407,.246])*.80,RED); C=C*((.50+.62*knit)*(1+.20*big+.12*mid))[...,None]; dirt=st(.62,1.,A)*np.clip(.35+.6*mid,0,1)*.40; C=C*(1-dirt[...,None])+np.array([.075,.045,.028])*dirt[...,None]; return cr,np.clip(C,0,1),np.where(cr,0.,1-.6*dirt),knit*.0022+cr*.003
def backplates(U):
    """five overlapping forged plates along the spine, each with stepped ends and a low ridge"""
    W=Vol(U.lo,U.lo+(U.n-1)*U.vox,U.vox); W.d=gaussian_filter(U.d,(4,2,2)); out=[]
    for i,(xc,le,wi) in enumerate(((-.06,.150,.245),(-.255,.140,.290),(-.450,.140,.300),(-.645,.140,.280),(-.835,.135,.235))):
        V=Vol((xc-le-.02,-wi-.03,1.30),(xc+le+.02,wi+.03,1.95),.0055); X,Y,Z=np.meshgrid(V.x,V.y,V.z,indexing='ij'); P=np.stack([X,Y,Z],-1).reshape(-1,3); o=W.at(P).reshape(X.shape); a=np.abs(Y); k=(X-xc)/le      # k 1 = front edge
        ln=le-np.floor(np.maximum(a-wi*.40,0)/(wi*.2))*.026; out_=np.maximum(np.abs(X-xc)-ln,a-wi); c=.112+.016*(1-k)*.5+.016*st(.05,.0,a)+.004*(i%2); rim=.011*st(-.026,-.018,out_); q=np.maximum(np.abs(X-xc)-le*.46,a-wi*.56); r=np.maximum(rim,.012*st(.005,-.005,q)); ham=.004*np.minimum(noise(P*[1,1,0],24,i).reshape(o.shape),0); d=np.maximum(o-c-.012-r-ham,c-.006-o); V.d=np.maximum(d,out_).astype(F)
        V.d=gaussian_filter(V.d,.7); v,f=V.mesh(); C,ro,me=bronze(v,f,seed=20+i); hh=map_coordinates((r/.012).astype(F),((v-V.lo)/V.vox).T,order=1); C=C*(.62+.42*np.clip(hh,0,1))[:,None]; out.append(part('plate',v,f,C,np.clip(ro+.08,.45,.85),me,b='torso'))
        for s in (1,-1):
            p=np.array([[xc+.0,s*(wi-.034),1.6]]); 
            for _ in range(60): p[:,2]-=np.clip(W.at(p)-.142,-.02,.02)*.8
            t=np.linspace(0,np.pi/2,8); vv,ff=tube(p[0]+np.c_[0*t,0*t,.012*np.sin(t)],np.maximum(.017*np.cos(t),.001),16,up=(1,0,0)); q=bronze(vv,ff); out.append(part('stud',vv,ff,*q,b='torso'))
    return out
def harness(U):
    W=Vol(U.lo,U.lo+(U.n-1)*U.vox,U.vox); W.d=gaussian_filter(U.d,(4,2,2)); cp,CL=cloth(U); A=[cp]+backplates(U); CLO.update(CL); R=CL['R']; S=CL['S']; X=R[:,R.shape[1]//2,0]; mid=R.shape[1]//2
    for j,x in enumerate((-.155,-.745)):
        i=int(np.argmin(np.abs(X-x)))
        for s in (1,-1):     # short straps from under the plates down to a buckle, amber below
            row=R[i,mid:] if s>0 else R[i,mid::-1]; nn=CL['N'][i,mid:] if s>0 else CL['N'][i,mid::-1]; l=np.abs(S[i,mid:] if s>0 else S[i,mid::-1]); g=(l>.20)&(l<.60); t=np.linspace(0,1,60); q=lambda B:np.stack([np.interp(t,np.linspace(0,1,g.sum()),B[g][:,k]) for k in range(3)],1); C=q(row); N=nrm(gaussian_filter(q(nn),(4,0))); C=np.stack([gaussian_filter(C[:,k],3,mode='nearest') for k in range(3)],1)+N*.014; C[:,0]=x; A.append(strap(C,N,.085,.012,b='torso')); c=C[-7]+N[-7]*.010; n_=nrm(N[-7]*[0,1,1]); T=nrm(np.cross(n_,[1.,0,0])); B=Vol((-.09,-.09,-.02),(.09,.09,.05),.0045); Xa,Ya,Za=np.meshgrid(B.x,B.y,B.z,indexing='ij'); box=lambda a,b,z0,z1:np.maximum(np.maximum(np.abs(Xa)-a,np.abs(Ya)-b),np.maximum(z0-Za,Za-z1)); d=np.minimum(np.minimum(box(.070,.064,-.012,.014),box(.054,.048,0,.024)),box(.034,.028,0,.034)); B.d=gaussian_filter(d.astype(F),.8); v,f=B.mesh(); v=c+v[:,:1]*np.array([1.,0,0])+v[:,1:2]*T+v[:,2:]*n_; f=orient(v,f); h=np.minimum(noise(v,40,3),0); v=v+normals(v,f)*(h*.002)[:,None]; A.append(part('buckle',v,f,*bronze(v,f),b='torso')); fl='flapL' if s>0 else 'flapR'; A+=gem(c+n_*.030+[0,0,-.105],.215,.062,j*2+s+5,'torso')
        a=np.linspace(np.radians(4),np.radians(-184),60); P=np.c_[np.full(60,x),.60*np.cos(a),1.0+.60*np.sin(a)]; P=W.snap(P,.112,30); P[:,0]=x; C=curve(P,200); N=W.grad(C); N[:,0]=0; A.append(strap(C,nrm(N),.10,.013,b='torso'))
    a=np.linspace(-1,1,31); P=np.c_[1.0-1.0*np.abs(a)**2.2,.62*np.sin(a*np.pi/2),.74+.36*np.abs(a)**1.6]; P=U.snap(P,.128,20); P[:,1]=(P[:,1]-P[::-1,1])/2; P[:,[0,2]]=(P[:,[0,2]]+P[::-1][:,[0,2]])/2; C=curve(P,200); N=U.grad(C); N[:,2]*=.3; N=nrm(N); A.append(strap(C,N,.080,.012))
    for i,t in enumerate(np.linspace(.20,.80,7)):
        k=int(t*199); big=1-abs(t-.5)*1.3; A+=gem(C[k]+N[k]*.026+[0,0,-.090],.165+.085*big,.050+.026*big,i,'chest'); v,f=tube(np.array([C[k]+N[k]*.008,C[k]+N[k]*.017,C[k]+N[k]*.021]),np.array([.018,.017,.005]),14); A.append(part('stud',v,f,*bronze(v,f)))
    return A
CLO={}
def fringe(rg,dens):
    """dense soft fur along the hem and both cross edges"""
    R,N=CLO['R'],CLO['N']; far=Vol((5,5,5),(5.1,5.1,5.1),.05); out=[]; n0,m0,_=R.shape
    for wh,cnt in (('hem',3800),('front',1500),('rear',1500)):
        n=int(cnt*dens)
        if wh=='hem': i=rg.integers(1,n0-1,n); j=np.where(rg.random(n)<.5,0,m0-1); inn=np.where(j==0,1,-1)*rg.integers(0,5,n); Pp=R[i,j+inn]; Nn=N[i,j+inn]; D=nrm(R[i,j]-R[i,np.where(j==0,6,m0-7)]); D[:,2]-=.4; L=rg.uniform(.115,.175,n)
        else: j=rg.integers(4,m0-4,n); e=0 if wh=='front' else n0-1; ii=e+(1 if e==0 else -1)*rg.integers(0,4,n); Pp=R[ii,j]; Nn=N[ii,j]; D=nrm(R[e,j]-R[e+(8 if e==0 else -8),j])*.8+nrm(R[ii,j]-R[ii,np.clip(j+np.where(j>m0//2,-3,3),0,m0-1)])*.9; L=rg.uniform(.085,.13,n)
        Pp=Pp+Nn*.004; g=wo.grow(far,Pp,Nn,nrm(D)+rg.normal(0,.16,(n,3)),L,10,rg,lift=.5,grav=.16,off=0,curl=.014*rg.uniform(.6,1.4,n),wave=.10); out.append(dict(n='fringe',G=g,N=Nn,w=rg.uniform(.032,.052,n),col=rg.integers(0,6,n),b='cloth',prongs=3))
    return out
def clothpaint(T,L,CL):
    """weave, pattern and folds painted straight into the picture: every texel looks up its place on the cloth"""
    import roofpaint as rp; T={k:v.copy() for k,v in T.items()}; S_=T['C'].shape[0]; R,N,P,SS=CL['R'],CL['N'],CL['P'],CL['S']; tr=cKDTree(R.reshape(-1,3)); tp=np.gradient(R,axis=0)/np.gradient(P,axis=0)[...,None]; ts=np.gradient(R,axis=1)/np.gradient(SS,axis=1)[...,None]
    for k,m in enumerate(L['meta']):
        if m[0]!='cape': continue
        i,p,_=rp.raster(L,k,S_); j=tr.query(p)[1]; d=p-R.reshape(-1,3)[j]; g=lambda A:A.reshape(-1,A.shape[-1])[j]; ax=lambda t:(d*t).sum(1)/np.maximum((t*t).sum(1),1e-9); pp=P.ravel()[j]+np.clip(ax(g(tp)),-.01,.01); s=SS.ravel()[j]+np.clip(ax(g(ts)),-.01,.01); dn=(d*g(N)).sum(1)<-.0035; cr,C,t,h=art(pp,s); C[dn]=np.array([.050,.018,.013]); t=np.where(dn,0,t); H=np.zeros(S_*S_); H[i]=h; M=np.zeros(S_*S_,bool); M[i]=~dn; H=H.reshape(S_,S_)
        q=L['part']==k; mw=np.linalg.norm(np.diff(L['v'][L['f'][q]][:,:2],axis=1),axis=-1).sum()/np.linalg.norm(np.diff(L['uv'][q][:,:2],axis=1),axis=-1).sum()/S_; gy,gx=np.gradient(H); f=gaussian_filter(M.reshape(S_,S_).astype(float),.8)>.98; n=nrm(np.stack([-gx/mw*f,gy/mw*f,np.ones((S_,S_))],-1)); b=nrm(T['N'].reshape(-1,3)[i]*2-1); n=nrm(n.reshape(-1,3)[i]*[1,1,1]+b*[.5,.5,0]); srgb=rp.srgb
        A=np.abs(s); shade=np.clip(1-.45*np.exp(-np.maximum(.905+.02-A,0)/.03)*0-.35*st(.36,.27,A),.4,1); T['C'].reshape(-1,3)[i]=srgb(C); T['T'].reshape(-1)[i]=t; T['N'].reshape(-1,3)[i]=n*.5+.5; T['O'].reshape(-1,3)[i]=np.c_[shade*(1-.45*dn),np.full(len(i),.93),0*s]; print('cloth painted',len(i),'metres per texel',round(float(mw),5))
    T['T'][S_-int(S_*.75):,:S_//4]=0; return T
def build(density=1.):
    tn.torso=torso; tn.crown=plate; tn.wraps=horngear; tn.tent=lambda:([],[]); tn.harness=harness; O=tn.build(density); O['wool']+=fringe(np.random.default_rng(6),density)
    ct=cKDTree(CLO['R'].reshape(-1,3)[::3]); cr=CLO['R'].reshape(-1,3)[::3]; cn=CLO['N'].reshape(-1,3)[::3]; cs=CLO['S'].reshape(-1)[::3]
    for g in O['wool']:      # dark wool stays under the cloth, the mane lies over its front edge
        if g['n'] not in ('body','skirt','legH','legF'): continue
        d,j=ct.query(g['G']); sr=np.abs(cs[j[:,0]]); kp=~((d[:,0]<.13)&(sr<SM-.30)&(g['G'][:,0,0]<LO[0]-.06)&(g['G'][:,0,0]>LO[1]+.10)); d,j=d[kp],j[kp]      # nothing grows where nobody can see it
        for q in ('G','N','w','col'): g[q]=np.asarray(g[q])[kp]
        wo.cutshort(g,(((g['G']-cr[j])*cn[j]).sum(-1)>-.016)&(d<.14))
    O['cloth']=dict(CLO); O['pen']=np.zeros((0,3)); return O
if __name__=='__main__': import look; O=build(float(sys.argv[1])); pickle.dump(O,open('/root/w/tentram.pkl','wb'),4); print({p['n']:len(p['f']) for p in O['parts']})
