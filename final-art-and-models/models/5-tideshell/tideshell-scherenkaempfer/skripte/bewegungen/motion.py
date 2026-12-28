"""Movement engine for the Footman.  A performance is a dict of arrays (one row per picture); it can be warped in time, blended, keyed and layered,
and is solved onto the 24-joint skeleton at the end.  Kit space: metres, Z up, the soldier looks along +X, his left is +Y.  30 pictures a second."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator, CubicSpline
FPS = 30; V = lambda *a: np.array(a, float); D2 = np.pi / 180
_ax = lambda i: lambda d: Ro.from_rotvec(np.eye(3)[i] * np.radians(np.asarray(d, float).reshape(-1, 1)))
yaw, pitch, roll = _ax(2), _ax(1), _ax(0)   # pitch + = bow forward / point down
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
g = np.load(__file__.rsplit('/', 1)[0] + '/rig.npz'); NAMES = [str(x) for x in g['names']]; PAR = [NAMES.index(str(p)) if str(p) else -1 for p in g['parent']]; HEAD = g['head'].astype(float); I = NAMES.index; H = lambda n: HEAD[I(n)]
def frame(x, h): x = nrm(x); y = nrm(h - (h * x).sum(-1, keepdims=True) * x); return np.stack([x, y, np.cross(x, y)], -1)
CLW = {k: frame(g['C' + k][0], g['C' + k][1]) for k in 'LR'}; CAX = {k: CLW[k][:, 2] for k in 'LR'}   # rest frame of a claw: x to its tips, y towards the movable finger; axis of the finger
POS = ('hip', 'shL', 'shR', 'hL', 'hR', 'eL', 'eR', 'fL', 'fR', 'kL', 'kR', 'op'); ROT = ('hipR', 'spR', 'chR', 'hdR', 'wR', 'wL', 'tL', 'tR'); KEYS = POS + ROT
# hip: offset of the pelvis; sh*: shoulder offset in the chest; h*: hand in the chest, from its shoulder; e*: elbow direction in the chest; f*: ankle in the world; k*: knee direction
# op: degrees the movable fingers are opened (right, left, free); wR, wL: claw frame (x to the tips, y to the movable finger) in the chest
# hipR spR chR hdR: world turns; wR: blade frame (x along the blade) in the chest; wL: shield facing (x out of the shield) in the chest; t*: foot turn in the world

# ---------------------------------------------------------------- source movements (Quaternius, CC0)
S = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); _src = {}
for f in ('u1', 'u2'):
    z = np.load(__file__.rsplit('/', 1)[0] + f'/{f}.npz'); _n = [str(x) for x in z['names']]
    for k in z.files:
        if k not in ('names',): _src.setdefault(k, z[k])
REST = _src['rest']; six = _n.index; _rP = REST[:, :3, 3] @ S.T; _rR = Ro.from_matrix(nrm(np.swapaxes(REST[:, :3, :3], 1, 2)).swapaxes(1, 2))
KL = (np.linalg.norm(H('thighL') - H('shinL')) + np.linalg.norm(H('shinL') - H('footL'))) / .828 ; KA = (np.linalg.norm(H('armL') - H('foreL')) + np.linalg.norm(H('foreL') - H('handL'))) / .547
def perf(name, wide=.55, lean=.30, grow=1.):
    M = _src[name]; P = M[..., :3, 3] @ S.T; n = len(M); SR = Ro.from_matrix(S)
    def turn(b): R = Ro.from_matrix(nrm(np.swapaxes(M[:, six(b), :3, :3], 1, 2)).swapaxes(1, 2)); return SR * (R * _rR[six(b)].inv()) * SR.inv()
    p = lambda b: P[:, six(b)]; r0 = lambda b: _rP[six(b)]; o = {}
    o['hip'] = (p('pelvis') - r0('pelvis')) * KL; o['hipR'] = turn('pelvis'); o['spR'] = turn('spine_02'); o['chR'] = turn('spine_03'); o['hdR'] = turn('Head'); ci = o['chR'].inv()
    for s, l in (('L', '_l'), ('R', '_r')):
        y = 1 if s == 'L' else -1; sh = p('upperarm' + l); o['sh' + s] = (ci.apply(sh - p('spine_03')) - (r0('upperarm' + l) - r0('spine_03'))) * .8
        ha, el = p('hand' + l), p('lowerarm' + l); o['h' + s] = ci.apply(ha - sh) * KA * grow; o['e' + s] = nrm(ci.apply(el - (sh + ha) / 2) + V(-.01, .02 * y, -.01))
        fa = nrm(ha - el); gp = nrm(p('index_01' + l) - p('pinky_01' + l)); fi = nrm(p('middle_01' + l) - ha)
        if s == 'R': o['wR'] = ci * Ro.from_matrix(frame(gp + lean * fa, .5 * fi + .5 * fa)); o['op'] = np.zeros((n, 3))
        o['f' + s] = (p('foot' + l) - r0('foot' + l)) * KL + H('foot' + s) + V(0, -y * (1 - wide) * (H('footL')[1] - .089 * KL), 0); kn = p('calf' + l) - (p('thigh' + l) + p('foot' + l)) / 2; o['k' + s] = nrm(kn + V(.03, .012 * y, 0)); o['t' + s] = turn('foot' + l)
    m = np.zeros((n, 3)); m[:] = 0; o['wL'] = ci * yaw(np.full(n, 10.)); return o
def N(p): return len(p['hip'])
def cat(*ps): return {k: (np.concatenate([q[k] for q in ps]) if k in POS else Ro.concatenate([q[k] for q in ps])) for k in KEYS}
def cut(p, a, b): return {k: p[k][a:b] for k in KEYS}
def at(p, f):
    """sample at (fractional) source pictures f"""
    f = np.clip(np.atleast_1d(np.asarray(f, float)), 0, N(p) - 1); i = np.arange(N(p)); o = {}
    if N(p) == 1: return {k: (np.repeat(p[k], len(f), 0) if k in POS else Ro.from_quat(np.repeat(p[k].as_quat(), len(f), 0))) for k in KEYS}
    for k in KEYS: o[k] = (CubicSpline(i, p[k])(f) if N(p) > 3 else np.stack([np.interp(f, i, p[k][:, j]) for j in range(3)], 1)) if k in POS else Slerp(i, p[k])(f)
    return o
def warp(p, n, *kv): """kv: (picture out, picture in) pairs, monotone; speed changes softly"""; a = np.array(kv, float); return at(p, PchipInterpolator(a[:, 0], a[:, 1])(np.arange(n)))
def mix(a, b, w, keys=KEYS):
    """a -> b by weight w (number or one per picture)"""
    n = max(N(a), N(b)); a, b = [at(x, np.zeros(n)) if N(x) == 1 else x for x in (a, b)]; w = np.broadcast_to(np.asarray(w, float), n); o = dict(a)
    for k in keys:
        if k in POS: o[k] = a[k] * (1 - w)[:, None] + b[k] * w[:, None]
        else: o[k] = a[k] * Ro.from_rotvec((a[k].inv() * b[k]).as_rotvec() * w[:, None])
    return o
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(np.clip(x, 0, 1)); ramp = lambda n, a, b: ease((np.arange(n) - a) / max(b - a, 1e-6)); bump = lambda n, a, b, c, d: ramp(n, a, b) * (1 - ramp(n, c, d))
def curve(n, *kv, kind='soft'):
    """key values over pictures, soft; vectors or numbers"""
    t = np.array([k for k, _ in kv], float); v = np.array([np.atleast_1d(np.asarray(x, float)) for _, x in kv]); x = np.arange(n); r = PchipInterpolator(t, v, axis=0)(np.clip(x, t[0], t[-1])); return r if r.shape[1] > 1 else r[:, 0]
def poses(n, *kv):
    """key poses (picture, pose) -> performance; pose = one-row performance"""
    t = [k for k, _ in kv]; q = cat(*[p for _, p in kv]); u = PchipInterpolator(t, np.arange(len(t)))(np.clip(np.arange(n), t[0], t[-1])); i = np.arange(len(t)); o = {}
    for k in KEYS:
        if k in POS: o[k] = PchipInterpolator(t, q[k], axis=0)(np.clip(np.arange(n), t[0], t[-1]))
        else:   # ease every span on its own, overshoot-free
            x = np.clip(np.arange(n), t[0], t[-1]); j = np.clip(np.searchsorted(t, x, 'right') - 1, 0, len(t) - 2); f = (x - np.array(t)[j]) / np.diff(t)[j]; o[k] = q[k][j] * Ro.from_rotvec((q[k][j].inv() * q[k][j + 1]).as_rotvec() * ease(f)[:, None])
    return o
def copy(p): return dict(p)
def add(p, hip=None, body=None, chest=None, head=None, hipturn=None, hL=None, hR=None, fL=None, fR=None, shield=None, blade=None, keep_arms=True):
    """layer: offsets (vectors) and turns (Rotation, world, applied on top). body turns spine+chest+head, chest turns chest+head"""
    o = dict(p); n = N(p); b = lambda v: np.broadcast_to(np.asarray(v, float), (n, 3))
    if hip is not None: o['hip'] = o['hip'] + b(hip)
    if hipturn is not None: o['hipR'] = hipturn * o['hipR']
    if body is not None: o['spR'] = Ro.from_rotvec(np.broadcast_to(np.atleast_2d(body.as_rotvec()), (n, 3)) * .55) * o['spR']; o['chR'] = body * o['chR']; o['hdR'] = Ro.from_rotvec(np.broadcast_to(np.atleast_2d(body.as_rotvec()), (n, 3)) * .4) * o['hdR']
    if chest is not None: o['chR'] = chest * o['chR']; o['hdR'] = Ro.from_rotvec(np.broadcast_to(np.atleast_2d(chest.as_rotvec()), (n, 3)) * .4) * o['hdR']
    if head is not None: o['hdR'] = head * o['hdR']
    for k, v in (('hL', hL), ('hR', hR), ('fL', fL), ('fR', fR)):
        if v is not None: o[k] = o[k] + b(v)
    if shield is not None: o['wL'] = shield * o['wL']
    if blade is not None: o['wR'] = blade * o['wR']
    return o

# ---------------------------------------------------------------- springs: things that hang or are heavy arrive late and overshoot
def spring(x, f=3., z=.45, loop=False, sub=4):
    """x (n, k) followed by a damped spring with f Hz"""
    x = np.asarray(x, float); sh = x.shape; x = x.reshape(len(x), -1); q = np.concatenate([x[:-1]] * 4 + [x[-1:]]) if loop else x; y = q[0].copy(); v = 0 * y; w = 2 * np.pi * f; dt = 1 / FPS / sub; out = [y.copy()]
    for i in range(1, len(q)):
        for s in range(sub): t = q[i - 1] + (q[i] - q[i - 1]) * (s + 1) / sub; v += (w * w * (t - y) - 2 * z * w * v) * dt; y = y + v * dt
        out.append(y.copy())
    out = np.array(out); n = len(x); out = out[-n:] if loop else out
    if loop: out[0] = out[-1]
    return out.reshape(sh)
def lag(R, f, z, loop=False):
    """the same for turns: how far a heavy thing hangs back behind R (extra turn to be multiplied from the left)"""
    q = R.as_quat(); 
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i:] *= -1
    y = spring(q, f, z, loop); return Ro.from_quat(y) * R.inv()

# ---------------------------------------------------------------- solve onto the skeleton
def two_bone(A, T, a, b, bend):
    d = T - A; L = np.linalg.norm(d, axis=1); Lc = np.clip(L, abs(a - b) + 1e-3, (a + b) * .9985); d = nrm(d); s = nrm(bend - (bend * d).sum(1, keepdims=True) * d); ca = (a * a + Lc ** 2 - b * b) / (2 * a * Lc)
    return A + d * (a * ca)[:, None] + s * (a * np.sqrt(np.maximum(0, 1 - ca ** 2)))[:, None], A + d * Lc[:, None], s
def calm(d, bend, sig=2.2):
    """elbow direction without sudden flips: its angle around the line shoulder-hand is measured in a frame carried along with that line, then smoothed"""
    from scipy.ndimage import gaussian_filter1d as gf
    n = len(d); s = nrm(bend - (bend * d).sum(1, keepdims=True) * d); r = np.zeros_like(d); r[0] = s[0]
    for i in range(1, n):
        c = np.cross(d[i - 1], d[i]); k = np.linalg.norm(c); r[i] = Ro.from_rotvec(c / max(k, 1e-9) * np.arctan2(k, d[i - 1] @ d[i])).apply(r[i - 1]) if k > 1e-9 else r[i - 1]; r[i] = nrm(r[i] - (r[i] @ d[i]) * d[i])
    q = np.cross(d, r); f = np.unwrap(np.arctan2((s * q).sum(1), (s * r).sum(1))); g = gf(f, sig, mode='nearest'); w = np.minimum(np.arange(n), np.arange(n)[::-1]); w = ease(w / 5.); f = f * (1 - w) + g * w; return r * np.cos(f)[:, None] + q * np.sin(f)[:, None]
def solve(p, loop=False, speed=0., weight=1., cloth=True, ground=True):
    """performance -> skin matrices (n, 24, 3, 4) in kit space"""
    n = N(p); R = np.tile(np.eye(3), (n, len(NAMES), 1, 1)); T = np.zeros((n, len(NAMES), 3)); mat = lambda r: r.as_matrix(); app = lambda M, v: np.einsum('nij,...j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v)
    hip = p['hip'].copy(); T[:, 0] = 0; h = I('hips'); R[:, h] = mat(p['hipR']); T[:, h] = H('hips') + hip
    for b, a, k in (('spine', 'hips', 'spR'), ('chest', 'spine', 'chR'), ('head', 'chest', 'hdR'), ('jaw', 'head', 'hdR'), ('capeA', 'chest', 'chR'), ('capeB', 'chest', 'chR')): R[:, I(b)] = mat(p[k]); T[:, I(b)] = T[:, I(a)] + app(R[:, I(a)], H(b) - H(a))
    c = I('chest'); C = R[:, c]; fr0 = lambda lo, up, en: (H(lo) - H(up), H(en) - H(lo), H(lo) - (H(up) + H(en)) / 2)
    def limb(up, lo, en, A, tgt, bend):
        if up[:3] == 'arm' and not loop and len(tgt) > 16: bend = calm(nrm(tgt - A), np.broadcast_to(nrm(bend), tgt.shape))
        ru, rl, rs = fr0(lo, up, en); K, E, s = two_bone(A, tgt, np.linalg.norm(ru), np.linalg.norm(rl), bend); s_ = np.cross(E - A, np.broadcast_to(s, A.shape)); rs = np.cross(ru + rl, rs); R[:, I(up)] = frame(K - A, s_) @ frame(ru, rs).T; R[:, I(lo)] = frame(E - K, s_) @ frame(rl, rs).T; T[:, I(up)] = A; T[:, I(lo)] = K; T[:, I(en)] = E; return K, E
    # heavy things: the shield hangs back and swings through, the blade a little
    def heavy(k, f, z, much):
        w = p['chR'] * p[k]; return w if not weight else Ro.from_rotvec(lag(w, f, z, loop).as_rotvec() * much * weight) * w
    CW = dict(R=mat(heavy('wR', 4.6, .55, .55)), L=mat(heavy('wL', 7., .6, .35)))
    for s in 'LR':
        y = 1 if s == 'L' else -1; A = T[:, c] + app(C, H('arm' + s) - H('chest')) + np.einsum('nij,nj->ni', C, p['sh' + s]); q = p['h' + s].copy() + H('arm' + s) - H('chest')
        # hands stay out of the armour: push them off an ellipse around the trunk
        zc = q[:, 2]; ax, ay = .33, .33; e = np.sqrt((q[:, 0] / ax) ** 2 + (q[:, 1] / ay) ** 2); m = np.clip(1 / np.maximum(e, .3) - 1, 0, 1.5) * (zc < .32); q[:, :2] *= (1 + m)[:, None]
        limb('arm' + s, 'fore' + s, 'hand' + s, A, T[:, c] + np.einsum('nij,nj->ni', C, q), np.einsum('nij,nj->ni', C, p['e' + s]))
        W = CW[s] @ CLW[s].T; R[:, I('hand' + s)] = W; R[:, I('item' + s)] = W @ Ro.from_rotvec(CAX[s] * np.radians(p['op'][:, 'RL'.index(s)])[:, None]).as_matrix(); T[:, I('item' + s)] = T[:, I('hand' + s)] + app(W, H('item' + s) - H('hand' + s))
        A = T[:, h] + app(R[:, h], H('thigh' + s) - H('hips')); f = p['f' + s]; tR = mat(p['t' + s]); limb('thigh' + s, 'shin' + s, 'foot' + s, A, f, p['k' + s]); R[:, I('foot' + s)] = tR
    sF, sB = I('skirtF'), I('skirtB')
    if cloth:   # front and back flap: pushed by the thighs, held back by the wind of running, swinging after the hips
        dirs = {s: nrm(T[:, I('shin' + s)] - T[:, I('thigh' + s)]) for s in 'LR'}; Rh = p['hipR'].inv(); ang = {s: np.degrees(np.arctan2(Rh.apply(dirs[s])[:, 0], -Rh.apply(dirs[s])[:, 2])) for s in 'LR'}; fwd = np.maximum(ang['L'], ang['R']); bak = np.minimum(ang['L'], ang['R'])
        bk0 = -bak   # a long step back pulls the cloth with it
        ac = np.gradient(np.gradient(hip, axis=0), axis=0) * FPS * FPS if not loop else np.gradient(np.gradient(np.concatenate([hip[:-1]] * 3), axis=0), axis=0)[n - 1:2 * n - 1] * FPS * FPS; ac = ac[:n] if len(ac) >= n else np.concatenate([ac, ac[:1]]); hy = p['hipR'].as_euler('ZYX', degrees=True); tilt = hy[:, 1]; side = hy[:, 2]; ac = np.clip(ac, -25, 25)
        wind = -4.5 * speed - 9. * ease((bk0 - 12) / 25); F = np.clip(fwd * .50, wind * .4 - tilt * .3, 85) - .5 * ac[:, 0]; B = np.clip(bak * .55, -70, 0) + wind - tilt * .5 - .5 * ac[:, 0]
        F = np.maximum(spring(F, 2.6, .30, loop), fwd * .38); B = np.minimum(spring(B, 2.1, .26, loop), bak * .40); L = spring(-side * .8 + 1.2 * ac[:, 1], 2.0, .28, loop)
        for i, a in ((sF, F), (sB, B)): R[:, i] = R[:, h] @ mat(roll(np.clip(L, -25, 25)) * pitch(-np.clip(a, -80, 80)))
    else: R[:, sF] = R[:, sB] = R[:, h]
    for i, b in ((sF, 'skirtF'), (sB, 'skirtB')): T[:, i] = T[:, h] + app(R[:, h], H(b) - H('hips'))
    # neck halfway between chest and head; shoulder plates follow the arm a little
    nk = I('neck'); hf = Ro.from_rotvec((p['hdR'] * p['chR'].inv()).as_rotvec() * .5) * p['chR']; R[:, nk] = mat(hf); T[:, nk] = T[:, c] + app(C, H('neck') - H('chest')); hd = I('head'); jw = I('jaw'); sh_ = T[:, nk] + app(R[:, nk], H('head') - H('neck')) - T[:, hd]; T[:, hd] += sh_; T[:, jw] += sh_
    for s in 'LR':
        rel = Ro.from_matrix(np.swapaxes(C, 1, 2) @ R[:, I('arm' + s)]); a = V(0, 0, -1.); d = rel.apply(a); v = np.cross(np.broadcast_to(a, d.shape), d); sn = np.linalg.norm(v, axis=1); an = np.arctan2(sn, d @ a); an = np.radians(48) * np.tanh(an * .42 / np.radians(48)); R[:, I('pad' + s)] = C @ Ro.from_rotvec(v / np.maximum(sn, 1e-9)[:, None] * an[:, None]).as_matrix(); T[:, I('pad' + s)] = T[:, c] + app(C, H('pad' + s) - H('chest')) + np.einsum('nij,nj->ni', C, p['sh' + s]) * .6
    M = np.zeros((n, len(NAMES), 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD)
    if loop: M[-1] = M[0]
    return M

# ---------------------------------------------------------------- swept away by the flood
def tumble(M, name, z=1., ref=0, H0=None):
    """turns the finished figure over and over around the middle of its trunk; the middle stays at height z. M: pictures x joints x 3 x 4 (kit space, skin matrices), ref: hip joint with rest place H0"""
    n = len(M); u = np.arange(n) / (n - 1) * 2 * np.pi; H0 = np.asarray(H0, float)
    if name == 'swept': Q = pitch(np.degrees(u) + 22 * np.sin(u)) * yaw(34 * np.sin(u + .6)) * roll(28 * np.sin(2 * u))      # head over heels
    else: Q = yaw(np.degrees(u)) * pitch(62 + 38 * np.sin(u)) * roll(-np.degrees(u) + 30 * np.sin(u + 1.2))                  # rolled along like a log
    Q = Q.as_matrix(); c = np.einsum('nij,j->ni', M[:, ref, :, :3], H0) + M[:, ref, :, 3]; o = M.copy(); o[..., :3] = Q[:, None] @ M[..., :3]
    o[..., 3] = np.einsum('nij,nbj->nbi', Q, M[..., 3] - c[:, None]) + V(0, 0, z) + .06 * np.stack([0 * u, np.sin(u), np.sin(2 * u)], 1)[:, None]; o[-1] = o[0]; return o
def tremble(n, amp, seed): r = np.random.default_rng(seed); t = np.arange(n) / (n - 1) * 2 * np.pi; return amp * sum(np.sin(k * t + r.uniform(0, 6.28)) for k in (n // 6, n // 5, n // 7)) / 1.7
