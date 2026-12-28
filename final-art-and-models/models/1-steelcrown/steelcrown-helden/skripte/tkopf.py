"""Tamrin's head: bald, dark skin, dense short black beard with a few grey hairs."""
import skopf
from skopf import *
def masks(h):
    I=h.I; l=G2(I@LUM,5); yy,xx=np.mgrid[0:1500,0:1500].astype(np.float32); s=np.zeros((1500,1500),np.uint8)
    # beard: dark in the lower face; the outline in crop pixels keeps nostrils and hood out
    poly=np.array([(356,860),(372,960),(420,985),(480,975),(505,935),(560,905),(640,868),(700,850),(745,850),(800,868),(880,905),(935,935),(958,975),(1010,985),(1070,960),(1100,800),(1150,800),(1150,1100),(1075,1240),(990,1340),(880,1400),(740,1420),(600,1400),(480,1340),(390,1240),(318,1100),(312,800),(340,800)],np.int32); cv2.fillPoly(s,[poly],1); lips=np.zeros_like(s); cv2.fillPoly(lips,[np.array([(585,1005),(640,930),(735,925),(830,930),(895,1005),(830,1060),(735,1072),(640,1060)],np.int32)],1); soul=np.zeros_like(s); cv2.ellipse(soul,(738,1105),(70,34),0,0,360,1,-1)
    b=G2(s,14)*(1-G2(lips,7)*1.3).clip(0,1)*sst(.075,.030,G2(I@LUM,9)*1.0); b=np.clip(b*1.35,0,1)
    keep=np.zeros_like(s)
    for q in([(420,560),(560,520),(660,560),(665,700),(430,720)],[(800,560),(900,520),(1050,560),(1050,720),(800,700)],[(590,760),(735,700),(880,760),(880,880),(590,880)],[(570,990),(640,915),(830,915),(910,990),(830,1080),(640,1080)]): cv2.fillPoly(keep,[np.array(q,np.int32)],1)
    sk=np.zeros_like(s); cv2.ellipse(sk,(716,640),(362,466),0,0,360,1,-1); cv2.ellipse(sk,(735,900),(345,330),0,0,360,1,-1); m=G2(sk,12)*(1-sst(.12,.5,G2(b,6)))
    rim=sst(.62,.85,G2(I[...,2],3)/np.maximum(G2(I[...,0],3),1e-4))*(yy<760); m=m*(1-np.clip(G2(rim.astype(np.float32),16)*2.2,0,1))
    return b,G2(keep,8),m
def head():
    h=Head('tam',266,97,195.,off=0.); h.dark=.74; d_=np.load(GES+'/ict.npz'); ex_=list(d_['ex']); h.fit=h.fit+.17*(d_['EX'][ex_.index('eyeBlink_L')]+d_['EX'][ex_.index('eyeBlink_R')])+.12*(d_['EX'][ex_.index('eyeSquint_L')]+d_['EX'][ex_.index('eyeSquint_R')]); b,keep,m=masks(h); TONE=A(.150,.061,.035); p=h.skin(m,keep,TONE,.72); x,y=p.px.T; c=p.c; mxc=h.pix(np.array([[0,2.,8.]]))[0][0]; B=np.maximum(h.at(b,x,y),h.at(b,2*mxc-x,y)).clip(0,1)
    ear=h.lm[[234,454]][:,2].mean(); B=B*sst(ear-4.9,ear-3.3,c[:,2]); B=B*sst(-15.5,-11.5,c[:,1]-.0*c[:,2])
    # thickness of the beard: full on the chin, thin on lip and cheek
    cz=p.v[:,2]*100; full=sst(177.5,172.,cz); th=B*(.06+.62*full*sst(7.5,2.5,np.abs(p.v[:,1]*100))+.24*full); nn=p.normals(); cur=ridged(p.v,95,3,6); dn=np.array([0,0,-1.]); p.v=p.v+(nn*(th*(.85+.35*cur))[:,None]+dn*(-.10*th*full)[:,None])*c_
    dark=hexc('#15110f'); p.col=lerp(p.col,dark*(.7+.6*cur)[:,None],sst(.15,.6,B)[:,None]); p.rough=lerp(p.rough,.75,B)
    # shaved skull: a cool faint shadow of stubble
    sh=sst(178.5,181.5,cz)*sst(6.5,3.,c[:,2]-.5*np.clip(np.abs(c[:,0])-5,0,9)); p.col*=(1-.16*sh*(1-B))[:,None]*A(.98,1.,1.03)
    out=[p]
    def dirf(P,N): d=np.zeros_like(P); d[:,2]=-1.; d[:,0]=.25; d[:,1]=.35*np.sign(P[:,1])*np.clip(np.abs(P[:,1])*22,0,1)*(P[:,2]>1.735); return d
    def col(P,rg): g=(rg.uniform(size=len(P))<.12*np.exp(-(P[:,1]/.024)**2)*sst(1.775,1.755,P[:,2])*sst(1.67,1.70,P[:,2])); C=hexc('#14100e')*rg.uniform(.6,1.5,len(P))[:,None]; return np.where(g[:,None],hexc('#6f6964'),C)
    G=skopf.GAME; q=1. if G else max(ek.Q,.35); H1=h.hairs(p,sst(.35,.9,B),14000*q**.5,.72,.085,dirf,col,1,.9,.55,9,5,'beard'); lk=[h.hairs(p,sst(.45,.95,B)*sst(.0,.5,B),900,.95,.26,dirf,col,7,.5,.60,7,4,'locks',-.05)] if G else []; out.append(H1); out.append(h.hairs(p,sst(.05,.4,B)*sst(.95,.5,B),4200,.45,.035,dirf,col,2,.5,.35,5,3,'beard'))
    # brows
    xb=sst(.045,.018,h.at(G2(h.I@LUM,3),x,y)); br=((y>505)&(y<610)&(((x>425)&(x<655))|((x>800)&(x<1050))))*xb*(p.nn[:,0]>.2); up=lambda P,N:np.stack([0*P[:,0],np.sign(P[:,1])*1.,.35-9*np.clip(np.abs(P[:,1])-.035,0,1)],1); out.append(h.hairs(p,br.astype(float),600,.62,.026,up,lambda P,rg:hexc('#120d0b')*rg.uniform(.6,1.4,len(P))[:,None],3,.12,.25,6,4,'brow'))
    if G:      # one part for skin and short hairs, so that they are baked together
        from foot import merge
        if skopf.LOW: out=[p]; p.v=p.v+p.normals()*(.0016*sst(.35,.9,B))[:,None]
        else:
            f=p.f; f=np.c_[f,f[:,2:3]] if f.shape[1]==3 else f; o=0; V=[];F=[]
            for x in out: g=x.f if x.f.shape[1]==4 else np.c_[x.f,x.f[:,2:3]]; F.append(g+o); V.append(x.v); o+=len(x.v)
            cat=lambda k:np.concatenate([getattr(x,k) for x in out]); m=Part(np.concatenate(V),np.concatenate(F),cat('col'),cat('rough'),0.,bone='head',name='skin'); m.mat='skin'; m.wfun=neckw; out=[m]
    return out+lk+h.eyes('#1c100a','#0b0705','#2a190d','#6b5f56')+[h.lashes()]
