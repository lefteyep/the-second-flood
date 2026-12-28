"""Bronzehorn axe bearer after bilder/v4/ember/paulo-entwuerfe/axttraeger.png. 1 px = K m"""
from tracht import *
import sys, haeuptling as HP
ROW=902;TOPR=50;WF=440;WS=300;CX=(225,565,908,1300);SHEET='axttraeger.png'; CACHE='kcache_a'
EY,EZ,SC=kopfort('axt',225,ROW); EX=40.
MAN=Robe([(46,694),(78,680),(100,644),(108,594),(110,530),(110,490)],[(52,700),(108,690),(150,662),(166,612),(166,560),(162,500)],[(54,700),(84,686),(98,648),(101,596),(100,532),(98,462)],-4)      # flat and wide over the shoulders, no hump
BR=Robe([(74,660),(92,620),(98,560),(94,507),(90,470)],[(92,660),(100,610),(98,556),(94,507),(94,470)],[(60,660),(70,600),(72,550),(70,507),(68,470)],4,.86)
TOP=Robe([(92,540),(90,500),(90,470),(92,430)],[(97,540),(96,500),(98,470),(106,430)],[(70,540),(70,500),(74,470),(82,430)],4,.9)
SK=Robe([(90,480),(94,450),(98,380),(100,300),(104,190)],[(96,480),(106,450),(130,380),(144,300),(152,190)],[(72,480),(80,450),(92,380),(98,300),(100,190)],4,.88)
WR=A(30,150,404)
def arm_pts(s): return [(A(-6,s*112,648),47,46),(A(-10,s*134,590),45,43),(A(-6,s*147,520),39,38),(A(14,s*151,462),32,30),(A(30,s*150,404),23,21)]
SKN=SKIN*A(1.30,1.22,1.18)
def kragenfell():
    def hem(ph):      # torn uneven edge; short in the back, so the bronze bands show under it
        q=((ph+np.pi)%(2*np.pi))-np.pi; w=.55*np.sin(5*q+.6)+.45*np.sin(9*q+2.1)+.35*np.sin(15*q+4.); return np.interp(np.abs(q),[0,.5,1.,1.57,2.2,2.7,np.pi],[92,104,138,176,170,150,142])+24*w*S_(.25,.8,np.abs(q))
    o=pelz(MAN,hem,36,10.,'chest',('collar','furC'),n=(12500,11500,8000),l=(38,42,40),r=(2.4,1.9,1.4),lift=(.10,.17,.28),th=12,wav=3.4,curl=.42,down=.34,clump=1.35,sd=6)
    from scipy.spatial import cKDTree      # the straps press a groove into the wool
    X=np.concatenate([MAN.at(np.pi-s*lerp(1.50,.10,t**.85),lerp(18,128.,t**1.15)) for s in(1,-1) for t in[np.linspace(0,1,160)]]); M_=X-A(0,0,40)*0; T=cKDTree(X)
    for p in o[0]:
        v=p.v/K; m=len(v) if not hasattr(p,'lk') else p.lk[0]; q=v.reshape(m,-1,3); r=q[:,0]; d,i=T.query(r); k=np.clip(1.6-np.maximum(d-24,0)/9,0,1); n_=nrm(A(0,0,1)*.25+(r-A(0,0,0))*[1,1,0]/np.linalg.norm(r[:,:2],axis=1,keepdims=True)); p.v=((q-(n_*(13*k)[:,None])[:,None]).reshape(-1,3)*K).astype(p.v.dtype)
    return o
