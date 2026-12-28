"""All movements of the Coffin Thrower: two giants who carry a bier with a catapult.  FIG=cof python coffin.py -> out/cof.json + .bin (25 joints), out/cof26.* (the burning coffin is joint 25)
Joints: arm/fore/hand = legs of the front bearer, thigh/shin/foot = legs of the rear one, chest = bier with the front bearer, spine = upper body of the rear one, itemR = throwing arm, itemL = cage of skulls.
The arm does not turn in its middle (there is no room), it turns where its rope holds it at the cage: the coffin swings up behind them and over their heads."""
import json, sys
from umotion import *
from scipy.ndimage import gaussian_filter1d as gf
C_ = V(-.15, 0, 1.10); ZL, BZ = -.23 * .82, -.10 * .82; COF = V(-1.0348, 0, 2.7331); PIV = V(1.58, 0, 2.44 + ZL); LEGS = {'vL': ('armL', 'foreL', 'handL'), 'vR': ('armR', 'foreR', 'handR'), 'hL': ('thighL', 'shinL', 'footL'), 'hR': ('thighR', 'shinR', 'footR')}
ap_ = lambda M, v: np.einsum('nij,j->ni', M, v) if np.ndim(v) == 1 else np.einsum('nij,nj->ni', M, v); mat = lambda r, n: np.broadcast_to(r.as_matrix(), (n, 3, 3)).copy()
E3 = lambda y, p, r: Ro.from_euler('ZYX', np.stack([y, p, r], 1), degrees=True)
MV = np.array(MESH['v']); MV = MV[~(np.isin(MV[:, 3:7].astype(int)[np.arange(len(MV)), MV[:, 7:11].argmax(1)], [I(x) for x in ('foreL', 'handL', 'foreR', 'handR', 'shinL', 'footL', 'shinR', 'footR')]) & (MV[:, 1] > 1.2))]; MP = MV[:, [2, 0, 1]]; MJ = MV[:, 3:7].astype(int); MW = MV[:, 7:11]; HARD = ~np.isin(MJ[np.arange(len(MV)), MW.argmax(1)], [I(x) for x in ('capeA', 'capeB', 'skirtF', 'skirtB', 'foreL', 'handL', 'foreR', 'handR', 'shinL', 'footL', 'shinR', 'footR')])
J_ = [I(x) for x in ('root',)]
def low(R, T, sel): return sum(MW[sel, k][:, None] * (np.einsum('vij,vj->vi', R[MJ[sel, k]], MP[sel] - HEAD[MJ[sel, k]]) + T[MJ[sel, k]]) for k in range(4))[:, 2]
KEY = ('d', 'r', 'hip', 'sp', 'nk', 'jaw', 'arm', 'lift', 'cage', 'cof') + tuple(LEGS)
def P(d=(0, 0, 0), r=(0, 0, 0), hip=(0, 0, 0), sp=(0, 0, 0), nk=(0, 0, 0), jaw=0, arm=0, lift=0, cage=(0, 0), cof=(0, 0, 0, 0), vL=None, vR=None, hL=None, hR=None):
    """d, r: the bier moved and turned (yaw, pitch + = front down, roll + = leans right); hip: pelvis of the rear bearer; nk: head of the front one; arm: throwing arm in degrees; feet: moved from their places (x, y, z, turn, heel lift)"""
    f = lambda v: np.array(v if v is not None else (0, 0, 0, 0, 0), float); return dict(d=V(*d), r=V(*r), hip=V(*hip), sp=V(*sp), nk=V(*nk), jaw=V(jaw), arm=V(arm), lift=V(lift), cage=V(*cage), cof=np.array(cof, float), vL=f(vL), vR=f(vR), hL=f(hL), hR=f(hR))
def keys(n, *kv):
    t = np.array([a for a, _ in kv], float); return {k: PchipInterpolator(t, np.array([p[k] for _, p in kv]), axis=0)(np.clip(np.arange(n), t[0], t[-1])) for k in KEY}
