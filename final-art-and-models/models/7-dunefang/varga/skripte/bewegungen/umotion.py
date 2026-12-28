"""Movement engine for the Undead: own key poses, any figure with the 24 fixed joints. The figure is chosen by the environment variable FIG (fig_<FIG>.json: names, heads, nb, blade, edge, face, up).
Joints the figure does not have (toes, neck, claws, belly) are still computed as helpers and left out on writing (nb = how many are written).
Kit space: metres, Z up, he looks along +X, his left is +Y. A pose is a dict of numbers, a performance the same with one row per picture."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motion import tumble, tremble, Ro, V, nrm, frame, two_bone, spring, lag, ease, ramp, bump, curve, yaw, pitch, roll, FPS, PchipInterpolator
D = os.path.dirname(os.path.abspath(__file__)); FIG = json.load(open(D + '/fig_' + os.environ['FIG'] + '.json')); NAMES = FIG['names']; I = NAMES.index; HEAD = np.array(FIG['heads'], float); H = lambda n: HEAD[I(n)]; NB = len(NAMES); OUTN = FIG['nb']
MESH = json.load(open(D + '/mesh_' + os.environ['FIG'] + '.json')) if os.path.exists(D + '/mesh_' + os.environ['FIG'] + '.json') else dict(v=[])
X, Y, Z = np.eye(3); AX0 = frame(V(*FIG['blade']), V(*FIG['edge'])); SH0 = frame(V(*FIG['face']), V(*FIG['up']))   # rest: weapon direction and leading edge; shield facing and top
E = lambda y=0, p=0, r=0: Ro.from_euler('ZYX', [y, p, r], degrees=True).as_quat()
ROT = ('hipR', 'spR', 'chR', 'nkR', 'hdR', 'ax', 'sh'); POS = ('hip', 'hL', 'hR', 'eL', 'eR', 'fL', 'fR', 'mis')
def axe(h, e): return Ro.from_matrix(frame(V(*h), V(*e))).as_quat()
def shield(face, up=(0, 0, 1)): return Ro.from_matrix(frame(V(*face), V(*up))).as_quat()
def pose(hip=(0, 0, 0), hy=0, hp=0, hr=0, cy=0, cp=0, cr=0, nk=None, head=(0, 0, 0), jaw=0, hR=(.12, -.42, .40), eR=(-.2, -1, -.5), ax=((.35, .12, .93), (.93, 0, -.35)), hL=(.58, .10, -.30), eL=(-.3, 1, -.8), sh=((1, .30, .05), (0, 0, 1)), fL=(.32, .48, 0, 20, 0), fR=(-.32, -.52, 0, -40, 0), cf=0):
    """hip: pelvis moved; h*: pelvis turn, c*: chest turn (yaw, pitch + = bow, roll), head: world turn; hand positions from the shoulder in the chest's heading; f*: ball of the foot x, y, height, turn, heel lift; cf 1: arms belong to the whole chest turn (lying)"""
    nk = nk or (cy * .5 + head[0] * .5, cp * .55 + head[1] * .45, cr * .5 + head[2] * .5)
    jaw = max(jaw - FIG.get('jaw', 0), -6) if FIG.get('jaw') else jaw
    if FIG.get('cp'): cp = cp * FIG['cp'][0] + FIG['cp'][1]; hp = hp + FIG['hp']; nk = (nk[0], nk[1] + FIG['nk'], nk[2])      # Varga's rest pose already stoops
    if FIG.get('scale'): k_ = FIG['scale']; m_ = lambda v: tuple(np.array(v, float) * k_); hip, hR, hL = m_(hip), m_(hR), m_(hL); fL, fR = m_(fL[:3]) + tuple(fL[3:]), m_(fR[:3]) + tuple(fR[3:])      # poses written for a smaller sister
    hip = tuple(np.array(hip) + [0, 0, FIG.get('hz', 0)])
    return dict(hip=V(*hip), hipR=E(hy, hp, hr), spR=E(hy * .5 + cy * .5, hp * .4 + cp * .6, hr * .5 + cr * .5), chR=E(cy, cp, cr), nkR=E(*nk), hdR=E(*head), ax=axe(*ax), sh=shield(*sh), hL=V(*hL), hR=V(*hR), eL=nrm(V(*eL)), eR=nrm(V(*eR)), fL=V(*fL), fR=V(*fR), mis=V(jaw, cy, cf))
def but(_f, **k): return lambda **q: _f(**{**k, **q})
LEAD = dict(hip=-1., hipR=-1., spR=-.5, chR=0., hR=.4, eR=.4, ax=1.0, hL=.8, sh=1.2, nkR=.3, hdR=.6)
def seq(n, *kv, lead=1., late=None):
    """key poses (picture, pose); the pelvis goes first, chest, arm, weapon and head follow (lead: how much)"""
    t = np.array([k for k, _ in kv], float); o = {}; x = np.arange(n)
    for k in POS + ROT:
        q = np.array([p[k] for _, p in kv]); s = t + LEAD.get(k, 0) * lead * ((t > 0) & (t < n - 1))
        if k in ROT:
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        y = PchipInterpolator(s, q, axis=0)(np.clip(x, s[0], s[-1])); o[k] = y / np.linalg.norm(y, axis=1, keepdims=True) if k in ROT else y
    return o
def hold(p, n): return {k: np.repeat(np.atleast_2d(p[k])[:1], n, 0) for k in POS + ROT}
def turn(p, **k):
    """turns on top, world (Rotation per picture); body turns chest, neck and head less and less"""
    o = dict(p); f = lambda r, w: Ro.from_rotvec(r.as_rotvec() * w)
    for a, r in k.items():
        for b, w in {'body': (('spR', .55), ('chR', 1), ('nkR', .6), ('hdR', .3)), 'head': (('nkR', .5), ('hdR', 1))}.get(a, ((a, 1),)): o[b] = (f(r, w) * Ro.from_quat(o[b])).as_quat()
    return o
def shift(p, **k): 
    o = dict(p)
    for a, v in k.items(): o[a] = o[a] + v
    return o
def blend(a, b, w):
    w = np.asarray(w, float).reshape(-1, 1); o = {}
    for k in POS + ROT:
        q = b[k]
        if k in ROT: q = np.where((a[k] * q).sum(1, keepdims=True) < 0, -q, q)
        y = a[k] * (1 - w) + q * w; o[k] = y / np.linalg.norm(y, axis=1, keepdims=True) if k in ROT else y
    return o
