"""Bronzehorn archer after bilder/v4/ember/paulo-entwuerfe/bogenschuetze-2.png. 1 px = K m"""
from tracht import *
import sys, haeuptling as HP
ROW=902;TOPR=30;WF=440;WS=300;CX=(198,515,838,1175);SHEET='bogenschuetze-2.png'; CACHE='kcache_s'
EY,EZ,SC=kopfort('bogen',198,ROW); EX=54.; LB=hexc('#33241c'); PELZ=hexc('#3d2a1e')
MAN=Robe([(34,698),(46,678),(60,645),(68,600),(72,550),(74,470)],[(38,702),(78,684),(108,650),(124,605),(131,550),(133,480)],[(40,700),(60,684),(75,650),(81,600),(81,530),(77,440)],-2)
JAK=Robe([(36,702),(58,680),(76,645),(82,590),(80,535),(80,488)],[(44,704),(86,684),(106,652),(94,600),(80,540),(84,488)],[(42,706),(60,692),(74,650),(76,590),(66,535),(62,488)],-2,.9)
SK=Robe([(82,500),(84,455),(88,360),(91,290),(94,215)],[(84,500),(93,455),(104,360),(112,290),(119,215)],[(62,500),(68,455),(77,360),(82,290),(86,215)],-2,.9)
WR=A(26,119,412)
def arm_pts(s): return [(A(-4,s*80,630),30,31),(A(-8,s*105,584),32,31),(A(-6,s*118,526),28,28),(A(8,s*119,470),23,22),(A(26,s*119,412),17,15.5)]
SKN=SKIN*A(1.32,1.22,1.16)
def ranken(P,s=0):
    """fine curled lines of the woven wool"""
    n=noise(P,.050,s)*7+noise(P,.11,s+4)*2.2; return np.abs(np.sin(n*2.1))**.6
def wirken(p,N,s=0,a=1.5):
    n=p.sh[0]*p.sh[1]; r=ranken(p.v[:n]/K,s); h=np.where(p.team[:n]>.5,1.,.35)*(r-.6); p.v=p.v.copy(); p.v[:n]+=N.reshape(-1,3)*(a*h)[:,None]*K; p.col=np.array(p.col,float); p.col[:n]*=(1+.55*h)[:,None]; return p
def fellgitter():
    """fleece over the left shoulder only: the inner edges run diagonally down the chest and the back"""
    nu,nv=int(760/V),int(260/V); u=np.linspace(0,1,nu)[:,None]; v=np.linspace(0,1,nv)[None]; ph=lerp(.25,2.9,u)+0*v; hz=lambda P,q:np.interp(q,[.2,.5,.8,1.15,1.57,2.0,2.4,2.8,3.],[512,492,512,540,560,532,498,480,486])
    for _ in range(9):
        H_=solve(MAN,ph,hz); L=lerp(6,H_,v); z=MAN.at(ph,L)[...,2]; a=MAN.phi(np.interp(-z,[-705,-660,-620,-560,-500,-460],[22,16,20,38,60,72]),L); b=np.pi-MAN.phi(np.interp(-z,[-705,-640,-560,-480,-450],[20,20,26,48,62]),L); ph=lerp(a,b,u)
    return ph,L,H_
def vlies(): return pelz(MAN,None,None,0.,'chest',('collar','furC'),n=(11500,11500,8000),l=(38,40,35),r=(2.2,1.65,1.1),lift=(.26,.36,.50),th=9,wav=3.6,curl=.46,down=.24,clump=1.35,sd=7,nu=760,nv=260,side=fellgitter())
def kragen(): return vlies()[0]
def schale():
    """surface on which hair and braids lie: vest on his right, fleece on his left"""
    ph=np.linspace(0,2*np.pi,260)[:,None]; L=np.linspace(4,230,90)[None]; P=JAK.at(ph,0*ph+L); Q=MAN.at(ph,0*ph+L); N=nor(P,(-2,0)); k=(S_(-.02,.25,np.sin(ph)))[...,None]; G_=lerp(P+N*7,Q+nor(Q,(-2,0))*13,k); return G_,nor(G_,(-2,0))
