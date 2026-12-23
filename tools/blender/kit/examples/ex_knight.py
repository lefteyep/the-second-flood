import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part; from kit.quad import Quad; from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad; from kit.main import kit_main
from kit.hard import Wrap, plate
def make(draft=False):
    b=Body(1.80,'human',legsp=5.5,sh=.138,arm=1.34,leg=1.36,wa=1.08,ch=1.20,hd=1.12,hand=1.28,foot=1.16,nk=1.3); c=Character('ex_knight',b,draft=draft); H=b.H; r=c.rig
    steel=c.mat('steel'); gold=c.mat('gold'); mail=c.mat('mail'); lea=c.mat('leather'); team=c.mat('cloth',team=1); dark=c.mat('plain',col='#0B0B0D'); wood=c.mat('wood',plank=.07); silver=c.mat('steel',col='#C9CED6',rough=.36,metal=.75,dent=.3); coat=c.mat('hide'); hoof=c.mat('horn',col='#2A2320'); hair=c.mat('hair',col='#1B1512'); eye=c.mat('eye',iris='#2A1A10')
    f=b.sculpt(h=.007,head=False,hands=None); m=f.mesh(); m.set(mat=mail); b.limb_uv(m); c.add(Part('body',m,'skin',tris=700,dens=.6,keep='cull'))
    q=Quad('horse',1.66,rider=b).mount(c); q.part(c,dict(skin=coat,hoof=hoof,eye=eye,mouth=dark),tris=3800); c.add(q.tufts(hair))
    fal=emblem.falcon()
    # caparison
    W=q.W; w=Wrap(q.f,q.P(0,-.30,.80),q.P(0,.44,.80),th=(-118,118),front=Z,off=.02,first=False)
    def S(u,v):
        P=w(u,v); t=(u-.5)*236; low=sstep(75,118,np.abs(t)); d=np.stack([np.sign(t)*.10,0*t,-np.ones_like(t)],-1); return P+d*(low*(.20+.0*v))[...,None]*W+ (np.sign(t)*cl.folds(v,low,7,.012,3))[...,None]*A(1,0,0)*low[...,None]
    cp=c.add(plate(S,lambda V:q_w(q,r,V),'caparison',nu=12,nv=7,thick=.006,mat=team,double=True,out=lambda G:G-(q.P(0,0,.75)*[1,0,1]+G*[0,1,0]))); cp.trim(.02,.002,gold); [cp.emblem(fal,q.P(sx*.2,.24,.76),A(0,sx,0),Z,.22,h=.002,mat=silver,n=A(sx,0,0)) for sx in (1,-1)]
    c.add(ar.breastplate(b,steel,trim=gold)); c.add(ar.belt(b,lea,buckle_mat=gold)); c.add(cl.ring_skirt(b,'hips',.56,.44,off=(.012,.05),mat=team,nu=14,nv=3))
    for S_ in 'LR': c.add(ar.pauldron(b,S_,steel,size=1.1,trim=gold)); c.add(ar.glove(b,S_,lea,plate_mat=steel)); c.add(ar.boot(b,S_,lea,top=.1,tris=260,cuff=0)); c.add(ar.limb_plate(b,'knee.'+S_,'ankle.'+S_,'shin.'+S_,steel,v=(.1,.95),nu=8,nv=3,name='greave'+S_)); c.add(ar.limb_plate(b,'thigh.'+S_,'knee.'+S_,'thigh.'+S_,steel,v=(.3,.95),nu=8,nv=3,name='cuisse'+S_)); c.add(ar.cop(b,'knee',S_,steel,gold))
    c.add(am.helm_great(b,steel,gold,dark)); c.add(am.plume(b,team,rig=r,socket=gold)); c.add(am.spear(b,'R',steel,wood,lea,trim=gold,L=(.75,1.6),pennon=(team,.5))); c.add(ar.shield_kite(b,'L',team,steel,wood,lea,fal,silver,line=gold,h=.7))
    c.tuck('beast','caparison'); return c,b
def q_w(q,r,V):
    d={}; k=sstep(-.12,.20,(V[:,1]-q.at[1])/q.W); return {'m_chest':1-k,'m_spine':k*(1-sstep(.15,.35,(V[:,1]-q.at[1])/q.W)),'m_hips':k*sstep(.15,.35,(V[:,1]-q.at[1])/q.W)}
def clips(c): return quad.make(c,'lance',walk=7.)
if __name__=='__main__': kit_main(make,clips)
