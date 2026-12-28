"""python3 game_wolf.py [fast]: sculpted blade wolf -> game mesh, textures, skeleton, trial movements"""
import sys,os; os.environ['FIG']='wolf'
import math,egame,kit,hyaene,wolf,aufrecht; from fell import *; from hyaene import J,X0,ZB; from locken import *; from kit import V,yaw,pitch,roll,keys,Biped,Pose
R,MASS=aufrecht.rig('klingenwolf'); G=aufrecht.Gewichte(R); H=R.head; st=aufrecht.st
row=lambda P:ZB-P[:,2]/K; px=lambda P:X0-P[:,0]/K
def w_kopf(P):
    Q=wolf.hin(P/K); q=wolf.SR.SX-Q[:,0]; z=wolf.SR.FL-Q[:,2]; j=st(-3,4,z-lerp(259,243,np.clip((q-522)/55,0,1.6)))*(1-st(575,625,q)); h=1-st(690,770,px(P)); e=(1-st(166,184,z))*st(13,19,np.abs(Q[:,1])); L=P[:,1]>0; r=1-e; return G.top3({'jaw':j*r,'head':(1-j)*h*r,'neck':(1-j)*(1-h)*r,'earL':e*L,'earR':e*~L})
def w_fell(P):      # body, with head and neck towards the front
    o=G.koerper(P); r,p=row(P),px(P); h=(1-st(690,770,p))*(1-st(215,245,r)); k={b:w*(1-h) for b,w in o.items()}; k['head']=h; return G.top3(k)
def w_mane(P): r,p=row(P),px(P); h=1-st(680,745,p); c=st(745,800,p); return {'head':h,'neck':(1-h)*(1-c),'chest':(1-h)*c}
def w_schal(P): r,p=row(P),px(P); y=np.abs(P[:,1])/K; a=.45*st(70,105,y); n=.45*(1-st(185,235,r)); L=P[:,1]>0; return {'neck':n*(1-a),'chest':(1-n)*(1-a),'armL':a*L,'armR':a*~L}
def w_umhang(P): r=row(P); a=st(200,262,r); b=st(262,335,r); y=np.abs(P[:,1])/K; s=.4*st(60,95,y)*(1-st(260,320,r)); L=P[:,1]>0; return {'chest':(1-a)*(1-s),'capeA':(a-b)*(1-s),'capeB':b*(1-s),'armL':s*L,'armR':s*~L}
def w_schurz(b,front):
    def f(P): r=row(P); a=st(398,455,r); s=np.clip(.5+P[:,1]/.16,0,1); t=.55*a*st(.02,.13,np.abs(P[:,1])); return {'hips':1-a,b:a-t,'thighL':t*s,'thighR':t*(1-s)}
    return f
def w_bahn(b,k=.22):
    def f(P): r=row(P); a=st(400,450,r); s=np.clip(.5+P[:,1]/.2,0,1); return {'hips':1-a,b:a*(1-k),'thighL':a*k*s,'thighR':a*k*(1-s)}
    return f
def w_schwanz(P): r=row(P); a=st(470,520,r); return {'tail1':1-a,'tail2':a}
def w_binde(n):
    f=G.bein(n); return f
def w_pfote(n): return G.nur('foot'+n,'toes'+n)
def special(p):
    n=p.name; b=p.bone if isinstance(p.bone,str) else 'chest'; s=b[-1]
    if n in('koerper','pelz','mfell'): return w_fell
    if n in('kopf','fell','krause','mkopf'): return w_kopf
    if n in('mane','maehne','kamm'): return w_mane
    if n=='schal': return w_schal
    if n=='umhang': return w_umhang
    if n=='weste': return G.nur('hips','spine','chest')
    if n in('koecher','reif','niete0') or (b=='chest' and n in('schaft','ring','schnur','stosszahn')): return 'chest'
    if b=='chest': return G.nur('spine','chest')
    if n=='rock': return w_schurz(b,b=='skirtF')
    if n in('bahnV','bahnH'): return w_bahn(b)
    if n=='bahnS': return w_bahn('skirtF',.6)
    if n in('schwanz','quaste','mschwanz'): return w_schwanz
    if n=='ohr': return 'earL' if p.v[:,1].mean()>0 else 'earR'
    if n in('bindeL','bindeR'): return w_binde(n[-1])
    if n in('platte','niete','schnur','stosszahn') and b=='armR': return 'armR'
    if n=='binde': return G.arm(s)
    if n=='fuss': return w_pfote(s)
    if n=='hand' and s=='L': return lambda P:(lambda c:{'handL':1-c,'clawL':c})(st(-.01,.05,(P-H['clawL'])@nrm(H['clawL']-H['handL'])+.02))
    if n=='hand': return 'handR'
    return b
