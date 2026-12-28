"""Knight on his horse: 57 joints, 0-23 the rider as the Footman, 24-56 the horse. The horse runs on the four-legged engine (../tier/tmotion.py), the rider sits on the moving saddle and is solved here.
Metres, Z up, both look along +X, left +Y. Turns (yaw, pitch, roll) in degrees: pitch + = nose down, yaw + = left, roll + = leans right."""
import os, sys, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/..', D + '/../tier']
import masse, beast as BE; from tmotion import *; from tmotion import I as I35; from motion import calm, lag; D = os.path.dirname(os.path.abspath(__file__))
masse.SPECIES['horse'] = SPECIES['horse'] = dict(hips=(-.50, 1.34), spine=(-.08, 1.36), chest=(.34, 1.32), neck1=(.60, 1.38), neck2=(.84, 1.66), head=(1.04, 1.84), nose=(1.36, 1.46), blade=(.36, 1.46), arm=(.70, 1.00), fore=(.44, .86), paw=(.57, .48), toesF=(.57, .16), thigh=(-.56, 1.20), shin=(-.40, .86), hock=(-.74, .55), toesH=(-.66, .16), wf=.15, wh=.15, tail=(-.80, 1.42), swing=13, girth=.33, rump=.30, skull=.115, taillen=.95, limb=.062, neckr=.21, ear=.15, airz=.17)
MEAS = json.load(open(D + '/measured.json')) if os.path.exists(D + '/measured.json') else {}      # table of the figure thread, when it comes
BE.NECK['horse'] = 3
TAB = MEAS.get('heads'); _INV = {}
if TAB:      # the finished figure's own joints
    q = lambda n: (TAB[n][0], TAB[n][2]); m_ = SPECIES['horse']; m_.update(hips=q('hHips'), spine=q('hSpine'), chest=q('hChest'), neck1=q('neck1'), neck2=q('neck2'), head=q('hHead'), nose=(q('hHead')[0] + .36, q('hHead')[1] - .36), blade=q('bladeL'), arm=q('hArmL'), fore=q('hForeL'), paw=q('hKneeL'), toesF=q('hoofFL'), thigh=q('hThighL'), shin=q('hShinL'), hock=q('hHockL'), toesH=q('hoofHL'), wf=TAB['hoofFL'][1], wh=TAB['hoofHL'][1], tail=q('tail1'))
g_ = np.load(D + '/../rig.npz'); F24 = [str(x) for x in g_['names']]; P24 = [str(x) for x in g_['parent']]; HF = g_['head'].astype(float); UP = V(0, 0, MEAS.get('rider_up', .46))
HO = dict(hHips='hips', hSpine='spine', hChest='chest', hHead='head', hJaw='jaw', pennant1=None, pennant2=None, clothL='flapL', clothR='flapR')
for s in 'L', 'R': HO.update({'hArm' + s: 'arm' + s, 'hFore' + s: 'fore' + s, 'hKnee' + s: 'paw' + s, 'blade' + s: 'blade' + s, 'hThigh' + s: 'thigh' + s, 'hShin' + s: 'shin' + s, 'hHock' + s: 'hock' + s})
HO.update(neck1='neck1', neck2='neck2', hoofFL='toesFL', hoofFR='toesFR', hoofHL='toesHL', hoofHR='toesHR', tail1='tail1', tail2='tail2', earL='earL', earR='earR'); NAMES57 = F24 + list(HO); J = NAMES57.index
HORSE = Beast('horse'); D0 = V(1., 0, 0); C0 = V(0, 0, -1.); R0 = np.array([HF[i] + UP * (i > 0) for i in range(24)])
if TAB:
    for k, v in HO.items():
        if v: HORSE.H[I35(v)] = TAB[k]
    R0 = np.array([TAB[k] for k in F24]); L_ = MEAS['lance']; D0 = nrm(V(*L_['tip']) - V(*L_['butt'])); C0 = V(*L_['pennant_hangs']); C0 = nrm(C0 - D0 * (C0 @ D0))
r = lambda n: R0[F24.index(n)]
HEAD57 = np.array([R0[i] if i < 24 else np.zeros(3) for i in range(57)])
for k, v in HO.items():
    if v: HEAD57[J(k)] = HORSE.h(v)
