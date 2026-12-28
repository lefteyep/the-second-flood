"""The two men who serve the human fire cannon.  FIG=crewA (man at the left rope, linstock in his outer hand) or FIG=crewB (right rope, rammer) python crew.py [name ...] -> out/crew?.json + .bin
Both are written as the man on the LEFT side of the sled (cannon at his right hand); kanone.py turns man B into his mirror image, adds the cannon and joins everything to one figure of 56 joints.
Coordinates: the cannon's own (metres, muzzle at x 1.48, height .91, vent at x -.45). A pose is written as if he stood at 0 0 looking along +X; place() carries it to his station and heading."""
import sys
import umotion
from base import *
A = os.environ['FIG'] == 'crewA'; MUZ = V(1.48, 0, .91); VENT = V(-.45, .03, 1.09)
def kn(d): d = nrm(V(*d)); b = V(0, 0, -1) if abs(d[2]) < .8 else V(1, 0, 0); return tuple(d), tuple(nrm(b - d * (b @ d)))
def P(dR=(.75, -.2, -.62), dL=(.2, .05, .96), **k):
    """hands, elbows and what the fists hold (dR rope hand, dL tool) in directions of the place he stands on, not of his chest"""
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    a, b = kn(dR); k['ax'] = (w(a), w(b)); a, b = kn(dL); k['sh'] = (w(a), w(b)); return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def pick(a, b): return a if A else b
def place(p, x, y, h):
    """x, y, heading: numbers or one per picture"""
    n = len(p['hip']); x, y, h = (np.broadcast_to(np.asarray(v, float), n) for v in (x, y, h)); r = Ro.from_euler('Z', h[:, None], degrees=True); o = dict(p); c = np.stack([x, y, 0 * x], 1)
    for k in ('hipR', 'spR', 'chR', 'nkR', 'hdR'): o[k] = (r * Ro.from_quat(p[k])).as_quat()
    q = p['hip'] + H('hips') * [1, 1, 0]; o['hip'] = r.apply(q) + c - H('hips') * [1, 1, 0]; o['mis'] = p['mis'] + col(0, h, 0)
    for f in ('fL', 'fR'): g = p[f].copy(); g[:, :3] = r.apply(g[:, :3]) + c; g[:, 3] += h; o[f] = g
    return o
def route(n, *kv):
    """stations (picture, x, y, heading): he stands between equal ones and goes between different ones"""
    t = [k[0] for k in kv]; f = np.arange(n); o = []
    for j in (1, 2, 3):
        v = np.zeros(n) + kv[0][j]
        for a, b in zip(kv, kv[1:]): v = v + (b[j] - a[j]) * ease((f - a[0]) / max(b[0] - a[0], 1))
        o.append(v)
    return o
def walk_(p, r, moves, h=.09, every=6.5):
    """real steps between the stations: a foot stands still in the world until its turn comes, then swings to where the body will be. moves: (from, to, first foot)"""
    n = len(p['hip']); want = {s: place(p, *r)['f' + s] for s in 'LR'}; o = place(p, *r)
    for s in 'LR':
        f = want[s].copy(); plan = []
        for a, b, first in moves:
            k = max(2, round((b - a) / every)); e = np.linspace(a, b, k + 1); plan += [(e[i], e[i + 1], min(int(round(e[i + 1] + (b - a) / k * .8)), b)) for i in range(k) if (i % 2 == 0) == (s == first)]
            # where nothing is planned the foot stays where it last came down
        g = f.copy(); cur = f[0].copy(); at = 0; g[:] = cur; mv = np.zeros(n, bool)
        for (a, b, _f) in moves: mv[a:b + 1] = True
        pl = sorted(plan); i = 0; q = 0
        while i < n:
            if q < len(pl) and i >= pl[q][0]:
                a, b, d = pl[q]; q += 1; to = f[min(d, n - 1)].copy(); st = cur.copy()
                for j in range(int(np.ceil(a)), min(int(b) + 1, n)): w = (j - a) / (b - a); e = ease(w); g[j] = st + (to - st) * e; g[j, 2] += h * np.sin(np.pi * min(w, 1)); g[j, 4] += 26 * np.sin(np.pi * min(1, w * 1.4)) * (w < .72) - 10 * bump(n, 0, 1, 1, 2)[0]
                i = max(int(b) + 1, i + 1); cur = to; g[i - 1:] = cur; continue
            if not mv[min(i, n - 1)]: cur = cur + (f[i] - f[max(i - 1, 0)]); g[i] = cur      # standing: the foot may roll and shift as the pose says
            else: g[i] = cur
            i += 1
        o['f' + s] = g
    return o