def noise(n, amp, seed, f=(1, 2, 3)): r = np.random.default_rng(seed); t = np.arange(n) / (n - 1) * 2 * np.pi; return amp * sum(r.normal() * np.sin(k * t + r.uniform(0, 6.28)) / k for k in f)
def col(*a): n = max(np.size(x) for x in a); return np.stack([np.broadcast_to(np.asarray(x, float), n) for x in a], 1)
def ankle(s, f):
    """ball of the foot + turn + heel lift -> ankle, foot turn, toe turn. Toes up: he stands on the heel"""
    r = Ro.from_euler('ZY', f[:, 3:5], degrees=True); ft, to = H('foot' + s), H('toes' + s); piv = V(to[0], to[1], 0); heel = V(ft[0] - FIG.get('heel', .09), ft[1], 0); y = Ro.from_euler('Z', f[:, 3:4], degrees=True); p = np.stack([f[:, 0], f[:, 1], f[:, 2]], 1); up = (f[:, 4] < 0) & (not FIG.get('digi'))      # digi: beast legs, the raised heel never lands
    a = p + r.apply(ft - piv); b = p + y.apply(heel - piv) + r.apply(ft - heel); return np.where(up[:, None], b, a), r, Ro.from_euler('ZY', np.stack([f[:, 3], np.where(up, f[:, 4], np.maximum(0, f[:, 4] - FIG.get('toe', 55)))], 1), degrees=True)
def calm(d, bend, sig=2.2):
    """elbow direction without sudden flips: its angle around the line shoulder-hand is measured in a frame carried along with that line, then smoothed"""
    from scipy.ndimage import gaussian_filter1d as gf
    n = len(d); s = nrm(bend - (bend * d).sum(1, keepdims=True) * d); r = np.zeros_like(d); r[0] = s[0]
    for i in range(1, n):
        c = np.cross(d[i - 1], d[i]); k = np.linalg.norm(c); r[i] = Ro.from_rotvec(c / max(k, 1e-9) * np.arctan2(k, d[i - 1] @ d[i])).apply(r[i - 1]) if k > 1e-9 else r[i - 1]; r[i] = nrm(r[i] - (r[i] @ d[i]) * d[i])
    q = np.cross(d, r); f = np.unwrap(np.arctan2((s * q).sum(1), (s * r).sum(1))); g = gf(f, sig, mode='nearest'); w = np.minimum(np.arange(n), np.arange(n)[::-1]); w = ease(w / 5.); f = f * (1 - w) + g * w
    for _ in range(400):      # an elbow that still turns over too fast shares the turn with its neighbour pictures
        k = np.abs(np.diff(f)); hot = k > np.radians(26)
        if not hot.any() or n < 14: break
        z = np.zeros(n); z[:-1] += hot; z[1:] += hot; z = np.minimum(np.convolve(z, [.5, 1, .5], 'same'), 1); z[[0, -1]] = 0; m_ = f.copy(); m_[1:-1] = (f[:-2] + f[2:]) / 2; f = f + (m_ - f) * z * .8
    return r * np.cos(f)[:, None] + q * np.sin(f)[:, None]
SPEED = [0.]
def bow(r, k):
    o = [np.zeros(3)]
    for j in range(len(r) - 1): o.append(o[-1] + Ro.from_euler('Z', -k * max(0, j - 1), degrees=True).apply(r[j + 1] - r[j]))
    return np.array(o)
import numba as nb_
@nb_.njit(cache=True)
def chain(A, Ta, Tb, rr, loopids, L, w, rb, x, damp, its, sub, dt, vg, fr, n0):
    """the falling links: A place of the first link at every small step, Ta/Tb capsule ends per picture"""
    k = len(L); old = x.copy(); N = len(loopids); out = np.zeros((N, k + 1, 3))
    for i in range(N):
        a0 = loopids[max(i - 1, 0)]; a1 = loopids[i]
        for q in range(sub):
            u = (q + 1) / sub
            for j in range(k + 1):
                for m in range(3):
                    d = (x[j, m] - old[j, m]) * damp; d = min(max(d, -.25), .25); v = x[j, m] + d - (24. * dt * dt if m == 2 else 0.); old[j, m] = x[j, m]; x[j, m] = v
            for it in range(its):
                x[0] = A[i * sub + q]
                for j in range(k):
                    d = x[j + 1] - x[j]; l = np.sqrt((d * d).sum()) + 1e-9; e = d * (l - L[j]) / l / (w[j] + w[j + 1]); x[j] += e * w[j]; x[j + 1] -= e * w[j + 1]
                for j in range(1, k + 1): x[j, 2] = max(x[j, 2], rb[j])
                if it % 3 == 2:
                    for c in range(Ta.shape[1]):
                        a = Ta[a0, c] * (1 - u) + Ta[a1, c] * u; ab = Tb[a0, c] * (1 - u) + Tb[a1, c] * u - a; aa = (ab * ab).sum() + 1e-9
                        for j in range(1, k + 1):
                            s = min(max(((x[j] - a) * ab).sum() / aa, 0.), 1.); d = x[j] - a - s * ab; l = np.sqrt((d * d).sum()) + 1e-9; h = rr[c] + rb[j] - l
                            if h > 0: x[j] += d / l * h
            for j in range(k + 1):
                if x[j, 2] <= rb[j] + .002:
                    for m in range(2): v = x[j, m] - old[j, m]; t = vg if m == 0 else 0.; old[j, m] = x[j, m] - (v + (t - v) * fr)
        out[i] = x
    return out
