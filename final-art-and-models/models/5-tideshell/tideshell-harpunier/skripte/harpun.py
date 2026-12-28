"""Tideshell harpoon shooter after bilder/v4/keel/krieger/entwuerfe/harpunier-final-b.png. Shares the soldier's body (tide.py), 14 px narrower on each side.
Measures are the soldier's pixels (1 px = 2.6 mm); H(row) and Y(x) translate the harpooner's sheet. python harpun.py [group ...] sculpts into cache_h/"""
import tide as T, sys,os,pickle,numpy as np
from tide import *
FAC=1.097
def H(r): return 855-(810-r)*FAC                 # sheet row -> body row
def Y(x): return (x-190)*FAC                     # front view column -> sideways
def X(sx): return (462-sx)*FAC                   # side view column -> forward
def warp(v): v=np.array(v,float); y=v[...,1]/K; v[...,1]=np.sign(y)*(np.abs(y)-.14*np.minimum(np.abs(y),100))*K; return v
def unw(P): Q=np.array(P,float); y=np.abs(Q[...,1]); Q[...,1]=np.sign(Q[...,1])*np.where(y<86,y/.86,y+14); return Q
def shared(k,drop=(),recol=None):
    out=[]
    for p in pickle.load(open(f'cache/{k}.pkl','rb')):
        if p.name in drop or (p.name,p.bone) in drop: continue
        p.v=warp(p.v); recol and recol(p); out.append(p)
    return out
body=lambda Q:torsoF(unw(Q))
def yb(y): return y*.86
# ---------------------------------------------------------------- head
FC=pt(497,0,190)
def faceF(P):
    """bearded man: only the strip of the eyes shows between helmet and iron mask"""
    q=P-FC; y=np.abs(q[...,1]); s=np.stack([q[...,0],y,q[...,2]],-1)
    d=elld(q,A(-4,0,14),A(45,37,42)); d=smin(d,capd(q,A(8,0,-12),A(14,0,-40),30,22),16)          # skull, jaw
    d=smin(d,capd(s,A(36,3,9),A(28,24,8),7.5,8.),5)                                               # brow
    d=smin(d,elld(s,A(27,21,-11),A(13,12,9)),7)                                                   # cheekbone
    d=-smin(-d,elld(s,A(41,14.5,-1),A(11,10,7)),4)                                                # eye socket
    d=smin(d,capd(q,A(39,0,3),A(50,0,-15),4.6,7.),5); d=smin(d,elld(s,A(42,6.,-16),A(6,4.5,4.5)),3)  # nose
    return d
def eyelid(P,up):
    s=P-FC; y=np.abs(s[...,1]); q=np.stack([s[...,0],y,s[...,2]],-1)-A(33.4,14.5,-1); r=np.sqrt((q*q).sum(-1)); return r,q
def locks(root,tip,w,seed,n,col,name='beard',curl=.35):
    """solid slender locks, w px wide at the root"""
    rg=np.random.default_rng(seed); P=[]
    for i,(a,b) in enumerate(zip(root,tip)):
        t=np.linspace(0,1,7)[:,None]; L=np.linalg.norm(b-a); sd=nrm(np.cross(b-a,A(1,0,.2))); c=a+(b-a)*t+A(1,0,0)*(np.sin(t*np.pi)*L*.16)+sd*np.sin(t*np.pi*2*rg.uniform(.6,1.2)+rg.uniform(0,6))*L*.05*curl*3*t; r=w*rg.uniform(.8,1.2); ph=rg.uniform(0,6)
        p=tube(spline(c,24)*K,lambda q,r=r:K*r*(np.sin(np.pi*np.clip(q*.86+.12,0,1))**.7)*(1-.55*q),n=30,m=10,raw=True,disp=lambda tt,aa,r=r,ph=ph:K*r*.13*np.sin(aa*4+ph+tt*5),col=col,rough=.8,bone='head',name=name); tt=np.clip(((p.v/K-a)@(b-a))/L**2,0,1); p.col=np.clip(np.asarray(col)*(.55+.75*tt+.35*rg.normal(0,.5))[:,None],.004,1); P.append(p)
    return P