def reach(p, s, fist=None, tip=None, on=1., loop=False, its=6):
    """fist (world) and point the tool looks at (world), where on is 1"""
    n = len(p['hip']); on = np.broadcast_to(np.asarray(on, float), n)[:, None]; i = I('item' + s); g = nrm(V(*FIG['face' if s == 'L' else 'blade'])); k = 'sh' if s == 'L' else 'ax'; full = lambda v: np.broadcast_to(np.asarray(v, float), (n, 3))
    for _ in range(its):
        M = solve(p, loop)[:, i]; now = np.einsum('nij,j->ni', M[..., :3], H('item' + s)) + M[..., 3]; F = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True)
        if tip is not None:
            a = np.einsum('nij,j->ni', M[..., :3], g); d = nrm(full(tip) - (now if fist is None else full(fist))); x = np.cross(a, d); sn = np.linalg.norm(x, axis=1, keepdims=True); an = np.arctan2(sn, (a * d).sum(1, keepdims=True)); q = Ro.from_rotvec(x / np.maximum(sn, 1e-6) * an * on * .9); p = {**p, k: (F.inv() * q * F * Ro.from_quat(p[k])).as_quat()}
        if fist is not None: p = shift(p, **{'h' + s: F.inv().apply(full(fist) - now) * on * .95})
    return p
def breath(p0, n, seed, s=1.):
    L = lambda a, i: noise(n, a * s, seed * 31 + i + 500 * A, (1, 2)); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 48)) + A); p = hold(p0, n)
    p = shift(p, hip=col(L(.007, 1), .012 * s * np.sin(u + A) + L(.004, 2), .004 * b), hR=col(L(.006, 3), 0, .007 * b), hL=col(L(.006, 4), 0, .007 * b)); return turn(p, hipR=roll(1.2 * s * np.sin(u + A)), body=pitch(-1.6 * b) * roll(-1.4 * s * np.sin(u + A - .4)) * yaw(L(1.8, 5)), head=yaw(L(5, 6)) * pitch(L(1.5, 7) + .8 * b) * roll(1.4 * s * np.sin(u + A - .9)))
# ------------------------------------------------ stations: x, y, heading
S0 = (1.12, 1.00, pick(-8, -2)); VT = (.42, 1.16, -128); MZ = (2.58, .40, 180)
ST = dict(fL=(.12, .17, 0, 16, 0), fR=(-.07, -.17, 0, -20, 0)); LU = dict(fL=(.27, .17, 0, 10, 0), fR=(-.27, -.18, 0, -36, 8)); EL = dict(eR=(-.8, -1, .1), eL=(-.4, 1, -.6))
# at ease: rope slack in the inner fist, the tool upright on the ground (rammer) or on the shoulder (linstock)
N = B(hip=(0, .02, -.015), hy=-3, hr=2, cy=-2, cp=3, cr=-1, head=(5, 3, 0), nk=(2, 3, 0), hR=(.10, -.12, -.55), **(dict(hL=(.20, .02, -.24), dL=(-.42, .16, .89)) if A else dict(hL=(.26, .16, -.34), dL=(.03, -.04, 1))), **EL, **ST)
# on guard: crouched beside the barrel, eyes on the enemy
G = B(hip=(-.01, 0, -.12), hy=-6, hp=6, cy=-10, cp=17, cr=2, head=(6, 3, 0), nk=(0, 9, 0), hR=(.12, -.12, -.48), **(dict(hL=(.34, .10, -.22), dL=(.50, .10, .86)) if A else dict(hL=(.28, .16, -.28), dL=(-.18, .06, .98))), **EL, **LU)
def loc(p, n=None): return place(p, *S0)
@clip('idle', True)
def _(): return loc(breath(N(), 121, 1)), {}
@clip('idle2', True)
def _():
    n = 141; p = breath(N(), n, 2, .8)
    if A: y = curve(n, (0, 0), (18, 0), (40, 42), (66, 42), (98, -46), (118, -46), (138, 0), (140, 0)); return loc(turn(p, body=yaw(.3 * y), head=yaw(.8 * y) * pitch(-4 * bump(n, 20, 40, 118, 136)))), {}      # keeps watch
    a = N(hip=(.05, .03, -.03), hy=6, hr=-3, cy=10, cp=16, cr=5, head=(16, 14, 6), nk=(10, 12, 2), hL=(.40, .06, -.20), dL=(-.10, -.06, 1)); k = bump(n, 14, 40, 104, 130); q = blend(p, breath(a, n, 3, .8), k); return loc(turn(q, head=pitch(6 * k * np.sin(np.arange(n) * .11)))), {}      # leans on the rammer, tired
