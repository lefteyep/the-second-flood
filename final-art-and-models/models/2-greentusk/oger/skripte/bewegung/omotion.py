"""Movement engine for the orc warrior (30 joints). Movements are built from his own key poses, nothing comes from the Footman.
Kit space: metres, Z up, he looks along +X, his left is +Y. A pose is a dict of numbers, a performance the same with one row per picture."""
import json, os, sys, numpy as np
sys.path.insert(1, '/root/gb')
from motion import tumble, tremble, Ro, V, nrm, frame, two_bone, spring, lag, ease, ramp, bump, curve, yaw, pitch, roll, FPS, PchipInterpolator
D = os.path.dirname(os.path.abspath(__file__)); NAMES = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR neck toesL toesR clawL clawR belly'.split(); I = NAMES.index
MESH = json.load(open(D + '/mesh.json')); _ib = np.array(MESH['ib']).reshape(-1, 4, 4); HEAD = -_ib[:, 3, :3][:, [2, 0, 1]]; H = lambda n: HEAD[I(n)]; NB = 30
X, Y, Z = np.eye(3); AX0 = frame(X, -Z); SH0 = frame(-Z, X)   # rest: haft ahead, edge down; shield front down, its top ahead
E = lambda y=0, p=0, r=0: Ro.from_euler('ZYX', [y, p, r], degrees=True).as_quat()
ROT = ('hipR', 'spR', 'chR', 'nkR', 'hdR', 'ax', 'sh'); POS = ('hip', 'hL', 'hR', 'eL', 'eR', 'fL', 'fR', 'mis', 'gr')
def axe(h, e): return Ro.from_matrix(frame(V(*h), V(*e))).as_quat()
def shield(face, up=(0, 0, 1)): return Ro.from_matrix(frame(V(*face), V(*up))).as_quat()
def pose(hip=(0, 0, 0), hy=0, hp=0, hr=0, cy=0, cp=0, cr=0, nk=None, head=(0, 0, 0), jaw=0, hR=(.12, -.42, .40), eR=(-.2, -1, -.5), ax=((.35, .12, .93), (.93, 0, -.35)), hL=(.58, .10, -.30), eL=(-.3, 1, -.8), sh=((1, .30, .05), (0, 0, 1)), fL=(.32, .48, 0, 20, 0), fR=(-.32, -.52, 0, -40, 0), cf=0, gr=(0, -.45, 0)):
    """hip: pelvis moved; h*: pelvis turn, c*: chest turn (yaw, pitch + = bow, roll), head: world turn; hand positions from the shoulder in the chest's heading; f*: ball of the foot x, y, height, turn, heel lift; cf 1: arms belong to the whole chest turn (lying)"""
    nk = nk or (cy * .5 + head[0] * .5, cp * .55 + head[1] * .45, cr * .5 + head[2] * .5)
    return dict(hip=V(*hip), hipR=E(hy, hp, hr), spR=E(hy * .5 + cy * .5, hp * .4 + cp * .6, hr * .5 + cr * .5), chR=E(cy, cp, cr), nkR=E(*nk), hdR=E(*head), ax=axe(*ax), sh=shield(*sh), hL=V(*hL), hR=V(*hR), eL=nrm(V(*eL)), eR=nrm(V(*eR)), fL=V(*fL), fR=V(*fR), mis=V(jaw, cy, cf), gr=V(*gr))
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
    r = Ro.from_euler('ZY', f[:, 3:5], degrees=True); ft, to = H('foot' + s), H('toes' + s); piv = V(to[0], to[1], 0); heel = V(ft[0] - .17, ft[1], 0); y = Ro.from_euler('Z', f[:, 3:4], degrees=True); p = np.stack([f[:, 0], f[:, 1], f[:, 2]], 1); up = f[:, 4] < 0
    a = p + r.apply(ft - piv); b = p + y.apply(heel - piv) + r.apply(ft - heel); return np.where(up[:, None], b, a), r, Ro.from_euler('ZY', np.stack([f[:, 3], np.where(up, f[:, 4], np.maximum(0, f[:, 4] - 55))], 1), degrees=True)
