"""Crossbow on top of the Footman's engine: the body moves as a performance (motion.py), the weapon has a track of its own, both hands follow the weapon.
Joints 0-23 as the Footman, 24 string, 25 limbL, 26 limbR; the bolt is rigid on itemL. Rest measurements of the figure thread, metres, Z up, facing +X, left +Y."""
import sys, os, json, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..'))
import clips as K; from clips import *; from motion import calm, two_bone
FOOT = dict(K.C); C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
_ref = np.load(os.environ.get('REF', os.path.join(D, 'ref.npz'))); D0, U0 = _ref['D0'], _ref['U0']; M0 = np.stack([D0, np.cross(U0, D0), U0], 1); G0 = H('itemR')
P = dict(string=V(.102, -.464, .917), limbL=None, limbR=None, butt=V(-.251, -.440, 1.235), front=V(.129, -.570, .760), stirrup=V(.351, -.588, .556), tail=V(.103, -.462, .920), tip=V(.321, -.536, .648)); RELAX = D0 * .155
P['limbL'] = G0 + M0 @ V(.351, .035, .03); P['limbR'] = G0 + M0 @ V(.351, -.035, .03)      # until the finished figure tells better
if os.path.exists(os.environ.get('MEAS', D + '/measured.json')): P.update({k: np.array(v) for k, v in json.load(open(os.environ.get('MEAS', D + '/measured.json'))).items()})
W_ = {k: M0.T @ (v - G0) for k, v in P.items()}                     # in weapon space: x along the shot, y left, z up
NB = len(HEAD) + 3; HEAD27 = np.concatenate([HEAD, [P['string'], P['limbL'], P['limbR']]]); NAMES27 = NAMES + ['string', 'limbL', 'limbR']
BOREL = nrm(V(1, 0, 0)); FL = nrm(H('handL') - H('foreL')); FR = nrm(H('handR') - H('foreR')); QUIV = V(-.235, .176, 1.80); QF = V(-.255, .105, 1.136)   # top of the quiver at the right hip
ein = lambda M, v: np.einsum('nij,j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v)
def body(p):
    n = N(p); h = H('hips') + p['hip']; q = lambda k: p[k].as_matrix(); s = h + ein(q('hipR'), H('spine') - H('hips')); c = s + ein(q('spR'), H('chest') - H('spine')); return dict(n=n, hip=h, Rh=q('hipR'), C=q('chR'), c=c, sh=c + ein(q('chR'), H('armR') - H('chest')) + ein(q('chR'), p['shR']))
def W(at, pos, yw=0, pt=0, rl=0, follow=0., world=False, eR=(-.3, -1, -.35)):
    """weapon state: a point of the weapon (butt, grip, stirrup) at pos (from the right shoulder in the chest, or on the floor of the world), direction yaw/pitch/roll in the world (pitch + = muzzle down, roll + = its top to the right); follow: turns with the chest"""
    return dict(at=at, pos=V(*pos), a=(yw, pt, rl), f=follow, world=world, eR=nrm(V(*eR)))
def state(b, s):
    a = V(0, 0, 0) if s['at'] == 'grip' else W_[s['at']]; R = Ro.from_euler('ZYX', [s['a']], degrees=True); Cc = Ro.from_matrix(b['C']); m = Ro.concatenate([Cc]).mean(); R = Ro.from_rotvec((Cc * m.inv()).as_rotvec() * s['f']) * Ro.from_quat(np.repeat(R.as_quat(), b['n'], 0)); B = R.as_matrix()
    pos = np.tile(s['pos'], (b['n'], 1)) if s['world'] else b['sh'] + ein(b['C'], s['pos']); return R, pos - ein(B, a), np.tile(s['eR'], (b['n'], 1))
def weigh(n, ts): u = PchipInterpolator(ts, np.arange(len(ts)))(np.clip(np.arange(n), ts[0], ts[-1])) if len(ts) > 1 else np.zeros(n); i = np.clip(u.astype(int), 0, max(len(ts) - 2, 0)); return i, ease(u - i)
CACHE = {}
def spare(p, t, s):
    """the elbow goes where the wrist is spared, but only to places an elbow can go, and not far from the wish"""
    q = at(p, [t, t]); key = tuple(np.round(np.r_[q['chR'].as_quat()[0], q['shR'][0], s['pos'], s['a'], s['eR'], s['world']], 3)) + (s['at'],)
    if key not in CACHE:
        best = None; b = body(q)
        for a in range(-200, -39, 20):
            for z in (-1.2, -.5, .1, .7):
                e = nrm(V(np.cos(np.radians(a)), np.sin(np.radians(a)), z)); x = {**s, 'eR': e}; solve27(q, state(b, x), [(0, 'chest', .1, .2, -.3)], loop=True, weight=0.); _, tw, sw = INFO['R']; c = max(0, tw - 70) + 1.2 * max(0, sw - 55) + 30 * (1 - e @ s['eR'])
                if best is None or c < best[0]: best = (c, e, tw, sw)
        CACHE[key] = best
        if best[2] > 125 or best[3] > 85: print('   wrist strained:', s['at'], s['pos'], s['a'], f'twist {best[2]:.0f} bent {best[3]:.0f}')
    return {**s, 'eR': CACHE[key][1]}
def track(p, *kv):
    """weapon over time: (picture, state) pairs"""
    b = body(p); n = b['n']; S = [state(b, spare(p, t, s)) for t, s in kv]
    if len(S) == 1: return S[0]
    i, w = weigh(n, [t for t, _ in kv]); k = np.arange(n); sel = lambda j, m: (S_ := np.stack([x[m] if m else x[0].as_quat() for x in S]))[j, k]; a, c = Ro.from_quat(sel(i, 0)), Ro.from_quat(sel(i + 1, 0))
    return a * Ro.from_rotvec((a.inv() * c).as_rotvec() * w[:, None]), sel(i, 1) * (1 - w)[:, None] + sel(i + 1, 1) * w[:, None], sel(i, 2) * (1 - w)[:, None] + sel(i + 1, 2) * w[:, None]
# where the left fist is: ('stock', s) under the stock s metres before the grip, ('string',), ('quiver',), ('groove', lift), ('chest', x, y, z) from the left shoulder, ('grip',)
def pull(t): return 1 - t
def lefthand(p, wp, st, m, x=()):
    R, G = wp[:2]; B = R.as_matrix(); n = len(G); b = body(p)
    if m == 'stock': return G + ein(B, W_['front'])
    if m == 'string': return G + ein(B, W_['string'] + V(0, 0, .02)) + ein(B, M0.T @ RELAX) * st[:, None]
    if m == 'quiver': return b['c'] + ein(b['C'], QUIV + V(0, 0, x[0] if x else .04) - H('chest'))
    if m == 'groove': return G + ein(B, (W_['tail'] * .55 + W_['tip'] * .45) + V(0, 0, x[0]))
    if m == 'chest': return b['c'] + ein(b['C'], H('armL') - H('chest') + V(*x))
def solve27(p, wp, left, string=None, bolt=None, loop=False, speed=0., weight=1., eL=(.1, .45, -1), armL=0., loose=None, stiff=0.):
    """-> skin matrices n x 27 x 3 x 4. left: (picture, mode, ...) pairs; string: 0 drawn .. 1 relaxed per picture; bolt: (picture, state) steps, state groove | quiver | hand"""
    n = N(p); st = np.zeros(n) if string is None else np.asarray(string, float); M = solve(p, loop, speed, weight); R = M[..., :3].copy(); T = M[..., 3] + np.einsum('nbij,bj->nbi', R, HEAD); R = np.concatenate([R, np.tile(np.eye(3), (n, 3, 1, 1))], 1); T = np.concatenate([T, np.zeros((n, 3, 3))], 1); Cm = R[:, I('chest')]; c = T[:, I('chest')]
    Rw, G, eR = wp[:3]; B = Rw.as_matrix(); Ww = B @ M0.T
    def arm(s, tgt_item, Wh, bend):
        A = c + ein(Cm, H('arm' + s) - H('chest')) + ein(Cm, p['sh' + s]); L = (np.linalg.norm(H('arm' + s) - H('fore' + s)), np.linalg.norm(H('fore' + s) - H('hand' + s)))
        t = tgt_item - ein(Wh, H('item' + s) - H('hand' + s)); d = t - A; l = np.linalg.norm(d, axis=1, keepdims=True); A = A + d / l * np.clip((l - sum(L) * .88) * .8, 0, .075); bd = nrm(ein(Cm, bend) if np.ndim(bend) == 2 else ein(Cm, np.asarray(bend, float)))
        if not loop and n > 16: bd = calm(nrm(t - A), bd)
        E_, Hn, sd = two_bone(A, t, *L, bd); ru, rl = H('fore' + s) - H('arm' + s), H('hand' + s) - H('fore' + s); rs = np.cross(ru + rl, H('fore' + s) - (H('arm' + s) + H('hand' + s)) / 2); s_ = np.cross(Hn - A, sd); R[:, I('arm' + s)] = frame(E_ - A, s_) @ frame(ru, rs).T; R[:, I('fore' + s)] = frame(Hn - E_, s_) @ frame(rl, rs).T; T[:, I('arm' + s)] = A; T[:, I('fore' + s)] = E_; T[:, I('hand' + s)] = Hn; return float(np.maximum(0, np.linalg.norm(t - A, axis=1) - sum(L)).max())
    def twist(s, Wh, ax):
        rel = Ro.from_matrix(np.swapaxes(R[:, I('fore' + s)], 1, 2) @ Wh).as_quat(); tw = 2 * np.arctan2(rel[:, :3] @ ax, rel[:, 3]); tw = (tw + np.pi) % (2 * np.pi) - np.pi; sw = np.degrees(2 * np.arccos(np.clip(np.hypot(rel[:, :3] @ ax, rel[:, 3]), 0, 1))); R[:, I('fore' + s)] = R[:, I('fore' + s)] @ Ro.from_rotvec(ax * (.5 * tw * ease((np.pi - np.abs(tw)) / 1.3))[:, None]).as_matrix(); return np.degrees(np.abs(tw)).max(), sw.max()
    if stiff:      # crossbow hangs in the fist as in the rest pose, the free swinging arm carries it
        tr = c + ein(Cm, H('armR') - H('chest') + p['hR']); arm('R', tr, Ww, p['eR'])
        for _ in range(4): Ww = R[:, I('foreR')].copy(); arm('R', tr, Ww, p['eR'])
        G = tr; Rw = Ro.from_matrix(Ww @ M0); B = Rw.as_matrix(); eR = p['eR']; wp = (Rw, G, eR)
    tr, Wr = G, Ww
    if loose is not None:
        a = ramp(n, loose, loose + 5)[:, None]; tr = G[int(loose)] * 0 + G * (1 - a) + (c + ein(Cm, H('armR') - H('chest') + p['hR'])) * a; miss = arm('R', tr, Ww, eR * (1 - a) + p['eR'] * a); q1 = Ro.from_matrix(R[:, I('foreR')]); q0 = q1 * (q1[int(loose)].inv() * Ro.from_matrix(Ww[int(loose)])); u_ = np.arange(n) < loose; q0 = Ro.from_quat(np.where(u_[:, None], Ro.from_matrix(Ww).as_quat(), q0.as_quat())); Wr = (q0 * Ro.from_rotvec((q0.inv() * q1).as_rotvec() * a)).as_matrix(); eR = nrm(eR * (1 - a) + p['eR'] * a)
    miss = arm('R', tr, Wr, eR); MS = miss; INFO['R'] = (miss, *twist('R', Wr, FR)); T[:, I('itemR')] = G; R[:, I('itemR')] = Ww; R[:, I('handR')] = Wr
    # left hand: targets of all its modes, blended; the fist turns no more than it must
    ts = [k[0] for k in left]; X = np.stack([lefthand(p, wp, st, k[1], k[2:]) for k in left]); on = np.array([{'stock': 1, 'string': 1, 'groove': .8, 'quiver': .5, 'chest': 0}[k[1]] for k in left]); kk = np.arange(n)
    ax_ = {'stock': V(1, 0, 0), 'string': V(0, 1, 0), 'groove': V(1, 0, 0), 'quiver': V(1, 0, 0), 'chest': V(1, 0, 0)}; AX = np.stack([ein(B, ax_[k[1]]) for k in left])
    if len(left) == 1: tl, w_on, ax = X[0], np.full(n, on[0]), AX[0]
    else: i, w = weigh(n, ts); tl = X[i, kk] * (1 - w)[:, None] + X[i + 1, kk] * w[:, None]; w_on = on[i] * (1 - w) + on[i + 1] * w; ax = nrm(AX[i, kk] * (1 - w)[:, None] + AX[i + 1, kk] * w[:, None] + 1e-6)
    if armL: tl = c + ein(Cm, H('armL') - H('chest') + p['hL'])      # the free arm keeps the swing of the performance
    Wh = R[:, I('foreL')].copy(); el = np.asarray(eL, float)
    for it in range(8):
        miss = arm('L', tl, Wh, el)
        if it == 7: break
        Fm = R[:, I('foreL')]; bo = ein(Fm, BOREL); sg = sg if it else np.sign((np.einsum('ni,ni->n', bo, ax) * w_on).sum() + 1e-9); v = np.cross(bo, sg * ax); s_ = np.linalg.norm(v, axis=1); an = np.arctan2(s_, np.einsum('ni,ni->n', bo, sg * ax)); an = np.minimum(an, 1.15) * w_on; Wn = Ro.from_rotvec(v / np.maximum(s_, 1e-6)[:, None] * an[:, None]) * Ro.from_matrix(Fm); Wo = Ro.from_matrix(Wh); Wh = (Ro.from_rotvec((Wn * Wo.inv()).as_rotvec() * (.6 if it else 1.)) * Wo).as_matrix()
    GAP = np.linalg.norm(T[:, I('handL')] + ein(Wh, H('itemL') - H('handL')) - tl, axis=1); INFO['gap'] = (GAP[w_on > .95].max() if (w_on > .95).any() else 0); INFO['L'] = (miss, *twist('L', Wh, FL)); R[:, I('handL')] = Wh
    # bolt
    tl_ = T[:, I('handL')] + ein(Wh, H('itemL') - H('handL')); rest = H('itemL'); gr = (Ww, G + ein(Ww, rest - G0)); bd = nrm(P['tip'] - P['tail']); mid = P['tail'] * .75 + P['tip'] * .25; Rh, hp = R[:, I('chest')], T[:, I('chest')]
    q0 = frame(QUIV - QF, V(1, 0, 0)) @ frame(bd, U0).T; qv = (Rh @ q0, hp + ein(Rh, QF - H('chest')) + ein(Rh @ q0, rest - P['tail']))      # head down in the quiver
    hb = Wh @ frame(BOREL * sg, FL).T.T @ frame(bd, U0).T; hnd = (hb, tl_ + ein(hb, rest - mid)); st_ = dict(groove=gr, quiver=qv, hand=hnd); steps = bolt or [(0, 'groove')]; RB, TB = [x.copy() for x in st_[steps[0][1]]]
    for (t, k), nx in zip(steps, steps[1:] + [(n, None)]): RB[t:nx[0]], TB[t:nx[0]] = st_[k][0][t:nx[0]], st_[k][1][t:nx[0]]
    for t, k in steps[1:]:
        if k == 'groove':      # laid in, not snapped in
            for j, f in ((t - 2, .33), (t - 1, .67)): a = Ro.from_matrix(RB[j]); RB[j] = (Ro.from_rotvec((Ro.from_matrix(gr[0][j]) * a.inv()).as_rotvec() * f) * a).as_matrix(); TB[j] = TB[j] * (1 - f) + gr[1][j] * f
    R[:, I('itemL')], T[:, I('itemL')] = RB, TB
    for j, k in ((NB - 3, 'string'), (NB - 2, 'limbL'), (NB - 1, 'limbR')):
        R[:, j] = Ww; o = np.tile(P[k] - G0, (n, 1)) + (RELAX * st[:, None] if k == 'string' else 0); T[:, j] = G + ein(Ww, o)
        if k != 'string': R[:, j] = Ww @ Ro.from_rotvec(U0 * np.radians((-9 if k == 'limbL' else 9) * st)[:, None]).as_matrix()
    if not weight:      # the cloth of a lying body lies along his legs instead of standing up
        up = R[:, I('hips'), 2, 2]; w = ease(np.clip((.85 - up) / .5, 0, 1)); from scipy.ndimage import gaussian_filter1d as gf; w = gf(w, 2.5, mode='nearest') * ease(np.arange(n) / 6)
        for k, th, sg in (('skirtF', ('thighL', 'thighR'), 1), ('skirtB', ('thighL', 'thighR'), -1)):
            d = nrm(sum(nrm(T[:, I(a.replace('thigh', 'shin'))] - T[:, I(a)]) for a in th)); z = np.maximum(T[:, I(k), 2], .05); d[:, 2] = np.where(w > .5, np.clip(d[:, 2], -(z - .03) / .6, .0), d[:, 2]); d = nrm(gf(d, 2.5, axis=0, mode='nearest')); Q = frame(-d, ein(R[:, I('hips')], V(1, 0, 0))) @ frame(V(0, 0, 1), V(1, 0, 0)).T; a_ = Ro.from_matrix(R[:, I(k)]); R[:, I(k)] = (a_ * Ro.from_rotvec((a_.inv() * Ro.from_matrix(Q)).as_rotvec() * w[:, None])).as_matrix()
    M = np.zeros((n, NB, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, HEAD27)
    if loop: M[-1] = M[0]
    return M
INFO = {}
def write(want=()):
    G2K = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); js = dict(fps=FPS, joints=NB, names=NAMES27, clips=[]); data = []; at_ = 0; _sel = np.flatnonzero(~np.isin(K._dom, [I('itemL'), I('itemR')])); pts = np.array([W_['butt'], W_['stirrup'], [.30, .33, .03], [.30, -.33, .03]])
    for name in C:
        if want and name not in want: continue
        fn, loop, meta = C[name]; p, wp, left, e = fn(); e = {**meta, **e}; kw = {k: e.pop(k) for k in ('string', 'bolt', 'eL', 'armL', 'loose', 'stiff') if k in e}; sp = e.get('speed', 0); dead = name.startswith('death'); M = solve27(p, wp, left, loop=loop, speed=sp if name[:3] in ('run', 'pan') else sp * .6, weight=0. if dead else 1., **kw); assert np.isfinite(M).all(), name
        g = np.einsum('nij,kj->nki', wp[0].as_matrix(), pts) + wp[1][:, None]
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .18))
        R = G2K @ M[..., :3] @ G2K.T; T = M[..., 3] @ G2K.T
        if not name.startswith('swept'):
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()): T1 = K.ground('run' if name == 'panic' else name, R, T, loop)
            if dead: free = wp[3] if len(wp) > 3 else None; dz = T1 - T; T2 = T1.copy(); w = np.zeros(len(T)) if free is None else free; T2[:, [20, NB - 3, NB - 2, NB - 1] + ([13] if 'bolt' not in kw else [])] = T[:, [20, NB - 3, NB - 2, NB - 1] + ([13] if 'bolt' not in kw else [])] + (dz[:, :1] * (1 - w)[:, None, None]); T1 = T2
            T = T1
        print(f"{name:9s} {len(M):4d} fist off {INFO['gap']*100:4.1f} cm  right: short {INFO['R'][0]*100:.0f} cm, twist {INFO['R'][1]:.0f}, bent {INFO['R'][2]:.0f}   left: short {INFO['L'][0]*100:.0f} cm, twist {INFO['L'][1]:.0f}, bent {INFO['L'][2]:.0f}   weapon lowest {g[..., 2].min():+.2f}" + (f'  speed {sp:.2f}' if sp else '')); data.append(np.concatenate([R, T[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at_, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at_ += len(M)
    np.concatenate(data).tofile(os.environ.get('XOUT', D + '/out') + '/harp.bin'); json.dump(js, open(os.environ.get('XOUT', D + '/out') + '/harp.json', 'w'), indent=1); print(at_, 'pictures', len(js['clips']), 'clips')
