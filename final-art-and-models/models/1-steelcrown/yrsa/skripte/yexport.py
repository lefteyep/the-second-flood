"""python yexport.py out [paint folder] : game mesh of Yrsa's body (without head), four levels, textures, 32 joints. Env: TRIS SIZE QH QL"""
import sys, os; sys.path.append('/mnt/project-files/footmen/modelle/methode'); import numpy as np, egame, kit, yrsa, yrig, ygemalt, yunfold; kit.unfold = yunfold.unfold
from kit import Pose, Biped, roll, pitch
sys.path.insert(0, '.'); E = os.environ.get; OUT = sys.argv[1]; MAL = sys.argv[2] if len(sys.argv) > 2 else None; QL = float(E('QL', '.3')); kit.TEAM = '#2c55b0'
def taille(P):
    """finer waist (Paulo, 24.12.): the finished, painted parts are drawn in towards the body's middle line, strongest at the belt; arms, hanging shoulder feathers and cloak stay"""
    for p in P:
        if p.name in ('cloak', 'cloakroll', 'clasp'): continue
        x, y, z = p.v.T; k = np.interp(z, [1.00, 1.06, 1.12, 1.165, 1.205, 1.25, 1.31, 1.37, 1.43], [0, .16, .55, .93, 1., .84, .50, .18, 0]); k = np.convolve(k, [1.], 'same'); a = np.abs(y); w = 1-np.clip((a-.150)/.055, 0, 1)**2*(3-2*np.clip((a-.150)/.055, 0, 1)); c = yrsa.px(yrsa.XS0, 0., 300.)[0]
        q = p.v.copy(); q[:, 1] = y*(1-.145*k*w); q[:, 0] = c+(x-c)*(1-.085*k*w); p.v = q
class Rest(Biped):
    stride = .36
    def frame(s, clip, t): return Pose(s.rig)
    def spread(s):
        p = Pose(s.rig)
        for n, k in (('L', 1), ('R', -1)): p.turn('arm'+n, roll(24*k)); p.turn('pad'+n, roll(24*k)); p.turn('thigh'+n, roll(5*k))
        p.turn('capeA', pitch(32)); p.shift('capeA', x=-.05); p.shift('itemR', y=-.5); p.turn('skirtF', pitch(-10)); p.turn('skirtB', pitch(10)); return p
def make(q):
    P = yrsa.make(q, hands='game', cloak_on=True)
    if q > QL+.001:
        keep = [(p, p.col.copy()) for p in P if p.name == 'clasp']       # the painted clasps had rays; ours are plain
        if MAL: ygemalt.project(P, MAL, '-gerichtet')
        for p, c in keep: p.col = c
        yunfold.CLOTH[:] = [i for i, p in enumerate(P) if p.name in ('cloak', 'cloakroll')]
        import grade_y; grade_y.grade(P, bool(MAL)); ygemalt.team(P)
    taille(P)
    return P
def special(p):
    class S: pass
    s = S(); s.bone, s.name, s.wf = p.bone, p.name, getattr(p, 'wf', None)
    def f(V):
        s.v = V; W = yrig.weights(s); return {b: W[:, i] for i, b in enumerate(yrig.R0.names) if W[:, i].any()}
    return f
KEEP = {'hand': 2.6, 'glove': 1.2, 'feather': 1.25, 'skirt': 1., 'lining': .06, 'under': .1, 'cloak': .42, 'cuirass': .8, 'rivets': 2.5, 'buckle': 2., 'boot': 1.1, 'trousers': .4, 'sole': .5, 'blade': .9, 'grip': 1.4, 'guard': 1.4, 'pommel': 1.4, 'sleeve': .6, 'panel': 1.}
if __name__ == '__main__':
    egame.DENSITY.update({'feather': 1.1, 'lining': .15, 'under': .3, 'cloak': .85, 'panel': 1.05, 'boot': .85, 'sole': .4, 'trousers': .6, 'sleeve': .6, 'glove': 1., 'hand': 1.2, 'cuirass': 1.1, 'gorget': 1.2, 'blade': 1.1})
    egame.export('Yrsa', make, yrig.rig(), Rest(yrig.rig()), special, lambda p: KEEP.get(p.name, 1.), tris=int(E('TRIS', '330000')), size=int(E('SIZE', '4096')), qh=float(E('QH', '.45')), ql=QL, detail=lambda p: False, lods=(.364, .121, .036), out=OUT, gain=1.)
