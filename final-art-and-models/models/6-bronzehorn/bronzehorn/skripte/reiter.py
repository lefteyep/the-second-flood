"""Bronzehorn rider for the riding ox after bilder/v4/ember/paulo-entwuerfe/reiter-2b.png. Seated; seat point (0,0,sitz.ZS)"""
from sitz import *
import sys
CACHE='kcache_r'; FACE='axt'; EX,EY,EZ,SC=36.,0.,756.,4.02
MAN=Robe([(46,692),(66,672),(80,632),(84,590),(86,520)],[(46,694),(98,676),(134,640),(150,600),(158,540),(162,480)],[(52,698),(84,676),(100,632),(108,566),(112,500),(116,420)],-4)
CAP=Robe([(40,700),(60,684),(70,600),(74,400),(76,80)],[(46,700),(100,684),(156,636),(188,560),(210,470),(236,400),(258,330),(270,250)],[(46,700),(78,684),(94,620),(116,540),(152,460),(214,408),(296,376),(380,330),(440,270)],-4)
TOP=Robe([(72,570),(76,530),(78,490),(80,440)],[(86,570),(85,530),(88,490),(96,440)],[(58,570),(56,530),(58,490),(66,440)],10,.9)
WR=A(34,138,414); HIP=(8,50,446); KNEE=(132,196,366); ANK=(112,246,216); G=dict(sattel=(-.13,0,1.685),skal=1.,sc=1.)
def arm_pts(s): return [(A(-4,s*102,640),35,33),(A(-6,s*120,586),36,33),(A(-2,s*129,530),35,32),(A(18,s*135,470),27,25),(A(34,s*138,414),21,20)]
BR=hexc('#352620'); FL=(540,520)
def tier(): return Tier(**G)
def umhang_():
    t=tier(); hem=lambda ph:np.interp(np.abs(ph-np.pi),[0,.45,.9,1.25,1.5,1.72],[CAP.len(2,292),CAP.len(2,300),CAP.len(2,318)*.45+CAP.len(1,212)*.55,CAP.len(1,200),CAP.len(1,300),CAP.len(1,420)])
    def pat(P,ph,L,H_):
        """stepped arch on the back that runs down over the flanks, twice"""
        c=17.; b=np.abs(ph-np.pi); u=b*(95+.30*L); w0,w1=warp(P,ph,L,61); o=np.zeros(L.shape,bool)
        for z0 in(150,286): o|=stair(u+w0,L+w1-z0,c,lambda q:np.round(np.maximum(q-1.,0)*.62))
        return o&(H_-L>34)
    return umhang(CAP,t,hem,pat,1.72,sd=33,amp=17.,nfold=8)
def kragenfell():
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,np.pi],[74,84,104,112,124,134,142]); return pelz(MAN,hem,30,0.,'chest',('collar','furC'),n=(11500,11500,8000),l=(29,30,26),r=(2.3,1.7,1.2),lift=(.24,.32,.44),th=18,wav=2.2,curl=.24,down=.20,clump=1.35,col=CREAM*1.12,sd=9)
def kragen():
    out=kragenfell()[0]; c=A(102,0,640); out+=dome(c,(1,0,.12),20,'chest'); out+=cord([c+A(2,-4,-18),c+A(4,-1,-30),c+A(4,0,-40)],1.8,'chest','kordel',LEA*1.4); out.append(ball(c+A(4,0,-40),3.4,'chest',BRZ,'perle',10,.95,.3)); out.append(sleeve(c+A(4,0,-48),(0,0,1),6.4,9,'chest')); out.append(drop(c+A(4,0,-50),50,14.,'chest'))
    return out
