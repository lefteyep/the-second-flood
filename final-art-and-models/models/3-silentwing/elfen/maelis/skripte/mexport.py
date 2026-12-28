"""python mexport.py out : game mesh of Maelis with baked textures, 49 joints. Env: TRIS SIZE QH QL"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import egame, kit, maelis, rigm, yunfold; kit.unfold = yunfold.unfold
from kit import Rig, Pose, Biped, roll, pitch
from ek import sst
E = os.environ.get; OUT = sys.argv[1]; K = maelis.K
_H = rigm.full(); ORD = rigm.ORDER+[k for k in _H if k not in rigm.ORDER]
def newrig(): return Rig({k: (None if _H[k][0] == -1 else _H[k][0], _H[k][1]) for k in ORD})
R0 = newrig(); IX = {n: i for i, n in enumerate(R0.names)}; HD = {n: np.array(R0.head[n]) for n in R0.names}; assert R0.names == ORD
def along(V, a, b): d = HD[b]-HD[a]; l = np.linalg.norm(d); return (V-HD[a])@(d/l)/K, l/K
def table(p, V):
    f, d, y = V[:, 0]/K, V[:, 1]/K, 768-V[:, 2]/K; wf = getattr(p, 'wf', None); b = p.bone; nm = p.name; one = np.ones(len(V)); L = d > 0; n = 'L' if (getattr(p, 'sg', 0) or np.median(d)) > 0 else 'R'
    if wf == 'neck': u = sst(176, 156, y); c = sst(178, 196, y); return {'head': u, 'neck': 1-u-c, 'chest': c}
    if wf == 'collar': u = .45*sst(176, 156, y); return {'neck': u, 'chest': 1-u}
    if wf == 'torso' or nm == 'cuirass': a = sst(235, 292, y); h = sst(296, 330, y); return {'chest': 1-a, 'spine': a*(1-h), 'hips': a*h}
    if nm in ('belt', 'buckle') or b == 'hips' and nm == '': return {'hips': .75*one, 'spine': .25*one}
    if wf == 'petal': a = p.arm*sst(34, 80, np.abs(d)); return {'chest': 1-a, 'arm'+n: a}
    if wf == 'arm': t, _ = along(V, 'arm'+n, 'fore'+n); q, _ = along(V, 'fore'+n, 'hand'+n); e = sst(-15, 13, q); c = .5*sst(12, -10, t); return {'chest': c*(1-e), 'arm'+n: (1-c)*(1-e), 'fore'+n: e}
    if nm == 'hand': q, l = along(V, 'fore'+n, 'hand'+n); h = sst(l-8, l+6, q); return {'fore'+n: 1-h, 'hand'+n: h}
    if wf == 'coat':
        a = np.abs(np.arctan2(d/50, f/40)); PHI = np.radians([30, 90, 150]); s = np.interp(a, PHI, [0, 1, 2]); fest = 1-sst(318, 350, y); u = sst(410, 560, y); W = {'hips': fest}
        for i, k in enumerate('FSB'):
            w = np.clip(1-np.abs(s-i), 0, 1)*(1-fest); mid = .5*sst(26, 0, np.abs(d))*(k == 'B')
            for m, g in (('L', L), ('R', ~L)): q = w*np.where(g, 1-mid, mid); W['r'+k+m] = q*(1-u); W['u'+k+m] = q*u
        return W
    if wf == 'wide':
        t, l = along(V, 'arm'+n, 'hand'+n); q, lf = along(V, 'fore'+n, 'hand'+n); e = sst(-18, 20, q); up = HD['arm'+n]+np.clip(t/l, 0, 1)[:, None]*(HD['hand'+n]-HD['arm'+n]); h = sst(18, 120, (up[:, 2]-V[:, 2])/K)*sst(.25, .7, t/l); c = .5*sst(14, -8, t); return {'chest': c*(1-e)*(1-h), 'arm'+n: (1-c)*(1-e)*(1-h), 'fore'+n: e*(1-h), 'sleeve'+n: h}
    if wf == 'stole': a = sst(235, 300, y); g = sst(318, 372, y); return {'chest': 1-a, 'hips': a*(1-g), 'skirtF': a*g}
    if wf == 'strip': a = sst(320, 372, y); return {'hips': 1-a, 'skirtF': a}
    if wf == 'cape':
        a = sst(178, 225, y); B = sst(240, 520, y); s = sst(25, 92, np.abs(d))*sst(185, 260, y); W = {'chest': 1-a, 'capeA': a*(1-s)*(1-B), 'capeB': a*(1-s)*B}
        for m, g in (('L', L), ('R', ~L)): W['capeS'+m] = a*s*(1-B)*g; W['capeT'+m] = a*s*B*g
        return W
    if wf == 'hair': a = sst(135, 185, y); B = sst(225, 340, y); return {'head': 1-a, 'hair1': a*(1-B), 'hair2': a*B}
    if wf in ('braid', 'tail'): a = sst(125, 150, y); B = sst(200, 245, y); C = sst(272, 292, y); return {'head': 1-a, 'braidA'+n: a*(1-B), 'braidB'+n: a*B*(1-C), 'braidC'+n: a*B*C}
    if wf == 'leg': a = sst(345, 420, y); k = sst(545, 595, y); t = sst(716, 738, y); return {'hips': 1-a, 'thigh'+n: a*(1-k), 'shin'+n: a*k*(1-t), 'foot'+n: a*k*t}
    assert isinstance(b, str), (nm, b, wf); return {b: one}
def special(p):
    def f(V):
        W = np.zeros((len(V), len(ORD)))
        for k, w in table(p, V).items(): W[:, IX[k]] += w
        np.put_along_axis(W, np.argsort(-W, 1)[:, 3:], 0, 1); W /= W.sum(1, keepdims=True); return {b: W[:, i] for i, b in enumerate(ORD) if W[:, i].any()}
    return f
class Rest(Biped):
    stride = .30
    def frame(s, clip, t): return Pose(s.rig)
    def spread(s):
        p = Pose(s.rig)
        for n, k in (('L', 1), ('R', -1)): p.turn('arm'+n, roll(14*k)); p.turn('sleeve'+n, roll(0)); p.turn('capeS'+n, pitch(14)); p.turn('braidA'+n, pitch(-22)); p.turn('thigh'+n, roll(5*k))
        p.turn('capeA', pitch(20)); p.turn('hair1', pitch(26)); p.turn('skirtF', pitch(-8)); return p
KEEP = dict(hand=1.8, head=1.4, crown=2.2, lining=.15, mail=.35, under=.1, sole=.5, cape=.45, coat=.7, overskirt=.8, cuirass=1., petal=1.2, sleeve=.5, scales=.75, hairloose=.55, braid=1., greave=.6, wide=.7, stole=.6, cuff=1.2, staff=.9, light=.5, shoe=1.1, buckle=1.8, ring=1.2, collar=1., yoke=1.)
STAB = E('STAB')
def make(q):
    import nachform; P = nachform.make(q, painted=E('GEMALT') if q > .25 else None)
    return P
if __name__ == '__main__':
    r = newrig(); mv = Rest(r); egame.DENSITY.update(head=1.6, hand=1.4, crown=1.4, cape=.8, lining=.25, mail=.6, under=.3, sole=.5, scales=1.1, hairloose=.55, petal=1.15, staff=1.2, cuirass=1.2, greave=.7)
    P = make(.12); yunfold.CLOTH[:] = [i for i, p in enumerate(P) if p.name in ('cape', 'coat', 'overskirt', 'lining', 'wide', 'stole')]
    egame.export('Maelis', make, r, mv, special, keep=lambda p: KEEP.get(p.name, 1.), tris=int(E('TRIS', '330000')), size=int(E('SIZE', '4096')), qh=float(E('QH', '.34')), ql=float(E('QL', '.2')), lods=(.5, .28, .15, .085, .045, .015), out=OUT, detail=lambda p: False, gain=1.)
