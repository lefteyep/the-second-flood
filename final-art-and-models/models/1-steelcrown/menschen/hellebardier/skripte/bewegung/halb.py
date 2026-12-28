"""All movements of the human halberdier.  FIG=halb python halb.py [name ...] -> out/halb.json + .bin
A grizzled veteran of the line: heavy stance, left foot ahead, the shaft always led by two hands. The weight does the work: the thrust comes from the rear foot, the chop falls, the sweep is thrown by the hips.
Hands and halberd are written in world directions (he looks along +X); P turns them into the heading of the chest. The shaft may roll and slide in the right fist (sl: metres towards the blade), so the hand keeps its natural grip and the axe edge still leads every cut."""
import sys
import umotion
from base import *
BUTT, TIP = .80, 1.35
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: d = k[a]; d = (d, (0, 0, -1) if abs(d[2]) < .8 else (1, 0, 0)) if np.ndim(d[0]) == 0 else d; k[a] = (w(d[0]), w(d[1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def two(p, s=.45, on=1., sl=0.): return {**p, 's2': s, 'on2': on, 'sl': sl}      # the left hand holds the shaft s metres before the right one
def keys(n, *kv): t = [a for a, _ in kv]; return PchipInterpolator(t, [b for _, b in kv])(np.clip(np.arange(n), t[0], t[-1]))
AXE = nrm(V(*FIG['axe'])); BL = nrm(V(*FIG['blade']))
def shaft(R, T, p, loop, weight):
    """the halberd in the fist: turns about the shaft until the axe edge points where the pose wants it, slides by sl"""
    n = len(R); i = I('itemR'); hd = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True); ch = Ro.from_quat(p['chR']); F = hd * Ro.from_rotvec((hd.inv() * ch).as_rotvec() * p['mis'][:, 2:3])
    e = F.apply(Ro.from_quat(p['ax']).as_matrix()[:, :, 1]); d = R[:, i] @ BL; R[:, i] = frame(d, e) @ frame(BL, AXE).T; T[:, i] = T[:, i] + d * np.broadcast_to(np.asarray(p.get('sl', 0.), float), n)[:, None]
def skirt(R, T, p, loop, weight):
    """long heavy split skirt: the back lifts half as far as a short one, the front goes with the thigh a little more"""
    h = R[:, I('hips')]; m = np.swapaxes(h, 1, 2)
    for b, k in (('skirtF', 1.35), ('skirtB', .5)): R[:, I(b)] = h @ Ro.from_rotvec(Ro.from_matrix(m @ R[:, I(b)]).as_rotvec() * k).as_matrix()
umotion.EXTRA += [shaft, skirt]
ST = dict(fL=(.10, .16, 0, 18, 0), fR=(-.05, -.16, 0, -24, 0)); LU = dict(fL=(.37, .17, 0, 8, 0), fR=(-.35, -.24, 0, -54, 0)); BK = dict(fL=(.26, .13, 0, 6, 0), fR=(-.34, -.19, 0, -52, 0)); FW = dict(fL=(.64, .13, 0, 2, 0), fR=(-.34, -.19, 0, -44, 48))
EL = dict(eR=(-.6, -1, .1), eL=(-.1, .9, -.7))
# standing: halberd planted at his right side, left thumb in the belt
N1 = B(hip=(-.005, .025, -.012), hy=-4, hr=2, cy=3, cp=-1, cr=-1, head=(8, 1, 0), nk=(4, 0, 0), hR=(.26, -.27, -.24), eR=(-.5, -1, -.4), ax=(.02, -.03, 1), hL=(.10, .10, -.50), eL=(-.9, .9, .1), sh=((.1, -.7, -.7), (.8, -.3, .2)), **ST)
N2 = lambda **q: N1(**{**dict(hy=4, hr=-2, hip=(0, -.03, -.015), cy=-3, cr=1, head=(-6, 1, 0), nk=(-4, 0, 0)), **q})
# guard: left side ahead, right fist at the hip, the point lowered at the enemy
G1 = B(hip=(-.02, 0, -.12), hy=-34, hp=5, cy=-44, cp=11, cr=2, head=(0, 4, 0), nk=(-18, 6, 0), hR=(.13, -.20, -.34), ax=((.90, .42, .06), (.42, -.90, .1)), hL=(.3, -.2, -.3), **EL, **LU)
G2 = lambda **q: G1(**{**dict(hip=(-.03, 0, -.09), cp=7, hR=(.13, -.18, -.36), ax=((.82, .40, .40), (.50, -.84, .1))), **q})
G3 = lambda **q: G1(**{**dict(hip=(.03, 0, -.17), cp=17, hR=(.15, -.21, -.28), ax=((.92, .37, -.10), (.44, -.89, .1)), head=(2, 5, 0)), **q})
def breath(p0, n, seed, s=1.):
    """slow breath of an older man under a heavy jacket, weight that settles from one foot to the other, watchful eyes"""
    L = lambda a, i: noise(n, a * s, seed * 31 + i, (1, 2)); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 52))); p = hold(p0, n)
    p = shift(p, hip=col(L(.006, 1), .010 * s * np.sin(u) + L(.004, 2), .0035 * b), hR=col(L(.005, 3), 0, .006 * b), hL=col(L(.005, 4), 0, .006 * b)); return turn(p, hipR=roll(1. * s * np.sin(u)), body=pitch(-1.4 * b) * roll(-1.3 * s * np.sin(u - .4)) * yaw(L(1.6, 5)), head=yaw(L(4, 6)) * pitch(L(1.2, 7) + .7 * b) * roll(1.2 * s * np.sin(u - .9)))
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the foot of the shaft really stands at tip (world) where on is 1"""
    foot = H('itemR') - BL * BUTT
    for _ in range(its): M = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    return p
SL = -.41      # standing he holds the shaft higher up
def stay(p, at=(.24, -.54), on=None, loop=True): n = len(p['hip']); p = {'sl': SL, **p}; return plant(p, np.tile(V(at[0], at[1], .012), (n, 1)), np.ones(n) if on is None else on, loop)
@clip('idle', True)
def _(): return stay(breath(N1(), 121, 1)), {}
@clip('idle2', True)
def _():   # leans on the shaft with both hands, looks along the line
    n = 141; y = curve(n, (0, 0), (20, 0), (44, -36), (70, -36), (104, 30), (122, 30), (138, 0), (140, 0)); p = breath(N2(hip=(.02, -.02, -.02), cy=-10, cp=7, head=(0, 2, 0), nk=(-2, 3, 0), hR=(.32, .02, -.24), eL=(-.2, 1, -.6)), n, 2, .8); return stay(two(turn(p, body=yaw(.2 * y), head=yaw(y)), .17, 1., SL), (.36, -.16)), {}
@clip('idle3', True)
def _():   # lifts the halberd, checks the edge, sets it down hard
    n = 131; r = N1(head=(0, 1, 0)); b = N1(hip=(0, .0, -.02), hy=10, cy=16, cp=-2, head=(-14, -12, -5), nk=(2, -7, 0), hR=(.34, -.06, -.16), ax=((.30, .12, .94), (.75, .60, -.25)))
    p = seq(n, (0, r), (14, r), (40, b), (84, b), (108, r), (130, r), lead=.6); d = breath(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); k = bump(n, 40, 48, 74, 82); t = np.arange(n); p = turn(p, ax=yaw(24 * k * np.sin(t * .13)), head=roll(3 * k * np.sin(t * .1))); p = shift(p, hip=col(0, 0, -.012 * bump(n, 106, 109, 109, 116))); return stay(p, on=1 - bump(n, 14, 22, 96, 107)), {}
@clip('ready', True)
def _(): return two(breath(G1(), 81, 4, .8)), {}
@clip('ready2', True)
def _(): return two(breath(G2(), 91, 5, 1.1)), {}
@clip('ready3', True)
def _():   # shifts over the wide stance, the point hunts for the gap
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; p = breath(G3(), n, 6, .5); return two(turn(shift(p, hip=col(.045 * np.sin(u), 0, -.012 * np.cos(2 * u)), hR=col(-.02 * np.sin(u - .5), 0, .025 * np.sin(2 * u))), body=pitch(2 * np.sin(u - .4)), ax=pitch(5 * np.sin(2 * u - .5)) * yaw(5 * np.sin(u)))), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.010 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), 0, .25 * armR * np.cos(2 * u + .7)), hL=col(armL * np.cos(u - .15), -.12 * armL * np.cos(u), .30 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.2 * tw * np.cos(u - .25)) * roll(-.5 * rl * np.cos(u - a - .4)) * pitch(1.6 * np.cos(2 * u + .7)), head=yaw(-.9 * tw * np.cos(u - .4)) * roll(.4 * rl * np.cos(u - a - .8)) * pitch(1.4 * np.cos(2 * u + 1.7)))
@clip('walk', True)
def _():   # on the march: halberd sloped over the right shoulder
    p, v, u = go(P(hip=(.02, 0, -.035), hp=2, cp=2, head=(0, 2, 0), hR=(.27, .0, -.36), eR=(-.5, -1, -.5), ax=((-.52, -.24, .82), (-.80, 0, -.53)), hL=(.04, .10, -.54), eL=(-1, .4, 0), sh=((0, -.5, -1), (1, 0, -.1))), 33, 1.4, .62, .09, .03, .085, (6, -7), strike=-16, off=46); return {**tread(p, u, 2 * np.pi * .31, .022, .018, 6, 4, .02, .17), 'sl': .26}, dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.02, 0, -.10), hy=-10, hr=0, cy=-28, cp=10, head=(0, 3, 0), hR=(.14, -.20, -.34), ax=((.86, .46, .20), (.48, -.86, 0))), 34, 1.35, .64, .08, .03, .12, (9, -10), strike=-10, off=36); return two(tread(p, u, 2 * np.pi * .31, .024, .012, 4, 3, .02, 0)), dict(speed=v)
@clip('run', True)
def _():   # halberd across the body, blade up to the left
    p, v, u = go(P(hip=(.07, 0, -.03), hp=8, cy=-8, cp=13, head=(0, 1, 0), nk=(0, 6, 0), hR=(.20, -.05, -.44), eR=(-.8, -1, .1), ax=((.42, .50, .76), (.8, .1, -.5)), hL=(.3, -.1, -.1), eL=(-.2, 1, -.5)), 23, 4.4, .38, .23, .06, .10, (4, -5), strike=-6, off=58); return two(tread(p, u, 2 * np.pi * .18, .018, .040, 8, 5, .03, 0), .42), dict(speed=v)
@clip('run2', True)
def _():   # charge, point ahead
    p, v, u = go(G1(hip=(.08, 0, -.06), hy=-8, hp=9, cy=-26, cp=18, head=(0, 1, 0), nk=(-8, 8, 0), hR=(.14, -.20, -.34), ax=((.88, .45, .12), (.46, -.88, 0))), 23, 4.4, .38, .23, .06, .11, (5, -6), strike=-6, off=58); return two(tread(p, u, 2 * np.pi * .18, .018, .036, 6, 4, .02, 0)), dict(speed=v)
# ------------------------------------------------ blows
BM = dict(hy=-42, cy=-58, nk=(-24, 5, 0), **EL); FM = dict(hy=-8, cy=-8, nk=(-4, 5, 0), eR=(-.6, -1, 0), eL=(-.1, 1, -.6))
def heavy(p, i, a=1.): return thud(p, i, .014 * a, .035 * a)
def go_in(p, a, b, back, n, h=.08): return step(step(p, 'L', a, b, h), 'L', back, n - 3, .05)
@clip('attack')
def _():   # the long thrust: the shaft shoots through the left hand
    n = 44; s = G1(); w = P(**BM, hip=(-.14, 0, -.14), hp=2, cp=6, cr=4, head=(2, 3, 0), hR=(-.02, -.12, -.36), ax=(.96, .24, -.04), hL=(.3, -.2, -.3), **BK); e = P(**FM, hip=(.22, .0, -.20), hp=10, cp=20, head=(0, 3, 0), hR=(.44, .05, -.20), ax=(.985, .10, -.04), hL=(.3, 0, -.2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, e), (22, e), (n - 1, s), lead=.8); return two(heavy(go_in(p, 11, 16, 30, n), 18), keys(n, (0, .45), (9, .50), (17, .24), (23, .24), (35, .45))), dict(hit=17 / (n - 1))
@clip('attack2')
def _():   # overhead chop with the axe
    n = 45; s = G1(); w = P(hip=(-.06, 0, -.04), hy=-34, hp=-6, cy=-52, cp=-14, cr=6, head=(0, 4, 0), nk=(-24, -4, 0), hR=(.10, -.10, .10), eR=(-.2, -1, -.1), eL=(.2, 1, 0), ax=((-.42, -.16, .89), (.89, .1, .42)), hL=(.2, 0, .4), **BK); m = P(hip=(.10, 0, -.10), hy=-16, hp=4, cy=-22, cp=8, cr=2, head=(0, 5, 0), hR=(.28, -.02, -.02), eR=(-.2, -1, -.1), eL=(.1, 1, -.3), ax=((.80, .10, .58), (.58, 0, -.80)), hL=(.4, 0, 0), **FW); e = P(hip=(.18, 0, -.25), hy=-4, hp=14, cy=-4, cp=34, cr=-1, head=(0, 12, 0), nk=(0, 18, 0), hR=(.32, .03, -.36), eR=(-.6, -1, .1), eL=(-.1, 1, -.4), ax=((.93, .07, -.35), (-.35, 0, -.93)), hL=(.4, 0, -.3), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (15, m), (18, e), (24, e), (n - 1, s), lead=.8); return two(heavy(go_in(p, 11, 16, 31, n), 19, 1.5), keys(n, (0, .45), (9, .50), (12, .50), (18, .30), (25, .30), (36, .45))), dict(hit=18 / (n - 1))
@clip('attack3')
def _():   # wide sweep with the axe, from his right to his left
    n = 45; s = G1(); w = P(hip=(-.06, -.02, -.12), hy=-54, hp=3, cy=-84, cp=6, cr=4, head=(-10, 4, 0), nk=(-44, 4, 0), hR=(-.06, -.14, -.22), eR=(-.8, -.8, .2), eL=(.4, .8, -.5), ax=((.06, -.98, .18), (.98, .06, 0)), hL=(.2, -.3, -.2), **BK); m = P(hip=(.10, 0, -.17), hy=-14, hp=6, cy=-18, cp=13, head=(0, 4, 0), hR=(.28, -.02, -.26), eR=(-.5, -1, 0), eL=(-.1, 1, -.5), ax=((.99, -.04, -.05), (.04, .99, -.1)), hL=(.4, 0, -.2), **FW); e = P(hip=(.12, .03, -.18), hy=20, hp=5, cy=36, cp=13, cr=-5, head=(12, 4, 0), nk=(24, 5, 0), hR=(.30, .20, -.26), eR=(.1, -1, -.2), eL=(-.7, .8, -.3), ax=((.24, .96, -.10), (-.96, .24, 0)), hL=(.1, .3, -.2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (26, e), (n - 1, s), lead=.8); return two(go_in(p, 11, 16, 32, n), keys(n, (0, .45), (10, .40), (17, .36), (26, .34), (38, .45))), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # hooks from his left and tears back to his right
    n = 45; s = G2(); w = P(hip=(-.04, .02, -.13), hy=2, hp=4, cy=18, cp=8, cr=-4, head=(6, 4, 0), nk=(12, 4, 0), hR=(.28, .18, -.18), eR=(0, -1, -.3), eL=(-.8, .8, -.2), ax=((.22, .92, .32), (.95, -.30, 0)), hL=(.1, .3, -.1), **BK); m = P(hip=(.12, 0, -.17), hy=-14, hp=6, cy=-12, cp=13, head=(0, 4, 0), hR=(.36, .02, -.22), eR=(-.4, -1, 0), eL=(-.1, 1, -.5), ax=((.98, .12, -.08), (.12, -.99, 0)), hL=(.4, 0, -.2), **FW); e = P(hip=(.02, -.03, -.19), hy=-46, hp=3, cy=-74, cp=5, cr=5, head=(-8, 4, 0), nk=(-38, 4, 0), hR=(-.02, -.18, -.28), eR=(-.9, -.7, .2), eL=(.4, .9, -.5), ax=((.56, -.82, -.10), (-.82, -.56, 0)), hL=(.3, -.2, -.2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (26, e), (n - 1, s), lead=.8); return two(go_in(p, 11, 16, 32, n), keys(n, (0, .45), (10, .38), (17, .34), (26, .40), (38, .45))), dict(hit=17 / (n - 1))
@clip('attack5')
def _():   # drops low and thrusts up at a rider
    n = 45; s = G1(); w = P(**BM, hip=(-.08, 0, -.30), hp=8, cp=20, cr=4, head=(0, -4, 0), hR=(.04, -.10, -.34), ax=(.90, .24, .28), hL=(.3, -.2, -.3), **BK); e = P(**{**FM, 'nk': (-4, -6, 0)}, hip=(.20, .0, -.08), hp=0, cp=-3, head=(0, -13, 0), hR=(.40, .04, .04), ax=(.78, .08, .62), hL=(.3, 0, .2), **FW)
    p = seq(n, (0, s), (10, w), (13, w), (18, e), (23, e), (n - 1, s), lead=.8); return two(heavy(go_in(p, 12, 17, 31, n), 19), keys(n, (0, .45), (10, .46), (18, .26), (24, .26), (36, .45))), dict(hit=18 / (n - 1))
@clip('attack6')
def _():   # knocks with the foot of the shaft, then the axe comes down slanting
    n = 48; s = G2(); a = P(hip=(.06, 0, -.12), hy=0, hp=5, cy=8, cp=8, cr=-2, head=(0, 4, 0), hR=(.44, .02, -.16), eR=(-.1, -1, -.2), eL=(-.9, .9, .2), ax=((-.62, .30, .72), (.72, .2, .62)), hL=(0, .1, .1), **LU); w = P(hip=(.02, 0, -.06), hy=-28, hp=-3, cy=-44, cp=-8, cr=6, head=(0, 4, 0), nk=(-20, 0, 0), hR=(.10, -.16, .06), eR=(-.3, -1, -.1), eL=(.2, 1, -.1), ax=((-.30, -.50, .81), (.90, .1, .42)), hL=(.2, 0, .3), **LU); e = P(hip=(.18, .02, -.22), hy=4, hp=11, cy=12, cp=26, cr=-4, head=(2, 10, 0), nk=(6, 14, 0), hR=(.34, .10, -.34), eR=(-.3, -1, .1), eL=(-.4, 1, -.3), ax=((.85, .42, -.32), (-.50, .55, -.67)), hL=(.3, .1, -.3), **FW)
    p = seq(n, (0, s), (7, a), (9, a), (15, w), (16, w), (21, e), (26, e), (n - 1, s), lead=.7); return two(heavy(go_in(p, 15, 20, 34, n), 22, 1.3), keys(n, (0, .45), (8, .34), (15, .48), (21, .30), (27, .30), (39, .45))), dict(hit=21 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return two(jolt(G1(), 13, (-.035, .008, -.02), -8, -7, 3, -10, jaw=5)), {}
@clip('hit2')
def _(): return two(jolt(G1(), 13, (-.015, -.035, -.02), 8, 6, -6, 11, jaw=5)), {}
@clip('hithard')
def _():
    n = 28; F = dict(fL=(.16, .14, 0, 6, 0), fR=(-.56, -.22, 0, -52, 10)); b = G1(hip=(-.20, .0, -.14), hy=-40, hp=-4, cy=-58, cp=-6, cr=8, head=(-14, -10, 8), nk=(-32, -8, 6), jaw=9, hR=(.14, -.06, -.26), ax=(.72, .20, .66), **F); g = G1(hip=(-.16, .0, -.24), cp=22, head=(2, 10, -2), hR=(.18, -.06, -.36), ax=(.90, .22, .10), **F)
    return two(step(step(step(seq(n, (0, G1()), (5, b), (8, b), (16, g), (19, g), (n - 1, G1()), lead=.4), 'R', 0, 5, .07), 'R', 19, 25, .05), 'L', 1, 7, .05)), {}
@clip('block1')
def _(): return two(guard(G1(), P(hip=(-.05, 0, -.17), hy=-14, hp=2, cy=-12, cp=2, head=(0, 7, 0), nk=(-4, 5, 0), hR=(.32, -.10, .04), eR=(-.1, -1, -.3), ax=((.14, .95, .28), (.95, -.14, .2)), hL=(.3, .1, .1), eL=(-.1, 1, -.4), **LU), 15, 10, -.04, -3, -4), .50, 1., .12), {}      # shaft across, over the brow
@clip('block2')
def _(): return two(guard(G1(), P(hip=(-.05, .02, -.13), hy=-24, hp=2, cy=-30, cp=6, cr=2, head=(0, 5, 0), nk=(-10, 4, 0), hR=(.30, .0, -.42), eR=(-.4, -1, .1), ax=((.40, .26, .88), (.88, 0, -.40)), hL=(.3, 0, 0), eL=(-.1, 1, -.4), **LU), 15, 10, -.04, 5, -2), .45, 1., -.10), {}      # upright shaft catches a side blow
# ------------------------------------------------ dying
FL = dict(eR=(0, -1, .3), ax=((.80, -.60, 0), (.6, .8, 0)))
@clip('death', land=38 / FPS)
def _():   # sinks along the shaft onto his knees, then forward onto his face
    n = 70; a = P(hip=(.0, .0, -.20), hy=-6, hp=2, cy=-8, cp=18, head=(0, 22, 4), nk=(0, 14, 0), jaw=8, hR=(.30, -.10, -.14), ax=(.10, -.02, .99), hL=(.14, -.06, -.38), eL=(-.6, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(.16, .16, 0, 14, 0), fR=(-.16, -.18, 0, -18, 30)); b = P(hip=(.02, .0, -.54), hy=-4, cy=-4, cp=24, cr=4, head=(-6, 34, 8), nk=(0, 24, 4), hR=(.34, -.10, .02), ax=(.20, -.06, .97), hL=(.20, -.04, -.40), eL=(-.5, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(-.34, .14, .05, 8, 78), fR=(-.38, -.16, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(.20, -.30, .36), **FL, hL=(-.10, .30, -.20), eL=(0, 1, .2), sh=((0, .2, -1), (1, 0, 0)), fL=(-.56, .16, .06, 14, 80), fR=(-.60, -.17, .06, -16, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (9, a), (13, a), (22, b), (27, b), (38, {**g, 'hdR': f['hdR']}), (44, g), (n - 1, g), lead=.4); return two(p, .45, 1 - ramp(n, 1, 7)), {}
@clip('death2', land=23 / FPS)
def _():   # thrown on his back, the halberd falls beside him
    n = 62; a = P(hip=(-.16, 0, -.04), hy=-14, hp=-14, cy=-20, cp=-28, cr=5, head=(-4, -28, 6), nk=(-8, -26, 2), jaw=14, hR=(.16, -.24, .0), eR=(-.2, -1, -.2), ax=(.34, -.30, .89), hL=(.34, .26, .16), eL=(-.2, 1, -.4), sh=((.6, .2, .6), (-.6, 0, .7)), fL=(.26, .16, .12, 10, 0), fR=(-.26, -.20, 0, -30, 20)); f = pose(hip=(-.62, .04, -.90), hy=4, hp=-84, cy=6, cp=-86, cr=-4, head=(26, -80, -20), nk=(12, -84, -10), jaw=8, cf=1, hR=(.10, -.40, .06), **FL, hL=(.24, .34, .10), eL=(0, 1, .3), sh=((0, 0, 1), (.8, .5, 0)), fL=(.40, .16, .16, 24, -66), fR=(.33, -.20, .16, -30, -62)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (9, a), (23, {**g, 'hdR': f['hdR']}), (29, g), (n - 1, g), lead=.3); return two(shift(p, hip=col(0, 0, .03 * bump(n, 23, 26, 26, 31))), .45, 1 - ramp(n, 1, 6)), {}
@clip('death3', land=27 / FPS)
def _():   # turns away from the blow and drops on his left side
    n = 66; a = P(hip=(.0, .03, -.12), hy=-4, hp=4, cy=20, cp=14, cr=-12, head=(40, 8, -14), nk=(30, 8, -10), jaw=12, hR=(.30, .06, -.24), eR=(-.1, -1, -.3), ax=(.70, .60, .40), hL=(-.04, .22, -.42), eL=(-1, .5, 0), sh=((-.4, .7, -.4), (.8, 0, -.4)), fL=(.20, .18, 0, 24, 0), fR=(-.16, -.18, .03, -10, 40)); f = pose(hip=(.04, .30, -.88), hy=40, hp=6, hr=-82, cy=36, cp=4, cr=-84, head=(52, 0, -90), nk=(44, 2, -86), jaw=8, cf=1, hR=(.40, .0, .10), eR=(-.2, -.3, .9), ax=((.90, .40, 0), (-.4, .9, 0)), hL=(.40, .10, .06), eL=(-.2, .2, -1), sh=((0, .1, 1), (.9, .3, 0)), fL=(.56, -.25, .05, 30, 50), fR=(.50, -.33, .20, 30, 60)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (8, a), (12, a), (27, {**g, 'hdR': f['hdR']}), (33, g), (n - 1, g), lead=.5); return two(p, .45, 1 - ramp(n, 1, 7)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # thrusts the halberd to the sky with both hands and shouts
    n = 111; r = N1(head=(0, 0, 0), nk=(0, 0, 0), hR=(.26, -.08, -.30)); d = P(hip=(.0, 0, -.10), hp=4, cy=-6, cp=12, head=(0, 8, 0), nk=(0, 8, 0), hR=(.24, -.02, -.34), eR=(-.4, -1, -.2), ax=(.10, .0, .99), hL=(.24, 0, 0), eL=(-.2, 1, -.4), fL=(.14, .20, 0, 14, 0), fR=(-.06, -.20, 0, -20, 0)); u = P(hip=(.0, 0, .0), hp=-4, cy=-6, cp=-13, head=(0, -14, 0), nk=(0, -13, 0), jaw=16, hR=(.18, .02, .20), eR=(-.2, -1, -.3), ax=(.06, .10, .99), hL=(.2, 0, .5), eL=(.0, 1, -.1), fL=(.14, .20, 0, 14, 0), fR=(-.06, -.20, 0, -20, 0))
    p = seq(n, (0, r), (8, r), (18, d), (25, u), (42, u), (50, d), (57, u), (84, u), (102, r), (110, r), lead=.7); k = bump(n, 26, 32, 38, 42) + bump(n, 58, 64, 76, 84); t = np.arange(n); return two(turn(shift(p, hip=col(0, 0, .006 * k * np.sin(t * .9)), hR=col(0, 0, .02 * k * np.sin(t * .5))), body=pitch(1.2 * k * np.sin(t * .9)), head=yaw(9 * k * np.sin(t * .13))), keys(n, (0, .17), (8, .17), (20, .30), (86, .30), (102, .17)), 1., keys(n, (0, SL), (8, SL), (20, -.1), (86, -.1), (102, SL))), {}
@clip('victory2', True)
def _():   # pounds the foot of the shaft on the ground, chin up
    n = 97; r = N1(head=(0, -3, 0), nk=(0, -2, 0), hy=0, cy=0); p = breath(r, n, 9, .6); L = np.zeros(n)
    for a in (16, 34, 52): L += .20 * bump(n, a - 9, a - 3, a - 2, a)
    t = np.arange(n); s = sum(bump(n, a - 1, a + 1, a + 1, a + 7) for a in (16, 34, 52)); at = np.stack([np.full(n, .24), np.full(n, -.54), .012 + L], 1); p = {**p, 'sl': SL}; p = turn(shift(p, hip=col(0, 0, -.018 * s), mis=col(10 * bump(n, 14, 20, 60, 72), 0, 0)), body=pitch(3 * s - 3 * bump(n, 8, 18, 60, 80)), head=pitch(-7 * bump(n, 8, 18, 64, 84))); return plant(p, at, np.ones(n), True), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = breath(N1(hip=(-.02, 0, -.01), hy=0, hr=0, cy=0, cp=-11, head=(0, -20, 0), nk=(0, -15, 0), jaw=6, hL=(.14, .14, -.42), eL=(-.5, 1, -.1), sh=((.3, -.6, -.6), (.8, 0, .2))), n, 41, .7); return stay(turn(shift(p, hip=col(-.03 * k, 0, -.02 * k), hL=col(.10 * k, 0, .20 * k), mis=col(6 * k, 0, 0)), body=pitch(-3 * k))), {}
@clip('panic', True)
def _():   # runs, looks back over his shoulder once
    m = 21; q, v, u = go(P(hip=(.09, 0, -.04), hp=11, cy=-4, cp=18, head=(0, -2, 0), nk=(0, 8, 0), jaw=9, hR=(.08, -.20, -.40), eR=(-1, -.6, 0), ax=(.93, -.10, .34), hL=(.16, .14, -.24), eL=(-1, .5, .1), sh=((.3, -.9, 0), (.8, .2, .4))), m, 5.6, .33, .27, .06, .10, (4, -5), strike=-4, off=62); q = tread(q, u, 2 * np.pi * .17, .02, .045, 12, 6, .10, .26); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 20, 38, 48); return turn(p, body=yaw(20 * k), head=yaw(46 * k)), dict(speed=v)
@clip('brace', True)
def _():   # kneels behind the planted halberd, both hands on it, head down
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.04, 0, -.44), hp=10, cp=26, head=(0, 26, 0), nk=(0, 26, 0), jaw=2, hR=(.32, .0, -.10), eR=(-.1, -1, -.3), ax=(.36, .02, .93), hL=(.3, 0, .1), eL=(-.1, 1, -.3), fL=(.30, .16, 0, 8, 0), fR=(-.42, -.16, .02, -8, 62)), n); return two(turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3))), body=pitch(t(1.2, 7)), head=roll(t(2, 8))), .26, 1., -.1), {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.42, .02), eR=(-.5, -1, -.2), ax=(.5, -.6, .6), hL=(.12, .42, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.8, -.4, 0)), jaw=10, fL=(.10, .18, .30, 8, 30), fR=(-.10, -.20, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