for s, y in (('L', 1), ('R', -1)): HEAD57[J('cloth' + s)] = (-.42, y * .24, 1.46)
HEAD57[J('pennant1')] = r('itemR') + D0 * 1.18; HEAD57[J('pennant2')] = HEAD57[J('pennant1')] + C0 * .28
if TAB: HEAD57 = np.array([TAB[k] for k in NAMES57])
h57 = lambda n: HEAD57[J(n)]; TIP, BUTT = 1.50, -.35
if TAB: TIP, BUTT = [(V(*MEAS['lance'][k]) - r('itemR')) @ D0 for k in ('tip', 'butt')]
STIR = V(-.05, .37, .80); REIN = V(.36, .05, 1.70); FORER = nrm(r('handR') - r('foreR'))
SF0, SB0 = (0., 62.) if not TAB else (None, 0.); TAIL = 0.
if TAB:
    STIR, REIN = r('footL').copy(), r('handL').copy(); t = np.sum([nrm(r('shin' + s) - r('thigh' + s)) for s in 'LR'], 0); SF0 = np.degrees(np.arctan2(t[0], -t[2])); t = HORSE.h('tail2') - HORSE.h('tail1'); TAIL = np.degrees(np.arctan2(-t[2], -t[0])) - 34
yw = lambda a: E(col(a, 0, 0))
RS = dict(seat=3, hip=3, chest=3, head=3, gR=3, eR=3, la=2, rl=1, gL=3, eL=3, st=1)
RD = dict(seat=(0, 0, 0), hip=(0, 0, 0), chest=(0, 2, 0), head=(0, 4, 0), gR=(.26, -.37, -.24), eR=(-.5, -1, -.6), la=(0, -85), rl=1, gL=(.32, .22, .05), eL=(-.4, 1, -.6), st=0)
def rp(_b=None, **k):
    o = {a: np.broadcast_to(np.asarray(v, float), (RS[a],)).copy() for a, v in RD.items()} if _b is None else {a: v.copy() for a, v in _b.items()}
    for a, v in k.items():
        if a.endswith('_'): o[a[:-1]] = o[a[:-1]] + np.asarray(v, float)
        else: o[a] = np.broadcast_to(np.asarray(v, float), (RS[a],)).copy()
    return o
RL = dict(seat=-.6, hip=-.6, chest=0, head=.4, gR=.5, la=.8, eR=.5)
def rseq(n, *kv):
    t = np.array([k for k, _ in kv], float); x = np.arange(n); o = {}
    for k in RS: s = t + RL.get(k, 0) * ((t > 0) & (t < n - 1)); o[k] = PchipInterpolator(s, np.array([p[k] for _, p in kv]), axis=0)(np.clip(x, s[0], s[-1]))
    return o
def rhold(p, n): return {k: np.repeat(v[None], n, 0) for k, v in p.items()}
def mirror(p):
    o = {k: v.copy() for k, v in p.items()}
    for k in ('mv', 'FL', 'FR', 'HL', 'HR'): o[k][:, 1] *= -1
    for k in ('hip', 'chest', 'neck', 'head'): o[k][:, [0, 2]] *= -1
    o['tail'][:, 0] *= -1
    for a, b in (('FL', 'FR'), ('HL', 'HR')): o[a], o[b] = o[b], o[a]; o[a][:, 4] *= -1; o[b][:, 4] *= -1
    o['fr'] = o['fr'][:, [1, 0, 3, 2]]; return o
INFO = {}
def acc_(z, loop):
    q = np.concatenate([z[:-1]] * 3 + [z[-1:]]) if loop else z; n = len(z); a = np.gradient(np.gradient(q, axis=0), axis=0) * FPS * FPS; a = a[n - 1:2 * n - 1] if loop else a; return smooth(np.clip(a, -20, 20), 1.2, loop)
