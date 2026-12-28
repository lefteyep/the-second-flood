from leute import *
import kit; kit.RMAX=.42
import bogenschuetze as M
from tracht import grip
NAME='BH_Archer'; OUTD='/root/w/out_bog'; SCALE=1.; MIRR=False
J=dict(hips=A(0,0,455),spine=A(2,0,520),chest=A(0,0,590),neck=A(2,0,700),head=A(10,0,742),jaw=A(42,0,742),capeA=A(-50,0,690),capeB=A(-62,0,600),capeC=A(-68,0,520),capeS=A(-4,80,630),skirtF=A(80,0,480),skirtB=A(-66,0,470),arm=A(-4,80,632),fore=A(-6,118,526),hand=A(26,119,412),thigh=A(2,44,440),shin=A(0,72,225),foot=A(-8,88,54),braid=A(24,42,726))
WR=M.WR; GL,GR=M.BHAND,grip(WR*[1,-1,1],-1,.86); SE=M.SEHNE*K; HA=M.HALB*K
R=rig(J,GR,GL,{'capeR':('itemL',(GL+A(0,0,M.SEHNE))*K)}); w=W(J); w.neu=.42; w.weich=62; w.zug=.88
def schweif(P): z=P[:,2]/K; x=P[:,0]/K; a=st(790,640,z)*st(0,-60,x); return {'head':1-a*.85,'capeA':a*.85}
def wurfarm(P): u=np.clip(np.abs(P[:,0]-GL[0]*K)/HA,0,1); f=.10*u**2; return {'itemL':1-f,'capeR':f}
def sehne(P): u=np.clip(np.abs(P[:,0]-GL[0]*K)/(HA*.97),0,1); f=1-.90*u; return {'itemL':1-f,'capeR':f}
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('collar','furC'): return w.mantel
    if n in('rock','trimR'): return w.rock
    if b=='skirtF': return w.zunge
    if n in('tunic','weste'): return w.torso
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n=='aermel': return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n in('haarL','zopfH') or (n=='ringb' and b=='head' and p.v[:,0].max()<-30*K): return schweif
    if n=='zopfV' or (n=='ringb' and b=='head' and p.v[:,2].max()<690*K): return w.zopf
    if n=='bogen': return wurfarm
    if n=='sehne': return sehne
    if b=='itemL': return wurfarm
    return b