def leib():
    out=[]; g=S3((-95,-120,470),(110,120,740),V); g.ell((0,0,640),(62,90,70),1); g.ell((8,0,560),(66,78,90),30)
    for s in(1,-1): g.cap((-4,s*28,692),(-4,s*70,652),22,24,20)
    g.cap((4,0,676),(8,0,712),38,35,18); g.cut(lambda P:np.maximum(520-P[:,2],P[:,2]-(712-.42*P[:,0]))); g.band(lambda P:1.*ranken(P,5)+1.2*noise(P,.04,3)); T=g.mesh('tunic','chest',LB*1.15,1,1,rough=.85); T.col=T.col*(.75+.5*ranken(px(T),5))[:,None]; out.append(T)
    # stand collar, open in front, bronze edge
    a=np.linspace(.20,2*np.pi-.20,int(330/V))[:,None]; v=np.linspace(0,1,int(44/V))[None]; op=np.exp(-((np.minimum(a,2*np.pi-a))/.55)**2); r=lerp(38,43,v); z=lerp(686,727-26*op-4*np.cos(a),v)-10*np.cos(a)*(1-v); P=np.stack([5+r*np.cos(a)*1.04,r*np.sin(a),z],-1); N=nor(P,(5,0)); e=np.minimum((1-v)*40+0*a,np.minimum(a-.20,2*np.pi-.20-a)*40); d=1.2*ranken(P,8)+2.*S_(4.5,3.,e); out.append(cloth(P,N,4,d,np.where((e<4)[...,None],TRIM*1.1,LB*1.2)+0*P,0,'chest','kragen',.7))
    g2=T
    f=lambda y,z,o=2.:A(*JAK.at(np.array([np.arcsin(np.clip(y/80.,-1,1))]),np.array([JAK.len(0,z)]))[0])+A(o-9,0,0)
    for s in(1,-1): out.append(rivet(f(s*17,690,-10),(1,s*.4,.3),2.6,'chest'))
    for z in(658,646): out.append(ball(f(0,z,0),3.2,'chest',BRZ,'perle',10,.95,.35)); out+=cord([f(-9,z+1,0),f(0,z,1),f(9,z+1,0)],1.3,'chest','kordel',TRIM,ply=2)
    # red vest, V opening, thick wool
    n1,n2=int(760/V),int(230/V); u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; ph=lerp(.2,2*np.pi-.2,u)+0*v; H_=np.zeros((n1,n2))+JAK.len(1,494)
    offen=lambda z:np.interp(z,[494,606,622,700,712],[.3,.5,5,34,37])
    for _ in range(8): H_=np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,1.57,np.pi],[JAK.len(0,494),JAK.len(1,494),JAK.len(2,494)]); L=lerp(3,H_,v); z=JAK.at(ph,L)[...,2]; m=JAK.phi(offen(z),L); ph=lerp(m,2*np.pi-m,u)
    p,Q,N=tuch(JAK,ph,L,H_,'chest','weste',None,(7,1.2,5.,60,210),95,sd=31,rib=.5); out.append(wirken(p,N,2))
    # embroidered edges of the opening
    def streifen(Y,Z,w,o,name='borte',cl=LB*1.2,team=0.):
        s_=np.linspace(0,1,int(np.hypot(np.ptp(Y),np.ptp(Z))/V)+4); t=np.linspace(0,1,len(Y)); yy=np.interp(s_,t,Y); zz=np.interp(s_,t,Z); T=nrm(np.stack([np.gradient(yy),np.gradient(zz)],-1)); q=np.linspace(-w/2,w/2,int(w/V)+4); y=yy[:,None]-T[:,1:]*q[None]; z_=zz[:,None]+T[:,:1]*q[None]; Lz=np.interp(-z_,-JAK.p[0][1][:,1],JAK.p[0][0])
        for _ in range(8): pp=np.sign(y)*JAK.phi(np.abs(y),Lz); P=JAK.at(pp,Lz); Lz=Lz+(P[...,2]-z_)*.8
        N=nor(P,(-2,0)); e=w/2-np.abs(q)[None]; ar=s_[:,None]*np.hypot(np.ptp(Y),np.ptp(Z)); st_=(np.abs(((ar/13)%1)-.5)<.26)&(np.abs(q)[None]<w*.20)&(np.abs(np.abs(q)[None]-w*.10)>.9); d=1.8*S_(3.2,2.2,e)+1.3*st_+leather(P,4,.5); return cloth(P,N,4,o+d,np.where((e<2.6)[...,None],TRIM*1.15,np.where(st_[...,None],CREAM*.62,cl))+0*P,team*((e>2.6)&~st_),'chest',name,.7),P+N*o,N
    for s in(1,-1): out.append(streifen(np.array([s*38,s*30,s*18,s*5,0.]),np.array([700,684,654,625,612.]),13,5,cl=CLOTH*.75,team=1.)[0])
    b_,G_,N=streifen(np.array([74,44,22,0,-16,-32.]),np.array([700,684,648,590,556,518.]),25,9); out.append(b_)
    def pk(z): i=int(np.argmin(np.abs(G_[:,G_.shape[1]//2,2]-z))); return G_[i,G_.shape[1]//2],N[i,G_.shape[1]//2]
    c,n=pk(583); M=axis(n); t=np.linspace(0,2*np.pi,60)[:-1]; out.append(patina(wire([c+n*6+(M[:,1]*np.cos(q)+M[:,2]*np.sin(q))*13. for q in t],2.8,'chest','reif',BRZ,90,10,.36,.95,closed=True),3)); out.append(ball(c+n*5,12.,'chest',AMB,'amber',20,0,.12,M*np.array([.62,1,1]),glow=.5))
    c,n=pk(551); out+=dome(c+n*2,n,6.,'chest'); return out
def gurt_():
    out=[]; n=int(700/V); R=Robe([(a+3,z) for a,z in((80,560),(80,535),(82,500),(84,455),(86,430))],[(a+3,z) for a,z in((86,560),(82,540),(84,500),(95,455),(99,430))],[(a+3,z) for a,z in((68,560),(66,535),(62,500),(68,455),(71,430))],-2,.9)
    def at_(ph,z):
        L=np.interp(-z,-R.p[1][1][:,1],R.p[1][0])
        for _ in range(6): P=R.at(ph,L); L=L+(P[...,2]-z)*.8
        return R.at(ph,L)
    def wrap(z0,z1,off,f_,tilt=0.,name='gurt',team=0.,rough=.62):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int((z1-z0)*2/V))[None]; P=at_(a+0*v,lerp(z1,z0,v)+tilt*np.sin(a)); N=nor(P,(-2,0)); w=z1-z0; q=(v-.5)*w; d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,team,'hips',name,rough)
    def tief(y,z,o):
        L=SK.len(0,z); p=float(SK.phi(abs(y),np.array(L)))*np.sign(y)
        for _ in range(6): q=SK.at(np.array([p]),np.array([L]))[0]; L=L+(q[2]-z)*.8; p=float(SK.phi(abs(y),np.array(L)))*np.sign(y)
        return q+A(o,0,0)
    pt=lambda y,z,o=8.:tief(y,z,o) if z<438 else (lambda s_:at_(np.array([[np.arcsin(np.clip(np.abs(y)/95.,0,.999)**(1/.9))*np.sign(y)]]),np.array([[float(z)]]))[0,0]+A(o,0,0))(0)
    band=lambda s,cl,ew=2.4:(lambda P,q,w:(1.7*(np.abs(q)>w/2-ew)+leather(P,s,1.),np.where((np.abs(q)>w/2-ew)[...,None],TRIM*.85,cl)+0*P))
    rf=lambda P,q,w:(3.*np.sqrt(np.clip(1-(2*q/w)**2,0,1))+1.6*np.abs(np.sin(q*.55+1.2*noise(P*[1,1,.4],.03,3)))**.6+.8*ranken(P,6),CLOTH*(.7+.4*ranken(P,6))[...,None])
    out.append(wrap(506,533,4,rf,0,'sash',1.,.92)); out.append(wrap(446,492,3,band(3,LB*1.05))); out.append(wrap(484,514,8,band(5,LB*1.25)))
    fx=pt(0,501,0)[0]; bf=lambda u,v:(lambda r:3.*S_(.74,.82,np.maximum(np.abs(u)**1.*1.02,np.abs(v)))-1.2*S_(.95,1.,np.maximum(np.abs(u),np.abs(v)))+.9*hammer(np.stack([u*28,v*18,0*u],-1),2,1.2))(0)
    c=A(fx+17,2,501); out.append(patina(plate(c,(0,1,0),(0,0,1),28,18.5,5,'hips','spange',bf),3,.7)); out+=[rivet(c+A(4,a*23,b*13.5),(1,0,0),2.4,'hips') for a in(1,-1) for b in(1,-1)]
    for y in(-40,40): q=pt(y,501,13); out+=dome(q,nrm(A(1,y/70.,0)),6.5,'hips')
    # leather tail from the right stud down along the hip, with a second stud
    def lasche(Y,Z,W_,o,bone,cl,name='schurz',team=0.):
        s_=np.linspace(0,1,int(np.hypot(np.ptp(Y),np.ptp(Z))/V)+4); t=np.linspace(0,1,len(Y)); yy=np.interp(s_,t,Y); zz=np.interp(s_,t,Z); w=np.interp(s_,t,W_)[:,None]; T=nrm(np.stack([np.gradient(yy),np.gradient(zz)],-1)); q=np.linspace(-.5,.5,int(max(W_)*1.4/V)+4)[None]; y=yy[:,None]-T[:,1:]*q*w; z=zz[:,None]+T[:,:1]*q*w; Lz=np.interp(-z,-SK.p[0][1][:,1],SK.p[0][0])
        for _ in range(8): pp=np.sign(y)*SK.phi(np.abs(y),Lz); P=SK.at(pp,Lz); Lz=Lz+(P[...,2]-z)*.8
        N=nor(P,(-2,0)); e=np.minimum((.5-np.abs(q))*w,(1-s_)[:,None]*np.hypot(np.ptp(Y),np.ptp(Z))); ar=s_[:,None]*np.hypot(np.ptp(Y),np.ptp(Z)); m_=(np.abs(q)*w<w*.16)&(np.abs(((ar/19)%1)-.5)<.30)&(np.abs(np.abs(q)*w-w*.08)>.7); d=1.6*S_(2.6,1.8,e)+1.2*m_*(name!='schurz')+leather(P,9,.7); return cloth(P,N,4,o+d,np.where((e<2.2)[...,None],TRIM*.95,np.where((m_&(name!='schurz'))[...,None],CREAM*.6,cl))+0*P,team*((e>2.2)&~m_),bone,name,.72),P+N*o,N
    b_,G_,N=lasche(np.array([-36,-58,-80,-104.]),np.array([497,462,424,372.]),[18,22,24,12],10,'skirtF',LB*1.2); out.append(b_); i=int(np.argmin(np.abs(G_[:,0,2]-428))); out+=dome(G_[i,G_.shape[1]//2]+N[i,0]*2,N[i,0],6.5,'skirtF')
    out.append(lasche(np.array([-40,-46,-54.]),np.array([440,340,226.]),[11,11,12],9,'skirtF',CLOTH*.7,'borte',1.)[0]); 
    for y0,y1,z1 in((-27,-29,376),(-14,-12,374)): out.append(lasche(np.array([y0,y1*1.]),np.array([456,z1*1.]),[11,12],13,'skirtF',CLOTH*.85,'borte',1.)[0])
    # twisted red sash with a knot
    a=np.linspace(-.25,2*np.pi-.55,60); zz=np.interp(a,[-.25,.3,1.1,1.7,3.1,4.6,5.75],[456,458,444,430,436,440,452]); off=np.interp(a,[-.25,.3,1.6,3.1,5.7],[13,12,10,9,12]); P=at_(a[None],zz[None])[0]; N=nrm(np.stack([np.cos(a),np.sin(a),0*a],-1)); C=P+N*off[:,None]
    q=cord([tuple(x) for x in C[::4]],9.5,'hips','sash',CLOTH*.95,pitch=95,ply=3,team=1.); 
    for x in q: x.col=x.col*(.65+.6*np.abs(np.sin(px(x)[:,2]*.7+px(x)[:,1]*.3+3*noise(px(x),.05,2))))[:,None]
    out+=q; kn=pt(-20,455,20); out.append(ball(kn,12,'hips',CLOTH*.95,'sash',20,0,.92,np.diag([.75,1,1.05]))); out[-1].team[:]=1.
    t=np.linspace(0,2*np.pi,30); out+=cord([kn+A(3+4*np.cos(q),11*np.cos(q)*.5,14*np.sin(q)) for q in t],3.6,'hips','sash',CLOTH*1.05,ply=2,team=1.); out+=cord([kn+A(2,2,2),kn+A(6,18,8),kn+A(6,30,-2),kn+A(5,24,-14),kn+A(4,6,-9)],4.2,'hips','sash',CLOTH*1.05,ply=2,team=1.); out+=cord([kn,kn+A(3,-14,8),kn+A(1,-24,14)],5,'hips','sash',CLOTH*.95,ply=2,team=1.)
    q=pt(-40,494,17); e=pt(-53,452,20); out+=cord([q,lerp(q,e,.5)+A(3,0,0),e],2.6,'skirtF','kordel',CREAM*.75,ply=3); out.append(sleeve(e+A(0,0,-3),(0,0,-1),4.8,8,'skirtF',groove=False)); out.append(drop(e+A(0,0,-6),42,12.,'skirtF'))
    e=pt(-20,380,24); out+=cord([kn+A(5,0,-8),pt(-20,420,24),e],3.4,'skirtF','kordel',CLOTH*.9,ply=3,team=1.); out.append(sleeve(e+A(0,0,-3),(0,0,-1),4.6,9,'skirtF',groove=False)); out.append(drop(e+A(0,0,-6),42,10.5,'skirtF')); return out
def rock():
    """red wool skirt, wrapped to his right, one stepped line, fleece hem"""
    kk_=8*8*11/(2*np.pi)
    def pat(P,ph,L,H_): w0,w1=warp(P,ph,L,61); return stair(ph*kk_+w0,P[...,2]+w1-270,11.,lambda c:np.minimum(4-np.abs(((c+4)%8)-4),3.))
    n1,n2=int(900/V),int(330/V); u=np.linspace(0,1,n1)[:,None]; v=np.linspace(0,1,n2)[None]; ph=lerp(-.60,2*np.pi-.44,u)+0*v; hz=lambda q:np.interp(np.abs(((q+np.pi)%(2*np.pi))-np.pi),[0,1.57,np.pi],[SK.len(0,240),SK.len(1,240),SK.len(2,238)]); H_=hz(ph); L=lerp(6,H_,v); p,Q,N=tuch(SK,ph,L,H_,'hips','rock',pat,(7,1.6,13.,60,300),kk_,sd=71,rib=.55); sp=np.clip((u-.96)/.04,0,1)*4; p.v=p.v.copy(); m=n1*n2; p.v[:m]-=(N*sp[...,None]).reshape(-1,3)*K; out=[wirken(p,N,3)]; return out+saum(Q-N*3,N,33,4.2,'hips','trimR',90,4,.62,.42)
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-100,-100,30),w+A(60,70,310),V); g.limb([(q[0],q[1]*(m_ if s>0 else 1),q[2]*(m_ if s>0 else 1)) for q,m_ in zip(p[:4],(.72,.80,.97,1))],12); cl=CLOTH if s>0 else LB*1.25; tm=1. if s>0 else 0.
        fl=lambda P:np.abs(np.sin(P[:,2]*.13+2.1*noise(P,.03,n=='L')+P[:,0]*.03))**.6; g.band(lambda P:4.2*(fl(P)-.55)*.85*S_(640,560,P[:,2])+1.1*ranken(P,7)+.8*noise(P,.05,4),12); g.cut(lambda P:490-P[:,2]); a=g.mesh('aermel','arm'+n,cl,1,1,rough=.92,team=tm); q=px(a); a.col=a.col*((.62+.5*fl(q))*(.8+.4*ranken(q,7)))[:,None]; out.append(a)
        g=S3(w+A(-60,-60,-10),w+A(50,60,110),V); g.limb(p[2:],8); g.band(lambda P:.8*np.sin(P[:,2]*.5)+leather(P,4,.6),6); g.cut(lambda P:np.maximum(403-P[:,2],P[:,2]-500)); out.append(g.mesh('armel','fore'+n,LB*1.1,1,1,rough=.8))
        e=lerp(p[2][0],p[3][0],.30); f=lerp(p[3][0],p[4][0],.88)
        def fn(t,a_,L): P=np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*99],-1); rim=S_(.0,.012,t)*S_(.15,.138,t)+S_(.865,.877,t)*S_(1.,.988,t); return 2.6*rim+.6*hammer(P,s,1.2)-1.*np.exp(-((noise(P*[1,1,.6],.06,s+5))/.05)**2)*(1-rim)
        b=rohr([(e,30.5),(lerp(e,f,.35),28.5),(lerp(e,f,.7),24.5),(f,21.5)],'fore'+n,'schiene',fn,BRZ,.95,.40,m=260,cf=lambda t,a_,c:relief(fn(t,a_,100.),-.6,3.2,BRZ*.9),n=170); out.append(patina(b,int(5+s),.7)); ax=nrm(f-e); M=axis(ax)
        for tt,rr in((.075,33.2),(.932,24.6)):
            for q in np.linspace(0,2*np.pi,11)[:-1]: dr=M[:,1]*np.cos(q)+M[:,2]*np.sin(q); out.append(rivet(lerp(e,f,tt)+dr*rr,dr,2.4,'fore'+n))
        out.append(faust(w,s,.86,SKN,n))
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')): out+=bein(s,n,(2,44,420,50,44),(0,72,215,46,40),(-8,86,150,33,31),(-14,90,0),10,hem=138,cuff=152,cufr=(37,35),puff=1.1,top=146,sc=.94,sh=.80,cufL=28,boot=hexc('#4a3024'))
    return out
