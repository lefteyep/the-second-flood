"""Bronzehorn heroine for her musk ox after bilder/v4/ember/paulo-entwuerfe/heldin-reitend.png and heldin.png. Seated; seat point (0,0,sitz.ZS); 2.5 m, written with SCALE 1.25"""
from sitz import *
import sys
CACHE='kcache_w'; FACE='heldin'; EX,EY,EZ,SC=32.,0.,752.,3.62
MAN=Robe([(36,702),(56,684),(70,640),(76,590),(80,520)],[(38,702),(82,684),(116,644),(132,598),(140,540),(144,480)],[(44,704),(74,682),(92,634),(100,566),(104,500),(108,420)],-4)
CAP=Robe([(36,698),(54,680),(62,600),(66,400),(68,200)],[(40,698),(82,680),(122,630),(150,550),(172,470),(190,400),(200,330),(206,200)],[(42,698),(70,680),(88,620),(110,540),(136,460),(160,400),(180,340),(200,200)],-4)      # short: it ends at the saddle
TOP=Robe([(60,560),(66,524),(76,488),(80,440)],[(68,560),(72,524),(84,488),(94,440)],[(50,560),(52,524),(58,488),(66,440)],8,.9)
WR=A(36,128,410); HIP=(8,45,446); KNEE=(124,186,364); ANK=(104,232,214); G=dict(sattel=(-.13,0,1.685),skal=1.186,sc=1.25)
def arm_pts(s): return [(A(-4,s*87,640),26,25),(A(-6,s*103,586),26,24),(A(-1,s*115,530),25,24),(A(18,s*124,468),21,20),(A(35,s*128,410),17,16)]
BR=hexc('#33261f'); FL=(430,400); LED=hexc('#3a2b22')
TIEF=1
def tier(): return Tier(**G)
def umhang_():
    t=tier(); hem=lambda ph:np.interp(np.abs(ph-np.pi),[0,.16,.55,.9,1.25,1.5,1.72],[CAP.len(2,508),CAP.len(2,490),CAP.len(2,432),CAP.len(2,436)*.45+CAP.len(1,430)*.55,CAP.len(1,425),CAP.len(1,410),CAP.len(1,430)])      # two tails left and right of the sack; the back of the ox stays free
    def pat(P,ph,L,H_):
        b=np.abs(ph-np.pi); u=b*(95+.30*L); c=21.; o=np.zeros(L.shape,bool); w0,w1=warp(P,ph,L,61)      # chevrons: tips on the middle of the back
        for z0 in(95,205): o|=stair(u+w0,L+w1-z0,c,lambda q:-np.round(np.maximum(q-.5,0)*.80))
        return o&(H_-L>34)
    return umhang(CAP,t,hem,pat,1.72,sd=43,fur=54,off=15.,amp=9.,nfold=7)
def kragenfell():
    hem=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.5,1.,1.57,2.2,2.7,np.pi],[46,60,80,84,104,120,128]); return pelz(MAN,hem,30,0.,'chest',('collar','furC'),n=(11500,11500,8000),l=(27,29,25),r=(2.2,1.7,1.2),lift=(.26,.34,.46),th=16,wav=2.4,down=.20,col=CREAM*1.12,sd=19)
def kragen(): return kragenfell()[0]
def torso(vox):
    g=S3((-90,-120,400),(112,120,740),vox); g.ell((0,0,634),(58,88,74),1); g.ell((8,0,548),(54,68,62),34); g.ell((6,0,474),(72,88,52),30)
    for s in(1,-1): g.ell((40,s*33,612),(31,34,31),18); g.cap((-6,s*30,704),(-6,s*88,650),26,31,24)
    g.cap((-6,0,668),(-6,0,706),36,31,22); g.cut(lambda P:np.maximum(420-P[:,2],P[:,2]-(690-.25*P[:,0]))); return g
