import numpy as np,game_oger as g
for p in g.make(1):
    w=g.special(p)
    if isinstance(w,str): assert w in g.R.names,(p.name,w); continue
    q=w(p.v); s=sum(q.values()); mn=min(v.min() for v in q.values()); bad=[k for k in q if k not in g.R.names]; print(p.name,p.bone,len(p.v),'sum',s.min().round(3),s.max().round(3),'min',mn.round(3),bad,{k:round(float(v.mean()),2) for k,v in q.items() if v.mean()>.01})