def malung(P,L):
    """red band across nose and cheeks"""
    y=P[:,1]-L[9][1]; x=np.abs(P[:,0]); e=L[[33,263]].mean(0)[1]-L[9][1]; m=e-2.0-.10*x; h=.75+.04*x; n=np.sin(P[:,0]*7)*.10+np.sin(P[:,0]*17)*.05; return np.clip((h-np.abs(y-m)+n)/.18,0,1)*np.clip((6.9-x)/.3,0,1)*(P[:,2]>L[9][2]-7)
def kopf_():
    out,m=H.kopf('bogen',(EX,EY,EZ),SC,level=2,neck=-14,paint=malung,photo=.9,skin=SKN); keep=px(m)[m.f].mean(1)[:,2]>664; m.f=m.f[keep]; out.append(H.brauen(m,260,1.1,ln=1.05,r=.052)); return out,m
def vorb():
    if HP.KM is None: HP.KM=kopf_(); HP.EZ=EZ; HP.SC=SC; HP.PQ=schale()
    return HP.KM
def ohr(m):
    v=m.v/K; k=np.abs(v[:,2]-(EZ-14))<5; o={}
    for s in(1,-1): q=v[k&(v[:,1]*s>0)]; o[s]=q[np.argmax(q[:,1]*s)]
    return o