def rider(p, HM, loop, speed=0.):
    """-> R (n, 24, 3, 3), T (n, 24, 3) of the rider's joints"""
    n = len(HM); R = np.tile(np.eye(3), (n, 24, 1, 1)); T = np.tile(R0, (n, 1, 1)); i_ = F24.index; S = HM[:, I35('spine')]; SR, ST = S[..., :3], S[..., 3]; on = lambda q: ap(SR, q) + ST
    ang = Ro.from_matrix(SR).as_euler('ZYX', degrees=True); hy, hp, hr = ang.T; A = acc_(on(r('hips'))[:, 2], loop); give = spring(A * .9, 3.2, .45, loop)
    def put(b, a, M): R[:, i_(b)] = M; T[:, i_(b)] = T[:, i_(a)] + ap(R[:, i_(a)], r(b) - r(a))
    hips = on(r('hips')) + ap(SR, p['seat']) + col(0, 0, .085 * p['st'][:, 0] - .0012 * give * (1 + p['st'][:, 0])); R[:, i_('hips')] = SR @ E(p['hip'] + col(0, .25 * give, 0)); T[:, i_('hips')] = hips
    c = p['chest'] + col(hy, .35 * hp + .55 * give, .35 * hr); Rc = E(c); Rh = R[:, i_('hips')]; a = Ro.from_matrix(Rh); Rs = (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(Rc)).as_rotvec() * .5)).as_matrix(); put('spine', 'hips', Rs); put('chest', 'spine', Rc); put('head', 'chest', E(p['head'] + col(hy, .12 * hp - .2 * give, .1 * hr))); put('jaw', 'head', R[:, i_('head')]); put('capeA', 'chest', Rc); put('capeB', 'capeA', Rc)
    Yh = yw(hy + .4 * p['chest'][:, 0]); ch = T[:, i_('chest')]
    def limb(up, lo, en, A_, tgt, bend):
        if not loop and up[:3] == 'arm' and n > 16: bend = calm(nrm(tgt - A_), nrm(bend))
        ru, rl = r(lo) - r(up), r(en) - r(lo); rs = r(lo) - (r(up) + r(en)) / 2; l1, l2 = np.linalg.norm(ru), np.linalg.norm(rl); K, F, s = two_bone(A_, tgt, l1, l2, bend); s_ = np.cross(F - A_, s); rs = np.cross(ru + rl, rs); R[:, i_(up)] = frame(K - A_, s_) @ frame(ru, rs).T; R[:, i_(lo)] = frame(F - K, s_) @ frame(rl, rs).T; T[:, i_(up)], T[:, i_(lo)], T[:, i_(en)] = A_, K, F; return np.maximum(np.linalg.norm(tgt - A_, axis=1) - l1 - l2, 0).max() * 100
    # lance arm: the grip has a place, the lance a direction; the wrist only bends, it never twists
    la = p['la'] + col(hy, .12 * hp); d = E(col(la[:, 0], la[:, 1], 0))[..., 0]; d = nrm(d * .45 + .55 * spring(d, 5., .55, loop)); G = ch + ap(Yh, p['gR']); Ar = ch + ap(Rc, r('armR') - r('chest')); reach = p['gR'][:, 0:1] * 0 + ap(Yh, nrm(p['gR'] + V(0, .1, 0))) * .04; Ar = Ar + reach; W = np.tile(np.eye(3), (n, 1, 1)); be = ap(Yh, p['eR'])
    fo = nrm(ap(Yh, V(.8, .1, -.4))); W = frame(d, fo - d * (fo * d).sum(1, keepdims=True) + 1e-5) @ frame(D0, FORER - D0 * (D0 @ FORER)).T
    for it in range(9): miss = limb('armR', 'foreR', 'handR', Ar, G - ap(W, r('itemR') - r('handR')), be); f = nrm(T[:, i_('handR')] - T[:, i_('foreR')]); f = fo = nrm(fo * .5 + f * .5); W = frame(d, (f - d * (f * d).sum(1, keepdims=True) + 1e-5) if loop else steer(d, f)) @ frame(D0, FORER - D0 * (D0 @ FORER)).T
    bent = np.degrees(np.arccos(np.clip(np.einsum('ni,ni->n', ap(W, FORER), f), -1, 1))); R[:, i_('handR')] = R[:, i_('itemR')] = W; T[:, i_('itemR')] = T[:, i_('handR')] + ap(W, r('itemR') - r('handR'))
    # rein hand
    w = p['rl']; nb = HM[:, I35('neck1')]; rein = on(REIN) * .75 + .25 * (ap(nb[..., :3], REIN) + nb[..., 3]); tl = rein * w + (ch + ap(Yh, p['gL'])) * (1 - w); Al = ch + ap(Rc, r('armL') - r('chest')); bl = ap(Yh, p['eL']); missL = limb('armL', 'foreL', 'handL', Al, tl, bl); R[:, i_('handL')] = R[:, i_('itemL')] = R[:, i_('foreL')]; T[:, i_('itemL')] = T[:, i_('handL')] + ap(R[:, i_('handL')], r('itemL') - r('handL'))
    legs = 0
    for s, y in (('L', 1), ('R', -1)):
        sw = spring(-.004 * A, 2.2, .4, loop); tg = on(STIR * V(1, y, 1) + 0) + ap(SR, V(1, 0, 0)) * sw[:, None]; legs = max(legs, limb('thigh' + s, 'shin' + s, 'foot' + s, T[:, i_('hips')] + ap(Rh, r('thigh' + s) - r('hips')), tg, ap(SR, V(1, .55 * y, .25)))); R[:, i_('foot' + s)] = SR @ E(col(-4 * y, np.full(n, -7.) - .3 * give, 0))
    th = {s: ap(np.swapaxes(Rh, 1, 2), nrm(T[:, i_('shin' + s)] - T[:, i_('thigh' + s)])) for s in 'LR'}; fl = np.degrees(np.arctan2((th['L'] + th['R'])[:, 0], -(th['L'] + th['R'])[:, 2])); put('skirtF', 'hips', Rh @ E(col(0, -(np.clip(fl * .92, 0, 80) - .92 * SF0), 0))); put('skirtB', 'hips', Rh @ E(col(0, SB0 + np.clip(spring(.5 * A + 4 * speed, 2.2, .3, loop), -6, 26), 0)))
    INFO.update(R=miss, bent=bent.max(), L=missL, leg=legs); return R, T