def hanging(c, R, T, loop):
    """chains, lanterns, flails: links fall, lag and whip after the joint they hang on (points with fixed distances, 8 small steps per picture); they rest on the floor and are pushed out of the body. The result is baked, the game needs no physics"""
    from scipy.interpolate import CubicSpline
    js, pa = c['joints'], c['parent']; rest = np.array([H(j) for j in js] + [c['tip']], float); L = np.linalg.norm(np.diff(rest, axis=0), axis=1); k = len(js); n = len(R); P = I(pa); Rp, Tp = R[:, P], T[:, P]; w = np.ones(k + 1); w[0] = 0; w[-1] = 1 / c.get('mass', 3.); w /= w.max(); r = c.get('r', .03); rb = np.r_[np.full(k, r), c.get('rtip', r)]; sub = 8; dt = 1 / FPS / sub
    A = Tp + np.einsum('nij,j->ni', Rp, H(js[0]) - H(pa)); caps = [(a, b, q) for a, b, q in ([('hips', 'hips', .01)] if CLIP[0] == 'brace' and 'avoid' in c else c['avoid'] if 'avoid' in c else [('hips', 'chest', .20), ('thighL', 'shinL', .10), ('thighR', 'shinR', .10), ('shinL', 'footL', .08), ('shinR', 'footR', .08)])]; ids = np.r_[np.tile(np.arange(n - 1), 3), n - 1] if loop else np.r_[np.zeros(45, int), np.arange(n)]
    sp = CubicSpline(np.arange(len(ids)), A[ids]) if len(ids) > 3 else (lambda t: A[0]); x = A[0] + np.r_[[np.zeros(3)], np.cumsum(-Z * L[:, None], 0)]; x = A[0] + bow(rest, c.get('kurve', 0)) if c.get('init') else x; 
    if c.get('init'):      # never start below the floor, or the chain is thrown up and lands anywhere
        for j in range(k):
            d = rest[j + 1] - rest[j] if not c.get('kurve') else (bow(rest, c['kurve'])[j + 1] - bow(rest, c['kurve'])[j]); z = max(x[j, 2] + d[2], rb[j + 1]) - x[j, 2]; hh = np.hypot(d[0], d[1]) + 1e-9; x[j + 1] = x[j] + np.r_[d[:2] / hh * np.sqrt(max(L[j] ** 2 - z * z, 0)), z]
    vg = -SPEED[0] * dt; old = x.copy(); out = np.zeros((len(ids), k + 1, 3)); damp = c.get('damp', .4) ** dt
    if c.get('init'):
        tt = np.maximum(0, np.arange(len(ids))[:, None] - 1 + (np.arange(sub) + 1) / sub).ravel(); AA = sp(tt) if len(ids) > 3 else np.repeat(A[:1], len(tt), 0); Ta = np.stack([T[:, I(a)] for a, b, q in caps], 1); Tb = np.stack([T[:, I(b)] for a, b, q in caps], 1)
        out = chain(np.ascontiguousarray(AA), np.ascontiguousarray(Ta), np.ascontiguousarray(Tb), np.array([q for a, b, q in caps]), ids.astype(np.int64), L, w, rb.astype(float), x.copy(), damp, c.get('its', 6), sub, dt, vg, .025 if abs(SPEED[0]) > .1 else .12, 0)
    for i in range(0 if c.get('init') else len(ids)):
        a0 = ids[max(i - 1, 0)]; a1 = ids[i]
        for q in range(sub):
            t = i - 1 + (q + 1) / sub; new = x + np.clip((x - old) * damp, -.25, .25) - Z * 9.81 * dt * dt * 1.; old = x; x = new; u = (q + 1) / sub
            for it in range(c.get('its', 6)):
                x[0] = sp(max(t, 0))
                for j in range(k): d = x[j + 1] - x[j]; l = np.linalg.norm(d) + 1e-9; e = d * (l - L[j]) / l / (w[j] + w[j + 1]); x[j] = x[j] + e * w[j]; x[j + 1] = x[j + 1] - e * w[j + 1]
                x[1:, 2] = np.maximum(x[1:, 2], rb[1:])
                if 'cone' in c:
                    d = x[1] - x[0]; g_ = np.sin(np.radians(c['cone'])) * L[0]; ho = np.hypot(d[0], d[1])
                    if d[2] > 0 or ho > g_: d[:2] *= g_ / max(ho, 1e-9); d[2] = -np.sqrt(L[0] ** 2 - min(ho, g_) ** 2); x[1] = x[0] + d; old[1] += (x[1] - old[1]) * .3
                if it % 3 == 2:
                    for a, b, rr in caps:
                        pa_ = T[a0, I(a)] * (1 - u) + T[a1, I(a)] * u; pb = T[a0, I(b)] * (1 - u) + T[a1, I(b)] * u; ab = pb - pa_; s_ = np.clip((x[1:] - pa_) @ ab / (ab @ ab + 1e-9), 0, 1); d = x[1:] - pa_ - s_[:, None] * ab; l = np.linalg.norm(d, axis=1) + 1e-9; h = np.maximum(0, rr + rb[1:] - l); x[1:] += d / l[:, None] * h[:, None]
            on = x[:, 2] <= rb + .002; v_ = x[on, :2] - old[on, :2]; v_ = v_ + (V(vg, 0, 0)[:2] - v_) * (.06 if c.get('init') else .5); old[on, :2] = x[on, :2] - v_
        out[i] = x
    if loop: y = out[-n:].copy(); g = ramp(n, n - 9, n - 1)[:, None, None]; y = y + (y[:1] - y[-1:]) * g
    else: y = out[45:]
    B = Rp; flat = c.get('flat', 99); far = max(speedlag(n), 1); y = y.copy(); Y0 = None
    for j, b in enumerate(js):
        rd = nrm(rest[j + 1] - rest[j]); d = nrm(y[:, j + 1] - y[:, j])
        if j >= flat:      # a link that lies on the ground keeps its upper side up and only turns with its own direction
            h = d[:, :2]; hl = np.linalg.norm(h, axis=1, keepdims=True); a_ = np.arctan2(h[:, 1], h[:, 0]) - np.arctan2(rd[1], rd[0]); q_ = np.stack([np.cos(a_), np.sin(a_)], 1); f_ = np.clip((hl - .15) / .4, 0, 1); f_ = f_ if Y0 is not None else np.maximum(f_, .05); q_ = nrm(q_ * f_ + (0 if Y0 is None else Y0 * (1 - f_))); Y0 = q_; a_ = np.arctan2(q_[:, 1], q_[:, 0]); G_ = Ro.from_euler('Z', a_[:, None]).as_matrix().reshape(-1, 3, 3); k_ = min(1., (j - flat + 1) / 2)
            if k_ < 1: G_ = (Ro.from_matrix(B) * Ro.from_rotvec((Ro.from_matrix(B).inv() * Ro.from_matrix(G_)).as_rotvec() * k_)).as_matrix()
            B = G_
        v = np.einsum('nij,j->ni', B, rd); ax = np.cross(v, d); sn = np.linalg.norm(ax, axis=1); an = np.arctan2(sn, (v * d).sum(1)); B = Ro.from_rotvec(ax / np.maximum(sn, 1e-9)[:, None] * an[:, None]).as_matrix() @ B; R[:, I(b)] = B; T[:, I(b)] = A if j == 0 else T[:, I(js[j - 1])] + np.einsum('nij,j->ni', R[:, I(js[j - 1])], rest[j] - rest[j - 1])
def speedlag(n): return 1
def lay(R, T):
    """cloth and tail of a fallen body: nothing goes through the floor, nothing stands up by itself"""
    up = np.einsum('nij,j->ni', R[:, I('chest')], nrm(H('neck') - H('chest')))[:, 2]; g = np.clip((.62 - up) / .4, 0, 1)
    for b, pa, ch in (('capeA', 'chest', 'capeB'), ('capeB', 'capeA', None), ('skirtF', 'hips', None), ('skirtB', 'hips', None), ('tail1', 'hips', 'tail2'), ('tail2', 'tail1', None)):
        P = T[:, I(pa)] + np.einsum('nij,j->ni', R[:, I(pa)], H(b) - H(pa)); e = H(ch) if ch else np.array(FIG['ends'][b]); L = np.linalg.norm(e - H(b)); v = np.einsum('nij,j->ni', R[:, I(b)], nrm(e - H(b))); z = v[:, 2] * (1 - g) + np.minimum(v[:, 2], -.08) * g; z = np.clip(np.maximum(z, (.07 - P[:, 2]) / L), -1, .95); h = nrm(v[:, :2] + 1e-6); d = np.c_[h * np.sqrt(1 - z * z)[:, None], z]; ax = np.cross(v, d); sn = np.linalg.norm(ax, axis=1); an = np.arctan2(sn, (v * d).sum(1)); R[:, I(b)] = Ro.from_rotvec(ax / np.maximum(sn, 1e-9)[:, None] * an[:, None]).as_matrix() @ R[:, I(b)]; T[:, I(b)] = P
