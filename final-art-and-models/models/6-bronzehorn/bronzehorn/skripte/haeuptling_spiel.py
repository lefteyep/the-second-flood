from leute import *
import haeuptling as M
from tracht import grip
NAME='BH_Chief'; OUTD='/root/w/out_chief'; SCALE=1.25; MIRR=False
J=dict(hips=A(4,0,450),spine=A(6,0,515),chest=A(2,0,585),neck=A(-10,0,690),head=A(-8,0,728),jaw=A(16,0,722),capeA=A(-92,0,650),capeB=A(-112,0,430),capeC=A(-124,0,270),capeS=A(-14,118,600),skirtF=A(86,0,490),skirtB=A(-58,0,480),arm=A(-6,112,645),fore=A(-2,137,532),hand=A(34,146,414),thigh=A(6,48,430),shin=A(4,82,212),foot=A(-3,100,54),braid=A(20,48,740))
J=M.strecke(None,J); WR=M.strecke(M.WR); R=rig(J,grip(WR*[1,-1,1],-1,.98),grip(WR,1,.98)); w=W(J)
def special(p):
    n=p.name.rstrip('0') if p.name[-1]=='0' else p.name; b=p.bone; s=b[-1] if isinstance(b,str) else ''
    if n in('collar','furC'): return w.mantel
    if n in('lang','trimL'): return w.lang
    if n in('rock','trimR','unter') : return w.rock
    if n in('zunge','tasset') or b=='skirtF': return w.zunge
    if n in('tunic','kragen'): return w.torso
    if n=='hose': return w.hose(s)
    if n=='stiefel': return w.boot(s)
    if n in('aermel','aermelW') or (n=='furA'): return w.arm(s)
    if n=='hand': return w.hand(s)
    if n=='kopf': return w.kopf
    if n in('haarL','zopfH') or (n=='ringb' and p.v[:,0].mean()<-.15): return w.haar
    if n in('zopfV','ringb') and b=='head': return w.zopf
    return b
KEEP=dict(kopf=3.2,auge=2.5,braue=1,hand=1.7,haarkern=1.,collar=.5,lang=.9,zopfV=.8,zopfH=.7,klinge=2.2,ochse=2.6,dome=1.9,sohle=.7,stiefel=1.,band=1.2,aermel=.6,aermelW=.9,tunic=.5,unter=.6,horn=1.4,tasset=1.1,schaft=1.1,knochen=1.,kordel=.55,panzer=1.2,zwinge=1.4)
keep=lambda p:KEEP.get(p.name,.35 if p.name[-1]=='0' else 1.)
DENS=dict(kopf=2.6,auge=2.2,hand=1.3,haarkern=.7,collar=1.05,klinge=1.2,ochse=1.6,trimL0=.9,trimR0=.9,furA0=1.05,furC0=1.05,sohle=.6,dome=1.1,horn=1.1,unter=.7)
SMALL={'perle','ringb','knochen','kordel','spange'}; DETAIL=('rivet',)
LODS=(88,28,8.5); SHARES=dict(haarL=2.8,bart=1.7,braue=1.4,zopfV=.9,quaste=.9)
LEVELS=[(1,.075,2.6,5),(2,.055,3.1,4),(3,.0135,5.,3)]; FULL=[(0,.36,1.,8)]
WIDE=dict(haarL=.26,zopfV=.56,quaste=.56); ROWS=lambda n:dict(haarL={-1:14,0:6,1:6,2:5}[n])
HOSE=(212,430,80,48)
HAAR='/root/w/haar_chief'; HAUT=1.0; HAARTON=np.array([.80,.70,.62])
_fl=[]
def lage(P,Pall):
    """the long hair and its back braid are laid down onto the fur collar (rest pose, model metres): the gap behind the collar shrinks, the strands keep their order"""
    from scipy.ndimage import gaussian_filter as gf
    if not _fl:
        c=np.concatenate([p.v for p in Pall if p.name=='furC']); yb=np.arange(-.36,.361,.03); zb=np.arange(1.3,2.01,.03); G=np.full((len(yb),len(zb)),np.nan)
        for i,y in enumerate(yb):
            for k,z in enumerate(zb):
                q=c[(np.abs(c[:,1]-y)<.03)&(np.abs(c[:,2]-z)<.03)&(c[:,0]<-.05),0]
                if len(q)>20 and z<1.85: G[i,k]=np.quantile(q,.04)
            m=np.isfinite(G[i]); G[i]=np.interp(zb,np.r_[zb[m],1.96],np.r_[G[i][m],-.10]) if m.any() else -.10
        _fl.extend((yb,zb,gf(G,1.)))
    from scipy.interpolate import RegularGridInterpolator as I
    yb,zb,G=_fl; q=np.c_[np.clip(P[:,1],yb[0],yb[-1]),np.clip(P[:,2],zb[0],zb[-1])]; d=I((yb,zb),G)(q)-P[:,0]; r=np.interp(P[:,2],(1.44,1.56,1.64,1.72,1.80,1.88,1.95,2.0),LAGE); out=P.copy(); out[:,0]+=np.where(d>0,d*(1-r),0); return out