def kopf():
    out,m=vorb(); out=list(out)
    for s,c in ohr(m).items():
        c=A(c[0]+7,c[1]+s*6,EZ-22); t=np.linspace(0,2*np.pi,20)[:-1]; out.append(wire([c+A(5*np.cos(q),0,5*np.sin(q)) for q in t],1.1,'head','ringb',BRZ,30,8,.35,.95,closed=True)); out.append(sleeve(c+A(0,0,-9),(0,0,-1),3.4,6,'head',groove=False)); out.append(drop(c+A(0,s*1.,-11),30,6.6,'head'))
    return out
def bart_():
    vorb(); HP.BL=.36; return HP.bart_()
CAP=(A(24,0,780),A(50,46,48))
def kap(a,el,o=0.):
    c,r=CAP; D=np.stack([np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el)],-1); return c+D*(r+o)+A(0,0,-.10)*((D[...,:1]*r[0])*-1.)*0,nrm(D/r)
def muetze():
    """leather crown with bronze plates, thick dark fur rim lower at the back, plume of horse hair"""
    out,m=vorb(); out=[]; a=np.linspace(-np.pi,np.pi,int(420/V))[:,None]; e=np.linspace(-.35,1.5,int(120/V))[None]; P,N=kap(a+0*e,e+0*a); sm=np.minimum(np.abs(((a/(np.pi/3)+.5)%1)-.5)*np.pi/3*50*np.cos(e),9); d=leather(P,3,1.)+1.8*np.exp(-(sm/1.7)**2)*(e<1.35); c=cloth(P,N,4,d,lerp(LB*1.15,TRIM*.7,(np.exp(-(sm/1.5)**2)*.6)[...,None])+0*P,0,'head','muetze',.7); out.append(c)
    for i in range(6):
        a0=np.pi/6+i*np.pi/3; u=np.linspace(-1,1,int(34/V*1.3))[:,None]; v=np.linspace(0,1,int(50/V*1.3))[None]; el=lerp(1.12,.26,v); hw=lerp(6.5,13.5,v**.8)/(51*np.maximum(np.cos(el),.2)); P,N=kap(a0+u*hw,el+0*u); r=np.maximum(np.abs(u),np.abs(2*v-1)); d=3.2+1.9*S_(.74,.82,r)-1.*S_(.95,1,r)+.8*hammer(P,i,1.1); p=cloth(P,N,3,d,relief(d,2.4,5.4,BRZ*.95),0,'head','spange',.40,metal=.95); out.append(patina(p,i,.6))
        for uu,vv in((-.72,.90),(.72,.90),(0,.09)): j=int((uu+1)/2*(len(u)-1)); k=int(vv*(v.shape[1]-1)); out.append(rivet(P[j,k]+N[j,k]*5.6,N[j,k],2.2,'head'))
    # rim
    t=np.linspace(-np.pi,np.pi,int(460/V))[:,None]; q=np.linspace(-np.pi,np.pi,int(130/V))[None]; ring=lambda t:np.stack([24+50*np.cos(t),48*np.sin(t),766+19*np.cos(t)-5*np.sin(t)**2],-1); ou=lambda t:nrm(np.stack([np.cos(t)/53,np.sin(t)/51,0*t],-1)); C=ring(t[:,0])[:,None]; O_=ou(t[:,0])[:,None]; U_=A(0,0,1.); G_=C+O_*(10.5*np.cos(q))[...,None]+U_*(15*np.sin(q))[...,None]; NN=nrm(O_*(np.cos(q)/12.5)[...,None]+U_*(np.sin(q)/20)[...,None]); hh,tn=fell(t*52+0*q,(np.pi-np.abs(q))*16+0*t,5,17.,6.); G_=G_+NN*(3.2*hh)[...,None]; b=sheet(G_*K,2*K,col=fellcol(PELZ,tn*.8),rough=.9,bone='head',name='muetze0'); b.sh=G_.shape[:2]; out.append(b)
    for lay,(k,l,r) in enumerate(((5200,11,1.2),(5200,12.5,.95),(3600,13,.7))):
        rg=np.random.default_rng(90+lay); k=int(k*FQ*1.25); tt=rg.uniform(-np.pi,np.pi,k); qq=rg.uniform(-1.9,2.1,k); o=ou(tt); n_=nrm(o*(np.cos(qq)/12.5)[:,None]+U_*(np.sin(qq)/20)[:,None]); X=ring(tt)+o*(10.5*np.cos(qq))[:,None]+U_*(15*np.sin(qq))[:,None]; dn=nrm(np.stack([0*tt,0*tt,0*tt-.45],-1)+n_*n_[:,2:]*1.+o*.25); sd_=np.cross(n_,dn); cl=noise(X,.07,lay+3)[:,None]*1.1
        out.append(locks(X,dn*.8+n_*(.42+.1*lay)+sd_*(cl+rg.normal(0,.22,(k,1))),l*rg.uniform(.7,1.25,k),r*rg.uniform(.8,1.5,k),-n_*.35-sd_*cl*.6+rg.normal(0,.08,(k,3)),'head','furM',PELZ*1.25,seed=130+lay,seg=5,flat=.45,root=.6,curl=.12,tone=(.7,1.35),N=n_))
    # plume
    top=A(10,0,830); out+=cord([top+A(0,0,-3+3.2*i/22*3.6)+A(9.8*np.cos(i*.571),9.8*np.sin(i*.571),0) for i in range(34)],2.6,'head','kordel',CLOTH*1.1,ply=2,team=1.); out.append(patina(rohr([(top+A(0,0,-8),11.5),(top+A(0,0,-2),10)],'head','zwinge',lambda t,a_,L:1.2*(t<.4),m=70),3)); 
    rg=np.random.default_rng(17); g=HP.Huelle(8); M_=60; k=36; base=np.array([(10,0,832),(9,0,850),(-4,1,863),(-32,3,852),(-56,4,822),(-74,5,776),(-86,4,722),(-97,2,664),(-108,0,604),(-112,-2,574)],float); S=spline(base,k); T=nrm(np.gradient(S,axis=0)); W_=A(0,1.,0); B=np.cross(T,W_); G=np.zeros((M_,k,3)); tt=np.linspace(0,1,k); wi=np.interp(tt,[0,.06,.2,.5,.8,1],[4.5,7,17,29,34,28]); an=rg.uniform(0,2*np.pi,M_); rr=np.sqrt(rg.uniform(0,1,M_)); ln=rg.uniform(.80,1.,M_)
    for i in range(M_): x=np.interp(tt*ln[i],tt,np.arange(k)); q=lambda Z:np.stack([np.interp(x,np.arange(k),Z[:,j]) for j in range(3)],-1); w=np.interp(x,np.arange(k),wi)*rr[i]; G[i]=q(S)+W_*(np.cos(an[i])*w)[:,None]+q(B)*(np.sin(an[i])*w*.72)[:,None]; G[i]+=np.stack([noise(G[i],.02,40+j) for j in range(3)],-1)*tt[:,None]*A(6,9,4)
    class Aus:                      # hair normals point away from the middle line of the plume
        @staticmethod
        def grad(P): d_=((P[:,None]-S[None])**2).sum(-1); return nrm(P-S[d_.argmin(1)]+A(-4,0,1.))
    ns=int(34*max(FQ,.45)); out.append(_bn(G,np.interp(rr,[0,1],[5.,6.5]),ns,1.45,'head','haarL',np.array([HAIR,HAIR*1.35,HAIR*[1.6,1.4,1.25]]),rg,Aus,6.,60.)); out.append(_bn(G[::2],np.full(M_//2,11.),max(4,ns//5),.8,'head','haarL',np.array([HAIR*1.2]),rg,Aus,6.5,52.)); return out
_bn=sys.modules['tracht']._buendel
def haar():
    out,m=vorb(); out=[]; g=HP.Huelle(5); e=m.eyes; P=m.P0; v=m.v/K; z0=EZ+16; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); c_=A((xf+xb)/2,0,z0)
    out+=maehne(g,c_,(xf-xb)/2+1,hw+1,z0,0,lambda q:np.interp(q,[0,.8,1.4],[62,58,50]),HAIR,von=1.72,eng=.75,auf_=1.,wave=4.,sd=9,hoch=4.,oben=False)
    back=(P[:,2]<-1.2)&(P[:,1]>e[1]-4.8); hl=(P[:,1]>e[1]+3.2); k=hl|back; sc_=m.copy(); sc_.v=m.v+m.normals()*2.2*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+HAIR*.7; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    def zopf(pth,z1,z2,r,name,sd,up):
        out.extend(braid([tuple(q) for q in pth],r,'head',name,up=up)); C=spline(np.array(pth,float),260); T=nrm(np.gradient(C,axis=0)); i=int(np.argmin(np.abs(C[:,2]-(z1+z2)/2)+1e3*(np.arange(260)<60))); out.append(sleeve(C[i],T[i],9.8,z1-z2,'head',name='ringb',groove=False)); out.append(sleeve(C[i],T[i],10.6,(z1-z2)*.80,'head',name='ringb',lips=2,groove=False)); return C
    for s in(1,-1):
        y=36 if s>0 else -39; f=9 if s>0 else 0; pth=[(6,s*42,EZ-10),(12,s*46,EZ-34),(34,s*45,EZ-56),(58+f,y+s*4,EZ-82),(76+f,y+s*1,EZ-110),(86+f,y,EZ-138),(90+f,y,EZ-158)]; C=zopf(pth,632,603,[7,10,11.5,11,9.5,8,7.5],'zopfV',1,(1,0,0)); out.append(quaste(C[-1]+A(0,0,4),56,10,300,'head','zopfV',HAIR,int(60+s)))
    for y in(16,-36):
        f=0 if y<0 else 16; pth=[(-22,y*.7,EZ-20),(-40,y*.8,EZ-46),(-62-f,y*.9,EZ-66),(-76-f,y,EZ-96),(-83-f,y,EZ-130),(-85-f,y,EZ-160)]; C=zopf(pth,630,601,[8,10.5,11,10,8.5,7.5],'zopfH',1,(1,0,0)); out.append(quaste(C[-1]+A(0,0,4),52,9.5,260,'head','zopfH',HAIR,int(70+y)))
    return out
def pfeil(cz=0.,fed=True):
    """arrow along +x, nock at the origin; length 392 px"""
    b='itemR'; L=392.; out=[]; sh=tube(np.stack([np.linspace(2,L-36,200),np.zeros(200),np.zeros(200)],-1)*K,2.7*K,n=200,m=14,raw=True,col=hexc('#5a3020'),rough=.6,bone=b,name='schaft'); sh.col=sh.col*(1+.4*noise(px(sh)*[.2,1,1],.3,3))[:,None]; out.append(sh)
    g=S3((L-62,-14,-14),(L+4,14,14),.5); X=np.stack(np.meshgrid(*g.ax,indexing='ij'),-1); x=L-X[...,0]; hw=np.interp(x,[0,34,44,50,62],[0,11.5,4.5,3.8,3.6]); th=np.interp(x,[0,30,46,62],[.6,3.2,3.8,3.8]); g.d=np.maximum(np.abs(X[...,2])/np.maximum(hw,.2)+np.abs(X[...,1])/th-1,-x/8.)*np.minimum(hw,4)*.8+0.; g.d=g.d.astype(F); out.append(patina(g.mesh('klinge',b,BRZ,1,1,rough=.36,metal=.95),2,.5))
    for a,c in((L-66,TRIM),(74,CLOTH*.9),(8,CLOTH*.9)): out.append(rohr([(A(a-5,0,0),3.4),(A(a+5,0,0),3.4)],b,'zwinge',lambda t,a_,L:.5*np.abs(np.sin(t*16)),c,0.,.8,m=24,team=float(c is not TRIM),up=(0,0,1)))
    for j in range(3):
        an=np.pi/2+j*2*np.pi/3; d=A(0,np.cos(an),np.sin(an)); s_=np.linspace(0,1,90)[:,None]; h=np.linspace(0,1,14)[None]; H_=15*np.interp(s_,[0,.12,.6,1],[.35,1,.85,0]); P=A(1,0,0)*(12+58*s_-6*h*0)[...,None]+d*(2.+H_*h)[...,None]+A(1,0,0)*(-7*h)[...,None]; n=np.cross(A(1,0,0),d); q=sheet((P+n*(.35*np.sin(s_*70+h*3))[...,None])*K,.9*K,col=CREAM*(1.05+.22*np.sin(s_*70+h*3)+.0*h)[...,None],rough=.8,bone=b,name='feder'); out.append(q)
    return out
def koecher():
    """quiver across the small of the back: bottom at his left, arrows look out at his right"""
    b='hips'; a=A(-92,84,436); e=A(-92,-54,474); ax=nrm(e-a); out=[]; L=np.linalg.norm(e-a)
    def fn(t,a_,L): P=np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L],-1); return leather(P,3,1.3)+1.2*np.exp(-((np.abs(a_)-2.9)/.05)**2)
    out.append(rohr([(a,24),(lerp(a,e,.10),28),(e,25.5)],b,'tasche',fn,LB*1.35,0.,.62,m=200,flat=1.18,up=(-1,0,0),cf=lambda t,a_,c:c*(1+.35*noise(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*140],-1),.06,3))[...,None])); out.append(ball(a+ax*1.,24.5,b,LB*1.1,'tasche',20,0,.65,axis(ax)*np.array([.22,1.17,1.])))
    for t0,t1,r in((.09,.20,29.5),(.88,1.02,27.5)): out.append(patina(rohr([(lerp(a,e,t0),r),(lerp(a,e,t1),r)],b,'zwinge',lambda t,a_,L:2.2*((t<.2)|(t>.8))+hammer(np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L],-1),4,.7),m=150,flat=1.18,up=(-1,0,0)),4)); M=axis(ax); out+=[rivet(lerp(a,e,(t0+t1)/2)+(M[:,1]*np.cos(q)*1.0+M[:,2]*np.sin(q))*(r+3),M[:,1]*np.cos(q)+M[:,2]*np.sin(q),2.4,b) for q in np.linspace(0,2*np.pi,9)[:-1]]
    out.append(ball(lerp(a,e,1.0),23.5,b,LB*.35,'tasche',18,0,.9,axis(ax)*np.array([.1,1.17,1.]))); out+=dome(lerp(a,e,.74)+A(-24,0,16),nrm(A(-1,0,.6)),8.5,b)
    rg=np.random.default_rng(6)
    for i in range(8):
        q=pfeil(); d=nrm(ax+A(rg.uniform(-.10,.06),0,-.20+.075*i)); u=nrm(np.cross(d,A(1,0,0))); w=np.cross(d,u); tip=e+u*0+A(rg.uniform(-9,9),0,-14+4*i)+d*(96+rg.uniform(-10,8)); R=np.stack([-d,u,-np.cross(d,u)],1); ro=rg.uniform(0,2); R=R@np.array([[1,0,0],[0,np.cos(ro),-np.sin(ro)],[0,np.sin(ro),np.cos(ro)]]); q=[p for p in q if p.name in('feder','zwinge') and px(p)[:,0].max()<110]+[q[0]]
        for p in q:
            if p.name=='schaft': k=px(p)[:,0]<150; p.f=p.f[k[p.f].all(1)]; r_=np.unique(p.f); mp=np.zeros(len(p.v),int); mp[r_]=np.arange(len(r_)); p.f=mp[p.f]; N_=len(p.v); [setattr(p,kk,vv[r_]) for kk,vv in list(vars(p).items()) if isinstance(vv,np.ndarray) and len(vv)==N_ and kk!='f']
            p.bone='hips'; p.v=((p.v/K)@R.T+tip)*K; out.append(p)
    return out
