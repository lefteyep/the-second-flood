"""All movements of Sunnive, huntress of the Silentwing.  FIG=sunn python sunn.py [name ...] -> out/sunn.json + .bin
A hunter: still until she moves, then quick and without a wasted inch. Side-on to the target, the bow arm pushes, the back pulls, the fingers only open. After the shot the hand is already on its way to the quiver at her left hip.
Bow, string, limbs and arrow are calculated from the hands (gear): the string follows the fingers while an arrow is on it, the limbs bend with the draw, a shot arrow waits 6 m under the ground until the next one is taken.
Directions in the world (she looks along +X). sh = (where the bow shoots, where its upper limb points), ax = (where the right fingers point, where its thumb points)."""
import sys
import umotion
from base import *
from robes import robes, minrot, ein
BRACE, FULL, LOW = .23, .76, .30      # string behind the grip: at rest, full draw, waiting
f_L, t_L = nrm(V(*FIG['face'])), nrm(V(*FIG['up'])); QUIV, QAX = V(-.13, .20, 1.36), nrm(V(-.22, .02, .97))
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: k[a] = (w(k[a][0]), w(k[a][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
arr = lambda p, k, d, n: np.broadcast_to(np.asarray(p.get(k, d), float), n)
def bowdir(R): W = R[:, I('itemL')]; return ein(W, f_L), ein(W, t_L)
def gear(R, T, p, loop, weight):
    n = len(R); i, j = I('itemL'), I('itemR'); d, u = (nrm(x) for x in bowdir(R)) if not p.get('_g') else p['_g']; G = T[:, i].copy(); N = T[:, j].copy(); st = arr(p, 'nk_', 0., n)[:, None]; held = arr(p, 'aw', 1., n)[:, None]; vis = arr(p, 'av', 1., n)
    Q = frame(d, u) @ frame(X, Z).T; R[:, i] = Q; S0 = G - d * BRACE; S = S0 * (1 - st) + N * st
    if n > 3: k = np.zeros(n); off = np.where(np.diff(st[:, 0]) < -.5)[0]; t = np.arange(n); [k.__iadd__(np.where(t > o, np.exp(-(t - o - 1) / 1.6) * np.cos((t - o - 1) * 2.4), 0)) for o in off if loop is False]; S = S + d * (.05 * k[:, None])
    b = np.clip(np.linalg.norm(S - G, axis=1) - BRACE, -.05, .6) / (FULL - BRACE) * 13; side = np.cross(d, u)
    for nm, s in (('limbT', 1), ('limbB', -1)): R[:, I(nm)] = Ro.from_rotvec(np.radians(b * s)[:, None] * -side).as_matrix() @ Q; T[:, I(nm)] = G + ein(Q, H(nm) - H('itemL'))
    R[:, I('string')] = Q; T[:, I('string')] = S
    hand = nrm(np.broadcast_to(p['ad_'], (n, 3))) if 'ad_' in p else ein(R[:, j], nrm(V(*FIG['blade']))); a = nrm(nrm(G + u * .035 + nrm(np.cross(u, d)) * .018 - N) * (1 - held) + hand * held); R[:, j] = minrot(np.broadcast_to(X, a.shape), a)
umotion.EXTRA += [gear, robes]
def bare(f):
    def g(*a, **k):
        h = umotion.EXTRA[:]; umotion.EXTRA.clear()
        try: return f(*a, **k)
        finally: umotion.EXTRA.extend(h)
    return g
settle = bare(umotion.settle)
@bare
def reach(p, keys, loop, its=5):
    """leads the right hand: keys (picture, 's', draw) string drawn so far | (picture, 'q', lift) at the quiver | (picture, 'f') free as posed"""
    n = len(p['hip']); t = np.arange(n); ts = [k[0] for k in keys]; hw = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv(); free0 = None
    for it in range(its):
        M = solve(p, loop); R = M[..., :3]; T = M[..., 3] + np.einsum('nbij,bj->nbi', R, HEAD); d, u = bowdir(R); G = T[:, I('itemL')]; now = T[:, I('itemR')]; free0 = now.copy() if free0 is None else free0; h = I('hips')
        q0 = T[:, h] + ein(R[:, h], QUIV - H('hips')); qa = ein(R[:, h], QAX); X_ = []
        for k in keys: X_.append(G - d * k[2] if k[1] == 's' else q0 + qa * k[2] if k[1] == 'q' else free0)
        tgt = X_[0].copy()
        for a in range(len(keys) - 1):
            m = (t >= ts[a]) & (t <= ts[a + 1]); w = ((t - ts[a]) / max(ts[a + 1] - ts[a], 1))[:, None]; e = w if keys[a][1] == keys[a + 1][1] == 's' and keys[a + 1][0] - keys[a][0] < 4 else ease(np.clip(w, 0, 1)); tgt[m] = (X_[a] * (1 - e) + X_[a + 1] * e)[m]
        tgt[t > ts[-1]] = X_[-1][t > ts[-1]]; p = shift(p, hR=hw.apply(tgt - now))
    return p, qa
def on(p, D=LOW, loop=True): n = len(p['hip']); q, _ = reach(p, [(0, 's', D), (n - 1, 's', D)] if np.isscalar(D) else D, loop); return {**q, 'nk_': 1., 'aw': 0.}      # arrow on the string all the time
def held(p, d=None):
    """arrow in the right hand; d: its direction in the world"""
    return {**p, 'nk_': 0., 'aw': 1., **({'ad_': V(*d)} if d is not None else {})}
def shot(p, draw, hs, take, up, nock, D=LOW, back=.86, mid=None):
    """one whole shot: draw [(picture, D) ...], loose at hs, next arrow taken at take, out of the quiver at up, on the string at nock"""
    n = len(p['hip']); q, qa = reach(p, [(a, 's', b) for a, b in draw] + [(hs, 's', draw[-1][1]), (hs + 3, 's', back), (take, 'q', 0.), (up, 'q', .26), (nock, 's', BRACE + .01), (n - 1, 's', D)], False); t = np.arange(n)
    return {**q, 'nk_': ((t <= hs) | (t >= nock)) * 1., 'av': ((t <= hs) | (t >= take)) * 1., 'aw': 1 - ramp(n, up - 1, nock) * (t > hs) - (t <= hs), 'ad_': -qa}
SIDE = dict(fL=(.25, .10, 0, -8, 0), fR=(-.24, -.13, 0, -72, 0)); WIDE = dict(fL=(.36, .10, 0, -6, 0), fR=(-.30, -.14, 0, -74, 0)); ST = dict(fL=(.10, .10, 0, 8, 0), fR=(-.05, -.11, 0, -28, 0))
LOWB = ((.86, .04, -.50), (.46, -.28, .84)); AIMB = ((1, 0, .0), (.0, -.14, .99)); RESTB = ((.52, -.42, -.74), (.72, .10, .45))
N1 = B(hip=(.0, .02, -.010), hr=2.5, hy=-10, cy=-20, cp=0, cr=-1, head=(6, 0, 0), nk=(-6, 0, 0), hL=(.26, .02, -.46), eL=(-.4, 1, -.1), sh=RESTB, hR=(.2, .2, -.4), eR=(-.5, -1, -.2), ax=((.40, .60, -.60), (.70, .10, .45)), **ST)
G1 = B(hip=(-.01, 0, -.06), hy=-42, hp=1, cy=-60, cp=4, head=(0, 2, 0), nk=(-24, 2, 0), hL=(.42, .04, -.27), eL=(-.2, 1, -.4), sh=LOWB, hR=(.2, .1, -.2), eR=(-.7, -.8, -.1), ax=LOWB, **SIDE)
G2 = lambda **q: G1(**{**dict(hip=(.01, .01, -.09), cp=8, hL=(.46, .04, -.22), sh=((.93, .03, -.36), (.32, -.30, .89)), ax=((.93, .03, -.36), (.32, -.30, .89))), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.02, -.01, -.05), cy=-52, cp=2, hL=(.40, .06, -.32)), **q})
AIM = B(hip=(.01, 0, -.07), hy=-52, hp=0, cy=-76, cp=-1, cr=0, head=(0, 1, 2), nk=(-34, 0, 1), hL=(.64, .01, .02), eL=(-.1, .7, -.7), sh=AIMB, hR=(.10, .06, .07), eR=(-1, -.40, .16), ax=AIMB, **SIDE)
def still(p0, n, seed, s=1.):
    """hunter's breath: shallow, the body quiet, only the eyes work"""
    L = lambda a, i: noise(n, a * s, seed * 37 + i, (1, 2)); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 58))); p = hold(p0, n)
    p = shift(p, hip=col(L(.004, 1), L(.009, 2), .003 * b), hL=col(L(.004, 3), L(.004, 4), .006 * b)); return turn(p, hipR=roll(L(.8, 6)), body=pitch(-1.2 * b) * yaw(L(1.4, 7)), head=yaw(L(3.5, 8)) * pitch(L(1., 9) + .7 * b), sh=pitch(L(2, 10)))