def leib():
    g=HP.torso(V); g.band(lambda P:2.2*np.abs(np.sin(P[:,1]*.05+P[:,2]*.03+2*noise(P,.03,5)))**.6+leather(P,4,1.)+.8*noise(P,.06,3)); T=g.mesh('tunic','chest',LEA*1.05,1,1,rough=.7); T.col=T.col*(1+.35*noise(px(T),.09,3))[:,None]; out=[T]; s0=HP.torso(2.4)
    for h,r,f in((684,8,1.),(672,9,1.14)): t=np.linspace(0,2*np.pi,70); out.append(wire(np.stack([-2+45*f*np.cos(t),45*f*np.sin(t),h-14*np.cos(t)],-1),r,'chest','kragen',CLOTH*1.05,120,12,.9,0.,1.,closed=True))
    y=np.linspace(-1,1,int(46/V))[:,None]; z=np.linspace(0,1,int(130/V))[None]; zz=lerp(530,664,z)+0*y; e=np.minimum((1-np.abs(y))*17,np.minimum(zz-530,664-zz)); fn=lambda P,Y,Z_:1.4*S_(4.5,3.,e)+.8*leather(P,3); p,Q,N=panzer(s0,y*17+0*zz,zz,5,fn,'chest','riemen',LEA*1.3,0.,.62,cf=lambda P,c:np.where((e<4)[...,None],TRIM,LEA*1.25)); out.append(p)
    for k in(.12,.34,.56,.78):
        i=int(k*(Q.shape[1]-1)); out+=[wire(np.stack([lerp(Q[2,i],Q[-3,i],q)+N[len(y)//2,i]*(3+3*np.sin(q*np.pi)) for q in np.linspace(0,1,12)]),2.4,'chest','kordel',LEA*1.8,30,8),ball(Q[3,i]+N[3,i]*3,4.,'chest',BRZ,'perle',10,.9,.35)]
    return out
def schoss():
    out=[]; g=S3((-110,-125,378),(120,125,520),V); g.ell((2,0,446),(84,98,56),1); g.ell((8,0,492),(74,86,40),20); g.cut(lambda P:384-P[:,2]); g.band(lambda P:2.4*np.abs(np.sin(np.arctan2(P[:,1],P[:,0])*6+2*noise(P,.02,3)))**.6+leather(P,8,.9)); q=g.mesh('unter','hips',BR,1,1,rough=.8); q.mott(.4,3); out.append(q)
    zz=lambda a,l,P:stair(a+400,l-20,8.5,lambda c:np.abs(((c+2)%6)-3)*1.)
    for s,n in((1,'L'),(-1,'R')):
        out+=schossteil(s,n,HIP,KNEE,52,.80,12,'rock',CLOTH,1.,21+s,30,2.25,None); out+=schossteil(s,n,HIP,KNEE,52,.44,21,'lappen',LEA*1.15,0.,41+s,0,1.75,None,False,1.4,TRIM)
    return out
def guertel():
    out=[]
    def wrap(z0,z1,off,sd,tilt=0.,amp=2.6,k=5,col=CLOTH,team=1.,name='sash',f_=None,rough=.92,n=int(900/V)):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int(90/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(10,0)); w=z1-z0; q=(v-.5)*w; d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,team,'hips',name,rough)
    lf=lambda P,q,w:(1.4*(np.abs(q)>w*.36)+leather(P,3,.5),np.where((np.abs(q)>w*.36)[...,None],TRIM,LEA*1.2)+0*P); out.append(wrap(492,526,13,1,0,f_=lf,team=0.,name='gurt',rough=.6))
    fx=float(TOP.at(np.array([0.]),np.array([TOP.len(0,508)]))[0,0]); c=A(fx+18,0,508); p=plate(c,(0,1,0),(0,0,1),20,19,5,'hips','spange',lambda u,v:2.4*S_(.72,.84,np.maximum(np.abs(u),np.abs(v)))+1.8*np.clip(1-np.maximum(np.abs(u),np.abs(v))/.42,0,1)**.5+.5*noise(np.stack([u*20,v*19,0*u],-1),.2,1)); out.append(patina(p,3))
    pth=[]; 
    for a in np.linspace(-2.6,2.6,60): L=TOP.len(1,486+5*np.sin(a*1.3)); P=TOP.at(np.array([a]),np.array([L]))[0]; pth.append(P+nrm(A(P[0]-10,P[1],0))*17)
    out+=cord(pth,5.2,'hips','kordel',CREAM*.62,ply=3)
    for y in(-60,-38,38,60): ph=float(TOP.phi(abs(y),TOP.len(0,508)))*np.sign(y); P=TOP.at(np.array([ph]),np.array([TOP.len(0,508)]))[0]; n=nrm(A(P[0]-10,P[1]*1.1,0)); out.append(rivet(P+n*18,n,4.2,'hips'))
    return out
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-100,-90,40),w+A(60,70,290),V); g.limb(p[:4],14); g.band(lambda P:2.6*np.abs(np.sin(P[:,2]*.10+2.*noise(P,.03,n=='L')+P[:,0]*.03))**.6*S_(620,540,P[:,2])+1.2*noise(P,.06,4)+leather(P,6,.7),10); g.cut(lambda P:462-P[:,2]); a=g.mesh('aermel','arm'+n,BR*1.15,1,1,rough=.82); a.mott(.35,5); out.append(a)
        e=lerp(p[2][0],p[3][0],.45); f=lerp(p[3][0],p[4][0],.95); bd=lambda t:(S_(.10,.08,t)+S_(.90,.92,t)+(np.abs(t-.34)<.05)+(np.abs(t-.66)<.05)).clip(0,1); fn=lambda t,a_,L:1.8*bd(t)+leather(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*99],-1),s,.8)
        b=rohr([(e,34),(lerp(e,f,.5),30.5),(f,25.5)],'fore'+n,'schiene',fn,LEA,0.,.62,cf=lambda t,a_,c:np.where((bd(t)>.5)[...,None],np.where((np.abs(t-.5)<.25)[...,None],hexc('#6e2018'),TRIM*.8),LEA*1.2)); out.append(b)
        for tt in(.05,.95):
            c0=lerp(e,f,tt); rr=np.interp(tt,[0,1],[36.5,28]); ax=nrm(f-e); M=axis(ax)
            for q in np.linspace(0,2*np.pi,8)[:-1]: dr=M[:,1]*np.cos(q)+M[:,2]*np.sin(q); out.append(rivet(c0+dr*(rr+.4),dr,2.4,'fore'+n))
        out.append(faust(w,s,.95,SKIN,n))
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')): out+=bein_sitz(s,n,HIP,KNEE,ANK)[0]
    return out
