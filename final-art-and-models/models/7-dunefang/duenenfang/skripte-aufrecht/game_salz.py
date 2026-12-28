"""python3 game_salz.py: sculpted skull hyena -> game mesh, textures, skeleton, trial movements (same way as game_hy.py)"""
import sys,os; os.environ['FIG']='salz'
import math,egame,kit,salz,aufrecht; from fell import *; from salz import J; from locken import *; from kit import V,yaw,pitch,roll,keys,Biped,Pose
R,MASS=aufrecht.rig('salzhyaene'); G=aufrecht.Gewichte(R); H=R.head; st=aufrecht.st
row=lambda P:ZB-P[:,2]/K; px=lambda P:X0-P[:,0]/K
def w_schaedel(P): r,p=row(P),px(P); j=st(-2,2,r-np.interp(p,[500,520,533,541,552],[297,291,284,268,256])); return {'jaw':j,'head':1-j}
def w_kopf(P): r,p=row(P),px(P); h=1-st(585,640,p); return {'head':h,'neck':1-h}
def w_fell(P): o=G.koerper(P); r,p=row(P),px(P); h=(1-st(585,630,p))*(1-st(290,325,r)); k={b:w*(1-h) for b,w in o.items()}; k['head']=h; return G.top3(k)
def w_salz(P): r,p=row(P),px(P); h=1-st(580,625,p); c=st(640,690,p); return {'head':h,'neck':(1-h)*(1-c),'chest':(1-h)*c}
def w_schal(P): r,p=row(P),px(P); y=np.abs(P[:,1])/K; a=.45*st(66,100,y); n=.4*(1-st(262,320,r)); L=P[:,1]>0; return {'neck':n*(1-a),'chest':(1-n)*(1-a),'armL':a*L,'armR':a*~L}
def w_umhang(P): r=row(P); a=st(310,390,r); b=st(430,560,r); y=np.abs(P[:,1])/K; s=.35*st(60,95,y)*(1-st(360,440,r)); L=P[:,1]>0; return {'chest':(1-a)*(1-s),'capeA':(a-b)*(1-s),'capeB':b*(1-s),'armL':s*L,'armR':s*~L}
def w_brust(P): r=row(P); a=st(400,520,r); return {'chest':1-a,'skirtF':a*.8,'hips':a*.2}
def w_rock(b):
    def f(P): r=row(P); a=st(455,520,r); s=np.clip(.5+P[:,1]/.22,0,1); t=.55*a*st(.03,.18,np.abs(P[:,1])); return {'hips':1-a,b:a-t,'thighL':t*s,'thighR':t*(1-s)}
    return f
def w_schwanz(P): r=row(P); a=st(545,600,r); return {'tail1':1-a,'tail2':a}
def special(p):
    n=p.name; b=p.bone if isinstance(p.bone,str) else 'chest'; s=b[-1]
    if n in('koerper','pelz','mfell'): return w_fell
    if n in('kopf','fell','krause','mkopf'): return w_kopf
    if n=='schaedel': return w_schaedel
    if n=='salz': return w_salz
    if n=='schal': return w_schal
    if n=='umhang': return w_umhang
    if n=='brustbahn': return w_brust
    if n=='rock': return w_rock(b)
    if n in('schwanz','quaste','mschwanz'): return w_schwanz
    if n=='ohr': return 'earL' if p.v[:,1].mean()>0 else 'earR'
    if n=='binde': return G.arm(s)
    if n=='fuss': return G.nur('foot'+s,'toes'+s)
    if n=='hand' and s=='L': return lambda P:(lambda c:{'handL':1-c,'clawL':c})(st(-.01,.05,(P-H['clawL'])@nrm(H['clawL']-H['handL'])+.02))
    if n=='hand': return 'handR'
    return b
GRENZE=([.80,.95,1.02,1.1],[.437,.437,.418,.400])       # between thigh and hanging left forearm, which touch in the rest pose
def trenn(T,Jx,W):     # triangles that bridge hand and thigh go
    i=list(R.names).index; w=lambda *n:(np.isin(Jx,[i(x) for x in n])*W).sum(-1); h=w('handL','foreL','clawL','itemL'); t=w('thighL','hips','skirtF','skirtB'); weg=(h.max(1)>.35)&(t.max(1)>.35); print('bridges',int(weg.sum())); return ~weg