def kragen(): return kragenfell()[0]
def geschirr():
    """two broad leather straps over the wool, from the neck to a bronze plate between the shoulder blades: they break the pale disc seen from above"""
    out=[]; hm=128.
    for s in(1,-1):
        t=np.linspace(0,1,int(190/V))[:,None]; v=np.linspace(-1,1,int(26/V))[None]; ph=np.pi-s*lerp(1.50,.10,t**.85); L=lerp(18,hm,t**1.15); C=MAN.at(ph,L)[:,0]; T=nrm(np.gradient(C,axis=0)); T=np.stack([gaussian_filter(T[:,i],6/V,mode='nearest') for i in range(3)],-1); N0=nrm(np.cross(MAN.at(ph+.02,L)[:,0]-MAN.at(ph-.02,L)[:,0],MAN.at(ph,L+2)[:,0]-MAN.at(ph,L-2)[:,0])); N0=N0*np.sign((N0*(C*[1,1,0]+A(0,0,60))).sum(1))[:,None]; N0=nrm(np.stack([gaussian_filter(N0[:,i],6/V,mode='nearest') for i in range(3)],-1)); N0=N0*np.sign((N0*(C*[1,1,0]+A(0,0,60))).sum(1))[:,None]; W=nrm(np.cross(T,N0)); wd=13.5; P=C[:,None]+W[:,None]*(v*wd)[...,None]; N=np.broadcast_to(N0[:,None],P.shape); e=(1-np.abs(v))*wd+0*t; tr=S_(4.4,3.2,e); d=27+1.5*tr-1.*np.exp(-((e-5.6)/.9)**2)+.9*leather(P,31+s,.9)-3.*np.abs(v)**3
        out.append(cloth(P,N,5,d,lerp(hexc('#4a2a17')*(1+.35*noise(P,.09,5))[...,None],TRIM*.85+0*P,(.8*tr)[...,None]),0,'chest','geschirr',.62)); G_=P+N*d[...,None]; m=v.shape[1]//2
        for k in np.linspace(.08,.90,8): i=int(k*(len(t)-1)); out.append(rivet(G_[i,m],N[i,m],3.4,'chest'))
    c=MAN.at(np.array([np.pi]),np.array([hm]))[0]; n=nrm(A(-1,0,.12)); M=axis(n); a=np.linspace(-np.pi,np.pi,int(170/V))[:,None]; r=np.linspace(0,1,int(30/V))[None]; R_=25*(1+.05*np.cos(4*a)); P=c+n*35+(M[:,1]*np.cos(a)[...,None]+M[:,2]*np.sin(a)[...,None])*(r*R_)[...,None]; N=np.broadcast_to(n,P.shape); d=4*np.sqrt(np.clip(1-r**2,0,1))+2.*S_(.78,.86,r)+3.4*S_(.42,.30,r)+hammer(P,9,.8); out.append(patina(cloth(P,N,4,d,relief(d,2.,7.,BRZ),0,'chest','geschirr',.42,metal=.95),4,.7))
    return out
def torso(vox):
    g=S3((-95,-140,400),(122,140,740),vox); g.ell((0,0,640),(72,112,80),1); g.ell((12,0,565),(80,96,80),34); g.ell((14,0,495),(78,92,60),30)
    for s in(1,-1): g.ell((44,s*46,634),(40,50,44),20); g.cap((-8,s*34,712),(-8,s*108,660),32,40,24)
    g.cap((-4,0,670),(0,0,712),46,40,24); return g
def leib():
    """dark leather vest over a bare throat, three broad bronze bands all round"""
    g=torso(V); g.cut(lambda P:np.maximum(412-P[:,2],P[:,2]-(660-.55*P[:,0]))); g.band(lambda P:leather(P,3,.9)+1.2*noise(P,.05,5)); T=g.mesh('tunic','chest',hexc('#2b211d'),1,1,rough=.8); T.mott(.4,5); h=torso(V); h.cut(lambda P:np.maximum(600-P[:,2],P[:,2]-730)); h.d=h.d+3.; h.band(lambda P:.5*noise(P,.10,3)+.25*noise(P,.4,4)); s_=h.mesh('haut','chest',SKN,1,1,rough=.55); s_.mott(.22,3); out=[T,s_]
    a=np.linspace(-np.pi,np.pi,int(900/V))[:,None]; rg=np.random.default_rng(4)
    for i,(z0,z1,o) in enumerate(((606,656,14),(560,614,11),(512,570,8))):
        v=np.linspace(0,1,int(90/V))[None]; dip=-10*np.cos(a)*(np.cos(a)>0)+3*np.cos(2*a); z=lerp(z1,z0,v)+dip; L=np.interp(-z,-BR.p[1][1][:,1],BR.p[1][0]); P=BR.at(a+0*v,L); N=nor(P,(4,0)); w=z1-z0; q=(v-.5)*w; e=w/2-np.abs(q); d=2.4*S_(6.5,5.,e)-1.1*np.exp(-((e-9)/1.4)**2)+2.2*np.sqrt(np.clip(1-(2*v-1)**2,0,1))+0*L+.55*hammer(P*1.7,i*7,1.)+.5*noise(P,.12,4)-1.6*np.clip(np.abs(noise(P,.035,i+9))*-6+.7,0,1); p=cloth(P,N,4.5,o+d,relief(d,-.8,4.6,BRZ*.80,BRZ*.52),0,'chest' if i<2 else 'spine','panzer',.42,metal=.95); out.append(patina(p,i,.85)); G_=P+N*(o+d)[...,None]
        for k in range(16):
            j=int((k+.5)/16*(len(a)-1))
            for m in(.10,.90): out.append(rivet(G_[j,int(m*(v.shape[1]-1))],N[j,int(m*(v.shape[1]-1))],2.7,'chest' if i<2 else 'spine'))
    return out
