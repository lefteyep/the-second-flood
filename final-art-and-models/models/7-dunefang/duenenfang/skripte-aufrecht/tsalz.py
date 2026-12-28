import sys; import game_salz as g, numpy as np, collections, egame
lo,hi=g.teile(); print(len(lo),len(hi)); c=collections.Counter(); t=collections.Counter()
for a,b in zip(lo,hi):
    q=a.copy(a.v[::max(1,len(a.v)//2000)]) if False else a; W=egame.weights(q,g.R,g.special); s=W.sum(1); c[a.name]+=len(a.f); m=np.abs(s-1).max(); n=(W>.001).sum(1).max()
    if m>1e-3 or n>4 or not np.isfinite(W).all(): print(a.name,'sum',m,'n',n)
print(c)
