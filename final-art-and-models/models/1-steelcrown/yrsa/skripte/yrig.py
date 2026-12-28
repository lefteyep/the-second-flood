"""Skeleton (32 joints, see modelle/bewegungen/SKELETT.md), weights (at most 3 joints per point) and test poses for Yrsa."""
import sys, numpy as np; sys.path.append('/mnt/project-files/footmen/modelle/methode')
import kit, yrsa
from kit import Rig, Pose, pitch, roll, yaw
from yrsa import px, SH, EL, WR, FIN, K, XS0
from ek import sst, nrm
M = lambda p: np.asarray(p, float)*[1, -1, 1]
def rig():
    B = {'root': (None, (0, 0, 0)), 'hips': ('root', px(620, 0, 415)), 'spine': ('hips', px(622, 0, 350)), 'chest': ('spine', px(624, 0, 290)), 'head': ('neck', px(620, 0, 128)), 'jaw': ('head', px(612, 0, 92)),
         'capeA': ('chest', px(688, 0, 165)), 'capeB': ('capeA', px(694, 0, 390)), 'skirtF': ('hips', px(552, 0, 385)), 'skirtB': ('hips', px(664, 0, 385))}
    for n, q in (('L', np.asarray), ('R', M)):
        B['arm'+n] = ('chest', q(SH)); B['fore'+n] = ('arm'+n, q(EL)); B['hand'+n] = ('fore'+n, q(WR)); B['item'+n] = ('hand'+n, q(yrsa.grip()[0]*[1, -1, 1])); B['thigh'+n] = ('hips', q(px(614, 46, 440))); B['shin'+n] = ('thigh'+n, q(px(617, 78, 662))); B['foot'+n] = ('shin'+n, q(px(622, 95, 848)))
    order = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR'.split()
    B.update({'neck': ('chest', px(626, 0, 158)), 'capeC': ('capeB', px(704, 0, 620)), 'capeL': ('capeA', px(688, 78, 200)), 'capeR': ('capeA', px(688, -78, 200)), 'braid': ('head', px(640, -30, 128)), 'padL': ('chest', px(634, 66, 172)), 'padR': ('chest', px(634, -66, 172)), 'braid2': ('braid', px(588, -42, 215))})
    r = Rig({k: B[k] for k in order+['neck', 'capeC', 'capeL', 'capeR', 'braid', 'padL', 'padR', 'braid2']}); assert len(r.names) == 32; return r