def gurt_():
    out=[]; n=int(900/V)
    def wrap(z0,z1,off,f_,tilt=0.,name='gurt',team=0.,rough=.62):
        a=np.linspace(-np.pi,np.pi,n)[:,None]; v=np.linspace(0,1,int(90/V))[None]; z=lerp(z1,z0,v)+tilt*np.sin(a); L=np.interp(-z,-TOP.p[1][1][:,1],TOP.p[1][0]); P=TOP.at(a+0*v,L); N=nor(P,(4,0)); w=z1-z0; q=(v-.5)*w; d,c=f_(P,q,w); return cloth(P,N,5,off+d,c,team,'hips',name,rough)
    lf=lambda P,q,w:(1.7*(np.abs(q)>w*.40)-1.*np.exp(-((np.abs(q)-w*.33)/1.)**2)+leather(P,3,.8),np.where((np.abs(q)>w*.40)[...,None],TRIM,hexc('#4c2814'))+0*P)
    out.append(wrap(462,508,12,lf))
    sf=lambda P,q,w:(3.2*np.abs(np.sin(q*.23+1.8*noise(P*[1,1,.4],.02,3)))**.6+4*np.sqrt(np.clip(1-(2*q/w)**2,0,1)),CLOTH*(.75+.5*np.abs(np.sin(q*.23+1.8*noise(P*[1,1,.4],.02,3)))+.3*noise(P,.4,3))[...,None])
    out.append(wrap(440,472,11,sf,12,'sash',1.,.92)); fx=float(TOP.at(np.array([0.]),np.array([TOP.len(0,484)]))[0,0]); out.append(ochse(A(fx+15,0,486),1.18,'hips',horn_=[(6,12,18,6.6),(6,20,19,6.4),(7,29,15,5.8),(9,37,12,4.9),(11,43,17,3.6),(12,45,25,2.2),(12,44,31,.8)]))
    # cream rope slung to his right, two ambers
    pt=lambda y,z,o:A(4+94*np.sqrt(max(1-(y/118.)**2,.02))+o,y,z); e=pt(-54,428,17)
    out+=cord([pt(-20,462,16),pt(-40,452,19),e],3.4,'hips','kordel',CREAM*.85,ply=3); out+=cord([e,pt(-84,420,16),pt(-104,440,12),A(24,-116,462)],3.2,'hips','kordel',CREAM*.85,ply=3); out.append(ball(e,8,'hips',CREAM*.8,'kordel',14,0,.8))
    out+=cord([e,pt(-50,416,19),pt(-48,404,20)],2.,'skirtF','kordel',CREAM*.8,ply=3); out+=cord([e,pt(-68,404,19),pt(-74,376,20)],2.,'skirtF','kordel',CREAM*.8,ply=3)
    for y,z,l,r in((-48,404,40,11.5),(-74,376,44,12.5)): q=pt(y,z,20); out.append(sleeve(q+A(0,0,-2),(0,0,-1),4.4,7,'skirtF',groove=False)); out.append(drop(q+A(0,0,-4),l,r,'skirtF'))
    return out