@clip('idle3', True)
def _():
    n = 131; r = N(); d = breath(r, n, 4, .7)
    if A:   # lifts the match to his mouth and blows on it
        a = N(hip=(-.01, .01, -.03), cy=6, cp=10, head=(14, 14, 0), nk=(8, 11, 0), hL=(.30, .02, -.50), eL=(-.5, 1, -.2), dL=(.18, -.12, .98)); p = seq(n, (0, r), (14, r), (36, a), (92, a), (116, r), (130, r), lead=.7); b = sum(bump(n, t, t + 7, t + 10, t + 16) for t in (42, 66)); p = turn(p, body=pitch(5 * b), head=pitch(5 * b)); p = shift(p, mis=col(9 * b, 0, 0))
    else:   # stretches his sore back, looks over at the other man and nods
        a = N(hip=(.05, .0, -.01), hp=-6, cy=0, cp=-17, head=(0, -22, 0), nk=(0, -18, 0), jaw=12, hR=(-.06, -.26, -.44), eR=(-1, -.6, 0)); b = N(cy=-14, head=(-62, 2, 0), nk=(-34, 2, 0)); p = seq(n, (0, r), (12, r), (32, a), (46, a), (68, b), (98, b), (118, r), (130, r), lead=.7); p = turn(p, head=pitch(9 * (bump(n, 74, 78, 78, 83) + bump(n, 83, 87, 87, 93))))
    return loc(shift(p, hip=d['hip'] - r['hip'])), {}
@clip('ready', True)
def _(): return loc(breath(G(), 81, 5, .9)), {}
@clip('ready2', True)
def _():
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; p = breath(G(hip=(.0, 0, -.16), cp=22), n, 6, .6); return loc(turn(shift(p, hip=col(.03 * np.sin(u + A), .02 * np.cos(u + A), -.01 * np.cos(2 * u))), body=yaw(4 * np.sin(u + A)), head=yaw(-14 * np.sin(u + 2 * A)))), {}
# ------------------------------------------------ pulling
def haul(n, v, duty, lift, base, off, ph, sway, bob, tw, look=0):
    """leans into the rope: the trunk falls forward and the rear leg pushes it on; the inner arm is a straight line back to the sled"""
    p, v, u = go(base, n, v, duty, lift, -.13, .10, (8, -10), strike=-6, off=off); q = np.cos(u - 2 * np.pi * duty / 2); s = np.cos(2 * u + .9)
    p = turn(shift(p, hip=col(.018 * np.cos(2 * u - .5), sway * q, bob * s), hL=col(.02 * np.cos(2 * u), 0, .015 * s), hR=col(.03 * np.cos(2 * u + 2.2), 0, .01 * s)), hipR=yaw(-tw * np.cos(u)) * roll(-2.5 * q), body=yaw(.9 * tw * np.cos(u - .3)) * pitch(3.2 * np.cos(2 * u + 2.4)) * roll(2.2 * q), head=yaw(-.7 * tw * np.cos(u - .5)) * pitch(-2 * np.cos(2 * u + 2.0)))
    k = int(round(ph * (n - 1))); return {a: np.concatenate([np.roll(x[:-1], k, 0), np.roll(x[:-1], k, 0)[:1]]) for a, x in p.items()}, v
