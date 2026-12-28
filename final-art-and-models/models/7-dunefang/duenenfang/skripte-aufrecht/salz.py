"""Skull hyena, second Dunefang hero (sheet 23): bone mask, salt crystals down the back, torn golden cloth, great rusty chain mace.
FIG=salz V=1.0 python3 salz.py [parts]"""
import os,sys,pickle; os.environ['FIG']='salz'
from fell import *; import hyaene as H0
TAN=hexc('#ad7f56'); TAN2=hexc('#7a573b'); SPOT=hexc('#2a1d16'); SKIN=hexc('#40322c'); BONE=hexc('#d3b78f'); BRONZE=hexc('#7a5230')
row_=lambda P:ZB-P[:,2]; side_=lambda P:X0-P[:,0]
J=dict(hips=pc(645,0,480),spine=pc(650,0,430),chest=pc(650,0,365),neck=pc(650,0,300),head=pc(560,0,262),armL=pc(640,95,335),foreL=pc(640,110,440),handL=pc(592,118,545),armR=pc(630,-90,335),foreR=pc(560,-125,388),handR=pc(490,-140,335),thigh=pc(640,50,510),shin=pc(600,88,608),foot=pc(695,85,665),toes=pc(612,105,748))
GRIP=A(.613,-.6,1.85)/K; SHAFT=nrm(A(.724,-.645,.245)); TIP=GRIP+SHAFT*(.648/K)
LEG=[((640,45,498),46,36),((622,64,540),43,36),((602,82,585),35,30),((612,90,612),26,25),((655,89,636),21,20),((690,86,658),16.5,15),((684,92,690),14.5,14.5),((655,99,724),15.5,16.5)]
ARML=[(pc(640,88,322),33,29),(pc(642,100,372),31,28),(pc(640,110,432),27,24),(pc(626,113,462),25,22),(pc(608,116,500),19,18),(pc(594,118,536),15,14)]
ARMR=[(pc(632,-84,322),33,29),(pc(604,-108,362),29,27),(pc(566,-124,390),26,25),(pc(545,-128,380),25,23),(pc(515,-135,356),19,19),(pc(494,-139,338),14.5,14.5)]
def body_sd(vox,fine=False,m=9.,arms=True):
    e=m-9.; g=S3((-135-e,-170-e,-6-e),(165+e,170+e,560),vox,m=m)
    g.ell(pc(632,0,350),(58,62,74),1); g.ell(pc(655,0,295),(54,66,46),24); g.ell(pc(622,0,425),(48,54,50),24); g.ell(pc(634,0,482),(50,60,40),20)
    g.cap(pc(645,0,280),pc(566,0,256),42,29,20,1.0); g.cap(pc(610,0,300),pc(556,0,276),30,22,14)
    for s in(1,-1):
        g.ell(pc(592,s*28,325),(26,30,28),12); g.cap(pc(640,s*25,262),pc(645,s*70,295),28,30,20); g.ell(pc(676,s*36,480),(28,30,34),14); g.limb([(pc(p[0],s*p[1],p[2]),a,b) for p,a,b in LEG],8); g.ell(pc(590,s*80,590),(20,21,26),10); g.ell(pc(640,s*92,612),(24,16,24),10); g.cap(pc(692,s*86,640),pc(702,s*86,662),8,11,8)
    if not arms: return g
    g.limb(ARML,12); g.limb(ARMR,12); g.ell(pc(628,106,365),(21,21,34),10); g.ell(pc(655,104,385),(18,22,34),10); g.ell(pc(622,112,455),(25,22,22),10); g.ell(pc(596,-112,354),(27,24,22),10); g.ell(pc(548,-126,386),(24,23,24),10); return g
H0.body_sd=body_sd
for k,v in dict(GRIP=GRIP,TIP=TIP,SHAFT=SHAFT).items(): setattr(H0,k,v)
def flow_body(P,N):
    T=np.tile(A(-.30,0,-1.),(len(P),1)); T[P[:,2]>ZB-300]=A(-1.,0,-.6)
    def seg(a,b,r): d=b-a; t=np.clip((P-a)@d/(d@d),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=1)<r,nrm(d)
    for a,b,r in((J['armL'],J['foreL'],44),(J['foreL'],J['handL'],36),(J['armR'],J['foreR'],44),(J['foreR'],J['handR'],36)): m,d=seg(a,b,r); m&=np.abs(P[:,1])>66; T[m]=d*.9+A(0,0,-.35)
    for s in(1,-1):
        for a,b,r in((J['thigh'],J['shin'],54),(J['shin'],J['foot'],40),(J['foot'],J['toes'],30)): m,d=seg(a*[1,s,1],b*[1,s,1],r); m&=(P[:,2]<ZB-520)&(P[:,1]*s>0); T[m]=d*.7+A(-.3,0,-.7)
    return T
def furcol(P):
    w=np.stack([noise(P,.10,k) for k in(1,2,3)],-1); sp=worley(P*[1,1,.8]+3*w,16,3,.88); k=np.clip(-sp*11+.7+.5*noise(P,.35,5),0,1); r=row_(P); k=k*np.where(r>690,.25,1); c=lerp1(TAN,TAN2,np.clip(.45+1.1*fbm(P,.025,4,7),0,1)); inn=np.clip(.55-np.abs(P[:,1])/50,0,.4)*(r>500); return lerp(c,SPOT,(k*.92)[:,None])*(1-inn)[:,None]
def fur_keep(P):
    r=row_(P); k=r<733
    for a_,b_,t0,t1 in((J['foreL'],J['handL'],.02,.78),(J['foreL'],J['handL'],.98,9),(J['foreR'],J['handR'],.22,.9)): d=b_-a_; t=(P-a_)@d/(d@d); k&=~((t>t0)&(t<t1)&(np.linalg.norm(P-a_-np.clip(t,0,1.4)[:,None]*d,axis=1)<34))
    return k
def body():
    g=body_sd(V*.9); p=g.mesh('koerper','chest',TAN,1,1,rough=.85); q=p.v/K; N=p.normals(); T=nrm(flow_body(q,N)); T=nrm(T-N*(T*N).sum(1,keepdims=True)); s=streak(q,T,.26,3,5,2.4); p.v=p.v+N*K*np.where(fur_keep(q),1.1*s,-1.5)[:,None]; p.col=np.clip(furcol(q)*(.62+.22*s)[:,None],.004,1); return [p]
def fur():
    m=body_sd(2.).mesh('koerper','chest'); L=lambda P:np.interp(row_(P),[240,300,360,440,560,650,735],[20,17,13,16,15,11,6]); return [coat(m,int(200000/V**1.5),flow_body,L,lambda P:np.interp(row_(P),[240,340,560,735],[.62,.5,.55,.34])*max(1,V**.6),.19,furcol,11,fur_keep)]
