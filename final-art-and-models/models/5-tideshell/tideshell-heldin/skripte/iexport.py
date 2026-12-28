"""python iexport.py OUT : game mesh of the harpoon heroine with head and hair in ONE mesh, four levels, one texture set, 32 joints. Env: TRIS SIZE QH QL HQ"""
import sys, os; sys.path.append('/mnt/project-files/footmen/modelle/methode'); import numpy as np, iva, ek, kopf, irig, kit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import iegame as egame
from kit import Pose, Biped, roll, pitch
E = os.environ.get; OUT = sys.argv[1]; QL = float(E('QL', '.24')); kit.TEAM = '#135d56'
class Rest(Biped):
    stride = .34
    def frame(s, clip, t): return Pose(s.rig)
    def spread(s):
        p = Pose(s.rig)
        for n, k in (('L', 1), ('R', -1)): p.turn('arm'+n, roll(16*k)); p.turn('pad'+n, roll(10*k)); p.turn('thigh'+n, roll(3*k))
        p.shift('itemR', y=-.5); return p
def make(q):
    low = q <= QL+.001; P = iva.make(q, hands='game'); kopf.GAME = True; kopf.FINE = not low; ek.Q = max(q, .3) if low else float(E('HQ', '.45')); P += kopf.parts()
    for p in P: p.v = np.nan_to_num(p.v); p.col = np.clip(np.nan_to_num(p.col), 0, 1.5)
    return P
def special(p):
    class S: pass
    s = S(); s.bone, s.name, s.wf, s.row, s.side = p.bone, p.name, getattr(p, 'wf', None), getattr(p, 'row', 0), getattr(p, 'side', 0); s.dm = p.v[:, 1].mean()/iva.K
    def f(V):
        s.v = V; W = irig.weights(s); return {b: W[:, i] for i, b in enumerate(irig.R0.names) if W[:, i].any()}
    return f
KEEP = {'padfloor': .25, 'skin': 5., 'hand': 3., 'eye': 5., 'lash': 6., 'hair': 2.3, 'crown': 1.6, 'crowngold': 2.6, 'jewel': 3., 'earring': 2.5, 'plate': .55, 'pauldron': .75, 'lining': .06, 'under': .02, 'sash': .8, 'trousers': .25, 'bodice': .35, 'rivets': 2.2, 'buckle': 2.2, 'tassel': 1.4, 'rope': 1.6, 'strap': .8, 'sole': .5, 'ring': 1.5, 'point': 1.6, 'shaft': .8, 'trim': 1.8, 'collar': 1.3}
if __name__ == '__main__':
    egame.DENSITY.update({'padfloor': .3, 'skin': 2.3, 'eye': 3., 'hand': 1.5, 'hair': 1.15, 'crown': 1.5, 'crowngold': 1.4, 'jewel': 2., 'earring': 1.3, 'lash': .6, 'plate': .72, 'pauldron': .95, 'lining': .12, 'under': .1, 'trousers': .35, 'sash': .9, 'bodice': .6, 'bust': 1.2, 'collar': 1.2, 'boot': .9, 'sole': .35, 'rope': .9, 'shaft': .6})
    egame.export('Iva', make, irig.rig(), Rest(irig.rig()), special, lambda p: KEEP.get(p.name, 1.), tris=int(E('TRIS', '330000')), size=int(E('SIZE', '4096')), qh=float(E('QH', '.45')), ql=QL, detail=lambda p: False, lods=tuple(float(x) for x in E('LODS', '.31,.104,.031').split(',')), out=OUT, gain=1.)