HA = B(hip=(.05, 0, -.10), hp=16, cy=-14, cp=34, cr=2, head=(2, 6, 0), nk=(-2, 20, 0), jaw=3, hR=(-.26, -.10, -.44), eR=(-.6, -1, .3), dR=(.35, -.05, -.93), hL=(.20, .03, -.20), eL=(-.4, 1, -.6), dL=(-.62, .14, .77)); WP = (1.92, .66, 0)
@clip('walk', True)
def _(): p, v = haul(35, 1.4, .64, .08, HA(), 48, pick(0, .56), .024, .016, 5); return place(p, *WP), dict(speed=v)
@clip('walk2', True)
def _(): p, v = haul(37, 1.35, .66, .07, HA(cp=42, hip=(.05, 0, -.14), head=(-10, 14, 3), nk=(-8, 28, 0)), 50, pick(.30, .80), .028, .018, 6); return place(p, *WP), dict(speed=v)
@clip('run', True)
def _(): p, v = haul(23, 2.8, .48, .15, HA(hip=(.07, 0, -.08), hp=18, cp=36, jaw=8), 56, pick(0, .54), .018, .030, 8); return place(p, *WP), dict(speed=v)
@clip('run2', True)
def _(): p, v = haul(24, 2.8, .50, .14, HA(hip=(.07, 0, -.11), hp=20, cp=42, head=(-6, 12, 0), jaw=12), 56, pick(.26, .74), .020, .032, 9); return place(p, *WP), dict(speed=v)
# ------------------------------------------------ firing
HIT = 24
def recoil_x(n, back=.32, a=HIT, home=(48, 72)): t = np.maximum(0, np.arange(n) - a); k = 1 - np.exp(-t / 1.9); return -back * k * (1 - .5 * ease((np.arange(n) - home[0]) / 11) - .5 * ease((np.arange(n) - home[0] - 13) / 11))
def fire(kind):
    n = 121; g = G(); t = np.arange(n); bang = np.exp(-np.maximum(0, t - HIT) / 4.) * np.sin(np.maximum(0, t - HIT) * 1.1) * (t >= HIT); sx = recoil_x(n)
    pull = B(hip=(.10, 0, -.20), hp=20, cy=-18, cp=42, cr=2, head=(0, 10, 0), nk=(-4, 26, 0), jaw=8, hR=(-.20, -.12, -.40), eR=(-.6, -1, .3), dR=(.35, -.05, -.93), hL=(.26, .10, -.24), eL=(-.4, 1, -.6), dL=(-.4, .2, .85), fL=(.34, .17, 0, 6, 0), fR=(-.42, -.18, 0, -26, 34))
    if A:
        aim = P(hip=(.06, 0, -.10), hy=0, hp=8, cy=-10, cp=18, cr=0, head=(8, 12, 0), nk=(0, 14, 0), hR=(.0, -.30, -.40), eR=(-.8, -1, 0), hL=(.40, .0, -.18), eL=(-.2, 1, -.6), dL=(.9, 0, -.1), **LU)
        lay = P(hip=(.10, .02, -.14), hy=2, hp=10, cy=4, cp=24, cr=-3, head=(34, 14, -4), nk=(20, 18, 0), jaw=2, hR=(.14, -.26, .02), eR=(-.3, -1, -.1), hL=(.50, .0, -.18), eL=(-.2, 1, -.6), dL=(.9, 0, -.1), **LU)
        duck = P(hip=(-.10, .02, -.30), hy=4, hp=12, cy=10, cp=36, cr=-6, head=(52, 30, -10), nk=(30, 34, -4), jaw=10, hR=(.22, -.06, .14), eR=(.1, -1, .1), hL=(.30, .20, -.34), eL=(-.4, 1, -.4), dL=(.6, .5, .3), **LU)
        r = route(n, (0, *S0), (2, *S0), (15, *VT), (36, *VT), (50, S0[0] + .16, .92, 0), (74, S0[0] + .16, .92, 0), (84, *S0), (n - 1, *S0)); pw = pull()
        look = G(hip=(.02, .02, -.05), cp=6, cy=6, head=(-4, -5, 0), nk=(0, 0, 0), jaw=6, hL=(.34, .16, .02), dL=(.2, .1, .97))
        if kind == 1: end = [(86, g)]
        elif kind == 2: blow = G(cy=8, cp=14, head=(18, 14, 0), nk=(12, 14, 0), hL=(.30, .0, -.44), dL=(.12, -.1, .98)); end = [(84, g), (94, blow), (106, blow)]
        else: up = G(hip=(0, 0, -.02), hp=0, cp=-6, head=(-10, -8, 0), nk=(-6, -6, 0), jaw=16, hL=(.16, .16, .44), eL=(-.1, 1, 0), dL=(.1, .1, 1)); end = [(82, g), (92, up), (102, up)]
        p = seq(n, (0, g), (4, g), (14, aim), (18, aim), (21, lay), (HIT, lay), (28, duck), (34, duck), (42, look), (46, look), (52, pw), (72, pw), *end, (n - 1, g), lead=.5)
        h2 = ease((t - 52) / 6) * (1 - ease((t - 72) / 6)); jerk = h2 * (bump(n, 49, 54, 56, 60) + bump(n, 62, 67, 69, 73)); p = turn(shift(p, hip=col(.07 * jerk - .03 * bang, 0, -.03 * jerk + .02 * bang)), body=pitch(7 * jerk - 6 * bang), head=pitch(5 * bang)); p = walk_(p, r, [(2, 16, 'R'), (36, 50, 'R'), (74, 86, 'L')])
        on = bump(n, 12, 17, 24, 27); q = VENT + V(0, 0, .16) * (1 - ease((t - 17) / 4.))[:, None] + col(sx * 0, 0, 0); fist = q + nrm(V(.70, .62, .22)) * .95; return reach(p, 'L', fist, q, on), dict(hit=HIT / (n - 1), release=HIT / (n - 1))
    # man B: turns away and covers up, then round to the muzzle, rams the new charge home, back
    away = P(hip=(-.02, .04, -.24), hy=16, hp=14, cy=34, cp=34, cr=-6, head=(62, 26, -8), nk=(48, 30, -4), jaw=6, hR=(.24, .02, .12), eR=(.2, -1, .2), dR=(-.3, .3, .8), hL=(.24, .24, -.26), eL=(-.4, 1, -.5), dL=(-.1, .1, 1), **LU)
    sign = G(hip=(.03, 0, -.05), cp=4, head=(-2, -4, 0), nk=(-2, 0, 0), jaw=18, hL=(.18, .20, .30), eL=(-.1, 1, 0), dL=(.1, .1, 1)); drop = G(hip=(.08, 0, -.18), hp=10, cp=30, head=(0, 6, 0), nk=(0, 16, 0), jaw=18, hL=(.46, .10, -.10), eL=(-.2, 1, -.3), dL=(.96, .05, .10))
    r = route(n, (0, *S0), (34, *S0), (56, *MZ), (91, *MZ), (116, *S0), (n - 1, *S0)); FT = dict(fL=(.24, .18, 0, 12, 0), fR=(-.30, -.17, 0, -30, 14))
    lift = P(hip=(-.02, 0, -.06), hp=2, cy=4, cp=8, head=(0, 8, 0), nk=(0, 8, 0), hR=(.10, -.18, -.42), hL=(.10, .06, -.22), eL=(-.6, 1, .1), dL=(.98, 0, -.06), **FT); back = P(hip=(-.12, 0, -.10), hp=0, cy=26, cp=4, cr=2, head=(0, 8, 0), nk=(8, 8, 0), hR=(.18, -.16, -.34), hL=(-.04, .06, -.34), eL=(-1, .7, .1), dL=(1, 0, 0), **FT); home = P(hip=(.20, .0, -.20), hp=16, cy=-14, cp=34, cr=-2, head=(0, 10, 0), nk=(-6, 22, 0), jaw=8, hR=(.0, -.24, -.40), hL=(.52, -.02, -.24), eL=(-.4, 1, -.1), dL=(1, 0, 0), **FT)
    ram = [(66, back), (71, home), (74, home), (80, back), (85, home), (89, home)] if kind == 1 else [(68, back), (76, home), (88, home)] if kind == 2 else [(64, back), (68, home), (72, back), (76, home), (80, back), (85, home), (89, home)]
    first = [(5, g), (15, sign), (19, sign), (23, drop), (28, away), (33, away)] if kind == 3 else [(5, g), (15, away), (32, away)]
    p = seq(n, (0, g), *first, (42, G(cy=0)), (57, lift), (60, lift), *ram, (103, G(cp=8, cy=6)), (n - 1, g), lead=.4); ends = [a for a, q in ram if q is home]; k = sum(np.exp(-np.maximum(0, t - a - 1) / 2.5) * np.sin(np.maximum(0, t - a - 1) * 1.6) * (t > a) for a in ends[:1] + ends[1:2 if kind == 1 else 3 if kind == 3 else 1])
    p = turn(shift(p, hip=col(-.03 * bang - .015 * k, 0, .02 * bang)), body=pitch(-6 * bang - 3 * k), head=pitch(6 * bang + 3 * k)); p = walk_(p, r, [(34, 57, 'L'), (90, 117, 'R')])
    s_ = curve(n, (0, 0), (57, 0), *[(a, 0. if q is back else 1.) for a, q in ram], (94, 0), (n - 1, 0)); on = bump(n, 57, 63, 91, 96); fist = col(2.50 - .62 * s_ + sx, 0, .925 - .015 * s_); return reach(p, 'L', fist, V(-3, 0, .90), on), dict(hit=HIT / (n - 1), release=HIT / (n - 1))
