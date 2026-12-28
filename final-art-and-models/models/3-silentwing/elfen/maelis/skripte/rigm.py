"""Maelis' joints: b0..b36 as in krieger/skripte/hof.py, then her own. Heads in build pose, metres, +X forward, +Y her left, Z up."""
import json, os, numpy as np
K = .002735; P = lambda f, d, y: np.array([f*K, d*K, (768-y)*K])
def rig():
    H = {}; S = lambda b, p, q: H.__setitem__(b, (p, np.asarray(q, float)))
    S('root', -1, (0, 0, 0)); S('hips', 'root', P(0, 0, 335)); S('spine', 'hips', P(0, 0, 297)); S('chest', 'spine', P(0, 0, 252)); S('head', 'neck', P(-9, 0, 146)); S('jaw', 'head', P(6, 0, 124)); S('capeA', 'chest', P(-44, 0, 188)); S('capeB', 'capeA', P(-88, 0, 420)); S('skirtF', 'hips', P(40, 0, 318)); S('skirtB', 'hips', P(-34, 0, 318))
    for n, y in (('L', 1), ('R', -1)):
        S('arm'+n, 'chest', P(-3, 48*y, 202)); S('fore'+n, 'arm'+n, P(-9, 103*y, 300)); S('hand'+n, 'fore'+n, P(-2, 150*y, 382)); S('item'+n, 'hand'+n, P(6, 157*y, 415)); S('thigh'+n, 'hips', P(2, 31*y, 345)); S('shin'+n, 'thigh'+n, P(4, 26*y, 571)); S('foot'+n, 'shin'+n, P(-8, 54*y, 733))
    S('neck', 'chest', P(-4, 0, 180))
    return H
def full():
    import maelis as M
    H = rig(); H['itemR'] = ('handR', M.gripframe()[0]); S = lambda b, p, q: H.__setitem__(b, (p, np.asarray(q, float)))
    PHI = np.radians([30, 90, 150])
    for n, s in (('L', 1), ('R', -1)):
        for k, a in zip('FSB', PHI): S('r'+k+n, 'hips', M.skirt(s*a, 322.)); S('u'+k+n, 'r'+k+n, M.skirt(s*a, 505.))
    for n, s in (('L', 1), ('R', -1)): S('capeS'+n, 'chest', P(-30, 50*s, 205)); S('capeT'+n, 'capeS'+n, P(-42, 105*s, 430))
    S('hair1', 'head', P(-46, 0, 150)); S('hair2', 'hair1', P(-70, 0, 270))
    for n, s in (('L', 1), ('R', -1)): S('braidA'+n, 'head', P(0, 34*s, 135)); S('braidB'+n, 'braidA'+n, P(57, 39*s, 225)); S('braidC'+n, 'braidB'+n, P(49, 41*s, 283))
    for n, s in (('L', 1), ('R', -1)): S('sleeve'+n, 'fore'+n, P(-8, 128*s, 362))
    return H
ORDER = ['root', 'hips', 'spine', 'chest', 'head', 'jaw', 'capeA', 'capeB', 'skirtF', 'skirtB', 'armL', 'foreL', 'handL', 'itemL', 'thighL', 'shinL', 'footL', 'armR', 'foreR', 'handR', 'itemR', 'thighR', 'shinR', 'footR', 'neck']
if __name__ == '__main__':
    H = full(); names = ORDER+[k for k in H if k not in ORDER]; import maelis as M; c, u = M.gripframe(); H['itemR'] = ('handR', c); json.dump(dict(staff=dict(joint='itemR', grip=c.round(4).tolist(), towards_bud=u.round(4).tolist(), grip_above_foot=round(M.SG*K, 3), length=round((M.SB+254)*K, 3)), names=names, parent=[-1 if H[n][0] == -1 else names.index(H[n][0]) for n in names], heads=[[round(float(v), 4) for v in H[n][1]] for n in names]), open('/root/m/fig_maelis.json', 'w'), indent=0); print(len(names), names[24:])
