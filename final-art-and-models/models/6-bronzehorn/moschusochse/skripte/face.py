import look,skin as sk,gear as ge,numpy as np,sys
from base import *
look.clear(); M=look.mat('a')
def put(p): me=look.me_(p['n'],p['v'],p['f']); look.attr(me,'C',p['C']); look.attr(me,'M',p['M']); me.materials.append(M); look.ob(me)
V=sk.head(); v,f=V.mesh(); q=(v-sk.P0)/sk.HS; put(ge.part('h',v,f,(.10,.07,.055),.5)); [put(p) for p in ge.eyes()]; put(ge.brow()); v,f,k=sk.horn(); p=ge.part('horn',v,f,(.5,.4,.25),.4); put(p); put(ge.mirror(p)); look.light()
for n,y,p in (('s',90,0),('f',0,0),('q',40,10),('h',15,35)): look.shot(f'/root/w/out/b_{n}.png',y,p,(1.15,0,1.05),height=1.3,res=(860,800),spp=12,sun=(-.6,.85))