@clip('attack')
def _(): return fire(1)
@clip('attack2')
def _(): return fire(2)
@clip('attack3')
def _(): return fire(3)
# ------------------------------------------------ hit, death
@clip('hit1')
def _(): return loc(jolt(G(), 13, (-.03, .02, -.02), 8, -6, 4, 10, jaw=6)), {}
@clip('hit2')
def _(): return loc(jolt(G(), 13, (-.01, .035, -.02), -8, 5, -6, -10, jaw=6)), {}
@clip('hithard')
def _():
    n = 28; F_ = dict(fL=(.16, .30, 0, 16, 0), fR=(-.40, -.16, 0, -40, 10)); b = G(hip=(-.14, .10, -.16), hp=-4, cy=16, cp=-4, cr=-10, head=(20, -10, -8), nk=(18, -8, -6), jaw=14, hL=(.30, .34, .06), dL=(.2, .5, .8), **F_); c = G(hip=(-.08, .08, -.32), cp=34, cr=-4, head=(6, 16, 0), hL=(.32, .24, -.36), dL=(.3, .3, .9), **F_)
    return loc(step(step(seq(n, (0, G()), (5, b), (8, b), (16, c), (19, c), (n - 1, G()), lead=.4), 'L', 0, 5, .07), 'L', 19, 26, .05)), {}