def rock():
    """red woollen kilt, wrapped over in front, one bold stepped line all round"""
    out=[]; kk_=19*40/(2*np.pi); pat=lambda P,ph,L,H_:(lambda w:stair(ph*kk_+w[0]+3*16,P[...,2]+w[1]-252-0*L,16.,lambda c:np.abs(((c+6)%12)-6),0)&(H_-L>16))(warp(P,ph,L,61))
    def pat(P,ph,L,H_):
        w0,w1=warp(P,ph,L,61); u=ph*kk_+w0; z=P[...,2]+w1-250; f=lambda c:np.abs(((c+5)%10)-5)*1.; return stair(u,z,19.,f)&(H_-L>14)
    hemz=lambda ph:np.interp(np.abs(((ph+np.pi)%(2*np.pi))-np.pi),[0,.6,1.57,2.4,np.pi],[SK.len(0,214),SK.len(0,220),SK.len(1,226),SK.len(2,222),SK.len(2,218)])
    n1,n2=int(1000/V),int(420/V); ph=np.linspace(-np.pi+.35,np.pi+.35,n1)[:,None]*1.; ph=ph-np.pi; v=np.linspace(0,1,n2)[None]; H_=hemz(ph)+4*np.sin(ph*5); L=lerp(6,H_,v); p,Q,N=tuch(SK,ph+0*v,L,H_,'hips','rock',pat,(8,2.,13.,60,330),kk_,edge=0,sd=71,rib=1.25); out.append(p)
    # the outer flap that crosses the front
    n3=int(230/V); u=np.linspace(-1,1,n3)[:,None]; ph=lerp(-.52,1.05,(u+1)/2)+0*v; H2=hemz(ph)+16*np.exp(-((ph+.25)/.30)**2); L=lerp(6,H2,v); P0=SK.at(ph,L); SK2=Robe([(a+9,z) for a,z in((90,480),(94,450),(98,380),(101,300),(106,170))],[(a+7,z) for a,z in((96,480),(106,450),(130,380),(144,300),(152,170))],[(a+7,z) for a,z in((72,480),(80,450),(92,380),(98,300),(100,170))],4,.88)
    fl=lambda P,ph,L,H_:pat(P,ph,L,H_)&(ph>-.30); p,Q,N=tuch(SK2,ph,L,H2,'hips','rock',fl,(8,1.5,9.,60,330),kk_,edge=0,sd=83,rib=1.25); out.append(p)
    # diagonal drapery from the belt to his left hip
    t=np.linspace(0,1,int(190/V))[:,None]; w=np.linspace(-1,1,int(64/V))[None]; ph=lerp(-.35,1.75,t); zc=lerp(456,384,t**1.2); hw=lerp(16,30,t); Z=zc+w*hw; L=np.interp(-Z,-SK2.p[1][1][:,1],SK2.p[1][0]); P=SK2.at(ph+0*w,L); N=nor(P,(4,0)); f=np.abs(np.sin(w*5.2+2.2*noise(P*[1,1,.5],.016,5)+t*1.5))**.6; kk=knit(P,ph*120+0*w,L); d=5+6.5*f+4*np.sqrt(np.clip(1-w**2,0,1))+kk; out.append(cloth(P,N,4.5,d,CLOTH*(.70+.5*f+.3*kk+.2*noise(P,.3,4))[...,None],1.,'hips','rock',.92))
    return out
