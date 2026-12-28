import json,sys,numpy as np,game_rauk as g
f=sys.argv[1]; o=json.load(open(f)); print({k:type(v).__name__ for k,v in o.items()})
K=g.K; c0=(g.C_H+g.HDIR*g.rauk.HLEN)*K; r=lambda v:[round(float(x),4) for x in v]
for k,v in o.items():
    if k not in('reihenfolge','eltern'): print(k,str(v)[:160])
key=[k for k,v in o.items() if isinstance(v,dict) and k!='eltern'][0]; old=o[key]; new={b:r(g.R.head[b]) for b in g.NAMES}
for b in g.NAMES:
    d=np.linalg.norm(np.subtract(new[b],old[b]))*100
    if d>1: print(b,round(d,1),'cm')
o[key]=new
print('Hammer',r(g.C_H*K),r(g.HDIR),r(c0)); json.dump(o,open('/tmp/gelenke.json','w'),indent=1,ensure_ascii=False)