def regrip(F, W, b, ax, loop, eg=None):
    """turns the weapon round its own shaft just far enough that the wrist stays possible (cheapest smooth path over the whole performance). edges 2: a sword may cut with either edge, 1: an axe may not"""
    n = len(W); eg = FIG.get('edges', 2) if eg is None else eg; A = np.arange(-180, 180, 10); m_ = len(A); c = np.zeros((n, m_)); e = np.abs(A); e = np.minimum(e, 180 - e) if eg == 2 else e * 0 if eg == 0 else e
    for i, a in enumerate(A):
        q = Ro.from_matrix(np.swapaxes(F, 1, 2) @ Ro.from_rotvec(b * np.radians(a)).as_matrix() @ W).as_quat(); t = np.degrees(2 * np.arctan2(q[:, :3] @ ax, q[:, 3])); t = np.abs((t + 180) % 360 - 180); sw = np.degrees(2 * np.arccos(np.clip(np.hypot(q[:, :3] @ ax, q[:, 3]), 0, 1))); c[:, i] = np.maximum(0, t - 65) ** 2 * .02 + np.maximum(0, sw - 60) ** 2 * .02 + e[i] ** 2 * .006 + np.abs(A[i]) * .002
    d = (A[:, None] - A[None] + 180) % 360 - 180; tr = (d / 10.) ** 2 * 2.2
    if loop: lo = c.sum(0).argmin(); c[[0, -1]] += 1e6; c[[0, -1], lo] -= 1e6
    else:
        for k in (0, -1): j = c[k].argmin(); c[k] += 1e6; c[k, j] -= 1e6
    v = c[0].copy(); bk = np.zeros((n, m_), int)
    for i in range(1, n): z = v[None] + tr; bk[i] = z.argmin(1); v = z.min(1) + c[i]
    p = [int(v.argmin())]
    for i in range(n - 1, 0, -1): p.append(int(bk[i, p[-1]]))
    from scipy.ndimage import gaussian_filter1d as gf
    f = np.degrees(np.unwrap(np.radians(A[p[::-1]].astype(float)))); g = gf(f, 1.5, mode='nearest'); w = ease(np.minimum(np.arange(n), np.arange(n)[::-1]) / 4.); f = f * (1 - w) + g * w; GRIP[:] = [f.min(), f.max()]; return Ro.from_rotvec(b * np.radians(f)[:, None]).as_matrix() @ W
GRIP = [0, 0]
def drape(R, T, par, out, js, least):
    """cloth on a falling and lying body: hangs with gravity, but lies on the body and on the floor instead of standing up like a board. out: side of the body it lies on (-1 back, 1 front)"""
    n = len(R); P = R[:, I(par)]; up = P[:, 2, 2]; w = ease(np.clip((.82 - up) / .45, 0, 1)); prev = par; g0 = np.einsum('nji,j->ni', P, -Z)
    from scipy.ndimage import gaussian_filter1d as gf
    for i, b in enumerate(js):
        end = np.array(FIG.get('ends', {}).get(b) or (H(js[i + 1]) if i + 1 < len(js) else H(b) + V(0, 0, -.6))); r = nrm(end - H(b)); L = np.linalg.norm(end - H(b)); q_ = H(b) - H(prev); T[:, I(b)] = T[:, I(prev)] + np.einsum('nij,j->ni', R[:, I(prev)], q_)
        g = g0.copy(); side = out * g[:, 0]; lo = np.full(n, .04) if least is None else np.clip(np.tan(np.radians(np.clip(least + 24, 2, 80))), .04, 3) ; g[:, 1] = np.clip(g[:, 1], -.9, .9); g = g + .45 * r; g[:, 2] = np.minimum(g[:, 2], -.25); g[:, 0] = out * np.maximum(out * g[:, 0], lo * -g[:, 2]); d = np.einsum('nij,nj->ni', P, nrm(g)); d = nrm(gf(d, 2.2, axis=0, mode='nearest'))
        z = (.03 - T[:, I(b), 2]) / L; low = d[:, 2] < z; zz = np.clip(np.where(low, z, d[:, 2]), -1, .95); f = np.sqrt(np.maximum(1 - zz ** 2, 0) / np.maximum(d[:, 0] ** 2 + d[:, 1] ** 2, 1e-6)); d = np.stack([d[:, 0] * f, d[:, 1] * f, zz], 1)
        l = nrm(np.einsum('nji,nj->ni', P, d)); ax = np.cross(np.broadcast_to(r, l.shape), l); s_ = np.linalg.norm(ax, axis=1); an = np.arctan2(s_, l @ r); Q = P @ Ro.from_rotvec(ax / np.maximum(s_, 1e-6)[:, None] * an[:, None]).as_matrix()
        hw = FIG.get('width', .3); av = np.maximum(T[:, I(b), 2] + d[:, 2] * L - .02, .01) / hw; y = Q[:, :, 1]; dy = np.cross(d, y); th_ = np.radians(np.arange(-90, 91, 3)); yz = y[:, 2:3] * np.cos(th_) + dy[:, 2:3] * np.sin(th_); bad = np.maximum(np.abs(yz) - av[:, None], 0) * 50 + np.abs(th_); t_ = gf(th_[bad.argmin(1)], 1.5, mode='nearest'); Q = Ro.from_rotvec(d * t_[:, None]).as_matrix() @ Q   # a cloth too wide for its height lies down flat
        D_ = Ro.from_matrix(Q) * Ro.from_matrix(R[:, I(b)]).inv(); R[:, I(b)] = (Ro.from_rotvec(D_.as_rotvec() * w[:, None]) * Ro.from_matrix(R[:, I(b)])).as_matrix(); prev = b
def kneecalm(ax, kn, lim=32.):
    """knee direction round the line hip to foot: where it would flip within one picture, it turns over several"""
    x = ax / np.linalg.norm(ax, axis=1, keepdims=True); f = lambda v, a: (lambda w: w / max(np.linalg.norm(w), 1e-9))(v - a * (v @ a)); t = np.array([f(k, a) for k, a in zip(kn, x)]); n = len(t)
    ang = lambda a, b, z: np.degrees(np.arctan2(np.cross(a, b) @ z, a @ b)); mv = lambda i, j: f(Ro.align_vectors(x[j:j + 1], x[i:i + 1])[0].apply(t[i]), x[j])
    if max(abs(ang(mv(i, i + 1), t[i + 1], x[i + 1])) for i in range(n - 1)) < 70: return kn
    loop = np.linalg.norm(t[0] - t[-1]) < .05 and np.linalg.norm(x[0] - x[-1]) < .02
    def walk(o, order, b):
        for j0, j in zip(order[:-1], order[1:]):
            b = f(Ro.align_vectors(x[j:j + 1], x[j0:j0 + 1])[0].apply(b), x[j]); d = ang(b, o[j], x[j]); b = Ro.from_rotvec(np.radians(np.clip(d, -lim, lim)) * x[j]).apply(b); r[j] = b
        return b
    r = t.copy(); q = list(range(n)); b = walk(t, q, t[0])
    if loop: r[0] = b; walk(t, q, b); r[0] = r[-1]
    return r
