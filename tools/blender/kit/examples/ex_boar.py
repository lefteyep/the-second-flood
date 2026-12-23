import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part; from kit.quad import Quad; from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad; from kit.main import kit_main
def make(draft=False):
    b=Body(1.80,'orc',legsp=7.,sh=.16,arm=1.7); c=Character('ex_boar',b,draft=draft); H=b.H; r=c.rig
    skin=c.mat('orcskin'); eye=c.mat('eye',iris='#E08A2A',white='#C9BC94',centers=[b.h(s*.116,-.330,.487) for s in (1,-1)],size=.56); tusk=c.mat('bone',col='#DDD0AE'); mouth=c.mat('plain',col='#2A1212'); c.alias={250:eye,251:tusk,252:mouth}
    iron=c.mat('iron'); lea=c.mat('leather',col='#4A3223'); team=c.mat('cloth',team=1); bone=c.mat('bone'); dark=c.mat('plain',col='#17100C'); wood=c.mat('wood',col='#5E3F28',plank=.095); coat=c.mat('hide',col='#4A382B',light='#8E7458',points=None,shag=1.); snout=c.mat('skin',col='#7A5548'); hoof=c.mat('horn',col='#2A2320'); hair=c.mat('hair',col='#3A2A20',light='#80664C',root='#45342A'); eyeb=c.mat('eye',iris='#C0301A',white='#201010')
    f=b.sculpt(h=.0055 if not draft else .009,hands='grip',skin=skin); m=f.mesh(); p=Part('body',m,'skin',tris=2300,dens=.95,keep='cull'); p.zones=[(lambda q:(q[:,2]>b.h(0,0,-.02)[2])&(np.abs(q[:,0])<.8*b.hs),1.8)]; hz=b.h(0,0,0)[2]; p.weight=lambda V:1+1.0*(V[:,2]>hz); c.add(p)
    q=Quad('boar',1.25,rider=b).mount(c); q.part(c,dict(skin=coat,hoof=hoof,eye=eyeb,mouth=snout,tusk=tusk),tris=3400); c.add(q.tufts(hair))
    c.add(am.helm_iron(b,iron,spikes=bone)); c.add(ar.pauldron(b,'R',iron,size=1.0,spikes=[(178,40,.10,.017,bone),(150,62,.075,.014,bone)])); c.add(ar.belt(b,lea,buckle_mat=iron)); c.add(cl.ring_skirt(b,'hips',.55,.43,off=(.012,.05),mat=team,nu=14,nv=3))
    for S in 'LR': c.add(ar.boot(b,S,lea,top=.14,tris=240)); c.add(cl.wraps(b,'elbow.'+S,'wrist.'+S,'fore.'+S,mat=lea,v0=.3))
    c.add(am.bones_row(b,bone)); c.add(am.necklace(b,lea,bone)); c.add(am.spear(b,'R',iron,wood,lea,L=(.7,1.2),barbs=.04,pennon=(team,.4))); c.add(ar.shield_round(b,'L',wood,iron,lea,emblem.tusks(),bone,r=.32)); return c,b
def clips(c): return quad.make(c,'lance',walk=5.5)
if __name__=='__main__': kit_main(make,clips,team='#A3262B')