SKIN=hexc('#a2765a'); HAIR=hexc('#2c211a')
def head():
    v=V*.45; P=[]; g=grid(FC-A(62,50,70),FC+A(66,50,62),v,lambda Q:faceF(Q)-.35*fbm(Q,.12,3,3)-.5*np.sin(R_(Q)*1.1+np.abs(Q[...,1])*.35)*np.exp(-((np.abs(Q[...,1])-29)/5)**2)*np.exp(-((R_(Q)-193)/9)**2)); p=g.mesh('face','head',SKIN,1,1,rough=.62); q=p.v/K-FC; y=np.abs(q[:,1]); eye=np.exp(-(((y-14.5)/11)**2+((q[:,2]+1)/8)**2)); bd=np.clip((-q[:,2]-14)/6,0,1)*np.clip((q[:,0]+12)/10,0,1); c=SKIN*(1+.18*fbm(p.v/K,.1,3,5))[:,None]; c=c*(1-.55*eye[:,None])+hexc('#5a3022')*.35*eye[:,None]; p.col=np.clip(c*(1-bd[:,None])+HAIR*.7*bd[:,None],0,1); P.append(p)
    for s in(1,-1):
        c=FC+A(34.2,s*14.5,-1); n=nrm(A(1,s*.06,-.02)); e=ball((0,0,0),8.4,'head',hexc('#c9c0b4'),'eye',40,0.,.18); q=e.v/K; n0,u,w=base(n); a=np.degrees(np.arccos(np.clip(nrm(q)@n0,-1,1))); e.col=np.where((a<10)[:,None],A(.003,.003,.003),np.where((a<25)[:,None],lerp(hexc('#6a4a2a'),hexc('#2a1a10'),np.clip((a-10)/15,0,1)[:,None]**2),hexc('#c9c0b4')*(1-.45*np.clip((a-30)/40,0,1))[:,None])); e.v=(q+c)*K; P.append(e)
        for up in(1,-1):      # lids
            def lid(Q,up=up,c=c): q=Q-c; r=np.sqrt((q*q).sum(-1)); return r-8.9
            m=lambda Q,up=up,c=c:smx((2.0-(Q[...,2]-c[2])-.030*(Q[...,1]-c[1])**2-.05*s*(Q[...,1]-c[1])) if up>0 else ((Q[...,2]-c[2])+3.3-.022*(Q[...,1]-c[1])**2),4-(Q[...,0]-c[0]),1.5)
            P.append(shell(c-A(4,14,14),c+A(16,14,14),v*.6,lid,.5,1.1,m,None,.5,.8,False).mesh('lid','head',SKIN*.62,1,1,rough=.55))
        # brow hair
        rg=np.random.default_rng(9+s); k=16; t=np.linspace(0,1,k); r=FC+np.stack([44-9*t**2,s*(6+22*t),11+2.5*np.sin(t*3)-2*t],-1); P+=locks(r,r+np.stack([1-3*t,s*(6+3*t),1.5-2.5*t],-1)*1.3,2.,20+s,k,HAIR*.8,'brow',.2)
    # beard: full and wide as on the sheet, one combed body with waved locks on it, lies over the scarf; moustache left and right of the nose guard
    def bf(Q):
        q=Q-FC; y=np.abs(q[...,1]); d=elld(q,A(22,0,-46),A(39,42,31)); d=smin(d,elld(q,A(36,0,-74),A(33,28,32)),12); s=np.stack([q[...,0],y,q[...,2]],-1); return smin(d,capd(s,A(-6,40,2),A(8,36,-44),10,15),9)
    rg=np.random.default_rng(4); GR=HAIR*1.15; gr=lambda Q:1.3*np.sin(np.arctan2(Q[...,1],Q[...,0]+6)*34+Q[...,2]*.10+3*noise(Q,.03,61))+.9*np.sin(np.arctan2(Q[...,1],Q[...,0]+6)*71+3*noise(Q,.05,62))
    p=grid(FC-A(40,62,122),FC+A(84,62,14),v,lambda Q:bf(Q)-gr(Q)).mesh('beard','head',HAIR*.75,1,1,rough=.8); P.append(p)
    snap=lambda X,o:[X:=X-(lambda g,d:nrm(g)*np.clip(d-o,-6,6)[:,None]*.9)(np.stack([bf(X+np.eye(3)[i])-bf(X-np.eye(3)[i]) for i in range(3)],-1),bf(X)) for _ in range(9)][-1]
    def strand(az,row,L,o,w,sd,n=8):
        t=np.linspace(0,1,n); cl=np.round(az/14); ph=cl*2.1; a=np.radians(az*(1-.30*t))+.10*np.sin(t*7+ph)*t; q=np.stack([20+52*np.cos(a),52*np.sin(a),FLOOR-(row+L*t)-0*t],-1)-A(0,0,0); X=snap(q,o*np.sin(np.pi*np.clip(t*.8+.12,0,1))+.5+2.5*t**3); c=spline(X,26); r=w*rg.uniform(.65,1.05)
        f=rg.random(); col=HAIR*(rg.uniform(1.0,1.6)) if f<.72 else hexc('#6e5c4b')*rg.uniform(.45,.95); p=tube(c*K,lambda q,r=r:K*r*(np.sin(np.pi*np.clip(q*.84+.13,0,1))**.7)*(1-.45*q),n=30,m=10,raw=True,disp=lambda tt,aa,r=r,f=f:K*r*.16*np.sin(aa*4+f*6+tt*5),col=col,rough=.75,bone='head',name='beard'); u=np.clip((row+L-(FLOOR-p.v[:,2]/K))/L,0,1); p.col=np.clip(np.asarray(col)*(.55+.75*(1-u))[:,None],.004,1); P.append(p)
    for lay,(m,o,w) in enumerate(((80,1.5,5.2),(110,3.6,4.4),(90,5.6,3.3))):
        for i in range(m): az=-92+184*(i+rg.uniform(.1,.9))/m; lo=np.interp(abs(az),[0,40,92],[291,274,242]); r0=np.interp(abs(az),[0,30,92],[224,216,184])+rg.uniform(0,1)**1.3*(lo-222)*.62; strand(az,r0,min(rg.uniform(26,40),lo+rg.uniform(2,10)-r0),o,w,i)
    for s_ in(1,-1):
        for i in range(9): u=i/8; X=FC+A(1,s_,1)*spline(np.array([A(50-1*u,3+3*u,-19-5*u),A(56-3*u,10+3*u,-25-6*u),A(52-3*u,20+4*u,-36-7*u),A(44-3*u,30+3*u,-47-7*u)]),24); r=3.1*rg.uniform(.8,1.2); c=HAIR*rg.uniform(1.,1.7); P.append(tube(X*K,lambda q,r=r:K*r*np.sin(np.pi*np.clip(q*.86+.12,0,1))**.7,n=26,m=10,raw=True,disp=lambda tt,aa,r=r:K*r*.16*np.sin(aa*4+tt*5),col=c,rough=.75,bone='head',name='beard'))
    az=np.radians(np.linspace(100,260,26)); r=FC+np.stack([-4+44*np.cos(az),38*np.sin(az),-8+0*az],-1); P+=locks(r,r+np.stack([-5+0*az,0*az,-34+4*np.sin(az*9)],-1),5.4,32,0,HAIR*.8)
    return P
