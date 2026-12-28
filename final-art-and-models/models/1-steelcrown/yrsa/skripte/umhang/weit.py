"""python weit.py : new cloak and braid into the finished movements; every other joint stays exactly as handed over (alt/yrsa.bin)"""
import numpy as np, json, os
D=os.path.dirname(os.path.abspath(__file__)); a=np.fromfile(D+'/alt/yrsa.bin','<f4').reshape(-1,32,3,4); b=np.fromfile(D+'/out/yrsa.bin','<f4').reshape(-1,32,3,4); assert a.shape==b.shape
J=json.load(open(D+'/alt/yrsa.json')); N=J['names']; ix=[N.index(k) for k in ('capeA','capeB','capeC','capeL','capeR','braid','braid2')]
a[:,ix]=b[:,ix]; os.makedirs(D+'/neu',exist_ok=True); a.tofile(D+'/neu/yrsa.bin'); json.dump(J,open(D+'/neu/yrsa.json','w'))
g=lambda c: slice(c['start'],c['start']+c['frames'])
for c in J['clips']:
    d=np.abs(np.diff(b[g(c)][:,ix],axis=0)).max((0,2,3)); e=np.abs(b[c['start']]-b[c['start']+c['frames']-1])[ix].max(); print(f"{c['name']:9s} largest step {d.max():.2f} at {N[ix[int(d.argmax())]]}", f"loop gap {e:.3f}" if c['loop'] else '')