def arme():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        p=arm_pts(s); w=p[-1][0]; g=S3(w+A(-100,-100,30),w+A(60,70,310),V); g.limb(p,10); m=lambda x,y,z:A(x,s*y,z)
        g.ell(m(-6,124,640),(46,36,46),12); g.limb([(m(14,132,600),24,24),(m(24,143,566),27,26),(m(20,147,536),18,18)],8); g.limb([(m(-30,128,606),22,22),(m(-36,142,566),24,23),(m(-24,148,526),15,15)],8); g.limb([(m(0,166,520),13,13),(m(12,170,488),17,16),(m(24,162,450),12,12)],9)
        g.band(lambda P:.55*noise(P,.11,3)+.22*grain(P,3)-1.*np.exp(-((noise(P*[1,1,.35],.05,8))/.05)**2)*.5,8); g.cut(lambda P:398-P[:,2]); a=g.mesh('haut','arm'+n,SKN,1,1,rough=.55); q=px(a); a.col=a.col*(1+.16*noise(q,.05,2)+.12*noise(q,.2,3))[:,None]; out.append(a)
        e=lerp(p[2][0],p[3][0],.12); f=lerp(p[3][0],p[4][0],.92)
        def fn(t,a_,L):
            r_=np.interp(t,[0,1],[40,28]); u=a_*r_; bd=lambda x0,x1:S_(x0,x0+.012,t)*S_(x1,x1-.012,t); b=bd(.0,.30)+bd(.32,.72)+bd(.74,1.); k=key(u+s*3+100,(.70-t)*L,.36*L/7.)*bd(.34,.70)*(np.abs(a_-.3*s)<1.5); k0=S_(.012,.03,t)*S_(.075,.055,t)+S_(.92,.94,t)*S_(.99,.975,t)+S_(.245,.26,t)*S_(.295,.285,t); P=np.stack([np.cos(a_)*30,np.sin(a_)*30,t*L+s*99],-1); return 3.*b+2.7*k+1.8*k0+.8*hammer(P,s,.9)+1.6*np.sqrt(np.clip(1-((t-.15)/.14)**2,0,1))
        b=rohr([(e,38.5),(lerp(e,f,.35),36.5),(lerp(e,f,.7),31),(f,26)],'fore'+n,'schiene',fn,BRZ,.95,.40,m=280,cf=lambda t,a_,c:relief(fn(t,a_,120.),2.2,6.0,BRZ*.88),n=190); out.append(patina(b,int(5+s),.7))
        ax=nrm(f-e); M=axis(ax)
        for tt,rr in((.055,41),(.27,39),(.955,29)):
            for q in np.linspace(0,2*np.pi,9)[:-1]: dr=M[:,1]*np.cos(q)+M[:,2]*np.sin(q); out.append(rivet(lerp(e,f,tt)+dr*rr,dr,2.6,'fore'+n))
        out.append(faust(w,s,1.02,SKN,n))
    return out
def beine():
    out=[]
    for s,n in((1,'L'),(-1,'R')):
        out+=bein(s,n,(4,50,420,66,52),(4,92,215,62,54),(-4,108,150,38,36),(-4,112,0),16,hem=138,cuff=164,cufr=(54,52),puff=1.25,top=146,sc=1.0,sh=.88,cufL=30,boot=hexc('#4a3320')); a=A(-4,s*108,140); b=A(-6,s*110,70)
        def fn(t,a_,L):
            fr=np.maximum(np.abs(a_)/.80,np.abs(t-.5)/.47); pl=S_(1.,.965,fr); P=np.stack([np.cos(a_)*34,np.sin(a_)*34,t*L+s*77],-1); return pl*(2.6+1.8*S_(.88,.92,fr)+1.9*np.exp(-(a_/.07)**2))+(1-pl)*(1.*leather(P,s,.9)+1.8*(S_(.06,.045,t)+S_(.94,.955,t)))+.8*pl*hammer(P,s+9,.9)
        def cf(t,a_,c): fr=np.maximum(np.abs(a_)/.80,np.abs(t-.5)/.47); pl=S_(1.,.965,fr)[...,None]; return lerp(hexc('#4a3320')*1.25+0*c,relief(fn(t,a_,80.),1.6,5.,BRZ*.82),pl)
        g=rohr([(a,41.5),(lerp(a,b,.5),38),(b,34)],'shin'+n,'greave',fn,BRZ,.95,.44,m=240,cf=cf,n=140); k=np.abs(g.col-hexc('#4a3320')*1.25).sum(1)<.02; g.metal=np.where(k,0.,.95); g.rough=np.where(k,.7,.44); out.append(patina(g,int(3+s),.55))
    return out
