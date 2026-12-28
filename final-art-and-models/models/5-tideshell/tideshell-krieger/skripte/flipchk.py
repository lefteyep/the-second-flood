import pickle,numpy as np,red,sys
for n in sys.argv[1:]:
  Q=pickle.load(open(n,'rb')); print(n,list(vars(Q[0]))[:14]); c={}
  for p in Q:
    t=red.tris(np.asarray(p.f)); w=p.v-p.v.mean(0); vol=(w[t[:,0]]*np.cross(w[t[:,1]],w[t[:,2]])).sum()
    if vol<0: c.setdefault(p.name,[]).append((len(p.v),(p.v.mean(0)).round(2).tolist()))
  print({k:(len(v),v[:4]) for k,v in c.items()})
  del Q