def steer(d, q, k=1., lim=.35, start=None):
    """direction q seen across the axis d, turned round it only so fast; where q runs along d the last one is kept"""
    r = q[0] if start is None else start; o = np.zeros_like(q)
    for i in range(len(q)):
        r = r - d[i] * (r @ d[i]); r = r / (np.linalg.norm(r) + 1e-9); x = q[i] - d[i] * (q[i] @ d[i]); m_ = np.linalg.norm(x); de = np.arctan2(np.cross(r, x) @ d[i], r @ x) if m_ > 1e-6 else 0; r = Ro.from_rotvec(d[i] * np.clip(de * k * min(1, m_ * 2.2), -lim, lim)).apply(r); o[i] = r
    return o
def pennant(R, T, W, G, speed, loop, still=False):
    """two joints of cloth at the lance: hangs, streams away from the movement of the lance, ripples; the second half comes later"""
    n = len(W); p1 = G + ap(W, h57('pennant1') - r('itemR')); v = np.gradient(np.concatenate([p1[:-1]] * 3) if loop else p1, axis=0)[n - 1 if loop else 0:][:n] * FPS; v = smooth(v, 1.2, loop) + V(speed, 0, 0); d = nrm(ap(W, D0)); t = np.arange(n) / max(n - 1, 1) * 2 * np.pi; k = max(1, round((n - 1) / 13)); sp = np.linalg.norm(v, axis=1); am = np.clip(sp / 5, .12, 1)
    a = nrm(-Z * 1.0 - v * .42 + V(-.25, .12, 0)); side = np.cross(d, a); a = nrm(a + side * (.22 * am * np.sin(k * t))[:, None]); b = nrm(a + side * (.55 * am * np.sin(k * t - 1.5))[:, None]); a = nrm(spring(a, 3.6, .5, loop)); b = nrm(spring(b, 2.4, .38, loop))
    def fr(c, k):      # the cloth turns round the shaft only as fast as it is pulled: no flips when the lance points along the wind
        x = np.clip((c * d).sum(1), -.9, .55); q = c - d * (c * d).sum(1)[:, None]; r = nrm(q[0] + 1e-9); o = np.zeros((n, 3)); lo_ = 3 if loop else 1
        if not loop: r = nrm(-Z + d[0] * d[0, 2] + 1e-9)
        for rep in range(lo_):
            for i in range(n):
                r = r - d[i] * (r @ d[i]); r = r / (np.linalg.norm(r) + 1e-9); m_ = np.linalg.norm(q[i]); de = np.arctan2(np.cross(r, q[i]) @ d[i], r @ q[i]) if m_ > 1e-6 else 0; r = Ro.from_rotvec(d[i] * np.clip(de * k * min(1, m_ * 1.6), -.42, .42)).apply(r); o[i] = r
        return frame(d * x[:, None] + o * np.sqrt(1 - x * x)[:, None], d) @ frame(C0, D0).T
    A, B = fr(a, .5), fr(b, .32)
    if not loop and not still:      # starts and ends as it hangs in the guard
        a0 = nrm(V(-.25, .12, -1)); q = a0 - d * (d @ a0)[:, None]; x = np.clip(d @ a0, -.9, .55); S0 = Ro.from_matrix(frame(d * x[:, None] + nrm(q + 1e-9) * np.sqrt(1 - x * x)[:, None], d) @ frame(C0, D0).T); w = 1 - bump(n, 0, min(6, n // 3), n - max(5, n // 4), n - 1); mixr = lambda M: (lambda m: (m * Ro.from_rotvec((m.inv() * S0).as_rotvec() * w[:, None])).as_matrix())(Ro.from_matrix(M)); A, B = mixr(A), mixr(B)
    R[:, J('pennant1')] = A; T[:, J('pennant1')] = p1; R[:, J('pennant2')] = B; T[:, J('pennant2')] = p1 + ap(A, h57('pennant2') - h57('pennant1'))
def solve(hp, rq, loop, speed, name, over=None, dead=False):
    hp = shift(hp, tail=col(np.zeros(len(hp['mv'])), TAIL));
    HM = HORSE.solve(hp, loop, speed, name, dead); n = len(HM); Q = {k: v for k, v in HORSE.info.items()}; INFO.update(horse=Q)
    if name.startswith('swept'): HM = tumble(HM, name, 1.05, I35('spine'), HORSE.h('spine'))
    if dead: LOW(HM, over['land'])
    R = np.tile(np.eye(3), (n, 57, 1, 1)); T = np.tile(HEAD57, (n, 1, 1))
    for k, v in HO.items():
        if v: m = HM[:, I35(v)]; R[:, J(k)] = m[..., :3]; T[:, J(k)] = ap(m[..., :3], h57(k)) + m[..., 3]
    # rump cloth: hangs on the hips, pushed out by the thighs, swings with the bounce, blown back at speed
    m = HM[:, I35('hips')]; A = acc_(ap(m[..., :3], h57('clothL')) + m[..., 3], loop)
    for s, y in (('L', 1), ('R', -1)):
        th = ap(np.swapaxes(m[..., :3], 1, 2), nrm(ap(HM[:, I35('shin' + s), :, :3], HORSE.h('shin' + s)) + HM[:, I35('shin' + s), :, 3] - ap(HM[:, I35('thigh' + s), :, :3], HORSE.h('thigh' + s)) - HM[:, I35('thigh' + s), :, 3])); x = np.degrees(np.arctan2(th[:, 0], -th[:, 2])); upr = m[:, 2, 2]; out = spring(3 + .9 * speed + np.maximum(-A[:, 2], 0) * .9 + y * 1.1 * A[:, 1], 2.4, .3, loop); out = np.clip(out, 0, 32) * np.clip(upr, 0, 1); bk = spring(1.8 * speed - .22 * (x - 25), 2.4, .35, loop); R[:, J('cloth' + s)] = m[..., :3] @ E(col(0, np.clip(bk, -8, 26) * np.clip(upr, 0, 1), -y * out)); T[:, J('cloth' + s)] = ap(m[..., :3], h57('cloth' + s)) + m[..., 3]
    rR, rT = rider(rq, HM if not name.startswith('swept') else HORSE.solve(hold(pose(), n), loop), loop, speed); R[:, :24], T[:, :24] = rR, rT
    if over: over['fn'](R, T)
    pennant(R, T, R[:, 20], T[:, 20], speed, loop, dead)
    if dead or name.startswith('swept'): floor_cloth(R, T)
    M = np.zeros((n, 57, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD57)
    if loop: M[-1] = M[0]
    return M
def floor_cloth(R, T):      # a pennant on the ground lies on it
    for j, k in (('pennant1', h57('pennant2') - h57('pennant1')), ('pennant2', C0 * .34)):
        a = J(j)
        if j == 'pennant2': T[:, a] = T[:, J('pennant1')] + ap(R[:, J('pennant1')], h57('pennant2') - h57('pennant1'))
        e = ap(R[:, a], k); L = np.linalg.norm(k); z = T[:, a, 2] + e[:, 2]; bad = z < .015; d = e / L; zz = np.clip((.015 - T[:, a, 2]) / L, -.99, .99); hor = nrm(d * V(1, 1, 0) + 1e-6); nd = np.where(bad[:, None], hor * np.sqrt(1 - zz ** 2)[:, None] + Z * zz[:, None], d); ax = np.cross(d, nd); s = np.linalg.norm(ax, axis=1); R[:, a] = Ro.from_rotvec(ax / np.maximum(s, 1e-9)[:, None] * np.arctan2(s, (d * nd).sum(1))[:, None]).as_matrix() @ R[:, a]
_b = json.load(open(D + '/../out/footman.json')); _r = np.fromfile(D + '/../out/footman.bin', '<f4').reshape(-1, 24, 3, 4).astype(float); G2 = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]])
def footman(name):
    c = next(c for c in _b['clips'] if c['name'] == name); m = _r[c['start']:c['start'] + c['frames']]; R = G2.T @ m[..., :3] @ G2; T = np.einsum('nbij,bj->nbi', R, HF) + m[..., 3] @ G2
    if TAB:      # his arms and legs start from another place than the Footman's
        for u, l, e in (('armL', 'foreL', 'handL'), ('armR', 'foreR', 'handR'), ('thighL', 'shinL', 'footL'), ('thighR', 'shinR', 'footR')):
            i, j, k = [F24.index(x) for x in (u, l, e)]; hF, hN = [np.cross(Q[j] - Q[i], Q[k] - Q[j]) for Q in (HF, R0)]; hN = hN if hN @ hF > 0 or u[0] == 't' else hN
            for p_, q_ in ((i, j), (j, k)): A = frame(HF[q_] - HF[p_], hF) @ frame(R0[q_] - R0[p_], hN).T; R[:, p_] = R[:, p_] @ A
            if u[0] == 'a': R[:, k] = R[:, j]; R[:, k + 1] = R[:, j]
    return R, T