# ---------- skull
def skull_sd(vox):
    g=S3(pc(566,-40,322),pc(480,40,212),vox,m=7)
    g.ell(pc(544,0,246),(26,25,20),1,rot('y',0)); g.cap(pc(531,0,253),pc(497,0,274),16,9,8,1.05); g.ell(pc(490,0,275.5),(7,8.5,7),3); g.cap(pc(526,0,232),pc(556,0,225),4,4,7)
    for s in(1,-1):
        g.cap(pc(512,s*6,248.5),pc(528,s*25,236),4.2,3.4,7); g.cap(pc(515,s*18,264),pc(553,s*29,252),4.6,4.4,8); g.cap(pc(527,s*26,238),pc(534,s*28,257),3.,3.2,7); g.cap(pc(499,s*8.6,280),pc(534,s*16.5,274),4.2,4.6,6)
        g.ell(pc(515.5,s*17,251.5),(11,10,6.2),2.2,rot('x',s*33),op='-'); g.ell(pc(541,s*33,246.5),(10,8,6),2,op='-'); g.ell(pc(488.5,s*3.5,271.5),(7,3.3,6),1,rot('x',s*22),op='-')
        g.cap(pc(503,s*13,262),pc(512,s*19,268),1.4,1.,1.5,op='-')
        a,b,c,d=pc(550,s*24,261),pc(545,s*19,283),pc(529,s*12,298),pc(516,s*5.5,307); g.cap(a,b,5.2,7,4); g.cap(b,c,7,5.4,4); g.cap(c,d,5.4,5,3)
    g.ell(pc(518,0,307.5),(7,8.5,5),4); g.cap(pc(500,0,284),pc(545,0,285),7.5,9,2,.6,op='-'); return g
def skull():
    g=skull_sd(V*.33); p=g.mesh('schaedel','head',BONE,1,1,rough=.55); q=p.v/K; N=p.normals(); w=q+np.stack([noise(q,.09,k) for k in(1,2,3)],-1)*4; cr=np.exp(-(noise(w,.055,31)/.022)**2)*np.clip(noise(q,.04,33)*2+.5,0,1); su=np.exp(-((q[:,1]+1.4*np.sin(q[:,0]*1.7)+.8*np.sin(q[:,0]*4.1))/.8)**2)*(row_(q)<262); pit=np.clip(noise(q,.55,5)-.35,0,1)
    p.v=p.v+N*K*(-1.0*cr-.8*su-1.*pit+.35*fbm(q,.12,4,8))[:,None]; c=np.clip(p.curv(4)*2.2,-1,1); dirt=np.clip(.35+1.3*fbm(q,.05,4,12)+.4*noise(q,.4,3),0,1); col=lerp1(BONE,hexc('#8f7350'),dirt*.75)*(1-.75*cr-.5*su-.5*pit)[:,None]*(1+.35*np.clip(c,0,1)-.75*np.clip(-c,0,1))[:,None]
    ho=np.zeros(len(q))
    for s in(1,-1): ho=np.maximum(ho,np.clip(1.35-np.linalg.norm((q-pc(518.5,s*16.5,251.5))/A(12,9.5,8.5),axis=1),0,.4)/.4); ho=np.maximum(ho,np.clip(1.4-np.linalg.norm((q-pc(491,s*3.2,271.5))/A(8,3.6,6.4),axis=1),0,.4)/.4)
    p.col=np.clip(lerp(col,hexc('#120c0a'),(ho*.93)[:,None]),.003,1); P=[p]
    for s in(1,-1):
        b=ball((0,0,0),3.3,'head',hexc('#0c0705'),'auge',36,0,.1); k=nrm(b.v)@nrm(A(.95,s*.28,-.08)); b.col=np.where((k>.80)[:,None],lerp(hexc('#8a3a08'),hexc('#f0a028'),np.clip((k-.80)/.17,0,1)[:,None]),b.col); b.col[k>.975]=.004; b.glow=np.where((k>.8)&(k<.975),.6,0); b.v=b.v+pc(521,s*16,252)*K; P.append(b)
        L=lambda px,y,r:pc(px,s*y,r); t=lambda a,b,r,bn,bend=(0,0,0):P.append(H0.tooth(a,b,r,bn,bend,hexc('#b99a68')))
        t(L(496.5,7.4,279),L(494,8.4,294.5),2.7,'head',(1.4,s*.4,0))
        for x,ln,r in((503.5,6.5,2.),(509.5,8.5,2.5),(516.5,8,2.5),(523,6,2.1),(529,5,1.9)): t(L(x,8.8+(x-500)*.24,281),L(x+.3,9.2+(x-500)*.25,281+ln),r,'head')
        for y in(1.5,4.4): t(L(491,y,280),L(489.8,y,286.5),1.5,'head')
        t(L(518,6.6,303),L(511.5,7.6,289.5),2.5,'jaw',(1.2,s*.5,0))
        for x,r0,ln,r in((524.5,299.5,7.5,2.2),(530.5,295,8,2.4),(536.5,290,7,2.2)): t(L(x,8.+(x-515)*.45,r0),L(x-2.5,8.6+(x-515)*.46,r0-ln),r,'jaw')
        for y in(1.4,4.): t(L(512.8,y,304.5),L(510.5,y,298),1.4,'jaw')
    g=S3(pc(568,-24,318),pc(512,24,262),V*.45,7); g.cap(pc(553,0,287),pc(531,0,293),11,8,5,.75); g.cap(pc(531,0,293),pc(518,0,299),7,5,4,.8); g.cap(pc(550,0,279),pc(518,0,293.5),1.,1.2,2.5,op='-'); g.band(lambda P:.25*noise(P,.9,3),4); P.append(g.mesh('zunge','jaw',hexc('#7c2f2a'),1,1,rough=.24)); return P
def kopf_sd(vox):
    g=S3(pc(612,-52,330),pc(520,52,198),vox,m=8); g.ell(pc(560,0,248),(25,31,28),1); g.cap(pc(566,0,255),pc(600,0,262),32,36,14); g.ell(pc(562,0,284),(17,21,20),10); g.ell(pc(547,0,293),(9,15,8),8); return g
def flow_head(P,N): r=row_(P); return np.stack([-1.+0*r,np.sign(P[:,1])*.06,-np.clip((r-235)/45,-.4,1.)],-1)
def kopf():
    g=kopf_sd(V*.7); p=g.mesh('kopf','head',TAN,1,1,rough=.85); q=p.v/K; p.col=np.clip(furcol(q)*.62,.004,1); d=side_(q)<553; p.col[d&(row_(q)>262)]=hexc('#1d1210'); return [p]
def headfur():
    m=kopf_sd(1.4).mesh('kopf','head'); kp=lambda P:side_(P)>np.where(row_(P)>262,551,546); L=lambda P:np.interp(side_(P),[546,570,600],[9,16,21]); o=[coat(m,int(70000/V),flow_head,L,.42*V**.3,.22,lambda P:furcol(P)*1.05,21,kp,'head',name='fell',curl=.08)]
    o.append(coat(m,int(9000/V**.5),lambda P,N:np.stack([-.6+0*P[:,0],np.sign(P[:,1])*.10,-1+0*P[:,0]],-1),lambda P:23+0*P[:,0],.75*V**.2,.3,lambda P:furcol(P)*1.15,22,lambda P:kp(P)&(row_(P)>240)&(np.abs(P[:,1])>6),'head',name='krause',curl=.14)); return o