def helmet():
    v=V*.55; P=[]
    f=lambda Q:helmF(Q*A(1,1,1)-A(0,0,-3))-3*np.clip((R_(Q)-168)/16,0,1)
    def rim(Q): q=Q-pt(497,0,179); az=np.degrees(np.arctan2(np.abs(q[...,1]),q[...,0])); return I_(az,[0,20,40,58,75,95,120,180],[187,186.5,186,189,197,205,206,205])
    m=lambda Q:(R_(Q)-rim(Q))*.9+chip(Q,503,1.3); P.append(shell((-78,-68,636),(80,68,738),v,f,0.,2.7,m,lambda Q:crab(Q,501,.95)-1.6*np.exp(-((rim(Q)-R_(Q)-13)/1.5)**2),2.2).mesh('helm','head',SHELL,1,1,rough=.7))
    for i,a in enumerate(np.radians([0,24,-24,48,-48,76,-76,104,-104,132,-132,160,-160])):
        d=A(np.cos(a),np.sin(a),0); r=float(rim((pt(497,0,179)+d*50)[None])[0])-6.5; q,n=seat(f,pt(497,0,r)+d*110,-d,3.6); P.append(rivet(q,n,2.5,'head'))
    # blunt shell knobs in a loose, lopsided heap, a few barnacles; nothing pointed, nothing regular
    for i,(px_,y,row,r,h) in enumerate(((452,8,146,9.,11),(462,-10,140,7.5,9),(470,16,137,8.,12),(446,-14,157,6.5,7),(478,-2,133,7.,9),(455,27,153,7.,8),(487,22,136,5.5,6),(442,16,164,5.2,5),(474,-24,141,5.4,6),(499,8,133,5.,5))):
        q=pt(px_,y,row); g_=grad(f,q); q,n=seat(f,q+g_*30,-g_,2.); P.append(revolve(q-n*2,nrm(n+A(.12,.05*(-1)**i,.1)),[(r*1.25,-1),(r*1.12,1.5),(r*.92,h*.35),(r*.98,h*.6),(r*.86,h*.86),(r*.5,h*1.05),(.01,h*1.1)],26,'head','knob',SHELL*1.05,lambda R,H_,a,p,i=i:(R*(1+.07*np.sin(3*a+i)+.04*np.sin(7*a+2*i)),H_*(1+.06*np.sin(2*a+i))),rough=.7))
    for az,el,k,R0,s,r in((28,22,4,9,1,5.),(-52,30,3,8,2,4.6),(150,20,4,10,3,5.),(-125,34,3,9,4,4.6),(95,28,3,9,5,4.4)):
        a,e=np.radians([az,el]); d=A(np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)); q,n=seat(f,pt(497,0,179)+d*110,-d,2.); P+=cluster(f,q,n,k,R0,'head',520+s,r,2.2)
    # leather hood behind and at the sides, open in front
    sk=lambda Q:skullF(Q); hm=lambda Q:smx(I_(R_(Q),[185,205,225,250],[14,8,2,-4])*1.+(Q[...,0]-6),R_(Q)-252,4); P.append(shell((-62,-52,600),(50,52,690),v*1.3,sk,2.,2.2,hm,lambda Q:hide(Q,2),.8,1.6).mesh('hood','head',LEATHER*.7,1,1,rough=.85))
    # iron mask: nose guard from the helmet, two cheek plates with a slit below the eyes
    mk=lambda Q:loft(Q,[180,195,210,228,240],[6]*5,[0]*5,[59,58,57,51,46],[50]*5,[41,42,42,38,34],2.05)
    ng=lambda Q:smx(np.abs(Q[...,1])-I_(R_(Q),[176,200,214,224],[5.5,5.5,9.5,7.]),smx(176-R_(Q),R_(Q)-226,3),3); P.append(shell((20,-24,615),(84,24,690),v*.8,mk,2.6,2.2,ng,lambda Q:dent(Q,540,.7)+2.2*np.exp(-(Q[...,1]/2.2)**2),1.,1.4).mesh('visor','head',IRON*1.3,1,1,rough=.55,metal=.65))
    def ck(Q): az=np.degrees(np.arctan2(np.abs(Q[...,1]),Q[...,0]-6)); t=I_(az,[8,20,38,60,86],[207,202,200.5,198,192]); b=I_(az,[8,24,44,66,86],[224,228,229,224,214]); return smx(smx(t-R_(Q),R_(Q)-b,4),np.maximum(9-az,az-84)*.8,4)
    for s in(1,-1): P.append(shell((-14,min(0,s*54),612),(82,max(0,s*54),674),v*.8,mk,0.,2.,ck,lambda Q:dent(Q,541,.9)-1.2*np.exp(-((ck(Q)+4.5)/1.)**2),1.1,1.3).mesh('visor','head',IRON,1,1,rough=.6,metal=.62))
    for s in(1,-1):
        for az,r in((20,220),(42,222),(62,217),(76,204),(30,208)): a=np.radians(az); q,n=seat(mk,A(6+100*np.cos(a),s*100*np.sin(a),FLOOR-r),-A(np.cos(a),s*np.sin(a),0),2.6); P.append(rivet(q,n,1.9,'head'))
        P.append(shell((-16,min(s*30,s*58),640),(12,max(s*30,s*58),672),v,mk,1.6,1.8,lambda Q:smx(np.abs(Q[...,0]+2)-5,smx(190-R_(Q),R_(Q)-208,2),2),None,.4,1.).mesh('strap','head',LEATHER*1.2,1,1,rough=.75))
    return P