def leib():
    """laced leather bodice with raised seams, red shirt collar, amber sash, bronze shoulder plates"""
    g=torso(V); sh=lambda P:S_(640,650,P[:,2]-.25*np.abs(P[:,1]))      # shirt above the bodice
    def seam(P): y=np.abs(P[:,1]); z=P[:,2]; q=np.minimum(np.abs(y-np.interp(z,[430,548,612,650],[34,20,33,44])),np.abs(y-np.interp(z,[430,548,650],[66,50,68]))); q=np.minimum(q,np.abs(z-(588-.30*y))*1.) if True else q; return q
    def f(P): q=seam(P); b=1-sh(P); return b*(3.+1.7*np.exp(-(q/2.6)**2)-1.5*np.exp(-((q-5)/1.4)**2)+leather(P,4,.8)+.8*np.sin(P[:,2]*.18+3*noise(P,.03,2))*np.exp(-((P[:,2]-540)/26)**2))+(1-b)*1.6*np.abs(np.sin(P[:,1]*.09+2*noise(P,.03,5)))**.6
    g.band(f); T=g.mesh('tunic','chest',LED,1,1,rough=.66); q=px(T); w=sh(q)[:,None]; e=np.exp(-(seam(q)/2.4)**2)[:,None]; T.col=lerp(lerp(LED*(1+.4*noise(q,.09,3))[:,None],TRIM*.8,e*.55),CLOTH*(1+.3*noise(q,.2,3))[:,None],w); T.team=np.asarray(w[:,0]*1.,float); out=[T]; s0=torso(2.4)
    for h,r,f_ in((690,6.4,1.),(679,8,1.14)): t=np.linspace(0,2*np.pi,70); out.append(wire(np.stack([-4+35*f_*np.cos(t),35*f_*np.sin(t),h-13*np.cos(t)],-1),r,'chest','kragen',CLOTH*1.05,120,12,.9,0.,1.,closed=True))
    # sash: from the right shoulder down to the left waist
    t=np.linspace(0,1,int(190/V)); w=np.linspace(-1,1,int(36/V)); a=A(0,-58,676); b=A(0,66,534); d=nrm(b-a); n_=A(0,-d[2],d[1]); yy=lerp(a[1],b[1],t)[None]+w[:,None]*17*n_[1]; zz=lerp(a[2],b[2],t)[None]+w[:,None]*17*n_[2]; e=(1-np.abs(w[:,None]))*17+0*yy; p,Q,N=panzer(s0,yy,zz,9,lambda P,Y,Z_:1.8*S_(5.,3.5,e)+.9*leather(P,3),'chest','riemen',LED*1.35,0.,.6,cf=lambda P,c:np.where((e<4.4)[...,None],TRIM,LED*1.35)); out.append(p); m=len(w)//2
    for i_,(k,r) in enumerate(((.16,13.5),(.36,16.),(.56,14.5),(.75,13.))):
        i=int(k*(len(t)-1)); c=Q[m,i]; n=N[m,i]; M=axis(n); q_=np.linspace(0,2*np.pi,50)[:-1]; out.append(ball(c+n*3.5,r,'chest',AMB,'amber',18,0,.14,M*A(.62,1.,1.06),glow=.42)); out.append(patina(wire(np.stack([c+n*3.+(M[:,1]*np.cos(u)+M[:,2]*np.sin(u))*(r+1.2) for u in q_]),2.3,'chest','ringb',BRZ,70,9,.36,.95,closed=True),i_))
    for k in(.05,.26,.46,.655,.86):
        for u in(3,-4): i=int(k*(len(t)-1)); out.append(rivet(Q[u,i],N[u,i],2.5,'chest'))
    # two overlapping hammered plates on the right shoulder, one small on the left
    for s,sz in((-1,1.),(1,.8)):
        for j,(z0,z1,o) in enumerate(((672,634,9),(644,606,6))):
            th=np.linspace(-1.15,1.15,int(110*sz/V))[:,None]; v=np.linspace(0,1,int(46*sz/V))[None]; c=A(-4,s*62,632); el=lerp(1.02-.62*j,.36-.62*j,v)+.07*np.cos(th*2.6); R_=A(39+o,38+o,40+o); P=np.stack([c[0]+R_[0]*np.sin(th*sz)*np.cos(el),c[1]+s*R_[1]*np.cos(th*sz)*np.cos(el)+s*4,c[2]+R_[2]*np.sin(el)+10+0*th],-1); N=nrm((P-c)/R_); e=np.minimum((1.15-np.abs(th))*38,np.minimum(v,1-v)*42); d_=1.9*S_(5,3.6,e)+hammer(P,3+j+s,.9); p=cloth(P,N,4,d_,BRZ*np.ones(3),0,'arm'+('L' if s>0 else 'R'),'panzer',.36); p.metal=np.full(len(p.v),.95) if hasattr(p.metal,'__len__') else .95; out.append(patina(p,j+7))
    return out