LAGE=(1,.72,.56,.42,.28,.22,.5,1)
def prep(S):
    out=[]
    for p in S:
        if p.name=='haarkern': continue
        if p.name=='kopf': p=p.copy(p.v); p.col=np.load(HAAR+'/haut_farbe.npy').astype(p.col.dtype)*HAUT
        if p.bone=='head' and p.name in('band','dome','perle','ringH','horn','ringb') and p.v[:,2].min()>1.88: p=p.copy(p.v+np.array([0,-.011,0]))
        if p.name=='hose': z=p.v[:,2]/K; y=1 if p.bone[-1]=='L' else -1; zs,zt=J['shin'][2],J['thigh'][2]; k=np.clip((z-zs+37)/50,0,1); c=np.where((z>zs)[:,None],J['thigh']*[1,y,1]+(J['shin']-J['thigh'])*[1,y,1]*((zt-z)/(zt-zs))[:,None],J['shin']*[1,y,1])*K; v=p.v.copy(); v[:,:2]=c[:,:2]+(v[:,:2]-c[:,:2])*(1-.22*k[:,None]); p=p.copy(v)
        out.append(p)
    return out
class Moves(Kampf):
    """two-handed axe: right hand low on the haft, left hand higher; blade edge forward and down"""
    stride=.34; crouch=.05; bounce=.024
    def axt(s,p,at,el,az,rolle=0.,left=.42,bend=(-.5,-1,-.4)):
        """haft from the right hand towards the blade: el up, az to his left; rolle turns the edge"""
        C=yaw(az)@pitch(-el)@roll(rolle); d=C@V(1,0,0); at=V(*at); s.grab(p,'R',at,C,bend)
        if left is not None: s.grab(p,'L',at+d*left,C,(-.3,1,-.6))
    def frei(s,p,at,C=None): s.grab(p,'L',at,pitch(-20)@yaw(-15) if C is None else C,(-.4,1,-.4))
    def waffe(s,p,k,t=0,w=0,v=0,f=0,**q):
        hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z:V(x,y,z)+hx*[1,1,.8]
        if k=='idle': s.axt(p,V(.27,-.44,.98),90,0,0,None); s.frei(p,B(.12,.40,.90+.004*w))
        elif k=='ready': s.axt(p,B(.14,-.22,.95+.006*w+(.03 if v else 0)),46+2*w,16,0,.40)
        elif k=='walk': s.axt(p,B(.16,-.42,1.02+.01*w),118,-8,0,None); s.frei(p,B(.08+.13*w,.40,.93))
        elif k=='run': s.axt(p,B(.12,-.26,1.00+.01*w),44,34,0,.36)
        elif k=='death':
            if f<.35: s.axt(p,B(.16,-.44-.05*f,1.02),80*(1-f),-30*f,0,None)
            else:
                p.turn('armR',roll(-60*f),pitch(-20)); q=float(np.clip((f-.35)/.4,0,1)); h=p.world('handR')[1]; C=yaw(-25*q)@pitch(-52*(1-q)-2)@roll(80*q); s.grab(p,'R',[h[0],h[1],h[2]*(1-q)+.09*q],C,(-.3,-1,-.3))
            p.turn('armL',roll(46*f+10)); p.turn('foreL',pitch(-26))
        elif k=='victory': s.axt(p,B(.10,-.46,1.60+.08*w),86,0,0,None,(-.2,-1,-.2)); s.frei(p,B(.2,.46,1.45+.05*w),pitch(-90))
    def hieb(s,p,t,side):
        a=float(keys(t,(0,0),(.32,-1),(.50,1),(.66,1.),(1,0))); f=max(a,0); z=max(-a,0); p.shift('hips',x=.14*f-.06*z,z=-.09-.06*f+.03*z); p.turn('hips',yaw(-20-(16 if side else 6)*z+(30 if side else 14)*f)); p.turn('spine',pitch(7+20*f-10*z)); p.turn('chest',yaw(-12-(22 if side else 4)*z+(36 if side else 14)*f),pitch(-6*z+8*f)); p.turn('head',yaw(24+(26 if side else 6)*z-(40 if side else 14)*f),pitch(-6-16*f+8*z)); hx=p.world('hips')[1]-s.rig.head['hips']; B=lambda x,y,z_:V(x,y,z_)+hx*[1,1,.8]
        if side: s.axt(p,B(.14-.08*z+.12*f,-.22-.10*z+.14*f,1.02+.16*z-.02*f),46+6*z-40*f,16-86*z+50*f,-60*f-30*z,.34)
        else: s.axt(p,B(.14-.12*z+.20*f,-.20+.06*z+.06*f,.95+.52*z+.06*f),46+76*z-62*f,16-8*f,0,.34)
        s.tuch(p,5+10*f-6*z,7*f,6*f,3); p.turn('skirtF',pitch(-10-12*f)); s.zoepfe(p,-8+26*f-10*z); s.legs(p,(.24+.12*f,.05,.06*float(keys(t,(0,0),(.38,1),(.48,0),(1,0)))),(-.22,-.06,0),0,8+18*f)
    def attack(s,p,t): s.hieb(p,t,False)
    def attack2(s,p,t): s.hieb(p,t,True)
    def attack3(s,p,t): s.hieb(p,t,False)
    def cast(s,p,t):
        k=float(keys(t,(0,0),(.35,1),(.62,1),(1,0))); p.shift('hips',z=-.03-.02*k); p.turn('chest',pitch(-11*k)); p.turn('head',pitch(-16*k)); s.axt(p,V(.24,-.42,1.0+.55*k),88,0,0,None); s.frei(p,V(.14+.10*k,.42+.08*k,.90+.50*k),pitch(-90*k)); s.tuch(p,4+10*k,6*k); s.legs(p,(.06,.05,0),(-.08,-.05,0))
    def block1(s,p,t):
        k=float(keys(t,(0,0),(.25,1),(.55,1),(1,0))); s.ready(p,0); hx=p.world('hips')[1]-s.rig.head['hips']; s.axt(p,V(.14+.12*k,-.22,.95+.10*k)+hx,46-6*k,16+44*k,0,.42)
