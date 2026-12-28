"""All movements of the harpoon heroine of the Tideshell (Iva).  FIG=iva python iva.py [name ...] -> out/iva.json + .bin
A whaler of 1.93 m: quiet, proud, wide in the stance. The harpoon is 2.1 m long and heavy, so the push always comes from the rear foot through the hips, and the shaft only finishes it. Three poses are taken from the painted sheet: standing with the harpoon planted and a fist on the hip, the low lunge, the throw with the free arm at the target.
Hands, harpoon and left palm are written in world directions (she looks along +X); P turns them into the heading of the chest."""
import sys
import umotion
from base import *
LEN, BUTT = .84, 1.26      # tip and foot of the harpoon, metres from the right grip
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: d = k[a]; d = (d, (0, 0, -1) if abs(d[2]) < .8 else (1, 0, 0)) if np.ndim(d[0]) == 0 else d; k[a] = (w(d[0]), w(d[1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def two(p, s=-.46, on=1.): return {**p, 's2': s, 'on2': on}      # the left hand holds the shaft s metres before (minus: behind) the right one
def loose_parts(R, T, p, loop, weight):
    """shoulder plates 72 % of the upper arm's way, skirt sides and sash with the thighs and a little late, hair hangs back"""
    n = len(R); up = lambda b: R[:, I(b)]; tr = lambda M: np.swapaxes(M, 1, 2); q = Ro.from_matrix
    def put(b, a, r): R[:, I(b)] = r; T[:, I(b)] = T[:, I(a)] + np.einsum('nij,j->ni', up(a), H(b) - H(a))
    C_ = up('chest')
    for s in 'LR':
        d0 = nrm(H('fore' + s) - H('arm' + s)); d = np.einsum('nji,nj->ni', C_, nrm(T[:, I('fore' + s)] - T[:, I('arm' + s)])); x = np.cross(np.broadcast_to(d0, d.shape), d); l = np.linalg.norm(x, axis=1); a = np.arctan2(l, d @ d0); a = .72 * np.minimum(a, 1.9); put('pad' + s, 'chest', C_ @ Ro.from_rotvec(x / np.maximum(l, 1e-6)[:, None] * a[:, None]).as_matrix())
    late = lambda r, f, k: (Ro.from_rotvec(lag(r, f, .4, loop).as_rotvec() * k) * r).as_matrix() if weight and n > 2 else r.as_matrix()
    put('skirtL', 'hips', late(q(up('thighL')), 3.4, .5)); put('skirtR', 'hips', late(q(up('thighR')), 3.4, .5)); th = q(up('thighL')); put('sash1', 'hips', late(th, 2.2, .7)); put('sash2', 'hips', late(th, 1.9, .8))
    hd, ch = q(up('head')), q(C_); h = ch * Ro.from_rotvec((ch.inv() * hd).as_rotvec() * .5); put('hair', 'head', late(h, 2.4, .6))
umotion.EXTRA.append(loose_parts)
ST = dict(fL=(.12, .15, 0, 16, 0), fR=(-.04, -.15, 0, -22, 0)); LU = dict(fR=(.42, -.12, 0, -4, 0), fL=(-.44, .22, 0, 46, 14)); LF = dict(fL=(.36, .15, 0, 6, 0), fR=(-.34, -.20, 0, -52, 14))
UPR = (.03, -.02, 1)
# standing: harpoon planted at her right side, fist on the hip, eyes to the right (first pose of the sheet)
N1 = B(hip=(-.005, .03, -.012), hy=4, hr=3, hp=-1, cy=-4, cp=-4, cr=-2, head=(-26, 0, 2), nk=(-14, -1, 0), hR=(.24, -.18, -.14), eR=(-.4, -1, -.5), ax=UPR, hL=(.02, .16, -.44), eL=(-.7, 1, .1), sh=((-.2, -.8, -.5), (.9, -.1, .3)), **ST)
N2 = lambda **q: N1(**{**dict(hy=-4, hr=-3, hip=(0, -.03, -.012), cy=6, cr=2, head=(12, 0, -2), nk=(8, -1, 0), hL=(.05, .20, -.52), eL=(-.8, .8, 0), sh=((.2, -.9, -.3), (.6, 0, -.8))), **q})
# low lunge with the right side ahead, tip low (second pose)
G1 = B(hip=(.02, .0, -.20), hy=34, hp=8, cy=46, cp=20, cr=-2, head=(-4, 3, 0), nk=(18, 8, 0), hR=(.40, .06, -.34), eR=(-.2, -1, -.5), ax=(.88, -.30, -.30), hL=(.05, .10, -.36), eL=(-.7, .9, .4), **LU)
G2 = lambda **q: G1(**{**dict(hip=(-.02, .02, -.15), cp=14, cy=40, hR=(.40, .06, -.26), ax=(.94, -.28, -.08)), **q})
G3 = lambda **q: G1(**{**dict(hip=(.05, -.02, -.24), cp=25, cy=50, head=(2, 2, 4), hR=(.42, .05, -.38)), **q})
def sea(p0, n, seed, s=1.):
    """breath from the belly, weight that rolls slowly from foot to foot as on a deck, calm searching eyes"""
    L = lambda a, i: noise(n, a * s, seed * 29 + i, (1, 2)); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 48))); u = np.arange(n) / (n - 1) * 2 * np.pi; p = hold(p0, n)
    p = shift(p, hip=col(L(.006, 1), .012 * s * np.sin(u) + L(.004, 2), .0035 * b), hR=col(L(.006, 3), 0, .006 * b), hL=col(L(.006, 4), 0, .006 * b)); return turn(p, hipR=roll(1.2 * s * np.sin(u)), body=pitch(-1.3 * b) * roll(-1.6 * s * np.sin(u - .4)) * yaw(L(1.6, 5)), head=yaw(L(3.5, 6)) * pitch(L(1.2, 7) + .6 * b) * roll(1.5 * s * np.sin(u - .9)))
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the foot of the harpoon really stands at tip (world) where on is 1"""
    foot = H('itemR') - nrm(V(*FIG['blade'])) * BUTT
    for _ in range(its): M = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    return p
def stay(p, at=(.26, -.36), on=None, loop=True): n = len(p['hip']); return plant(p, np.tile(V(at[0], at[1], .012), (n, 1)), np.ones(n) if on is None else on, loop)
@clip('idle', True)
def _(): return stay(sea(N1(), 121, 1)), {}
@clip('idle2', True)
def _():   # both hands on the shaft, looks out over the sea from side to side
    n = 141; y = curve(n, (0, 0), (20, 0), (44, 34), (70, 34), (104, -28), (122, -28), (138, 0), (140, 0)); p = sea(N2(cy=-8, head=(0, -2, 0), nk=(-2, -1, 0), hR=(.30, -.10, -.16), hL=(.30, .10, .02), eL=(-.2, 1, -.6)), n, 2, .8); return two(stay(turn(p, body=yaw(.2 * y), head=yaw(y)), (.34, -.16)), .16), {}
@clip('idle3', True)
def _():   # weighs the harpoon, looks along the shaft at the point, sets it down again
    n = 131; r = N1(head=(0, 0, 0), nk=(-2, 0, 0)); b = P(hip=(0, .0, -.02), hy=14, cy=20, cp=-3, head=(-6, 8, -5), nk=(6, 3, 0), hR=(.32, -.10, -.12), eR=(-.3, -1, -.5), ax=(.92, -.10, .30), hL=(.02, .16, -.44), eL=(-.7, 1, .1), sh=((-.2, -.8, -.5), (.9, -.1, .3)), **ST)
    p = seq(n, (0, r), (14, r), (40, b), (84, b), (108, r), (130, r), lead=.6); d = sea(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); k = bump(n, 40, 48, 74, 82); t = np.arange(n); p = turn(p, ax=pitch(5 * k * np.sin(t * .22)) * yaw(4 * k * np.sin(t * .15)), head=roll(3 * k * np.sin(t * .1))); return stay(shift(p, hR=col(0, 0, .02 * k * np.sin(t * .22 - .6))), on=1 - bump(n, 14, 22, 98, 108)), {}
@clip('ready', True)
def _(): return two(sea(G1(), 81, 4, .7)), {}
@clip('ready2', True)
def _(): return two(sea(G2(), 91, 5, 1.1)), {}
@clip('ready3', True)
def _():   # shifts forward and back over the wide stance, the point searches
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; p = sea(G3(), n, 6, .5); return two(turn(shift(p, hip=col(.05 * np.sin(u), 0, -.015 * np.cos(2 * u)), hR=col(-.02 * np.sin(u - .5), 0, .03 * np.sin(2 * u))), body=pitch(2 * np.sin(u - .4)), ax=pitch(6 * np.sin(2 * u - .5)) * yaw(5 * np.sin(u)))), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.010 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), 0, .25 * armR * np.cos(2 * u + .7)), hL=col(armL * np.cos(u - .15), -.12 * armL * np.cos(u), .30 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.2 * tw * np.cos(u - .25)) * roll(-.5 * rl * np.cos(u - a - .4)) * pitch(1.6 * np.cos(2 * u + .7)), head=yaw(-.9 * tw * np.cos(u - .4)) * roll(.4 * rl * np.cos(u - a - .8)) * pitch(1.4 * np.cos(2 * u + 1.7)))
@clip('walk', True)
def _():   # upright, the harpoon carried like a staff at her side
    p, v, u = go(P(hip=(.02, 0, -.035), hp=1, cp=-1, head=(0, 1, 0), hR=(.20, -.20, -.26), eR=(-.6, -1, -.4), ax=(.20, -.06, .98), hL=(.05, .16, -.52), eL=(-1, .5, 0), sh=((.1, -1, 0), (.4, 0, -1))), 33, 1.5, .62, .09, .03, .085, (6, -7), strike=-16, off=46); return tread(p, u, 2 * np.pi * .31, .022, .018, 7, 4.5, .05, .17), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G2(hip=(.02, 0, -.11), hy=8, hr=0, cy=26, cp=12, head=(0, 2, 0), hR=(.38, .02, -.28)), 34, 1.35, .64, .08, .03, .13, (10, -10), strike=-10, off=36); return two(tread(p, u, 2 * np.pi * .31, .024, .012, 4, 3, .02, 0)), dict(speed=v)
@clip('run', True)
def _():   # harpoon level in the right fist, the left arm works
    p, v, u = go(P(hip=(.07, 0, -.03), hp=8, cy=-6, cp=13, head=(0, 0, 0), nk=(0, 5, 0), hR=(.10, -.22, -.36), eR=(-1, -.6, 0), ax=(.97, .06, .16), hL=(.18, .10, -.30), eL=(-1, .5, .1), sh=((.3, -.9, 0), (.8, .2, .4))), 23, 4.7, .36, .24, .06, .10, (4, -5), strike=-6, off=60); return tread(p, u, 2 * np.pi * .18, .018, .042, 10, 5, .09, .24), dict(speed=v)
@clip('run2', True)
def _():   # charge: both hands, point ahead
    p, v, u = go(G1(hip=(.08, 0, -.07), hy=8, hp=9, cy=24, cp=20, head=(0, 0, 0), nk=(8, 8, 0), hR=(.38, .03, -.32), ax=(.97, -.20, -.02)), 23, 4.7, .36, .24, .06, .11, (5, -6), strike=-6, off=60); return two(tread(p, u, 2 * np.pi * .18, .018, .036, 6, 4, .02, 0)), dict(speed=v)
# ------------------------------------------------ blows. The rear leg pushes, the hips go, the shaft follows and is pulled back at once
THR = dict(hy=30, cy=44, nk=(16, 6, 0), eR=(-.2, -1, -.4), eL=(-.7, .9, .4)); BK = dict(fR=(.22, -.12, 0, -6, 0), fL=(-.44, .22, 0, 46, 0)); FW = dict(fR=(.66, -.12, 0, -2, 0), fL=(-.44, .22, 0, 40, 46))
def blow(n, hit, s, w, e, a=9, b=12, d=5, back=15, st=('R', .10), after=(), s2=((0, -.46),), lead=.8):
    p = seq(n, (0, s), (a, w), (b, w), (hit, e), (hit + d, e), *after, (n - 1, s), lead=lead); p = step(step(p, st[0], b - 1, hit - 1, st[1]), st[0], n - back, n - 3, .05); t = np.arange(n); return two(p, np.interp(t, [x for x, _ in s2], [y for _, y in s2]))
def shudder(p, i, a=1.): return thud(p, i, .012 * a, .03 * a)
@clip('attack')
def _():   # long straight thrust
    n = 46; s = G1(); w = P(**{**THR, 'hy': 44, 'cy': 62}, hip=(-.13, .02, -.17), hp=2, cp=8, cr=-3, head=(-4, 3, 0), hR=(.18, .02, -.30), ax=(.96, -.24, -.06), **BK); e = P(**{**THR, 'hy': 18, 'cy': 24}, hip=(.24, -.02, -.24), hp=10, cp=20, head=(0, 2, 0), hR=(.56, .10, -.16), ax=(.98, -.14, -.04), **FW)
    return shudder(blow(n, 17, s, w, e, s2=((0, -.46), (9, -.46), (17, -.62), (24, -.62), (36, -.46))), 18), dict(hit=17 / (n - 1))
@clip('attack2')
def _():   # one-handed stab from above, the free arm shows the way
    n = 48; s = G1(); w = P(hip=(-.08, -.02, -.08), hy=-22, hp=-3, cy=-46, cp=-10, cr=5, head=(0, 3, 0), nk=(-20, 0, 0), hR=(-.16, -.22, .32), eR=(-.4, -1, .1), ax=(.94, .08, -.24), hL=(.46, .06, .04), eL=(-.2, 1, -.5), sh=((.9, .1, .3), (-.3, 0, 1)), **LF); e = P(hip=(.18, .02, -.20), hy=16, hp=9, cy=26, cp=22, cr=-3, head=(0, 6, 0), nk=(8, 10, 0), hR=(.52, .06, .06), eR=(0, -1, .1), ax=(.86, .04, -.50), hL=(-.16, .26, -.32), eL=(-1, .5, .2), sh=((-.4, .3, -.8), (.8, 0, -.4)), **{**LF, 'fL': (.54, .15, 0, 5, 0), 'fR': (-.32, -.20, 0, -34, 50)})
    p = seq(n, (0, s), (10, w), (13, w), (18, e), (23, e), (47, s), lead=.8); p = step(step(p, 'L', 3, 10, .07), 'L', 12, 17, .07); p = step(step(p, 'L', 27, 37, .07), 'R', 33, 44, .08); t = np.arange(n); return two(shudder(p, 19), -.46, 1 - bump(n, 0, 5, 33, 44)), dict(hit=18 / (n - 1))
@clip('attack3')
def _():   # wide cut with the barbed head, from her right to her left
    n = 48; s = G1(); w = P(hip=(-.05, -.02, -.16), hy=-14, hp=3, cy=-34, cp=8, cr=5, head=(-4, 3, 0), nk=(-16, 3, 0), hR=(.16, -.28, -.18), eR=(-.4, -1, -.3), ax=(.12, -.97, .20), hL=(.2, .1, -.3), eL=(-.1, 1, -.6), **BK); m = P(hip=(.10, 0, -.20), hy=14, hp=6, cy=16, cp=14, cr=0, head=(0, 3, 0), hR=(.44, .04, -.18), eR=(-.2, -1, -.2), ax=(.97, -.20, -.04), hL=(.2, .1, -.3), eL=(-.4, 1, -.2), **FW); e = P(hip=(.12, .02, -.20), hy=40, hp=6, cy=60, cp=14, cr=-5, head=(14, 3, 0), nk=(34, 6, 0), hR=(.36, .22, -.20), eR=(.2, -1, -.2), ax=(.32, .94, -.08), hL=(0, .1, -.3), eL=(-.8, .8, 0), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (26, e), (47, s), lead=.8); p = step(step(p, 'R', 11, 16, .09), 'R', 32, 44, .05); return two(p, -.42), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # the foot of the shaft comes round first, then the point
    n = 52; s = G1(); w = P(hip=(-.02, .0, -.17), hy=40, hp=4, cy=58, cp=12, head=(0, 3, 0), nk=(26, 4, 0), hR=(.28, .10, -.10), eR=(-.1, -1, -.1), ax=(.30, .60, .74), hL=(0, .1, -.3), eL=(-.8, .9, 0), **LU); k = P(hip=(.08, .02, -.18), hy=-14, hp=5, cy=-28, cp=12, cr=2, head=(0, 3, 0), nk=(-12, 4, 0), hR=(.26, -.16, -.22), eR=(-.8, -1, 0), ax=(-.55, -.55, .60), hL=(.4, .1, -.2), eL=(-.1, 1, -.5), fR=(.42, -.12, 0, -4, 0), fL=(-.20, .20, 0, 30, 20)); e = P(**{**THR, 'hy': 18, 'cy': 26}, hip=(.24, -.02, -.24), hp=10, cp=20, head=(0, 2, 0), hR=(.54, .08, -.18), ax=(.98, -.12, -.08), fR=(.66, -.12, 0, -2, 0), fL=(-.30, .22, 0, 40, 40))
    p = seq(n, (0, s), (7, w), (13, k), (15, k), (21, e), (26, e), (51, s), lead=.7); p = step(step(step(p, 'L', 7, 13, .05), 'R', 15, 20, .08), 'L', 34, 42, .05); p = step(p, 'R', 40, 49, .04); return two(shudder(p, 22), -.44), dict(hit=21 / (n - 1))
@clip('attack5')
def _():   # drops low and thrusts up under the shield
    n = 48; s = G1(); w = P(**{**THR, 'hy': 44, 'cy': 62}, hip=(-.08, .02, -.36), hp=8, cp=26, cr=-4, head=(-4, -6, 0), hR=(.20, .02, -.42), ax=(.93, -.26, .22), **BK); e = P(**{**THR, 'hy': 14, 'cy': 20}, hip=(.22, -.02, -.12), hp=0, cp=-2, head=(0, -8, 0), hR=(.48, .10, .12), ax=(.84, -.10, .54), **FW)
    return shudder(blow(n, 18, s, w, e, 10, 13, s2=((0, -.46), (10, -.46), (18, -.56), (24, -.56), (36, -.46))), 19), dict(hit=18 / (n - 1))
@clip('attack6')
def _():   # two short quick stabs, the second one counts
    n = 48; s = G2(); w = P(**{**THR, 'hy': 38, 'cy': 54}, hip=(-.08, .02, -.15), hp=2, cp=8, head=(-2, 3, 0), hR=(.22, .02, -.24), ax=(.97, -.22, .02), **BK); e = P(**{**THR, 'hy': 20, 'cy': 28}, hip=(.12, 0, -.18), hp=6, cp=15, head=(0, 2, 0), hR=(.54, .08, -.10), ax=(.98, -.14, .06), **LU); f = P(**{**THR, 'hy': 14, 'cy': 18}, hip=(.24, -.02, -.24), hp=11, cp=22, head=(0, 4, 0), hR=(.54, .08, -.20), ax=(.96, -.12, -.20), **FW)
    p = seq(n, (0, s), (5, w), (10, e), (11, e), (15, w), (20, f), (25, f), (47, s), lead=.6); p = step(step(step(p, 'R', 5, 9, .05), 'R', 15, 19, .06), 'R', 32, 44, .05); return two(shudder(p, 21), -.46 - .12 * bump(n, 14, 20, 26, 36)), dict(hit=20 / (n - 1))
# ------------------------------------------------ spells
TH = dict(hy=-34, hp=-3, cy=-66, cp=-12, cr=8, head=(4, 0, -3), nk=(-26, -4, 0), hR=(-.22, -.20, .40), eR=(-.5, -1, .1), ax=(.90, .10, .30), hL=(.48, .16, .02), eL=(-.2, 1, -.5), sh=((.9, .1, .3), (-.4, 0, .9)))      # third pose of the sheet
@clip('cast')
def _():   # Q, harpoon on the rope: throws it and hauls it in hand over hand
    n = 78; s = G1(); w = P(**TH, hip=(-.12, -.02, -.10), **LF); m = P(hip=(.10, 0, -.12), hy=6, hp=3, cy=-4, cp=2, cr=3, head=(0, 2, 0), hR=(.10, -.16, .46), eR=(.1, -1, .1), ax=(.97, .04, .22), hL=(.18, .34, -.18), eL=(-.4, 1, -.2), sh=((.2, .6, -.7), (.8, 0, .3)), **{**LF, 'fL': (.54, .15, 0, 5, 0)}); h = P(hip=(.20, .02, -.16), hy=20, hp=9, cy=30, cp=17, cr=-4, head=(0, 4, 0), nk=(10, 8, 0), hR=(.54, .04, .20), eR=(0, -1, .1), ax=(.98, .06, .06), hL=(-.12, .30, -.32), eL=(-1, .5, .2), sh=((-.4, .3, -.8), (.8, 0, -.4)), **{**LF, 'fL': (.54, .15, 0, 5, 0), 'fR': (-.32, -.20, 0, -34, 50)})
    r1 = P(hip=(.10, 0, -.26), hy=14, hp=4, cy=26, cp=8, head=(0, 3, 0), nk=(10, 4, 0), hR=(.48, .06, -.22), eR=(-.3, -1, -.2), ax=(.96, 0, .1), hL=(.10, .12, -.38), eL=(-1, .7, .1), sh=((.2, -.9, 0), (.9, 0, .2)), fL=(.54, .15, 0, 5, 0), fR=(-.36, -.22, 0, -44, 0)); r2 = P(hip=(-.06, 0, -.24), hy=-18, hp=-4, cy=-34, cp=-8, cr=4, head=(0, 3, 0), nk=(-14, 0, 0), hR=(.02, -.16, -.34), eR=(-1, -.7, .1), ax=(.96, 0, .1), hL=(.50, -.02, -.16), eL=(-.2, 1, -.3), sh=((.2, -.9, 0), (.9, 0, .2)), fL=(.54, .15, 0, 5, 0), fR=(-.36, -.22, 0, -50, 0)); c = P(hip=(-.02, 0, -.14), hy=4, cy=0, cp=2, head=(0, 0, 0), hR=(.46, -.08, .02), eR=(-.1, -1, -.2), ax=(.96, -.05, .20), hL=(.20, .20, -.28), eL=(-.6, 1, -.1), sh=((.3, -.7, -.2), (.8, 0, .3)), fL=(.34, .15, 0, 8, 0), fR=(-.30, -.20, 0, -48, 0))
    p = seq(n, (0, s), (9, w), (12, w), (14, m), (16, h), (21, h), (28, r1), (34, r2), (40, r1), (46, r2), (56, c), (59, c), (77, s), lead=.5); p = step(step(step(p, 'L', 3, 9, .07), 'L', 11, 15, .08), 'L', 46, 54, .05); p = step(step(p, 'R', 62, 72, .08), 'L', 66, 75, .06); return two(p, -.46, 1 - bump(n, 0, 4, 62, 72)), dict(hit=16 / (n - 1), release=16 / (n - 1), back=56 / (n - 1), rope=23 / (n - 1))
@clip('castw')
def _():   # W, wide swing: one full turn with the harpoon at arm's length
    n = 56; s = G1(); w = P(hip=(-.02, .0, -.22), hy=26, hp=5, cy=52, cp=14, cr=-6, head=(20, 3, 0), nk=(34, 6, 0), hR=(.24, .20, -.24), eR=(.0, -1, -.1), ax=(.10, .96, .10), hL=(-.1, .2, -.3), eL=(-.9, .8, 0), sh=((-.2, .6, -.7), (.8, 0, -.4)), fL=(-.20, .22, 0, 30, 0), fR=(.28, -.16, 0, -8, 0)); o = P(hip=(.0, .0, -.18), hy=0, hp=3, cy=-10, cp=9, cr=3, head=(-14, 3, 0), nk=(-14, 5, 0), hR=(.36, -.36, -.08), eR=(-.3, -.8, -.5), ax=(.60, -.79, .04), hL=(-.10, .42, -.10), eL=(-.6, .8, -.3), sh=((-.2, .9, -.1), (.8, .2, .3)), fL=(-.16, .26, 0, 24, 0), fR=(.20, -.24, 0, -20, 0))
    p = seq(n, (0, s), (8, w), (10, w), (15, o), (31, o), (38, s), (55, s), lead=.6); t = np.arange(n); a = -360 * ease(np.clip((t - 8.5) / 23., 0, 1)); f = np.zeros(n)
    for sd, ph in (('L', 0.), ('R', .5)): k = bump(n, 9, 12, 28, 32); q = p['f' + sd].copy(); z = np.maximum(0, np.sin(2 * np.pi * ((t - 9) / 12. + ph))) * k; q[:, 2] += .07 * z; q[:, 4] += 26 * z; p['f' + sd] = q
    p = turn(p, body=pitch(3 * bump(n, 10, 14, 26, 32))); return {**two(p, -.46, 1 - bump(n, 6, 12, 32, 40)), 'spin': a}, dict(hit=15 / (n - 1))
@clip('ult')
def _():   # R, thrust with the wave: lifts the sea behind her, then drives it forward with her whole weight and holds
    n = 92; s = G1(); u = P(hip=(-.10, .0, -.02), hy=8, hp=-6, cy=14, cp=-18, head=(0, -10, 0), nk=(4, -12, 0), hR=(.20, .04, .46), eR=(0, -1, .1), ax=(.30, -.30, .90), hL=(0, .2, .2), eL=(-.2, 1, .1), **BK); w = P(**{**THR, 'hy': 48, 'cy': 70}, hip=(-.20, .02, -.26), hp=2, cp=10, cr=-4, head=(-4, 0, 0), hR=(.14, .04, -.28), ax=(.96, -.24, .06), **BK); e = P(**{**THR, 'hy': 10, 'cy': 14}, hip=(.30, -.02, -.30), hp=12, cp=22, head=(0, 0, 0), hR=(.56, .10, -.10), ax=(.99, -.10, .06), fR=(.74, -.12, 0, -2, 0), fL=(-.46, .22, 0, 40, 50))
    p = seq(n, (0, s), (8, u), (10, u), (14, w), (15, w), (18, e), (62, e), (91, s), lead=.6); p = step(step(p, 'R', 14, 18, .10), 'R', 66, 80, .06); k = bump(n, 18, 21, 52, 62); return two(turn(shift(shudder(p, 19, 1.6), hR=col(tremble(n, .006, 3) * k, 0, tremble(n, .006, 4) * k), hip=col(-.03 * k * np.sin(np.arange(n) * .16) ** 2, 0, 0)), body=pitch(tremble(n, .8, 5) * k), head=pitch(tremble(n, .8, 6) * k)), -.46 - .14 * bump(n, 14, 18, 62, 78)), dict(hit=18 / (n - 1), hold=62 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return two(jolt(G1(), 13, (-.035, .008, -.02), -9, -7, 3, -10, jaw=6)), {}
@clip('hit2')
def _(): return two(jolt(G1(), 13, (-.015, -.035, -.02), 9, 6, -6, 11, jaw=6)), {}
@clip('hithard')
def _():
    n = 30; F = dict(fR=(.18, -.14, 0, -8, 0), fL=(-.62, .24, 0, 46, 12)); b = G1(hip=(-.20, .02, -.16), hy=40, hp=-2, cy=62, cp=0, cr=-8, head=(16, -8, -10), nk=(34, -4, -6), jaw=10, hR=(.34, .10, -.16), ax=(.80, -.20, .50), **F); g = G1(hip=(-.16, .0, -.26), cp=26, head=(-2, 8, 2), **F)
    return two(step(step(step(seq(n, (0, G1()), (5, b), (9, b), (17, g), (20, g), (29, G1()), lead=.4), 'L', 0, 5, .07), 'L', 20, 27, .05), 'R', 1, 7, .05)), {}
@clip('block1')
def _(): return two(guard(G1(), P(hip=(-.05, 0, -.18), hy=10, hp=2, cy=14, cp=4, head=(0, 6, 0), nk=(4, 4, 0), hR=(.36, -.04, .16), eR=(-.1, -1, -.1), ax=(.20, -.90, .30), hL=(.3, .1, .1), eL=(-.1, 1, -.1), **LU), 15, 10, -.04, -3, -4), -.46), {}      # shaft across, high
@clip('block2')
def _(): return two(guard(G1(), P(hip=(-.05, .03, -.16), hy=24, hp=2, cy=30, cp=8, cr=-3, head=(-4, 6, 0), nk=(8, 4, 0), hR=(.40, -.06, -.36), eR=(-.4, -1, .1), ax=(.36, -.10, -.93), hL=(.3, .1, .1), eL=(-.2, 1, 0), **LU), 15, 10, -.04, 5, -2), -.46), {}      # point down, sweeps the blow aside
# ------------------------------------------------ dying
@clip('death', land=39 / FPS)
def _():   # sinks along the harpoon onto her knees, then forward onto the side of her face
    n = 72; a = P(hip=(.0, .0, -.22), hy=6, hp=2, cy=4, cp=18, head=(0, 22, 4), nk=(0, 14, 0), hR=(.30, -.10, -.04), ax=(.10, -.02, .99), hL=(.14, .06, -.38), eL=(-.6, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(.10, .16, 0, 14, 10), fR=(-.12, -.18, 0, -18, 30)); b = P(hip=(.02, .0, -.56), hy=4, hp=0, cy=0, cp=26, cr=4, head=(-6, 36, 8), nk=(0, 26, 4), hR=(.34, -.10, .02), ax=(.20, -.06, .97), hL=(.20, .02, -.40), eL=(-.5, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(-.34, .14, .05, 8, 78), fR=(-.38, -.16, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(.20, -.30, .36), eR=(0, -1, .3), ax=((.80, -.60, 0), (0, 0, -1)), hL=(-.10, .30, -.20), eL=(0, 1, .2), sh=((0, .2, -1), (1, 0, 0)), fL=(-.56, .16, .06, 14, 80), fR=(-.60, -.17, .06, -16, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (9, a), (13, a), (22, b), (28, b), (39, {**g, 'hdR': f['hdR']}), (45, g), (71, g), lead=.4); return two(p, -.46, 1 - ramp(n, 1, 7)), {}
@clip('death2', land=24 / FPS)
def _():   # thrown on her back, the harpoon falls beside her
    n = 64; a = P(hip=(-.16, 0, -.04), hy=-4, hp=-14, cy=-10, cp=-30, cr=5, head=(-4, -30, 6), nk=(-6, -28, 2), jaw=14, hR=(.20, -.34, .14), eR=(-.2, -1, -.2), ax=(.40, -.40, .82), hL=(.34, .26, .16), eL=(-.2, 1, -.4), sh=((.6, .2, .6), (-.6, 0, .7)), fL=(.20, .16, .12, 10, 0), fR=(-.24, -.20, 0, -20, 20)); f = pose(hip=(-.62, .04, -.90), hy=4, hp=-84, cy=6, cp=-86, cr=-4, head=(26, -80, -20), nk=(12, -84, -10), jaw=8, cf=1, hR=(.10, -.40, .06), eR=(0, -1, .3), ax=((.80, -.60, 0), (0, 0, -1)), hL=(.24, .34, .10), eL=(0, 1, .3), sh=((0, 0, 1), (.8, .5, 0)), fL=(.04, .22, .05, 34, -30), fR=(.10, -.18, .05, -26, -40)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (10, a), (24, {**g, 'hdR': f['hdR']}), (30, g), (63, g), lead=.3); return two(shift(p, hip=col(0, 0, .03 * bump(n, 24, 27, 27, 32))), -.46, 1 - ramp(n, 1, 6)), {}
@clip('death3', land=28 / FPS)
def _():   # turns away from the blow and drops on her left side
    n = 68; a = P(hip=(.02, .04, -.12), hy=36, hp=4, cy=64, cp=12, cr=-10, head=(48, 6, -14), nk=(56, 8, -8), jaw=12, hR=(.34, .10, -.20), eR=(-.1, -1, -.3), ax=(.70, .70, .10), hL=(-.10, .26, -.40), eL=(-1, .5, 0), sh=((-.4, .7, -.4), (.8, 0, -.4)), fL=(.10, .18, 0, 34, 0), fR=(-.10, -.18, .03, 10, 40)); f = pose(hip=(.04, .30, -.88), hy=40, hp=6, hr=-82, cy=36, cp=4, cr=-84, head=(52, 0, -90), nk=(44, 2, -86), jaw=8, cf=1, hR=(.40, .0, .10), eR=(-.2, -.3, .9), ax=((.90, .40, 0), (0, 0, -1)), hL=(.40, .10, .06), eL=(-.2, .2, -1), sh=((0, .1, 1), (.9, .3, 0)), fL=(.34, .14, .05, 40, 40), fR=(.22, -.06, .10, 30, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (8, a), (12, a), (28, {**g, 'hdR': f['hdR']}), (34, g), (67, g), lead=.5); return two(p, -.46, 1 - ramp(n, 1, 7)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # thrusts the harpoon to the sky, left fist with it, and shouts across the water
    n = 121; r = N1(head=(0, 0, 0), nk=(0, 0, 0)); d = P(hip=(.0, 0, -.12), hp=4, cy=-6, cp=12, head=(0, 8, 0), nk=(0, 8, 0), hR=(.26, -.14, -.06), eR=(-.3, -1, -.3), ax=(.06, -.08, .99), hL=(.20, .14, -.24), eL=(-.6, 1, -.2), sh=((0, -1, .1), (.3, 0, 1)), fL=(.14, .20, 0, 14, 0), fR=(-.06, -.20, 0, -20, 0)); u = P(hip=(.0, 0, .0), hp=-5, cy=-6, cp=-16, head=(0, -16, 0), nk=(0, -15, 0), jaw=16, hR=(.10, -.12, .46), eR=(0, -1, 0), ax=(.10, -.22, .97), hL=(.16, .20, .40), eL=(-.1, 1, -.1), sh=((-.1, -.9, .1), (0, .1, 1)), fL=(.14, .20, 0, 14, 0), fR=(-.06, -.20, 0, -20, 0))
    p = seq(n, (0, r), (8, r), (18, d), (25, u), (46, u), (54, d), (61, u), (92, u), (112, r), (120, r), lead=.7); k = bump(n, 26, 32, 42, 46) + bump(n, 62, 68, 84, 92); t = np.arange(n); return turn(shift(p, hip=col(0, 0, .006 * k * np.sin(t * .9)), hR=col(0, 0, .02 * k * np.sin(t * .5))), body=pitch(1.2 * k * np.sin(t * .9)), head=yaw(9 * k * np.sin(t * .13))), {}
@clip('victory2', True)
def _():   # harpoon over the shoulders, both arms over the shaft, laughs
    n = 111; b = P(hip=(0, .03, -.01), hy=5, hr=4, hp=-2, cy=-6, cp=-8, cr=-3, head=(8, -3, 5), nk=(2, -5, 0), jaw=8, hR=(.12, -.24, .10), eR=(-.3, -1, -.6), ax=(-.62, -.10, .78), hL=(.02, .16, -.44), eL=(-.7, 1, .1), sh=((-.2, -.8, -.5), (.9, -.1, .3)), **ST); p = sea(b, n, 9, 1.2); t = np.arange(n); k = bump(n, 26, 34, 64, 78); l = np.sin(t * 2 * np.pi / 10) * k; return turn(shift(p, mis=col(9 * k + 4 * np.abs(l), 0, 0), hip=col(0, 0, .005 * l)), body=pitch(1.8 * l - 5 * k), head=pitch(2 * l - 6 * k) * yaw(12 * np.sin(t * 2 * np.pi / 110))), {}
# ------------------------------------------------ the great flood: she knows the sea and faces it
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = sea(N1(hip=(-.02, 0, -.01), hy=0, hr=0, cy=0, cp=-12, head=(0, -20, 0), nk=(0, -16, 0), jaw=5, hL=(.14, .16, -.40), eL=(-.5, 1, -.1), sh=((.3, -.6, -.6), (.8, 0, .2))), n, 41, .7); return stay(turn(shift(p, hip=col(-.03 * k, 0, -.02 * k), hL=col(.10 * k, 0, .22 * k), mis=col(6 * k, 0, 0)), body=pitch(-3 * k))), {}
@clip('panic', True)
def _():   # runs, looks back over her shoulder once
    m = 21; q, v, u = go(P(hip=(.09, 0, -.04), hp=11, cy=-4, cp=18, head=(0, -2, 0), nk=(0, 8, 0), jaw=8, hR=(.06, -.24, -.30), eR=(-1, -.6, 0), ax=(.94, .04, .30), hL=(.16, .14, -.24), eL=(-1, .5, .1), sh=((.3, -.9, 0), (.8, .2, .4))), m, 5.6, .33, .27, .06, .10, (4, -5), strike=-4, off=62); q = tread(q, u, 2 * np.pi * .17, .02, .045, 12, 6, .10, .26); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 20, 38, 48); return turn(p, body=yaw(20 * k), head=yaw(52 * k)), dict(speed=v)
@clip('brace', True)
def _():   # kneels behind the planted harpoon, both hands on it, head down
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.04, 0, -.44), hy=0, hp=10, cy=0, cp=26, head=(0, 26, 0), nk=(0, 26, 0), jaw=2, hR=(.34, -.02, .06), eR=(-.1, -1, -.1), ax=(.36, 0, .93), hL=(.3, 0, .1), eL=(-.1, 1, -.1), fL=(.30, .16, 0, 8, 0), fR=(-.42, -.16, .02, -8, 62)), n); return two(turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3))), body=pitch(t(1.2, 7)), head=roll(t(2, 8))), .24), {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.42, .02), eR=(-.5, -1, -.2), ax=(.5, -.6, .6), hL=(.12, .42, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.8, -.4, 0)), jaw=10, fL=(.10, .18, .30, 8, 30), fR=(-.10, -.20, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
def finish():
    """cast: from the picture after the throw until the rope has brought it back, the harpoon waits under the ground; the game shows the flying one"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); Q = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR')
    for c in J['clips']:
        if 'release' in c: m = c['frames'] - 1; Q[c['start']:c['start'] + c['frames'], i][round(c['release'] * m) + 1:round(c['back'] * m), 1, 3] -= 6.
    Q.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