def schoss():
    out=[]; g=S3((-110,-125,378),(120,125,520),V); g.ell((2,0,446),(78,92,54),1); g.ell((8,0,490),(66,78,40),20); g.cut(lambda P:384-P[:,2]); g.band(lambda P:2.4*np.abs(np.sin(np.arctan2(P[:,1],P[:,0])*6+2*noise(P,.02,3)))**.6+leather(P,8,.9)); q=g.mesh('unter','hips',BR,1,1,rough=.8); q.mott(.4,3); out.append(q)
    for s,n in((1,'L'),(-1,'R')):
        out+=schossteil(s,n,HIP,KNEE,46,.86,9,'rock',CLOTH,1.,21+s,28,2.25,None)
        for o,t1,sd in((16,.62,41),(22,.38,47)): out+=riemenrock(s,n,o,t1,sd+s)
    return out
def riemenrock(s,n,off,t1,sd,cnt=6):
    """leather straps with bronze studs lying over the thigh"""
    m=lambda q:A(q[0],s*q[1],q[2]); h,k=m(HIP),m(KNEE); T=nrm(k-h); L=np.linalg.norm(k-h); up=nrm(A(.15,s*.45,1.)); X=nrm(up-T*(T@up)); Y=np.cross(T,X); out=[]; rg=np.random.default_rng(sd); W=2*1.75/cnt
    for i in range(cnt):
        a0=-1.75+(i+.5)*W; te=t1*(1+rg.uniform(-.10,.06)); a=np.linspace(-1,1,int(W*62/V))[:,None]; t=np.linspace(-.20,te,int(L*(te+.2)/V))[None]; aa=a0+a*W*.53+rg.uniform(-.05,.05)*np.clip(t,0,1); r=(47+off+(i%2)*2.4+3*np.clip(t,0,1)+rg.uniform(-1,1.5)); P=h+T*((t+0*a)*L)[...,None]+X*(np.cos(aa)*r*(1+.10*np.cos(aa*2)))[...,None]+Y*(np.sin(aa)*r*1.05)[...,None]; P[...,2]-=np.clip(np.abs(aa)-1.35,0,9)*14; N=gnormals(P); N=N*np.sign((N*(P-h-T*((t+0*a)*L)[...,None])).sum()); e=np.minimum((1-np.abs(a))*W*31,(te-t)*L-7*np.abs(a)); tr=S_(4.6,3.4,e); p=cloth(P,N,4,1.3*tr+1.1*leather(P,sd+i,.8),lerp(LED*1.12*(1+.3*noise(P,.1,5))[...,None],TRIM*.9+0*P,(.8*tr)[...,None]),0,'thigh'+n,'lappen',.66); out.append(p); j=int((te-.10+.2)/(te+.2)*(P.shape[1]-1)); out.append(rivet(P[P.shape[0]//2,j]+N[P.shape[0]//2,j]*1.4,N[P.shape[0]//2,j],3.4,'thigh'+n))
    return out
def guertel():
    out=[]
    def wrap(z0,z1,off,sd,tilt,f_,name,rough,n=int(800/V)):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int(60/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(8,0)); w=z1-z0; q=(v-.5)*w; d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,0.,'hips',name,rough)
    lf=lambda P,q,w:(1.4*(np.abs(q)>w*.36)+leather(P,3,.5),np.where((np.abs(q)>w*.36)[...,None],TRIM,LED*1.25)+0*P); out.append(wrap(500,526,11,1,0,lf,'gurt',.6)); out.append(wrap(484,500,13,2,-9,lf,'gurt',.6))
    fx=float(TOP.at(np.array([0.]),np.array([TOP.len(0,513)]))[0,0]); out+=dome(A(fx+14,0,513),(1,0,0),19,'hips')
    for y in(-62,-46,-32,32,46,62): ph=float(TOP.phi(abs(y),TOP.len(0,513)))*np.sign(y); P=TOP.at(np.array([ph]),np.array([TOP.len(0,513)]))[0]; n=nrm(A(P[0]-8,P[1]*1.1,0)); out.append(rivet(P+n*15.4,n,3.6,'hips'))
    c=A(fx+15,40,494); out+=cord([c,c+A(5,2,-10)],1.6,'hips','kordel',LEA*1.4); out.append(drop(c+A(6,2,-10),30,9.,'hips')); out.append(drop(c+A(9,4,-38),40,11.,'hips'))
    return out
def offene_hand(w,s,sc=.88):
    """relaxed open hand: hangs from the wrist, fingers slightly bent and spread"""
    g=S3(w+A(-46,-44,-122)*sc,w+A(58,34,34)*sc,V*.42); q=lambda x,y,z:w+A(x,s*y,z)*sc; C=lambda a,b,r,r2=None,k=4:g.cap(q(*a),q(*b),r*sc,(r if r2 is None else r2)*sc,k)
    C((0,0,30),(0,0,0),18,15.5); C((0,0,2),(4,2,-22),15,17.5,8); g.ell(q(4,2,-34),A(25.5,11,25)*sc,10); g.ell(q(23,-4,-22),A(12,10,16)*sc,10); nl=[]
    for i,(x,l,r) in enumerate(((25,.95,7.1),(10.5,1.06,7.4),(-3.5,1.,7.1),(-17,.80,6.3))):
        sp=(x-4)*.10; a=(x*.92+3,4,-44); b=(x+3,7,-56); c=(x+3+sp*.8,3.5,-56-24*l); d=(x+3+sp*1.5,-2.5,-56-42*l); e=(x+3+sp*2,-9.5,-56-56*l); C(a,b,7.8,r+.7,6); g.ell(q(*b),A(r+1.,r+.8,r+.8)*sc,2); C(b,c,r*.95,r*.90,2.5); g.ell(q(*c),A(r+.2,r+.3,r+.3)*sc,2); C(c,d,r*.88,r*.82,2.5); C(d,e,r*.82,r*.66,2.5); nl.append((e,r))
    C((24,-3,-14),(40,-10,-36),10.5,8.,8); C((40,-10,-36),(45,-16,-56),7.6,6.8,3); C((45,-16,-56),(45,-21,-68),6.8,5.4,2.5)
    for x in(23,10,-4,-16): C((x*.75+3,11.5,-16),(x*.95+3,12.8,-46),1.1,1.4,4)
    g.band(lambda P:.2*grain(P,3)); return g
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-90,-90,40),w+A(60,70,290),V); g.limb(p[:4],12); g.band(lambda P:3.*np.abs(np.sin(P[:,2]*.11+2.*noise(P,.03,n=='L')+P[:,0]*.03))**.6*S_(640,540,P[:,2])+.7*noise(P,.06,4)+.35*noise(P,.4,6),10); g.cut(lambda P:466-P[:,2]); a=g.mesh('aermel','arm'+n,CLOTH*1.02,1,1,rough=.92,team=1.); a.col=a.col*(1+.35*noise(px(a),.14,3))[:,None]; out.append(a)
        e=lerp(p[2][0],p[3][0],.50); f=lerp(p[3][0],p[4][0],.96); fn=lambda t,a_,L:1.6*(S_(.07,.05,t)+S_(.93,.95,t))+leather(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*99],-1),s,.9); rr=lambda q:np.interp(q,[0,.5,1],[29,26,21.5])
        out.append(rohr([(e,29),(lerp(e,f,.5),26),(f,21.5)],'fore'+n,'schiene',fn,LEA,0.,.62,cf=lambda t,a_,c:np.where(((t<.06)|(t>.94))[...,None],TRIM*.8,LED*1.15))); ax=nrm(f-e); M=axis(ax); rg=np.random.default_rng(5+s)
        for t0,k in((.10,3),(.44,4),(.80,2)):      # ropes wound round the bracer
            for j in range(k):
                q=np.linspace(0,2*np.pi,26); tl=rg.uniform(-.9,.9); R0=rr(t0+j*.062)+3.4; c0=lerp(e,f,t0+j*.062); out+=cord([c0+(M[:,1]*np.cos(u)+M[:,2]*np.sin(u))*R0+ax*(tl*np.sin(u)) for u in q],3.0,'fore'+n,'seil',CREAM*.62,ply=3)
        if s<0: out.append(faust(w,s,.86,SKIN,n))
        else: m=offene_hand(w,s).mesh('hand','hand'+n,SKIN,1,1,rough=.6); q=px(m); m.col=m.col*(1+.22*noise(q,.08,2)+.1*noise(q,.4,3))[:,None]; out.append(m)
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')): out+=bein_sitz(s,n,HIP,KNEE,ANK,r=(44,39,35),col='#2f2420',top=146,sc=.87,sh=.84,cuff=(24,41))[0]
    return out
