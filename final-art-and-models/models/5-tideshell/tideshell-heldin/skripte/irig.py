"""Skeleton (32 joints, SKELETT.md order), weights (at most 3 joints per point) and test poses of the harpoon heroine.
Skirt: every plate has ONE set of weights, so it stays rigid; the lower the row, the more it follows the leg, so rows slide over each other."""
import sys, numpy as np; sys.path.append('/mnt/project-files/footmen/modelle/methode')
import kit, iva
from kit import Rig, Pose, pitch, roll, yaw
from iva import P3, SH, EL, WR, FIN, K, GROUND
from ek import sst, nrm
from scipy.spatial.transform import Rotation as Ro
M = lambda p: np.asarray(p, float)*[1, -1, 1]
def rig():
    B = {'root': (None, (0, 0, 0)), 'hips': ('root', P3(0, 0, 420)), 'spine': ('hips', P3(0, 0, 352)), 'chest': ('spine', P3(0, 0, 295)), 'head': ('neck', P3(2, 0, 168)), 'jaw': ('head', P3(14, 0, 138)),
         'capeA': ('chest', P3(-45, 0, 215)), 'capeB': ('capeA', P3(-45, 0, 400)), 'skirtF': ('hips', P3(60, 0, 380)), 'skirtB': ('hips', P3(-45, 0, 380))}
    g = iva.grip()[0]
    for n, q in (('L', np.asarray), ('R', M)):
        B['arm'+n] = ('chest', q(SH)); B['fore'+n] = ('arm'+n, q(EL)); B['hand'+n] = ('fore'+n, q(WR)); B['item'+n] = ('hand'+n, g if n == 'R' else M(g)); B['thigh'+n] = ('hips', q(P3(4, 42, 440))); B['shin'+n] = ('thigh'+n, q(P3(14, 47, 652))); B['foot'+n] = ('shin'+n, q(P3(4, 47, 846)))
    order = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR'.split()
    B.update({'neck': ('chest', P3(-4, 0, 206)), 'padL': ('chest', P3(-20, 60, 222)), 'padR': ('chest', P3(-20, -60, 222)), 'skirtL': ('hips', P3(0, 62, 384)), 'skirtR': ('hips', P3(0, -62, 384)), 'sash1': ('hips', P3(62, 22, 385)), 'sash2': ('hips', P3(-48, 14, 385)), 'hair': ('head', P3(-45, 0, 150))})
    r = Rig({k: B[k] for k in order+['neck', 'padL', 'padR', 'skirtL', 'skirtR', 'sash1', 'sash2', 'hair']}); assert len(r.names) == 32; return r
R0 = rig(); IX = {n: i for i, n in enumerate(R0.names)}
ROW = (.30, .62, .88, .96)                       # how far each skirt row goes with the leg
PADW = ((.50, .42, .08), (.32, .50, .18), (.18, .52, .30))      # chest, pad, arm for the three shoulder slabs
def follow_y(y): return np.interp(y, [385, 430, 530, 640, 720], [0, ROW[0], ROW[1], ROW[2], ROW[3]])
def table(p):
    y = GROUND-p.v[:, 2]/K; d = p.v[:, 1]/K; b = p.bone; n = b[-1]; wf = getattr(p, 'wf', None); nm = p.name; one = np.ones(len(y))
    if wf == 'pad': c, q, a = PADW[min(getattr(p, 'row', 0), 2)]; return {'chest': c*one, 'pad'+n: q*one, 'arm'+n: a*one}
    if wf == 'skirt' and nm != 'lining':
        r = ROW[p.row]; dm = getattr(p, 'dm', None); dm = d.mean() if dm is None else dm; s = 'L' if (p.side > 0) else 'R'
        if abs(dm) < 22 and p.v[:, 0].mean() < 0: return {'hips': (1-.72*r)*one, 'thighL': .36*r*one, 'thighR': .36*r*one}      # broad middle plates of the back take the mean of both legs
        s = s if abs(dm) < 5 else ('L' if dm > 0 else 'R'); return {'hips': (1-r)*one, 'thigh'+s: .75*r*one, 'skirt'+s: .25*r*one}
    if nm in ('lining', 'under'): r = follow_y(y)*(.95 if nm == 'lining' else 1); l = sst(-.5, .5, d/50); return {'hips': 1-r, 'thighL': r*l, 'thighR': r*(1-l)}
    if wf == 'sash': r = np.interp(y, [385, 425, 480, 570, 670], [0, .33, .67, .92, 1.]); s = 'sash1' if b == 'sash1' else 'sash2'; return {'hips': 1-r, s: .45*r, 'thighL': .55*r}
    if nm == 'tassel': a = sst(385, 440, y); return {'hips': 1-a, 'skirtF': a}
    if nm in ('bodice', 'trim') and b in ('chest', 'spine'): a = .6*sst(272, 330, y); return {'chest': 1-a, 'spine': a}
    if nm == 'sashwrap': a = sst(322, 385, y); return {'chest': .30*(1-a), 'spine': .70*(1-a)+.30*a, 'hips': .7*a}
    if nm == 'armskin':
        t = (p.v-R0.head['fore'+n])@nrm(R0.head['hand'+n]-R0.head['arm'+n])/K; e = sst(-24, 22, t); return {'arm'+n: 1-e, 'fore'+n: e}
    if nm == 'trousers': a = sst(400, 480, y); k = sst(622, 684, y); return {'hips': 1-a, 'thigh'+n: a*(1-k), 'shin'+n: a*k}
    if nm in ('boot', 'sole'): f = sst(824, 866, y); return {'shin'+n: 1-f, 'foot'+n: f}
    if nm == 'skin': u = sst(206, 160, y); c = sst(206, 226, y); return {'head': u, 'neck': (1-u)*(1-c), 'chest': (1-u)*c}
    if nm == 'hair': h = .92*sst(140, 232, y)*np.where(p.v[:, 0] < -.045, 1, .55); return {'head': 1-h, 'hair': h}
    return {b: one}
