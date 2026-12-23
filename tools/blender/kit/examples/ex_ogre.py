import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part; from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves; from kit.main import kit_main
def make(draft=False):
    b=Body(2.9,'ogre',twin=True); c=Character('ex_ogre',b,draft=draft); H=b.H; r=c.rig
    skin=c.mat('orcskin',col='#7C7F4C',sz=1.5); eye=c.mat('eye',iris='#E0B02A',white='#C9BC94',centers=[b.head_point(i,s*.116,-.330,.487) for i in (0,1) for s in (1,-1)],size=.56); tusk=c.mat('bone',col='#DDD0AE'); mouth=c.mat('plain',col='#2A1212'); c.alias={250:eye,251:tusk,252:mouth}
    iron=c.mat('iron',sz=1.5); lea=c.mat('leather',col='#4A3223',sz=1.5); team=c.mat('cloth',team=1); bone=c.mat('bone'); wood=c.mat('wood',col='#5E3F28',sz=1.5); fur=c.mat('fur')
    f=b.sculpt(h=.0085 if not draft else .014,hands='grip',feet='bare',skin=skin); m=f.mesh(); p=Part('body',m,'skin',tris=5200,dens=1.,keep='cull'); hz=b.head_point(0,0,0,-.02)[2]; p.zones=[(lambda q:(q[:,2]>hz)&(np.abs(q[:,0])<.35),1.5)]; p.weight=lambda V:1+1.4*((V[:,2]>hz)&(np.abs(V[:,0])<.35)); c.add(p)
    c.add(b.to_head(0,am.helm_iron(b,iron,cheeks=False,nose=False,spikes=bone)))
    c.add(ar.belt(b,lea,buckle_mat=iron,w=.05)); tab=lambda V:r.chain_weights(V,'tabF',root_len=.08); r.chain('tabF','hips',[(0,-.30,.55*H),(0,-.32,.42*H),(0,-.34,.28*H)],stiff=.3)
    ds=[unit(A(np.sin(t),-np.cos(t),0)) for t in np.linspace(-.9,.9,9)]; tp=[b.f.rays(np.array([[0,0,.55*H]]),d[None],0,.8,first=False)[0]*d+A(0,0,.555*H)+d*.03 for d in ds]; c.add(cl.panel(tp,-Z,tab,L=.26*H,name='tabF',n_folds=3,depth=.03,mat=team,out=ds))
    c.add(ar.pauldron(b,'R',iron,size=1.05,lames=2,spikes=[(178,40,.10,.02,bone)]))
    for S in 'LR': c.add(cl.wraps(b,'elbow.'+S,'wrist.'+S,'fore.'+S,mat=lea,v0=.35))
    c.add(am.club(b,'R',wood,iron,size=1.1)); return c,b
def clips(c): return moves.make(c,'twohand',walk=3.4,heavy=.8)
if __name__=='__main__': kit_main(make,clips,team='#A3262B')