def still(p, n): return {k: np.repeat(p[k][None], n, 0) for k in KEY}
def add(p, **k): o = dict(p); [o.__setitem__(a, o[a] + (np.stack(np.broadcast_arrays(*[np.asarray(x, float) for x in v], np.zeros(len(o[a])))[:-1], 1) if isinstance(v, tuple) else np.asarray(v).reshape(len(o[a]), -1))) for a, v in k.items()]; return o
def acc(x, loop): y = np.concatenate([x[:-1], x[:-1], x]) if loop else x; n = len(x); a = np.gradient(np.gradient(y, axis=0), axis=0) * FPS * FPS; a = np.clip(a, -30, 30); return a[n - 1:2 * n - 1] if loop else a
def solve_(p, loop, v=0., dead=False):
    n = len(p['d']); R = np.tile(np.eye(3), (n, 25, 1, 1)); T = np.tile(HEAD[:25], (n, 1, 1)); B = E3(*p['r'].T).as_matrix(); D_ = p['d'] + C_
    rig = lambda q: ap_(B, np.asarray(q, float) - C_) + D_
    for j in ('spine', 'chest'): R[:, I(j)] = B; T[:, I(j)] = rig(H(j))
    a_ = acc(p['d'], loop); w_ = acc(p['r'], loop)
    M = B @ E3(*p['sp'].T).as_matrix(); R[:, I('spine')] = M; R[:, I('hips')] = B @ E3(*p['hip'].T).as_matrix(); piv = V(-1.1, 0, 1.55 + BZ); T[:, I('hips')] = rig(piv) + ap_(R[:, I('hips')], H('hips') - piv); T[:, I('spine')] = rig(V(-1.1, 0, 2.15 + BZ)) + ap_(M, H('spine') - V(-1.1, 0, 2.15 + BZ))
    N = B @ E3(*(p['nk'] * .5).T).as_matrix(); R[:, I('neck')] = N; T[:, I('neck')] = rig(H('neck')); K = B @ E3(*p['nk'].T).as_matrix(); R[:, I('head')] = K; T[:, I('head')] = T[:, I('neck')] + ap_(N, H('head') - H('neck')); R[:, I('jaw')] = K @ E3(0 * p['jaw'][:, 0], p['jaw'][:, 0], 0 * p['jaw'][:, 0]).as_matrix(); T[:, I('jaw')] = T[:, I('head')] + ap_(K, H('jaw') - H('head'))
    z0 = 0 * p['arm'][:, 0]; bz = B[:, :, 2]; rat = spring(np.clip(-.12 * a_[:, 2], -2, 2), 5., .12, loop) if n > 8 else z0; up = np.maximum(0, rat) * (1 if not dead else 0)
    A = B @ E3(z0, p['arm'][:, 0] + .5 * up, .4 * up).as_matrix(); R[:, I('itemR')] = A; T[:, I('itemR')] = rig(PIV) + ap_(A, H('itemR') - PIV) + bz * p['lift']
    c0 = V(1.54, 0, 2.27 + ZL); G = B @ E3(p['cage'][:, 1], p['cage'][:, 0], z0).as_matrix(); R[:, I('itemL')] = G; T[:, I('itemL')] = rig(H('itemL')) + bz * (.012 * up)[:, None]
    # cloth: the shroud over the back end and the kilts hang, lag and blow
    s = (lambda x, f, z: spring(x, f, z, loop)) if n > 8 else (lambda x, f, z: x); g = -B[:, 2, :]; hp = np.degrees(np.arctan2(g[:, 0], np.maximum(-g[:, 2], .2))); hr = np.degrees(np.arctan2(g[:, 1], np.maximum(-g[:, 2], .2)))
    sw = s(np.clip(-1.2 * a_[:, 0] - 5.5 * v, -38, 25), 1.4, .28); sd = s(np.clip(-1.6 * a_[:, 1] + .02 * w_[:, 0], -25, 25), 1.3, .25); lim = np.clip(-hp * 1. - sw * 0, -60, 60)
    pc = np.clip(-np.minimum(hp, 60) - sw * -1, -55 if not dead else -80, 70); q = E3(z0, -np.clip(-pc, -70, 6), -np.clip(hr + sd, -40, 40) * -1).as_matrix() if False else E3(z0, np.clip(-hp - sw, -6, 70), np.clip(hr + sd, -40, 40)).as_matrix()
    ca = B @ Ro.from_rotvec(Ro.from_matrix(q).as_rotvec() * .35).as_matrix(); R[:, I('capeA')] = ca; T[:, I('capeA')] = rig(H('capeA')); cb = B @ q; R[:, I('capeB')] = cb; T[:, I('capeB')] = T[:, I('capeA')] + ap_(ca, H('capeB') - H('capeA'))
    for x, (j, par) in enumerate((('skirtF', 'chest'), ('skirtB', 'hips'))): Rp = R[:, I(par)]; R[:, I(j)] = Rp @ E3(z0, np.clip(-.8 * hp - .6 * sw, -30, 30), np.clip(.8 * hr + .7 * sd, -25, 25)).as_matrix(); T[:, I(j)] = (rig(H(j)) if x == 0 else T[:, I('hips')] + ap_(Rp, H(j) - H('hips')))
    miss = 0
    for l, (a, b, c) in LEGS.items():
        par = R[:, I('chest')] if l[0] == 'v' else R[:, I('hips')]; A0 = rig(H(a)) if l[0] == 'v' else T[:, I('hips')] + ap_(par, H(a) - H('hips')); f = p[l]; an = H(c); ball = V(an[0] + .20, an[1] * 1.03, 0); heel = V(an[0] - .12, an[1], 0)
        hd = Ro.from_euler('Z', f[:, 3:4], degrees=True); ro = Ro.from_euler('ZY', f[:, 3:5], degrees=True); up_ = f[:, 4] < 0; pos = f[:, :3] + V(ball[0], ball[1], 0); t = np.where(up_[:, None], pos + hd.apply(heel - ball) + ro.apply(an - heel), pos + ro.apply(an - ball)); foot = ro.as_matrix()
        if dead: w = (1 - np.clip(B[:, 2, 2], 0, 1))[:, None]; t = t * (1 - ease(w * 1.6)) + (rig(an + V(.10, 0, .12)) + f[:, :3] * .3) * ease(w * 1.6); foot = (Ro.from_rotvec(Ro.from_matrix(B @ np.swapaxes(foot, 1, 2)).as_rotvec() * ease(w * 1.6))).as_matrix() @ foot; t[:, 2] = np.maximum(t[:, 2], .11 + .09 * np.clip(foot[:, 2, 2], 0, 1))
        r1, r2 = H(b) - H(a), H(c) - H(b); kn = ap_(par, V(1, .35 * np.sign(an[1]), 0)) * .7 + hd.apply(V(1, .3 * np.sign(an[1]), 0)) * .6; need = np.linalg.norm(t - A0, axis=1).max() - np.linalg.norm(r1) - np.linalg.norm(r2); miss = max(miss, need)
        K_, E_, s_ = two_bone(A0, t, np.linalg.norm(r1), np.linalg.norm(r2), kn); hx = np.cross(E_ - A0, np.broadcast_to(s_, A0.shape)); rs = np.cross(r1 + r2, H(b) - (H(a) + H(c)) / 2); R[:, I(a)] = frame(K_ - A0, hx) @ frame(r1, rs).T; R[:, I(b)] = frame(E_ - K_, hx) @ frame(r2, rs).T; R[:, I(c)] = foot; T[:, I(a)] = A0; T[:, I(b)] = K_; T[:, I(c)] = E_
    # the shroud never goes through the floor
    e = V(-1.60, 0, .62) - H('capeB'); z = (T[:, I('capeB')] + ap_(R[:, I('capeB')], e))[:, 2]; bad = np.maximum(0, .05 - z)
    if bad.max() > 0:
        L = np.linalg.norm(e); d = ap_(R[:, I('capeB')], e) / L; w = np.clip((.05 - T[:, I('capeB'), 2]) / L, -.98, .3); dz = np.maximum(d[:, 2], w); out = nrm(d * V(1, 1, 0) + B[:, :, 0] * V(1, 1, 0) * -.25); t = nrm(out * np.sqrt(1 - dz ** 2)[:, None] + Z * dz[:, None]); x = np.cross(d, t); l = np.linalg.norm(x, axis=1); R[:, I('capeB')] = Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * np.arctan2(l, (d * t).sum(1))[:, None]).as_matrix() @ R[:, I('capeB')]
    cof = COF; CR = A.copy(); CT = T[:, I('itemR')] + ap_(A, cof - H('itemR')); k = p['cof'][:, 3:4]; CT = CT + p['cof'][:, :3]
    return R, T, CR, CT, cof, miss