# ---------------------------------------------------------------- shoulders: three overlapping lames, no thorns
def pads():
    P=[]
    for s in(1,-1):
        L='LR'[s<0]; b='pad'+L; sd=600+20*s; c=pt(520,s*86,302)
        def f(Q): q=Q-c; z=np.maximum(q[...,2]+.40*np.maximum(s*q[...,1]+12,0)*np.clip(q[...,2]/12,0,1),0); fl=1+.10*np.clip(-q[...,2]/20,0,2.4); return elld(np.stack([q[...,0]/fl,q[...,1]/fl,z],-1),0.,A(54,62,64))
        mir=lambda Q:s*Q[...,1]; lo=A(-96,min(s*36,s*182),498); hi=A(66,max(s*36,s*182),634); inn=lambda Q:I_(R_(Q),[230,250,284,300,340],[62,54,54,74,96])
        for k,(a0,a1,o) in enumerate(((200,282,6.6),(270,310,3.),(297,338,-.6))):
            rim=lambda Q,a1=a1:a1+3.5*np.sin(mir(Q)*.05+k)-.05*Q[...,0]+.12*(mir(Q)-110)
            m=lambda Q,a0=a0,rim=rim,k=k:smx(smx(inn(Q)-mir(Q)+(0 if k==0 else 2),R_(Q)-rim(Q),8),a0-R_(Q),3)+chip(Q,sd+k,1.4)
            P.append(shell(lo,hi,V*.62,f,o,2.8,m,lambda Q,k=k:crab(Q,sd+k,.95),2.2,2.2).mesh('pad' if k==0 else 'lame',b,SHELL*(1-.04*k),1,1,rough=.7))
            for x in(-34,-4,26): r=a1-9-.05*x; q,n=seat(f,A(x-14,s*230,FLOOR-r-3),(0,-s,0),o+3.2); P.append(rivet(q,n,2.8,b))
        for x,y,z,k,R0,r in((40,40,26,6,12,6.),(-10,62,14,4,10,5.4),(-40,30,34,4,10,5.)): d=nrm(A(x,s*(y+6*s),z)); q,n=seat(f,c+d*150,-d,9.); P+=cluster(f,q,n,k,R0,b,sd+40+abs(x),r,9.6)
    return P
