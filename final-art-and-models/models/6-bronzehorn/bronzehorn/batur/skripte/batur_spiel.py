from leute import *
import kit; kit.RMAX=.26
import bk, batur as M
import egame; egame.NOCULL={'rock','aermel','aermelW'}
NAME='BH_Batur'; OUTD='/root/w/out_batur'; SCALE=1.25; MIRR=False
GL,GR=M.griff(1),M.griff(-1)
J=dict(hips=A(4,0,452),spine=A(6,0,515),chest=A(2,0,585),neck=A(6,0,694),head=A(12,0,728),jaw=A(34,0,722),capeA=A(-92,0,650),capeB=A(-100,0,600),capeC=A(-104,0,560),capeS=A(-14,126,600),skirtF=A(112,0,478),skirtB=A(-86,0,470),arm=A(-16,88,668),fore=A(-24,142,552),hand=A(38,156,452),thigh=A(2,56,440),shin=A(6,100,232),foot=A(-4,120,62),braid=A(96,8,690))
bart=dict(braidL=('head',A(98,0,684)*K),braidR=('braidL',A(112,0,600)*K))      # the plaited beard: two joints one below the other
R=rig(J,GR,GL,bart); w=W(J); w.neu=.62; w.weich=70; w.zug=.90
def bartw(P): z=P[:,2]/K; a=st(705,662,z); b=st(628,560,z); return {'head':1-a,'braidL':a*(1-b),'braidR':a*b}
def koecherw(P): z=P[:,2]/K; a=.8*st(500,330,z); return {'hips':1-a,'thighR':a}
def seilw(P): x=(P/K-A(100,20,488)); d=GL-A(100,20,488); t=np.clip((P[:,1]/K-22)/88,0,1); t=st(0,1,t); return {'hips':1-t,'itemL':t}
def rockw(P):
    """coat: below the belt it soon goes with the thighs, so no knee comes through"""
    z=P[:,2]/K; x=P[:,0]/K; y=P[:,1]/K; a=st(478,340,z); l=st(-60,60,y); f=st(-60,30,x); t=a*(.62+.38*f); u=1-t; q=u*st(0,.4,a); return {'thighL':t*l,'thighR':t*(1-l),'skirtB':q*(1-f),'skirtF':0*t,'hips':u-q*(1-f)}
def last(p): return p.name in('rolle','kappe','holz','horn','ringH','horn') or p.v[:,0].mean()/K<-60 or (p.bone=='chest' and p.name not in('zott','collar','furB0','futter') and p.v[:,2].mean()/K>745)      # the straps in front of the posts stay with the frame
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('collar','zott') and b=='chest': return w.mantel
    if n=='rock': return rockw
    if n=='unter': return rockw
    if b=='skirtF': return w.zunge
    if n=='seil': return seilw
    if b=='hips' and p.v[:,1].mean()/K<-60 and p.v[:,2].min()/K<468: return koecherw
    if b=='chest' and not last(p): return w.torso
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n in('haut','aermelW'): return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n in('bart','bartkern','ringb') and b=='head': return bartw
    return b
KEEP=dict(kopf=3.2,auge=2.5,braue=1,hand=1.8,collar=.5,sohle=.7,stiefel=1.2,haut=1.6,tunic=.4,aermel=.3,rock=1.1,kordel=.5,panzer=1.,schiene=1.3,gurt=.8,horn=1.5,ringH=1.1,rolle=1.1,kappe=1.1,holz=.8,pfahl=1.1,pfahlkopf=1.8,tasset=1.2,unter=.5,bartkern=.9,ringb=1.2,schnalle=.8,seil=1.)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,collar=1.1,furB0=1.,sohle=.6,tunic=.5,panzer=1.,rock=1.15,rolle=1.1,horn=1.1,unter=.5,aermel=.4)
SMALL={'ringb','kordel','amber'}; DETAIL=('rivet',)
LODS=(88,28,8.5); SHARES=dict(zott=1.,bart=1.1,braue=1.4)
SZENE=[(0,.20,2.3,7)]; S_SHARES=dict(zott=.62,bart=2.6,braue=4.); S_WIDE=dict(bart=.95,braue=.5)      # entrance model: fewer but complete strands
WEICH=.055; SPITZE=dict(hair=(.40,1.00,1.25,.62,.18),brown=(.80,.52,1.,.52,.16))
LEVELS=[(1,.085,2.9,5),(2,.075,3.2,4),(3,.022,5.2,3)]; FULL=[(0,.40,1.35,8)]
WIDE=dict(bart=1.5); ROWS=lambda n:{}
bk.HAIR=np.asarray(M.WOL)*[.60,.63,.66]; GRAU=[('bart','braue'),np.asarray(M.GREY)*[1.10,1.12,1.14]]; STRAEHNE=('zott',); WOLLE=0
def prep(S):
    out=[]
    for p in S:
        if p.name=='kopf': q=p.v/K; m=st(727,721,q[:,2])*st(45,55,q[:,0]); p=p.copy(p.v); p.col=p.col*(1-m[:,None])+np.asarray(M.GREY)*.45*m[:,None]      # skin under the beard takes the beard's shade
        if p.name=='hose': z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+10)/60,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.42*k[:,None]); p=p.copy(v)
        out.append(p)
    return out
