"""Stand 6: the sheets were painted on the old shape. The painting is laid on the old shape, then carried point by point to the new one (same grids, same number of points)."""
import numpy as np, maelis, mgemalt
from ek import hexc
def make(q, hands='game', weapon=True, painted=None, log=print):
    P = maelis.make(q, None, hands, weapon=weapon); P = [p for p in P if len(p.v)]
    if painted: mgemalt.project(P, painted, log=log)
    maelis.NEU = True; N = {}
    for only in (['shoulders'], ['staff']):
        for p in maelis.make(q, only, hands, head=False, weapon=weapon): N.setdefault(p.name, []).append(p)
    maelis.NEU = False
    for n, L in N.items():
        A = [p for p in P if p.name == n]; assert len(A) == len(L) and all(len(a.v) == len(b.v) for a, b in zip(A, L)), n
        for a, b in zip(A, L):
            a.v = b.v
            if n == 'staff':
                Y = a.col@np.array([.2126, .7152, .0722]); y0 = b.col@np.array([.2126, .7152, .0722]); g = np.clip(b.glow/.34, 0, 1) if np.ndim(b.glow) else np.zeros(len(b.v)); r = np.clip(.5*Y/np.median(Y)+.5*y0/np.median(y0), .35, 1.9)[:, None]
                a.col = hexc('#68625a')*r*(1-g[:, None])+np.array([1., .50, .17])*g[:, None]; a.glow = .85*g; a.rough = b.rough
            if n == 'light': a.col = np.clip(b.col*[1.05, 1.0, .9], 0, 1); a.glow = np.clip(b.glow*1.25, 0, 1)
    return P