def arms():
    def rc(p):
        if p.name=='vambrace': p.name='bracer'; k=np.clip(p.col.mean(1)/SHELL.mean(),.35,1.3); p.col=np.clip(LEATHER*1.5*k[:,None],0,1); p.rough=0*p.col[:,0]+.7
    P=shared('arms',(),rc)
    for p in P:
        if p.bone=='handR': q=p.v/K-WR; w=np.clip((10-q[:,2])/22,0,1)[:,None] if p.name=='glove' else 1.; p.v=(WR+q*(1-w)+(q@RT.T)*w)*K
    return P
def torso():
    P=shared('torso',('barn',)); f=lambda Q:chestF(unw(Q)); th=lambda Q:Q[...,1]
    # strap from his left shoulder (quiver) down to the right hip, over the chest, with a buckle
    top=lambda Q:np.maximum(body(Q),-99); g_=lambda Q:smin(body(Q)-1.5,np.maximum(f(Q)-7.6,15-Q[...,0]),4)
    for yy0,r0,yy1,r1 in((62,250,-70,412),): 
        u=nrm(A(yy1-yy0,r1-r0)); d=lambda Q:(-(Q[...,1]-yy0)*u[1]+(R_(Q)-r0)*u[0]); al=lambda Q:(Q[...,1]-yy0)*u[0]+(R_(Q)-r0)*u[1]; L=np.hypot(yy1-yy0,r1-r0)
        P.append(shell((-10,-90,430),(106,86,625),V*.6,g_,1.6,2.2,lambda Q:smx(np.abs(d(Q))-8.5,smx(-al(Q)-10,al(Q)-L-6,2),2),lambda Q:hide(Q,611,.7)-1.*np.exp(-((np.abs(d(Q))-6.2)/.9)**2),.6,1.3).mesh('strapq','chest',LEATHER*1.3,1,1,rough=.74))
        t=.42; q,n=seat(g_,A(160,yy0+(yy1-yy0)*t,FLOOR-(r0+(r1-r0)*t)),(-1,0,0),4.4); P.append(buckle(q,n,A(0,u[1],u[0]),11,12,3.2,'chest'))
        for t in(.2,.27,.62,.70): q,n=seat(g_,A(160,yy0+(yy1-yy0)*t,FLOOR-(r0+(r1-r0)*t)),(-1,0,0),3.8); P.append(rivet(q,n,2.,'chest'))
    for y,r,k,R0,s,rm in((44,292,4,8,31,5.4),(-46,382,6,11,33,7.),(48,380,4,9,34,5.4),(-50,300,2,5,35,4.)): q,n=seat(f,A(140,y,FLOOR-r),(-1,0,0),6.); P+=cluster(f,q,n,k,R0,'chest',630+s,rm,6.4)
    for p in P:      # what lies under the scarf goes down a little
        if p.name in('strapq','jerkin','chest','chestrim','rivet'): q=p.v/K; w=np.clip((286-R_(q))/26,0,1)*(q[:,0]>0)*(p.bone=='chest'); q[:,0]-=(17 if p.name=='strapq' else 9)*w; p.v=q*K
    return P
def legs(): return shared('legs')
def tassets(): return shared('tassets')
def cloths(): return shared('cloths')
def scarf():
    P=shared('scarf')
    for p in P: q=p.v/K; r=R_(q); fw=np.clip((q[:,0]+8)/70,0,1); sd=np.clip((q[:,0]+62)/50,0,1)*np.clip((250-r)/45,0,1); q[:,2]-=fw**1.3*(24-6*np.clip(np.abs(q[:,1])/90,0,1))+22*sd*np.clip(np.abs(q[:,1])/50,0,1); q[:,0]+=9*fw**1.3; p.v=q*K
    return P
