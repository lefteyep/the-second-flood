"""Movement engine for Yrsa (32 joints): two hands on a long sword, cloak, braid and shoulder feathers as things that hang.
Kit space: metres, Z up, she looks along +X, her left is +Y. The enemy stands at +X, so hands and sword are given in the world, not in the chest."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motion import tumble, tremble, Ro, V, nrm, frame, two_bone, spring, lag, ease, ramp, bump, curve, yaw, pitch, roll, FPS, PchipInterpolator
from scipy.ndimage import gaussian_filter1d as gf
D = os.path.dirname(os.path.abspath(__file__)); NAMES = 'root hips spine chest head jaw capeA capeB skirtF skirtB armL foreL handL itemL thighL shinL footL armR foreR handR itemR thighR shinR footR neck capeC capeL capeR braid padL padR braid2'.split(); I = NAMES.index; NB = 32
MESH = json.load(open(D + '/mesh.json')); _ib = np.array(MESH['ib']).reshape(-1, 4, 4); HEAD = -_ib[:, 3, :3][:, [2, 0, 1]]; H = lambda n: HEAD[I(n)]
X, Y, Z = np.eye(3); BL = nrm(V(.99916, -.01369, .03872)); ED = nrm(V(-.0334, .2758, -.9606)) ; ED = nrm(ED - (ED @ BL) * BL); MIR = V(1, -1, 1)
SW0 = frame(BL, ED); LW0 = frame(BL * MIR, ED * MIR); TIP = 1.376; GAP = .075   # rest frames of blade+edge in the right fist, mirrored for the left; left fist sits GAP below the right
E = lambda y=0, p=0, r=0: Ro.from_euler('ZYX', [y, p, r], degrees=True).as_quat()
ROT = ('hipR', 'spR', 'chR', 'nkR', 'hdR', 'sw'); POS = ('hip', 'g', 'hL', 'eL', 'eR', 'fL', 'fR', 'mis'); MID = (H('armL') + H('armR')) / 2
def pose(hip=(0, 0, 0), hy=0, hp=0, hr=0, cy=0, cp=0, cr=0, nk=None, head=(0, 0, 0), jaw=0, g=(.24, -.12, -.40), sw=((.80, .12, .55), (.55, 0, -.8)), on=1, hL=(.06, .12, -.50), eL=(-.5, .7, -.7), eR=(-.5, -.7, -.7), fL=(.20, .15, 0, 10, 0), fR=(-.24, -.17, 0, -35, 0), cf=0, spin=0):
    """hip: pelvis moved; h*: pelvis turn, c*: chest turn (yaw, pitch + = bow, roll), head: world turn; g: right fist from the middle of the shoulders; sw: blade, edge; on: left hand on the grip, else hL from its shoulder; f*: ball of the foot x, y, height, turn, heel lift; cf 1: arms belong to the chest (lying); spin: whole figure turned"""
    nk = nk or (cy * .5 + head[0] * .5, cp * .6 + head[1] * .4, cr * .5 + head[2] * .5)
    return dict(hip=V(*hip), hipR=E(hy, hp, hr), spR=E(hy * .5 + cy * .5, hp * .5 + cp * .5, hr * .5 + cr * .5), chR=E(cy, cp, cr), nkR=E(*nk), hdR=E(*head), sw=Ro.from_matrix(frame(V(*sw[0]), V(*sw[1]))).as_quat(), g=V(*g), hL=V(*hL), eL=nrm(V(*eL)), eR=nrm(V(*eR)), fL=V(*fL), fR=V(*fR), mis=V(on, cf, spin, jaw))
def but(_f, **k): return lambda **q: _f(**{**k, **q})
LEAD = dict(hip=-1.2, hipR=-1.2, spR=-.7, chR=-.2, g=.3, eR=.3, eL=.3, hL=.5, sw=.9, nkR=-.6, hdR=-.8)
def seq(n, *kv, lead=1.):
    """key poses (picture, pose); eyes and pelvis go first, then chest, hands, and the blade last"""
    t = np.array([k for k, _ in kv], float); o = {}; x = np.arange(n)
    for k in POS + ROT:
        q = np.array([p[k] for _, p in kv]); s = t + LEAD.get(k, 0) * lead * ((t > 0) & (t < n - 1))
        if k in ROT:
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        y = PchipInterpolator(s, q, axis=0)(np.clip(x, s[0], s[-1])); o[k] = y / np.linalg.norm(y, axis=1, keepdims=True) if k in ROT else y
    return o
def hold(p, n): return {k: np.repeat(np.atleast_2d(p[k])[:1], n, 0) for k in POS + ROT}
def col(*a): n = max(np.size(x) for x in a); return np.stack([np.broadcast_to(np.asarray(x, float), n) for x in a], 1)
def turn(p, **k):
    """turns on top, world (Rotation per picture); body turns chest, neck, hands and sword with it"""
    o = dict(p); f = lambda r, w: Ro.from_rotvec(r.as_rotvec() * w)
    for a, r in k.items():
        for b, w in {'body': (('spR', .55), ('chR', 1), ('nkR', .5), ('hdR', .25), ('sw', .8)), 'head': (('nkR', .5), ('hdR', 1))}.get(a, ((a, 1),)): o[b] = (f(r, w) * Ro.from_quat(o[b])).as_quat()
        if a == 'body': o['g'] = f(r, .9).apply(o['g']); o['hL'] = f(r, .9).apply(o['hL'])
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
BALL, HEEL = .165, -.075
def ankle(s, f):
    """ball of the foot + turn + heel lift -> ankle and foot turn. Negative lift: she stands on the heel"""
    ft = H('foot' + s); r = Ro.from_euler('ZY', f[:, 3:5], degrees=True); y = Ro.from_euler('Z', f[:, 3:4], degrees=True); a0 = np.stack([f[:, 0], f[:, 1], f[:, 2]], 1); b = V(BALL - .10, 0, -ft[2]); h = V(HEEL, 0, -ft[2]); up = f[:, 4] < 0; b = V(BALL, 0, -ft[2]); base = a0 + [0, 0, ft[2]]
    pb = base + y.apply(b); ph = base + y.apply(h); return np.where(up[:, None], ph - r.apply(h), pb - r.apply(b)), r
def smooth(x, sig, loop): return np.concatenate([gf(np.concatenate([x[:-1]] * 3), sig, axis=0)[len(x) - 1:2 * len(x) - 2], gf(np.concatenate([x[:-1]] * 3), sig, axis=0)[len(x) - 1:len(x)]]) if loop else gf(x, sig, axis=0, mode='nearest')
def turnto(d0, d, lat0, lat): return frame(d, lat) @ frame(d0, lat0).T
INFO = {}
def unroll(rv):
    """turns written as vectors without jumping to the other way round"""
    rv = rv.copy()
    for i in range(1, len(rv)):
        l = np.linalg.norm(rv[i]); u = rv[i] / max(l, 1e-9); rv[i] = min((rv[i], u * (l - 2 * np.pi)), key=lambda x: np.linalg.norm(x - rv[i - 1]))
    return rv
def solve(p, loop=False, speed=0., weight=1., cloth=1, hang=1., name=''):
    n = len(p['hip']); q = {k: Ro.from_quat(p[k]) for k in ROT}; R = np.tile(np.eye(3), (n, NB, 1, 1)); T = np.zeros((n, NB, 3)); T[:] = HEAD; m = lambda r: r.as_matrix(); ap = lambda M, v: np.einsum('nij,j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v)
    wrap = lambda f, z, r, k: Ro.from_rotvec(lag(r, f, z, loop).as_rotvec() * k * weight)
    if weight: q['nkR'] = wrap(4.5, .7, q['nkR'], .35) * q['nkR']; q['hdR'] = wrap(4.5, .65, q['hdR'], .35) * q['hdR']
    def put(b, a, r): R[:, I(b)] = r; T[:, I(b)] = T[:, I(a)] + ap(R[:, I(a)], H(b) - H(a))
    h, c = I('hips'), I('chest'); R[:, h] = m(q['hipR']); T[:, h] = H('hips') + p['hip']; put('spine', 'hips', m(q['spR'])); put('chest', 'spine', m(q['chR'])); put('neck', 'chest', m(q['nkR'])); put('head', 'neck', m(q['hdR'])); put('jaw', 'head', R[:, I('head')] @ m(pitch(np.clip(p['mis'][:, 3], 0, 30))))
    C = R[:, c]; on = np.clip(p['mis'][:, 0], 0, 1); F = Ro.from_rotvec(q['chR'].as_rotvec() * p['mis'][:, 1:2]); mid = T[:, c] + ap(C, MID - H('chest')); g = mid + F.apply(p['g']); S = F * q['sw']
    if weight: S = wrap(7.5, .6, S, .30) * S
    sh = {}
    for s in 'LR':
        sh[s] = T[:, c] + ap(C, H('arm' + s) - H('chest'))
    # the sword never cuts the floor: the point is lifted instead
    B = m(S); 
    for _ in range(3):
        z = g[:, 2] + TIP * B[:, 2, 0]; low = np.maximum(.03 - z, 0); low = np.maximum(low, smooth(low, 1., loop)) if n > 4 else low; a = low / TIP; ax = np.cross(B[:, :, 0], Z); ax = nrm(ax); B = m(Ro.from_rotvec(ax * a[:, None])) @ B
    LA = {s: (np.linalg.norm(H('fore' + s) - H('arm' + s)), np.linalg.norm(H('hand' + s) - H('fore' + s))) for s in 'LR'}; oR = H('itemR') - H('handR'); oL = H('itemL') - H('handL'); WR = B @ SW0.T; WLg = B @ LW0.T; gs = lambda s: g if s == 'R' else g - B[:, :, 0] * GAP
    # shoulders follow the reach, then the grip comes closer until both arms are long enough
    for s, t in (('R', g), ('L', g - B[:, :, 0] * GAP)):
        w = np.ones(n) if s == 'R' else on; v = t - sh[s]; L = np.linalg.norm(v, axis=1); sh[s] = sh[s] + nrm(v) * (np.clip((L - .36) / .2, 0, 1) * .055 * w)[:, None] + np.array([0, 0, 1.]) * (np.clip((v[:, 2] + .05) / .4, 0, 1) * .035 * w)[:, None]
    g0 = g.copy()
    for _ in range(25):
        for s, w, dn in (('R', 1., 0), ('L', on, GAP)):
            v = g - B[:, :, 0] * dn - sh[s]; L = np.linalg.norm(v, axis=1); g = g - nrm(v) * (np.maximum(L - (sum(LA[s]) + .06) * .985, 0) * (w > .5))[:, None]
    INFO['reach'] = np.linalg.norm(g - g0, axis=1).max() * 100
    def limb(up, lo, en, A_, tgt, bend):
        ru, rl = H(lo) - H(up), H(en) - H(lo); rs = H(lo) - (H(up) + H(en)) / 2; K, E_, s = two_bone(A_, tgt, np.linalg.norm(ru), np.linalg.norm(rl), bend); s_ = np.cross(E_ - A_, s); rs = np.cross(ru + rl, rs); return K, E_, frame(K - A_, s_) @ frame(ru, rs).T, frame(E_ - K, s_) @ frame(rl, rs).T
    def fist(s, f):
        """the fist sits on the grip, turned around it and leaning up to TILT along it, whichever suits the forearm"""
        M0 = SW0 if s == 'R' else LW0; b = B[:, :, 0]; e = f - (f * b).sum(1, keepdims=True) * b; cc = np.stack([(e * B[:, :, 1]).sum(1), (e * B[:, :, 2]).sum(1)], 1); cc[:, 0] += .25; cc = smooth(cc, 1.8, loop) if n > 4 else cc; e = nrm(cc[:, :1] * B[:, :, 1] + cc[:, 1:] * B[:, :, 2]); lean = np.arcsin(np.clip((f * b).sum(1), -1, 1)); lean = TILT * np.tanh(lean / TILT); b2 = b * np.cos(lean)[:, None] - e * np.sin(lean)[:, None]; return frame(b2, e) @ M0.T
    def reach(s, b0, a, k):
        """arm to the grip (k = 1) or to the free place (k = 0), elbow turned by a around the line shoulder-hand"""
        o = H('item' + s) - H('hand' + s); free = sh[s] + F.apply(p['hL']); tg = gs(s) - nrm(gs(s) - sh[s]) * .09; hr = nrm(H('hand' + s) - H('fore' + s))
        for it in range(5):
            t = tg * k[:, None] + free * (1 - k)[:, None]; d = nrm(t - sh[s]); bb = nrm(b0 - (b0 * d).sum(1, keepdims=True) * d); K, E_, RU, RL = limb('arm' + s, 'fore' + s, 'hand' + s, sh[s], t, Ro.from_rotvec(d * np.radians(a)[:, None]).apply(bb)); W = fist(s, nrm(E_ - K)); tg = tg * .3 + (gs(s) - ap(W, o)) * .7
        Wf = Ro.from_matrix(RL); rv = (Wf.inv() * Ro.from_matrix(W)).as_rotvec(); rv = unroll(rv) if 0 < k.min() + k.max() < 2 else rv; W = (Wf * Ro.from_rotvec(rv * k[:, None])).as_matrix(); rel = Ro.from_matrix(np.swapaxes(RL, 1, 2) @ W); x = rel.as_quat(); tw = np.degrees(2 * np.arctan2(x[:, :3] @ hr, x[:, 3])); tw = (tw + 180) % 360 - 180; bend = np.degrees(np.arccos(np.clip(rel.apply(hr) @ hr, -1, 1))); return K, E_, RU, RL, W, tw, bend
    for s in 'LR':
        b0 = F.apply(p['e' + s]); hr = nrm(H('hand' + s) - H('fore' + s)); k = on if s == 'L' else np.ones(n); a = np.zeros(n)
        if n > 2:   # the elbow turns to where the wrist is most relaxed, but stays near the wished side and out of the trunk
            cand = np.arange(-90, 91, 10.); cost = []
            for x in cand:
                K, E_, RU, RL, W, tw, bend = reach(s, b0, a + x, k); lk = np.einsum('nji,nj->ni', C, K - T[:, c]); ins = np.maximum(0, 1 - np.sqrt((lk[:, 0] / .21) ** 2 + (lk[:, 1] / .25) ** 2)) * (lk[:, 2] < .22); cost.append(((bend / 40) ** 2 + (tw / 70) ** 2) * k + (x / 60) ** 2 + 20 * ins)
            cost = np.array(cost).T; w = np.exp(-(cost - cost.min(1, keepdims=True)) * 4); a = smooth((w * cand).sum(1) / w.sum(1), 2.8, loop)
        K, E_, RU, RL, W, tw, bend = reach(s, b0, a, k); INFO['tw' + s] = np.abs(tw).max(); INFO['bend' + s] = bend.max(); tw = np.radians(tw)
        RL = RL @ m(Ro.from_rotvec(hr * (.55 * tw * ease((np.pi - np.abs(tw)) / 1.))[:, None])); u, f, a = I('arm' + s), I('fore' + s), I('hand' + s); R[:, u], R[:, f], R[:, a] = RU, RL, W; R[:, I('item' + s)] = WR if s == 'R' else W; T[:, u], T[:, f], T[:, a] = sh[s], K, E_; T[:, I('item' + s)] = g if s == 'R' else E_ + ap(W, H('item' + s) - H('hand' + s))
        rel = Ro.from_matrix(np.swapaxes(C, 1, 2) @ RU); v = rel.as_rotvec(); up = np.degrees(np.arcsin(np.clip(nrm(K - sh[s])[:, 2], -1, 1))); kp = PAD[0] + (PAD[1] - PAD[0]) * ease((up + 45) / 80); put('pad' + s, 'chest', C @ m(Ro.from_rotvec(v * kp[:, None]))); T[:, I('pad' + s)] += (sh[s] - T[:, c] - ap(C, H('arm' + s) - H('chest'))) * .8
    miss = 0
    for s in 'LR':
        sd = 1 if s == 'L' else -1; e, fr = ankle(s, p['f' + s]); A_ = T[:, h] + ap(R[:, h], H('thigh' + s) - H('hips')); fy = Ro.from_euler('Z', p['f' + s][:, 3:4], degrees=True); kn = fy.apply(np.tile(V(1, .10 * sd, 0), (n, 1))) * .7 + q['hipR'].apply(np.tile(V(1, .22 * sd, .0), (n, 1))) * .5
        miss = max(miss, np.linalg.norm(e - A_, axis=1).max() - np.linalg.norm(H('shin' + s) - H('thigh' + s)) - np.linalg.norm(H('foot' + s) - H('shin' + s))); K, E_, RU, RL = limb('thigh' + s, 'shin' + s, 'foot' + s, A_, e, kn); R[:, I('thigh' + s)], R[:, I('shin' + s)], R[:, I('foot' + s)] = RU, RL, m(fr); T[:, I('thigh' + s)], T[:, I('shin' + s)], T[:, I('foot' + s)] = A_, K, E_
    INFO['leg'] = miss * 100
    acc = lambda x: np.clip(np.gradient(np.gradient(np.concatenate([x[:-1]] * 3) if loop else x, axis=0), axis=0)[n - 1 if loop else 0:][:n] * FPS * FPS, -30, 30)
    th = {s: nrm(T[:, I('shin' + s)] - T[:, I('thigh' + s)]) for s in 'LR'}; Rh = q['hipR'].inv(); r0 = {s: nrm(H('shin' + s) - H('thigh' + s)) for s in 'LR'}; ang = {s: np.degrees(np.arctan2(Rh.apply(th[s])[:, 0], -Rh.apply(th[s])[:, 2])) for s in 'LR'}; tilt = q['hipR'].as_euler('ZYX', degrees=True); fw = np.maximum(ang['L'], ang['R']); bk = np.minimum(ang['L'], ang['R'])
    if n > 2:
        a = acc(p['hip']); f_ = spring(np.clip(fw * .45, 0, 60) - hang * tilt[:, 1] * .4 - 3 * speed - .5 * a[:, 0], 2.4, .28, loop); b_ = spring(np.clip(bk * .5, -45, 5) - hang * tilt[:, 1] * .6 - 5 * speed - .5 * a[:, 0], 2.0, .25, loop); l_ = spring(-hang * tilt[:, 2] * .8 + 1.2 * a[:, 1], 1.9, .28, loop)
        for b, v, lo, hi in (('skirtF', f_, -8, 60), ('skirtB', b_, -55, 10)): put(b, 'hips', R[:, h] @ m(roll(np.clip(l_, -18, 18)) * pitch(-np.clip(v, lo, hi))))
    else: put('skirtF', 'hips', R[:, h]); put('skirtB', 'hips', R[:, h])
    sp = p['mis'][:, 2]   # whole figure turned, before cloak and braid so they feel it
    if np.abs(sp).max() > 0: Q = m(yaw(sp)); R = np.einsum('nij,nbjk->nbik', Q, R); T = np.einsum('nij,nbj->nbi', Q, T)
    if cloth and n > 2: cloak(R, T, loop, speed, 1. if weight else 2.4, name)
    else:
        for b, a in (('capeA', 'chest'), ('capeB', 'capeA'), ('capeC', 'capeB'), ('capeL', 'capeA'), ('capeR', 'capeA'), ('braid', 'head'), ('braid2', 'braid')): put(b, a, R[:, I(a)])
    M = np.zeros((n, NB, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD)
    if loop: M[-1] = M[0]
    return M
TILT = np.radians(20); PAD = (.50, .80); HEM = V(-.21, 0, .24)
from numba import njit
@njit(cache=True)
def _push(v, R, T, LG, side, soft, hj, cj, top=9.):
    Rh = R[hj]; d = v - T[hj]; l = np.zeros(3)
    for i in range(3): l[i] = d[0] * Rh[0, i] + d[1] * Rh[1, i] + d[2] * Rh[2, i]
    lim = 9.; rr = (.165, .13, .11)
    for s in range(2):
        if side == 1 and s == 1 or side == 2 and s == 0: continue
        x = np.zeros(3); z = np.zeros(3)
        for i in range(3): e = T[LG[s, i]] - T[hj]; x[i] = e[0] * Rh[0, 0] + e[1] * Rh[1, 0] + e[2] * Rh[2, 0]; z[i] = e[0] * Rh[0, 2] + e[1] * Rh[1, 2] + e[2] * Rh[2, 2]
        if l[2] >= z[0]: q = -.165
        else:
            if l[2] >= z[1] and z[1] < z[0]: u = (z[0] - l[2]) / (z[0] - z[1])
            elif z[2] < z[1]: u = 1 + min(max((z[1] - l[2]) / max(z[1] - z[2], .05), 0.), 1.)
            else: u = 1.
            i = min(int(u), 1); w = u - i; q = x[i] * (1 - w) + x[i + 1] * w - (rr[i] * (1 - w) + rr[i + 1] * w)
        lim = min(lim, q)
    if l[2] > -.1: lim = min(lim, -.15)
    if Rh[2, 2] < .5: lim = max(lim, -.20)   # lying: raised feet do not lift the whole cloak
    o = v.copy()
    if l[0] > lim: g = (lim - l[0]) * soft; o = o + Rh[:, 0] * g
    Rc = R[cj]; d = o - T[cj]; lx = d[0] * Rc[0, 0] + d[1] * Rc[1, 0] + d[2] * Rc[2, 0]; lz = d[0] * Rc[0, 2] + d[1] * Rc[1, 2] + d[2] * Rc[2, 2]
    if lz > -.35 and lx > -.15: o = o + Rc[:, 0] * (-.15 - lx)
    if lz > top: o = o + Rc[:, 2] * (top - lz)
    fl = .09 if Rh[2, 2] > .5 else .02   # the wide hem sinks a little deeper than its middle
    if o[2] < fl: o[2] = fl
    return o
@njit(cache=True)
def _hang(R, T, LG, hj, cj, idx, P0, ln, ca, ch, speed, cyc, n, still, near):
    def anc(k): 
        o = T[k, cj].copy(); d = ca - ch
        for i in range(3): o[i] += R[k, cj, i, 0] * d[0] + R[k, cj, i, 1] * d[1] + R[k, cj, i, 2] * d[2]
        return o
    k = idx[0]; x = np.zeros((3, 3)); vel = np.zeros((3, 3)); out = np.zeros((n, 3, 3)); sub = 8; dt = 1 / 30 / sub; om = 2 * np.pi * max(1, round((n - 1) / 21)) / (n - 1) if cyc else .28; dr = (3.0, 3.4, 3.8); fold = .72 if still == 1. else .45; prev = k
    for i in range(3):
        d = P0[i] - ch; v = T[k, cj].copy()
        for a in range(3): v[a] += R[k, cj, a, 0] * d[0] + R[k, cj, a, 1] * d[1] + R[k, cj, a, 2] * d[2]
        x[i] = _push(v, R[k], T[k], LG, 0, 1., hj, cj)
    for t in range(len(idx)):
        k = idx[t]
        for s in range(sub):
            w = (s + 1) / sub; A = anc(prev) * (1 - w) + anc(k) * w; old = x.copy(); back = -R[k, hj, :, 0]
            for i in range(3):
                for a in range(3): vel[i, a] += ((-(13. + 8. * near) if a == 2 else 0.) + dr[i] * (still if a < 2 else min(still, 1.15)) * ((-speed[k] if a == 0 else 0.) - vel[i, a]) + (.6 + 1.5 * min(speed[k], 4.)) * (1. - .7 * near) * (.6 * np.sin(om * t - i * 1.7) + .4 * np.sin(2 * om * t - i * 2.3 + 1)) * (-R[k, cj, a, 2] * -.8 + back[a] * .6) + (1.8 * min(speed[k], 5.2) * np.sin(om * t - i * 1.3 + 2) if a == 1 else 0.)) * dt; x[i, a] += vel[i, a] * dt
            for it in range(5):
                for i in range(3):
                    q = A if i == 0 else x[i - 1]; d = x[i] - q; l = np.sqrt((d * d).sum()); e = d / max(l, 1e-6) * (l - ln[k, i])
                    if i == 0: x[0] = x[0] - e
                    else: x[i] = x[i] - e * .7; x[i - 1] = x[i - 1] + e * .3
                for i in range(1, 3):   # no sharp folds
                    q = A if i == 1 else x[i - 2]; d = x[i] - q; l = np.sqrt((d * d).sum()); w0 = fold * (ln[k, i] + ln[k, i - 1])
                    if l < w0: x[i] = x[i] + d / max(l, 1e-6) * (w0 - l) * .7; x[i - 1] = x[i - 1] - (d / max(l, 1e-6) * (w0 - l) * .3 if i > 1 else 0. * d)
                for i in range(3): x[i] = _push(x[i], R[k], T[k], LG, 0, .5 if it < 4 else 1., hj, cj, (.08, -.08, -.22)[i])
            if near > 0:   # in a fight the cloth stays close behind her legs instead of sailing into the next fighter
                bx, by = back[0], back[1]; bl = max(np.sqrt(bx * bx + by * by), 1e-6); bx /= bl; by /= bl
                for i in range(3):
                    e = (x[i, 0] - T[k, hj, 0]) * bx + (x[i, 1] - T[k, hj, 1]) * by - (.34, .42, .50)[i]
                    if e > 0: x[i, 0] -= bx * e * .35 * near; x[i, 1] -= by * e * .35 * near
            vel = np.clip((x - old) / dt, -7. + 3. * near, 7. - 3. * near)
            if still > 1.:   # cloth that touches the floor or the body stops sliding
                for i in range(3):
                    vel[i, 2] = min(vel[i, 2], .4)
                    if x[i, 2] < .30: vel[i] *= .90
        prev = k
        if cyc:
            if t >= (cyc - 1) * (n - 1): out[k] = x
        elif t >= 40: out[t - 40] = x
    return out
LONG, WIDE = 1.12, 1.10            # standing still: hem just above the floor
FLY = dict(long=1.45, wide=(1.18, 1.6, 1.95), side=1.35)      # in full flight, compared with the built cloak: length, width at shoulders, middle and hem, side panels
BRAID = dict(long=2.1, thick=1.45)
def flight(name, n, speed):
    """how much cloak and braid fly in each picture (0..1) and the wind she feels (m/s)"""
    o = np.ones(n); z = np.zeros(n)
    if name in ('run', 'run2', 'panic'): return o, o, o * 4.2
    if name == 'walk' or name == 'walk2': return o * .3, z, o * 1.3
    if name.startswith('ready'): return o * .25, z, o * .9
    if name.startswith('idle') or name.startswith('victory'): return o * .08, z, o * .5
    if name == 'attack6': k = bump(n, 5, 13, 32, 49); return .25 + .75 * k, k, 1. + 2.2 * k
    if name.startswith('attack'): k = bump(n, 3, 14, 25, n - 1); return .25 + .75 * k, k, 1. + 2.9 * k
    if name == 'ult': k = bump(n, 6, 16, 36, n - 1); return .25 + .75 * k, k, 1. + 2.8 * k
    if name == 'cast': k = bump(n, 3, 12, 20, n - 1); return .25 + .75 * k, k, 1. + 2.9 * k
    if name == 'castw': k = bump(n, 6, 16, 44, n - 1); return .25 + .75 * k, k * .8, 1. + 2.2 * k
    if name.startswith(('hit', 'block')): return o * .25, z, o * .9
    if name == 'awe' or name == 'brace': return o * .5, z, o * 2.5
    return z, z, z                     # dying and drifting in the water: as built
def cloak(R, T, loop, speed, still, name):
    """the cloak as three heavy points on a string behind the back, pushed out of trunk, skirt and legs, lying on the floor when she falls; side panels follow their own leg.
    In flight the cloth joints also grow (their columns are longer than 1), so that the cloak is as large as in the painting; standing still it hangs as built."""
    n = len(R); cyc = 4 if loop else 1; j = {k: I(k) for k in NAMES}; fk, bk, wind = flight(name, n, speed); alive_ = name[:5] not in ('death', 'swept')
    ln0 = np.array([np.linalg.norm(H('capeB') - H('capeA')), np.linalg.norm(H('capeC') - H('capeB')), np.linalg.norm(HEM - H('capeC'))]); L = 1 + ((LONG - 1) + (FLY['long'] - LONG) * fk) * alive_; ln = ln0 * L[:, None]
    W = {b: 1 + ((WIDE - 1) * (w > 1.2) + (w - 1 - (WIDE - 1) * (w > 1.2)) * fk) * alive_ for b, w in zip(('capeA', 'capeB', 'capeC'), FLY['wide'])}; WS = 1 + (FLY['side'] - 1) * fk * alive_
    P0 = [H('capeB'), H('capeC'), HEM]; idx = np.r_[np.zeros(40, int), np.arange(n)] if not loop else np.tile(np.arange(n - 1), cyc); anc = lambda k: T[k, j['chest']] + R[k, j['chest']] @ (H('capeA') - H('chest'))
    cj, hj = j['chest'], j['hips']; LG = np.array([[j[b + s] for b in ('thigh', 'shin', 'foot')] for s in 'LR']); SIDE = {'L': 1, 'R': 2, 'LR': 0}
    push = lambda v, k, s, soft=1.: _push(np.asarray(v, float), R[k], T[k], LG, SIDE[s], soft, hj, cj)
    out = _hang(R, T, LG, hj, cj, idx.astype(np.int64), np.array(P0), ln, H('capeA'), H('chest'), wind.astype(float), cyc if loop else 0, n, still, 0.)
    if loop: out[-1] = out[0]
    if loop: out = smooth(out, .8, True)
    def swing(R0, d0, d):   # shortest turn from where the cloth would hang on its parent
        u = nrm(np.einsum('nij,j->ni', R0, d0)); v = nrm(d); c = np.cross(u, v); l = np.linalg.norm(c, axis=1); return Ro.from_rotvec(nrm(c) * np.arctan2(l, (u * v).sum(1))[:, None]).as_matrix() @ R0
    A = np.array([anc(k) for k in range(n)]); pts = [A, out[:, 0], out[:, 1], out[:, 2]]; rst = [H('capeA'), *P0]; Rp = Ro.from_rotvec(lag(Ro.from_matrix(R[:, j['chest']]), 2.2, .7, loop).as_rotvec() * .6).as_matrix() @ R[:, j['chest']]
    for i, b in enumerate(('capeA', 'capeB', 'capeC')): Rp = R[:, j[b]] = swing(Rp, rst[i + 1] - rst[i], pts[i + 1] - pts[i])
    S = {b: np.stack([np.ones(n), W[b], L], 1) for b in ('capeA', 'capeB', 'capeC')}; far = lambda b, v: np.einsum('nij,nj->ni', R[:, j[b]], S[b] * v)   # a place on the grown cloth
    T[:, j['capeA']] = A
    for a, b in (('capeA', 'capeB'), ('capeB', 'capeC')): T[:, j[b]] = T[:, j[a]] + far(a, H(b) - H(a))
    for s in 'LR':
        sg = 1 if s == 'L' else -1; b = j['cape' + s]; T[:, b] = T[:, j['capeA']] + far('capeA', H('cape' + s) - H('capeA')); e0 = V(-.17, .24 * sg, .27); tg = T[:, j['capeC']] + far('capeC', e0 - H('capeC'))
        tg = np.array([push(tg[k], k, s) for k in range(n)]); half = (tg + T[:, b]) / 2; mid = np.array([push(half[k], k, s) for k in range(n)]); tg = smooth(tg + (mid - half) * 1.2, .8, loop); R[:, b] = swing(R[:, j['capeA']], e0 - H('cape' + s), tg - T[:, b])
        reach = np.linalg.norm(tg - T[:, b], axis=1) / np.linalg.norm(e0 - H('cape' + s)); S['cape' + s] = np.stack([np.ones(n), WS, np.clip(reach, 1., 1.9) if alive_ else np.ones(n)], 1)
    # braid: lies over the right shoulder on the breastplate, jumps a little and slides with the head; at speed it leaves the shoulder and streams out behind her
    Rc, Tc = R[:, j['chest']], T[:, j['chest']]; on = lambda q: Tc + np.einsum('nij,j->ni', Rc, q - H('chest')); a, b, e0 = H('braid'), H('braid2'), V(.095, -.065, 1.28); hd = T[:, j['head']] + np.einsum('nij,j->ni', R[:, j['head']], a - H('head')); T[:, j['braid']] = hd
    def jump(q, f, z, lim): w = on(q); y = spring(w, f, z, loop) - w; l = np.einsum('nji,nj->ni', Rc, y); l = np.clip(l, [-.0, -lim, -lim * .5], [lim, lim, lim * .5]); return w + np.einsum('nij,nj->ni', Rc, l)
    t1 = jump(b, 3.2, .35, .05); t2 = jump(e0, 2.4, .28, .11); L1 = Rc[:, :, 1]; bl = 1 + (BRAID['long'] - 1) * bk; bt = 1 + (BRAID['thick'] - 1) * bk; t = np.arange(n); om = 2 * np.pi * max(1, round((n - 1) / 21)) / (n - 1) if loop else .30
    fwd = nrm(R[:, hj][:, :, 0] * [1, 1, 0]); lft = np.cross(Z, fwd)
    def stream(d_rest, up, amp, ph):
        """direction of one half: from its place on the chest round the right shoulder to behind her"""
        d0 = nrm(d_rest); si, wv = np.sin(om * t - ph) * amp, np.sin(2 * om * t - ph + 1) * amp * .5; e_ = nrm(-fwd + si[:, None] * lft + (up + wv)[:, None] * Z); m_ = -.45 * lft - .75 * Z + .1 * fwd; k = bk[:, None]
        return L1, nrm((1 - k) ** 2 * d0 + 2 * k * (1 - k) * m_ + k * k * e_)
    s1, d1 = stream(t1 - hd, .20, .16, 0.); s2, d2 = stream(t2 - (hd + nrm(t1 - hd) * np.linalg.norm(b - a)), .10, .24, 1.1); at = hd
    # growth: length up the joint's own Z, thickness across (own axes only, so that it can be stored as a scale); the joint turns so that the grown strand points along d
    for q, v, s_, d in (('braid', b - a, s1, d1), ('braid2', e0 - b, s2, d2)):
        S[q] = np.stack([bt, bt, bl], 1); g_ = S[q] * v; T[:, j[q]] = at; R[:, j[q]] = np.stack([turnto(g_[k], d[k], Y, s_[k]) for k in range(n)]); at = at + np.einsum('nij,nj->ni', R[:, j[q]], g_)
    for q, s_ in S.items(): R[:, j[q]] = R[:, j[q]] * s_[:, None, :]
_mv = np.array(MESH['v']); VX = _mv[:, :3][:, [2, 0, 1]]; VJ = _mv[:, 3:7].astype(int); VW = _mv[:, 7:]; DOM = VJ[np.arange(len(VJ)), VW.argmax(1)]; SOFT = [I(b) for b in ('skirtF', 'skirtB', 'capeA', 'capeB', 'capeC', 'capeL', 'capeR', 'braid', 'braid2')]; BODY = ~np.isin(DOM, SOFT + [I('itemR'), I('itemL')])
def height(M, sel): v, J, W = VX[sel], VJ[sel], VW[sel]; return sum(W[:, k] * (np.einsum('vj,vj->v', M[J[:, k], 2, :3], v) + M[J[:, k], 2, 3]) for k in range(4))
def ground(M, name, loop, air=False):
    """nobody floats, nobody sinks"""
    z = np.array([height(x, BODY).min() for x in M]); want = np.clip(z, .003, .06 if name[:3] == 'run' else .010); d = np.maximum(.003 - z, 0) if air else want - z
    if name[:3] != 'run' and not air: d = np.maximum(gf(d, .7, mode='wrap' if loop else 'nearest'), 0 * d - 9)
    if loop: d[-1] = d[0]
    M = M.copy(); M[..., 2, 3] += d[:, None]; sw = min(height(x, DOM == I('itemR')).min() for x in M); ca = min(height(x, np.isin(DOM, SOFT)).min() for x in M); print(f"{name:9s} body {z.min():+.3f}..{z.max():+.3f} moved {d.min():+.3f}..{d.max():+.3f} | sword {sw:+.2f} cloak {ca:+.2f} | legs short {INFO['leg']:.0f} cm, reach pulled {INFO['reach']:.0f} cm, wrist R {INFO['bendR']:.0f}/{INFO['twR']:.0f} L {INFO['bendL']:.0f}/{INFO['twL']:.0f}"); return M
def settle(p, name, stiff=1., it=70):
    """a dead body really lies: finds the pose near p with the lowest weight that does not go through the floor"""
    import hashlib; from scipy.optimize import minimize
    key = hashlib.md5(repr(sorted((k, np.round(v, 5).tolist()) for k, v in p.items())).encode()).hexdigest() + f'{stiff} {it}'; fn = f'{D}/lie_{name}.npz'
    if os.path.exists(fn):
        z = np.load(fn)
        if str(z['key']) == key: return {k: z[k] for k in p}
    sel = np.flatnonzero(BODY | (DOM == I('itemR')))[::4]; mass = np.where(DOM[sel] == I('itemR'), .5, 1.) / len(sel); rot = ('hipR', 'chR', 'hdR', 'sw'); lim = np.r_[[.6] * 3, np.repeat([.35, .35, .5, .8], 3), [.22] * 6, [.15, .15, .15, .25, .7] * 2]
    def make(x):
        x = x * lim; o = dict(p); o['hip'] = p['hip'] + x[:3] * [.2, .2, 1]
        for i, k in enumerate(rot): o[k] = (Ro.from_rotvec(x[3 + 3 * i:6 + 3 * i]) * Ro.from_quat(p[k])).as_quat()
        o['spR'] = (Ro.from_rotvec((x[3:6] + x[6:9]) / 2) * Ro.from_quat(p['spR'])).as_quat(); o['nkR'] = (Ro.from_rotvec((x[6:9] + x[9:12]) / 2) * Ro.from_quat(p['nkR'])).as_quat(); o['g'] = p['g'] + x[15:18]; o['hL'] = p['hL'] + x[18:21]
        for s, i in (('fL', 21), ('fR', 26)): d = x[i:i + 5].copy(); d[3:] *= 57.3; o[s] = p[s] + d
        return o
    def cost(x):
        M = solve(hold(make(x), 2), weight=0., cloth=0)[0]; z = height(M, sel); pen = np.minimum(z - .005, 0); return (mass * z).sum() * 6 + 900 * (mass * pen ** 2).sum() + 12 * (np.sort(pen)[:6] ** 2).sum() + .020 * stiff * (x ** 2).sum()
    r = minimize(cost, np.zeros(31), method='L-BFGS-B', options=dict(maxiter=it, maxfun=20000)); o = make(r.x); print(f'      settle {name}: {cost(np.zeros(31)):.2f} -> {r.fun:.2f}, {r.nit} steps, largest change {np.abs(r.x).max():.2f}'); np.savez(fn, key=key, **o); return o
