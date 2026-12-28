"""Movement engine for four-legged figures (35 joints of the Dunefang race).
Kit space: metres, Z up, the animal looks along +X, its left is +Y. Angles in degrees as (yaw, pitch, roll); pitch + = nose down, yaw + = to the left.
A pose: mv trunk offset, hip / chest / neck / head turns in the world, jaw, tail (yaw, pitch), ear (+ = laid back), feet FL FR HL HR = toe offset x y z from the rest place + heel lift + yaw,
fr = how far each foot follows the trunk instead of the ground (0..1), used when a leg is thrown about (death)."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from motion import tumble, tremble, Ro, V, nrm, frame, two_bone, spring, ease, ramp, bump, curve, FPS, PchipInterpolator
from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
from masse import NAMES, PAR, SPECIES
D = os.path.dirname(os.path.abspath(__file__)); NB = 35; I = NAMES.index; X, Y, Z = np.eye(3); FEET = ('FL', 'FR', 'HL', 'HR'); LEG = {'FL': ('arm', 'fore', 'paw', 'toesF', 'L'), 'FR': ('arm', 'fore', 'paw', 'toesF', 'R'), 'HL': ('thigh', 'shin', 'hock', 'toesH', 'L'), 'HR': ('thigh', 'shin', 'hock', 'toesH', 'R')}
E = lambda a: Ro.from_euler('ZYX', np.atleast_2d(a), degrees=True).as_matrix(); ap = lambda M, v: np.einsum('nij,j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v)
def smooth(x, sig, loop):
    if not loop: return gf(x, sig, axis=0, mode='nearest')
    y = gf(x[:-1], sig, axis=0, mode='wrap'); return np.concatenate([y, y[:1]])
SIZE = dict(mv=3, hip=3, chest=3, neck=3, head=3, jaw=1, tail=2, ear=1, fr=4, FL=5, FR=5, HL=5, HR=5)
def pose(**k): return {a: np.broadcast_to(np.asarray(k.get(a, 0.), float), (n,)).copy() for a, n in SIZE.items()}
def but(p, **k):
    """same pose, some things replaced; a name ending in _ is added on top"""
    o = {a: v.copy() for a, v in p.items()}
    for a, v in k.items():
        if a.endswith('_'): o[a[:-1]] = o[a[:-1]] + np.asarray(v, float)
        else: o[a] = np.broadcast_to(np.asarray(v, float), (SIZE[a],)).copy()
    return o
LEAD = dict(head=-1.4, neck=-1., chest=-.5, hip=0., mv=0., jaw=0., tail=2., ear=-1.)
def seq(n, *kv, lead=1.):
    t = np.array([k for k, _ in kv], float); o = {}; x = np.arange(n)
    for k in SIZE: s = t + LEAD.get(k, 0) * lead * ((t > 0) & (t < n - 1)); o[k] = PchipInterpolator(s, np.array([p[k] for _, p in kv]), axis=0)(np.clip(x, s[0], s[-1]))
    return o
def hold(p, n): return {k: np.repeat(p[k][None], n, 0) for k in SIZE}
def col(*a): n = max(np.size(x) for x in a); return np.stack([np.broadcast_to(np.asarray(x, float), n) for x in a], 1)
def shift(p, **k):
    o = dict(p)
    for a, v in k.items(): o[a] = o[a] + v
    return o
def noise(n, amp, seed, f=(1, 2, 3)): r = np.random.default_rng(seed); t = np.arange(n) / (n - 1) * 2 * np.pi; return amp * sum(r.normal() * np.sin(k * t + r.uniform(0, 6.28)) / k for k in f)
def hop(p, foot, a, b, h=.10, tilt=45):
    """this foot is lifted between pictures a and b while it travels"""
    n = len(p['mv']); q = np.clip((np.arange(n) - a) / (b - a), 0, 1); s = np.sin(np.pi * q ** .85); o = dict(p); o[foot] = p[foot] + col(0 * s, 0, h * s, tilt * np.sin(np.pi * q ** .7), 0); return o

class Beast:
    def __init__(self, name):
        self.name = name; m = self.m = SPECIES[name]; self.H = np.zeros((NB, 3)); H = self.H; wf, wh = m['wf'], m['wh']
        def put(n, k, y=0.): H[I(n)] = (m[k][0], y, m[k][1])
        for n in ('hips', 'spine', 'chest', 'neck1', 'neck2', 'head'): put(n, n)
        for s, g in (('L', 1), ('R', -1)):
            put('blade' + s, 'blade', g * wf * .55); put('arm' + s, 'arm', g * wf * .95)
            for n in ('fore', 'paw'): put(n + s, n, g * wf)
            put('toesF' + s, 'toesF', g * wf); put('thigh' + s, 'thigh', g * wh * .85)
            for n in ('shin', 'hock'): put(n + s, n, g * wh)
            put('toesH' + s, 'toesH', g * wh); h, w = m['head'], np.subtract(m['nose'], m['head']); H[I('ear' + s)] = (h[0] - .02, g * m['skull'] * .62, h[1] + m['skull'] * .75); H[I('flap' + s)] = (m['spine'][0] + .15, g * m['girth'] * .75, m['spine'][1] + .05)
        w = np.subtract(m['nose'], m['head']); H[I('jaw')] = (m['head'][0] + w[0] * .12, 0, m['head'][1] + w[1] * .12 - m['skull'] * .45); H[I('mouth')] = (m['head'][0] + w[0] * .8, 0, m['head'][1] + w[1] * .8 - .03)
        H[I('sailA')] = (m['chest'][0] - .05, 0, m['chest'][1] + m['girth'] * .75); H[I('sailB')] = (m['spine'][0] - .08, 0, m['spine'][1] + m['girth'] * .7); H[I('tail1')] = (m['tail'][0], 0, m['tail'][1]); H[I('tail2')] = (m['tail'][0] - m['taillen'] * .45, 0, m['tail'][1] - m['taillen'] * .30)
        for n, p in m.get('over', {}).items(): H[I(n)] = p   # joints read off the finished body
        self.leg = m['arm'][1]; self.info = {}; self.vol = None
    def h(self, n): return self.H[I(n)]
    def solve(self, p, loop=False, speed=0., name='', dead=False):
        H, h, m = self.H, self.h, self.m; n = len(p['mv']); p = {k: v.copy() for k, v in p.items()}; L = np.linalg.norm(h('chest') - h('hips')); c0 = .45 * h('hips') + .55 * h('chest'); R = np.tile(np.eye(3), (n, NB, 1, 1)); T = np.zeros((n, NB, 3)); T[:] = H; info = dict(short=0, tilt=0, drop=0)
        drop = np.zeros((n, 2)); xt = {f: np.zeros(n) for f in FEET}
        def trunk():
            tl = np.degrees(np.arctan2(drop[:, 0] - drop[:, 1], L)); hp = p['hip'] + col(0, tl, 0); cp = p['chest'] + col(0, tl, 0); Rh, Rc = E(hp), E(cp); Rs = E((hp + cp) / 2); hs = np.zeros((n, 3)); sp = hs + ap(Rh, h('spine') - h('hips')); ch = sp + ap(Rs, h('chest') - h('spine')); c = .45 * hs + .55 * ch; o = c0 + p['mv'] - col(0, 0, .55 * drop[:, 0] + .45 * drop[:, 1]) - c
            for b, r, t in (('hips', Rh, hs + o), ('spine', Rs, sp + o), ('chest', Rc, ch + o)): R[:, I(b)] = r; T[:, I(b)] = t
            return cp
        def child(b, a, r): R[:, I(b)] = r; T[:, I(b)] = T[:, I(a)] + ap(R[:, I(a)], h(b) - h(a))
        def limb(up, lo, en, A, tgt, bend):
            ru, rl = h(lo) - h(up), h(en) - h(lo); rs = h(lo) - (h(up) + h(en)) / 2; K, F, s = two_bone(A, tgt, np.linalg.norm(ru), np.linalg.norm(rl), bend); s_ = np.cross(F - A, s); rs = np.cross(ru + rl, rs); return K, F, frame(K - A, s_) @ frame(ru, rs).T, frame(F - K, s_) @ frame(rl, rs).T
        def legs(final=False):
            need = np.zeros((n, 2))
            for f in FEET:
                a, b, c, d, s = LEG[f]; g = 1 if s == 'L' else -1; front = f[0] == 'F'; q = p[f]; w = p['fr'][:, FEET.index(f)]; base = 'chest' if front else 'hips'; up, lo, en, toe = a + s, b + s, c + s, d + s
                gt = h(toe) + q[:, :3]; bt = T[:, I(base)] + ap(R[:, I(base)], h(toe) - h(base)) + ap(R[:, I(base)], q[:, :3]); t = gt * (1 - w)[:, None] + bt * w[:, None]; Rb = R[:, I(base)]
                if dead: t[:, 2] = np.maximum(t[:, 2], h(toe)[2])   # paws of a falling body slide over the ground, not through it
                on = (q[:, 2] < .012) & (w < .3)
                if front:   # the shoulder blade swings with the leg and is pushed up over a leg that carries: the rolling shoulders of a predator
                    bl = 'blade' + s; B = T[:, I('chest')] + ap(Rb, h(bl) - h('chest')); rel = np.einsum('nji,nj->ni', Rb, t - B)[:, 0] - (h(toe) - h(bl))[0]; sw = -m['swing'] * np.tanh(rel / (.42 * self.leg)); lift = smooth(on * 1., 1.1, loop) - .5; B = B + ap(Rb, V(1, 0, 0)) * (.055 * self.leg * np.tanh(rel / (.4 * self.leg)))[:, None] + ap(Rb, Z) * (.045 * self.leg * lift)[:, None]
                    R[:, I(bl)] = Rb @ E(col(0, sw, 0)); T[:, I(bl)] = B; A = B + ap(R[:, I(bl)], h(up) - h(bl))
                else: A = T[:, I('hips')] + ap(Rb, h(up) - h('hips'))
                yw = q[:, 4]; Rf = lambda tl: (E(col(yw, tl, 0)) * (1 - w)[:, None, None] + (Rb @ E(col(yw, tl, 0))) * w[:, None, None])
                def orth(M): u, _, v = np.linalg.svd(M); return u @ v
                l1, l2 = np.linalg.norm(h(lo) - h(up)), np.linalg.norm(h(en) - h(lo)); full = (l1 + l2) * .985; v0 = h(en) - h(toe); cand = np.r_[0, np.ravel([[x, -x] for x in np.arange(4, 61, 4)])]; cand = cand[(cand > -26)]; best = np.zeros(n); done = np.zeros(n, bool); sh = np.full(n, 9.)
                for x in cand:   # lifting the heel makes the leg longer; use as little of it as needed
                    k = t + ap(orth(Rf(q[:, 3] + x)), v0); e = np.linalg.norm(k - A, axis=1) - full; ok = (e <= 0) & ~done; best[ok] = x; done |= ok; b2 = ~done & (e < sh); best[b2] = x; sh = np.minimum(sh, e)
                x = smooth(best, 1.0, loop); xt[f] = x; Rp = orth(Rf(q[:, 3] + x)); k = t + ap(Rp, v0); e = np.maximum(np.linalg.norm(k - A, axis=1) - full, 0); j = 0 if front else 1; need[:, j] = np.maximum(need[:, j], e * on)
                bend = ap(Rb, V(-1, .10 * g, 0) if front else V(1, .22 * g, .1)) + (w * (name == 'death2'))[:, None] * V(0, 1.5 * g, .1 if front else -.1); K, F, RU, RL = limb(up, lo, en, A, k, bend); air = np.clip(q[:, 2] / (.06 * self.leg), 0, 1); air = np.maximum(air, w); Rt = orth((E(col(yw, 0, 0)) * (1 - air)[:, None, None] + (Rp @ E(col(0, 12, 0))) * air[:, None, None]))
                R[:, I(up)], R[:, I(lo)], R[:, I(en)], R[:, I(toe)] = RU, RL, Rp, Rt; T[:, I(up)], T[:, I(lo)], T[:, I(en)] = A, K, F; T[:, I(toe)] = F - ap(Rp, v0)
                if final: info['short'] = max(info['short'], (e * on).max() * 100); info['air'] = max(info.get('air', 0), (e * ~on).max() * 100); info['tilt'] = max(info['tilt'], np.abs(x * on).max())
            return need
        for it in range(10):   # the trunk sinks where a carrying leg would be too short
            cp = trunk(); need = legs()
            if need.max() < .002: break
            wide = np.stack([mf(need[:, j], 3, mode='wrap' if loop else 'nearest') for j in (0, 1)], 1); drop += smooth(wide, 1.2, loop) * 1.15
        cp = trunk(); legs(True); info['drop'] = drop.max() * 100
        # neck and head: the eyes stay on the prey while the trunk works underneath
        nk, hd = p['neck'], p['head']; child('neck1', 'chest', E(cp * .4 + nk * .6)); child('neck2', 'neck1', E(nk * .8 + hd * .2)); child('head', 'neck2', E(hd)); Rh = R[:, I('head')]; child('jaw', 'head', Rh @ E(col(0, np.clip(p['jaw'][:, 0], 0, 42) * (.62 if self.name == 'wolf' else 1), 0))); child('mouth', 'head', Rh)
        soft = lambda x, f, z: spring(x, f, z, loop); acc = np.clip(np.gradient(np.gradient(np.concatenate([T[:-1, I('hips')]] * 3) if loop else T[:, I('hips')], axis=0), axis=0)[n - 1 if loop else 0:][:n] * FPS * FPS, -25, 25); acc = smooth(acc, 1., loop); g_ = 0. if dead else 1.
        for s, g in (('L', 1), ('R', -1)): e = soft(p['ear'][:, 0] - hd[:, 1] * .15 + noise(n, 3, 5 + g) * loop, 4.5, .4); e = e * (.55 if self.name == 'wolf' else .75); child('ear' + s, 'head', Rh @ E(col(-g * .5 * e, -e, g * (15 - .1 * e))))
        hp = p['hip']; ty = soft(hp[:, 0] + p['tail'][:, 0], 2.4, .35); tp = soft(hp[:, 1] + p['tail'][:, 1] + (0 if self.name != 'wolf' or name.startswith('death') else 24) + g_ * (.9 * acc[:, 2] - 2.2 * speed), 2.6, .4); child('tail1', 'hips', E(col(ty, tp, hp[:, 2]))); ty2 = soft(ty, 2., .3); tp2 = soft(tp + .4 * p['tail'][:, 1], 2.1, .32); child('tail2', 'tail1', E(col(ty2, tp2, hp[:, 2])))
        # sail cloth lies on the back; its free end and the side flaps lag behind
        Rc, Rs = R[:, I('chest')], R[:, I('spine')]; child('sailA', 'chest', Rc); t = np.arange(n) / max(n - 1, 1) * 2 * np.pi; fl = g_ * speed * (1.6 * np.sin(2 * t) + .8 * np.sin(3 * t + 1)) if loop else 0 * t; sp = soft(g_ * (-3.2 * speed + .8 * np.minimum(acc[:, 2], 6)) + fl, 2.4, .35); child('sailB', 'sailA', Rs @ E(col(0, np.clip(-np.abs(sp) * .8, -38, 2), 0)))
        for s, g in (('L', 1), ('R', -1)): r = soft(g_ * (-g * (4 + 2.5 * speed + 1.0 * np.maximum(-acc[:, 2], 0)) - g * 2 * acc[:, 1] * 0 + 2.2 * acc[:, 1]) + fl * .5, 2.2, .3); r = np.minimum(r, 0) if g > 0 else np.maximum(r, 0); child('flap' + s, 'spine', Rs @ E(col(0, 0, np.clip(-r, -40, 40))))
        M = np.zeros((n, NB, 3, 4)); M[..., :3] = R; M[..., 3] = T - np.einsum('nbij,bj->nbi', R, H)
        if loop: M[-1] = M[0]
        self.info = info; return M
    def low(self, M):
        """lowest point of the test body per picture, per joint"""
        v, j, w = self.vol; x = sum(np.einsum('nvij,vj->nvi', M[..., :3][:, j[:, k]], v) * w[:, k][None, :, None] + M[..., 3][:, j[:, k]] * w[:, k][None, :, None] for k in range(2)); return x[..., 2]