# ---------------------------------------------------------------- back: shell plate with the team band, bundle of five harpoons behind his left shoulder
QC=A(-97,43,FLOOR-418); QT=A(-101,63,FLOOR-60)      # foot and mouth of the bundle
HP=[(a*.62,c*.72) for a,c in [(0,0),(64,-6.),(99,-7.),(144,-21.),(133,-8.),(192,-9.),(192,9.),(144,10),(159,27),(111,11),(88,10.5),(101,33),(61,16)]]
def harpoon(b,L,seed,head=1.):
    """harpoon along +X, tip at L, tail at 0"""
    P=[]; pts=[(L-a*head,c*head) for a,c in HP]; o2=poly(pts,(L-130*head,-30,L+10,36),5); T_=lambda Q:np.minimum(np.maximum(-o2(Q[...,0],Q[...,1]),0)*.62,6.8*head)
    P.append(grid((L-128*head,-28,-11),(L+5,34,11),V*.42,lambda Q:np.maximum((np.abs(Q[...,2])-T_(Q))*.8,o2(Q[...,0],Q[...,1]))-.3*dent(Q,seed,.8)).mesh('blade',b,IRON*2.3,1,1,rough=.42,metal=.8)); e=L-117*head
    P.append(revolve(A(e,0,0),(1,0,0),[(6.,-3),(9.4,-2.5),(9.8,2),(9.,4),(8.8,16),(9.6,18),(9.4,22),(6,23)],26,b,'collar2',IRON*1.2,rough=.55,metal=.7).orient())
    n,m=700,20; x=np.linspace(0,e,n); a=np.linspace(0,2*np.pi,m,endpoint=False); xx,aa=np.meshgrid(x,a,indexing='ij'); q=np.stack([xx*.10+seed*7,6*np.cos(aa),6*np.sin(aa)],-1).reshape(-1,3); r=6.6+(.45*noise(q,.4,411)+.3*noise(q,.9,412)).reshape(n,m); S=np.stack([xx,r*np.cos(aa),r*np.sin(aa)],-1); p=Part(S.reshape(-1,3)*K,grid_f(n,m,False,True),WOOD,rough=.7,bone=b,name='haft').orient(); p.col=np.clip(WOOD*1.15*(1+.7*noise(q,.45,414)+.4*noise(q,1.1,415))[:,None],0,1); P.append(p)
    P.append(revolve(A(0,0,0),(1,0,0),[(.01,-1),(6.6,0),(8.4,1.5),(8.6,14),(7,15.5)],24,b,'collar2',IRON*1.1,rough=.6,metal=.65)); return P
def back():
    b='chest'; P=[]; ax=nrm(QT-QC); u=nrm(np.cross(A(1,0,0),ax)); w=np.cross(ax,u)      # u sideways, w front/back
    for i,(du,dw,dl,ro) in enumerate(((14,7,18,20),(-1,8,-4,-35),(-15,5,-24,65),(7,-7,-46,110),(-8,-7,-66,-80))):
        sp=nrm(ax+u*du*.0022+w*dw*.0016); r=np.radians(ro+90); U=u*np.cos(r)+w*np.sin(r); L=np.linalg.norm(QT-QC)+dl; P+=place(harpoon(b,L,640+i,.92),sp,U,np.cross(sp,U),A(0,0,0),QC+u*du+w*dw)
    ring=lambda k,ru,rw,n=80:[QC+ax*k+u*ru*np.cos(a)+w*rw*np.sin(a) for a in np.linspace(0,2*np.pi,n)]
    for k,ru,rw,r in((232,31,23,5.2),(241,31.5,23.5,5.2),(250,31,23,5.),(24,29,21,5.),(33,29.5,21.5,5.)): P.append(twist(ring(k,ru,rw),r,b,'rope',18,700,20,.30))
    P.append(twist([QC+ax*(228+30*t)+u*(30*np.cos(1.2+t*1.7)*1.12)-w*(26*np.sin(1.2+t*1.7)*1.1) for t in np.linspace(0,1,20)],4.6,b,'rope',18,260,18,.3))
    # plate: broken shell slab, tied over his right half of the back
    pf=lambda Q:Q[...,0]+I_(R_(Q),[250,300,360,430],[76,86,90,84])-(((Q[...,1]+22)/70)**2)*12; sil=[(-62,276),(-50,266),(-22,262),(2,268),(10,280),(8,318),(13,352),(9,398),(0,410),(-16,405),(-27,414),(-44,411),(-52,400),(-61,396),(-66,350),(-60,318)]; o2=poly([(y,r) for y,r in sil],(-90,240,40,440),4)
    m=lambda Q:o2(Q[...,1],R_(Q))+chip(Q,651,1.6); p=shell((-120,-84,425),(-52,36,612),V*.6,lambda Q:-pf(Q),0.,4.6,m,lambda Q:crab(Q,652,1.05),2.,2.6,False).mesh('chest','chest',SHELL,1,1,rough=.7); q=p.v/K; wr=noise(q,.10,653)+.7*noise(q,.28,654)+.5*noise(q,.6,655); p.team=np.clip((17-np.abs(R_(q)-335-.06*q[:,1]))*1.2+.5,0,1)*np.clip((.95-wr)*3.5,0,1)*(pf(q)<0); p.name='backplate'; p.base=p.col.copy(); p.band=p.team; P.append(p)
    sf=lambda Q:np.maximum(-pf(Q),o2(Q[...,1],R_(Q)))
    for y,r,k,R0,rm in((-10,284,4,10,8.5),(-46,386,6,13,8.),(-50,284,3,8,5.),(-4,392,3,8,5.4)): q,n=seat(lambda Q:-pf(Q),A(-140,y,FLOOR-r),(1,0,0),4.); P+=cluster(lambda Q:-pf(Q),q,n,k,R0,b,660+r+y,rm,5.)
    for r in(300,372): P.append(twist([A(-I_(rr,[250,300,360,430],[76,86,90,84])-(3.5+7.*np.cos(t*1.45)),-24+44*t*1.05,FLOOR-rr) for t in np.linspace(-1,1,40) for rr in[r+3*np.sin(t*3)]],4.2,b,'rope',17,500,18,.3))
    return P