def nr(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
D0=dict(L=nr((-.45,.19,-.87)),R=nr((-.62,-.10,-.80)))
def kuerz(a,b):
    """shortest turn from direction a to b"""
    v=np.cross(a,b); c=a@b; 
    if c<-.9999: q=nr(np.cross(a,(0,0,1.) if abs(a[2])<.9 else (1.,0,0))); return 2*np.outer(q,q)-np.eye(3)
    X=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+X+X@X/(1+c)
def um(a,g): a=nr(a); g=math.radians(g); X=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(g)*X+(1-math.cos(g))*X@X
mix=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
class Moves(Kampf):
    """a stake in each fist, point down like a dagger; heavy load, short heavy steps; the left hand stays near the belt, the rope runs there"""
    stride=.31; crouch=.05; bounce=.022
    def pf(s,p,n,at,spitze,dreh=0.,bend=None):
        """fist n around the point at, the stake's tip towards spitze, turned by dreh about the stake"""
        d=nr(spitze); C=um(d,dreh)@kuerz(D0[n],d); y=1 if n=='L' else -1; p.reach('arm'+n,'fore'+n,'hand'+n,V(*at)-C@s.off(n),V(*((-.6,y,-.35) if bend is None else bend)),C)
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.pf(p,'R',B(.19,-.38,1.02+.004*w),(-.30,-.10,-.95)); s.pf(p,'L',B(.17,.36,.96+.004*w),(-.42,.18,-.88))
        elif k=='ready': s.pf(p,'R',B(.34,-.30,1.42+.012*w+(.03 if v else 0)),(.42,.10,-.90),0,(-.3,-1,-.5)); s.pf(p,'L',B(.30,.30,1.05+.008*w),(.55,-.10,-.82))
        elif k=='walk': s.pf(p,'R',B(.14-.13*w,-.40,1.00+.02*abs(w)),(-.38+.10*w,-.12,-.92)); s.pf(p,'L',B(.14+.11*w,.38,.97+.02*abs(w)),(-.42-.10*w,.16,-.90))
        elif k=='run': s.pf(p,'R',B(.18-.20*w,-.38,1.10+.04*abs(w)),(-.55+.2*w,-.12,-.82)); s.pf(p,'L',B(.18+.17*w,.37,1.05+.04*abs(w)),(-.55-.2*w,.14,-.82))
        elif k=='victory': s.pf(p,'R',B(.10,-.42,1.86+.06*w),(-.10,.05,-1.),0,(-.2,-1,-.1)); s.pf(p,'L',B(.20,.36,1.05+.02*w),(-.35,.15,-.9))
    def legs(s,p,fl=None,fr=None,tl=0,tr=0):
        # the big boots turn about toe or heel, not through the ground
        h=lambda o,a:(lambda o:V(o[0],o[1],o[2]+(.20 if a>0 else .13)*abs(math.sin(math.radians(a)))))(o if o is not None else (0,0,0)); super().legs(p,h(fl,tl),h(fr,tr),tl,tr)
    def last(s,p,a): s.tuch(p,a*.5,0,0,0)
    def stich(s,p,t,art):
        """0 stab from above, 1 sweep from outside with the flat head, 2 thrust from below"""
        a=float(keys(t,(0,0),(.34,-1),(.50,1),(.66,1.),(1,0))); f=max(a,0); z=max(-a,0); sd=art==1
        p.shift('hips',x=.13*f-.05*z,z=-.085-.06*f+.035*z); p.turn('hips',yaw(-20-(14 if sd else 7)*z+(32 if sd else 24)*f)); p.turn('spine',pitch(7+(16 if art<2 else 6)*f-9*z)); p.turn('chest',yaw(-12-(22 if sd else 10)*z+(34 if sd else 24)*f),pitch(-5*z+7*f)); p.turn('neck',yaw(12-8*f)); p.turn('head',yaw(20+(24 if sd else 10)*z-(40 if sd else 28)*f),pitch(-6-10*f+6*z))
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda q:V(*q)+hx*[1,1,.8]; r0=(.34,-.30,1.42); d0=(.42,.10,-.90)
        if art==0: at=mix(mix(r0,(.02,-.36,1.84),z),(.66,-.02,1.02),f); d=mix(mix(d0,(.75,.05,-.55),z),(.62,.10,-.78),f)
        elif art==1: at=mix(mix(r0,(.02,-.68,1.36),z),(.62,.22,1.16),f); d=mix(mix(d0,(.35,-.80,-.45),z),(.80,.62,-.10),f)
        else: at=mix(mix(r0,(-.02,-.46,.92),z),(.72,-.06,1.34),f); d=mix(mix(d0,(.92,.05,-.35),z),(.93,.05,.32),f)
        s.pf(p,'R',B(at),d,0,(-.4,-1,-.4)); s.pf(p,'L',B((.30-.08*f,.30+.05*f,1.05-.02*f)),(.55-.7*f,-.10+.2*f,-.82)); s.tuch(p,5+8*f-5*z,5*f,4*f,3); p.turn('skirtF',pitch(-5-8*f)); s.bart_(p,-4-14*f-5*z); s.legs(p,(.24+.12*f,.05,.06*float(keys(t,(0,0),(.38,1),(.48,0),(1,0)))),(-.22,-.06,0),0,8+18*f)
    def walk(s,p,t): super().walk(p,t); p.turn('skirtF',pitch(6))
    def run(s,p,t): super().run(p,t); p.turn('skirtF',pitch(9))
    def ready(s,p,t,v=0): super().ready(p,t,v); p.turn('skirtF',pitch(5))
    def bart_(s,p,a): p.turn('braidL',pitch(a*.6)); p.turn('braidR',pitch(a*.7))
    def zoepfe(s,p,a): s.bart_(p,a*.55)
    def spread(s):
        p=super().spread(); return p
    def attack(s,p,t): s.stich(p,t,0)
    def attack2(s,p,t): s.stich(p,t,1)
    def attack3(s,p,t): s.stich(p,t,2)
    def cast(s,p,t):
        """throws: the arm goes far back, the whole body follows, the stake is let go at the full reach; the free fist stays at the belt"""
        a=float(keys(t,(0,0),(.36,-1),(.52,1),(.68,1),(1,0))); f=max(a,0); z=max(-a,0); p.shift('hips',x=.12*f-.08*z,z=-.06-.05*f-.02*z); p.turn('hips',yaw(-14-22*z+34*f)); p.turn('spine',pitch(2-10*z+16*f)); p.turn('chest',yaw(-8-24*z+34*f),pitch(-6*z+6*f)); p.turn('head',yaw(18+34*z-46*f),pitch(-4-6*f))
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda q:V(*q)+hx*[1,1,.8]; at=mix(mix((.30,-.32,1.30),(-.26,-.46,1.80),z),(.74,-.10,1.50),f); d=mix(mix((.30,.05,-.95),(.96,.05,-.02),z),(.97,.12,-.22),f); s.pf(p,'R',B(at),d,0,(-.4,-1,-.2)); s.pf(p,'L',B((.26,.34,1.02+.10*z)),(.10,.05,-.95)); s.tuch(p,4+8*f-4*z,4*f); p.turn('skirtF',pitch(-8-10*f)); s.bart_(p,-6*z-12*f); s.legs(p,(.20+.14*f,.05,.07*float(keys(t,(0,0),(.40,1),(.50,0),(1,0)))),(-.22,-.05,0),0,8+18*f)
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda q:V(*q)+hx; s.pf(p,'R',B(mix((.34,-.30,1.42),(.42,-.10,1.52),k)),mix((.42,.10,-.90),(.25,.72,-.45),k)); s.pf(p,'L',B(mix((.30,.30,1.05),(.42,.16,1.30),k)),mix((.55,-.10,-.82),(.25,-.70,-.55),k))
    def hit(s,p,t,sd,k):
        q=float(keys(t,(0,0),(.22,1),(1,0))); s.ready(p,0); p.shift('hips',x=-.05*q*k,z=-.03*q*k); p.turn('spine',pitch(-7*q*k)); p.turn('chest',yaw(sd*14*q*k)); p.turn('head',pitch(-10*q*k),yaw(sd*14*q)); s.bart_(p,-14*q*k)
    def death(s,p,t,front=False):
        if front: return s.fall_vor(p,t)
        # the load pulls him over backwards: he sits down hard and comes to rest leaning on his own tent roll
        k=float(keys(t,(0,0),(.20,1),(1,1))); g=min(1,max(0,(t-.12)/.50)); f=ease(g)**1.35; hz=s.rig.head['hips'][2]; nach=math.sin(math.pi*min(1,max(0,(t-.62)/.2)))*4
        p.shift('hips',x=-.06*k-.30*f,z=-.12*k*(1-f)-(hz-.33)*f+.13*math.sin(math.pi*min(1,f*1.15))); p.turn('hips',pitch(-58*f-6*k*(1-f)),yaw(5*f)); p.turn('spine',pitch(-4*f)); p.turn('chest',pitch(-10*k*(1-f)-3*f-nach)); p.turn('neck',pitch(4*f)); p.turn('head',pitch(-14*k*(1-f)+18*f+nach),yaw(16*f),roll(10*f)); s.bart_(p,-10*k*(1-f)-52*f)
        for n,y in(('L',1),('R',-1)): p.turn('thigh'+n,pitch(-26*k*(1-f)-(37 if y>0 else 33)*f),roll(y*12*f)); p.turn('shin'+n,pitch(46*k*(1-f)+(3 if y>0 else 12)*f)); p.turn('foot'+n,pitch(-20*k*(1-f)+8*f),roll(y*14*f))
        hx=p.world('hips')[1]; q=f; s.pf(p,'R',mix(hx+V(.30,-.40,.40),V(hx[0]+.10,-.66,.16),q),mix((.2,-.2,-.95),(.86,-.45,-.03),q)); s.pf(p,'L',mix(hx+V(.28,.38,.05),V(hx[0]+.12,.58,.16),q),mix((-.2,.2,-.95),(.90,.36,-.03),q)); p.turn('skirtF',pitch(-30*f)); p.turn('skirtB',pitch(-34*f)); s.tuch(p,-6*k*(1-f),0,0,6*f)
    def fall_vor(s,p,t):
        # on both knees first, then forwards under the load
        k=float(keys(t,(0,0),(.22,1),(1,1))); a=ease(min(1,max(0,(t-.08)/.30))); f=ease(min(1,max(0,(t-.42)/.34)))**1.4; hz=s.rig.head['hips'][2]; kn=s.rig.head['hips'][2]-s.rig.head['shinL'][2]
        p.shift('hips',x=.10*a+.26*f,z=-(hz-kn-.12)*a*(1-f)-(hz-.42)*f+.15*math.sin(math.pi*f)); p.turn('hips',pitch(12*a*(1-f)+80*f)); p.turn('spine',pitch(8*a*(1-f)+4*f)); p.turn('chest',pitch(10*a*(1-f)+2*f)); p.turn('neck',pitch(-12*f)); p.turn('head',pitch(16*a*(1-f)-14*f),yaw(34*f)); s.bart_(p,-18*a*(1-f)-10*f)
        for n,y in(('L',1),('R',-1)): p.turn('thigh'+n,pitch(-12*a*(1-f)+(-4 if y>0 else 2)*f),roll(y*8*a)); p.turn('shin'+n,pitch(92*a*(1-f)+10*f)); p.turn('foot'+n,pitch(38*a*(1-f)+42*f))
        hx=p.world('hips')[1]; cx=p.world('chest')[1]; s.pf(p,'R',mix(mix(hx+V(.34,-.30,.42),hx+V(.42,-.36,.02),a),V(cx[0]+.42,-.52,.13),f),mix((.3,.0,-.95),(.97,-.20,-.02),f)); s.pf(p,'L',mix(mix(hx+V(.30,.32,.05),hx+V(.26,.38,-.02),a),V(hx[0]+.10,.56,.13),f),mix((-.2,.1,-.95),(-.92,.36,-.02),f)); p.turn('skirtF',pitch(-10*a*(1-f)+4*f)); p.turn('skirtB',pitch(26*a*(1-f)))
    def victory(s,p,t): super().victory(p,t); s.bart_(p,6*math.sin(4*math.pi*t))
WTON=np.array([.50,.48,.44]); GRUND=.58; SCHMUTZ=.8
def grade(c,o,nn,size):
    """bronze (horn bands, bracers, plates) polished where it is worn: about .40 after the game's own roughness curve; the dark patina stays duller"""
    o=o.copy(); m=np.clip(o[:size,:,2]/255.*1.6-.3,0,1); g=o[:size,:,1]/255.; o[:size,:,1]=np.clip((g+(np.clip(.30+(g-.62)*1.5,.20,.62)-g)*m)*255,0,255).astype(np.uint8); return c,o,nn
