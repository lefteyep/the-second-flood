"""python game_rauk.py [fast]: sculpt parts of Rauk -> solid game mesh + baked textures (egame), skeleton with 33 joints, trial movements. The locks are added by rglb.py"""
import sys,os,math,numpy as np,egame,kit,rauk
from ek import *; from sdr import K,SX,FL; from rauk import J,C_H,HDIR; from kit import V,yaw,pitch,roll,keys,Biped,Rig,Pose
NAMES=json_names=['root','hips','spine','chest','head','jaw','capeA','capeB','skirtF','skirtB','armL','foreL','handL','itemL','thighL','shinL','footL','armR','foreR','handR','itemR','thighR','shinR','footR','neck','toesL','toesR','clawL','clawR','tail1','tail2','earL','earR']
_h=nrm(A(.90,-.20,-.30)); GRIPR=(J['handR']+_h*58-A(0,0,20))*K                    # middle of the open right hand
_u=HDIR; _w=J['handL']; _up=nrm((_w-C_H)-_u*((_w-C_H)@_u)); _n=np.cross(_u,_up); _n=_n*np.sign(_n[1]+_n[0])
def rig():
    j={k:v*K for k,v in J.items()}; mir=lambda p,s:p*[1,s,1]; par=dict(root=None,hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',earL='head',earR='head',capeA='chest',capeB='capeA',skirtF='hips',skirtB='hips',tail1='hips',tail2='tail1'); pos=dict(root=(0,0,0)); 
    for n,s in(('L',1),('R',-1)):
        par.update({'arm'+n:'chest','fore'+n:'arm'+n,'hand'+n:'fore'+n,'item'+n:'hand'+n,'claw'+n:'hand'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'toes'+n:'foot'+n})
        for a in('thigh','shin','foot','toes'): pos[a+n]=mir(j[a],s)
    pos['itemL']=C_H*K; pos['itemR']=GRIPR; pos['clawL']=(C_H+_up*32+_n*20)*K; pos['clawR']=(J['handR']+_h*47)*K
    return Rig({b:(par[b],pos.get(b,j.get(b))) for b in NAMES})
R=rig(); H=R.head
def st(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
rp=lambda P:(FL-P[:,2]/K,SX-P[:,0]/K,P[:,1]/K)      # sheet row, side pixel, sideways
def neckw(P): r,p,y=rp(P); h=1-st(604,650,p); c=st(662,722,p); return {'head':h,'neck':np.clip(1-h-c,0,1),'chest':c}
def w_tor(P):
    r,p,y=rp(P); c=1-st(322,378,r); h=st(388,430,r); n=neckw(P); f=1-st(262,300,r); q=(n['neck']+n['head'])*f; return {'chest':c*(1-q),'spine':np.clip(1-c-h,0,1),'hips':h,'neck':n['neck']*f*c,'head':n['head']*f*c}
def seg(P,S,p=6,soft=.02):
    o={}
    for b,(a,c) in S.items(): d=c-a; t=np.clip((P-a)@d/max(d@d,1e-9),0,1); o[b]=1/(np.linalg.norm(P-a-t[:,None]*d,axis=1)+soft)**p
    s=sum(o.values()); return {k:v/s for k,v in o.items()}
def w_body(P):
    r,p,y=rp(P); o=w_tor(P); leg=st(442,505,r); o={k:v*(1-leg) for k,v in o.items()}; side=st(-12,12,y); o['tail1']=0*leg
    for n,s in(('L',side),('R',1-side)):
        g=seg(P,{'thigh'+n:(H['thigh'+n],H['shin'+n]),'shin'+n:(H['shin'+n],H['foot'+n]),'foot'+n:(H['foot'+n],H['toes'+n]+V(-.06,0,.03)),'toes'+n:(H['toes'+n]+V(.03,0,.03),H['toes'+n]+V(.2,0,0))})
        for k,v in g.items(): o[k]=o.get(k,0)+v*leg*s
    return o
def w_arm(n):
    a,e,w=H['arm'+n],H['fore'+n],H['hand'+n]
    def f(P):
        g=seg(P,{'arm'+n:(a,e),'fore'+n:(e,w+(w-e)*.2)},7); top=.65*st(-.05,.17,(P-a)@nrm(a-e)); c=(P[:,1]-a[1])*np.sign(a[1]); top=np.clip(top+.35*st(.0,-.14,-(-c)) if False else top,0,1); g={k:v*(1-top) for k,v in g.items()}; g['chest']=top; return g
    return f
def w_hand(n):
    def f(P):
        q=P/K
        if n=='L': d=q-C_H; a=np.degrees(np.arctan2(d@_n,d@_up))%360; c=st(48,72,a)*(1-st(262,276,a))
        else: c=st(40,54,(q-J['handR'])@_h)
        return {'hand'+n:1-c,'claw'+n:c}
    return f
def w_cape(P): r,p,y=rp(P); b=st(300,470,r); a=st(205,300,r)*(1-b); return {'chest':np.clip(1-a-b,0,1),'capeA':a,'capeB':b}
def w_scarf(P): r,p,y=rp(P); n=neckw(P); q=.45*(n['neck']+n['head'])*(1-st(300,350,r)); sh=.35*st(70,115,np.abs(y))*(1-q); return {'chest':1-q-sh,'neck':q,'armL':sh*(y>0),'armR':sh*(y<=0)}
def w_skirt(P):
    r,p,y=rp(P); a=st(420,490,r); f=st(20,-20,p-672) if False else 1-st(655,690,p); l=st(-30,30,y); sd=.55*st(20,75,np.abs(y)); return {'hips':1-a,'skirtF':a*(1-sd)*f,'skirtB':a*(1-sd)*(1-f),'thighL':a*sd*l,'thighR':a*sd*(1-l)}
def w_head(P):
    r,p,y=rp(P); import schnauze as sn; u_,y_,v_=sn.back(np.asarray(P)/K); j=sn.jaw(np.asarray(P)/K); n=neckw(P); e=(1-st(160,188,v_))*st(52,66,np.abs(y_)); o={k:v*(1-j)*(1-e) for k,v in n.items()}; o['jaw']=j; o['earL']=e*(y>0)*(1-j); o['earR']=e*(y<=0)*(1-j); return o
def w_tail(P): r,p,y=rp(P); h=1-st(452,485,r); b=st(525,605,r); return {'hips':h,'tail1':(1-h)*(1-b),'tail2':(1-h)*b}
def w_pad(n): return lambda P:{'arm'+n:np.full(len(P),.72),'chest':np.full(len(P),.28)}
SMALL_=('rivet','tusk','wrap','plate','buckle','guard2','strap')
def fn(p):
    b=p.bone; n=p.name
    if n=='body': return w_body
    if n=='arm': return w_arm(b[-1])
    if n=='hand': return w_hand(b[-1])
    if n in('fringe',): return w_cape if b=='capeB' else w_scarf
    if n=='cape': return w_cape
    if n=='scarf': return w_scarf
    if n in('rag','flap'): return w_skirt
    if n=='rim' and b.startswith('skirt'): return w_skirt
    if n=='head': return w_head
    if n=='tail': return w_tail
    if n=='mane': return w_head
    if n=='fur': return w_body if b=='chest' else w_tail if b=='tail1' else w_arm(b[-1])
    if b in('armL','armR'): return w_pad(b[-1])
    if b=='chest' and n in('strap','rivet','plate'): return w_tor
    return None
def one(f,c): d=f(np.asarray(c)[None]); return lambda P:{k:np.full(len(P),float(np.ravel(v)[0])) for k,v in d.items()}
def special(p):
    if p.name in LOCK: return lambda P:fn(p)(p.root)
    f=fn(p)
    if f is None: return p.bone
    if p.name in('rivet','plate') or (p.name in('tusk','wrap') and p.bone=='hips'): return one(f,p.v.mean(0))
    return f
def locks_w(p):      # a lock goes whole with the joints under its root
    W=np.zeros((len(p.v),len(NAMES)))
    for k,w in fn(p)(p.root).items(): W[:,NAMES.index(k)]+=w
    return W
class Moves(Biped):
    """trial poses only, for checking the joints; the real movements come from the movement thread"""
    stride=.30; crouch=.05; width=0.
    def base(s,p,t,a=1.): w=math.sin(2*math.pi*t); p.shift('hips',z=-.05-.012*w); p.turn('chest',pitch(1.5*w)); p.turn('neck',pitch(-1.5*w)); p.turn('head',yaw(4*math.cos(2*math.pi*t))); p.turn('tail1',yaw(8*w)); p.turn('tail2',yaw(10*math.sin(2*math.pi*t-1))); p.turn('capeA',pitch(2+2*w)); p.turn('jaw',pitch(-6-4*w)); s.legs(p)
    def idle(s,p,t): s.base(p,t)
    def ready(s,p,t): s.base(p,t); p.turn('chest',pitch(6)); p.turn('armR',pitch(-18))
    def walk(s,p,t):
        a=2*math.pi*t; p.shift('hips',z=-.07+.025*math.cos(2*a)); p.turn('hips',yaw(6*math.sin(a))); p.turn('chest',yaw(-9*math.sin(a)),pitch(3)); p.turn('armR',pitch(16*math.sin(a))); p.turn('armL',pitch(-6*math.sin(a))); p.turn('tail1',yaw(10*math.sin(a))); p.turn('capeA',pitch(8)); f=lambda q:(s.stride*math.sin(q),0,.16*max(0,math.cos(q))); s.legs(p,f(a),f(a+math.pi),18*max(0,-math.sin(a)),18*max(0,math.sin(a)))
    def attack(s,p,t,second=False):
        up=float(keys(t,(0,0),(.3,-128),(.47,-28),(.62,-10),(1,0))); p.shift('hips',z=float(keys(t,(0,-.05),(.3,-.02),(.5,-.2),(1,-.05)))); p.turn('chest',yaw(float(keys(t,(0,0),(.3,28),(.5,-26),(1,0)))),pitch(float(keys(t,(0,0),(.3,-14),(.5,20),(1,0))))); p.turn('neck',pitch(float(keys(t,(0,0),(.3,8),(.5,-16),(1,0))))); p.turn('armL',pitch(up)); p.turn('foreL',pitch(up*.25)); p.turn('armR',pitch(float(keys(t,(0,0),(.3,-30),(.5,35),(1,0))))); s.legs(p,(.1,0,0),(-.1,0,0))
    def cast(s,p,t): a=float(keys(t,(0,0),(.4,1),(.7,1),(1,0))); s.legs(p); p.turn('chest',pitch(-14*a)); p.turn('neck',pitch(-26*a)); p.turn('head',pitch(-28*a)); p.turn('armR',roll(-40*a),pitch(20*a)); p.turn('armL',roll(18*a)); p.turn('jaw',pitch(8*a))
    def death(s,p,t): a=float(keys(t,(0,0),(.7,1),(1,1))); p.turn('hips',roll(-82*a)); p.shift('hips',z=-.85*a); p.turn('neck',pitch(20*a)); p.turn('armR',roll(30*a))
    def spread(s):
        p=Pose(s.rig); [p.turn(b,r) for b,r in(('armL',roll(24)),('armR',roll(-24)),('thighL',roll(7)),('thighR',roll(-7)),('skirtF',pitch(-24)),('skirtB',pitch(24)),('capeA',pitch(42)),('tail1',pitch(-12)))]; p.shift('itemL',y=.9,z=.8); return p
LOCK=('fur','mane','fringe'); _P=None
def make(q):
    global _P
    if _P is None: _P=[p for p in rauk.load() if p.name!='fringe']; [setattr(p,'col',np.clip(p.col*1.15,0,1)) for p in _P if p.name in LOCK]
    return [p.copy() for p in _P]
KEEP=dict(body=1.05,arm=1.1,head=3.,cape=.45,scarf=.6,flap=1.,rag=1.,iron=1.5,stone=1.3,pad=1.2,hand=2.,claw=2.,tusk=1.8,tooth=2.,eye=2.5,tongue=2.,wrap=.9,strap=1.,tail=.6,clamp=1.3,band=1.2,haft=1.,rim=.9)
CLS=[('skin',.36,('body','arm','tail','hand','claw')),('head',.13,('head','eye','lid','tooth','tongue')),('cloth',.13,('cape','scarf')),('pad',.13,('pad','tusk','guard')),('hammer',.12,('iron','stone','haft','band','clamp','cuff','haftend')),('rest',1.,())]
FAR={'wrap','rim','guard2','plate','pommel','grip','tongue'}; FARTHEST=FAR|{'tooth','belt','clamp','knife','strap','cuff','haftend'}
def lighter(L,r,hairy,c_=0):
    '''each group of parts gets its own share, so that cloth with many edges cannot eat the body'''
    import bpy,bmesh; pt=np.empty(len(L.data.polygons),'i'); L.data.attributes['part'].data.foreach_get('value',pt); nm=np.array([p.name for p in _P]); gone=np.isin(nm,list(FARTHEST if r<.03 else FAR if r<.1 else ())); cls=np.array([next((i for i,c in enumerate(CLS) if n in c[2]),5) for n in nm]); N=np.empty(len(pt)*3,'f'); L.data.polygons.foreach_get('normal',N); N=N.reshape(-1,3); want=kit._tris(L)*r; have=np.bincount(cls[pt],minlength=6)/len(pt); far=np.clip((.30-r)/.25,0,1); sh=np.array([c[1] for c in CLS]); sh[5]=1-sh[:5].sum(); sh=have*(1-far)+sh*far; out=[]
    for i in range(6):
        ok=(cls[pt]==i)&~gone[pt]
        if r<.1 and i==2: ok&=~((nm[pt]=='cape')&(N[:,0]>.25))
        if not ok.any(): continue
        o=L.copy(); o.data=L.data.copy(); bpy.context.collection.objects.link(o); kit._drop(o.data,np.nonzero(~ok)[0])
        if r<.1:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.003 if r>.03 else .006); bm.to_mesh(o.data); bm.free(); o.data.validate()
        for _ in range(6):
            t=kit._tris(o)
            if t<=want*sh[i]*1.05: break
            m=o.modifiers.new('d','DECIMATE'); m.ratio=max(.05,want*sh[i]/t); m.use_collapse_triangulate=True; kit._active(o); bpy.ops.object.modifier_apply(modifier='d')
        print('  ',CLS[i][0],kit._tris(o),round(want*sh[i])); out.append(o)
    kit._active(out[0],*out); bpy.ops.object.join(); o=bpy.context.object; o.hide_render=True; kit.log('level',c_,kit._tris(o)); return o
egame.lighter=lighter
_occ=egame.occlusion
def occ(V,N):      # eyes shine, rivets and teeth must not turn into black holes
    o=_occ(V,N); lo={'eye':1.,'lid':.8,'rivet':.8,'tooth':.7,'tongue':.55,'claw':.6,'fur':.55,'mane':.55}; return [np.maximum(a,lo.get(p.name,0)) for a,p in zip(o,_P)]
egame.occlusion=occ
if __name__=='__main__':
    fast='fast' in sys.argv; T=300.; egame.DENSITY.update(dict(body=.85,arm=.85,tail=.7,head=2.4,cape=1.,scarf=1.15,flap=1.,rag=.9,iron=1.35,stone=1.25,pad=1.15,hand=1.4,claw=1.1,tusk=1.2,tooth=1.2,eye=3.,tongue=1.4,clamp=1.3,band=1.2))
    egame.export('Rauk',make,R,Moves(R),special,lambda p:KEEP.get(p.name,1.),tris=int(os.environ.get('TRIS','300000')),size=int(os.environ.get('SIZE','4096')),qh=1.,ql=1.,fast=fast,detail=lambda p:p.name in('rivet','fur','mane'),lods=tuple(n/T for n in(85,36,16,5.6)),out=os.environ.get('OUTD','/root/w/out'),gain=1.0)
