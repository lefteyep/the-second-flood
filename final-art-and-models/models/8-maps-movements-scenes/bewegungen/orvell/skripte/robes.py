"""Long clothes, hair and braids of the Silentwing: every strip hangs by gravity, lags behind the body, flies back when she runs, is pushed aside by legs and trunk and never goes through the floor. Baked into the clips, the game needs no physics.
Use: umotion.EXTRA.append(robes) after FIG is set. A performance may carry p['v'] (speed, m/s) and p['lift'] (0..1 per picture: cloth and hair rise by magic)."""
from umotion import *
from scipy.ndimage import gaussian_filter1d as gf
T_ = lambda M: np.swapaxes(M, 1, 2); ein = lambda M, v: np.einsum('nij,j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v)
def minrot(a, b):
    """smallest rotation that takes a to b, per picture"""
    x = np.cross(a, b); l = np.linalg.norm(x, axis=1); an = np.arctan2(l, (a * b).sum(1)); return Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * an[:, None]).as_matrix()
def cont(v):
    """turning vectors without a jump where the turn passes half a circle"""
    v = v.copy()
    for t in range(1, len(v)):
        l = max(np.linalg.norm(v[t]), 1e-9); o = v[t] * (1 - 2 * np.pi / l)
        if np.linalg.norm(o - v[t - 1]) < np.linalg.norm(v[t] - v[t - 1]): v[t] = o
    return v
def calmframe(Q):
    """turns with the body but stays upright; on a lying body it turns wholly with it"""
    q = Ro.from_matrix(Q); h = np.arctan2(Q[:, 1, 0], Q[:, 0, 0]); y = Ro.from_rotvec(h[:, None] * Z); w = 1 - ease(np.clip((Q[:, 2, 2] - .35) / .4, 0, 1)); return (y * Ro.from_rotvec((y.inv() * q).as_rotvec() * w[:, None])).as_matrix(), w