def ear(s):
    nu,nv=int(130/V**.5),int(150/V**.5); u=np.linspace(0,1,nu)[:,None]; a=np.linspace(-np.pi,np.pi,nv)[None]; cen=pc(549,s*39,217); up=nrm(A(-.12,s*.28,1)); fw=nrm(A(.82,s*.5,.05)); fw=nrm(fw-up*(fw@up)); la=np.cross(up,fw)
    X=np.sin(a)*17.5*u; Z=np.cos(a)*21*u; dep=-9*(1-u**2)+1.5*np.sin(a*2)*u**2; P=cen+la*X[...,None]+up*Z[...,None]+fw*(dep+0*X)[...,None]
    if s>0: k=np.exp(-((a-.9)/.16)**2)*.24*u**1.5+np.exp(-((a+.5)/.1)**2)*.12*u**1.5; P=P-(P-cen)*k[...,None]
    P=P+fw*(1.0*noise(P,.14,5)[...,None]*u[...,None]); p=sheet(P*K,th=2.4*K,flip=False,edge=2.*K,col=TAN2,rough=.85,bone='head',name='ohr'); q=p.v/K; N=p.normals(); inn=(N@fw)>0; p.col=np.clip(np.where(inn[:,None],hexc('#2a1a15')*(1+.3*noise(q,.25,3))[:,None],TAN2*(.8+.2*noise(q,.3,4))[:,None]),.003,1)
    rg=np.random.default_rng(7); i=rg.integers(0,len(q),int(9000/V)); rad=np.r_[np.repeat(u,nv,1).ravel()]; rad=np.r_[rad,rad]; i=i[(~inn[i])|(rad[i]>.8)|(rg.random(len(i))<.35)]; T=up*.9-A(.5,0,0)+rg.normal(0,.2,(len(i),3)); return [p,strands(q[i],N[i],T,rg.uniform(4,9,len(i)),.30*V**.5,.2,'head','fell',np.where(inn[i][:,None],hexc('#3a2419'),TAN2),8)]
# ---------- salt crystals
def salt(low=False):
    """crystals grow from the nape down the back, big ones in the middle"""
    rg=np.random.default_rng(12); b=body_sd(2.4,False,30.,False); h=kopf_sd(2.); C=np.array([(560,222,17),(580,215,24),(605,212,32),(632,216,38),(660,228,40),(686,250,36),(705,278,27),(716,310,19),(719,345,13),(716,378,8)],float); U=lambda i,k:np.interp(i,np.arange(len(C)),C[:,k]); R=[];Dn=[];Ln=[];Ra=[]
    for n,l0,r0,sp in((64,1.,1.,.62),(100,.62,.66,1.0),(170,.28,.38,1.2)):
        i=rg.uniform(0,9,n); i=9*(np.arange(n)+rg.uniform(.1,.9,n))/n; y=np.clip(rg.normal(0,.55,n),-1,1)*sp; y=((np.arange(n)*.618)%1*2-1)*sp; o=np.stack([X0-U(i,0)-30*0,y*U(i,2),ZB-U(i,1)+10],-1); up=nrm(np.stack([-np.interp(i,[0,2,5,9],[.45,.62,1.05,1.25]),y*.62,np.interp(i,[0,3,6,9],[1.,1.05,.70,.25])],-1)+rg.normal(0,.10,(n,3)))
        o=o+up*30
        for _ in range(40): d=np.minimum(b.at(o),np.where((o>h.lo).all(1)&(o<h.lo+h.n*h.vox).all(1),h.at(o),99)); o=o-up*np.clip(d+4,-3,4)[:,None]*.7
        R.append(o);Dn.append(up);Ln.append(np.interp(i,[0,2,4,6,8,9],[34,54,62,52,36,24])*l0*rg.uniform(.75,1.2,n));Ra.append(np.interp(i,[0,2,4,6,9],[7,11,12.5,10.5,6.5])*r0*rg.uniform(.8,1.2,n))
    # shoulders of the neck: a sparser collar left and right, seen from the front
    n=44; sg=np.where(np.arange(n)%2,1,-1); i=rg.uniform(.8,4.2,n); y=rg.uniform(.75,1.25,n); up=nrm(np.stack([-.55+0*i,sg*y*1.05,.75+0*i],-1)+rg.normal(0,.12,(n,3))); o=np.stack([X0-U(i,0),sg*y*U(i,2)*1.0,ZB-U(i,1)+4],-1)+up*30
    for _ in range(40): d=np.minimum(b.at(o),np.where((o>h.lo).all(1)&(o<h.lo+h.n*h.vox).all(1),h.at(o),99)); o=o-up*np.clip(d+4,-3,4)[:,None]*.7
    R.append(o);Dn.append(up);Ln.append(rg.uniform(20,40,n));Ra.append(rg.uniform(5,9,n))
    R,Dn,Ln,Ra=map(np.concatenate,(R,Dn,Ln,Ra)); n=len(R); P=[]
    v=[];f=[];c=[];k0=0; t_=np.array([0,.10,.62,1.]); W=np.array([.80,1.,.93,.03]); PI=hexc('#d08468'); WH=hexc('#f6e2d8')
    for k in range(n):
        a=np.linspace(0,2*np.pi,7)[:6]+rg.uniform(0,1); X=nrm(np.cross(Dn[k],A(.2,.9,.1))); Y=np.cross(Dn[k],X); rr=Ra[k]*rg.uniform(.75,1.2,6); lt=Ln[k]*(t_[:,None]+np.array([0,0,1,0])[:,None]*rg.uniform(-.10,.10,6)[None]); off=(X*rg.normal(0,.2)+Y*rg.normal(0,.2))*Ra[k]
        ring=R[k]+Dn[k]*lt[...,None]+(X*(np.cos(a)*rr)[:,None]+Y*(np.sin(a)*rr)[:,None])[None]*W[:,None,None]+off*t_[:,None,None]; tone=rg.uniform(.75,1.1)
        for j in range(3):
            for e in range(6):      # flat facets: own points per face, finely divided for veins and worn edges
                q00,q01,q11,q10=ring[j,e],ring[j,(e+1)%6],ring[j+1,(e+1)%6],ring[j+1,e]; mu=2 if low else max(2,int(6*Ln[k]/40/V)+1 if j!=1 else int(14*Ln[k]/40/V)+2); mv=2 if low else max(2,int(5/V)+1); s,t=np.meshgrid(np.linspace(0,1,mu),np.linspace(0,1,mv),indexing='ij'); s=s[...,None];t=t[...,None]; g=(q00*(1-t)+q01*t)*(1-s)+(q10*(1-t)+q11*t)*s; h_=(t_[j]+(t_[j+1]-t_[j])*s)[...,0]; ed=np.maximum(np.abs(t[...,0]*2-1)**5,np.abs(s[...,0]*2-1)**7*.8); cc=lerp1(PI,WH,np.clip(-.05+.45*h_+.55*ed+.25*(e%2),0,1))*tone*np.interp(h_,[0,.2],[.45,1.])[...,None]; v.append(g.reshape(-1,3)); c.append(cc.reshape(-1,3)); f.append(grid_f(mu,mv)+k0); k0+=mu*mv
    v=np.concatenate(v); c=np.concatenate(c)*(1+.22*noise(v,.35,3)+.18*noise(v*[1,1,.4],1.1,4))[:,None]; p=Part(v*K,np.concatenate(f)[:,::-1],np.clip(c,.01,.95),rough=.30,bone='chest',name='salz'); p.kr=(R,Dn,Ln,Ra); p.glow[:]=.04; return [p]