KEEP=dict(kopf=3.4,auge=2.5,braue=1,hand=1.8,haarkern=.6,collar=.5,zopfV=1.,zopfH=.7,rock=1.1,sohle=.6,stiefel=1.,tunic=.6,weste=.9,schaft=.7,bogen=2.,sehne=1.2,kordel=.5,sash=.8,zwinge=1.2,schiene=1.,reif=1.5,tasche=1.1,gurt=.8,aermel=1.1,armel=.4,schurz=.6,borte=.6,amber=1.3,muetze=1.2,spange=1.2,klinge=1.2,feder=.7)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.5,collar=1.05,reif=1.4,furC0=1.05,furB0=1.05,trimR0=.9,muetze0=1.05,sohle=.6,amber=1.2,rock=1.1,bogen=1.2)
SMALL={'perle','kordel'}; DETAIL=('rivet',)
LODS=(58,18,5.8); SHARES=dict(haarL=2.6,bart=1.8,braue=1.4,zopfV=.9,zopfH=.7,quaste=.9,furM=.8)
LEVELS=[(1,.052,2.7,5),(2,.032,3.2,4),(3,.0088,5.5,3)]; FULL=[(0,.42,.95,8)]
WIDE=dict(haarL=.34,furM=.8); ROWS=lambda n:dict(haarL={-1:12,0:9,1:6,2:4}[n])
HOSE=(236,440,48,40)
KO=(np.array([-92,-54,474.])*K,)     # mouth of the quiver
class Moves(Kampf):
    """horn bow in the left hand; arrow (joint itemR) and string (joint capeR) are placed in the world"""
    stride=.35; lift=.12; bounce=.024; crouch=.04
    def tuch(s,p,a,b=0,c=0,side=0): p.turn('capeA',pitch(a)); p.turn('capeB',pitch(b)); p.turn('capeC',pitch(c)); p.turn('capeL',roll(side),pitch(a*.8+b*.4))
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(34)),('armR',roll(-34)),('thighL',roll(7)),('thighR',roll(-7)),('skirtF',pitch(-22)),('skirtB',pitch(22)),('capeA',pitch(14)),('capeB',pitch(10)),('braidL',pitch(-14)),('braidR',pitch(-14)),('capeL',roll(12)))]; p.shift('itemL',y=1.1,z=.6); p.shift('itemR',y=-1.1,z=.3); return p
    def legen(s,p,b,at,C):
        """world place for a joint"""
        q=s.rig.parent[b]; Rh,Th=p.world(q); p.R[b]=Rh.T@C; p.move[b]=Rh.T@(V(*at)-Th)-(s.rig.head[b]-s.rig.head[q])
    _leg=None
    def grab(s,p,n,at,C,bend):
        super().grab(p,n,at,C,bend)
        if n=='R' and s._leg: s._leg()
    def weg(s,p):
        """no arrow in the hands: it waits 6 m under the ground, as the other thrown weapons do"""
        s.legen(p,'itemR',V(0,0,-6),np.eye(3))
    def bogen(s,p,at,az=0,el=0,cant=0,zug=0.,bend=(-.2,.8,-.8),pfeil=True):
        """aim direction (az, el up); returns nock point and direction"""
        D=yaw(az)@pitch(-el)@roll(cant); C=D@pitch(-90); s.grab(p,'L',at,C,bend); d=D@V(1,0,0); at=p.world('itemL')[1]; n=at-d*(SE+zug); p.move['capeR']=V(0,0,zug)
        if pfeil: q=at+D@V(0,-.028,.045); x=nrm_(q-n); z=nrm_(D@V(0,0,1)-x*(D@V(0,0,1)@x)); s._leg=lambda M_=np.stack([x,np.cross(z,x),z],1): s.legen(p,'itemR',n,M_)
        else: s._leg=lambda: s.weg(p)
        s._leg()
        return n,D
    def rechte(s,p,at,D=None,bend=(-.8,-1,-.1)): s.grab(p,'R',at,(np.eye(3) if D is None else D)@pitch(-90),bend)
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.bogen(p,V(.16,.42,.98+.004*w),12,-14,-6,pfeil=False); s.grab(p,'R',V(.09,-.36,.92+.006*w),pitch(-12),(-.5,-1,-.2))
        elif k=='ready': n,D=s.bogen(p,B(.46,.14,1.12+.008*w),-6,-24,24,.05+.02*w); s.rechte(p,n,D)
        elif k=='walk': s.bogen(p,B(.18+.05*w,.40,1.0),8,-20,-4,pfeil=False); s.grab(p,'R',B(.08-.12*w,-.36,.96),pitch(-20+14*w),(-.5,-1,-.2))
        elif k=='run': s.bogen(p,B(.22+.09*w,.38,1.04),6,-34,-4,pfeil=False); s.grab(p,'R',B(.14-.20*w,-.33,1.04),pitch(-50+16*w),(-.6,-1,-.3))
        elif k=='death':
            if f<.35: s.bogen(p,B(.30-.1*f,.40+.1*f,1.02*(1-f)+.10*f),10+40*f,-20-40*f,0,pfeil=False)
            else:
                p.turn('armL',roll(60*f),pitch(-20)); q=float(np.clip((f-.35)/.4,0,1)); h=p.world('handL')[1]; s.grab(p,'L',[h[0],h[1],h[2]*(1-q)+.07*q],yaw(35*q)@roll(80*q)@pitch(-50*(1-q)),(-.3,1,-.3))
            p.turn('armR',roll(-46*f-10)); p.turn('foreR',pitch(-26)); s.weg(p)
        elif k=='victory': s.bogen(p,B(.14,.42,1.98+.07*w),20,8,-10,pfeil=False); s.grab(p,'R',B(.22,-.34,1.34+.05*w),pitch(-80),(-.5,-1,-.4))
    def schuss(s,p,t,el=0,cant=8,tief=0.,dreh=0.):
        """draw, loose at .52, take a new arrow from the quiver, back on the string"""
        a=float(keys(t,(0,0),(.26,1),(.60,1),(1,0))); z=float(keys(t,(0,0),(.12,.1),(.40,1),(.52,1),(1,1))) if t<.52 else 0.; los=float(keys(t,(0,0),(.52,0),(.60,1),(.72,.2),(1,0))); hol=float(keys(t,(0,0),(.60,0),(.74,1),(.80,1),(.93,0),(1,0)))
        p.shift('hips',x=-.03*a+.02*los,z=-.085+.05*a-tief*a); p.turn('hips',yaw(-20-24*a)); p.turn('spine',pitch(7-6*a),yaw(-6-8*a)); p.turn('chest',yaw(-12-16*a-dreh*a+10*hol),pitch(2-el*.45*a+2*los)); p.turn('neck',yaw(12+12*a)); p.turn('head',yaw(24+26*a-14*hol),pitch(-6+4*a-el*.35*a)); hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,q:V(x,y,q)+hx*[1,1,.8]
        e=math.radians(el); ziel=V(.62*math.cos(e),-.03,1.66+.58*math.sin(e)); at=B(*(V(.46,.14,1.12)*(1-a)+ziel*a)); da=t<.52 or t>.86; k=float(keys(t,(0,0),(.86,0),(1,1))); n,D=s.bogen(p,at,-6*(1-a),-24*(1-a)+el*a,24*(1-a)+cant*a,(.05+.22*z) if t<.52 else .05*k,pfeil=t<.52 or t>.90)
        hx2=p.point('hips',KO[0]+V(-.02,-.17,.05)); frei=n-D@V(.40*los,.03*los,-.03*los) if t>=.52 else n; at2=frei*(1-hol)+hx2*hol; s.rechte(p,at2,D,(-.7,-1,.25*a*(1-hol)))
        if .74<t<=.90:                       # the new arrow travels with the hand
            Rr,Tr=p.world('handR'); g=at2; x=nrm_(V(.35,-.25,-.9)*(1-k*2)+D@V(1,0,0)*(k*2)+V(0,0,1e-3)); z_=nrm_(np.cross(x,V(0,1,0))); s.legen(p,'itemR',g,np.stack([x,np.cross(z_,x),z_],1))
        s.tuch(p,4+5*a-5*los,4*a,3,2); p.turn('skirtF',pitch(-6-4*a)); s.zoepfe(p,-6+8*los); s.legs(p,(.24,.05,0),(-.22-.04*a,-.06,0),0,8+6*a)
    def attack(s,p,t): s.schuss(p,t)
    def attack2(s,p,t): s.schuss(p,t,10,28,.02,6)
    def attack3(s,p,t): s.schuss(p,t,-4,-14,.10,-4)
    def cast(s,p,t): s.schuss(p,t,42,6,.03)
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; n,D=s.bogen(p,V(.46-.08*k,.14-.06*k,1.12+.24*k)+hx,-6+30*k,-24+20*k,24+40*k,.05*(1-k)); s.rechte(p,n,D); p.turn('chest',pitch(-6*k))
nrm_=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def prep(S):
    out=[]
    for p in S:
        if p.name=='kopf': p=p.copy(p.v); p.col=np.clip(p.col*1.30,0,.95)
        if p.name=='hose': z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+30)/50,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.26*k[:,None]); p=p.copy(v)
        out.append(p)
    return out