TL = dict(eL=(0, 1, .3))
def onback(n, a0, land, tag, h1):   # thrown on his back, away from the sled
    a = P(hip=(-.16, 0, -.04), hy=8, hp=-14, cy=12, cp=-28, cr=-5, head=(4, -28, -6), nk=(6, -26, -2), jaw=18, hR=(.30, -.30, .10), eR=(-.2, -1, -.3), dR=(.4, -.5, .6), hL=(.14, .34, .10), eL=(-.2, 1, -.2), dL=(.2, .5, .8), fL=(-.24, .20, 0, 26, 20), fR=(.26, -.16, .14, -10, 0)); f = pose(hip=(-.62, -.02, -.90), hy=-4, hp=-84, cy=-6, cp=-86, cr=4, head=(-28, -80, 20), nk=(-12, -84, 10), jaw=10, cf=1, hR=(.08, -.32, -.40), eR=(0, -1, .1), ax=((.8, -.6, 0), (.6, .8, 0)), hL=(.06, .46, .06), eL=(0, 1, .3), sh=((.75, .65, 0), (0, 0, 1)), fL=(.34, .22, .16, 30, -62), fR=(.40, -.16, .16, -20, -66)); g = settle(f, tag, .5, 160)
    r = [np.full(n, S0[0]), np.full(n, S0[1]) + .25 * ease((np.arange(n) - a0) / (land - a0)), S0[2] + (h1 - S0[2]) * ease((np.arange(n) - a0 + 3) / 12.)]; p = seq(n, (0, G()), (a0, G(cp=22)), (a0 + 6, a), (a0 + 8, a), (land, {**g, 'hdR': f['hdR']}), (land + 6, g), (n - 1, g), lead=.3); return place(shift(p, hip=col(0, 0, .03 * bump(n, land, land + 3, land + 3, land + 8))), *r), dict(land=land / FPS)