def malung(P,L):
    """red band across the brow"""
    y=P[:,1]-L[9][1]; x=np.abs(P[:,0]); return np.clip((1.15-np.abs(y-.35-.04*x))/.18,0,1)*np.clip((7.2-x)/.4,0,1)*(P[:,2]>L[9][2]-6)
def kopf_():
    out,m=H.kopf('axt',(EX,EY,EZ),SC,level=2,neck=-14,paint=malung,photo=.8,skin=SKN); keep=px(m)[m.f].mean(1)[:,2]>650; m.f=m.f[keep]; out.append(H.brauen(m,300,1.2,ln=1.15,r=.055)); return out,m
def vorb():
    if HP.KM is None: HP.KM=kopf_(); HP.EZ=EZ; HP.SC=SC; HP.PQ=kragenfell()[1:]
    return HP.KM
def kopf(): return vorb()[0]
def haar():
    """hair combed back into one heavy braid down the back"""
    out,m=vorb(); out=[]; g=HP.Huelle(13); e=m.eyes; P=m.P0; v=m.v/K; z0=EZ+24; sk=v[np.abs(v[:,2]-z0)<4]; xf,xb=sk[:,0].max(),sk[:,0].min(); hw=np.abs(sk[:,1]).max(); c_=A((xf+xb)/2,0,z0)
    out+=maehne(g,c_,(xf-xb)/2+1,hw+1,z0,0,lambda q:np.interp(q,[0,.8,1.6],[80,76,60]),HAIR,von=1.72,eng=.10,auf_=2.,wave=2.6,sd=9,hoch=4.)
    hl=((P[:,1]-e[1])-np.interp(np.abs(P[:,0]),[0,3,5.5,7,8],[6.6,6.4,5.,1.2,-2.5]))>0; back=(P[:,2]<-1.2)&(P[:,1]>e[1]-4.8); k=(hl&(P[:,1]>e[1]+.5))|back; sc_=m.copy(); q_=px(m); an_=np.arctan2(q_[:,1]*1.,np.abs(q_[:,2]-EZ)+30)*30; rl=np.abs(np.sin(an_*1.25+2.2*noise(q_,.03,5)+1.2*noise(q_*[.3,1,.3],.25,6)))**.7; sc_.v=m.v+m.normals()*((1.8+2.4*rl)[:,None])*K; sc_.f=m.f[k[m.f].all(1)]; sc_.col=sc_.col*0+HAIR*(.45+.95*rl)[:,None]; sc_.rough[:]=.7; sc_.name='haarkern'; out.append(sc_)
    F=gleiten(g,A(xb-2,0,z0+18),np.pi,np.pi,7.,8.,292,60,c_); pth=F[::6]; u=np.linspace(0,1,len(pth)); out+=braid([tuple(q) for q in pth],np.interp(u,[0,.12,.5,.92,1],[13,21,20,14,11]),'head','zopfH'); C=spline(pth,200); T=nrm(np.gradient(C,axis=0)); out.append(sleeve(C[186],T[186],15,24,'head')); out.append(quaste(C[-2],74,13,420,'head','zopfH',HAIR,12))
    return out
def bart_():
    vorb(); HP.BL=2.0; out=HP.bart_(); m=HP.KM[1]; lo=m.lm[152]; 
    for s in(1,-1):
        pth=[lo+A(2,s*13,-12),lo+A(8,s*18,-38),lo+A(20,s*17,-66),lo+A(32,s*13,-96),lo+A(37,s*9,-124),lo+A(37,s*7,-140)]; out+=braid([tuple(q) for q in pth],[8,9.5,11,10.5,8.5,6],'head','zopfV',up=(1,0,0)); C=spline(np.array(pth,float),200); T=nrm(np.gradient(C,axis=0)); out.append(sleeve(C[62],T[62],11.6,18,'head')); out.append(quaste(C[-3],26,6.5,120,'head','zopfV',HAIR,int(60+s)))
    return out