def nachgewicht(P,Jx,W):
    """finished mesh (centimetres): fur of hip and thigh must not follow the hand that hangs beside it; the skirt follows a raised thigh"""
    P=P/100*[1,-1,1]; N=list(R.names); z=np.load('/root/dune/cache/fell_salz.npz'); n=z['n'][cKDTree(z['v']).query(P)[1]]; B=np.zeros((len(P),len(N))); np.add.at(B,(np.repeat(np.arange(len(P)),W.shape[1]),Jx.astype(int).ravel()),W.ravel()); i=N.index
    for s in 'LR':
        a,b=i('hand'+s),i('fore'+s); k=((P[:,1] if s=='L' else -P[:,1])<np.interp(P[:,2],*GRENZE))*(P[:,2]<1.2)*(n>0); m=(B[:,a]+B[:,b])*k; B[:,a]*=1-k; B[:,b]*=1-k; h=1-st(.94,1.12,P[:,2]); B[:,i('thigh'+s)]+=m*h; B[:,i('hips')]+=m*(1-h); print('off the hand',s,int((m>.02).sum()))
        for q in('skirtF','skirtB'): t=B[:,i('thigh'+s)]*(n==0)*(B[:,i(q)]>0); w=np.minimum(t*.6,B[:,i(q)]); B[:,i('thigh'+s)]+=w; B[:,i(q)]-=w
    o=np.argsort(-B,1)[:,:W.shape[1]]; w=np.take_along_axis(B,o,1); return o.astype(Jx.dtype),(w/w.sum(1,keepdims=True)).astype(W.dtype)