@clip('idle', True)
def _(): return on(still(N1(), 125, 1), .26), {}
@clip('idle2', True)
def _():   # reads the field, a quick look back over the shoulder
    n = 151; y = curve(n, (0, 0), (22, 0), (34, 46), (62, 46), (84, -30), (112, -34), (140, 0), (150, 0)); return on(turn(still(N1(hip=(.0, -.02, -.012), hr=-2, cr=1), n, 2, .8), body=yaw(.25 * y), head=yaw(.9 * y)), .26), {}
@clip('idle3', True)
def _():   # raises the bow, tries the draw, sights along the arrow, lets it down again
    n = 141; r = N1(); a = AIM(hip=(.0, .01, -.02), hy=-30, cy=-62, hL=(.60, .02, -.06), sh=((.97, 0, -.22), (.21, -.12, .97)), ax=((.97, 0, -.22), (.21, -.12, .97)), head=(0, 6, 3), **ST); p = seq(n, (0, r), (16, r), (44, a), (84, a), (116, r), (140, r), lead=.7); d = still(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); return on(p, [(0, 's', .26), (26, 's', .28), (54, 's', .62), (80, 's', .62), (104, 's', .27), (140, 's', .26)]), {}
@clip('ready', True)
def _(): return on(still(G1(), 91, 4, .8)), {}
@clip('ready2', True)
def _(): return on(still(G2(), 101, 5, 1.)), {}
@clip('ready3', True)
def _():   # changes her footing lightly, the bow follows the eyes
    n = 111; u = np.arange(n) / (n - 1) * 2 * np.pi; return on(turn(shift(still(G3(), n, 6, .6), hip=col(.03 * np.sin(u), 0, -.010 * np.cos(2 * u))), body=yaw(6 * np.sin(u - .3)), head=yaw(4 * np.sin(u - .1)), sh=yaw(6 * np.sin(u - .6)))), {}
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.008 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), .10 * armR * np.cos(u), -.25 * armR * np.cos(u - .3)), hL=col(armL * np.cos(u - .15), -.10 * armL * np.cos(u), .25 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.1 * tw * np.cos(u - .25)) * roll(-.4 * rl * np.cos(u - a - .4)) * pitch(1.2 * np.cos(2 * u + .7)), head=yaw(-1. * tw * np.cos(u - .35)) * roll(.3 * rl * np.cos(u - a - .8)) * pitch(1. * np.cos(2 * u + 1.7)))
HANG = ((.18, .05, -.98), (.98, -.10, .18)); FIN = ((.10, .10, -1), (1, .2, .1))
@clip('walk', True)
def _():   # bow hanging in the left hand, arrow in the right
    v = 1.45; p, v, u = go(P(hip=(.02, 0, -.030), hp=1, cp=0, head=(0, 0, 0), hL=(.08, .12, -.52), eL=(-1, .6, 0), sh=HANG, hR=(.08, -.10, -.52), eR=(-1, -.6, 0), ax=FIN), 33, v, .61, .09, .02, .055, (3, -4), strike=-14, off=46); p = tread(p, u, 2 * np.pi * .305, .024, .017, 7, 4.5, .14, .11); return {**held(p, (-.30, .10, -.95)), 'v': v}, dict(speed=v)
