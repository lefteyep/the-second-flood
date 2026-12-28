"""Eckenschatten je Punkt: Tiefenbilder aus vielen Richtungen, gezaehlt wird, wie viel Himmel ein Punkt sieht"""
import numpy as np
def schatten(P, N=None, d=None, n=72, px=.055, dicht=None, stark=.75):
    Q = P if dicht is None else dicht
    if dicht is None and 'I' in (d or {}):          # grobes Netz: Dreiecke dicht mit Punkten belegen
        T = P[d['I'][0]]; fl = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; k = np.maximum(1, np.ceil(fl/(px*px*.35))).astype(int); i = np.repeat(np.arange(len(T)), k); r = np.random.default_rng(1); a, b = r.random(len(i)), r.random(len(i)); s = a+b > 1; a[s], b[s] = 1-a[s], 1-b[s]; Q = T[i, 0]+(T[i, 1]-T[i, 0])*a[:, None]+(T[i, 2]-T[i, 0])*b[:, None]
    g = np.arange(n)+.5; y = 1-g/n*1.12; ph = g*np.pi*(1+5**.5); R = np.stack([np.sqrt(np.maximum(0, 1-y*y))*np.cos(ph), y, np.sqrt(np.maximum(0, 1-y*y))*np.sin(ph)], 1); S = np.zeros(len(P)); W = np.zeros(len(P))
    for d_ in R:
        x = np.cross([.13, .2, .97], d_); x /= np.linalg.norm(x); z = np.cross(d_, x); a = Q@x; b = Q@z; t = Q@d_; a0, b0 = a.min()-.2, b.min()-.2; w = int((a.max()-a0)/px)+4; h = int((b.max()-b0)/px)+4; Z = np.full(w*h, -1e9); np.maximum.at(Z, ((a-a0)/px).astype(int)*h+((b-b0)/px).astype(int), t)
        pa, pb, pt = P@x, P@z, P@d_; j = np.clip(((pa-a0)/px).astype(int), 0, w-1)*h+np.clip(((pb-b0)/px).astype(int), 0, h-1); fr = 1-np.clip((Z[j]-pt-.09)/.12, 0, 1); c = .5+.5*max(d_[1], 0) if N is None else np.clip(N@d_+.15, 0, 1); S += fr*c; W += c
    a = S/np.maximum(W, 1e-6); boden = np.clip(P[:, 1]/.8, 0, 1)*.12+.88; return (1-stark+stark*np.clip(a*1.35, 0, 1)**.8)*boden*1.06
