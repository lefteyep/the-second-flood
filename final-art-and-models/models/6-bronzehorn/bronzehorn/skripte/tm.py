import orc,maler,time,pickle,sys
from flat import *
P=orc.load(); t=time.time(); maler.paint(P); print('paint',round(time.time()-t))
for p in P: tt=p.team[:,None]; p.col=p.col*(1-tt+tt*np.array([.45,.07,.06])/.30); p.team=0*p.team
s,c=scene([p for p in P if not str(p.bone).startswith('item')]); L=[shot(s,c,d,(0,0,390),780,780,900/780) for d in((1,.5,.5),(-.6,.8,.9))]
im=Image.new('RGB',(1800,900)); [im.paste(a,(900*i,0),a) for i,a in enumerate(L)]; im.save(sys.argv[1])