def malung(P,L):
    """three thin red strokes on each cheek"""
    x=np.abs(P[:,0]); ey=(L[33][1]+L[263][1])/2; no=L[2][1]; o=np.zeros(len(P))
    for k,(h,x0,x1) in enumerate(((.42,1.9,6.6),(.60,2.3,6.9),(.77,2.9,6.4))): yy=ey+(no-ey)*h+(x-3.5)*.07; o=np.maximum(o,np.clip(1.6-np.abs(P[:,1]-yy)/(.17-.02*k),0,1)*np.clip((x-x0)/.35,0,1)*np.clip((x1-x)/.8,0,1))
    return o
def kopf_():
    out,m=H.kopf(FACE,(EX,EY,EZ),SC,level=2,neck=-14,paint=malung,photo=.55,frown=-.35,skin=SKIN*A(1.42,1.36,1.32)); keep=px(m)[m.f].mean(1)[:,2]>650; m.f=m.f[keep]; out.append(H.brauen(m,230,.85,ln=.85,r=.042)); return out,m
def vorb():
    if HP.KM is None: HP.KM=kopf_(); HP.EZ=EZ; HP.SC=SC; HP.PQ=kragenfell()[1:]
    return HP.KM
def kopf():
    out,m=vorb(); out=list(out); v=m.v/K; k=np.abs(v[:,2]-(EZ-22))<4
    for s in(1,-1):
        q=v[k&(v[:,1]*s>0)]; c=q[np.argmax(q[:,1]*s)]; c=A(c[0]+1,c[1]+s*1.5,EZ-27); t=np.linspace(0,2*np.pi,24)[:-1]; out.append(wire(np.stack([c[0]+0*t,c[1]+3.2*np.cos(t),c[2]+3.2*np.sin(t)],-1),1.0,'head','ringb',BRZ,40,8,.35,.95,closed=True)); out.append(drop(c+A(0,s*1.,-3),21,6.4,'head'))
    return out
