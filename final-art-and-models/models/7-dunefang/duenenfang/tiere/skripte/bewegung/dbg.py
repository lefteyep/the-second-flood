import sys, numpy as np, doll
from tmotion import *; from beast import C
for an in sys.argv[2:] or ['hyena']:
    b=Beast(an); v,f,J,W,c=doll.build(b); b.vol=(v[::3],J[::3],W[::3])
    fn,loop,meta,_=C[sys.argv[1]]; p,e=fn(b); M=b.solve(p,loop,0,sys.argv[1],True); z=b.low(M)
    for fr in (0,-20,-1):
        print(an,fr,{NAMES[i]:round(float(z[fr][J[::3,0]==i].min())*100) for i in range(35) if (J[::3,0]==i).any()})