@clip('walk2', True)
def _():   # stalking, arrow on the string
    v = 1.4; p, v, u = go(G2(hip=(.02, 0, -.10), hy=-12, cy=-34, cp=9, nk=(-12, 6, 0)), 35, v, .64, .07, .02, .07, (6, -10), strike=-6, off=38); return {**on(tread(p, u, 2 * np.pi * .32, .018, .009, 4, 2, 0, .02)), 'v': v}, dict(speed=v)
@clip('run', True)
def _():
    p, v, u = go(P(hip=(.07, 0, -.055), hp=8, cy=-3, cp=13, head=(0, 0, 0), nk=(0, 5, 0), hL=(.14, .12, -.36), eL=(-1, .6, .1), sh=((.55, .20, -.80), (.80, -.05, .55)), hR=(.12, -.10, -.34), eR=(-1, -.6, .1), ax=((.80, .30, -.2), (.2, .2, 1))), 21, 5.1, .31, .24, .05, .065, (2, -3), strike=-4, off=62); p = tread(p, u, 2 * np.pi * .175, .015, .040, 10, 5, .24, .14); return {**held(p, (-.80, .10, -.42)), 'v': v}, dict(speed=v)
@clip('run2', True)
def _():   # bent low, arrow on the string
    p, v, u = go(G1(hip=(.07, 0, -.08), hy=-10, hp=9, cy=-32, cp=17, head=(0, 0, 0), nk=(-12, 8, 0), hL=(.40, .04, -.32)), 21, 5.1, .31, .24, .05, .075, (4, -6), strike=-4, off=60); return {**on(tread(p, u, 2 * np.pi * .175, .015, .034, 5, 4, 0, .02)), 'v': v}, dict(speed=v)