def robes(R, T, p, loop, weight):
    n = len(R); S = lambda x: gf(x, 1.6, axis=0, mode='wrap' if loop else 'nearest') if n > 8 else x
    def acc(x):
        if n < 6: return x * 0
        y = np.concatenate([x[:-1], x[:-1], x]) if loop else x; a = np.clip(np.gradient(np.gradient(y, axis=0), axis=0) * FPS * FPS, -25, 25); return a[n - 1:2 * n - 1] if loop else a
    v = float(p.get('v', 0)); lift = np.broadcast_to(np.asarray(p.get('lift', 0.), float), n)[:, None]
    def sway(b, g, f, wind): a = acc(T[:, I(b)]) * V(1, 1, 0); s = np.stack([spring(np.clip(-g * a[:, i] - (wind * v if i == 0 else 0), -.9, .9), f, .32, loop) for i in (0, 1)] + [0 * a[:, 0]], 1) if n > 4 else a * 0; return s * (1. if weight else .5)
    legs = []
    for s in 'LR':
        pts = [T[:, I(x + s)] for x in ('thigh', 'shin', 'foot', 'toes')]
        for i, (a, b, r0, r1, k) in enumerate(((pts[0], pts[1], .115, .085, 7), (pts[1], pts[2], .085, .075, 7), (pts[2], pts[3], .075, .055, 3))): legs += [(a + (b - a) * t, r0 + (r1 - r0) * t) for t in np.linspace(0, 1, k)]
    trunk = [(T[:, I('hips')] + ein(R[:, I('hips')], V(0, 0, -.06)), .165), (T[:, I('hips')], .15), (T[:, I('spine')], .125), (T[:, I('chest')], .13), (T[:, I('chest')] + ein(R[:, I('chest')], V(0, 0, .12)), .135), (T[:, I('neck')], .07)]
    def push(Q, o, t, W, things, more=0.):
        m = np.zeros(n)
        for c, r in things: e = Q - c; eo = (e * o).sum(1); et = (e * t).sum(1); w = ease(np.clip(1.25 * (1 - (et / W) ** 2), 0, 1)) * ease(np.clip(1.4 * (1 - (e[:, 2] / .26) ** 2), 0, 1)); m = np.maximum(m, np.maximum(0, r + more - eo) * w)
        return m[:, None]
    def floor(Q, o): d = np.maximum(0, .025 - Q[:, 2:3]); return Q + V(0, 0, 1) * d + o * d * V(1, 1, 0)
    # a dead body: after the fall every strip sinks until it lies on the floor or on the body, broad side up
    q_ = T[:, I('chest'), 2] < FIG.get('lie', .46); lies = None
    if not loop and n > 40 and q_[-1]: f0 = int(np.argmax(q_)); lies = ease(np.clip((np.arange(n) - f0) / 15, 0, 1))
    cloth = []; balls = lambda: (np.array([c[-1] for c, _ in trunk + legs + cloth]), np.array([r for _, r in trunk + legs + cloth]))
    def lay(M, r, d, A, L, ow, W, more, tw):
        c, rad = balls(); h = np.arctan2(d[-1, 1], d[-1, 0]); best = None
        for y in np.radians(np.arange(-60, 61, 10)):
            for e in np.radians(np.arange(-88, 30, 4)):
                v = V(np.cos(e) * np.cos(h + y), np.cos(e) * np.sin(h + y), np.sin(e)); sd = V(-np.sin(h + y), np.cos(h + y), 0); P = np.array([A[-1] + v * L * t + sd * W * .4 * x for t in (.35, .7, 1.) for x in (-1, 0, 1)])
                if A[-1, 2] + v[2] * L < .025: continue
                cost = 3 * np.maximum(0, rad + .02 - np.linalg.norm(P[:, None] - c[None], axis=2)).max(1).sum() + (A[-1, 2] + v[2] * L) + .10 * (y / .7) ** 2 + .10 * abs(np.sin(e) + .3)
                if best is None or cost < best[0]: best = (cost, v)
        if best is None: return M, d
        v = best[1]; q = minrot(d[-1:], v[None])[0] @ M[-1]; o = q @ (M[-1].T @ ow[-1]); o = nrm(o - v * (o @ v)); up = nrm(Z - v * v[2]); up = up if o @ up > -.25 else -up; an = np.arctan2(np.cross(o, up) @ v, o @ up); q = Ro.from_rotvec(v * an * tw).as_matrix() @ q
        a = Ro.from_matrix(M); z = Ro.from_matrix(np.broadcast_to(q, M.shape)); M = (a * Ro.from_rotvec((a.inv() * z).as_rotvec() * lies[:, None])).as_matrix(); return M, ein(M, r)
    def strip(names, tip, parent, F, o, W, g, f, wind, things, more=0., side=None, aim=None, lft=1.):
        """names: one or two joints, tip: rest point of the free end, o: outward in the frame F"""
        k = len(names); P0 = [H(x) for x in names] + [np.array(tip, float)]; o = nrm(np.array(o, float)); ow = ein(F, o); tw = np.cross(np.broadcast_to(Z, ow.shape), ow); s = sway(parent, g, f, wind) + lift * lft * (.55 * ow + V(0, 0, .30)); fall = np.clip(1 - np.abs(F[:, 2, 2]) * 1.6, 0, 1)[:, None]; A = T[:, I(parent)] + ein(R[:, I(parent)], P0[0] - H(parent))
        for i, b in enumerate(names):
            d0 = P0[i + 1] - P0[i]; L = np.linalg.norm(d0); r = ein(F, d0 / L); d = nrm(r + s * (.55 if i == 0 and k > 1 else 1.) - Z * fall * (.5 + .5 * i)) if aim is None or i else nrm(aim - A); Q = A + L * d
            for _ in range(2):
                m = np.maximum(push(Q, ow, tw, W, things, more), 1.5 * push(A + (Q - A) * .55, ow, tw, W, things, more)); Q = Q + ow * m
                if side is not None: Q = Q + ein(F, V(0, side, 0)) * m * .45      # the front of the coat parts for the leg
                Q = A + L * nrm(Q - A); Q = floor(Q, ow); Q = A + L * nrm(Q - A)
            d = nrm(S(nrm(Q - A)));  d = d if not loop else np.concatenate([d[:-1], d[:1]]); M = minrot(r, d) @ F
            if lies is not None: M, d = lay(M, d0 / L, d, A, L, ow, W, more, .6 if i == 0 and k > 1 else 1.)
            R[:, I(b)] = M; T[:, I(b)] = A; A = A + L * d
    Fh, wh = calmframe(R[:, I('hips')]); Fc, _ = calmframe(R[:, I('chest')]); Fd, _ = calmframe(R[:, I('head')]); e_ = FIG.get('tips', {}); wl = np.clip(1 - np.abs(R[:, I('chest'), 2, 2]) * 1.6, 0, 1)
    for s, y in (('L', 1), ('R', -1)) if 'rFL' in NAMES else ():
        own = legs
        for k, a, sd in (('F', 30, .8 * y), ('S', 90, None), ('B', 150, None)):
            if 'r' + k + s not in NAMES: continue
            c, q = np.cos(np.radians(a)), np.sin(np.radians(a)); strip(['r' + k + s, 'u' + k + s], e_['u' + k + s], 'hips', Fh, (c, y * q, 0), .15, .026, 2.1, .045, own, .015, sd)
    body = trunk + legs
    if 'quiver' in FIG: q0, q1, r_ = [np.array(x, float) for x in FIG['quiver']]; body = body + [(T[:, I('hips')] + ein(R[:, I('hips')], q0 + (q1 - q0) * t - H('hips')), float(r_)) for t in np.linspace(0, 1, 8)]      # the cape lies over the quiver
    if FIG.get('robe') and lies is not None:      # capes that otherwise move by the pose: only on the dead body
        strip(['capeA', 'capeB'], e_['capeB'], 'chest', Fc, (-1, 0, 0), .40, .040, 1.5, .115, body, .05)
        for k, a in (('skirtF', 1), ('skirtB', -1)): strip([k], e_[k], 'hips', Fh, (a, 0, 0), .20, .026, 2.1, .045, legs, .015)
    if 'capeSL' in NAMES:
        if FIG.get('capeover') and lies is not None and R[-1, I('chest'), 2, 0] < .5:      # the cape of a dead man lies on his coat, not under it
            row = []
            for x in ('SL', 'BL', 'BR', 'SR'):
                a, b = T[:, I('r' + x)], T[:, I('u' + x)]; c = b + ein(R[:, I('u' + x)], np.array(e_['u' + x], float) - H('u' + x)); row.append([a + (b - a) * t for t in (.4, .7)] + [b + (c - b) * t for t in (0, .25, .5, .75, 1.)])
            for i in range(3): cloth += [(row[i][k] + (row[i + 1][k] - row[i][k]) * t, .06) for k in range(7) for t in (0, .33, .67)]
            cloth += [(q, .06) for q in row[3]]; body = body + cloth; lies = None
        strip(['capeA', 'capeB'], e_['capeB'], 'chest', Fc, (-1, 0, 0), .26, .040, 1.5, .115, body, .05)
        for s, y in (('L', 1), ('R', -1)): strip(['capeS' + s, 'capeT' + s], e_['capeT' + s], 'chest', Fc, (-.75, y * .66, 0), .22, .040, 1.4, .115, body, .05)
    if 'hair1' in NAMES: strip(['hair1', 'hair2'], e_['hair2'], 'head', Fc, (-1, 0, 0), .20, .030, 1.9, .075, trunk, .075, lft=.8)
    if 'sleeveL' in NAMES:
        for s in 'LR':      # the hanging part of the wide sleeves: goes with the direction of the forearm, not with its turn, and always falls straight down, a little late
            b = 'sleeve' + s; q0 = nrm(H('hand' + s) - H('fore' + s)); q1 = nrm(T[:, I('hand' + s)] - T[:, I('fore' + s)]); Q = minrot(ein(Fc, q0), q1) @ Fc; A = T[:, I('fore' + s)] + ein(R[:, I('fore' + s)], H(b) - H('fore' + s)); rest = np.array(e_[b], float) - H(b); L = np.linalg.norm(rest); r = ein(Q, rest / L)
            d = -Z * 1. + sway('hand' + s, .040, 1.7, .06) + lift * .7 * nrm(A - T[:, I('chest')]) * V(1, 1, .3) + 1.2 * wl[:, None] * r; d = nrm(d); ow = nrm((A - T[:, I('spine')]) * V(1, 1, 0) + 1e-6); tw = np.cross(np.broadcast_to(Z, ow.shape), ow)
            for _ in range(2): P1 = A + L * d; P1 = P1 + ow * push(P1, ow, tw, .2, trunk + legs, .03); P1 = floor(P1, ow); d = nrm(P1 - A)
            d = nrm(S(d)); d = d if not loop else np.concatenate([d[:-1], d[:1]]); R[:, I(b)] = minrot(r, d) @ Q; T[:, I(b)] = A
    if 'braidAL' in NAMES:
        for s, y in (('L', 1), ('R', -1)): strip(['braid' + k + s for k in 'ABC'], e_['braidC' + s], 'head', Fc, (1, 0, 0), .20, .016, 2.6, .035, trunk, .02, aim=T[:, I('chest')] + ein(R[:, I('chest')], H('braidB' + s) - H('chest')) * 1., lft=.35)
    if 'braid1' in NAMES: strip(['braid1', 'braid2', 'braid3'], e_['braid3'], 'head', Fc, (1, 0, 0), .20, .016, 2.4, .035, trunk, .02, aim=T[:, I('chest')] + ein(R[:, I('chest')], H('braid2') - H('chest')), lft=.35)
    if FIG.get('panel'):      # one long cloth panel in front and one behind: lies on the coat, between its two halves
        for b, k, sg in (('skirtF', 'F', 1), ('skirtB', 'B', -1)):
            tip = sum(T[:, I('u' + k + s)] + ein(R[:, I('u' + k + s)], np.array(e_['u' + k + s], float) - H('u' + k + s)) for s in 'LR') / 2; mid = (T[:, I('u' + k + 'L')] + T[:, I('u' + k + 'R')]) / 2; P0 = H(b); r = ein(Fh, nrm(np.array(e_[b], float) - P0)); A = T[:, I('hips')] + ein(R[:, I('hips')], P0 - H('hips'))
            d = nrm(.5 * nrm(tip - A) + .5 * nrm(mid - A) + sg * .09 * ein(Fh, V(1, 0, 0))); M = minrot(r, d) @ Fh
            if lies is not None: q_ = np.array(e_[b], float) - P0; M, d = lay(M, nrm(q_), d, A, np.linalg.norm(q_), ein(Fh, V(sg, 0, 0)), .12, .03, 1.)
            R[:, I(b)] = M; T[:, I(b)] = A
    if 'padL' in NAMES:      # shoulder feathers: 60 % of the way with the upper arm
        c = R[:, I('chest')]
        for s in 'LR': m_ = np.swapaxes(c, 1, 2) @ R[:, I('arm' + s)]; dA = nrm(H('fore' + s) - H('arm' + s)); q = Ro.from_matrix(minrot(np.broadcast_to(dA, (n, 3)), ein(m_, dA))); rv = cont(q.as_rotvec()); R[:, I('pad' + s)] = c @ Ro.from_rotvec(rv * FIG.get('pad', .6)).as_matrix(); T[:, I('pad' + s)] = T[:, I('chest')] + ein(c, H('pad' + s) - H('chest'))
    if 'hood' in NAMES: hd, nk = R[:, I('head')], R[:, I('neck')]; q = Ro.from_matrix(nk) * Ro.from_rotvec((Ro.from_matrix(nk).inv() * Ro.from_matrix(hd)).as_rotvec() * .75); R[:, I('hood')] = q.as_matrix(); T[:, I('hood')] = T[:, I('head')] + ein(hd, H('hood') - H('head'))
    if 'beard' in NAMES: strip(['beard'], e_['beard'], 'jaw', Fc, (1, 0, 0), .14, .020, 2.4, .04, trunk, .02, lft=.35)
