"""All movements of Bram Holdfast, the anchor man of the Tideshell.  FIG=bram python bram.py [name ...] -> out/bram.json + .bin
Made from Thessar's hammer movements. Tall, heavy, unhurried: the anchor pulls him along and he catches it. At ease it stands on its crown before him, the wooden stock at his chest.
Right hand in the middle of the shaft, left hand below it. A fluke leads every blow. World directions, he looks along +X."""
import sys
import umotion
from base import *
from robes import robes, ein
HEADUP, BUTT = .70, .66
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: d = k[a]; d = (d, (0, 0, -1) if abs(d[2]) < .8 else (1, 0, 0)) if np.ndim(d[0]) == 0 else d; k[a] = (w(d[0]), w(d[1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def two(p, s=-.36, on=1., sl=0.): return {**p, 's2': s, 'on2': on, 'sl': sl}
def keys(n, *kv): t = [a for a, _ in kv]; return PchipInterpolator(t, [b for _, b in kv])(np.clip(np.arange(n), t[0], t[-1]))
FACE = nrm(V(*FIG['axe'])); BL = nrm(V(*FIG['blade']))
def shaft(R, T, p, loop, weight):
    n = len(R); i = I('itemR'); hd = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True); ch = Ro.from_quat(p['chR']); F = hd * Ro.from_rotvec((hd.inv() * ch).as_rotvec() * p['mis'][:, 2:3])
    e = F.apply(Ro.from_quat(p['ax']).as_matrix()[:, :, 1]); d = R[:, i] @ BL; R[:, i] = frame(d, e) @ frame(BL, FACE).T; T[:, i] = T[:, i] + d * np.broadcast_to(np.asarray(p.get('sl', 0.), float), n)[:, None]
umotion.EXTRA += [shaft, robes]
def bare(f):
    def g(*a, **k):
        h = umotion.EXTRA[:]; umotion.EXTRA[:] = [shaft]
        try: return f(*a, **k)
        finally: umotion.EXTRA[:] = h
    return g
settle = bare(umotion.settle)
ST = dict(fL=(.08, .19, 0, 20, 0), fR=(-.02, -.20, 0, -26, 0)); WD = dict(fL=(.30, .20, 0, 8, 0), fR=(-.26, -.24, 0, -46, 0)); BK = dict(fL=(.22, .20, 0, 10, 0), fR=(-.26, -.24, 0, -46, 0)); FW = dict(fL=(.52, .20, 0, 6, 0), fR=(-.26, -.24, 0, -42, 44))
EL = dict(eR=(-.4, -1, -.4), eL=(-.3, 1, -.4))
# standing: hammer head on the ground before him, both hands on the shaft
N1 = B(hip=(.0, .012, -.010), hy=0, hr=1, cy=0, cp=2, cr=-1, head=(0, 4, 0), nk=(0, 4, 0), hR=(.40, .24, -.36), eR=(-.2, -1, -.3), ax=((.05, .02, -1), (0, 1, 0)), hL=(.40, -.2, -.46), eL=(-.2, 1, -.3), **ST)
SLN, S2N = .45, .13
G1 = B(hip=(-.02, 0, -.10), hy=-22, hp=3, cy=-26, cp=7, cr=1, head=(0, 3, 0), nk=(-10, 4, 0), hR=(.28, -.02, -.32), ax=((.42, -.30, .86), (.86, 0, -.42)), hL=(.3, -.2, -.4), **EL, **WD)
G2 = lambda **q: G1(**{**dict(hip=(.0, 0, -.13), cp=11, hR=(.26, -.04, -.36), ax=((.62, -.42, .66), (.66, 0, -.62))), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.03, 0, -.09), cy=-34, hR=(.20, -.06, -.28), ax=((.12, -.44, .89), (.9, 0, -.2))), **q})
def breath(p0, n, seed, s=1.):
    """deep slow breath, the weight sinks from one leg to the other like a tree in the wind"""
    L = lambda a, i: noise(n, a * s, seed * 41 + i, (1, 2)); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 68))); p = hold(p0, n)
    p = shift(p, hip=col(L(.005, 1), .010 * s * np.sin(u) + L(.003, 2), .005 * b), hR=col(L(.003, 3), 0, .006 * b)); return turn(p, hipR=roll(.9 * s * np.sin(u)), body=pitch(-1.8 * b) * roll(-1.2 * s * np.sin(u - .4)) * yaw(L(1.2, 5)), head=yaw(L(3, 6)) * pitch(L(1., 7) + 1. * b) * roll(1. * s * np.sin(u - .9)))