KEEP=dict(koerper=.8,kopf=1.6,ohr=11.,zahn=1.6,auge=1.5,zunge=1.3,schaedel=4.,kralle=2.,fuss=2.,hand=2.4,schal=1.5,umhang=1.1,brustbahn=1.1,rock=.8,guertel=1.4,knoten=1.8,stosszahn=1.6,rahmen=1.2,stein=1.2,perle=.8,platte=1.6,binde=1.1,schaft=1.,eisen=1.5,glied=2.4,kugel=2.2,oese=1.)
keep=lambda p:KEEP.get(p.name,1.)
FELL=['koerper','kopf','schwanz','kamm','mfell','mkopf','mschwanz']; LOCK=FELL[3:]
DET=('pelz','fell','krause','maehne','quaste','schnur','niete')
class Moves(Biped):
    """trial poses; the real movements come from the animation thread"""
    stride=.36; crouch=.04; width=.0
    def legs(s,p,fl=None,fr=None,tl=0,tr=0):
        for n,off,tilt in(('L',fl,tl),('R',fr,tr)): p.reach('thigh'+n,'shin'+n,'foot'+n,s.rig.head['foot'+n]+(V(0,0,0) if off is None else V(*off)),V(1,.3 if n=='L' else -.3,0),pitch(tilt)); p.turn('toes'+n,pitch(-tilt))
    def haengen(s,p):       # chain and ball hang straight down
        C,_=p.world('itemR'); d=kit.between(SHAFT_DIR,V(0,0,-1)); p.R['chain1']=C.T@d
    def frame(s,clip,t): p=Pose(s.rig); getattr(s,clip)(p,t); s.haengen(p); return p
    def stance(s,p,w): p.turn('armL',roll(6),pitch(4*w)); p.turn('jaw',pitch(3*w)); p.turn('tail1',roll(8*w)); p.turn('tail2',roll(10*w))
    def strike(s,p,t,second): p.turn('armR',pitch(keys(t,(0,0),(.28,-45),(.45,55),(.6,60),(1,0)))); p.turn('foreR',pitch(keys(t,(0,0),(.28,-20),(.45,25),(1,0))))
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(16)),('armR',roll(-16)),('thighL',roll(5)),('thighR',roll(-5)),('skirtF',pitch(-22)),('skirtB',pitch(22)),('capeA',pitch(16)),('tail1',pitch(24)))]; p.shift('itemR',y=-.9,z=.5); p.shift('tail1',x=-.25); return p
_P=None; SHAFT_DIR=nrm(np.array(MASS['waffe']['richtung']))
def teile():
    global _P
    if _P: return _P
    P=salz.load(); lo=[]; hi=[]; hair=[]; axes=[]; piv=H['chain1']; ch=[p for p in P if p.bone in('chain1','chain2','ball')]; B=kit.between(V(0,0,-1),SHAFT_DIR)
    for p in ch: p.v=(p.v-piv)@B.T+piv
    by={}
    for p in P: by.setdefault(p.name,[]).append(p)
    fur=[p for n in('pelz','fell','krause') for p in by[n]]; mid=np.concatenate([p.v.reshape(-1,18,3)[:,9:12].mean(1) for p in fur]); T=cKDTree(mid)
    def dick(p,mm):
        q=p.copy(); n=q.normals(); d,_=T.query(q.v[::9]); w=np.clip((.030-d)/.014,0,1); t=cKDTree(q.v[::9]); _,j=t.query(q.v,6); w=w[j].mean(1); q.v=q.v+n*(mm*w)[:,None]; return q
    for p in P:
        if p.name in DET: hair.append(p)
        elif p.name=='koerper': q=dick(p,.017); hi.append(q); lo.append(q)
        elif p.name=='kopf': q=dick(p,.012); hi.append(q); lo.append(q)
        elif p.name=='schwanz': q=p.copy(); q.v=q.v+q.normals()*.026; hi.append(q); lo.append(q)
        elif p.name=='salz': hi.append(p); lo.append(salz.salt(True)[0])
        else: hi.append(p); lo.append(p)
    def add(R_,N,D,L,W,c,bone,name,seed,**k): axes.append((R_*K,nrm(D),nrm(N))); hi.append(locken(R_,N,D,L,W,c,bone,name,seed,True,**k)); lo.append(locken(R_,N,D,L,W,c,bone,name,seed,False,**k))
    rg=np.random.default_rng(2); z=lambda P_:ZB-P_[:,2]
    R_,N,D,L,c=aus_haaren(by['pelz'][0],lambda P_:z(P_)>250,900,0,1.25,3); add(R_,N,D+N*.03*L[:,None],L,rg.uniform(2.6,4.2,len(R_)),c,'chest','mfell',7)
    for q in(by['fell'][0],by['krause'][0]): R_,N,D,L,c=aus_haaren(q,lambda P_:P_[:,0]<1e9,170,0,1.3,4); add(R_,N,D+N*.06*L[:,None],L,rg.uniform(2.2,3.6,len(R_)),c,'head','mkopf',8)
    for q in by['quaste']: R_,N,D,L,c=aus_haaren(q,lambda P_:P_[:,0]<1e9,430,0,1.30,5); add(R_,N,D+N*.16*L[:,None],L,rg.uniform(3.6,6.0,len(R_)),c*1.1,'tail1','mschwanz',9)
    for a,b in zip(hi,lo): b.name=a.name; b.bone=a.bone
    a=[];d=[];c=[]
    for p in hair:
        if p.name in('schnur','niete'): continue
        v=p.v.reshape(-1,18,3); a.append(v[:,:3].mean(1)); d.append(nrm(v[:,-3:].mean(1)-a[-1])); c.append(p.col.reshape(-1,18,3)[:,6:12].mean(1))
    hold=lambda k:np.concatenate([np.repeat(x[k],30,0) for x in axes])
    np.savez('/root/dune/cache/fell_salz.npz',a=np.concatenate(a),d=np.concatenate(d),c=np.concatenate(c),v=np.concatenate([p.v for p in lo]),n=np.concatenate([np.full(len(p.v),FELL.index(p.name)+1 if p.name in FELL else 0) for p in lo]),lv=np.concatenate([p.v for p in lo if p.name in LOCK]),ld=hold(1),ln=hold(2),ohr=np.concatenate([p.v for p in lo if p.name=='ohr'])[::3])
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
    kit.TEAM='#cd7a16'; egame.HAIRY=('mfell','mkopf','mschwanz','salz'); egame.SMALL={'zahn','schnur','oese','kralle','perle'}
    egame.DENSITY.update(dict(schaedel=2.6,ohr=1.3,zahn=1.2,auge=2.5,zunge=1.2,mfell=.55,mkopf=.7,mschwanz=.6,salz=.8,hand=1.5,fuss=1.3,kralle=1.1,kugel=1.4,glied=1.1,koerper=1.,schal=1.1,stosszahn=1.4,rahmen=1.6,stein=1.6,platte=1.4,rock=.8))
    egame.export('SkullHyena',make,R,Moves(R),special,keep,tris=int(os.environ.get('TRIS','400000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=QL,rounds_max=5,fast=False,detail=lambda p:p.name in DET,lods=(),out=os.environ.get('OUTD','/root/dune/out'),gain=1.0)