def steady(v):
    """turn vectors without the jump at half a turn"""
    v = v.copy()
    for i in range(1, len(v)):
        l = np.linalg.norm(v[i])
        if l > 1e-6: w = v[i] * (l - 2 * np.pi) / l; v[i] = w if np.linalg.norm(w - v[i - 1]) < np.linalg.norm(v[i] - v[i - 1]) else v[i]
    return v
def fall(name, t0, t1, off, turn=0, j0=8, jl=22, vz=None, lance=((1.5, -1.6), 20, 24)):
    """the rider leaves the saddle at picture t0, flies, lands at t1 beside the horse and comes to rest in the Footman's fall; the lance flies its own way"""
    FR, FT = footman(name); Q = yw([turn])[0]; FR = Q @ FR; c = FT[0, 1] * V(1, 1, 0); FT = (FT - c) @ Q.T + V(*off, 0)
    def fn(R, T):
        n = len(R); k = np.arange(n); j = np.clip(np.where(k < t1, j0 + (jl - j0) * np.clip((k - t0) / (t1 - t0), 0, 1), jl + (k - t1)), 0, len(FR) - 1); a = np.floor(j).astype(int); b = np.minimum(a + 1, len(FR) - 1); w = (j - a)[:, None]
        f = ease(np.clip((k - t0) / (t1 - t0 - 1), 0, 1)); tau = np.clip((k - t0) / FPS, 0, (t1 - t0) / FPS); te = (t1 - t0) / FPS; P0 = T[t0, 1].copy(); v0 = (T[t0, 1] - T[t0 - 2, 1]) * FPS / 2; hf = FT[a, 1] * (1 - w) + FT[b, 1] * w; P1 = FT[jl, 1]; g = 9.81; vz_ = (P1[2] - P0[2] + .5 * g * te * te) / te; lin = np.clip((k - t0) / (t1 - t0), 0, 1); pos = P0 * (1 - lin)[:, None] + P1 * lin[:, None]; pos[:, 2] = P0[2] + vz_ * tau - .5 * g * tau ** 2; pos = np.where((k >= t1)[:, None], hf, pos); pos = np.where((k < t0)[:, None], T[:, 1], pos)
        W0, G0 = R[:, 20].copy(), T[:, 20].copy()
        for q in range(1, 24):
            A = Ro.from_matrix(R[np.minimum(k, t0 + 4), q]); B = Ro.from_matrix(FR[a, q]) * Ro.from_rotvec((Ro.from_matrix(FR[a, q]).inv() * Ro.from_matrix(FR[b, q])).as_rotvec() * w); rv = steady((A.inv() * B).as_rotvec()); R[:, q] = (A * Ro.from_rotvec(rv * f[:, None])).as_matrix()
        T[:, 1] = pos
        for q in range(2, 24): u = F24.index(P24[q]); T[:, q] = T[:, u] + ap(R[:, u], R0[q] - R0[u])
        (lx, ly), ld, l1 = lance; s = t0 + 1; W1 = frame(nrm(E(col(ld, 0, 0))[:, :, 0]), nrm(E(col(ld, 0, 0))[:, :, 1])) @ frame(D0, FORER - D0 * (D0 @ FORER)).T; lin = np.clip((k - s) / (l1 - s), 0, 1); u = Ro.from_matrix(W0[np.minimum(k, s)]); W = u * Ro.from_rotvec((u.inv() * Ro.from_matrix(np.repeat(W1[:1], n, 0))).as_rotvec() * lin[:, None] ** 1.1); p = np.where((k <= s)[:, None], G0, G0[s] * (1 - lin)[:, None] + V(lx, ly, .03) * lin[:, None]); te = (l1 - s) / FPS; ta = np.clip((k - s) / FPS, 0, te); vz = (.03 - G0[s][2] + .5 * g * te * te) / te; p[:, 2] = np.where(k <= s, G0[:, 2], G0[s][2] + vz * ta - .5 * g * ta * ta); after = np.clip((k - l1) / 7., 0, 1); p[:, 2] += .07 * np.sin(np.pi * after) * (k > l1); R[:, 20] = W.as_matrix(); T[:, 20] = p
        d = W.apply(D0); lo = np.minimum(p[:, 2] + d[:, 2] * TIP, p[:, 2] + d[:, 2] * BUTT); T[:, 20, 2] += np.maximum(.02 - lo, 0)
        # nobody lies in the ground
        body = [F24.index(x) for x in ('hips', 'chest', 'head', 'shinL', 'shinR', 'handL', 'handR', 'foreL', 'foreR', 'footL', 'footR')]; z = T[:, body, 2].min(1); T[:, 1:20, 2] += np.maximum(.05 - z, 0)[:, None]; T[:, 21:24, 2] += np.maximum(.05 - z, 0)[:, None]
    return fn
def LOW(HM, land):
    """a dead horse lies on the ground, neither in it nor above it"""
    import doll
    if HORSE.vol is None: v, f, Jj, Wt, c = doll.build(HORSE); HORSE.vol = (v[::3], Jj[::3], Wt[::3])
    keep = ~np.isin(HORSE.vol[1][:, 0], [I35(x) for x in ('flapL', 'flapR', 'sailA', 'sailB', 'tail1', 'tail2', 'earL', 'earR')]); lb = HORSE.low(HM)[:, keep].min(1) + .02; k = ramp(len(HM), land * FPS - 5, land * FPS + 3); HM[..., 2, 3] -= smooth(np.where(lb < 0, lb, lb * k), .8, False)[:, None]