BS=.78; BG=A(1471,0,436); BHAND=grip(WR,1,.86)
_BX=np.stack([A(0,0,1.),A(0,-1.,0),A(1.,0,0)],1)   # sheet right (string) -> up, sheet up -> forward
BP=np.array([(1598,86,1.),(1585,86,3.6),(1566,92,6.5),(1548,108,8.8),(1535,135,10.),(1520,165,11.),(1492,194,13.),(1457,216,16.),(1431,250,19.),(1421,290,20.5),(1432,330,20.),(1450,365,19.),(1465,400,18.5),(1471,436,16.),(1465,475,18.5),(1450,515,19.),(1433,550,20.),(1420,592,20.5),(1424,642,19.),(1447,685,16.),(1490,713,13.),(1524,735,11.),(1538,760,10.),(1552,782,8.8),(1572,797,6.),(1588,801,3.6),(1602,801,1.)],float)
def bogen():
    b='itemL'; out=[]; N_=1600; C2=spline(np.stack([BP[:,0]-BG[0],0*BP[:,0],BG[2]-BP[:,1]],-1),N_); t=np.linspace(0,1,len(BP)); 
    d_=np.linalg.norm(C2[:,None,[0,2]]-np.stack([BP[:,0]-BG[0],BG[2]-BP[:,1]],-1)[None],axis=-1).argmin(0); s=np.linspace(0,1,N_); r=np.interp(np.arange(N_),d_,BP[:,2]); y=BG[2]-C2[:,2]; M=60; u=np.repeat(s,M)
    zn=lambda y:((y<128)|(y>752)|((y>338)&(y<413))|((y>460)&(y<537))).astype(float); zz=gaussian_filter(zn(y),1.5); gr=np.interp(np.arange(N_),np.arange(N_),y); 
    def disp(tt,a_):
        yy=np.interp(tt,s,y); m=np.interp(tt,s,zz); grp=(np.abs(yy-436)<23); P=np.stack([np.cos(a_)*15,np.sin(a_)*15,yy],-1); return K*((1-m)*(1.3*np.abs(np.sin(yy*.21+.8*np.sin(yy*.05)+.25*np.sin(a_*2)))**.5+.5*noise(P,.12,3)-.8)*(~grp)+m*(1.4+.8*hammer(P,3,1.))+grp*(.9*np.abs(np.sin(yy*.62+a_*.5))))
    q=tube(C2*K,lambda tt:K*np.interp(tt,s,r),n=N_,m=M,raw=True,disp=disp,col=hexc('#3a2a24'),rough=.5,bone=b,name='bogen'); x=px(q); yy=BG[2]-x[:,2]; m=np.interp(np.clip(yy,86,801),np.sort(y),zz[np.argsort(y)]); gp=np.abs(yy-436)<23; hn=lerp(hexc('#241914'),hexc('#7a5c46'),np.clip(.35+.9*noise(x*[1,1,.35],.14,3)+.35*np.sin(yy*.21+.8*np.sin(yy*.05))**2,0,1)[:,None]); q.col=lerp(np.where(gp[:,None],hexc('#4a2418'),hn),BRZ*(.8+.3*noise(x,.2,4))[:,None],m[:,None]); q.metal=np.zeros(len(q.v))+.95*(m>.5); q.rough=np.where(m>.5,.42,.5); out.append(q)
    ip=lambda y0:(lambda i:(C2[i],nrm(C2[min(i+3,N_-1)]-C2[max(i-3,0)]),r[i]))(int(np.argmin(np.abs(y-y0))))
    for y0 in(128,338,412,461,537,752):
        c,d,rr=ip(y0); out.append(patina(rohr([(c-d*5,rr+2.6),(c+d*5,rr+2.6)],b,'zwinge',lambda t,a_,L:1.4*((t<.25)|(t>.75)),m=80,up=(0,1,0)),4)); M_=axis(d); out+=[rivet(c+(M_[:,1]*np.cos(q)+M_[:,2]*np.sin(q))*(rr+3.5),M_[:,1]*np.cos(q)+M_[:,2]*np.sin(q),2.1,b) for q in np.linspace(0,2*np.pi,9)[:-1]]
    c,d,rr=ip(436)
    for sg in(1,-1): out.append(ball(c+A(0,sg*13,0),14,b,AMB,'amber',18,0,.13,np.diag([.72,.5,1.25]),glow=.5)); tt=np.linspace(0,2*np.pi,40)[:-1]; out.append(patina(wire(np.stack([c[0]+11.5*np.cos(tt),0*tt+sg*14,c[2]+19*np.sin(tt)],-1),2.4,b,'reif',BRZ,60,8,.36,.95,closed=True),3))
    # string with loops
    for a_,e_ in(((1566,100),(1566,436)),((1566,783),(1566,436))): Z=np.linspace(0,1,80)[:,None]; q=cord(A(a_[0]-BG[0],0,BG[2]-a_[1])*(1-Z)+A(e_[0]-BG[0],0,BG[2]-e_[1])*Z,2.3,b,'sehne',hexc('#8a6a4c'),ply=2,pitch=9,n=170); out+=q
    for yk in(102,781): c,d,rr=ip(yk); out+=cord([A(1566-BG[0],0,BG[2]-yk)+A((rr*.9+2)*np.cos(q)*.7-3,(rr+2)*np.sin(q),2.5*np.sin(q*2)) for q in np.linspace(0,2*np.pi,24)],1.8,b,'kordel',hexc('#8a6a4c'),ply=2)
    out+=cord([A(1566-BG[0],2.2*np.cos(q),16*(q/20-.5)*2+2.2*np.sin(q)*0) for q in np.linspace(0,20,60)],.9,b,'sehne',CLOTH*1.1,ply=1,team=1.)
    for p in out: p.v=p.v*BS
    zurechnen(out,(0,0,0),BHAND,_BX)
    for p in pfeil(): p.v=p.v+grip(WR*[1,-1,1],-1,.86)*K; out.append(p)
    return out
SEHNE=(1566-BG[0])*BS; HALB=350*BS
SCUFF=dict(gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45,tasche=1.,schurz=.8,muetze=.8)
GROUPS=dict(kragen=kragen,leib=leib,gurt=gurt_,rock=rock,arme=arme,beine=beine,kopf=kopf,haar=haar,bart=bart_,muetze=muetze,koecher=koecher,bogen=bogen)
MALEN=True
def load(which=None):
    out=[]
    for k in(which or GROUPS):
        q=pickle.load(open(f'{CACHE}/{k}.pkl','rb'))
        for p in q: p.grp=k
        out+=q
    if which is None and MALEN: import farbe; farbe.malen(out,SHEET,CX[:3],ROW,no=('gurt','bogen','sehne','haarL','zopfV','zopfH','haarkern','feder','schaft','klinge'))
    return anlegen_haar([p for p in out if p.grp!='muetze'])+[p for p in out if p.grp=='muetze']
if __name__=='__main__': sys.modules['bogenschuetze']=sys.modules['__main__']; build(sys.modules['__main__'])