# ---------------------------------------------------------------- harpoon bow along +X, butt at 0, groove up (+Z)
ST=372.; GR=118.; HL=430.          # stock length, place of the right hand, harpoon length
def weapon():
    b='itemR'; P=[]
    # wooden stock: thin wrist where the hand sits, club-like butt, thick fore-end
    hz=lambda x:I_(x,[30,42,70,96,140,176,250,372],[21,23,18,12.6,12.6,17,18,15]); hy=lambda x:I_(x,[30,42,70,96,140,176,250,372],[14,16,14.5,12.2,12.2,17,17,14.5]); zc=lambda x:I_(x,[30,70,96,140,176,372],[-5,-3,0,0,0,0])
    def wood(Q): x=Q[...,0]; a=hy(x); c=hz(x); q=((np.abs(Q[...,1])/a)**3.2+(np.abs(Q[...,2]-zc(x))/c)**3.2)**(1/3.2); d=(q-1)*np.minimum(a,c)*.85; return smx(d,np.abs(x-201)-171,4)
    p=grid((26,-22,-34),(ST+5,22,26),V*.6,lambda Q:wood(Q)-1.1*noise(Q*[.10,1,1],.35,701)-.5*noise(Q*[.10,1,1],.9,702)+1.3*np.clip(noise(Q*[.08,1,1],.6,703)-.4,0,1)).mesh('stockw',b,WOOD,1,1,rough=.7); q=p.v/K*[.10,1,1]; p.col=np.clip(WOOD*1.35*(1+.6*noise(q,.45,704)+.35*noise(q,1.1,705))[:,None],0,1); p.name='stockw'; P.append(p)
    # iron deck with the groove, starts in front of the hand
    dk=lambda Q:smx(smx(np.maximum(np.abs(Q[...,1])-11.5,np.abs(Q[...,2]-20)-6.5),np.abs(Q[...,0]-275)-116,3),9.2-np.hypot(Q[...,1],Q[...,2]-29),1.5); P.append(grid((154,-16,8),(396,16,32),V*.5,lambda Q:dk(Q)-.6*dent(Q,711,.8)).mesh('deck',b,IRON*1.15,1,1,rough=.58,metal=.65))
    band=lambda x,w,o,name='shieldrim',col=IRON*1.2:P.append(shell((x-w-4,-32,-36),(x+w+4,32,34),V*.5,lambda Q:smin(wood(Q),np.maximum(np.abs(Q[...,1])-11.5,np.abs(Q[...,2]-16)-9.5)*(Q[...,0]*0+1),3) if x>160 else wood(Q),o,2.2,lambda Q:np.abs(Q[...,0]-x)-w,lambda Q:dent(Q,712+int(x),.7),.8,1.3).mesh(name,b,col,1,1,rough=.58,metal=.66))
    for x,w in((38,9),(84,5),(170,7),(262,6),(312,8),(362,9)): band(x,w,1.6); [P.append(rivet(A(x,s*(I_(x,[30,42,70,96,140,176,250,372],[14,16,14.5,12.2,12.2,17,17,14.5])+3.8),-4),(0,s,0),2.8,b)) for s in(1,-1)]
    P.append(revolve(A(24,0,-5),(1,0,0),[(.01,-3),(10,-2.4),(13,0),(13.5,4),(12,6)],28,b,'boss',IRON*1.3,lambda R,H_,a,p:(R*(1+.28*np.abs(np.sin(a))),H_),rough=.55,metal=.7))
    # rope round the fore-end, trigger loop, trigger, nut
    k=6; t=np.linspace(0,2*np.pi*k,k*26); P.append(twist(np.stack([292+(-22+7.*t/(2*np.pi)),19.5*np.cos(t),-2+20.5*np.sin(t)],-1),3.8,b,'rope',11,len(t)*5,12,.22)) if False else None
    t=np.linspace(0,1,50); P.append(twist(np.stack([96+62*t,0*t+1.5*np.sin(t*7),-13-27*np.sin(np.pi*t)**.8],-1),3.8,b,'rope',14,400,16,.3)); P.append(tube(np.stack([150-6*t,0*t,-10-20*t+3*t*t],-1)*K,lambda q:K*(3.4-1.4*q),n=60,m=14,col=IRON*1.4,rough=.5,metal=.7,bone=b,name='buckle'))
    P.append(revolve(A(166,-9,24),(0,1,0),[(.01,0),(7,.2),(8,2),(8,16),(7,17.8),(.01,18)],26,b,'boss',IRON*1.5,rough=.5,metal=.7))
    # two claw-horn limbs, in a socket each, bent back; ringed like a crab's leg
    for s in(1,-1):
        c=[(306,s*15,8),(322,s*38,9),(322,s*68,10),(300,s*94,10),(266,s*104,9),(232,s*99,8)]; C=spline(np.array(c,float),220); R0=lambda q:I_(q,[0,.08,.3,.55,.8,.95,1],[11,13.6,13,11,8.4,6.,4.8]); lb='limbL' if s>0 else 'limbR'; ph=s*3
        P.append(tube(C*K,lambda q:K*R0(q),n=560,m=48,raw=True,disp=lambda tt,aa:K*(R0(tt)*(.16*np.abs(np.sin(tt*np.pi*7))**.45-.10)+.5*np.sin(aa*2+ph)+.5*fbm(np.stack([tt*160,9*np.cos(aa),9*np.sin(aa)],-1).reshape(-1,3),.12,3,720+ph).reshape(np.shape(tt))),col=BONE,rough=.6,bone=lb,name='limb')); p=P[-1]; q=p.v/K; p.col=np.clip(lerp(hexc('#7d5a36'),hexc('#c6a679'),np.clip(.55+.6*noise(q,.12,730)+.4*noise(q,.4,731),0,1)[:,None]),0,1)
        for qq in(0.0,.075): i=int(qq*219); d=nrm(C[i+3]-C[i]); P.append(revolve(C[i]-d*2,d,[(12,-4),(17,-3.4),(17.6,0),(17,4),(12.6,5)],30,b if qq==0 else lb,'boss',IRON*1.25,rough=.55,metal=.68))
        for z in(-1,0,1): i=212; d=nrm(C[i]-C[i-4]); n0,u_,w_=base(d); a=np.linspace(0,2*np.pi,24); P.append(twist([C[i]+d*z*4.6+(u_*np.cos(q)+w_*np.sin(q))*6.6 for q in a],2.6,lb,'rope',9,200,12,.25))
        # string: drawn to the nut
        a,e=C[212],A(168,s*3.,26.5); t=np.linspace(0,1,60)[:,None]; P.append(twist(a+(e-a)*t,2.3,'string','rope',8,900,12,.25))
    P+=[p for p in place(harpoon('itemL',HL,740,1.18),A(1,0,0),A(0,.94,.34),A(0,-.34,.94),A(0,0,0),A(176,0,30))]
    return P