# ---------- cloth
def band(c,w): return np.clip((1-np.abs(c)/w)*4,0,1)
def bleich(p,m,seed):      # pale unpainted linen applied on the gold
    q=p.v/K; m=np.clip(m*np.clip(.92+.6*noise(q,.25,seed),0,1),0,1); p.col=lerp(p.col,hexc('#b8967a')*(p.col.mean(1)/.30)[:,None],m[:,None]); p.team=p.team*(1-m); return p
def raute(u,v,a,b):        # nested diamonds, no hooks
    d=np.abs(u)/a+np.abs(v)/b; return np.maximum(band(d-.86,.16),band(d-.18,.24))
def mantle():
    P=[]; b=body_sd(2.6,False,34.); a=np.linspace(0,2*np.pi,int(900/V**.5),endpoint=False); nu=len(a); nv=int(260/V**.5); v=np.linspace(0,1,nv); deg=np.degrees(a); I=lambda ys:np.interp(deg,[0,30,60,90,125,155,180,205,235,270,300,330,360],ys)
    Up=np.stack([I([48,44,26,-2,-32,-50,-58,-50,-32,-2,26,44,48]),I([0,26,42,50,44,24,0,-24,-44,-50,-42,-26,0]),ZB-I([318,308,286,256,240,262,300,262,240,256,286,308,318])],-1)
    Lo=np.stack([I([62,58,42,4,-42,-74,-86,-74,-42,4,42,58,62]),I([-2,46,82,104,92,50,0,-50,-92,-104,-82,-46,-2]),ZB-I([352,342,322,300,318,352,384,352,318,300,322,342,352])],-1)
    k=int(nu/40); sm=lambda X:np.stack([gaussian_filter(X[:,i],k,mode='wrap') for i in range(3)],-1); Up,Lo=sm(Up),sm(Lo); out=nrm(np.stack([np.cos(a),np.sin(a),0*a+.75],-1)); t=v[None,:,None]; Q=Up[:,None]*(1-t)+Lo[:,None]*t+out[:,None]*(14*np.sin(np.pi*t**.8)); q=Q.reshape(-1,3)
    for _ in range(14): q=q+b.grad(q)*np.clip(8+17*np.clip(-q[:,0]/60,0,1)-b.at(q),0,4)[:,None]*.8
    Q=q.reshape(nu,nv,3); Q=np.stack([gaussian_filter(Q[...,i],(nu/160,nv/50),mode=('wrap','nearest')) for i in range(3)],-1); ang=a[:,None]; C_=np.stack([np.cos(ang)*1.6+0*v,np.sin(ang)*1.6+0*v,0*ang+v*1.2],-1); w=noise(C_,1.1,3)*.9+noise(C_,2.3,5)*.35; u=v[None]*4.2+w*1.1+.8*np.sin(ang+.8)+.5*np.sin(2*ang+2); am=.75+.6*noise(C_,1.7,31); H=7.*falte(u*1.7+.3*w)*am+1.3*falte(u*4.1+w*3+1)*am; ends=np.sin(np.pi*np.clip(v,.02,.98))**.35
    p=clothcol(sheet(Q*K,3.*K,H*ends[None]*K,wu=True,edge=2.6*K,col=GOLD,rough=.92,team=1.,bone='chest',c=np.array([0,0,(ZB-320)*K]),name='schal'),7); vv=np.tile(np.tile(v,nu),2); aa=np.tile(np.repeat(a,nv),2); P.append(bleich(p,band(vv-.86+.02*np.sin(aa*23),.075),3))
    # torn fringe hanging from the hem
    rg=np.random.default_rng(8); b2=body_sd(2.6,False,34.)
    for x in range(46):
        i=int((x+rg.uniform(.1,.9))/46*nu)%nu; wd=int(nu*rg.uniform(.007,.018)); ln=rg.uniform(14,50)*(.55 if abs(np.sin(a[i]))<.35 else 1.); m,k_=int(40/V**.5)+4,int(18/V**.5)+5; u_=np.linspace(0,1,m); s_=np.linspace(-1,1,k_); hw=np.interp(u_,[0,.3,.75,1],[1.15,1.,.7,.08])*(1+.25*noise(np.stack([u_*7,0*u_+x,0*u_],-1),1.,x)); ii=(i+np.outer(hw*wd,s_)); i0=np.floor(ii).astype(int); fr=(ii-i0)[...,None]; top=Q[i0%nu,-3]*(1-fr)+Q[(i0+1)%nu,-3]*fr; pp=top+np.array([0,0,-1.])*(u_[:,None]*ln-4)[...,None]*(1+.2*noise(np.stack([0*s_,s_*3,0*s_+x],-1),1.,x+5))[None,:,None]; qq=pp.reshape(-1,3)
        for _ in range(8): qq=qq+b2.grad(qq)*np.clip(9-b2.at(qq),0,4)[:,None]*.8
        P.append(clothcol(sheet(qq.reshape(m,k_,3)*K,2.2*K,(1.6*np.sin(s_*4+x)[None]*np.clip(u_*3,0,1)[:,None])*K,edge=1.6*K,col=GOLD,rough=.92,team=1.,bone='chest',c=np.array([0,0,(ZB-320)*K]),name='schal'),x))
    b=body_sd(2.6,False,34.,False)
    def folds(Y,r,q): y=Y.ravel(); rr=r.ravel(); c=y*np.interp(rr,[260,350,480,640],[.05,.07,.08,.085])+1.4*noise(q,.013,4)+.4*noise(q,.05,5); z=np.clip((rr-270)/70,0,1); return (falte(c*.8)*6.*z*(.8+.6*noise(q,.02,31))+1.4*falte(c*2.1+1)*z).reshape(Y.shape)
    # long lower cloth, then a shorter one hung over it
    def m1(Y,r,q): hem=np.interp(Y,[-122,-100,-76,-50,-25,0,25,50,78,100,122],[632,636,600,592,520,470,505,585,612,640,622]); w=np.interp(r,[275,330,420,560,640],[78,98,108,120,126]); rg=ragged(q,.035,33,19).reshape(Y.shape); return np.maximum(np.maximum((r-hem)+rg*1.15,(np.abs(Y)-w)+rg*.7*sst(330,400,r))*.55,(306-r)*.8)
    p=curtain(b,V*.72,-134,134,292,660,-1,6.,lambda Y,r:np.interp(r,[290,350,430,520,650],[58,74,82,100,120])+0*Y,m1,folds,.95,3).mesh('umhang','capeA',GOLD,1,150,rough=.92,team=1.); q=p.v/K; r=row_(q); y=q[:,1]; p=clothcol(p,9); di=np.maximum(raute(y+46,(r-545),30,44),raute(y-62,(r-540),24,36)); P.append(bleich(p,np.maximum(di,band(r-(452+.42*np.abs(y+20)),6)),5))
    def m2(Y,r,q): hem=np.interp(Y,[-104,-78,-50,-20,5,30,58,84,104],[452,470,428,418,442,412,430,486,470]); w=np.interp(r,[275,320,400,480],[66,90,106,112]); rg=ragged(q,.045,43,15).reshape(Y.shape); return np.maximum(np.maximum((r-hem)+rg,(np.abs(Y)-w)+rg*.7*sst(330,380,r))*.55,(300-r)*.8)
    p=curtain(b,V*.72,-118,118,282,500,-1,12.,lambda Y,r:np.interp(r,[280,350,430,500],[64,82,92,99])+0*Y,m2,lambda Y,r,q:folds(Y+9,r,q+7),1.0,8).mesh('umhang','capeA',GOLD,1,150,rough=.92,team=1.); q=p.v/K; r=row_(q); y=q[:,1]; p=clothcol(p,19); zz=np.abs(((y+5)/46)%1*2-1)*16; P.append(bleich(p,band(r-(392+zz+.05*np.abs(y)),6.5),6))
    # panel over his right breast
    def m3(Y,r,q): lo_=np.interp(Y,[-112,-92,-72,-52,-36],[520,540,500,440,400]); rg=ragged(q,.05,53,14).reshape(Y.shape); return np.maximum(np.maximum((r-lo_)+rg*1.1,np.maximum(-Y-np.interp(r,[300,400,540],[84,96,110]),Y+np.interp(r,[300,420,540],[34,48,78]))+rg*.6*sst(330,390,r))*.55,(322-r)*.8)
    p=curtain(b,V*.72,-120,-20,312,560,1,8.,lambda Y,r:np.interp(r,[310,400,560],[44,46,58])-.10*np.abs(Y),m3,lambda Y,r,q:folds(Y*1.5,r,q+19)*.8,.95,12).mesh('brustbahn','chest',GOLD,1,150,rough=.92,team=1.); q=p.v/K; p=clothcol(p,29); P.append(bleich(p,band(q[:,1]+np.interp(row_(q),[320,440,540],[46,62,92])+3*np.sin(row_(q)*.09),7),7)); return P