CLIP = ['']; R_x = lambda r: r.apply(np.array([1., 0, 0]))
def stand(name, n, loop):
    """how much of the tall stance (chest, head) each picture gets"""
    o = np.ones(n)
    if name.startswith(('run', 'panic')): return 0 * o, .6 * o
    if name.startswith(('brace', 'awe')): return 0 * o, 0 * o
    if name.startswith(('idle', 'ready', 'walk', 'hit', 'block')) or loop: return o, o
    e = np.minimum(np.arange(n), n - 1 - np.arange(n)) / 9.; e = np.clip(1 - e, 0, 1); e = e * e * (3 - 2 * e); return e, .45 + .55 * e
def solve(p, loop=False, speed=0., weight=1., cloth=1., hang=1.):
    if 'on2' in p and '_fit' not in p:      # where the second hand cannot reach the shaft, the first one brings it closer
        from scipy.ndimage import gaussian_filter1d as gf0; p = {**p, '_fit': 1}
        for _ in range(4):
            solve(p, loop, speed, weight, cloth, hang); e_ = GAP[1]; e_ = np.where(np.abs(gf0(e_, 2., axis=0, mode='wrap' if loop else 'nearest')) > np.abs(e_), gf0(e_, 2., axis=0, mode='wrap' if loop else 'nearest'), e_); p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply(e_ * .9))
    n = len(p['hip']); q = {k: Ro.from_quat(p[k]) for k in ROT}; R = np.tile(np.eye(3), (n, NB, 1, 1)); T = np.zeros((n, NB, 3)); m = lambda r: r.as_matrix(); ap = lambda M, v: np.einsum('nij,j->ni', M, v)
    wrap = lambda f, z, r, k: Ro.from_rotvec(lag(r, f, z, loop).as_rotvec() * k * weight)
    if weight and FIG.get('look'): lk = FIG['look']; q['nkR'] = q['nkR'] * pitch(-.6 * lk); q['hdR'] = q['hdR'] * pitch(-lk)      # carries the head higher, the camera looks from above
    if weight and FIG.get('gerade'):      # stands taller: chest up and the face towards the camera above; blows keep their bow and only start and end tall
        c_, h_ = FIG['gerade']; wc, wh = stand(CLIP[0], n, loop); bow = np.degrees(np.arcsin(np.clip(-R_x(q['chR'])[:, 2], -1, 1))); c_ = c_ * wc * np.clip(bow / 22 + .25, .25, 1.35); h_ = h_ * wh; tilt = lambda k_, a: q[k_] * pitch(-a); q['hipR'] = tilt('hipR', c_ * .25); q['spR'] = tilt('spR', c_ * .6); q['chR'] = tilt('chR', c_); q['nkR'] = tilt('nkR', c_ * .7 + h_ * .6); q['hdR'] = tilt('hdR', h_)
    if weight: q['nkR'] = wrap(3.6, .6, q['nkR'], .5) * q['nkR']; q['hdR'] = wrap(3.6, .55, q['hdR'], .5) * q['hdR']
    def put(b, a, r): R[:, I(b)] = r; T[:, I(b)] = T[:, I(a)] + ap(R[:, I(a)], H(b) - H(a))
    h = I('hips'); R[:, h] = m(q['hipR']); T[:, h] = H('hips') + p['hip']; put('spine', 'hips', m(q['spR'])); put('chest', 'spine', m(q['chR'])); put('neck', 'chest', m(q['nkR'])); put('head', 'neck', m(q['hdR'])); jaw = np.clip(spring(p['mis'][:, 0], 6., .5, loop) if weight else p['mis'][:, 0], 0, 40); put('jaw', 'head', R[:, I('head')] @ m(pitch(jaw)))
    # flesh and cloth: belly bounces, the cape pulls behind and slaps, the loincloth swings
    acc = lambda x: (lambda y: np.clip(np.gradient(np.gradient(y, axis=0), axis=0) * FPS * FPS, -30, 30)[n - 1:2 * n - 1] if loop else np.clip(np.gradient(np.gradient(y, axis=0), axis=0) * FPS * FPS, -30, 30))(np.concatenate([x[:-1], x[:-1], x]) if loop else x)
    a = acc(p['hip']); put('belly', 'spine', R[:, I('spine')]); T[:, I('belly')] += np.stack([0 * a[:, 0], -.0015 * spring(a[:, 1], 4, .25, loop), -.0028 * spring(a[:, 2], 4.2, .22, loop)], 1) * cloth
    ca = acc(T[:, I('chest')]); lg = lag(q['chR'], 2.4, .32, loop).as_rotvec(); loc = q['chR'].inv().apply(lg); dn = q['chR'].inv().apply(np.tile(-Z, (n, 1))); w = 5.5 * speed
    sA = spring(.35 * ca[:, 2] + .55 * ca[:, 0], 2.6, .3, loop); A = np.clip(np.degrees(loc[:, 1]) * .7 + w * .45 + sA, -8, 30) * cloth; B = np.clip(np.degrees(loc[:, 1]) * .9 + w + 1.3 * sA + np.clip(np.degrees(np.arcsin(np.clip(-dn[:, 0], -1, 1))) * .5, -10, 26), -10, 48) * cloth; S = np.clip(np.degrees(loc[:, 0]) * .9, -18, 18) * cloth; Yw = np.clip(np.degrees(loc[:, 2]) * .5, -14, 14) * cloth
    put('capeA', 'chest', R[:, I('chest')] @ m(yaw(Yw * .4) * roll(S * .4) * pitch(A * .5))); put('capeB', 'capeA', R[:, I('capeA')] @ m(yaw(Yw) * roll(S) * pitch(B)))
    c = I('chest'); C = R[:, c]; hd = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True); cf = p['mis'][:, 2]; F = hd * Ro.from_rotvec((hd.inv() * q['chR']).as_rotvec() * cf[:, None])
    axw = F * q['ax']; shw = F * q['sh']
    if weight: axw = wrap(5.5, .5, axw, .45) * axw; shw = wrap(3.8, .45, shw, .7) * shw
    def limb(up, lo, en, A_, tgt, bend):
        if up == 'armR' and FIG.get('clear') and not loop and len(tgt) > 20:      # a hand never goes through its own shoulder, it passes in front and above
            q_ = np.einsum('nji,nj->ni', R[:, I('chest')], tgt - A_); r_ = FIG['clear']; u_ = nrm(q_ * V(0, 1, 1) * .35 + V(0, .05 * (1 if up[3] == 'R' else -1), .22)); al = (q_ * V(0, 1, 1) * u_).sum(1); le = np.linalg.norm(q_, axis=1); ne = np.maximum(r_ * r_ - le ** 2, 0); push = -al + np.sqrt(al ** 2 + ne); from scipy.ndimage import gaussian_filter1d as gf_; push = np.maximum(push, gf_(push, 1.6, mode='wrap' if loop else 'nearest')); tgt = tgt + np.einsum('nij,nj->ni', R[:, I('chest')], u_ * push[:, None])
        if up[:3] == 'arm' and not loop and len(tgt) > 12: bend = calm(nrm(tgt - A_), np.broadcast_to(nrm(bend), tgt.shape))
        ru, rl = H(lo) - H(up), H(en) - H(lo); rs = H(lo) - (H(up) + H(en)) / 2; K, E_, s = two_bone(A_, tgt, np.linalg.norm(ru), np.linalg.norm(rl), bend); s_ = np.cross(E_ - A_, np.broadcast_to(s, A_.shape)); rs = np.cross(ru + rl, rs); R[:, I(up)] = frame(K - A_, s_) @ frame(ru, rs).T; R[:, I(lo)] = frame(E_ - K, s_) @ frame(rl, rs).T;   # hinge axis of elbow and knee
        T[:, I(up)] = A_; T[:, I(lo)] = K; T[:, I(en)] = E_; return K, E_
    for s in ('RL' if 'on2' in p else 'LR'):      # on2, s2: the left hand holds the right hand's shaft s2 metres before it
        sd = 1 if s == 'L' else -1; hp = p['h' + s]; el = np.clip(hp[:, 2] / .5, 0, 1); A_ = T[:, c] + ap(C, H('arm' + s) - H('chest')) + F.apply(np.stack([.05 * np.clip(hp[:, 0], -.6, .8), 0 * el, .05 * el], 1))   # the shoulder follows the reach
        t = A_ + F.apply(hp); K, E_ = limb('arm' + s, 'fore' + s, 'hand' + s, A_, t, F.apply(p['e' + s])); W = m(axw) @ AX0.T if s == 'R' else m(shw) @ SH0.T; f = I('fore' + s)
        ax = nrm(H('hand' + s) - H('fore' + s)); W = regrip(R[:, f], W, m(axw)[:, :, 0], ax, loop) if s == 'R' and weight and FIG.get('regrip', 1) else regrip(R[:, f], W, m(shw)[:, :, 0], ax, loop, FIG.get('edgesL')) if weight and FIG.get('twin') else W; rel = Ro.from_matrix(np.swapaxes(R[:, f], 1, 2) @ W).as_quat(); ax = nrm(H('hand' + s) - H('fore' + s)); tw = 2 * np.arctan2(rel[:, :3] @ ax, rel[:, 3]); tw = (tw + np.pi) % (2 * np.pi) - np.pi; TW[s] = np.degrees(np.abs(tw).max()); R[:, f] = R[:, f] @ m(Ro.from_rotvec(ax * (.5 * tw * ease((np.pi - np.abs(tw)) / 1.3))[:, None]))   # half of the wrist's twist goes into the forearm
        if s == 'L' and 'on2' in p:
            on = np.broadcast_to(np.asarray(p['on2'], float), n)[:, None]; W0 = W; WR = R[:, I('itemR')]; d_ = ap(WR, nrm(V(*FIG['blade']))); g0 = T[:, I('itemR')] + d_ * np.broadcast_to(np.asarray(p['s2'], float), n)[:, None]
            for _ in range(4):
                W1 = regrip(R[:, f], WR.copy(), d_, ax, loop, 0); w_ = (Ro.from_matrix(W1) * Ro.from_matrix(W0).inv()).as_rotvec(); W = (Ro.from_rotvec(w_ * on) * Ro.from_matrix(W0)).as_matrix(); limb('armL', 'foreL', 'handL', A_, t * (1 - on) + (g0 - ap(W1, H('itemL') - H('handL'))) * on, F.apply(p['eL']))
            GAP[1] = (T[:, I('handL')] + ap(W, H('itemL') - H('handL')) - g0) * on; GAP[0] = float((np.linalg.norm(T[:, I('handL')] + ap(W, H('itemL') - H('handL')) - g0, axis=1) * (on[:, 0] > .98)).max()); rel = Ro.from_matrix(np.swapaxes(R[:, f], 1, 2) @ W).as_quat(); tw = 2 * np.arctan2(rel[:, :3] @ ax, rel[:, 3]); tw = (tw + np.pi) % (2 * np.pi) - np.pi; TW[s] = np.degrees(np.abs(tw).max()); R[:, f] = R[:, f] @ m(Ro.from_rotvec(ax * (.5 * tw * ease((np.pi - np.abs(tw)) / 1.3))[:, None]))
        for b in ('hand', 'item', 'claw'): R[:, I(b + s)] = W
        T[:, I('item' + s)] = T[:, I('hand' + s)] + ap(W, H('item' + s) - H('hand' + s)); T[:, I('claw' + s)] = T[:, I('hand' + s)] + ap(W, H('claw' + s) - H('hand' + s))
        g, fr, tr = ankle(s, p['f' + s]); A_ = T[:, h] + ap(R[:, h], H('thigh' + s) - H('hips')); fy = Ro.from_euler('Z', p['f' + s][:, 3:4], degrees=True); kn = fy.apply(np.tile(V(1, .22 * sd, 0), (n, 1))) * .75 + q['hipR'].apply(np.tile(V(1, .45 * sd, .0), (n, 1))) * .5
        need = np.linalg.norm(g - A_, axis=1); MISS[s] = max(0, need.max() - np.linalg.norm(H('shin' + s) - H('thigh' + s)) - np.linalg.norm(H('foot' + s) - H('shin' + s))); limb('thigh' + s, 'shin' + s, 'foot' + s, A_, g, kneecalm(g - A_, kn)); R[:, I('foot' + s)] = m(fr); R[:, I('toes' + s)] = m(tr); T[:, I('toes' + s)] = T[:, I('foot' + s)] + ap(m(fr), H('toes' + s) - H('foot' + s))
    th = {s: nrm(T[:, I('shin' + s)] - T[:, I('thigh' + s)]) for s in 'LR'}; Rh = q['hipR'].inv(); ang = {s: np.degrees(np.arctan2(Rh.apply(th[s])[:, 0], -Rh.apply(th[s])[:, 2])) - 24 for s in 'LR'}; tilt = q['hipR'].as_euler('ZYX', degrees=True); fw = np.maximum(ang['L'], ang['R']); bk = np.minimum(ang['L'], ang['R'])
    a = acc(p['hip']); f_ = spring(np.clip(fw * .35, 0, 50) - hang * tilt[:, 1] * .4 - 3 * speed - .6 * a[:, 0], 2.4, .28, loop); b_ = spring(np.clip(bk * .45, -45, 5) - hang * tilt[:, 1] * .6 - 6 * speed - .6 * a[:, 0], 2.0, .25, loop); l_ = spring(-hang * tilt[:, 2] * .8 + 1.4 * a[:, 1], 1.9, .28, loop)
    for b, v, lo, hi in (('skirtF', f_, -12, 60), ('skirtB', b_, -60, 14)): put(b, 'hips', R[:, h] @ m(roll(np.clip(l_, -22, 22) * cloth) * pitch(-np.clip(v, lo, hi) * cloth)))
    if FIG.get('beast'):      # tail and ears: the tail swings against the chest and rises as a counterweight, the ears flick and lie flat when he screams
        cy_ = q['chR'].as_euler('ZYX', degrees=True); hy_ = q['hipR'].as_euler('ZYX', degrees=True); tw = spring(-.7 * (cy_[:, 0] - hy_[:, 0]) - 14 * a[:, 1] / 9.81, 1.7, .3, loop) * max(cloth, .3); tu = spring(np.clip(.55 * cy_[:, 1] + 9 * speed ** .8 - 8 * a[:, 2] / 9.81, -25, 60), 1.9, .35, loop) * max(cloth, .3); sw = noise(n, 9, n, (2, 3)) * cloth
        put('tail1', 'hips', R[:, h] @ m(yaw(np.clip(tw, -45, 45) * .5 + sw * .5) * pitch(tu * .7))); put('tail2', 'tail1', R[:, I('tail1')] @ m(yaw(np.clip(tw, -45, 45) * .8 + sw) * pitch(tu * .5)))
        fk = ticks(n, 1, n + 5, 17) if n > 40 else np.zeros(n); lie = np.clip(jaw - 14, 0, 24) * 1.5
        for s, d_ in (('L', 1), ('R', -1)): put('ear' + s, 'head', R[:, I('head')] @ m(pitch(-lie + 14 * fk * d_) * yaw(d_ * (lie * .5 + 16 * fk))))
    if FIG.get('drape') and cloth < 1 and n > 2:
        if FIG.get('beast'): drape(R, T, 'hips', -1, ('tail1', 'tail2'), None)
        for a_ in (('chest', -1, ('capeA', 'capeB'), None), ('hips', 1, ('skirtF',), bk - 12 if FIG.get('beast') else fw), ('hips', -1, ('skirtB',), None)): drape(R, T, *a_)
    for c_ in (FIG.get('chains', []) if n > 2 else []): hanging(c_, R, T, loop)
    for f_x in EXTRA: f_x(R, T, p, loop, weight)
    if 'spin' in p: S_ = Ro.from_euler('Z', np.asarray(p['spin'], float)[:, None], degrees=True).as_matrix(); R = np.einsum('nij,nbjk->nbik', S_, R); T = np.einsum('nij,nbj->nbi', S_, T)      # the whole figure turns on the spot
    M = np.zeros((n, NB, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD)
    if loop: M[-1] = M[0]
    return M
EXTRA = []      # loose parts of single figures: f(R, T, p, loop, weight)
TW = {}; GAP = [0., 0.]; MISS = {}; HANG = [x for c in FIG.get('chains', []) for x in c['joints']] + (['tail1', 'tail2'] if FIG.get('beast') else [])

if len(MESH['v']): _mv = np.array(MESH['v']); _dj = _mv[:, 3:7].astype(int)[np.arange(len(_mv)), _mv[:, 7:].argmax(1)]; _sel = np.flatnonzero(~np.isin(_dj, [I(x) for x in ('skirtF', 'skirtB', 'capeA', 'capeB') + tuple(HANG)]))[::max(1, len(_mv) // 1500)]; _mv = _mv[_sel]; _dj = _dj[_sel]
def settle(p, name, stiff=1., it=70):
    """a dead body really lies: finds the pose near p with the lowest weight that does not go through the floor (kept in lie_<name>.npz)"""
    import hashlib; from scipy.optimize import minimize
    key = hashlib.md5(repr(sorted((k, np.round(v, 5).tolist()) for k, v in p.items())).encode()).hexdigest() + f'{stiff} {it}'; fn = f"{D}/lie_{os.environ['FIG']}_{name}.npz"
    if os.path.exists(fn):
        z = np.load(fn)
        if str(z['key']) == key: return {k: z[k] for k in p}
    v = _mv[:, :3][:, [2, 0, 1]]; J = _mv[:, 3:7].astype(int); W = _mv[:, 7:]; mass = np.where(np.isin(_dj, [I('itemL'), I('itemR')]), .6, 1.) / len(v)
    rot = ('hipR', 'chR', 'hdR', 'ax', 'sh'); rs = (.5, .5, .5, .8, .8); lim = np.r_[[.6] * 3, np.repeat([.35, .35, .5, .9, .9], 3), [.25] * 6, [.15, .15, .15, .25, .7] * 2]
    def make(x):
        x = x * lim; o = dict(p); o['hip'] = p['hip'] + x[:3] * [.2, .2, 1]
        for i, k in enumerate(rot): o[k] = (Ro.from_rotvec(x[3 + 3 * i:6 + 3 * i]) * Ro.from_quat(p[k])).as_quat()
        o['spR'] = (Ro.from_rotvec((x[3:6] + x[6:9]) / 2) * Ro.from_quat(p['spR'])).as_quat(); o['nkR'] = (Ro.from_rotvec((x[6:9] + x[9:12]) / 2) * Ro.from_quat(p['nkR'])).as_quat(); o['hL'] = p['hL'] + x[18:21]; o['hR'] = p['hR'] + x[21:24]
        for s, i in (('fL', 24), ('fR', 29)): d = x[i:i + 5].copy(); d[3:] *= 57.3; o[s] = p[s] + d
        return o
    def cost(x):
        M = solve(hold(make(x), 2), weight=0., cloth=0., hang=0.)[0]; z = sum(W[:, k] * (np.einsum('vj,vj->v', M[J[:, k], 2, :3], v) + M[J[:, k], 2, 3]) for k in range(4)); pen = np.minimum(z - .005, 0)
        return (mass * z).sum() * 6 + 900 * (mass * pen ** 2).sum() + 12 * (np.sort(pen)[:6] ** 2).sum() + .020 * stiff * (x ** 2).sum()
    r = minimize(cost, np.zeros(34), method='L-BFGS-B', options=dict(maxiter=it, maxfun=20000)); o = make(r.x); print(f'      settle {name}: {cost(np.zeros(34)):.2f} -> {r.fun:.2f}, {r.nit} steps, largest change {np.abs(r.x).max():.2f}'); np.savez(fn, key=key, **o); return o
# ------------------------------------------------ building blocks for the movements
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
def leg(n, ph, a, duty, lift, x0, y, yw, strike=-14, off=48):
    """one foot over the loop: planted and carried back by the ground, rolled off over the toes, thrown forward"""
    u = (np.arange(n) / (n - 1) + ph) % 1.; f = np.zeros((n, 5)); st = u < duty; s = np.where(st, u / duty, 0); w = np.where(st, 0, (u - duty) / (1 - duty)); f[:, 0] = x0 + np.where(st, a - 2 * a * s, -a + 2 * a * (w * .35 + .65 * ease(w * 1.02))); f[:, 1] = y * (1 + .08 * np.sin(np.pi * w)); f[:, 2] = lift * np.sin(np.pi * np.clip(w, 0, 1) ** .8) * (~st); f[:, 3] = yw
    f[:, 4] = np.where(st, strike * (1 - ease(s / .18)) + off * ease((s - .55) / .45), off + (strike - off) * ease(w * 1.15)); return f
def gait(base, n, a, duty, lift, x0, ph=(0, .5), dy=.33, yw=(12, -14), **k): p = hold(base, n); p['fL'] = leg(n, ph[0], a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, ph[1], a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
def step(p, s, a, b, h=.12, tilt=16):
    n = len(p['hip']); m = (a + b) / 2; k = bump(n, a, m, m, b); f = p['f' + s].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 2, a + (b - a) * .3, a + (b - a) * .35, b - 1); p = dict(p); p['f' + s] = f; return p
def thud(p, i, z=.035, x=0., tw=0., len_=14):
    """the weapon meets something: the whole beast shudders"""
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 3.2) * np.sin(t * 1.55) * (np.arange(n) >= i); return turn(shift(p, hip=col(-x * r, 0, z * r), hR=col(-.03 * r, 0, .05 * r)), body=pitch(-4 * r) * yaw(tw * r), head=pitch(5 * r))
def recoil(n, peak, f=2.4, z=.35): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
def ticks(n, amp, seed, every=9, quick=3, loop=True):
    """dead sinews: holds still, then snaps to another place within a few pictures and holds again"""
    r = np.random.default_rng(seed); t = [0]
    while t[-1] < n - 1: t.append(t[-1] + int(r.uniform(.55, 1.6) * every) + quick)
    t = [x for x in t[1:] if x < n - quick - 2]; v = r.normal(size=len(t) + 1); v -= v.mean(); y = np.full(n, v[0] if loop else 0.)
    for a, b, c in zip(t, v, v[1:]): y += (c - b) * np.clip((np.arange(n) - a) / quick, 0, 1)
    if loop: y = y + (y[0] - y[-1]) * np.clip((np.arange(n) - (n - 1 - quick)) / quick, 0, 1)
    return amp * np.clip(y, -1.8, 1.8)
def loose(p0, n, seed):
    """limp body in the water: arms and legs drift behind the turning trunk"""
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(p0, n)
    p = shift(p, hR=col(w(.20, 3.4), w(.08, 4), w(.30, 5)), hL=col(w(.18, 0), w(.08, 1), w(.30, 2)), fL=col(w(.30, 1), w(.06, 2), w(.14, 3), 0 * u, w(18, 1)), fR=col(w(.30, 4.2), w(.06, 0), w(.14, 6), 0 * u, w(18, 4)), mis=col(w(8, 2, 2), 0, 0)); p['ax'] = (Ro.from_quat(p['ax']) * pitch(w(30, 2)) * yaw(w(24, 3))).as_quat(); return turn(p, body=pitch(w(18, 0)) * yaw(w(14, 2)) * roll(w(10, 3)), head=pitch(w(20, 5)) * roll(w(22, 1)))
def _call(name): return _one(name)
def write(want=()):
    """computes the clips and writes out/<FIG>.json + .bin"""
    import clips as K; m = np.array(MESH['v']); K._V, K._J, K._W = m[:, :3], m[:, 3:7].astype(int), m[:, 7:]; K._dom = K._J[np.arange(len(m)), K._W.argmax(1)]; K.I, K.H = I, H; K.HANGING = tuple(HANG)
    G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); fig = os.environ['FIG'] + os.environ.get('SUF', ''); js = dict(fps=FPS, joints=OUTN, names=NAMES[:OUTN], clips=[]); data = []; at = 0; os.makedirs(D + '/out', exist_ok=True)
    global _one
    def _one(name):
        CLIP[0] = name; fn, loop, meta = C[name]; p, e = fn(); e = {**meta, **e}; SPEED[0] = e.get('speed', 0); air = e.pop('air', 0); dead = name.startswith('death'); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else 1., .35 if dead else 1., 0. if dead else 1.); assert np.isfinite(M).all(), name
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .2))
        print(f"      {name}: wrist twist L {TW['L']:.0f} R {TW['R']:.0f}, blade turned {GRIP[0]:.0f}..{GRIP[1]:.0f}, leg too short by {max(MISS.values()) * 100:.0f} cm, second hand off by {GAP[0] * 100:.0f} cm"); R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T
        T00 = T.copy()
        if name.startswith('swept'): pass
        elif air: z = K.lowest(R, T, ~np.isin(K._dom, [I(x) for x in ('itemL', 'itemR', 'skirtF', 'skirtB', 'handR', 'foreR', *[x for x in NAMES if x[:3] == 'net'])])); T = T.copy(); T[..., 1] += np.maximum(.004 - z, 0)[:, None]
        else: T = K.ground('run' if name[:3] in ('run', 'pan') else 'dead' if dead else name, R, T, loop)
        if FIG.get('chains') and not name.startswith('swept'):      # once more on the real floor
            M = M.copy(); M[..., 2, 3] += (T - T00)[..., 1]; Rk = M[..., :3].copy(); Tk = M[..., 3] + np.einsum('njab,jb->nja', Rk, HEAD[:Rk.shape[1]]); dead and lay(Rk, Tk); [hanging(c_, Rk, Tk, loop) for c_ in FIG['chains']]; Tk = Tk - np.einsum('njab,jb->nja', Rk, HEAD[:Rk.shape[1]]); R = G @ Rk @ G.T; T = Tk @ G.T
        name.startswith('swept') or K.items(name, R, T, loop); return np.concatenate([R, T[..., None]], -1)[:, :OUTN].astype('<f4'), dict(name=name, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as pool:   # four clips at a time, order kept
        for d_, c_ in pool.imap(_call, [x for x in C if not want or x in want]): data.append(d_); js['clips'].append({'name': c_.pop('name'), 'start': at, **c_}); at += len(d_)
    np.concatenate(data).tofile(f'{D}/out/{fig}.bin'); json.dump(js, open(f'{D}/out/{fig}.json', 'w'), indent=1); print(at, 'pictures', round(at / FPS, 1), 's'); print([(c['name'], c['frames'], c.get('speed')) for c in js['clips'] if c.get('speed')])
