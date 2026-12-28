"""mkfig.py : Skelett- und Koerperdaten von Haldor und Bram fuer die Bewegungen (fig_*.json, mesh_*.json) aus rigs_tide.py und der vollen Figur"""
import json, sys, numpy as np
sys.path.insert(0, '/root/w/s'); import rigs_tide as r
nrm = lambda v: np.asarray(v, float)/np.linalg.norm(v)
def senk(v, d): v = np.asarray(v, float); return nrm(v-d*(v@d))
def fig(name, extra):
    H = getattr(r, name)(); N = r.namen(H); h = {k: H[k][1] for k in N}; nb = len(N)
    for s in 'LR': f = h['foot'+s]; h['toes'+s] = np.array([f[0]+.165, f[1]*1.12, 0]); h['claw'+s] = h['hand'+s]
    h['belly'] = h['spine']; names = N+['toesL', 'toesR', 'clawL', 'clawR', 'belly']
    d = dict(nb=nb, heel=.10, toe=45, look=8, width=.34, **extra(h)); d['names'] = names; d['heads'] = [[round(float(x), 4) for x in h[k]] for k in names]
    f = lambda o: [round(float(x), 5) for x in o] if isinstance(o, np.ndarray) else {k: f(v) for k, v in o.items()} if isinstance(o, dict) else o
    json.dump({k: f(v) if k != 'heads' else v for k, v in d.items()}, open(f'fig_{name}.json', 'w'))
    Z = np.load(f'/root/w/s/aus/{name.capitalize()}_voll.npz'); P, W = Z['P'], Z['W']; g = np.random.default_rng(3); dom = W.argmax(1); i = g.choice(len(P), 9000, replace=False)
    for j in ('itemL', 'itemR'):      # Enden der Waffen immer dabei
        q = np.flatnonzero(dom == N.index(j))
        if len(q): i = np.r_[i, g.choice(q, 700), [q[(P[q]@v).argmax()] for v in np.random.default_rng(1).normal(size=(60, 3))]]
    J = np.argsort(-W[i], 1)[:, :4]; w = np.take_along_axis(W[i], J, 1); w /= w.sum(1, keepdims=True); V = np.c_[P[i][:, [1, 2, 0]], J, w]
    if not (dom == N.index('itemL')).any(): p = h['itemL']; V = np.r_[V, [[p[1], p[2], p[0]+x, N.index('itemL'), 0, 0, 0, 1, 0, 0, 0] for x in (-.01, .01)]]      # leere Hand: zwei Hilfspunkte
    json.dump(dict(v=V.round(4).tolist()), open(f'mesh_{name}.json', 'w')); print(name, nb, len(i))
def bram(h):
    A = lambda t: np.array([(98+18*t)*.0029, (-52-114*t)*.0029, (856-486+448*t)*.0029]); d = nrm(A(1)-A(0)); U = senk([0, 1, 0], d)
    return dict(blade=d, edge=senk(h['handR']-h['foreR'], d), axe=U, face=senk(h['handL']-h['foreL'], d), up=d, regrip=1, edges=0, scale=1.07, tips=dict(uF=[.20, 0, .52], uB=[-.24, 0, .50], rSL=[.03, .36, .78], rSR=[.03, -.36, .78], capeC=[-.30, 0, .66], beard=[.255, 0, 1.72]))
def haldor(h):
    d = nrm([.273, .148, .950]); k = nrm([.388, .016, -.921])
    return dict(blade=d, edge=senk(h['handR']-h['foreR'], d), axe=senk([1, 0, 0], d), face=k, up=senk([1, 0, .2], k), rockmore=.05, regrip=0, twin=1, edges=0, edgesL=1, scale=1.07, tips=dict(uFL=[.22, .26, .42], uFR=[.22, -.26, .42], uSL=[-.04, .40, .42], uSR=[-.04, -.40, .42], uB=[-.33, 0, .40], capeB=[-.30, 0, 1.24], hair2=[-.28, 0, 1.45], beard2=[.20, -.06, 1.42]))
if __name__ == '__main__': fig('bram', bram); fig('haldor', haldor)