def fetzen(g,a0,wd,r0,r1,off,flare,seed,bone,col,team,nu=170,nv=100):
    """one hanging torn piece of cloth"""
    nu,nv=int(nu/V**.5),int(nv/V**.5); u=np.linspace(0,1,nu); s=np.linspace(-1,1,nv); rw=lerp(r0,r1,u); w=wd*np.interp(u,[0,.3,.7,.9,1],[.75,1.,.92,.55,.12]); top=H0.ring(g,lambda a:r0,0,240,(-8,0)); rt=np.hypot(top[:,0]+8,top[:,1]); at_=np.linspace(0,2*np.pi,240); j=lambda k:(noise(np.stack([u*10,0*u+seed+k,0*u],-1),1.,seed)*.20+noise(np.stack([u*34,0*u+seed+k,0*u],-1),1.,seed+2)*.20)*np.clip(u*2.5,0,1.4)
    W=np.where(s[None]<0,(w*(1+j(0)))[:,None],(w*(1+j(5)))[:,None]); rag=ragged(np.stack([0*s,s*wd*70,0*s],-1),.09,seed,14); rw2=rw[:,None]+rag[None]*np.clip(u*1.6-.6,0,1)[:,None]; A_=a0+s[None]*W; Rr=np.interp(A_%(2*np.pi),at_,rt); R0=Rr+off+flare*(u[:,None]**1.1); P=np.stack([-8+np.cos(A_)*R0,np.sin(A_)*R0,ZB-rw2],-1); q=P.reshape(-1,3); b=fetzen.b
    for _ in range(10): q=q+b.grad(q)*np.clip(off*.5+3-b.at(q),0,4)[:,None]*.8
    P=q.reshape(nu,nv,3); H=(3.4*falte(s[None]*wd*5.5+seed+.5*noise(P,.02,seed))+1.2*falte(s[None]*wd*14+seed*2))*np.clip(u*4,.3,1)[:,None]; p=sheet(P*K,2.6*K,H*K,edge=2.*K,col=GOLD if team else col,rough=.92,team=team,bone=bone,c=np.array([-.02,0,(ZB-560)*K]),name='rock'); p=clothcol(p,seed)
    if team and wd>.3: sv=np.tile(np.tile(s,nu),2); uv=np.tile(np.repeat(u,nv),2); p=bleich(p,np.maximum(raute(sv,(uv-.62)*3.2,.62,.62),band(np.abs(sv)-.86,.10)*(uv<.93)),seed)
    return p