GROUPS=dict(head=head,helmet=helmet,pads=pads,arms=arms,torso=torso,legs=legs,tassets=tassets,cloths=cloths,scarf=scarf,back=back,weapon=weapon)
TILT=np.radians(float(os.environ.get('TILT','34'))); ROLL=np.radians(float(os.environ.get('ROLL','105')))
WR=warp(pt(482,-162,490)*K)/K; RT=np.array([[np.cos(TILT),0,np.sin(TILT)],[0,1,0],[-np.sin(TILT),0,np.cos(TILT)]])
HFT=lambda s:warp(HAFT(s)*K)/K if s>0 else WR+RT@(warp(HAFT(-1)*K)/K-WR)
D0=RT@A(1.,0,0); U0=RT@A(0,np.sin(ROLL),-np.cos(ROLL))          # shot direction and top of the weapon in the resting fist
def build(k):
    P=GROUPS[k]()
    if k=='weapon': P=place(P,D0,np.cross(U0,D0),U0,A(GR,0,0),HFT(-1))
    return P
def load(which=None):
    out=[]
    for k in(which or GROUPS): out+=pickle.load(open(f'cache_h/{k}.pkl','rb'))
    warts(out)
    for p in out:
        if hasattr(p,'wart') and not hasattr(p,'tinted'): p.col=p.col*(1+p.wart[:,None]*(np.array([1.12,.86,.55])-1)); p.tinted=1
    return [p for p in out if p.name!='instep']
def run(k):
    import time,traceback; t=time.time()
    try: P=build(k); pickle.dump(P,open(f'cache_h/{k}.pkl','wb'),4); print(k,len(P),sum(len(p.v) for p in P),round(time.time()-t,1),flush=True)
    except Exception: print('FAILED',k); traceback.print_exc()
if __name__=='__main__':
    os.makedirs('cache_h',exist_ok=True); from multiprocessing import get_context
    with get_context('fork').Pool(int(os.environ.get('N','4'))) as pool: pool.map(run,sys.argv[1:] or list(GROUPS),1)