# ------------------------------------------------ shots
def kick(p, i, a=1.): n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 3.) * np.sin(t * 1.1 + .2) * (np.arange(n) >= i); return turn(p, sh=pitch(9 * a * np.exp(-t / 5.) * (1 - np.exp(-t / 1.5)) * (np.arange(n) >= i)), body=pitch(-1.6 * a * r) * yaw(-2.5 * a * r))
QU = lambda **q: G1(**{**dict(cy=-46, cp=9, cr=-3, head=(0, 3, 0), nk=(-18, 4, 0), hR=(.24, .20, -.18), eR=(-.1, -.9, .5), ax=((.0, .55, -.83), (.9, .2, .2)), hL=(.44, .06, -.20)), **q})
def bowshot(aim, foll, n=43, hs=12, full=FULL, base=G1, st=None):
    s = base(); p = seq(n, (0, s), (8, aim), (hs, aim), (hs + 4, foll), (24, QU()), (28, QU(cy=-54, ax=((.4, .5, -.6), (.8, .1, .5)))), (35, s), (n - 1, s), lead=.5); p = st(p) if st else p; return {**shot(kick(p, hs + 1), [(0, LOW), (3, LOW + .04), (9, full)], hs, 23, 28, 35)}, dict(hit=(hs + 1) / (n - 1), release=(hs + 1) / (n - 1), draw=23 / (n - 1))
FO = dict(eR=(-1, -.6, .05), hR=(-.06, -.04, .05), hy=-54, cy=-82)
@clip('attack')
def _(): return bowshot(AIM(), AIM(**FO))
@clip('attack2')
def _():   # bow canted, body leaning into it
    c = ((.99, .02, -.04), (.05, -.62, .78)); return bowshot(AIM(hip=(.05, .0, -.11), cp=6, cr=5, head=(0, 3, 9), sh=c, ax=c, **WIDE), AIM(**{**FO, 'hip': (.05, 0, -.11), 'cp': 6, 'cr': 5}, head=(0, 3, 6), sh=c, ax=c, **WIDE), st=lambda p: step(step(p, 'L', 2, 8, .05), 'L', 28, 38, .04))
@clip('attack3')
def _():   # drops to a low crouch and shoots upward
    c = ((.985, .0, .17), (-.17, -.14, .97)); W = dict(fL=(.34, .11, 0, -6, 0), fR=(-.30, -.13, .02, -60, 40)); a = AIM(hip=(-.02, 0, -.30), hy=-46, cp=-4, head=(0, -5, 2), sh=c, ax=c, hL=(.63, .01, .10), **W); return bowshot(a, AIM(**{**FO, 'cp': -5}, hip=(-.02, 0, -.29), head=(0, -5, 1), sh=c, ax=c, hL=(.63, .01, .10), **W), st=lambda p: step(step(p, 'L', 1, 7, .04), 'L', 27, 38, .04))