@bare
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the hammer head really stands at tip (world) where on is 1"""
    foot = H('itemR') + BL * HEADUP
    for _ in range(its): M = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    return p
AT = (.50, -.01)
def stay(p, at=AT, on=None, loop=True, s2=S2N, on2=1., sl=SLN): n = len(p['hip']); return plant(two(p, s2, on2, sl), np.tile(V(at[0], at[1], .02), (n, 1)), np.ones(n) if on is None else on, loop)
# at ease: the anchor lies over his right shoulder, so its hook shows from behind; the left hand hangs free
S1 = B(hip=(.0, .012, -.010), hy=0, hr=1, cy=0, cp=1, cr=-1, head=(0, 4, 0), nk=(0, 4, 0), hR=(.315, -.08, -.275), eR=(-.4, -1, -.6), ax=((-0.359, -0.280, 0.887), (-0.448, 0.901, 0.107)), hL=(.05, .17, -.57), eL=(-1, .5, 0), sh=((0, -.4, -1), (1, 0, -.1)), **ST)
rest = lambda p: {**p, 'sl': .02}
@clip('idle', True)
def _(): return rest(breath(S1(), 137, 1)), {}
@clip('idle2', True)
def _():   # looks slowly over his people, first left, then right
    n = 161; y = curve(n, (0, 0), (24, 0), (56, 32), (84, 32), (122, -30), (142, -30), (158, 0), (160, 0)); return rest(turn(breath(S1(hip=(0, -.012, -.012), hr=-1, cr=1), n, 2, .8), body=yaw(.25 * y), head=yaw(.85 * y))), {}
@clip('idle3', True)
def _():   # heaves the anchor higher on his shoulder, settles under it, rolls the neck
    n = 151; k = bump(n, 30, 44, 50, 72); s = bump(n, 48, 62, 74, 104); y = bump(n, 96, 108, 118, 136); t = np.arange(n); p = shift(breath(S1(), n, 3, .8), hip=col(0, 0, .012 * k - .035 * s), hR=col(.01 * k, 0, .055 * k - .02 * s)); return rest(turn(p, body=roll(3 * k) * pitch(4 * s), head=roll(-7 * y * np.sin(t * .3)))), {}
def _alt():
    n = 151; r = N1(); b = N1(hip=(.03, 0, -.05), hp=4, cp=17, head=(0, 22, 4), nk=(0, 18, 2)); c = N1(hip=(-.01, 0, -.004), cp=-7, head=(-10, -6, -6), nk=(-4, -6, -3)); p = seq(n, (0, r), (14, r), (46, b), (70, b), (96, c), (114, c), (138, r), (150, r), lead=.7); d = breath(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); k = bump(n, 90, 98, 108, 122); t = np.arange(n); return stay(turn(p, body=roll(5 * k * np.sin(t * .35)), head=roll(-6 * k * np.sin(t * .35 - .5)))), {}
@clip('ready', True)
def _(): return two(breath(G1(), 101, 4, .8)), {}
@clip('ready2', True)
def _(): return two(breath(G2(), 111, 5, 1.)), {}
@clip('ready3', True)
def _(): n = 121; u = np.arange(n) / (n - 1) * 2 * np.pi; return two(turn(shift(breath(G3(), n, 6, .5), hip=col(.035 * np.sin(u), 0, -.012 * np.cos(2 * u))), ax=pitch(6 * np.sin(u - .7)) * roll(4 * np.sin(2 * u)))), {}
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.010 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), 0, .25 * armR * np.cos(2 * u + .7)), hL=col(armL * np.cos(u - .15), -.12 * armL * np.cos(u), .30 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.2 * tw * np.cos(u - .25)) * roll(-.5 * rl * np.cos(u - a - .4)) * pitch(1.6 * np.cos(2 * u + .7)), head=yaw(-.9 * tw * np.cos(u - .4)) * roll(.4 * rl * np.cos(u - a - .8)) * pitch(1.4 * np.cos(2 * u + 1.7)))
@clip('walk', True)
def _():   # hammer over the right shoulder
    v = 1.35; p, v, u = go(P(hip=(.02, 0, -.035), hp=2, cp=3, head=(0, 3, 0), hR=(.30, -.02, -.30), eR=(-.4, -1, -.6), ax=((-.55, -.14, .82), (-.82, 0, -.55)), hL=(.04, .14, -.55), eL=(-1, .5, 0), sh=((0, -.4, -1), (1, 0, -.1))), 37, v, .63, .09, .03, .115, (8, -10), strike=-15, off=44); return {**tread(p, u, 2 * np.pi * .315, .028, .020, 6, 5, .02, .16), 'sl': .02, 'v': v}, dict(speed=v)
@clip('walk2', True)
def _(): v = 1.3; p, v, u = go(G1(hip=(.02, 0, -.10), hy=-8, hr=0, cy=-16, cp=9), 37, v, .65, .08, .03, .14, (10, -14), strike=-10, off=36); return {**two(tread(p, u, 2 * np.pi * .325, .026, .013, 4, 3, .02, 0)), 'v': v}, dict(speed=v)
@clip('run', True)
def _():   # both hands, the head of the hammer beside his right shoulder
    v = 4.8; p, v, u = go(P(hip=(.07, 0, -.06), hp=8, cy=-8, cp=14, head=(0, 1, 0), nk=(0, 6, 0), hR=(.28, .0, -.28), eR=(-.5, -1, -.3), ax=((-.12, -.44, .89), (.9, 0, .1)), hL=(.3, -.1, -.3), eL=(-.5, 1, -.2)), 24, v, .33, .23, .05, .12, (6, -8), strike=-6, off=58); return {**two(tread(p, u, 2 * np.pi * .165, .022, .042, 8, 5, .03, 0)), 'v': v}, dict(speed=v)
@clip('run2', True)
def _():   # hammer trailing low behind him
    v = 4.8; p, v, u = go(P(hip=(.08, 0, -.08), hy=-10, hp=10, cy=-28, cp=20, head=(0, 1, 0), nk=(-10, 9, 0), hR=(-.02, -.10, -.42), eR=(-1, -.8, .1), ax=((-.80, -.42, -.12), (0, 0, 1)), hL=(.2, -.2, -.4), eL=(-.1, 1, -.4)), 24, v, .33, .23, .05, .12, (6, -8), strike=-6, off=58); return {**two(tread(p, u, 2 * np.pi * .165, .022, .038, 6, 5, .03, 0)), 'v': v}, dict(speed=v)
# ------------------------------------------------ blows
def heavy(p, i, a=1.): return thud(p, i, .018 * a, .045 * a)
def go_in(p, a, b, back, n, h=.08): return step(step(p, 'L', a, b, h), 'L', back, n - 3, .05)
S2 = lambda n, h: keys(n, (0, -.36), (8, -.30), (h, -.36), (n - 1, -.36))
@clip('attack')
def _():   # straight down from over the head
    n = 46; s = G1(); w = P(hip=(-.06, 0, -.03), hy=-24, hp=-6, cy=-34, cp=-14, cr=4, head=(0, 2, 0), nk=(-14, -4, 0), hR=(.10, .02, .22), eR=(-.1, -1, .0), eL=(.2, 1, .1), ax=((-.70, -.16, .70), (.70, .1, .70)), hL=(.2, -.1, .3), **BK); m = P(hip=(.10, 0, -.10), hy=-10, hp=5, cy=-12, cp=8, cr=1, head=(0, 6, 0), hR=(.40, .10, .06), eR=(-.2, -1, -.1), eL=(-.1, 1, -.2), ax=((.62, .0, .78), (.78, 0, -.62)), hL=(.4, -.1, 0), **FW); e = P(hip=(.18, 0, -.30), hy=0, hp=16, cy=2, cp=38, head=(0, 16, 0), nk=(0, 24, 0), hR=(.40, .12, -.40), eR=(-.4, -1, -.1), eL=(-.4, 1, -.1), ax=((.86, .02, -.50), (-.50, 0, -.86)), hL=(.3, -.1, -.4), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (15, m), (18, e), (26, e), (n - 1, s), lead=.8); return two(heavy(go_in(p, 11, 16, 32, n), 19, 1.7), S2(n, 18), 1., keys(n, (0, 0), (10, -.12), (18, .08), (28, .08), (38, 0))), dict(hit=18 / (n - 1))
@clip('attack2')
def _():   # round swing from the right, thrown by the hips
    n = 46; s = G1(); w = P(hip=(-.06, -.02, -.12), hy=-46, hp=3, cy=-76, cp=5, cr=5, head=(-8, 3, 0), nk=(-38, 4, 0), hR=(-.10, -.16, -.10), eR=(-.9, -.6, .2), eL=(.4, .9, -.4), ax=((-.42, -.82, .38), (.85, -.45, 0)), hL=(.2, -.3, -.2), **BK); m = P(hip=(.10, 0, -.17), hy=-10, hp=6, cy=-10, cp=13, head=(0, 5, 0), hR=(.40, .06, -.24), eR=(-.3, -1, -.1), eL=(-.3, 1, -.3), ax=((.99, -.08, .0), (.08, .99, 0)), hL=(.3, -.1, -.3), **FW); e = P(hip=(.10, .04, -.17), hy=26, hp=5, cy=50, cp=11, cr=-6, head=(14, 4, 0), nk=(30, 5, 0), hR=(.24, .30, -.14), eR=(.2, -1, -.2), eL=(-.9, .7, -.1), ax=((-.12, .96, .26), (-.96, -.12, 0)), hL=(0, .2, -.3), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (23, e), (27, e), (n - 1, s), lead=.8); return two(go_in(p, 11, 16, 32, n), S2(n, 17), 1., keys(n, (0, 0), (10, -.08), (17, .10), (27, .06), (38, 0))), dict(hit=17 / (n - 1))
@clip('attack3')
def _():   # back again from his left
    n = 46; s = G1(); w = P(hip=(-.04, .02, -.13), hy=14, hp=4, cy=36, cp=8, cr=-5, head=(8, 4, 0), nk=(20, 4, 0), hR=(.24, .30, -.06), eR=(.2, -1, -.2), eL=(-.9, .7, -.1), ax=((-.20, .90, .38), (.96, .2, 0)), hL=(0, .2, -.2), **BK); m = P(hip=(.10, 0, -.17), hy=-6, hp=6, cy=2, cp=13, head=(0, 5, 0), hR=(.42, .06, -.22), eR=(-.2, -1, -.2), eL=(-.4, 1, -.2), ax=((.99, .08, .02), (.08, -.99, 0)), hL=(.3, 0, -.3), **FW); e = P(hip=(.04, -.03, -.17), hy=-42, hp=4, cy=-70, cp=7, cr=6, head=(-8, 4, 0), nk=(-34, 4, 0), hR=(-.02, -.20, -.16), eR=(-.8, -.8, .1), eL=(.4, .9, -.4), ax=((.06, -.96, .26), (-.96, -.06, 0)), hL=(.3, -.2, -.2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (23, e), (27, e), (n - 1, s), lead=.8); return two(go_in(p, 11, 16, 32, n), S2(n, 17), 1., keys(n, (0, 0), (10, -.08), (17, .10), (27, .06), (38, 0))), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # drags it low and throws it up from below
    n = 46; s = G2(); w = P(hip=(-.08, -.02, -.26), hy=-40, hp=8, cy=-62, cp=18, cr=8, head=(-6, 4, 0), nk=(-32, 10, 0), hR=(-.04, -.12, -.44), eR=(-.9, -.8, .1), eL=(.3, .9, -.5), ax=((-.52, -.80, -.30), (.6, -.2, -.7)), hL=(.2, -.3, -.4), **BK); m = P(hip=(.12, 0, -.15), hy=-10, hp=4, cy=-12, cp=6, head=(0, 2, 0), hR=(.42, .04, -.18), eR=(-.3, -1, -.1), eL=(-.3, 1, -.3), ax=((.97, -.10, .10), (-.12, .70, .70)), hL=(.3, -.1, -.3), **FW); e = P(hip=(.12, .02, -.02), hy=14, hp=-3, cy=28, cp=-10, cr=-4, head=(6, -4, 0), nk=(16, -6, 0), hR=(.28, .16, .22), eR=(.0, -1, -.2), eL=(-.5, 1, -.1), ax=((.12, .42, .90), (-.96, .1, .1)), hL=(.1, .1, .2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (27, e), (n - 1, s), lead=.8); return two(go_in(p, 11, 16, 32, n), S2(n, 17), 1., keys(n, (0, 0), (10, -.04), (17, .08), (27, .0), (38, 0))), dict(hit=17 / (n - 1))
@clip('attack5')
def _():   # short ram with the head of the hammer
    n = 44; s = G2(); w = P(hip=(-.12, 0, -.13), hy=-34, hp=2, cy=-50, cp=5, cr=3, head=(0, 3, 0), nk=(-22, 4, 0), hR=(.04, -.06, -.28), eR=(-1, -.8, -.1), eL=(.1, 1, -.5), ax=((.95, .10, .22), (0, 1, 0)), hL=(.2, -.2, -.3), **BK); e = P(hip=(.22, .0, -.18), hy=0, hp=9, cy=6, cp=17, head=(0, 4, 0), hR=(.54, .10, -.12), eR=(-.3, -1, -.2), eL=(-.5, 1, -.2), ax=((.99, .02, .08), (0, 1, 0)), hL=(.3, -.1, -.2), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, e), (22, e), (n - 1, s), lead=.8); return two(heavy(go_in(p, 11, 16, 30, n), 18), -.36, 1., keys(n, (0, 0), (9, -.30), (17, -.22), (24, -.22), (36, 0))), dict(hit=17 / (n - 1))
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, throws the anchor over his head and hauls it in on the rope. The game shows the flying one from 'release' to 'back'
    n = 84; s = G1(); w = P(hip=(-.10, 0, -.06), hy=-26, hp=-8, cy=-38, cp=-18, cr=5, head=(0, 0, 0), nk=(-16, -6, 0), hR=(.02, .04, .26), eR=(-.2, -1, .1), eL=(.2, 1, .1), ax=((-.72, -.16, .68), (.70, .1, .70)), hL=(.2, -.1, .3), **BK); m = P(hip=(.18, 0, -.13), hy=4, hp=10, cy=10, cp=20, cr=-2, head=(0, 2, 0), nk=(4, 10, 0), hR=(.50, .10, .12), eR=(-.2, -1, -.1), eL=(-.3, 1, -.2), ax=((.90, .0, .42), (.42, 0, -.90)), hL=(.40, .0, -.02), jaw=10, **FW); h = P(hip=(.20, 0, -.19), hy=10, hp=13, cy=20, cp=28, cr=-3, head=(0, 6, 0), nk=(8, 14, 0), hR=(.54, .06, -.10), eR=(-.2, -1, -.2), eL=(-.4, 1, -.3), ax=((1, 0, .1), (0, 0, -1)), hL=(.42, .10, -.16), **FW)
    HB = dict(fL=(.44, .22, 0, 6, 0), fR=(-.30, -.26, 0, -48, 0)); r1 = P(hip=(-.12, 0, -.24), hy=-12, hp=-6, cy=-28, cp=-12, cr=3, head=(0, 2, 0), nk=(-12, -4, 0), hR=(.10, -.06, -.26), eR=(-.9, -1, -.1), eL=(-.2, 1, -.3), ax=((1, 0, .1), (0, 0, -1)), hL=(.62, -.06, -.12), sh=((0, -.6, -.6), (1, 0, .1)), **HB); r2 = P(hip=(-.13, 0, -.23), hy=8, hp=-6, cy=22, cp=-11, cr=-3, head=(0, 2, 0), nk=(10, -4, 0), hR=(.62, .06, -.12), eR=(-.2, -1, -.3), eL=(-.9, 1, -.1), ax=((1, 0, .1), (0, 0, -1)), hL=(.10, .06, -.26), sh=((0, -.6, -.6), (1, 0, .1)), **HB); c = P(hip=(-.05, 0, -.14), hy=-10, hp=2, cy=-10, cp=8, head=(0, 4, 0), hR=(.44, -.02, -.24), eR=(-.4, -1, -.3), eL=(-.4, 1, -.3), ax=((.92, -.10, .30), (.3, 0, -.92)), hL=(.3, -.1, -.3), **HB)
    p = seq(n, (0, s), (4, w), (5, w), (8, m), (10, h), (18, h), (26, r1), (33, r2), (40, r1), (47, r2), (57, c), (61, c), (n - 1, s), lead=.5); p = step(step(p, 'L', 3, 8, .09), 'L', 70, 80, .05); return two(p, -.36, 1 - bump(n, 6, 9, 56, 64)), dict(hit=13 / (n - 1), release=9 / (n - 1), rope=20 / (n - 1), back=57 / (n - 1))
@clip('castw')
def _():   # W, holds the rope: rams the anchor into the ground crown first, crouches behind it and leans back against the pull
    n = 74; s = G1(); u = P(hip=(.0, 0, -.02), hp=-2, cp=-6, head=(0, 2, 0), hR=(.34, .16, .06), eR=(-.2, -1, .1), eL=(-.2, 1, -.1), ax=((.10, .02, -.99), (0, 1, 0)), hL=(.3, -.1, -.1), fL=(.16, .24, .06, 14, 0), fR=(-.16, -.26, 0, -36, 0)); W_ = dict(fL=(.26, .30, 0, 20, 0), fR=(-.30, -.30, 0, -44, 0)); d = N1(hip=(-.04, 0, -.30), hp=10, cp=20, head=(0, 8, 0), nk=(0, 14, 0), jaw=8, **W_); o = N1(hip=(-.20, 0, -.36), hp=-4, cp=-7, head=(0, 0, 0), nk=(0, -4, 0), hR=(.52, .24, -.18), hL=(.5, -.2, -.3), jaw=6, **W_)
    p = seq(n, (0, s), (5, u), (6, u), (9, d), (13, d), (22, o), (56, o), (n - 1, s), lead=.4); k = bump(n, 15, 24, 48, 56); t = np.arange(n); p = shift(p, hip=col((tremble(n, .006, 3) - .02 * np.sin(t * .25)) * k, 0, 0)); on = bump(n, 7, 9, 56, 63); p = two(heavy(p, 9, 1.5), keys(n, (0, -.36), (6, S2N), (58, S2N), (70, -.36)), 1., keys(n, (0, 0), (6, SLN), (58, SLN), (70, 0))); return {**plant(p, np.tile(V(.56, 0, -.10), (n, 1)), on), 'lift': .35 * bump(n, 8, 14, 26, 44)}, dict(hit=9 / (n - 1), hold=56 / (n - 1))
@clip('ult')
def _():   # R, undertow: whirls the anchor once round his head, strikes it in, then hauls the whole sea back towards him
    n = 112; s = G1(); w = P(hip=(-.07, 0, .0), hy=-16, hp=-8, cy=-22, cp=-20, cr=3, head=(0, -4, 0), nk=(-8, -10, 0), hR=(.08, .06, .32), eR=(-.1, -1, .0), eL=(.1, 1, .1), ax=((-.74, -.08, .67), (.67, 0, .74)), hL=(.2, -.1, .3), jaw=8, fL=(.18, .20, 0, 10, 0), fR=(-.22, -.24, 0, -42, 24)); m = P(hip=(.10, 0, -.10), hp=5, cy=-4, cp=10, head=(0, 8, 0), hR=(.42, .12, .06), eR=(-.2, -1, -.1), eL=(-.2, 1, -.1), ax=((.60, .0, .80), (.80, 0, -.60)), hL=(.4, -.1, 0), **FW)
    LW = dict(fL=(.48, .24, 0, 6, 0), fR=(-.36, -.26, .02, -44, 40)); e = P(hip=(.14, 0, -.40), hy=0, hp=18, cy=0, cp=42, head=(0, 12, 0), nk=(0, 26, 0), hR=(.44, .16, -.42), eR=(-.3, -1, .0), eL=(-.3, 1, .0), ax=((.80, .0, -.60), (-.60, 0, -.80)), hL=(.3, -.1, -.5), jaw=12, **LW); LB = dict(fL=(.48, .24, 0, 6, -10), fR=(-.36, -.26, 0, -48, 0)); z = lambda k: P(hip=(-.20 - .03 * k, 0, -.34), hy=-6 * k, hp=-4, cy=-10 * k, cp=-10 - 3 * k, head=(0, 0, 0), nk=(0, -4, 0), hR=(.50, .14, -.36), eR=(-.4, -1, -.1), eL=(-.4, 1, -.1), ax=((.84, .0, -.54), (-.54, 0, -.84)), hL=(.4, -.1, -.4), jaw=14, **LB); y = P(hip=(-.05, 0, -.36), hp=8, cp=16, head=(0, 6, 0), nk=(0, 10, 0), hR=(.44, .14, -.42), eR=(-.4, -1, -.1), eL=(-.4, 1, -.1), ax=((.82, .0, -.57), (-.57, 0, -.82)), hL=(.4, -.1, -.4), jaw=8, **LB)
    p = seq(n, (0, s), (9, w), (12, w), (14, m), (17, e), (24, e), (36, z(1)), (42, z(1)), (48, y), (60, z(1.6)), (68, z(1.6)), (74, y), (86, z(1)), (92, z(.6)), (n - 1, s), lead=.6); k = bump(n, 26, 36, 80, 92); p = step(step(p, 'L', 11, 16, .10), 'L', 98, 109, .06); p = shift(p, hip=col(tremble(n, .006, 5) * k, 0, tremble(n, .004, 6) * k)); return {**two(heavy(p, 18, 2.2), S2(n, 17), 1., keys(n, (0, 0), (10, -.12), (17, .08), (90, .08), (104, 0))), 'lift': .30 * bump(n, 16, 23, 60, 90)}, dict(hit=17 / (n - 1), hold=88 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return two(jolt(G1(), 14, (-.022, .006, -.012), -6, -5, 2, -7, jaw=5)), {}
@clip('hit2')
def _(): return two(jolt(G1(), 14, (-.010, -.024, -.014), 6, 4, -4, 8, jaw=5)), {}
@clip('hithard')
def _():
    n = 30; F = dict(fL=(.16, .20, 0, 10, 0), fR=(-.46, -.25, 0, -46, 10)); b = G1(hip=(-.16, .0, -.12), cy=-38, cp=-7, cr=6, head=(-12, -9, 7), nk=(-24, -7, 5), jaw=9, hR=(.24, -.06, -.22), **F); g = G1(hip=(-.13, .0, -.21), cp=18, head=(2, 9, -2), **F); return two(step(step(step(seq(n, (0, G1()), (5, b), (9, b), (17, g), (21, g), (n - 1, G1()), lead=.4), 'R', 0, 6, .06), 'R', 20, 27, .05), 'L', 1, 8, .05)), {}
@clip('block1')
def _(): return two(guard(G1(), P(hip=(-.05, 0, -.16), hy=-8, hp=2, cy=-6, cp=2, head=(0, 7, 0), nk=(-2, 5, 0), hR=(.40, .0, .06), eR=(-.1, -1, -.3), ax=((.10, -.92, .36), (.9, .1, 0)), hL=(.4, 0, 0), eL=(-.1, 1, -.4), **WD), 16, 11, -.03, -2, -3), -.42, 1., -.10), {}      # shaft across before the brow
@clip('block2')
def _(): return two(guard(G1(), P(hip=(-.05, .02, -.12), hy=-16, hp=2, cy=-20, cp=5, cr=2, head=(0, 5, 0), nk=(-8, 4, 0), hR=(.40, .06, -.14), eR=(-.2, -1, -.2), ax=((.10, .06, .99), (.95, 0, -.1)), hL=(.4, 0, -.4), eL=(-.2, 1, -.3), **WD), 16, 11, -.03, 4, -2), -.36, 1., -.10), {}
# ------------------------------------------------ dying
FL = dict(eR=(0, -1, .3), ax=((.80, -.60, 0), (.6, .8, 0)))
@clip('death', land=46 / FPS)
def _():   # goes down slowly like a felled tree: knee, both knees, then forward
    n = 82; a = P(hip=(.0, .0, -.22), hy=-6, hp=2, cy=-8, cp=18, head=(0, 22, 4), nk=(0, 14, 0), jaw=8, hR=(.36, .02, -.24), ax=(.10, -.06, -.99), hL=(.14, -.06, -.38), eL=(-.6, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(.18, .20, 0, 14, 0), fR=(-.18, -.22, 0, -18, 30)); b = P(hip=(.02, .0, -.58), hy=-4, cy=-4, cp=24, cr=4, head=(-6, 34, 8), nk=(0, 24, 4), hR=(.38, .0, -.12), ax=(.20, -.06, -.97), hL=(.24, -.04, -.40), eL=(-.5, 1, 0), sh=((-.8, -.3, 0), (0, 0, 1)), fL=(-.34, .18, .05, 8, 78), fR=(-.38, -.20, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(.20, -.30, .36), **FL, hL=(-.10, .34, -.20), eL=(0, 1, .2), sh=((0, .2, -1), (1, 0, 0)), fL=(-.56, .20, .06, 14, 80), fR=(-.60, -.21, .06, -16, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (12, a), (17, a), (28, b), (34, b), (46, {**g, 'hdR': f['hdR']}), (53, g), (n - 1, g), lead=.4); return two(heavy(p, 47, .8), -.36, 1 - ramp(n, 1, 8)), {}
@clip('death2', land=28 / FPS)
def _():
    n = 72; a = P(hip=(-.16, 0, -.04), hy=-8, hp=-13, cy=-12, cp=-28, cr=5, head=(-4, -28, 6), nk=(-6, -26, 2), jaw=14, hR=(.16, -.28, .0), eR=(-.2, -1, -.2), ax=(.20, -.50, .84), hL=(.34, .30, .16), eL=(-.2, 1, -.4), sh=((.6, .2, .6), (-.6, 0, .7)), fL=(.26, .20, .12, 10, 0), fR=(-.26, -.24, 0, -30, 20)); f = pose(hip=(-.62, .04, -.90), hy=4, hp=-84, cy=6, cp=-86, cr=-4, head=(26, -80, -20), nk=(12, -84, -10), jaw=8, cf=1, hR=(.10, -.44, .06), **FL, hL=(.24, .40, .10), eL=(0, 1, .3), sh=((0, 0, 1), (.8, .5, 0)), fL=(.04, .26, .05, 34, -30), fR=(.10, -.22, .05, -26, -40)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (8, a), (12, a), (28, {**g, 'hdR': f['hdR']}), (35, g), (n - 1, g), lead=.3); return two(shift(p, hip=col(0, 0, .03 * bump(n, 28, 31, 31, 37))), -.36, 1 - ramp(n, 1, 7)), {}
@clip('death3', land=33 / FPS)
def _():
    n = 76; a = P(hip=(.0, .03, -.12), hy=-4, hp=4, cy=20, cp=14, cr=-12, head=(40, 8, -14), nk=(30, 8, -10), jaw=12, hR=(.34, .06, -.20), eR=(-.1, -1, -.3), ax=(.70, .30, .60), hL=(-.04, .26, -.42), eL=(-1, .5, 0), sh=((-.4, .7, -.4), (.8, 0, -.4)), fL=(.20, .22, 0, 24, 0), fR=(-.16, -.22, .03, -10, 40)); f = pose(hip=(.04, .30, -.88), hy=40, hp=6, hr=-82, cy=36, cp=4, cr=-84, head=(52, 0, -90), nk=(44, 2, -86), jaw=8, cf=1, hR=(.40, .0, .10), eR=(-.2, -.3, .9), ax=((.90, .40, 0), (-.4, .9, 0)), hL=(.40, .10, .06), eL=(-.2, .2, -1), sh=((0, .1, 1), (.9, .3, 0)), fL=(.34, .16, .05, 40, 40), fR=(.22, -.08, .10, 30, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (10, a), (15, a), (33, {**g, 'hdR': f['hdR']}), (40, g), (n - 1, g), lead=.5); return two(p, -.36, 1 - ramp(n, 1, 8)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # lifts the hammer level over his head with both hands, holds it, sets it down again
    n = 141; r = N1(); d = P(hip=(.0, 0, -.12), hp=4, cp=14, head=(0, 8, 0), nk=(0, 10, 0), hR=(.34, -.02, -.26), eR=(-.3, -1, -.2), eL=(-.3, 1, -.2), ax=((.30, -.80, .10), (.9, .3, 0)), hL=(.3, 0, -.2), **ST); u = P(hip=(.0, 0, .0), hp=-3, cp=-11, head=(0, -12, 0), nk=(0, -11, 0), jaw=14, hR=(.12, .0, .50), eR=(.1, -1, -.1), eL=(.1, 1, -.1), ax=((.04, -1, .06), (1, 0, 0)), hL=(.1, 0, .5), **ST)
    p = seq(n, (0, r), (8, r), (26, d), (38, u), (88, u), (106, d), (128, r), (n - 1, r), lead=.8); k = bump(n, 40, 48, 78, 88); t = np.arange(n); p = turn(shift(p, hip=col(0, 0, .005 * k * np.sin(t * .5))), body=pitch(1. * k * np.sin(t * .5)), head=yaw(10 * k * np.sin(t * .11))); p = two(p, keys(n, (0, S2N), (8, S2N), (26, -.46), (106, -.46), (126, S2N), (n - 1, S2N)), 1., keys(n, (0, SLN), (8, SLN), (26, -.12), (106, -.12), (126, SLN), (n - 1, SLN))); return {**plant(p, np.tile(V(AT[0], AT[1], .02), (n, 1)), 1 - bump(n, 8, 16, 118, 126), True), 'lift': .2 * k}, {}
@clip('victory2', True)
def _():   # stands like an oak, one fist on his heart, bows his head to the fallen
    n = 141; k = bump(n, 14, 36, 100, 126); p = breath(N1(), n, 9, .8); q = breath(N1(cp=8, head=(0, 22, 0), nk=(0, 16, 0), hL=(.24, -.18, -.16), eL=(-.1, 1, -.5), sh=((0, -1, .2), (.2, .2, 1))), n, 9, .8); return stay(blend(p, q, k), on2=1 - bump(n, 8, 20, 116, 130)), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 26, 38, 78, 94); return stay(turn(shift(breath(N1(hip=(-.02, 0, -.01), cp=-6, head=(0, -17, 0), nk=(0, -12, 0), jaw=5), n, 41, .7), hip=col(-.02 * k, 0, -.02 * k)), body=pitch(-3 * k))), {}
@clip('panic', True)
def _():
    m = 23; q, v, u = go(P(hip=(.09, 0, -.06), hp=11, cy=-6, cp=18, head=(0, -2, 0), nk=(0, 8, 0), jaw=9, hR=(.06, -.18, -.42), eR=(-1, -.7, 0), ax=(-.80, -.30, -.20), hL=(.16, .18, -.24), eL=(-1, .5, .1), sh=((.3, -.9, 0), (.8, .2, .4))), m, 5.4, .30, .26, .05, .12, (6, -8), strike=-4, off=62); q = tread(q, u, 2 * np.pi * .15, .022, .045, 11, 6, .08, .26); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 22, 40, 52); return {**turn(p, body=yaw(18 * k), head=yaw(44 * k)), 'v': v}, dict(speed=v)
@clip('brace', True)
def _():   # kneels behind the planted hammer
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(N1(hip=(-.06, 0, -.46), hp=10, cp=26, head=(0, 28, 0), nk=(0, 28, 0), hR=(.36, .20, -.02), eR=(-.1, -1, -.2), eL=(-.1, 1, -.2), fL=(.28, .22, 0, 10, 0), fR=(-.42, -.22, .02, -10, 62)), n); return {**stay(turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3))), body=pitch(t(1., 7)), head=roll(t(1.6, 8))), (.60, 0)), 'v': 2.5}, {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.46, .02), eR=(-.5, -1, -.2), ax=(.5, -.6, .6), hL=(.12, .46, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.8, -.4, 0)), jaw=10, fL=(.10, .22, .30, 8, 30), fR=(-.10, -.24, .32, -16, 32))
@clip('swept', True)
def _(): return {**loose(LO, 61, 2), 'lift': .8}, {}
@clip('swept2', True)
def _(): return {**loose(LO, 71, 6), 'lift': .8}, {}
def finish():
    """a dead man's hammer comes to rest: head on the ground, long side flat, turned about the grip"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); Q = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR'); P_ = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); g = H('itemR')
    for c in J['clips']:
        if not c['name'].startswith('death'): continue
        n = c['frames']; q = Q[c['start']:c['start'] + n, i]; R = P_.T @ q[:, :, :3].astype(float) @ P_; T = q[:, :, 3] @ P_ + np.einsum('nij,j->ni', R, g); d = R[-1] @ BL; s = np.clip((.10 - T[-1, 2]) / HEADUP, -.95, .95); d = nrm(d * V(1, 1, 0)) * np.sqrt(1 - s * s) + Z * s; e = np.cross(d, Z); e = nrm(e) * np.sign(e @ (R[-1] @ FACE) or 1)
        E = (frame(d, e) @ frame(BL, FACE).T); a = Ro.from_matrix(R); m = round(c['land'] * J['fps']); w = ease(np.clip((np.arange(n) - m + 14) / 16, 0, 1)); R = (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(np.broadcast_to(E, R.shape))).as_rotvec() * w[:, None])).as_matrix(); q[:, :, :3] = P_ @ R @ P_.T; q[:, :, 3] = (T - np.einsum('nij,j->ni', R, g)) @ P_.T
    for c in J['clips']:      # after the throw the real anchor waits under the ground, the game shows the flying one
        if 'release' in c: m = c['frames'] - 1; Q[c['start']:c['start'] + c['frames'], i][round(c['release'] * m) + 1:round(c['back'] * m), 1, 3] -= 6.
    Q.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
