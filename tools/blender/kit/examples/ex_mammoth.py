import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part; from kit.quad import Quad; from kit import armor as ar, arms as am, cloth as cl, emblem, hard, quad; from kit.main import kit_main
def make(draft=False):
    c=Character('ex_mammoth',None,draft=draft,height=3.0,tex=2048); coat=c.mat('hide',col='#5E4330',light='#A07C56',points=None,shag=1.,sz=1.6); hoof=c.mat('horn',col='#6A5D4E'); hair=c.mat('hair',col='#6A4A30',light='#B08A5C',root='#54392A',sz=1.8); eye=c.mat('eye',iris='#6A3A1A',white='#201010'); dark=c.mat('plain',col='#1A0F0C'); tusk=c.mat('bone',col='#E0D4B4',sz=2.)
    q=Quad('mammoth',2.6).mount(c); q.part(c,dict(skin=coat,hoof=hoof,eye=eye,mouth=dark,tusk=tusk),tris=6000); c.add(q.tufts(hair)); return c,None
def clips(c): return quad.make(c,None,walk=2.6)
if __name__=='__main__': kit_main(make,clips,team='#A3262B')