def skirt():
    g=body_sd(2.6,False,34.,False); fetzen.b=body_sd(2.6,False,34.); br=hexc('#4a3426'); li=hexc('#7d6148'); S=[]
    for i,(a,w,r1,o,f,c,t) in enumerate(((.0,.34,640,3,8,br,0),(.50,.30,600,4,14,br,0),(-.42,.30,630,4,12,li,0),(1.0,.36,625,6,24,br,0),(-1.0,.36,650,6,24,br,0),(1.6,.36,640,7,30,br,0),(-1.6,.36,640,7,30,br,0),(2.2,.36,625,7,26,br,0),(-2.2,.36,625,7,26,br,0),(.17,.20,690,10,12,br,1),(.86,.34,645,13,26,br,1),(-.80,.36,665,13,28,br,1),(1.42,.36,640,15,34,br,1),(-1.36,.38,690,15,36,br,1),(1.98,.38,612,15,32,br,1),(-1.95,.38,640,15,32,br,1),(.70,.18,560,20,18,li,0),(-.62,.18,600,20,20,li,0))): S.append(fetzen(g,a,w,452,r1,o,f,70+i,'skirtF' if abs(a)<1.5 else 'skirtB',c,float(t)))
    P=S; rw=lambda a:np.interp(np.cos(a),[-1,0,1],[432,436,442])
    for i,(dr,of,r,tn) in enumerate(((-13,6,6.,.03),(-3,9,7.,.026),(8,8,6.4,.034),(17,6,5.2,.03))): q=H0.ring(g,lambda a:rw(a)+dr+3*np.sin(a*2+i*1.7),of,160,(-8,0)); P.append(clothcol(twist(np.r_[q[:-1],q[:1]],r,'hips','guertel',tn,720,40,.30,hexc(('#4d3526','#5e4230','#3c2a1f','#523a2a')[i]),0.),30+i))
    f=H0.ring(g,lambda a:444,16,7,(-8,0),-.1,.1)[3]; P.append(leather(ball(f+A(3,0,8),12.5,'hips',LEA,'knoten',36,0,.7,(.7,1,.95)),44,hexc('#4a3022'),hexc('#7a4e2e')))
    for s,z in((1,0),(-1,4)):      # crossed tusks
        c=f+A(9+z,4,-14); t=tusk([c+A(-6,-s*50,30 if s>0 else 26),c+A(2,-s*24,15),c+A(4,s*8,-6),c+A(-3,s*48,-19)] if s>0 else [c+A(-6,50,-24+50),c+A(2,24,13),c+A(4,-8,-6),c+A(-3,-46,-19)],7.2,'hips',150,44,81+s,False,'stosszahn'); P.append(t); P.append(cord(c+A(2,-s*10,5),A(.1,s*.8,-.5),7.2,'hips',4,1.6,9,s+3,1.,hexc('#4a2c1c')))
    return P
# ---------- pendants, beads, shoulder plate
def bronze(p,seed):
    q=p.v/K; N=p.normals(); a=fbm(q,.12,4,seed); p.v=p.v+N*K*(.5*a)[:,None]; c=np.clip(p.curv(2)*2.4,-1,1); g=np.clip(a*2.6-.15,0,1); col=lerp1(BRONZE*(1+.4*noise(q,.6,seed))[:,None],hexc('#3c4a3e'),g*.55); p.col=np.clip(lerp(col,hexc('#c08a50'),(np.clip(c,0,1)*.6)[:,None])*(1-.6*np.clip(-c,0,1))[:,None],.003,1); p.metal=np.clip(.75-.5*g,0,1); p.rough=np.clip(.45+.3*g+.15*a,.3,1); return p
def plate(c,n,down,w,h,bone,seed,two=False):
    """turquoise tablet in a bronze frame"""
    n=nrm(n); d=nrm(down-n*(down@n)); x=np.cross(d,n); R=np.stack([x,d,n],1); m=max(w,h)+10; g=S3(c-m,c+m,V*.34,m=5); g.bx(c,(w,h,2.6),1,R,1.2); g.bx(c+n*2.6,(w-2.8,h-2.8,2.2),.6,R,.5,op='-'); two and g.bx(c,(w,1.5,2.6),.6,R,.8); g.cap(c-d*(h+1),c-d*(h+4),2.4,2.2,1); f=bronze(g.mesh('rahmen',bone,BRONZE,1,1),seed)
    g=S3(c-m,c+m,V*.34,m=5); g.bx(c+n*.4,(w-2.2,h-2.2,1.3),1,R,.4); s=g.mesh('stein',bone,(.2,)*3,0,1,rough=.35); q=s.v/K; N=s.normals(); k=noise(q,.16,seed+3); v=np.exp(-(noise(q+3*np.stack([noise(q,.2,1),noise(q,.2,2),noise(q,.2,3)],-1),.14,seed+5)/.05)**2); s.v=s.v+N*K*(-.5*v+.2*k)[:,None]; s.col=np.clip(lerp1(lerp1(hexc('#2f6a66'),hexc('#5f9484'),np.clip(.5+k,0,1)),hexc('#8a6a3c'),v*.85),.003,1); return [f,s]
def onto(b,y,r,off):
    o=A(150,y,ZB-r)
    for _ in range(90): o=o-A(1,0,0)*max(min(float(b.at(o[None])[0])-off,6),0.)
    return o
