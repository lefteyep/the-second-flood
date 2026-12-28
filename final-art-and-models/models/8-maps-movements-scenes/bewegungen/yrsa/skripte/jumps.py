import json,numpy as np
from ymotion import *
B=json.load(open(D+'/out/yrsa.json'));d=np.fromfile(D+'/out/yrsa.bin','<f4').reshape(-1,32,3,4)
for c in B['clips']:
    x=d[c['start']:c['start']+c['frames'],...,:3];r=np.degrees(Ro.from_matrix((np.swapaxes(x[:-1],2,3)@x[1:]).reshape(-1,3,3)).magnitude()).reshape(len(x)-1,32)
    o=[(NAMES[j],int(r[:,j].argmax()),int(r[:,j].max())) for j in np.argsort(-r.max(0))[:5] if r[:,j].max()>38]
    if o: print(c['name'],o)