def wehend(g,c,rx,ry,z0):
    """open long hair in the wind: wavy locks that leave the head at the crown, the nape and the temples and stream back over the collar"""
    from tracht import _buendel
    rg=np.random.default_rng(77); k=44; m=58; a=np.r_[np.pi+rg.uniform(-1.45,1.45,m-18),np.pi+np.sign(rg.uniform(-1,1,18))*rg.uniform(1.45,1.95,18)]; el=np.r_[rg.uniform(-.35,1.05,m-18),rg.uniform(-.25,.45,18)]; L=np.interp(np.abs(a-np.pi),[0,1.,1.9],[330,300,225])*rg.uniform(.72,1.12,m); G=np.zeros((m,k,3)); o=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],-1); p=c+A(0,0,z0-c[2])+o*A(rx,ry,ry)*.92; h=(L/(k-1))[:,None]
    for _ in range(12): p=p+o*np.clip(1.5-g.at(p),-5,5)[:,None]
    sw=rg.normal(0,1,(m,3)); hoch=rg.uniform(0,1,m); d=nrm(o*.5+A(-.6,0,-.2)); lift=rg.uniform(2,11,m)
    for j in range(k):
        G[:,j]=p; t=j/(k-1); z_=np.stack([-.62-.30*t*hoch,np.sin(a)*(.16+.10*t)+.05*sw[:,1],-1.05+.30*hoch*t],-1); w=np.stack([noise(p,.016,81),noise(p,.016,82),noise(p,.018,83)],-1)*A(.20,.50,.40)*(.2+t); d=nrm(.80*d+.20*nrm(z_+w)); p=p+d*h; q=g.at(p); n_=g.grad(p); p=p+n_*np.maximum(lift*min(1,j/5)-q,0)[:,None]*.6
    for _ in range(3): G[:,1:-1]=.5*G[:,1:-1]+.25*(G[:,:-2]+G[:,2:])
    cols=np.array([HAIR*[1.7,1.35,1.05],HAIR*[2.3,1.8,1.4],HAIR*[2.9,2.2,1.6]]); ns=int(26*max(FQ,.45)); out=[_buendel(G,rg.uniform(5.5,10.,m),ns,1.5,'head','haarW',cols,rg,g,10.5,92.)]; out.append(_buendel(G[::2],rg.uniform(12,20.,len(G[::2])),max(4,ns//5),.8,'head','haarW',cols,rg,g,13.,80.,am=1.)); return out
def haar():
    """loose wavy hair combed back over the crown, long on the back, one lock per side in front, five thin braids with amber beads"""
    out,m=vorb(); out=[]; g=HP.Huelle(12); e=m.eyes; P=m.P0; v=m.v/K; z0=EZ+24; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); c_=A((xf+xb)/2,0,z0)
    import tracht; tracht.WEITER=.42
    out+=maehne(g,c_,(xf-xb)/2+1,hw+1,z0,0,lambda q:np.interp(q,[0,.6,1.1,1.6],[300,285,235,140]),HAIR*[1.7,1.35,1.05],von=1.70,eng=.40,auf_=2.,wave=8.6,sd=9,hoch=3.6)
    out+=wehend(g,c_,(xf-xb)/2,hw,z0)
    hl=((P[:,1]-e[1])-np.interp(np.abs(P[:,0]),[0,3,5.5,7,8],[6.6,6.3,5.,1.4,-2.5]))>0; back=(P[:,2]<-1.2)&(P[:,1]>e[1]-4.8); k=(hl&(P[:,1]>e[1]+.5))|back; sc_=m.copy(); q_=px(m); an_=np.arctan2(q_[:,1]*1.,np.abs(q_[:,2]-EZ)+30)*30; rl=np.abs(np.sin(an_*1.25+2.2*noise(q_,.03,5)+1.2*noise(q_*[.3,1,.3],.25,6)))**.7; sc_.v=m.v+m.normals()*((1.8+2.4*rl)[:,None])*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+HAIR*(.45+.95*rl)[:,None]; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    for a_,z_,L_ in((np.pi-.62,np.pi-.40,205),(np.pi-.28,np.pi-.18,240),(np.pi+.05,np.pi+.03,255),(np.pi+.34,np.pi+.22,235),(np.pi+.68,np.pi+.44,200)):
        F=gleiten(g,c_+A((xb-xf)/2*np.cos(a_-np.pi),-hw*np.sin(a_-np.pi),-4),a_,z_,17.,15.,L_,60,c_); pth=F[::7]; out+=braid([tuple(q) for q in pth],np.interp(np.linspace(0,1,len(pth)),[0,.3,.8,1],[4.5,6,5.6,4]),'head','zopfH'); C=spline(pth,200); T=nrm(np.gradient(C,axis=0)); n_=g.grad(C)
        for i in(60,100,140): out.append(ball(C[i]+n_[i]*7.,6.6,'head',AMB,'amber',14,0,.15,axis(T[i])*A(1.35,.95,.95),glow=.4))
        out.append(sleeve(C[182],T[182],7.2,9,'head'))
    return out
def lanze_():
    g=grip(WR*[1,-1,1],-1,.86); o=lanze(g,(-250,452),104,6.2,((300,322,CLOTH*1.1,1.),(150,160,TRIM,0.),(-16,30,LEA*1.6,0.)),bw=22.); c=g+A(442,0,0)
    for s in(1,-1): o.append(ball(c+A(0,s*7,0),13,'itemR',AMB,'amber',16,0,.14,np.diag([1.45,.5,1.]),glow=.45))
    t=np.linspace(0,2*np.pi,60)[:-1]
    for s in(1,-1): o.append(patina(wire(np.stack([c[0]+20*np.cos(t),c[1]+s*8+0*t,c[2]+14*np.sin(t)],-1),2.6,'itemR','ringb',BRZ,90,9,.36,.95,closed=True),3))
    for p in o:
        if p.name=='klinge': p.col=np.asarray(p.col)*0+hexc('#8b877f')*(.55+.5*np.clip(p.v[:,2]*0+.5+.5*noise(px(p),.12,3),0,1))[:,None]*A(1,.97,.92)
    return o+wimpel(g,424,92,400,9.,15)
def sack():
    """linen sack with a green shoot, tied behind the saddle"""
    t=tier(); c=A(-188,0,float(t.z(A(-188.,0.,0.)[None])[0])+58); g=S3(c-A(75,80,60),c+A(75,80,100),V); g.ell(c,(47,56,37),1); g.ell(c+A(0,0,26),(27,30,24),26); g.cap(c+A(0,0,46),c+A(0,0,56),12,11,10); g.ell(c+A(0,0,66),(21,23,8),8); fo=lambda P:(lambda a,h:(3.2*np.abs(np.sin(a*6.5+1.6*noise(P,.03,3)))**.6-1.6)*np.clip((h-4)/30,0,1)+1.6*np.sin(P@A(.05,.09,.11)+3*noise(P,.02,4))+.5*noise(P,.35,5))(np.arctan2(P[:,1]-c[1],P[:,0]-c[0]),P[:,2]-c[2]); g.band(fo); m=g.mesh('sack','root',hexc('#8f8069'),1,1,rough=.93); m.mott(.28,4); out=[m]; a=np.linspace(0,4*np.pi,50); out+=cord(np.stack([c[0]+14.5*np.cos(a),c[1]+15*np.sin(a),c[2]+50+a*.5],-1),2.6,'root','seil',LEA*1.8,ply=2)
    for s in(1,-1):
        P=np.array([[c[0]+8,s*y,0.] for y in np.linspace(0,150,24)]); P[:,2]=np.where(np.abs(P[:,1])<54,c[2]+34-(np.abs(P[:,1])/54)**2.4*44,0); P[:,2]=np.maximum(P[:,2],t.z(P)+13); P[:,2]=gaussian_filter(P[:,2],1.); P=P[:17]; P[-5:,2]-=np.array([2,8,18,32,50.]); out.append(wire(P,6,'root','riemen',LED*1.3,90,10,.6,flat=.45)); out.append(rivet(P[14]+A(0,0,5),(0,s*.5,1),4,'root'))
    st=c+A(0,0,66); gr=hexc('#3f7a22'); out.append(wire([st,st+A(2,1,12),st+A(-1,3,24)],1.7,'root','spross',gr*.8,24,8,.6))
    for k,(an,el,l) in enumerate(((.4,.75,27),(2.3,.6,25),(4.3,.7,23),(5.4,1.25,21))):
        d=A(np.cos(an)*np.cos(el),np.sin(an)*np.cos(el),np.sin(el)); si=nrm(np.cross(d,A(0,0,1))); up=np.cross(si,d); u=np.linspace(0,1,26)[:,None]; v=np.linspace(-1,1,13)[None]; b=st+A(-1,3,16+2*k); wd=l*.30*np.sin(np.pi*np.clip(u,0,1)**.8)**.8+.2; P=b+d*(u*l+0*v)[...,None]+si*(v*wd)[...,None]+up*(-6*u**2+2.4*np.abs(v)*np.sin(np.pi*u))[...,None]; N=gnormals(P); N=N*np.sign((N@up).sum()); out.append(cloth(P,N,1.1,-.7*np.exp(-(v*5)**2)+0*u,gr*(1.1-.35*np.exp(-(v*4)**2)+.2*noise(P,.3,k))[...,None],0,'root','spross',.55))
    fuss=A(-188,0,c[2]-34)
    for p in out: p.v=((p.v/K-fuss)*A(1.08,1.24,1.15)+fuss)*K
    return out
SCUFF=dict(unter=.8,gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,tunic=.6,lappen=1.,schiene=.9,sack=.7)
GROUPS=dict(umhang=umhang_,kragen=kragen,leib=leib,schoss=schoss,guertel=guertel,arme=arme,beine=beine,kopf=kopf,haar=haar,lanze=lanze_,sack=sack)
MALEN=True
def load(which=None):
    out=sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or GROUPS)],[])
    if which is None and MALEN: import farbe; farbe.malen(out,'heldin.png',None,None,fit=(1.04,919.,[218,556,883]),no=('rock','lappen','hose','trimR','trimR0','lang','haarW'))
    return anlegen_haar(out)
if __name__=='__main__': sys.modules['heldin']=sys.modules['__main__']; build(sys.modules['__main__'])