def onface(n, a0, land, tag, h1, xy):   # goes down on his knees, then forward on his face
    a = P(hip=(-.02, .0, -.20), hy=-4, hp=4, cy=-6, cp=30, head=(0, 28, 4), nk=(0, 24, 0), jaw=12, hR=(.22, .10, -.34), eR=(-.4, -1, 0), hL=(.36, .10, -.22), eL=(-.4, 1, -.2), dL=(.1, .1, 1), fL=(.16, .16, 0, 14, 0), fR=(-.18, -.18, 0, -18, 30)); b = P(hip=(.02, .0, -.54), hy=-4, cy=-4, cp=26, cr=4, head=(-6, 36, 8), nk=(0, 26, 4), jaw=12, hR=(.22, .08, -.34), eR=(-.4, -1, 0), hL=(.40, .08, -.10), eL=(-.3, 1, -.2), dL=(.15, .05, 1), fL=(-.34, .14, .05, 8, 78), fR=(-.38, -.16, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(-.10, -.30, -.20), eR=(0, -1, .2), ax=((.4, -.9, 0), (0, 0, 1)), hL=(.16, .34, .34), eL=(0, 1, .3), sh=((.8, .6, 0), (0, 0, 1)), fL=(-.56, .16, .06, 14, 80), fR=(-.60, -.17, .06, -16, 80)); g = settle(f, tag, .5, 160)
    e = ease((np.arange(n) - a0 + 4) / 12.); r = [S0[i] + (v - S0[i]) * e for i, v in enumerate((*xy, h1))]; p = seq(n, (0, G()), (a0, G(cp=22)), (a0 + 9, a), (a0 + 12, a), (a0 + 20, b), (a0 + 25, b), (land, {**g, 'hdR': f['hdR']}), (land + 6, g), (n - 1, g), lead=.4); return place(p, *r), dict(land=land / FPS)
@clip('death')
def _(): return onback(82, 2, 20, 'death', -84) if A else onface(82, 6, 44, 'death', 28, (1.25, 1.20))
@clip('death2')
def _(): return onface(86, 2, 40, 'death2', 62, (1.05, 1.25)) if A else onback(86, 12, 31, 'death2', -100)
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # tools to the sky, twice, and a roar
    n = 111; r = N(head=(0, 0, 0)); d = G(hip=(0, 0, -.12), cp=14, hL=(.26, .10, -.10), dL=(.1, .05, 1)); u = N(hip=(0, 0, .0), hp=-4, cy=8, cp=-13, head=(0, -14, 0), nk=(0, -13, 0), jaw=18, hL=(.14, .14, .46), eL=(0, 1, -.1), dL=(.06, .10, .99), hR=(.24, -.20, -.10), eR=(-.4, -1, -.2), dR=(.3, -.2, .9)); o = pick(0, 5)
    p = seq(n, (0, r), (8 + o, r), (18 + o, d), (25 + o, u), (40 + o, u), (48 + o, d), (55 + o, u), (80 + o, u), (100, r), (110, r), lead=.7); k = bump(n, 26, 32, 38, 44) + bump(n, 58, 64, 76, 86); t = np.arange(n); return loc(turn(shift(p, hL=col(0, 0, .03 * k * np.sin(t * .5 + A)), hip=col(0, 0, .006 * k * np.sin(t * .9))), head=yaw(10 * k * np.sin(t * .13 + A)))), {}
@clip('victory2', True)
def _():   # A slaps the barrel like a good horse, B pounds the rammer on the ground
    n = 101; t = np.arange(n); r = N(head=(0, 0, 0)); u = np.arange(n) / (n - 1) * 2 * np.pi
    if A:
        a = N(hip=(.0, -.10, -.03), hy=-20, cy=-42, cp=12, cr=4, head=(-34, 4, 0), nk=(-36, 6, 0), jaw=12, hR=(.24, -.40, -.16), eR=(-.4, -1, .2), dR=(.8, -.5, .1)); p = seq(n, (0, r), (6, r), (20, a), (74, a), (94, r), (100, r), lead=.5); s = sum(bump(n, x - 7, x - 3, x - 2, x) for x in (28, 42, 56, 70)); return loc(turn(shift(p, hR=col(0, .05 * s, .22 * s)), body=pitch(-4 * s))), {}
    p = breath(N(head=(0, -6, 0), nk=(0, -4, 0), jaw=12), n, 9, .6); L = sum(bump(n, x - 9, x - 3, x - 2, x) for x in (28, 46, 64)); s = sum(bump(n, x - 1, x + 1, x + 1, x + 7) for x in (28, 46, 64)); return loc(turn(shift(p, hL=col(0, 0, .22 * L), hip=col(0, 0, -.02 * s)), body=pitch(4 * s - 4 * L), head=yaw(-16 * np.sin(u)) * pitch(-5 * L))), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 22 + 8 * A, 34 + 8 * A, 70, 88); p = breath(N(hip=(-.02, 0, -.01), hy=0, cy=pick(4, -6), cp=-11, head=(pick(6, -8), -20, 0), nk=(0, -15, 0), jaw=8, hL=(.26, .14, -.36), dL=(.2, .05, .97)), n, 41, .7); return loc(turn(shift(p, hip=col(-.04 * k, 0, -.03 * k), hR=col(.14 * k, -.02 * k, .22 * k), mis=col(6 * k, 0, 0)), body=pitch(-4 * k))), {}
