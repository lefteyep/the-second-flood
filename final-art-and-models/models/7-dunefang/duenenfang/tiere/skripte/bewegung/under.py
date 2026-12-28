import sys,json,numpy as np,doll
from tmotion import *
G=np.array([[0,1,0],[0,0,1],[1,0,0.]])
for an in ('hyena','wolf','bear'):
    b=Beast(an); v,f,J,W,c=doll.build(b); b.vol=(v[::3],J[::3],W[::3]); j=json.load(open(f'out/{an}.json')); a=np.fromfile(f'out/{an}.bin','<f4').reshape(-1,35,3,4); o=[]
    for c in j['clips']:
        m=a[c['start']:c['start']+c['frames']]; M=np.concatenate([G.T@m[...,:3]@G,(m[...,3]@G)[...,None]],-1); z=b.low(M); lo=z.min(1); o.append((c['name'],round(lo.min()*100),NAMES[J[::3,0][z[lo.argmin()].argmin()]],round(lo.max()*100)))
    print(an,o)