CL = {}
def clip(name, loop=False, **m):
    def f(fn): CL[name] = (fn, loop, m); return fn
    return f
def rest_(p, name='', y=0.):
    """a fallen one: the bier sinks until the lowest hard part touches the ground"""
    q = still(p, 2)
    for _ in range(4): R, T, *_x = solve_(q, False, dead=True); z = np.sort(low(R[0], T[0], HARD))[12]; q['d'][:, 2] -= z - .01
    print('   ', name, 'lies at', q['d'][0].round(2)); return {**p, 'd': q['d'][0]}
def shake(n, i, a=1., f=3.2): t = np.clip(np.arange(n) - i, 0, None) / FPS; return a * np.exp(-t * 5.5) * np.sin(2 * np.pi * f * t) * (np.arange(n) >= i)
def carry(p, n, seed, s=1.):
    """tons on two pairs of shoulders: slow breath, knees that give and push back, weight from foot to foot, not together"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 17 + i, f); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 55))); q = still(p, n)
    return add(q, d=(L(.012, 1), .022 * s * np.sin(u) + L(.006, 2), .010 * b * s + L(.006, 3)), r=(L(.7, 4), L(.5, 5) + .5 * b * s, 1. * s * np.sin(u - .3)), hip=(L(1.5, 6), 0, -2 * s * np.sin(u)), nk=(L(6, 7), 3 * b + L(2, 8), L(4, 9)), jaw=5 + 5 * b)
ST = lambda **k: P(**{**dict(d=(0, 0, -.015)), **k})
LO = lambda **k: P(**{**dict(d=(.02, 0, -.075), r=(0, 1.5, 0), nk=(0, -6, 0), jaw=8, vL=(.02, .03, 0, 0, 0), vR=(-.02, -.03, 0, 0, 0), hL=(.02, .03, 0, 0, 0), hR=(-.02, -.03, 0, 0, 0)), **k})
def tap(p, l, a, b, h=.10, tilt=14): n = len(p['d']); k = bump(n, a, (a + b) / 2, (a + b) / 2, b); f = p[l].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 1, a + (b - a) * .3, a + (b - a) * .4, b - 1); return {**p, l: f}
@clip('idle', True)
def _(): return carry(ST(), 121, 1), {}
@clip('idle2', True)
def _():   # hitch the bier up on their shoulders with one jerk: everything rattles
    n = 131; p = carry(ST(), n, 2, .8); k = bump(n, 40, 52, 54, 58); j = bump(n, 55, 60, 61, 66); return tap(tap(add(p, d=(0, 0, -.09 * k + .055 * j), r=(0, 1.5 * shake(n, 66), 0), nk=(0, 8 * k - 8 * j, 0), jaw=12 * j, lift=.05 * bump(n, 60, 64, 65, 69)), 'vL', 72, 84, .06), 'hR', 80, 92, .06), {}
@clip('idle3', True)
def _():   # the front one turns his head and grunts back over his shoulder, the rear one shifts his feet
    n = 131; p = carry(ST(), n, 3, .9); k = bump(n, 24, 36, 66, 80); return tap(tap(add(p, r=(1.5 * k, 0, 1.2 * k), nk=(34 * k, -4 * k, 6 * k), jaw=14 * bump(n, 40, 46, 56, 62)), 'hL', 60, 74, .08), 'hR', 78, 92, .08), {}
@clip('ready', True)
def _(): return carry(LO(), 91, 4, .9), {}
@clip('ready2', True)
def _():   # rock on the spot, foot after foot
    n = 97; p = carry(LO(), n, 5, .5); u = np.arange(n) / (n - 1) * 4 * np.pi; p = add(p, d=(0, .045 * np.sin(u), -.012 * np.cos(2 * u)), r=(0, 0, 1.6 * np.sin(u))); return p, {}
@clip('ready3', True)
def _():   # the coffin wants out: the arm jumps in its bed
    n = 111; p = carry(LO(), n, 6, .8); a = sum(bump(n, i, i + 3, i + 3, i + 8) * h for i, h in ((30, 2.6), (39, 1.6), (47, 3.6), (56, 1.4))); return add(p, arm=a, d=(0, 0, -.008 * a), r=(0, .25 * a, 0), jaw=2 * a), {}
# ------------------------------------------------ going: they break step, so the load does not swing up
def go(n, v, duty, lift, base, strike=-10, off=34, sway=.05, bob=.02, tw=1.6, cloth=1.):
    T_ = (n - 1) / FPS; a = v * duty * T_ / 2; p = still(base, n); u = np.arange(n) / (n - 1) * 2 * np.pi
    for l, ph, x0 in (('vL', 0., .80), ('vR', .5, .80), ('hL', .45, -1.08), ('hR', .95, -1.08)):
        an = H(LEGS[l][2]); s = np.sign(an[1]); f = leg(n, ph, a, duty, lift, 0, 0, 0, strike, off); f[:, 0] += x0 - an[0] + .02; f[:, 1] = -s * .05 * (1 - np.sin(np.pi * ((np.arange(n) / (n - 1) + ph) % 1.)) * .3); f[:, 3] = s * 4; p[l] = f
    q = u - 2 * np.pi * duty / 2; fall = np.exp(4 * (np.cos(2 * u - .3) - 1)); return add(p, d=(.012 * np.cos(2 * u), .25 * sway * np.cos(q), bob * np.cos(2 * u + 1.) - .6 * bob * fall), r=(-tw * np.cos(q), .7 * np.cos(2 * u + .4), 1.1 * sway / .05 * np.cos(q + .3)), hip=(3 * np.cos(q), 0, 4 * np.cos(q)), nk=(3 * np.cos(q - .4), 3 * np.cos(2 * u + 1.4), 0), jaw=6 + 5 * np.cos(2 * u + 1)), v
@clip('walk', True)
def _(): p, v = go(37, 1.05, .64, .10, ST(d=(0, 0, -.06))); return p, dict(speed=v)
@clip('walk2', True)
def _(): p, v = go(37, 1.05, .66, .08, LO(d=(.02, 0, -.11)), sway=.04, bob=.014); return p, dict(speed=v)
@clip('run', True)
def _(): p, v = go(23, 2.6, .46, .16, ST(d=(.05, 0, -.10), r=(0, 3, 0), nk=(0, -10, 0), jaw=12), strike=-8, off=44, sway=.06, bob=.045, tw=2.4); return p, dict(speed=v)
@clip('run2', True)
def _(): p, v = go(23, 2.6, .46, .15, LO(d=(.06, 0, -.13), r=(0, 4, 0), nk=(0, -12, 0), jaw=16), strike=-8, off=44, sway=.05, bob=.040, tw=2.); return p, dict(speed=v)
# ------------------------------------------------ throwing
def throw(n, t0, rel, home, top=84, a=LO(), dip=.17, yaw_=0, roll_=0, kneel=0, pump=()):
    """the bearers sink into their knees, burst up, the arm swings over; at the stop everything they carry is torn forward"""
    hl = lambda x: a[x] + V(0, 0, 0, 0, 26)
    k = P(d=(-.05, 0, -.07 - dip), r=(yaw_, -4 - 2 * dip * 10, roll_), nk=(-yaw_, 14, 0), jaw=4, vL=a['vL'], vR=a['vR'], hL=a['hL'], hR=a['hR']); e = P(d=(.07, 0, -.045 - .06 * kneel), r=(yaw_, 6 + 8 * kneel, roll_ * .3), nk=(-yaw_, -14, 0), jaw=30, vL=a['vL'], vR=hl('vR'), hL=a['hL'], hR=hl('hR')); f = P(d=(.10, 0, -.10 - .06 * kneel), r=(yaw_ * .8, 7 + 6 * kneel, 0), nk=(-yaw_ * .8, -4, 0), jaw=22, vL=a['vL'], vR=hl('vR'), hL=a['hL'], hR=hl('hR'))
    p = keys(n, (0, a), (t0 - 8, k), (t0, k), (rel - 1, e), (rel + 4, f), (rel + 12, f), (home - 6, a), (n - 1, a)); i = np.arange(n, dtype=float); s = np.clip((i - t0 - 1) / (rel + 2 - t0 - 1), 0, 1); up = top * s ** 1.8; w = i > rel + 2; t = np.clip(i - rel - 2, 0, None) / FPS; up = np.where(w, top - 9 * np.exp(-4 * t) * np.abs(np.sin(2 * np.pi * 1.7 * t)), up); dn = 1 - ease(np.clip((i - rel - 14) / (home - rel - 14), 0, 1)) ** 1.25; up = up * np.where(i > rel + 14, dn, 1)
    p = add(p, arm=up, d=(.05 * shake(n, rel + 2, 1., 2.0), 0, .03 * shake(n, rel + 2, 1, 2.6) - .03 * bump(n, home, home + 2, home + 3, home + 11)), r=(0, 3.0 * shake(n, rel + 2, 1., 2.0) - 1.2 * shake(n, home, 1., 2.6), 0), cage=(5 * shake(n, rel + 2, 1, 3.), 0), jaw=-6 * bump(n, home, home + 3, home + 5, home + 12)); q = tremble(n, .5, 3) * bump(n, 6, t0 - 6, t0, t0 + 2); p = add(p, d=(0, .006 * q, .006 * tremble(n, .5, 5) * bump(n, 6, t0 - 6, t0, t0 + 2)), arm=np.abs(q) * 1.2)
    # the coffin flies: with the hand of the arm at the release, then out of sight, back in its bed before the arm lies down
    c = COF - PIV; an = lambda d_: Ro.from_euler('Y', d_[:, None], degrees=True).apply(np.tile(c, (len(d_), 1))); w = an(up); v = (w[rel] - w[rel - 1]) * FPS; fl = np.clip(i - rel, 0, None) / FPS; dx = (w[rel] + v * .8 * fl[:, None] - V(0, 0, 4.9) * fl[:, None] ** 2) - w; gone = i > rel + 5; back = i >= home - 10; dx = np.where((i <= rel)[:, None] | back[:, None], 0, np.where(gone[:, None], V(0, 0, -9.), dx)); p['cof'] = np.c_[dx, 0 * i]; return p, dict(hit=rel / (n - 1), release=rel / (n - 1), draw=(home - 10) / (n - 1))
@clip('attack')
def _(): return throw(96, 27, 35, 72)
@clip('attack2')
def _():   # swing the bier once to gather way, then throw
    n = 104; p, m = throw(n, 35, 43, 80, dip=.19); k = bump(n, 6, 13, 14, 23); return add(p, d=(-.05 * k, 0, -.09 * k), r=(0, -3 * k, 0), arm=5 * bump(n, 14, 19, 20, 24), nk=(0, 6 * k, 0)), m
@clip('attack3')
def _():   # the front one goes down deep: a long, low throw
    p, m = throw(98, 28, 36, 74, top=96, dip=.15, kneel=1.); return tap(p, 'vL', 26, 34, .09), m
@clip('attack4')
def _():   # leaning to the side, stamping before the throw
    n = 100; p, m = throw(n, 31, 39, 76, dip=.16, yaw_=4, roll_=4); return tap(tap(p, 'vR', 6, 17, .16), 'hL', 10, 21, .14), m
@clip('attack5')
def _(): p, m = throw(98, 29, 37, 74, dip=.18, yaw_=-4, roll_=-4); return tap(p, 'vL', 5, 16, .15), m
# ------------------------------------------------ hit, brace
def hit(n, d, r, nk): s = shake(n, 0, 1.4, 1.9) * (1 - ramp(n, n - 5, n - 1)); return add(still(LO(), n), d=tuple(x * s for x in d), r=tuple(x * s for x in r), nk=tuple(x * s for x in nk), jaw=14 * np.abs(s), arm=1.6 * np.abs(s))
@clip('hit1')
def _(): return hit(15, (-.05, .015, -.03), (-1.2, -1.6, 1.2), (-10, -8, 4)), {}
@clip('hit2')
def _(): return hit(15, (-.02, -.045, -.03), (1.4, 1., -2.), (12, 6, -6)), {}
@clip('hithard')
def _():   # stagger, the bier tips to one side, they catch it
    n = 40; b = LO(d=(-.14, -.08, -.14), r=(-3, -3, 8), hip=(4, 0, -6), nk=(-18, -10, 8), jaw=28, vR=(-.16, -.06, 0, -6, 0), hR=(-.12, -.06, 0, -6, 0)); c = LO(d=(-.08, .02, -.16), r=(-1, 2, -2), nk=(6, 6, 0), jaw=12, vR=(-.16, -.06, 0, -6, 0), hR=(-.12, -.06, 0, -6, 0)); p = keys(n, (0, LO()), (7, b), (13, b), (24, c), (39, LO())); return add(tap(tap(tap(tap(p, 'vR', 0, 7, .08), 'hR', 1, 8, .08), 'vR', 25, 35, .06), 'hR', 27, 37, .06), arm=3 * bump(n, 4, 8, 9, 14)), {}
@clip('block1')
def _(): n = 17; k = ramp(n, 0, 3) * (1 - ramp(n, 9, n - 1)); return add(still(LO(), n), d=(-.03 * k, 0, -.07 * k), r=(0, 3 * k, 0), nk=(0, 16 * k, 0)), {}
@clip('block2')
def _(): n = 17; k = ramp(n, 0, 3) * (1 - ramp(n, 9, n - 1)); return add(still(LO(), n), d=(-.02 * k, .03 * k, -.06 * k), r=(3 * k, 1 * k, -3 * k), nk=(-14 * k, 12 * k, 0)), {}
# ------------------------------------------------ dying: the load kills them
KV = dict(vL=(-.42, .04, .05, 6, 62), vR=(.02, -.06, .05, -6, 62)); KH = dict(hL=(-.44, .05, .05, 6, 62), hR=(.06, -.05, .05, -6, 62))
@clip('death', land=40 / FPS)
def _():   # the front one's knees break, the bier dives, the rear one is pulled down after it
    n = 96; a = P(d=(.05, .02, -.22), r=(1, 7, 2), nk=(6, 20, 6), jaw=30); b = P(d=(.16, .02, -.42), r=(2, 16, 3), nk=(10, 26, 10), jaw=20, arm=3, **KV); c = rest_(P(d=(.24, .03, -.7), r=(9, 11, 24), hip=(0, 0, -4), nk=(14, 24, 14), jaw=12, arm=1, **KV, **KH), 'death'); p = keys(n, (0, LO()), (9, a), (13, a), (22, b), (29, b), (40, c), (95, c)); return add(p, arm=7 * bump(n, 21, 25, 26, 32) + 5 * bump(n, 39, 43, 44, 50), d=(0, 0, .02 * shake(n, 22) + .03 * np.abs(shake(n, 40))), r=(0, 1.2 * shake(n, 40), 1.5 * shake(n, 40, 1, 2.2))), {}
@clip('death2', land=34 / FPS)
def _():   # it tips over to the side, slowly at first, and buries them
    n = 90; a = P(d=(0, -.10, -.08), r=(-2, 0, 9), hip=(0, 0, -6), nk=(-14, 0, -8), jaw=30, vR=(.0, -.10, 0, -8, 0), hR=(.0, -.10, 0, -8, 0)); m = P(d=(.02, -.45, -.30), r=(-3, 1, 36), nk=(-10, 4, -4), jaw=24, vL=(0, .02, .05, 0, 40), hL=(0, .02, .05, 0, 40), vR=(.0, -.10, 0, -8, 20), hR=(.0, -.10, 0, -8, 20)); c = rest_(P(d=(.05, -1.25, -.5), r=(-5, 2, 83), nk=(-8, 10, 6), jaw=14, arm=4, vL=(.1, .1, 0, 0, 20), hL=(-.1, .1, 0, 0, 20)), 'death2'); p = keys(n, (0, LO()), (9, a), (16, a), (26, m), (34, c), (89, c)); return add(tap(tap(p, 'vR', 1, 8, .08), 'hR', 2, 9, .08), arm=9 * bump(n, 33, 38, 39, 47), d=(0, 0, .05 * bump(n, 34, 38, 38, 43)), r=(0, 0, -5 * bump(n, 34, 38, 38, 43))), {}
@clip('death3', land=42 / FPS)
def _():   # the rear one goes first: the bier sits down behind, the coffin drags them backwards
    n = 98; a = P(d=(-.06, 0, -.16), r=(0, -7, -2), hip=(0, 6, 0), nk=(0, -12, 0), jaw=34); b = P(d=(-.16, .02, -.34), r=(-1, -15, -3), nk=(-6, -16, -4), jaw=36, **KH); c = rest_(P(d=(-.22, .04, -.7), r=(-10, -9, -24), nk=(-12, 22, -10), jaw=16, **KV, **KH), 'death3'); p = keys(n, (0, LO()), (8, a), (13, a), (22, b), (31, b), (42, c), (97, c)); return add(p, arm=6 * bump(n, 41, 45, 46, 52), d=(0, 0, .02 * shake(n, 22) + .03 * np.abs(shake(n, 42))), r=(0, 1.2 * shake(n, 42), 0)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # heave the bier up again and again, the arm beats in its bed
    n = 121; p = carry(ST(), n, 7, .5); w = np.zeros(n)
    for i in (22, 46, 70): p = add(p, d=(0, 0, -.10 * bump(n, i - 12, i - 5, i - 3, i) + .06 * bump(n, i - 2, i + 3, i + 5, i + 11)), arm=11 * bump(n, i, i + 6, i + 7, i + 13), nk=(0, -12 * bump(n, i - 2, i + 3, i + 8, i + 14), 0), jaw=24 * bump(n, i - 2, i + 3, i + 9, i + 14), r=(0, 1.2 * bump(n, i + 11, i + 14, i + 14, i + 18), 0))
    return p, {}
@clip('victory2', True)
def _():   # set the bier down on one knee, both, like bearers at a grave, and wait
    n = 141; r = ST(); u = P(d=(.02, 0, -.40), r=(0, 2, 0), nk=(0, 24, 0), jaw=3, vR=(.0, -.02, .04, 0, 60), hR=(.10, -.02, .04, 0, 60), vL=(.10, .0, 0, 0, 0), hL=(.18, 0, 0, 0, 0)); p = keys(n, (0, r), (6, r), (36, u), (100, u), (130, r), (140, r)); return add(tap(tap(tap(tap(p, 'vL', 8, 22, .06), 'hL', 12, 26, .06), 'vL', 108, 122, .06), 'hL', 112, 126, .06), d=(0, 0, .008 * shake(n, 36)), nk=(5 * np.sin(np.arange(n) / 140 * 2 * np.pi), 0, 0)), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 121; k = bump(n, 30, 42, 86, 100); return add(carry(ST(d=(-.02, 0, -.03), r=(0, -1.5, 0), nk=(0, -14, 0), jaw=14), n, 41, .8), d=(-.05 * k, 0, -.03 * k), nk=(0, -8 * k, 0), jaw=12 * k), {}
@clip('panic', True)
def _():   # run with the bier dancing on their shoulders
    m = 21; q, v = go(m, 3.0, .42, .18, LO(d=(.07, 0, -.11), r=(0, 4, 0), nk=(0, -8, 0), jaw=30), strike=-8, off=46, sway=.08, bob=.06, tw=3.2); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 20, 36, 46); return add(p, nk=(40 * k, 0, 0), arm=3 * np.abs(np.sin(np.arange(n) / (m - 1) * 2 * np.pi))), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); return add(still(LO(d=(.03, 0, -.20), r=(0, 3, 0), nk=(0, 24, 0), jaw=4, vL=(.08, .06, 0, 0, 0), vR=(-.08, -.06, 0, 0, 0), hL=(.06, .06, 0, 0, 0), hR=(-.06, -.06, 0, 0, 0)), n), d=(t(.006, 1), t(.006, 2), t(.004, 3)), r=(t(.4, 4), t(.4, 5), t(.6, 6)), nk=(t(2, 7), 0, 0)), {}
def drift(n, seed):
    s = lambda a, i, f=(1, 2): noise(n, a, seed * 13 + i, f); u = np.arange(n) / (n - 1) * 2 * np.pi; p = still(P(d=(0, 0, .1), jaw=22, vL=(.0, .10, .35, 0, 30), vR=(.1, -.10, .30, 0, 30), hL=(0, .10, .30, 0, 30), hR=(.1, -.10, .35, 0, 30)), n); p = add(p, d=(s(.08, 1), s(.08, 2), .10 * np.sin(u) + s(.04, 3)), r=(s(10, 4), 12 * np.sin(u + seed) + s(5, 5), 24 * np.sin(u) + s(6, 6)), nk=(s(16, 7), s(10, 8), s(10, 9)), arm=9 + 8 * np.sin(u + 1))
    for i, l in enumerate(LEGS): p = add(p, **{l: (s(.16, 20 + i), s(.05, 30 + i), s(.10, 40 + i), 0 * u, s(12, 50 + i))})
    return p
@clip('swept', True)
def _(): return drift(81, 2), {}
@clip('swept2', True)
def _(): return drift(91, 5), {}
PX = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]])
if __name__ == '__main__':
    O = {25: [], 26: []}; cl = []; at = 0
    for name, (fn, loop, m) in CL.items():
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        p, e = fn(); e = {**m, **e}; dead = name.startswith('death'); R, T, CR, CT, cof, miss = solve_(p, loop, e.get('speed', 0.), dead or name.startswith('swept')); n = len(R)
        if loop: R[-1], T[-1], CR[-1], CT[-1] = R[0], T[0], CR[0], CT[0]
        LL = [low(R[t], T[t], np.ones(len(MV), bool)) for t in (range(0, n, max(1, n // 6)))]; lz = [x.min() for x in LL]; w_ = LL[int(np.argmin(lz))].argmin(); print(NAMES[MJ[w_, MW[w_].argmax()]], MP[w_].round(2), f'{name:9}{n:4} leg short {max(0, miss) * 100:3.0f} cm  lowest {min(lz):+.2f}..{max(lz):+.2f}', {k: round(v, 3) for k, v in e.items()})
        for nb in (25, 26):
            R_, T_, H_ = (R, T, HEAD[:25]) if nb == 25 else (np.concatenate([R, CR[:, None]], 1), np.concatenate([T, CT[:, None]], 1), np.r_[HEAD[:25], cof[None]]); t = T_ - np.einsum('nbij,bj->nbi', R_, H_); Q = np.zeros((n, nb, 3, 4), '<f4'); Q[..., :3] = PX @ R_ @ PX.T; Q[..., 3] = t @ PX.T; O[nb].append(Q)
        cl.append(dict(name=name, start=at, frames=n, loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += n
    for nb, f in ((25, 'cof'), (26, 'cof26')):
        c = [{k: v for k, v in x.items() if nb == 26 or k not in ('release', 'draw')} for x in cl]; np.concatenate(O[nb]).tofile(f'{D}/out/{f}.bin'); json.dump(dict(fps=30, joints=nb, names=NAMES[:25] + ['coffin'][:nb - 25], clips=c), open(f'{D}/out/{f}.json', 'w'))
    print(at, 'pictures', np.isfinite(np.concatenate(O[25])).all())