def axt():
    b='itemR'; cx=1567; cz=880.; box=(1500,266,1668,446); g=blatt(SHEET,box,cx,cz,b,6.4,12,keep=lambda X,Y:~((X<1583)&(X>1547)&(Y>332))); ou=lambda P:map_coordinates(g.outline,[(cz-P[:,2]-box[1])*4,(P[:,0]+cx-box[0])*4],order=1,mode='constant',cval=0.); bi=lambda P:map_coordinates(g.bild,[(cz-P[:,2]-box[1])*4,(P[:,0]+cx-box[0])*4],order=1,mode='constant',cval=0.)*S_(3,7,ou(P))
    g.limb([(A(-4,0,cz-314),10,10),(A(-26,0,cz-314),8.5,8.5),(A(-62,0,cz-315),.8,.8)],2); g.cap((0,0,cz-290),(0,0,cz-334),14.5,14.5,3)
    g.band(lambda P:.7*hammer(P,3,1.)+2.2*bi(P)+.7*np.exp(-((ou(P)-12)/1.6)**2),5); m=g.mesh('klinge',b,BRZ,1,1,rough=.38,metal=.95); q=px(m); rb=bi(q); m.col=lerp(relief(rb,.0,.8,BRZ),BRZ*.9,(q[:,0]<16)[:,None]*1.); m.rough=np.zeros(len(m.v))+.5-.14*rb; ed=S_(8,2,ou(q))*(q[:,0]>20); m.col=lerp(m.col,hexc('#cfa65a'),(ed*.6)[:,None]); out=[patina(m,2,.6)]
    n=800; z=cz-np.linspace(326,870,n); C=np.stack([0*z,0*z,z],-1); yv=cz-z; wr=lambda y:sum(S_(a,a+3,y)*S_(c,c-3,y) for a,c in((350,414),(468,548),(630,790))); sh=tube(C*K,9.6*K,n=n,m=40,raw=True,disp=lambda t,a:K*(lambda y,w:w*(1.6+1.3*np.abs(np.sin((y/13.+a/(2*np.pi))*np.pi))**.4)+(1-w)*(.6*np.sin(a*5+2*np.sin(y*.05))+.5*np.sin(a*9+y*.02)))(lerp(326,870,t),wr(lerp(326,870,t))),col=hexc('#3a271b'),rough=.75,bone=b,name='schaft'); yy=cz-px(sh)[:,2]; sh.col=lerp(sh.col,0*sh.col+hexc('#4a2418'),wr(yy)[:,None])*(1+.4*noise(px(sh)*[1,1,.3],.3,3))[:,None]; out.append(sh)
    for y0,y1,r in((336,352,13.5),(566,578,13),(856,900,15)): out.append(patina(rohr([(A(0,0,cz-y0),r),(A(0,0,cz-y1),r)],b,'zwinge',lambda t,a,L:2.2*((t<.14)|(t>.86))+hammer(np.stack([np.cos(a)*12,np.sin(a)*12,t*L+y0],-1),4,.5),m=70),4))
    out.append(ball((0,0,cz-899),15,b,BRZ,'zwinge',18,.95,.35,np.diag([1,1,.5]))); out.append(ball((0,0,cz-290),14.5,b,BRZ,'zwinge',18,.95,.35,np.diag([1,1,.5])))
    return anlegen(out,(0,0,cz-655),grip(WR*[1,-1,1],-1,1.02))
SCUFF=dict(tunic=.8,gurt=.9,stiefel=1.1,sohle=.7,riemen=.9,hose=.45)
GROUPS=dict(kragen=kragen,geschirr=geschirr,leib=leib,gurt=gurt_,rock=rock,arme=arme,beine=beine,kopf=kopf,haar=haar,bart=bart_,axt=axt)
MALEN=True
def load(which=None):
    out=sum([pickle.load(open(f'{CACHE}/{k}.pkl','rb')) for k in(which or GROUPS)],[])
    if which is None and MALEN: import farbe; farbe.malen(out,'axttraeger.png',CX[:3],ROW,no=('gurt',))
    for p in out:
        k=np.broadcast_to(np.asarray(p.metal),(len(p.v),))>.5; p.col=np.where(k[:,None],p.col*A(1.02,.92,1.12),p.col)
    return anlegen_haar(out)
if __name__=='__main__': sys.modules['axttraeger']=sys.modules['__main__']; build(sys.modules['__main__'])