def kopf_():
    out,m=H.kopf(FACE,(EX,EY,EZ),SC,level=2,neck=-14); keep=px(m)[m.f].mean(1)[:,2]>644; m.f=m.f[keep]; out.append(H.brauen(m,280,1.05,ln=1.05,r=.052)); return out,m
def vorb():
    if HP.KM is None: HP.KM=kopf_(); HP.EZ=EZ; HP.SC=SC; HP.PQ=kragenfell()[1:]
    return HP.KM
def kopf(): return vorb()[0]
def haar():
    out,m=vorb(); out=[]; g=HP.Huelle(16); e=m.eyes; back=lambda P:np.clip((-.8-P[:,2])/.8,0,1)*np.clip((P[:,1]-e[1]+5.)/1.,0,1)*np.clip((e[1]+5.5-P[:,1])/1.,0,1)
    v=m.v/K; z0=EZ+30; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); c_=A((xf+xb)/2,0,z0); out+=maehne(g,c_,(xf-xb)/2+2,hw+2,z0,0,lambda q:np.interp(q,[0,.6,1.1,1.6],[165,172,165,135]),HAIR,von=1.66,eng=.62,oben=False,auf_=3.,wave=5.2,sd=5)
    P=m.P0; k=(P[:,1]>e[1]+2.6)|(back(P)>.3); sc_=m.copy(); sc_.v=m.v+m.normals()*2.2*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+HAIR*.8; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    for s in(1,-1):
        pth=[(0,s*42,EZ-4),(16,s*48,EZ-44),(66,s*46,EZ-88),(100,s*43,EZ-124),(106,s*41,EZ-164),(108,s*40,EZ-200)]; out+=braid(pth,[8,11,13.5,13.5,12,7.5],'head','zopfV',up=(1,0,0)); C=spline(np.array(pth,float),200); T=nrm(np.gradient(C,axis=0))
        for i in(94,152): out.append(sleeve(C[i],T[i],14.5,10,'head'))
        q=C[123]; out.append(ball(q,17,'head',AMB,'amber',16,0,.15,np.diag([1,.9,1.25]),glow=.4)); out.append(quaste(C[-4],26,8,110,'head','zopfV',HAIR,int(60+s))); out.append(drop(C[-1]+A(4,0,-14),34,9.5,'head'))
    for a_,z_,L_ in((np.pi-.34,np.pi-.17,208),(np.pi,np.pi,232),(np.pi+.34,np.pi+.17,208)):
        F=gleiten(g,c_+A((xb-xf)/2*np.cos(a_-np.pi),-hw*np.sin(a_-np.pi)*1.,-36),a_,z_,17.,12.,L_,60,c_); pth=F[::7]; out+=braid([tuple(q) for q in pth],np.interp(np.linspace(0,1,len(pth)),[0,.3,.8,1],[7,10,9.5,7]),'head','zopfH'); C=spline(pth,200); T=nrm(np.gradient(C,axis=0))
        out.append(ball(C[128],14.5,'head',AMB,'amber',16,0,.13,np.diag([.9,.9,1.25]),glow=.5)); out.append(sleeve(C[98],T[98],11.5,9,'head')); out.append(sleeve(C[156],T[156],11.,8,'head')); out.append(drop(C[-1]+A(-3,0,0),34,9.5,'head'))
    return out