@clip('panic', True)
def _():   # they will not leave the gun: they drag it at a run, one looks back
    m = 21; q, v = haul(m, 3.6, .42, .20, HA(hip=(.09, 0, -.07), hp=20, cp=38, head=(0, 0, 0), nk=(0, 16, 0), jaw=16), 60, pick(0, .54), .016, .038, 10); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 20, 36, 46) if A else bump(n, 30, 38, 50, 58); return place(turn(p, body=yaw(18 * k), head=yaw(58 * k)), *WP), dict(speed=v)
@clip('brace', True)
def _():   # kneel against the sled, heads down, holding on
    n = 61; t = lambda x, i: tremble(n, x, i + 20 * A); p = hold(P(hip=(-.02, 0, -.46), hp=12, cp=34, head=(-10, 34, 6), nk=(-6, 34, 4), jaw=2, hR=(.34, -.10, -.16), eR=(-.2, -1, .1), dR=(.3, -.8, .5), hL=(.36, -.06, -.06), eL=(-.1, 1, -.1), dL=(.1, -.1, 1), fL=(.28, .16, 0, 8, 0), fR=(-.40, -.16, .02, -8, 62)), n); return place(turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3))), body=pitch(t(1.2, 7)), head=roll(t(2, 8))), pick(.62, .80), .98, pick(-74, -96)), {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.16, -.42, .02), eR=(-.5, -1, -.2), dR=(.5, -.6, .6), hL=(.12, .42, .06), eL=(-.5, 1, -.2), dL=(.4, .6, .6), jaw=12, fL=(.10, .18, .30, 8, 30), fR=(-.10, -.20, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, pick(2, 5)), {}
@clip('swept2', True)
def _(): return loose(LO, 71, pick(6, 3)), {}
if __name__ == '__main__': write(sys.argv[1:])