def calm(d, bend, sig=2.2):
    """elbow direction without sudden flips: its angle around the line shoulder-hand is measured in a frame carried along with that line, then smoothed"""
    from scipy.ndimage import gaussian_filter1d as gf
    n = len(d); s = nrm(bend - (bend * d).sum(1, keepdims=True) * d); r = np.zeros_like(d); r[0] = s[0]
    for i in range(1, n):
        c = np.cross(d[i - 1], d[i]); k = np.linalg.norm(c); r[i] = Ro.from_rotvec(c / max(k, 1e-9) * np.arctan2(k, d[i - 1] @ d[i])).apply(r[i - 1]) if k > 1e-9 else r[i - 1]; r[i] = nrm(r[i] - (r[i] @ d[i]) * d[i])
    q = np.cross(d, r); f = np.unwrap(np.arctan2((s * q).sum(1), (s * r).sum(1))); g = gf(f, sig, mode='nearest'); w = np.minimum(np.arange(n), np.arange(n)[::-1]); w = ease(w / 5.); f = f * (1 - w) + g * w; return r * np.cos(f)[:, None] + q * np.sin(f)[:, None]
GREIF = {}
def slerp2(A, B, w): a = Ro.from_matrix(A); return a * Ro.from_rotvec((a.inv() * Ro.from_matrix(B)).as_rotvec() * w[:, None])
def solve(p, loop=False, speed=0., weight=1., cloth=1., hang=1.):
    n = len(p['hip']); q = {k: Ro.from_quat(p[k]) for k in ROT}; R = np.tile(np.eye(3), (n, NB, 1, 1)); T = np.zeros((n, NB, 3)); m = lambda r: r.as_matrix(); ap = lambda M, v: np.einsum('nij,j->ni', M, v)
    wrap = lambda f, z, r, k: Ro.from_rotvec(lag(r, f, z, loop).as_rotvec() * k * weight)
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
        if up[:3] == 'arm' and not loop and len(tgt) > 12: bend = calm(nrm(tgt - A_), np.broadcast_to(nrm(bend), tgt.shape))
        ru, rl = H(lo) - H(up), H(en) - H(lo); rs = H(lo) - (H(up) + H(en)) / 2; K, E_, s = two_bone(A_, tgt, np.linalg.norm(ru), np.linalg.norm(rl), bend); s_ = np.cross(E_ - A_, np.broadcast_to(s, A_.shape)); rs = np.cross(ru + rl, rs); R[:, I(up)] = frame(K - A_, s_) @ frame(ru, rs).T; R[:, I(lo)] = frame(E_ - K, s_) @ frame(rl, rs).T;   # hinge axis of elbow and knee
        T[:, I(up)] = A_; T[:, I(lo)] = K; T[:, I(en)] = E_; return K, E_
    for s in 'RL':
        sd = 1 if s == 'L' else -1; hp = p['h' + s]; el = np.clip(hp[:, 2] / .5, 0, 1); A_ = T[:, c] + ap(C, H('arm' + s) - H('chest')) + F.apply(np.stack([.05 * np.clip(hp[:, 0], -.6, .8), 0 * el, .05 * el], 1))   # the shoulder follows the reach
        t = A_ + F.apply(hp)
        if s == 'L':      # second hand on the haft: gr = weight, metres along the haft from the right hand (minus = towards the butt), turn around the haft
            wg = np.clip(p['gr'][:, 0], 0, 1); WR = R[:, I('handR')]; GL = WR @ m(roll(p['gr'][:, 2])); pt = T[:, I('itemR')] + ap(WR, X) * p['gr'][:, 1:2]; tg = pt - ap(GL, H('itemL') - H('handL')); GREIF['miss'] = float((np.maximum(np.linalg.norm(tg - A_, axis=1) - np.linalg.norm(H('foreL') - H('armL')) - np.linalg.norm(H('handL') - H('foreL')), 0) * (wg > .9)).max()); t = t * (1 - wg)[:, None] + tg * wg[:, None]
        K, E_ = limb('arm' + s, 'fore' + s, 'hand' + s, A_, t, F.apply(p['e' + s])); f = I('fore' + s); W = m(axw) @ AX0.T if s == 'R' else m(slerp2(R[:, f] @ m(pitch(np.full(n, 6.))), GL, wg))      # Gorrak's left hand is free: it follows the forearm
        rel = Ro.from_matrix(np.swapaxes(R[:, f], 1, 2) @ W).as_quat(); ax = nrm(H('hand' + s) - H('fore' + s)); tw = 2 * np.arctan2(rel[:, :3] @ ax, rel[:, 3]); tw = (tw + np.pi) % (2 * np.pi) - np.pi; TW[s] = np.degrees(np.abs(tw).max()); R[:, f] = R[:, f] @ m(Ro.from_rotvec(ax * (.5 * tw * ease((np.pi - np.abs(tw)) / 1.3))[:, None]))   # half of the wrist's twist goes into the forearm
        for b in ('hand', 'item', 'claw'): R[:, I(b + s)] = W
        T[:, I('item' + s)] = T[:, I('hand' + s)] + ap(W, H('item' + s) - H('hand' + s)); T[:, I('claw' + s)] = T[:, I('hand' + s)] + ap(W, H('claw' + s) - H('hand' + s))
        g, fr, tr = ankle(s, p['f' + s]); A_ = T[:, h] + ap(R[:, h], H('thigh' + s) - H('hips')); fy = Ro.from_euler('Z', p['f' + s][:, 3:4], degrees=True); kn = fy.apply(np.tile(V(1, .22 * sd, 0), (n, 1))) * .75 + q['hipR'].apply(np.tile(V(1, .45 * sd, .0), (n, 1))) * .5
        need = np.linalg.norm(g - A_, axis=1); MISS[s] = max(0, need.max() - np.linalg.norm(H('shin' + s) - H('thigh' + s)) - np.linalg.norm(H('foot' + s) - H('shin' + s))); limb('thigh' + s, 'shin' + s, 'foot' + s, A_, g, kn); R[:, I('foot' + s)] = m(fr); R[:, I('toes' + s)] = m(tr); T[:, I('toes' + s)] = T[:, I('foot' + s)] + ap(m(fr), H('toes' + s) - H('foot' + s))
    th = {s: nrm(T[:, I('shin' + s)] - T[:, I('thigh' + s)]) for s in 'LR'}; Rh = q['hipR'].inv(); ang = {s: np.degrees(np.arctan2(Rh.apply(th[s])[:, 0], -Rh.apply(th[s])[:, 2])) - 3 for s in 'LR'}; tilt = q['hipR'].as_euler('ZYX', degrees=True); fw = np.maximum(ang['L'], ang['R']); bk = np.minimum(ang['L'], ang['R'])
    a = acc(p['hip']); f_ = spring(np.clip(fw * .35, 0, 50) - hang * tilt[:, 1] * .4 - 3 * speed - .6 * a[:, 0], 2.4, .28, loop); b_ = spring(np.clip(bk * .45, -45, 5) - hang * tilt[:, 1] * .6 - 6 * speed - .6 * a[:, 0], 2.0, .25, loop); l_ = spring(-hang * tilt[:, 2] * .8 + 1.4 * a[:, 1], 1.9, .28, loop)
    for b, v, lo, hi in (('skirtF', f_, -12, 60), ('skirtB', b_, -60, 14)): put(b, 'hips', R[:, h] @ m(roll(np.clip(l_, -22, 22) * cloth) * pitch(-np.clip(v, lo, hi) * cloth)))
    M = np.zeros((n, NB, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD)
    if loop: M[-1] = M[0]
    return M
TW = {}; MISS = {}

_mv = np.array(MESH['v']); _dj = _mv[:, 3:7].astype(int)[np.arange(len(_mv)), _mv[:, 7:].argmax(1)]; _sel = np.flatnonzero(~np.isin(_dj, [I('skirtF'), I('skirtB')]))[::4]; _mv = _mv[_sel]; _dj = _dj[_sel]
def settle(p, name, stiff=1., it=70):
    """a dead body really lies: finds the pose near p with the lowest weight that does not go through the floor (kept in lie_<name>.npz)"""
    import hashlib; from scipy.optimize import minimize
    key = hashlib.md5(repr(sorted((k, np.round(v, 5).tolist()) for k, v in p.items())).encode()).hexdigest() + f'{stiff} {it}'; fn = f'{D}/lie_{name}.npz'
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