def muetze():
    """round leather cap with a bronze stud row and a thick fleece band"""
    out,m=vorb(); v=m.v/K; z0=EZ+37; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); top=v[:,2].max(); cx=(xf+xb)/2; rx=(xf-xb)/2+5; ry=hw+7; rx+=2; out=[]
    a=np.linspace(-np.pi,np.pi,int(300/V))[:,None]; t=np.linspace(0,1,int(110/V))[None]; q=np.sqrt(np.clip(1-t**2.6,0,1)); P=np.stack([cx+rx*1.04*np.cos(a)*q,ry*1.04*np.sin(a)*q,z0+(top+38-z0)*t+0*a],-1); N=nrm((P-A(cx,0,z0-10))/A(rx,ry,top-z0+10)); seam=np.abs(((a/(2*np.pi)*6+.5)%1)-.5)*2*np.pi*rx/6*q; bd=(np.abs(t-.42)<.13); d=leather(P,5,.8)-1.6*np.exp(-(seam/1.4)**2)*(t>.55)+1.6*bd; out.append(cloth(P,N,4,d,np.where(bd[...,None],TRIM*.8,hexc('#4a2a24')*(1+.3*noise(P,.09,4))[...,None]),0,'head','kappe',.72)); Q=P+N*d[...,None]
    j=int(.42*(Q.shape[1]-1)); out+=[rivet(Q[i,j]+N[i,j],N[i,j],3.6,'head') for i in np.linspace(0,Q.shape[0]-1,25).astype(int)[:-1]]; out.append(ball((cx,0,top+40),8,'head',LEA*1.4,'knopf',14,0,.6))
    b=np.linspace(-np.pi,np.pi,200); C=np.stack([cx+(rx+7)*np.cos(b),(ry+7)*np.sin(b),z0+5+4*np.cos(b)],-1); No=nrm(np.stack([np.cos(b)/rx,np.sin(b)/ry,0*b],-1)); out.append(wire(C[:-1],14.,'head','band0',CREAM*.85,260,16,.9,closed=True,flat=1.2)); rg=np.random.default_rng(4); n=int(9500*max(FQ,.6)); i=rg.integers(0,199,n); th=rg.uniform(-1.9,1.9,n); nn=No[i]*np.cos(th)[:,None]+A(0,0,1.)*np.sin(th)[:,None]; X=C[i]+nn*A(13.5,13.5,16); tg=np.cross(No[i],A(0,0,1.)); cl=noise(X,.10,5)[:,None]; out.append(locks(X,nn*.55+tg*(cl*1.3+rg.normal(0,.25,(n,1)))+A(0,0,-.35),rg.uniform(8,13,n),rg.uniform(1.1,1.8,n),A(0,0,-.35)+rg.normal(0,.2,(n,3)),'head','furK',seed=6,seg=8,root=.8,tone=(.88,1.12),curl=.34,N=nn,col=CREAM*1.12))
    return out
def bart(): vorb(); HP.BL=1.75; return HP.bart_()
def lanze_():
    g=grip(WR*[1,-1,1],-1,.98); red=CLOTH*1.1; o=lanze(g,(-270,570),136,6.8,((506,536,red,1.),(396,432,red,1.),(352,368,LEA*1.5,0.),(-20,34,LEA*1.6,0.)),bw=22.); return o+wimpel(g,540,104,520,12.,5,3,.36)
def zuegel_(): return zuegel_fell(grip(WR,1,.98),6.2)
SCUFF=dict(unter=.8,gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,tunic=.7,lappen=1.,schiene=.9,aermel=.5,kappe=.8)
GROUPS=dict(umhang=umhang_,kragen=kragen,leib=leib,schoss=schoss,guertel=guertel,arme=arme,beine=beine,kopf=kopf,haar=haar,muetze=muetze,bart=bart,lanze=lanze_,zuegel=zuegel_)
ZT=((0,900),(0,900))
def hoch(P,J=None): return strecke(P,J,ZT,1.,1.07,15.,(-8,0,686))
MALEN=True
def load(which=None):
    out=hoch(sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or GROUPS)],[]))
    if which is None and MALEN: import farbe; farbe.malen(out,'reiter-2b.png',None,None,fit=(.50,656.,[838,363,1206]),no=('lang',))
    return anlegen_haar(out)
if __name__=='__main__': sys.modules['reiter']=sys.modules['__main__']; build(sys.modules['__main__'])