R0 = rig(); IX = {n: i for i, n in enumerate(R0.names)}
PANEL = 0.      # share of the thighs in the front and back cloth; 0 keeps the blue cloth in front of the feathers
st = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)
def table(p):
    """joint -> weight per point"""
    y = 910-p.v[:, 2]/K; d = p.v[:, 1]/K; b = p.bone; n = b[-1]; wf = getattr(p, 'wf', None); nm = p.name; one = np.ones(len(y))
    if wf == 'pad':                                            # shoulder feathers: the top rows held by the chest, the lower ones follow the arm; padL/padR steer them
        u = sst(60, 180, np.abs(d)); a = .05+.33*u; q = .42+.14*u; return {'chest': 1-a-q, 'pad'+n: q, 'arm'+n: a}
    if wf == 'skirt':                                          # feathers ride on the thigh of their side, near the middle with the cloth in front and behind
        a = .97*sst(375, 470, y); m = .75*(1-sst(28, 75, np.abs(d))); F = p.v[:, 0] > px(612, 0, 0)[0]; L = d > 0; return {'hips': 1-a, 'skirtF': a*m*F, 'skirtB': a*m*~F, 'thighL': a*(1-m)*L, 'thighR': a*(1-m)*~L}
    if nm == 'panel':
        a = sst(364, 402, y); c = PANEL*sst(405, 540, y); l = sst(-.5, .5, d/85); return {'hips': 1-a, b: a*(1-c), 'thighL': a*c*l, 'thighR': a*c*(1-l)}
    if nm == 'cloak':
        s = .8*sst(35, 105, np.abs(d))*sst(190, 320, y); a = sst(150, 200, y); B = sst(270, 500, y); C = sst(500, 740, y); L = d > 0
        return {'chest': 1-a, 'capeA': a*(1-B)*(1-s), 'capeB': a*B*(1-C)*(1-s), 'capeC': a*C*(1-s), 'capeL': s*L, 'capeR': s*~L}
    if nm in ('cuirass', 'under') and b == 'chest': a = .6*sst(285, 338, y); return {'chest': 1-a, 'spine': a}
    if nm in ('belt', 'buckle') or (nm == 'rivets' and b == 'hips' and y.mean() < 352): return {'hips': .65*one, 'spine': .35*one}
    if nm in ('sleeve', 'glove'):
        t = (p.v-R0.head['fore'+n])@nrm(R0.head['hand'+n]-R0.head['arm'+n])/K; e = sst(-26, 24, t); L = (p.v-R0.head['hand'+n])@nrm(R0.head['hand'+n]-R0.head['fore'+n])/K; h = sst(-16, 9, L); return {'arm'+n: (1-e)*(1-h), 'fore'+n: e*(1-h), 'hand'+n: h}
    if nm == 'trousers': a = sst(405, 490, y); k = sst(628, 696, y); return {'hips': 1-a, 'thigh'+n: a*(1-k), 'shin'+n: a*k}
    if nm == 'boot': f = sst(822, 868, y); return {'shin'+n: 1-f, 'foot'+n: f}
    if nm.startswith('kopf'):
        z = p.v[:, 2]; br = (nm in ('kopf_hair', 'kopf_fein')) & (p.v[:, 1] < -.03) & (z < 1.63); q = sst(1.52, 1.40, z); up = sst(1.585, 1.66, z)
        return {'head': np.where(br, 0, up), 'neck': np.where(br, 0, 1-up), 'braid': np.where(br, 1-q, 0), 'braid2': np.where(br, q, 0)}
    return {b: one}
def weights(p):
    W = np.zeros((len(p.v), 32))
    for k, w in table(p).items(): W[:, IX[k]] += w
    drop = np.argsort(-W, 1)[:, 3:]; np.put_along_axis(W, drop, 0, 1); return W/W.sum(1, keepdims=True)
def follow(p):
    """pads take about four fifths of the turn of the upper arm"""
    from scipy.spatial.transform import Rotation as Ro
    for n in 'LR': p.R['pad'+n] = Ro.from_rotvec(.8*Ro.from_matrix(p.R['arm'+n]).as_rotvec()).as_matrix()
    return p
POSES = {
 'hoch': lambda p: (p.turn('spine', yaw(-14)), p.turn('chest', yaw(-10), pitch(-6)), p.turn('armR', pitch(-125), roll(-10)), p.turn('foreR', pitch(-55)), p.turn('armL', pitch(-40), roll(-15)), p.turn('foreL', pitch(-50)), p.turn('thighL', pitch(-38)), p.turn('shinL', pitch(42)), p.turn('thighR', pitch(24)), p.turn('shinR', pitch(14)), p.turn('capeB', pitch(8)), p.turn('capeC', pitch(10))),
 'hieb': lambda p: (p.turn('spine', yaw(20), pitch(8)), p.turn('chest', yaw(14), pitch(6)), p.turn('armR', pitch(-70), yaw(35)), p.turn('foreR', pitch(-15)), p.turn('armL', roll(35), pitch(20)), p.turn('foreL', pitch(-40)), p.turn('thighR', pitch(-45)), p.turn('shinR', pitch(48)), p.turn('thighL', pitch(28)), p.turn('shinL', pitch(10)), p.turn('capeB', pitch(14)))}
def pose(name): p = Pose(R0); POSES[name](p); return follow(p)
def posed(P, name):
    A = pose(name).skin(); A = np.asarray(A)[:, :3]
    for q in P: W = weights(q); T = np.einsum('nb,bij->nij', W, A); q.v = np.einsum('nij,nj->ni', T[..., :3], q.v)+T[..., 3]
    return P