def pendants():
    P=[]; b=body_sd(2.4,False,24.,False); rg=np.random.default_rng(3); dn=A(0,0,-1.)
    for i,(y,r,w,h,cr) in enumerate(((-24,378,6.5,12.5,352),(-3,388,7.2,15.5,358),(20,397,7.6,17.5,362),(46,418,8.2,20.5,376))):
        c=onto(b,y,r,9); P+=plate(c,b.grad(c[None]+0.)[0]*A(1,1,.2),dn,w,h,'chest',i); t=onto(b,y,cr,10); s=c+A(1,0,h+5); L=np.linalg.norm(t-s); [P.append(bronze(ball(lerp(s,t,(j+.5)/max(int(L/6),1)),(3.1,2.2)[j%2],'chest',BRONZE,'perle',14),j)) for j in range(max(int(L/6),1))]
    for y0,y1,r0,r1,n in((-48,-24,286,352,18),(-24,46,352,372,17),(46,58,372,292,17)):      # string of beads
        for j in range(n):
            t=(j+.5)/n; y=lerp(y0,y1,t); r=lerp(r0,r1,t)+ (6*np.sin(np.pi*t) if n==17 and y0<0 else 0); o=onto(b,y,r,14 if r>340 else 17); P.append((bronze if j%3 else lambda p,s:p)(ball(o,2.7 if j%3 else 3.3,'chest',BRONZE if j%3 else IVORY*.8,'perle',14,0,.6),j))
    g=body_sd(2.6,False,34.,False)
    for i,(a,r,w,h,o) in enumerate(((-.14,540,8,33,20),(.10,520,8.2,20,25),(.42,520,6.5,20,22))):
        q=H0.ring(g,lambda t:472,o,9,(-8,0),a-.05,a+.05)[4]; c=q+A(3,0,472-r); P+=plate(c,A(np.cos(a),np.sin(a),0),dn,w,h,'skirtF',20+i,i==0); [P.append(bronze(ball(lerp(c+A(0,0,h+5),q+A(0,0,12),(j+.5)/3),2.5,'skirtF',BRONZE,'perle',14),j)) for j in range(3)]
    # riveted plate below his left shoulder
    nu=int(110/V**.5); u,v=np.meshgrid(np.linspace(-1,1,nu),np.linspace(-1,1,nu),indexing='ij'); a=np.arctan2(v,u); m=np.maximum(np.abs(u),np.abs(v)); rr=m*(1+.06*np.cos(3*a+.5)+.05*np.sin(2*a)); y=50+rr*np.cos(a)*30*1.02-rr*np.sin(a)*6; r=333-rr*np.cos(a)*14+rr*np.sin(a)*19; bb=body_sd(2.4,False,24.); o=np.stack([np.full(y.shape,150.),y,ZB-r],-1).reshape(-1,3)
    for _ in range(90): o=o-A(1,0,0)*np.clip(bb.at(o)-15,0,6)[:,None]
    o=o.reshape(nu,nu,3); o=np.stack([gaussian_filter(o[...,i],nu/12,mode='nearest') for i in range(3)],-1); o[...,0]+=5*(1-rr**2); p=sheet(o*K,3.6*K,(1.6*np.exp(-((rr-.93)/.05)**2)*K),edge=2*K,bone='chest',c=np.array([-.1,0,(ZB-333)*K]),name='platte'); P.append(bronze(p,55)); N=nrm(np.cross(o[nu//2+1,nu//2]-o[nu//2-1,nu//2],o[nu//2,nu//2+1]-o[nu//2,nu//2-1])); N=N if N[0]>0 else -N
    for i,j in((.12,.45),(.5,.88),(.88,.55),(.5,.12)): P.append(bronze(ball(o[int(i*nu),int(j*nu)]+N*3,3.,'chest',BRONZE,'niete',14),i))
    return P
def tail():
    c=spline([pc(690,0,498),pc(720,0,520),pc(746,0,570),pc(758,0,640),pc(752,0,690)],90); g=S3((-170,-30,40),(-50,30,290),2.); [g.cap(a,b,7,6,3) for a,b in zip(c[:-1:9],c[9::9])]; core=g.mesh('schwanz','tail1',SPOT,1,1,rough=.9); P=[core]; rg=np.random.default_rng(9)
    n=int(42000/V); t=rg.uniform(0,1,n)**.85; tt=np.linspace(0,1,90); C=np.stack([np.interp(t,tt,c[:,k]) for k in range(3)],-1); T=nrm(np.gradient(c,axis=0)); T=nrm(np.stack([np.interp(t,tt,T[:,k]) for k in range(3)],-1)); X=np.tile(A(0,1,0),(n,1)); Y=np.cross(T,X); a=rg.uniform(0,6.283,n); N=X*np.cos(a)[:,None]+Y*np.sin(a)[:,None]; r=np.interp(t,[0,.4,1],[8,10,5]); col=lerp1(TAN,hexc('#2c1f18'),np.clip(t*1.2-.25+rg.normal(0,.2,n),0,1))
    for m,b in((t<.4,'tail1'),(t>=.4,'tail2')): P.append(strands(C[m]+N[m]*(r[m]*.8)[:,None],N[m],T[m]+A(0,0,-.2),np.interp(t[m],[0,.5,1],[28,46,46])*rg.uniform(.6,1.1,m.sum()),.8*V**.5,.34,b,'quaste',col[m],10,curl=.16))
    return P
def feet():
    P=[]
    for s,n in((1,'L'),(-1,'R')):
        g,T=paw_sd(V*.5,pc(606,s*106,0),pc(652,s*99,726),s*10.,26,38,9.8); P.append(skincol(g.mesh('fuss','toes'+n,SKIN,1,1),hexc('#5a4334'),30+s)); P+=[claw(b,d,(0,0,-1),19,4.6,'toes'+n,hexc('#3a3029')) for b,d in T]
    return P
def hands():
    # his left hangs open, fingers down and slightly curled, claws long
    P=[]; w=J['handL']; dn=nrm(A(.34,.03,-1)); out=nrm(A(.12,1,.05)); out=nrm(out-dn*(out@dn)); fr=np.cross(out,dn); fr=fr if fr[0]>0 else -fr; g=S3(w-A(50,46,80),w+A(74,50,30),V*.5,m=8); at=lambda d,f,o:w+dn*d+fr*f+out*o; T=[]
    g.cap(w-dn*12,at(8,0,0),14.5,14.5,2); g.ell(at(20,2,1),(12,21,20),9,np.stack([out,fr,dn],1))
    for f,ln in((14,1.),(2,1.06),(-10,.95)): a=at(33,f,3); b=at(33+20*ln,f*1.35+2,3); c=at(33+35*ln,f*1.45+3,-3); e=at(33+44*ln,f*1.45+4,-9); finger(g,[at(22,f*.8,1),a,b,c,e],7.2,2.4); T.append((e,nrm(e-c),-out*.6+fr*.25))
    a=at(10,15,-3); b=at(24,27,-10); c=at(38,30,-15); finger(g,[a,b,c],7.8,3); T.append((c,nrm(c-b),-out*.5)); P.append(skincol(g.mesh('hand','handL',SKIN,1,1),SKIN*1.2,41)); P+=[claw(b-nrm(d)*1.5,d,bd,20,4.,'clawL') for b,d,bd in T]
    w=J['handR']; h=GRIP; sh=SHAFT; ar=nrm(w-J['foreR']); g=S3(np.minimum(w,h)-A(46,46,42),np.maximum(w,h)+A(46,46,46),V*.42,m=8); bk=(w-ar*4)-h; bk=nrm(bk-sh*(bk@sh)); kn=nrm(np.cross(sh,bk)); kn=kn if kn[0]<0 else -kn; pt=lambda z,an,r:h+sh*z+(bk*np.cos(np.radians(an))+kn*np.sin(np.radians(an)))*r
    g.cap(w-ar*12,w+ar*4,14.5,15,2); g.ell(pt(1,30,16),(9,14,20),6,np.stack([bk,kn,sh],1)); g.cap(w+ar*3,pt(1,25,15),15,12.5,8)
    for k in range(4):
        z=15.8-10.4*k; q=[pt(z,an,rr) for an,rr in((62,20),(108,21),(160,17.6),(214,15.2),(262,13.6))]; r=[6.9,7.1,6.8,6.1][k]
        for i,(p0,p1) in enumerate(zip(q[:-1],q[1:])): g.cap(p0,p1,r*(1-.05*i),r*(.95-.05*i),1.4)
        for i,c_ in enumerate(q[1:3]): g.ell(c_+(c_-pt(z,0,0))*.03,(r*1.1,)*3,1.8)
    q=[pt(11,-15,16.5),pt(18,-70,18),pt(15,-125,19),pt(7,-165,20)]; [g.cap(p0,p1,8.6-.8*i,7.8-.8*i,2.6) for i,(p0,p1) in enumerate(zip(q[:-1],q[1:]))]; P.append(skincol(g.mesh('hand','handR',SKIN,1,1),SKIN*1.2,42)); nl=nrm(q[-1]-q[-2]); P.append(claw(q[-1]+nl*3,nl,-(q[-1]-h)/20,12,3.6,'handR')); return P
def wraps():
    g=body_sd(1.8,False,14.); a,b=J['foreL'],J['handL']; at=lambda t:axisat([p for p,_,_ in ARML[2:]],t); P=[sleeve(g,[at(.18),at(.5),at(.80)],10,3.,1.3,33,bone='foreL',name='binde',cols=(hexc('#b89a78'),hexc('#a58562'),hexc('#c4aa88'),hexc('#94755a')),nu=460,th=3.2,r0=38,fold=.7)]
    at=lambda t:axisat([p for p,_,_ in ARMR[2:]],t); P.append(sleeve(g,[at(.35),at(.65),at(.92)],8,3.,1.3,43,bone='foreR',name='binde',cols=(hexc('#b89a78'),hexc('#a58562'),hexc('#c4aa88'),hexc('#94755a')),nu=400,th=3.2,r0=36,fold=.7)); return P
# ---------- great chain mace
KL=.40/K; BR=.235/K; BALLC=TIP+A(0,0,-(KL+BR+.0/K))
def weapon():
    P=[]; sh=SHAFT; a0=GRIP-sh*(.252/K); at=lambda t:GRIP+sh*t; L=.648/K; X=nrm(np.cross(sh,A(0,1,0))); Y=np.cross(sh,X)
    p=tube(np.stack([a0,GRIP,at(L+8)])*K,lambda t:K*(9.2+.8*np.sin(t*11)+.5*np.sin(t*31)),n=int(560/V**.5),m=int(100/V**.5),col=hexc('#5d4129'),rough=.82,bone='itemR',name='schaft'); q=p.v/K; s,x,y=(q-GRIP)@sh,(q-GRIP)@X,(q-GRIP)@Y; gr=noise(np.stack([s*.04,x*.4,y*.4],-1),1.,3)+.7*noise(np.stack([s*.07,x*1.2,y*1.2],-1),1.,4); cr=np.exp(-(noise(np.stack([s*.025,x*.45,y*.45],-1),1.,9)/.05)**2); p.v=p.v+p.normals()*K*(.7*gr-1.6*cr)[:,None]; p.col=np.clip(p.col*(1+.45*gr-.7*cr)[:,None],.003,1); P.append(p)
    def ring(t0,t1,r,seed): t=lambda x:K*(r+2.2*np.exp(-((x-.08)/.08)**2)+2.2*np.exp(-((x-.92)/.08)**2)); return rusty(tube(np.stack([at(t0),at((t0+t1)/2),at(t1)])*K,t,n=int(120/V**.5),m=int(100/V**.5),bone='itemR',name='eisen'),seed)
    P+= [ring(L-14,L+13,11.6,61),ring(-.252/K-3,-.252/K+14,11.6,62),ring(L-52,L-42,10.8,60)]
    for k in range(6): a=k*np.pi/3; P.append(rusty(ball(at(L+9)+(X*np.cos(a)+Y*np.sin(a))*12,2.2,'itemR',(.1,)*3,'niete',12),63+k))
    v,f=link(TIP+A(0,0,-10),A(0,0,1),sh,18,12.5,4.2,70,24); P.append(rusty(Part(v*K,f,(.1,)*3,bone='itemR',name='oese').orient(),70)); s0=TIP+A(0,0,-14); e=BALLC+A(0,0,BR*.86+7); nl=5; step=(e-s0)/nl
    for i in range(nl): c=s0+step*(i+.5); a=np.radians(35 if i%2 else -55); v,f=link(c,-step,A(np.cos(a),np.sin(a),0),np.linalg.norm(step)*.5+6.8,12.8,5.2,80,28); P.append(rusty(Part(v*K,f,(.1,)*3,bone=('chain1','chain1','chain2','chain2','ball')[i],name='glied').orient(),71+i,pit=.45))
    B=BALLC; r=BR*.94; g=S3(B-A(78,78,78),B+A(78,78,82),V*.62); g.ell(B,(r,r,r),1); g.cap(B+A(0,0,r*.9),B+A(0,0,r+5),13,10,5); g.ell(B+A(0,0,r+8),(8,8,9),3); g.cap(B+A(-14,0,r+11),B+A(14,0,r+11),3.4,3.4,1,op='-')
    k=26; i=np.arange(k)+.5; ph=np.arccos(1-2*i/k); th=np.pi*(1+5**.5)*i; D=np.stack([np.sin(ph)*np.cos(th),np.sin(ph)*np.sin(th),np.cos(ph)],-1); D=D[D[:,2]<.86]
    for j,d in enumerate(D): u=nrm(np.cross(d,A(.3,.5,.8))); br=j in(3,8,14,19); R=np.stack([u,np.cross(d,u),d],1); g.cap(B+d*(r-4),B+d*(r+(9 if br else 15.5)+2.5*np.sin(j*2.3)),11.5,(6 if br else .8),2.); br and g.ell(B+d*(r+13)+u*3,(7,7,5),1,R,op='-'); g.ell(B+d*(r-1),(13.6,13.6,3.8),1.2,R); g.ell(B+d*(r+3.2),(12.4,12.4,1.6),.8,R)
    rg=np.random.default_rng(4)
    for j in range(24): d=nrm(rg.normal(size=3)); g.ell(B+d*(r+3),(rg.uniform(5,11),rg.uniform(5,11),4.5),2,op='-')
    for q in(A(.5,.6,-.62),A(.8,-.5,.33),A(-.3,.9,.2),A(.9,.1,-.1)): q=nrm(q); g.cap(B+q*(r+1)+nrm(np.cross(q,A(0,.2,1)))*-20,B+q*(r+1)+nrm(np.cross(q,A(.3,.2,1)))*20,2.4,.6,1.5,op='-')
    p=rusty(g.mesh('kugel','ball',(.1,)*3,1,1),90,amt=.75,pit=.9); c=np.clip(p.curv(3)*2.5,0,1); p.col=lerp(p.col,hexc('#77706a'),(c*.35)[:,None]); P.append(p); return P
def hidefur():
    H=lambda k:pickle.load(open(f'cache/salz_{k}.pkl','rb')); cov=[p for k in('mantle','skirt','wraps','pendants','skull') for p in H(k) if p.name in('schal','umhang','brustbahn','rock','binde','guertel','platte','schaedel')]; T=cKDTree(np.concatenate([q.v[::7]/K for q in cov])); b=body_sd(4.)
    for k in('fur','headfur'):
        P=H(k)
        for p in P:
            v=p.v.reshape(-1,18,3)/K; r0,r1,r2=v[:,:3].mean(1),v[:,9:12].mean(1),v[:,-3:].mean(1); hit=np.isfinite(T.query(r1,distance_upper_bound=3.2)[0])|np.isfinite(T.query(r2,distance_upper_bound=2.6)[0])
            if k=='fur':
                N=b.grad(r0)
                for h in(5.,10.,15.): hit|=np.isfinite(T.query(r0+N*h,distance_upper_bound=4.2)[0])
            weg(p,18,hit); print(p.name,'weg',round(hit.mean(),2))
        pickle.dump(P,open(f'cache/salz_{k}.pkl','wb'),4)
def ears(): return ear(1)+ear(-1)
GROUPS=dict(body=body,mantle=mantle,skirt=skirt,fur=fur,skull=skull,kopf=kopf,headfur=headfur,ears=ears,salt=salt,pendants=pendants,tail=tail,feet=feet,hands=hands,wraps=wraps,weapon=weapon)
def load(which=None): return [p for k in(which or GROUPS) for p in pickle.load(open(f'cache/salz_{k}.pkl','rb'))]
if __name__=='__main__': baue(sys.modules['__main__']); hidefur()