KEEP=dict(koerper=.9,kopf=3.,ohr=1.6,zahn=1.,auge=1.5,lid=1.5,zunge=1.3,mane=1e3,kamm=1e3,mfell=1e3,mkopf=1e3,mschwanz=1e3,kralle=2.,fuss=2.2,hand=2.6,schal=1.6,umhang=1.3,weste=.9,schulter=1.1,stosszahn=1.6,rippe=1.6,guertel=1.5,knoten=1.8,schurz=.75,bahnV=1.2,bahnH=1.2,bahnS=1.,bindeL=1.,bindeR=1.,binde=1.2,schaft=1.,griff=1.2,eisen=1.6,glied=2.4,kugel=2.2,oese=1.,rock=.9,koecher=1.4,platte=1.5,klinge=2.4,reif=1.5,ring=1.3,riemen=1.3,scheibe=1.6,niete0=1.5)
keep=lambda p:KEEP.get(p.name,1.)
FELL=['koerper','kopf','schwanz','kamm','mfell','mkopf','mschwanz']; LOCK=FELL[3:]
DET=('pelz','fell','krause','maehne','quaste','schnur','niete')
class Moves(Biped):
    """trial poses; the real movements come from the animation thread"""
    stride=.30; crouch=.04; width=.0
    def legs(s,p,fl=None,fr=None,tl=0,tr=0):
        for n,off,tilt in(('L',fl,tl),('R',fr,tr)): p.reach('thigh'+n,'shin'+n,'foot'+n,s.rig.head['foot'+n]+(V(0,0,0) if off is None else V(*off)),V(1,.3 if n=='L' else -.3,0),pitch(tilt)); p.turn('toes'+n,pitch(-tilt))
    def frame(s,clip,t): p=Pose(s.rig); getattr(s,clip)(p,t); return p
    def stance(s,p,w): p.turn('armL',roll(6),pitch(4*w)); p.turn('jaw',pitch(3*w)); p.turn('tail1',roll(8*w)); p.turn('tail2',roll(10*w))
    def strike(s,p,t,second): p.turn('armR',pitch(keys(t,(0,0),(.28,-45),(.45,55),(.6,60),(1,0)))); p.turn('foreR',pitch(keys(t,(0,0),(.28,-20),(.45,25),(1,0))))
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(16)),('armR',roll(-16)),('thighL',roll(5)),('thighR',roll(-5)),('skirtF',pitch(-22)),('skirtB',pitch(22)),('capeA',pitch(16)),('tail1',pitch(24)))]; p.shift('itemR',y=-.9,z=.5); p.shift('tail1',x=-.25); return p
def MISCH(col,rg,n): col=np.repeat(col,n//len(col),0) if np.ndim(col)==2 else col; c=lerp1(col*.85,hexc('#2c2520'),np.clip(rg.normal(.38,.28,n),0,1)); g=(rg.random(n)<.13)[:,None]; return np.where(g,lerp(c,hexc('#7d7268'),.6),c)      # duller, some grey hairs
def ohren(lo): v=[p.v for p in lo if p.name=='kopf'][0]; Q=wolf.hin(v/K); return v[(wolf.SR.FL-Q[:,2]<170)&(np.abs(Q[:,1])>17)][::3]
def auge(q): Q=wolf.hin(q); return ((wolf.SR.SX-Q[:,0]-556)/25)**2+((wolf.SR.FL-Q[:,2]-207)/16)**2
_P=None; SHAFT_DIR=nrm(np.array(MASS['waffe']['richtung']))
def teile():
    global _P
    if _P: return _P
    P=wolf.load(); lo=[]; hi=[]; hair=[]; axes=[]
    by={}
    for p in P: by.setdefault(p.name,[]).append(p)
    fur=[p for n in('pelz','fell','krause') for p in by[n]]; mid=np.concatenate([p.v.reshape(-1,18,3)[:,9:12].mean(1) for p in fur]); T=cKDTree(mid)
    def dick(p,mm):        # light mesh rises to the middle of the coat
        q=p.copy(); n=q.normals(); d,_=T.query(q.v[::9]); w=np.clip((.026-d)/.012,0,1); t=cKDTree(q.v[::9]); _,j=t.query(q.v,6); w=w[j].mean(1); q_=q.v/K; e_=auge(q_); w=w*(np.clip(e_-1,0,1) if p.name=='kopf' else 1); q.v=q.v+n*(mm*w)[:,None]; return q
    AU=[(p.v.max(0)+p.v.min(0))/2 for p in P if p.name=='auge']
    def offen(p):          # narrow open eyes: the skin steps back inside the ball in an almond, elsewhere it stays outside it
        q=p.copy()
        for c in AU:
            sy=np.sign(c[1]); o_=nrm(A(.80,.60*sy,.05)); si=nrm(np.cross(A(0,0,1),o_))*sy; ob=np.cross(o_,si); ob=ob*np.sign(ob[2]); d=q.v-c; r=np.linalg.norm(d,axis=1); near=np.where((r<.050)&(d@o_>-.004))[0]; dd=d[near]; u=(dd@si)/.0215; h=dd@ob; h=h-.0045*u-.001; hi_=.0078*(1-np.clip(np.abs(u),0,1)**2.2); lo_=-.0085*(1-np.clip(np.abs(u),0,1)**2.); innen=(np.abs(u)<1)&(h<hi_)&(h>lo_); rr=r[near]
            rand=np.where(innen,0,np.minimum(np.abs(h-np.clip(h,lo_,hi_))+np.maximum(np.abs(u)-1,0)*.0215,1)); ziel=np.where(innen,np.minimum(rr,.0205),np.where(rand<.010,lerp(.0262,rr,np.clip(rand/.010,0,1)**2),rr)); q.v[near]=c+dd/rr[:,None]*ziel[:,None]
            if getattr(q,'col',None) is not None and np.ndim(q.col)==2: w=np.clip(1-rand/.005,0,1)[:,None]; q.col=q.col.copy(); q.col[near]=q.col[near]*(1-w)+hexc('#17100c')*w
        return q
    for p in P:
        if p.name in DET: hair.append(p)
        elif p.name=='koerper': q=dick(p,.012); hi.append(q); lo.append(q)
        elif p.name=='kopf': q=offen(dick(p,.007)); hi.append(q); lo.append(q)
        elif p.name=='schwanz': q=p.copy(); a=q.normals(); q.v=q.v+a*.030; hi.append(q); lo.append(q)
        else: hi.append(p); lo.append(p)
    def add(R_,N,D,L,W,c,bone,name,seed,**k): axes.append((R_*K,nrm(D),nrm(N))); hi.append(locken(R_,N,D,L,W,c,bone,name,seed,True,**k)); lo.append(locken(R_,N,D,L,W,c,bone,name,seed,False,**k))
    o,up,L,_,col=by['maehne'][0].tuft; rg=np.random.default_rng(2); n=len(o); m=6; o,up,L=[np.repeat(x,m,0) for x in(o,up,L)]; n=len(o); o=o+rg.normal(0,1,(n,3))*[5.,4.5,2.]; up=nrm(up+rg.normal(0,.13,(n,3))-A(.12,0,0)); L=L*rg.uniform(.72,1.12,n)
    add(o-up*4,np.cross(up,np.tile(A(0,1,0),(n,1)))*-1,up,L,rg.uniform(1.7,2.9,n),MISCH(col,rg,n),'neck','kamm',5,flat=.5,bend=.16,droop=.22)
    pz=by['pelz'][0]; z=lambda P_:ZB-P_[:,2]
    ay=lambda P_:np.abs(P_[:,1]); sel=lambda P_:((z(P_)<235)&(ay(P_)<115))|((ay(P_)>95)&(z(P_)<350))|((z(P_)>470)&(z(P_)<612)&(P_[:,0]<X0-745+0))|(z(P_)>575)
    R_,N,D,L,c=aus_haaren(pz,sel,900,0,1.25,3); add(R_,N,D+N*.03*L[:,None],L,rg.uniform(2.8,4.4,len(R_)),c,'chest','mfell',7)
    f=max(by['fell'],key=lambda p:len(p.v)); R_,N,D,L,c=aus_haaren(f,lambda P_:P_[:,0]<X0-686,850,0,1.9,4); D=nrm(nrm(D)+A(-.10,0,-.30)); ok=D[:,2]<.25; R_,N,D,L,c=[x[ok] for x in(R_,N,D,L,c)]; L=np.minimum(L,1.2*np.median(L)); add(R_,N,D+N*.06,L,rg.uniform(2.4,4.0,len(R_)),np.clip(c*1.35,0,1),'head','mkopf',8)
    for q in by['quaste']: R_,N,D,L,c=aus_haaren(q,lambda P_:P_[:,0]<1e9,420,0,1.30,5,rows=33) if len(q.v)%33==0 else aus_haaren(q,lambda P_:P_[:,0]<1e9,420,0,1.30,5); add(R_,N,D+N*.14*L[:,None],L,rg.uniform(3.4,5.4,len(R_)),c*1.1,'tail1','mschwanz',9)
    for a,b in zip(hi,lo): b.name=a.name; b.bone=a.bone
    # what the fur painter needs (fellfarbe.py): roots, directions, colours of all hairs, and which part each light point belongs to
    a=[];d=[];c=[]
    for p in hair:
        if p.name in('schnur','niete','maehne'): continue
        m=33 if p.name=='quaste' and len(p.v)%33==0 else 18; v=p.v.reshape(-1,m,3); a.append(v[:,:3].mean(1)); d.append(nrm(v[:,-3:].mean(1)-a[-1])); c.append(p.col.reshape(-1,m,3)[:,m//3:2*m//3].mean(1))
    LO=[p for p in lo if p.name in FELL]; hold=lambda k:np.concatenate([np.repeat(x[k],30,0) for x in axes])
    np.savez('/root/dune/cache/fell_wolf.npz',a=np.concatenate(a),d=np.concatenate(d),c=np.concatenate(c),v=np.concatenate([p.v for p in lo]),n=np.concatenate([np.full(len(p.v),FELL.index(p.name)+1 if p.name in FELL else 0) for p in lo]),lv=np.concatenate([p.v for p in lo if p.name in LOCK]),ld=hold(1),ln=hold(2),ohr=ohren(lo))
    for p in hair:
        if p.name in('schnur','niete'): hi.append(p); lo.append(p)
    _P=(lo,hi); return _P
def make(q):
    global _P
    lo,hi=teile()
    if q==QL: return lo
    _P=None
    for p in hi:
        for k in('v','col','rough','metal','team','glow'): setattr(p,k,getattr(p,k).astype(np.float32))
        p.f=p.f.astype(np.int32)
    return hi
QL=.123
if __name__=='__main__':
    fast='fast' in sys.argv; kit.TEAM='#cd7a16'; egame.HAIRY=('mane','kamm','mfell','mkopf','mschwanz'); egame.SMALL={'zahn','schnur','oese','lid','kralle'}
    egame.DENSITY.update(dict(kopf=2.4,ohr=1.4,zahn=1.2,auge=2.5,lid=1.5,zunge=1.2,kamm=.7,mfell=.55,mkopf=.7,mschwanz=.6,hand=1.6,fuss=1.4,kralle=1.1,kugel=1.4,glied=1.1,koerper=1.,schal=1.1,stosszahn=1.4,rippe=1.5,rock=.85,platte=1.4,klinge=1.8,scheibe=1.5))
    egame.export('BladeWolf',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','380000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=QL,fast=False,rounds_max=5,detail=lambda p:p.name in DET,lods=(),out=os.environ.get('OUTD','/root/dune/out'),gain=1.0)