def weights(p):
    W = np.zeros((len(p.v), 32))
    for k, w in table(p).items(): W[:, IX[k]] += w
    drop = np.argsort(-W, 1)[:, 3:]; np.put_along_axis(W, drop, 0, 1); return W/W.sum(1, keepdims=True)
def part(R, a): return Ro.from_rotvec(a*Ro.from_matrix(R).as_rotvec()).as_matrix()
def follow(p):
    """what the movements have to do for the loose parts"""
    for n in 'LR': p.R['pad'+n] = part(p.R['arm'+n], .72); p.R['skirt'+n] = p.R['thigh'+n]
    for s in ('sash1', 'sash2'): p.R[s] = p.R['thighL'] @ p.R[s]
    p.R['skirtF'] = part(p.R['thighL'], .45) @ part(p.R['thighR'], .45); p.R['hair'] = part(p.R['head'].T, .5) @ p.R['hair']; return p
def legs(p, l, r, tl=0, tr=0):
    for n, o, t in (('L', l, tl), ('R', r, tr)): y = 1 if n == 'L' else -1; p.reach('thigh'+n, 'shin'+n, 'foot'+n, R0.head['foot'+n]+np.array(o, float), (1, y*.25, 0), pitch(t))
def walk(p): p.shift('hips', z=-.035); p.turn('spine', pitch(5)); p.turn('chest', yaw(9)); p.turn('armR', pitch(-10)); p.turn('armL', pitch(18), roll(8)); legs(p, (.30, 0, .0), (-.30, 0, .06), -10, 30)
def thrust(p):       # low lunge, harpoon level in front
    p.shift('hips', x=.05, z=-.20); p.turn('hips', yaw(18)); p.turn('spine', pitch(12)); p.turn('chest', yaw(14), pitch(6)); p.turn('head', yaw(-26), pitch(-14)); p.turn('armR', pitch(-58), roll(-6)); p.turn('foreR', pitch(-22)); p.turn('handR', pitch(62)); p.turn('armL', roll(34), pitch(24)); p.turn('foreL', pitch(-46)); legs(p, (.42, .05, 0), (-.40, -.05, .03), 0, 26)
def throw(p):        # harpoon behind the shoulder, before the throw
    p.shift('hips', x=-.05, z=-.10); p.turn('hips', yaw(-24)); p.turn('chest', yaw(-24), pitch(-10)); p.turn('head', yaw(42), pitch(4)); p.turn('armR', roll(-62), yaw(-20)); p.turn('foreR', pitch(-105)); p.turn('handR', pitch(70)); p.turn('armL', pitch(-78), roll(8)); p.turn('foreL', pitch(-8)); legs(p, (.34, .04, 0), (-.30, -.06, 0), 0, 10)
def stand(p):        # the open stance of the model sheet
    for n, k in (('L', 1), ('R', -1)): p.turn('arm'+n, roll(6*k)); p.turn('fore'+n, roll(5*k))
POSES = dict(stand=stand, walk=walk, thrust=thrust, throw=throw)
def pose(name): p = Pose(R0); POSES[name](p); return follow(p)
def posed(P, name):
    A = np.asarray(pose(name).skin())[:, :3]
    for q in P: W = weights(q); T = np.einsum('nb,bij->nij', W, A); q.v = np.einsum('nij,nj->ni', T[..., :3], q.v)+T[..., 3]
    return P