@clip('attack4')
def _():   # quick shot from a side step
    W = dict(fL=(.22, .26, 0, -4, 0), fR=(-.26, .02, 0, -70, 0)); return bowshot(AIM(hip=(.0, .13, -.09), cr=-4, head=(0, 1, -3), **W), AIM(**FO, hip=(.0, .13, -.09), cr=-3, head=(0, 1, -2), **W), st=lambda p: step(step(step(step(p, 'L', 0, 5, .06), 'R', 3, 8, .06), 'R', 25, 33, .04), 'L', 30, 39, .04))
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, long shot: onto one knee, a deep breath, drawn past the ear, a high flat arrow
    n = 66; s = G1(); c = ((.975, .0, .22), (-.22, -.06, .97)); K = dict(fL=(.34, .11, 0, -4, 0), fR=(-.40, -.13, .03, -40, 66)); w = AIM(hip=(-.04, 0, -.40), hy=-44, cp=-9, cr=2, head=(0, -7, 3), nk=(-34, -5, 1), sh=c, ax=c, hL=(.62, .01, .13), hR=(.05, .06, .10), **K); e = AIM(hip=(-.02, 0, -.39), hy=-46, cy=-86, cp=-11, head=(0, -8, 1), nk=(-34, -6, 0), sh=c, ax=c, hL=(.62, .01, .13), hR=(-.12, -.08, .07), eR=(-1, -.7, .05), **K)
    p = seq(n, (0, s), (11, w), (20, w), (24, e), (36, e), (47, QU()), (52, G1()), (65, s), lead=.5); p = step(step(p, 'R', 1, 9, .05), 'L', 0, 6, .04); p = step(step(p, 'R', 38, 47, .05), 'L', 42, 52, .04); k = bump(n, 12, 16, 19, 21); p = shift(p, hL=col(0, tremble(n, .002, 3) * k, tremble(n, .003, 4) * k)); return {**shot(kick(p, 21, 1.4), [(0, LOW), (4, LOW + .04), (15, FULL + .02), (20, FULL + .05)], 20, 47, 52, 58), 'lift': .30 * bump(n, 6, 18, 22, 40)}, dict(hit=21 / (n - 1), release=21 / (n - 1), draw=47 / (n - 1))
@clip('castw')
def _():   # W, leaf step: a crouch, then she springs back, turning the cape round herself, and lands light and low
    n = 40; s = G1(); a = G1(hip=(.02, 0, -.26), hp=8, cy=-50, cp=22, head=(0, 6, 0), nk=(-22, 14, 0)); f = G1(hip=(-.04, 0, .30), hy=-30, hp=-12, cy=-40, cp=-6, head=(0, 6, 0), nk=(-18, 0, 0), hL=(.40, .16, -.14), fL=(.26, .10, .42, 0, 20), fR=(-.10, -.12, .50, -40, 50)); l = G1(hip=(-.04, 0, -.34), hp=10, cy=-54, cp=22, head=(0, 5, 0), nk=(-24, 12, 0), hL=(.42, .06, -.16), **WIDE); p = seq(n, (0, s), (2, a), (3, a), (8, f), (12, f), (17, l), (22, l), (39, s), lead=.3); return {**on(p, [(0, 's', LOW), (n - 1, 's', LOW)], False), 'spin': -360 * ease(np.clip((np.arange(n) - 3) / 13., 0, 1)), 'lift': .5 * bump(n, 3, 7, 12, 22)}, dict(hit=3 / (n - 1), land=17 / (n - 1), air=1)
@clip('ult')
def _():   # R, twilight mark: arrow to her brow, a whispered word, then its point names the one who will die
    n = 62; s = G1(); BL = dict(hL=(.10, .20, -.44), eL=(-.6, 1, -.2), sh=((.40, .30, -.86), (.86, -.2, .40))); w = P(hip=(-.02, 0, -.03), hy=-14, cy=-14, cp=6, head=(0, 13, 0), nk=(-6, 9, 0), hR=(.22, .16, .02), eR=(-.1, -1, -.6), ax=((.10, .40, .90), (-.8, .5, 0)), jaw=5, **BL, **SIDE); e = P(hip=(.08, .0, -.08), hy=10, hp=3, cy=26, cp=6, head=(0, 2, 0), nk=(12, 3, 0), hR=(.54, .06, .02), eR=(-.1, -1, -.3), ax=((1, 0, .02), (0, .3, 1)), **BL, fL=(.36, .10, 0, -6, 0), fR=(-.26, -.13, 0, -60, 24))
    p = seq(n, (0, s), (8, w), (12, w), (16, e), (38, e), (61, s), lead=.5); p = step(step(p, 'L', 11, 16, .05), 'L', 40, 52, .04); k = bump(n, 16, 19, 34, 38); p = shift(p, hR=col(0, tremble(n, .003, 3) * k, tremble(n, .003, 4) * k)); q, _ = reach(p, [(0, 's', LOW), (5, 'f'), (44, 'f'), (55, 's', BRACE + .01), (61, 's', LOW)], False); t = np.arange(n); a = np.stack([np.interp(t, [0, 7, 12, 16, 44, 55, 61], x) for x in ((.86, .06, .06, 1, 1, .9, .86), (.04, .1, .1, -.03, -.03, 0, .04), (-.5, 1, 1, .02, .02, -.4, -.5))], 1); return {**q, 'nk_': ((t < 1) | (t >= 55)) * 1., 'aw': ramp(n, 0, 5) - ramp(n, 46, 55), 'ad_': a, 'lift': .45 * bump(n, 6, 15, 30, 48)}, dict(hit=16 / (n - 1), hold=38 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return on(jolt(G1(), 13, (-.03, .008, -.012), -9, -7, 3, -10, jaw=5), LOW, False), {}
@clip('hit2')
def _(): return on(jolt(G1(), 13, (-.012, -.03, -.015), 9, 6, -6, 11, jaw=5), LOW, False), {}
@clip('hithard')
def _():
    n = 28; F = dict(fL=(.10, .11, 0, -4, 0), fR=(-.50, -.15, 0, -66, 10)); b = G1(hip=(-.20, .0, -.10), cy=-74, cp=-10, cr=7, head=(-14, -10, 8), nk=(-40, -9, 6), jaw=8, **F); g = G1(hip=(-.16, .0, -.20), cp=16, head=(2, 6, 0), **F); return on(step(step(step(seq(n, (0, G1()), (5, b), (8, b), (16, g), (18, g), (n - 1, G1()), lead=.4), 'R', 0, 5, .07), 'R', 18, 25, .05), 'L', 1, 7, .05), LOW, False), {}
@clip('block1')
def _(): return held(guard(G1(), G1(hip=(-.05, 0, -.10), cy=-50, cp=-2, head=(0, 4, 0), hL=(.46, .0, .02), eL=(-.1, 1, -.4), sh=((.80, -.55, .2), (.55, .80, .15)), hR=(.02, -.10, -.18), eR=(-1, -.6, 0), ax=((.6, .4, .4), (0, 0, 1))), 15, 10, -.03, -3, -3), (.55, .45, .70)), {}      # catches it on the bow
@clip('block2')
def _(): return on(guard(G1(), G1(hip=(-.12, -.06, -.12), cy=-78, cp=-14, cr=9, head=(0, -2, 8), nk=(-38, -6, 7)), 15, 10, -.03, 4, -2), LOW, False), {}      # leans out of the blow
# ------------------------------------------------ dying
DR = lambda p, d=(.9, -.3, 0): held(p, d)
@clip('death', land=40 / FPS)
def _():   # looks at the wound, kneels, bows over the bow and falls on her side
    n = 74; a = P(hip=(-.02, .0, -.18), hy=-14, hp=2, cy=-16, cp=14, head=(0, 24, 3), nk=(-6, 16, 0), jaw=6, hR=(.18, .14, -.32), eR=(-.4, -1, -.2), ax=((.1, .9, -.2), (.3, 0, .9)), hL=(.30, .10, -.34), eL=(-.3, 1, -.2), sh=((.5, .2, -.8), (.8, -.1, .5)), fL=(.14, .11, 0, 6, 10), fR=(-.14, -.13, 0, -30, 30)); b = P(hip=(.0, .0, -.60), hy=-4, cy=-8, cp=22, cr=3, head=(-4, 34, 6), nk=(-4, 26, 3), hR=(.18, .14, -.30), eR=(-.4, -1, -.2), ax=((.1, .9, -.2), (.3, 0, .9)), hL=(.40, .14, -.26), eL=(-.2, 1, -.1), sh=((.55, .6, -.5), (.6, -.7, -.1)), fL=(-.38, .11, .05, 6, 80), fR=(-.42, -.12, .05, -10, 80)); f = pose(hip=(.18, .22, -.92), hy=10, hp=8, hr=-80, cy=6, cp=10, cr=-82, head=(10, 16, -84), nk=(8, 14, -82), cf=1, hR=(.36, -.02, .10), eR=(-.2, -.3, .9), ax=((.93, .36, 0), (0, 0, 1)), hL=(.44, .14, .06), eL=(-.2, .2, -1), sh=((.4, .9, 0), (.9, -.4, .05)), fL=(-.44, .10, .05, 30, 60), fR=(-.34, -.06, .10, 24, 60)); g = settle(f, 'death', .4, 160); return DR(seq(n, (0, G1()), (10, a), (15, a), (25, b), (30, b), (41, {**g, 'hdR': f['hdR']}), (48, g), (n - 1, g), lead=.4), (.8, .5, -.03)), {}
@clip('death2', land=25 / FPS)
def _():   # thrown back, the cape under her, arms open
    n = 64; a = P(hip=(-.16, 0, -.02), hy=-20, hp=-12, cy=-26, cp=-28, cr=3, head=(-4, -28, 6), nk=(-8, -28, 2), jaw=9, hR=(.0, -.36, .10), eR=(-.4, -1, -.1), ax=((.2, -.8, .5), (0, .3, .9)), hL=(.34, .26, .16), eL=(-.2, 1, -.4), sh=((.6, .5, .5), (-.3, -.3, .9)), fL=(.22, .12, .10, 0, 0), fR=(-.22, -.14, 0, -40, 20)); f = pose(hip=(-.66, .02, -.93), hy=2, hp=-86, cy=2, cp=-88, cr=-2, head=(18, -82, -14), nk=(8, -86, -6), jaw=4, cf=1, hR=(.02, -.44, .04), eR=(0, -1, .2), ax=((.5, -.85, 0), (0, 0, 1)), hL=(.10, .44, .06), eL=(0, 1, .2), sh=((.3, .95, 0), (.95, -.3, .04)), fL=(.10, .16, .05, 24, -36), fR=(.14, -.12, .05, -20, -44)); g = settle(f, 'death2', .5, 160); return DR(shift(seq(n, (0, G1()), (7, a), (10, a), (25, {**g, 'hdR': f['hdR']}), (32, g), (n - 1, g), lead=.3), hip=col(0, 0, .02 * bump(n, 25, 28, 28, 33))), (.5, -.85, -.02)), {}
@clip('death3', land=29 / FPS)
def _():   # spun round by the blow, falls on her face
    n = 68; a = P(hip=(.0, .02, -.12), hy=10, hp=3, cy=30, cp=12, cr=-6, head=(40, 8, -8), nk=(36, 8, -6), jaw=8, hR=(.36, .06, -.12), eR=(-.2, -1, -.2), ax=((.8, .5, -.2), (0, 0, 1)), hL=(.0, .30, -.36), eL=(-.7, 1, 0), sh=((.1, .6, -.75), (.9, .1, .3)), fL=(.16, .13, 0, 24, 0), fR=(-.14, -.14, 0, -10, 34)); f = pose(hip=(.34, .06, -.94), hy=20, hp=84, cy=22, cp=84, cr=4, head=(58, 80, 10), nk=(40, 82, 6), cf=1, hR=(.34, -.28, .10), eR=(0, -1, .2), ax=((.80, -.60, 0), (0, 0, 1)), hL=(.28, .30, .08), eL=(0, 1, .2), sh=((.4, .9, 0), (.9, -.4, .03)), fL=(-.62, .22, .06, 26, 84), fR=(-.66, -.08, .06, 0, 84)); g = settle(f, 'death3', .4, 200); return DR(seq(n, (0, G1()), (9, a), (12, a), (29, {**g, 'hdR': f['hdR']}), (36, g), (n - 1, g), lead=.5), (.8, -.6, -.02)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # lifts the bow high in one hand, then a hand on her heart and a short bow of the head
    n = 131; r = N1(); u = P(hip=(.0, .0, .0), hy=-6, hp=-2, cy=-10, cp=-9, head=(0, -10, 0), nk=(-4, -10, 0), hL=(.16, .14, .46), eL=(-.1, 1, -.2), sh=((.95, .25, .1), (-.1, -.05, 1)), hR=(.10, -.14, -.46), eR=(-.8, -1, 0), ax=((.1, .2, -1), (1, 0, .1)), **ST); b = P(hip=(.0, .02, -.01), hy=-8, cy=-12, cp=6, head=(0, 19, 0), nk=(-4, 12, 0), hR=(.20, .22, -.16), eR=(-.2, -1, -.5), ax=((.0, .95, .25), (.1, -.2, .95)), hL=(.12, .16, -.48), eL=(-.7, 1, 0), sh=HANG, **ST)
    p = seq(n, (0, r), (6, r), (24, u), (58, u), (78, b), (96, b), (120, r), (130, r), lead=.8); q, _ = reach(p, [(0, 's', .26), (4, 's', .26), (16, 'f'), (100, 'f'), (118, 's', .26), (130, 's', .26)], True); t = np.arange(n); a = np.stack([np.interp(t, [0, 16, 58, 78, 98, 118, 130], x) for x in ((.5, -.3, -.3, .1, .1, .5, .5), (.3, .1, .1, .5, .5, .3, .3), (-.8, -.95, -.95, -.8, -.8, -.8, -.8))], 1); return {**q, 'nk_': ((t <= 4) | (t >= 118)) * 1., 'aw': ramp(n, 4, 14) - ramp(n, 106, 118), 'ad_': a, 'lift': .30 * bump(n, 8, 26, 50, 74)}, {}
@clip('victory2', True)
def _():   # rests the bow on her shoulder, chin high, looks slowly round
    n = 121; y = 20 * np.sin(np.arange(n) / (n - 1) * 2 * np.pi); p = still(N1(hip=(.0, .03, -.01), hr=3, cy=-8, cp=-5, head=(0, -8, 0), nk=(-4, -7, 0), hL=(.24, .04, -.16), eL=(-.4, 1, -.6), sh=((.55, .10, .83), (-.82, .12, .55)), hR=(.06, -.18, -.44), eR=(-.5, -1, .1), ax=((.1, .3, -.95), (1, 0, .1))), n, 9, 1.); return {**held(turn(p, head=yaw(y), body=yaw(.2 * y)), (-.25, .1, -.96)), 'lift': .15}, {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 24, 36, 76, 92); return {**on(turn(shift(still(N1(hip=(-.01, 0, -.008), hr=0, cp=-7, head=(4, -18, 0), nk=(-4, -13, 0), jaw=3), n, 41, .7), hip=col(-.03 * k, 0, -.02 * k), hL=col(0, 0, -.05 * k)), body=pitch(-4 * k)), .26), 'lift': .2 * k}, {}
@clip('panic', True)
def _():   # runs for the high ground, looks back once
    m = 19; q, v, u = go(P(hip=(.09, 0, -.045), hp=10, cy=-2, cp=17, head=(0, -2, 0), nk=(0, 7, 0), jaw=6, hL=(.16, .12, -.34), eL=(-1, .6, .1), sh=((.55, .20, -.80), (.80, -.05, .55)), hR=(.14, -.10, -.30), eR=(-1, -.6, .1), ax=((.80, .30, .1), (-.2, .2, 1))), m, 6., .29, .26, .05, .065, (2, -3), strike=-4, off=64); q = tread(q, u, 2 * np.pi * .16, .016, .044, 11, 5, .26, .18); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 10, 18, 34, 44); return {**held(turn(p, body=yaw(18 * k), head=yaw(48 * k)), (-.80, .10, -.42)), 'v': v}, dict(speed=v)
@clip('brace', True)
def _():   # low on one knee, the cape drawn round her, bow arm before the face
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.04, 0, -.50), hy=-10, hp=12, cy=-24, cp=28, head=(0, 28, 0), nk=(-10, 28, 0), hL=(.36, .04, .02), eL=(-.1, 1, -.5), sh=((.75, -.62, .1), (.55, .72, .4)), hR=(.20, .16, -.16), eR=(-.3, -1, -.4), ax=((.3, .9, .1), (0, 0, 1)), fL=(.30, .12, 0, 4, 0), fR=(-.44, -.13, .02, -14, 66)), n); return {**held(turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3))), body=pitch(t(1., 7)), head=roll(t(1.6, 8))), (.3, .9, .1)), 'v': 2.5}, {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.44, .02), eR=(-.5, -1, -.2), ax=((.5, -.6, .6), (0, .3, .9)), hL=(.12, .44, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.4, -.3, .6)), jaw=8, fL=(.10, .14, .30, 8, 30), fR=(-.10, -.16, .32, -16, 32))
@clip('swept', True)
def _(): return {**loose(LO, 61, 2), 'nk_': 0., 'aw': 1., 'lift': .8}, {}
@clip('swept2', True)
def _(): return {**loose(LO, 71, 6), 'nk_': 0., 'aw': 1., 'lift': .8}, {}
def finish():
    """a shot arrow waits 6 m under the ground from the picture after the release until the next one is taken"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); Q = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR')
    for c in J['clips']:
        if 'draw' in c: m = c['frames'] - 1; Q[c['start']:c['start'] + c['frames'], i][round(c['release'] * m):round(c['draw'] * m), 1, 3] -= 6.
    Q.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
