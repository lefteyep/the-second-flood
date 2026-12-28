"""All movements of Orvell, storm mage of the Steelcrown.  FIG=orv python orv.py [name ...] -> out/orv.json + .bin
An old officer who commands the weather. Straight back, feet planted, no flourish: he collects slowly and strikes suddenly, like lightning itself. The forked staff (2.07 m, grip 1.30 m above its foot) stands at his right side and is lowered like a lance or rammed into the ground; the left hand is open and gives the orders.
Hands and staff are written in world directions (he looks along +X). sh = (where the fingers point, where the palm looks)."""
import sys
import umotion
from base import *
from robes import robes
umotion.EXTRA.append(robes)
GRIP = 1.30
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if 'ax' in k: d = k['ax']; d = d if np.ndim(d[0]) else (d, (.86, -.5, 0) if abs(d[2]) > .6 else (0, 0, -1)); k['ax'] = (w(d[0]), w(d[1]))
    if 'sh' in k: k['sh'] = (w(k['sh'][0]), w(k['sh'][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
HANG = ((.15, .12, -.98), (-.3, -.95, 0)); STOP = ((.35, .05, .94), (1, 0, -.35)); FLAT = ((.95, .1, -.1), (0, 0, -1)); BOWL = ((.90, -.20, .20), (-.2, 0, 1)); SKY = ((.2, .25, .95), (.7, -.6, 0)); POINT = ((.98, 0, .05), (0, -.35, -.9))
ST = dict(fL=(.09, .16, 0, 16, 0), fR=(-.02, -.17, 0, -22, 0)); WD = dict(fL=(.32, .19, 0, 8, 0), fR=(-.22, -.22, 0, -42, 4)); FW = dict(fL=(.52, .19, 0, 6, 0), fR=(-.24, -.22, 0, -40, 44)); PL = dict(fL=(.22, .24, 0, 24, 0), fR=(-.10, -.26, 0, -34, 0))
N1 = B(hip=(.0, .015, -.008), hr=1.5, hy=2, cy=2, cp=-3, cr=-1, head=(2, 0, 0), nk=(1, -1, 0), hL=(.04, .15, -.52), eL=(-.8, 1, -.1), sh=HANG, hR=(.24, -.17, -.24), eR=(-.4, -1, -.6), ax=(.03, 0, 1), **ST)
N2 = lambda **q: N1(**{**dict(hip=(.0, -.016, -.008), hr=-1.5, hy=-2, cy=4, cr=1, head=(4, -1, 0), hL=(.15, .05, -.43), eL=(-.8, 1, 0), sh=((.1, -.7, -.7), (.8, -.3, .2))), **q})      # left thumb in the belt
G1 = B(hip=(.0, .0, -.06), hy=-6, hp=1, cy=-14, cp=3, head=(0, 2, 0), nk=(-6, 1, 0), hR=(.26, -.17, -.20), eR=(-.4, -1, -.5), ax=(.12, -.03, .99), hL=(.36, .10, -.26), eL=(-.4, 1, -.6), sh=((.80, -.05, .45), (.4, -.2, -.75)), **WD)
G2 = lambda **q: G1(**{**dict(hip=(-.01, .0, -.08), cy=-26, cp=5, hR=(.20, -.20, -.30), ax=(.86, .06, .50), eR=(-.8, -1, .1), hL=(.40, .06, -.12), sh=STOP), **q})      # fork pointed at the enemy
G3 = lambda **q: G1(**{**dict(hip=(-.02, -.01, -.05), cy=-4, hL=(.30, .18, -.24), sh=BOWL), **q})
def calm_(p0, n, seed, s=1.):
    """breath of an old soldier: chest up, shoulders down, the weight hardly moves"""
    L = lambda a, i: noise(n, a * s, seed * 37 + i, (1, 2)); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 62))); p = hold(p0, n)
    p = shift(p, hip=col(L(.004, 1), L(.008, 2), .004 * b), hR=col(0, 0, .004 * b), hL=col(L(.005, 3), L(.004, 4), .007 * b + L(.003, 5))); return turn(p, hipR=roll(L(.6, 6)), body=pitch(-1.6 * b) * yaw(L(1.2, 7)), head=yaw(L(2.6, 8)) * pitch(L(.8, 9) + .9 * b), sh=pitch(L(3, 10) + 1.5 * b) * roll(L(3, 11)))
def bare(f):
    def g(*a, **k):
        h_ = umotion.EXTRA[:]; umotion.EXTRA.clear()
        try: return f(*a, **k)
        finally: umotion.EXTRA.extend(h_)
    return g
@bare
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the foot of the staff really stands at tip (world) where on is 1"""
    foot = H('itemR') - GRIP * np.array(FIG['blade'])
    for _ in range(its): M = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    return p
settle = bare(umotion.settle); AT = (.22, -.45); AG = (.24, -.44)
def stay(p, at=AT, on=None, loop=True): n = len(p['hip']); return plant(p, np.tile(V(at[0], at[1], .012), (n, 1)), np.ones(n) if on is None else on, loop)
def two(p, s, on=1.): return {**p, 's2': s, 'on2': on}
def spark(n, i, s, a=1., k=5.): return a * tremble(n, 1., s) * np.exp(-np.maximum(0, np.arange(n) - i) / k) * (np.arange(n) >= i)      # current runs through the arm
@clip('idle', True)
def _(): return stay(calm_(N1(), 127, 1)), {}
@clip('idle2', True)
def _():   # hand on his back, inspects the line from one end to the other
    n = 161; y = curve(n, (0, 0), (20, 0), (52, 38), (84, 38), (120, -30), (144, -30), (158, 0), (160, 0)); return stay(turn(calm_(N2(), n, 2, .8), body=yaw(.22 * y), head=yaw(.85 * y))), {}
@clip('idle3', True)
def _():   # looks up at his weather, a spark jumps through the fork, he nods
    n = 151; r = N1(); u = N1(cp=-8, cy=-4, head=(-14, -20, 0), nk=(-9, -14, 0), hL=(.30, .16, -.26), sh=BOWL, eL=(-.4, 1, -.6)); d_ = N1(cp=0, head=(0, 10, 0), nk=(0, 6, 0)); p = seq(n, (0, r), (14, r), (40, u), (92, u), (112, d_), (118, d_), (140, r), (150, r), lead=.8); d = calm_(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); j = spark(n, 62, 4, .010) + spark(n, 78, 5, .007); return stay(shift(turn(p, head=pitch(-140 * np.abs(j))), hL=col(j, 0, j))), {}
@clip('ready', True)
def _(): return stay(calm_(G1(), 101, 4), AG), {}
@clip('ready2', True)
def _(): return calm_(G2(), 111, 5), {}
@clip('ready3', True)
def _():   # stirs the air over his open hand
    n = 121; u = np.arange(n) / (n - 1) * 4 * np.pi; return stay(turn(shift(calm_(G3(), n, 6, .6), hL=col(.045 * np.cos(u), .055 * np.sin(u), .02 * np.sin(u / 2)), hip=col(0, .010 * np.sin(u / 2 - .4), 0)), sh=roll(10 * np.sin(u - .6)) * pitch(8 * np.cos(u - .6)), head=yaw(3 * np.sin(u / 2))), AG), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.008 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hL=col(armL * np.cos(u - .15), -.10 * armL * np.cos(u), .22 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.0 * tw * np.cos(u - .25)) * roll(-.3 * rl * np.cos(u - a - .4)) * pitch(1. * np.cos(2 * u + .7)), head=yaw(-1. * tw * np.cos(u - .3)) * roll(.2 * rl * np.cos(u - a - .8)) * pitch(1. * np.cos(2 * u + 1.7)))
def striding(p, n, a, duty, x0, y, ph, lift=.08, share=.42):
    """the staff marches with him: its foot stands, stays behind and is set forward again with the left leg"""
    f = leg(n, ph, a, duty, lift, x0, y, 0); tip = f[:, :3] + V(0, 0, .012); hx = (tip[:, 0] - x0) * share; p = shift(p, hR=col(hx, 0, 0)); d = nrm(np.stack([hx + x0 - tip[:, 0], 0 * hx, np.full(n, GRIP)], 1)); c_ = [Ro.from_euler('Z', -c, degrees=True) for c in np.broadcast_to(p['mis'][:, 1], n)]; p['ax'] = np.array([axe(tuple(c.apply(v)), tuple(c.apply(V(.86, -.5, 0)))) for v, c in zip(d, c_)]); return plant(p, tip, np.ones(n), True)
@clip('walk', True)
def _():
    n = 35; v = 1.4; p, v, u = go(N1(hip=(.03, 0, -.040), hy=0, hr=0, hp=2, cp=0, cr=0, hL=(.06, .15, -.51), eL=(-1, .8, 0)), n, v, .62, .09, .03, .115, (8, -9), strike=-15, off=44); a = v * .62 * (n - 1) / FPS / 2; p = striding(tread(p, u, 2 * np.pi * .31, .022, .016, 6, 3, .15), n, a, .62, .26, -.44, 0.); return {**p, 'v': v}, dict(speed=v)
@clip('walk2', True)
def _():   # fork lowered, hand ready
    n = 36; v = 1.3; p, v, u = go(G2(hip=(.02, 0, -.065), hy=0, cy=-12, cp=5), n, v, .64, .08, .03, .125, (9, -11), strike=-11, off=38); p = tread(p, u, 2 * np.pi * .32, .022, .012, 4, 3, .02); return {**p, 'v': v}, dict(speed=v)
RUN = B(hip=(.07, 0, -.085), hp=8, cy=-4, cp=12, head=(0, 1, 0), nk=(0, 5, 0), hR=(.12, -.22, -.40), eR=(-1, -.7, 0), ax=(.80, -.12, .58), hL=(.10, .17, -.36), eL=(-1, .7, .1), sh=((.75, .1, -.5), (0, -1, 0)))
@clip('run', True)
def _(): p, v, u = go(RUN(), 24, 4.6, .37, .22, .05, .105, (5, -6), strike=-6, off=58); p = tread(p, u, 2 * np.pi * .185, .018, .036, 9, 5, .20); return {**shift(p, hR=col(-.06 * np.cos(u), 0, .025 * np.cos(2 * u + .7))), 'v': v}, dict(speed=v)
@clip('run2', True)
def _():   # fork level like a lance, the left hand before him
    p, v, u = go(RUN(ax=(.96, -.10, .24), hR=(.04, -.24, -.42), hL=(.36, .08, -.18), eL=(-.4, 1, -.5), sh=STOP), 24, 4.6, .37, .22, .05, .105, (5, -6), strike=-6, off=58); p = tread(p, u, 2 * np.pi * .185, .018, .036, 7, 4, .03); return {**shift(p, hR=col(-.045 * np.cos(u), 0, .02 * np.cos(2 * u + .7))), 'v': v}, dict(speed=v)
# ------------------------------------------------ basic attack: gathers, strikes, the recoil of the bolt runs back through staff and shoulder
def kick(p, i, a=1., s=1): n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 4.) * np.sin(t * 1.35) * (np.arange(n) >= i); q = spark(n, i, 30 + s, .006 * a, 4.); return shift(turn(p, ax=pitch(-4.5 * a * r), body=pitch(-2.4 * a * r), head=pitch(1.8 * a * r)), hR=col(-.035 * a * r + q, 0, q), hip=col(-.012 * a * r, 0, 0))
W1 = dict(hip=(-.07, -.01, -.06), hy=-14, hp=-1, cy=-36, cp=-5, cr=3, head=(0, 1, -2), nk=(-15, -2, 0), hR=(.06, -.26, -.06), eR=(-.8, -1, .1), ax=(-.30, -.10, .95), hL=(.42, .06, -.08), eL=(-.2, 1, -.6), sh=POINT, **WD)
E1 = dict(hip=(.12, .0, -.10), hy=8, hp=4, cy=18, cp=8, head=(0, 3, 0), nk=(7, 4, 0), hR=(.46, -.04, -.14), eR=(-.2, -1, -.2), ax=(.95, .02, .30), hL=(-.06, .28, -.38), eL=(-.8, .8, 0), sh=((-.2, .6, -.7), (.2, -.6, -.5)), **FW)
def throw(n, h, w, e, a=1., on=True, s0=None, s=1, up=.04, **m):
    g = s0 or G1(); p = seq(n, (0, g), (h - 7, w), (h - 5, w), (h, e), (h + 7, e), (n - 1, g), lead=.8); p = step(step(p, 'L', h - 6, h, .06), 'L', h + 12, h + 25, .05); p = kick(p, h + 1, a, s); return (stay(p, AG, 1 - bump(n, 1, 6, n - 12, n - 3), False) if on else p), dict(hit=h / (n - 1), release=h / (n - 1), **m)
@clip('attack')
def _(): return throw(48, 18, P(**W1), P(**E1))      # the fork comes down like a lance
@clip('attack2')
def _():   # from the left: the fork cuts across and spits
    w = P(hip=(-.04, .03, -.07), hy=14, hp=0, cy=38, cp=-1, cr=-3, head=(4, 1, 2), nk=(20, 0, 0), hR=(.36, .14, -.14), eR=(0, -1, -.4), ax=(.10, .62, .78), hL=(.02, .26, -.44), eL=(-.8, 1, 0), sh=HANG, **WD); e = P(**{**E1, 'hip': (.10, -.02, -.10), 'hy': -8, 'cy': -20, 'cr': 3, 'nk': (-9, 4, 0), 'hR': (.44, -.18, -.14), 'ax': (.94, -.18, .30), 'hL': (.08, .38, -.26), 'sh': ((.3, .85, -.3), (.4, -.3, -.8))}); return throw(48, 18, w, e, s=2)
@clip('attack3')
def _():   # the staff stands, the hand throws the bolt
    w = P(hip=(-.06, .0, -.055), hy=12, hp=-1, cy=34, cp=-5, cr=-4, head=(0, 1, 0), nk=(16, -2, 0), hR=(.26, -.14, -.20), eR=(-.4, -1, -.4), ax=(.04, 0, 1), hL=(-.10, .26, .08), eL=(-.7, 1, .1), sh=((.0, .1, 1), (.9, -.2, 0)), **WD); e = P(hip=(.11, .01, -.09), hy=-10, hp=4, cy=-26, cp=8, cr=3, head=(0, 3, 0), nk=(-11, 4, 0), hR=(.18, -.20, -.22), eR=(-.6, -1, -.4), ax=(.04, 0, 1), hL=(.50, .02, -.04), eL=(-.1, 1, -.6), sh=FLAT, **FW)
    n = 48; g = G1(); p = seq(n, (0, g), (11, w), (13, w), (18, e), (26, e), (47, g), lead=.8); p = step(step(p, 'L', 12, 18, .06), 'L', 30, 43, .05); return stay(shift(p, hL=col(spark(n, 19, 8, .008), 0, spark(n, 19, 9, .010))), AG, None, False), dict(hit=18 / (n - 1), release=18 / (n - 1), left=1)
@clip('attack4')
def _():   # both hands on the staff, a thrust from the hip
    g = G2(); w = P(hip=(-.09, -.01, -.10), hy=-18, hp=1, cy=-44, cp=2, cr=2, head=(0, 2, 0), nk=(-20, 2, 0), hR=(-.12, -.24, -.30), eR=(-1, -.8, .3), ax=(.97, .16, .16), hL=(.30, .0, -.26), **WD); e = P(hip=(.14, .0, -.12), hy=4, hp=5, cy=-6, cp=9, head=(0, 3, 0), nk=(-2, 5, 0), hR=(.24, -.18, -.22), eR=(-.8, -1, .1), ax=(.97, .08, .22), hL=(.50, .04, -.2), **FW); n = 48; p, m = throw(n, 18, w, e, 1.2, False, g, 3); return two(p, .34, bump(n, 3, 10, 24, 38)), m
@clip('attack5')
def _():   # rams the foot of the staff down, the bolt leaves the fork at the shock
    w = P(hip=(-.02, .0, .0), hy=-4, hp=-2, cy=-10, cp=-8, cr=2, head=(0, 0, 0), nk=(-5, -4, 0), hR=(.24, -.18, .06), eR=(-.2, -1, -.2), ax=(.02, 0, 1), hL=(.22, .24, -.22), eL=(-.5, 1, -.3), sh=((.7, .3, .4), (.3, -.4, .8)), **WD); e = P(hip=(.03, .0, -.15), hy=0, hp=4, cy=-2, cp=13, head=(0, 6, 0), nk=(0, 7, 0), hR=(.30, -.14, -.22), eR=(-.3, -1, -.3), ax=(.10, 0, 1), hL=(.46, .12, -.16), eL=(-.2, 1, -.5), sh=POINT, **WD)
    n = 48; g = G1(); p = seq(n, (0, g), (11, w), (13, w), (18, e), (25, e), (47, g), lead=.5); on = 1 - bump(n, 2, 6, 15, 18); p = plant(p, np.tile(V(AG[0], AG[1], .012), (n, 1)), on); t = shake_(n, 18); return turn(shift(p, hip=col(0, 0, -.018 * t), hL=col(0, 0, spark(n, 19, 12, .008))), body=pitch(2.5 * t), head=pitch(-2.5 * t)), dict(hit=18 / (n - 1), release=18 / (n - 1))
def shake_(n, i): t = np.maximum(0, np.arange(n) - i); return np.exp(-t / 4.) * np.sin(t * 1.4)
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, frost circle: draws the cold together, sweeps the hand flat over the ground and presses it down; the frost spreads round the foot of his staff
    n = 70; h = 24; s = G1(); a = P(hip=(-.02, .01, -.03), hy=14, hp=-2, cy=36, cp=-9, cr=-3, head=(0, -4, 0), nk=(16, -6, 0), hR=(.28, -.12, -.20), eR=(-.4, -1, -.4), ax=(.0, 0, 1), hL=(.02, .38, .16), eL=(-.5, 1, -.6), sh=((.0, .75, .65), (.3, -.5, .6)), **WD)
    m = P(hip=(.02, .0, -.16), hy=4, hp=5, cy=10, cp=14, head=(0, 10, 0), nk=(5, 10, 0), hR=(.32, -.12, -.12), eR=(-.3, -1, -.3), ax=(.0, 0, 1), hL=(.34, .34, -.10), eL=(-.3, 1, .1), sh=((.7, .7, 0), (0, 0, -1)), **WD); e = P(hip=(.05, .0, -.27), hy=-6, hp=8, cy=-22, cp=25, head=(0, 10, 0), nk=(-10, 16, 0), hR=(.34, -.10, -.02), eR=(-.3, -1, -.1), ax=(.0, 0, 1), hL=(.40, -.04, -.32), eL=(-.2, 1, .2), sh=((.95, -.2, .1), (0, 0, -1)), **WD)
    p = seq(n, (0, s), (10, a), (13, a), (19, m), (h, e), (38, e), (69, s), lead=.5); k = bump(n, h, h + 3, 36, 44); return {**stay(turn(shift(p, hL=col(tremble(n, .005, 3) * k, 0, tremble(n, .005, 4) * k), hip=col(0, 0, -.015 * shake_(n, h))), body=pitch(1.5 * shake_(n, h))), AG, None, False), 'lift': .55 * bump(n, h - 2, h + 6, h + 12, 60)}, dict(hit=h / (n - 1), release=h / (n - 1), left=1)
@clip('castw')
def _():   # W, chain lightning: no warning. The fork snaps down, the hand clasps the staff behind it, bolt after bolt shakes him
    n = 62; h = 9; s = G1(); w = P(**{**W1, 'hR': (.12, -.24, -.02), 'cy': -30, 'hL': (.34, .04, -.14)}); e = P(**{**E1, 'hip': (.13, 0, -.14), 'cy': -4, 'nk': (-2, 5, 0), 'hR': (.34, -.14, -.12), 'ax': (.97, .04, .24), 'hL': (.5, .04, -.2)}); p = seq(n, (0, s), (4, w), (5, w), (h, e), (34, e), (61, s), lead=.3); p = step(step(p, 'L', 3, h, .06), 'L', 40, 54, .05); p = kick(kick(kick(p, h + 1, 1.3, 5), h + 10, .9, 6), h + 18, .7, 7); p = stay(p, AG, 1 - bump(n, 1, 4, n - 12, n - 3), False); return {**two(p, .34, bump(n, 5, h, 30, 42)), 'lift': .3 * bump(n, h - 1, h + 3, 30, 48)}, dict(hit=h / (n - 1), release=h / (n - 1))
@clip('ult')
def _():   # R, wrath of the sky: rams the staff in, tears it up to the clouds, and pulls five bolts down with the open hand, one after the other
    n = 168; h = 30; gap = 27; s = G1(); a = P(hip=(.0, .0, -.15), hp=5, cy=-4, cp=15, head=(0, 12, 0), nk=(-2, 12, 0), hR=(.28, -.12, -.10), eR=(-.4, -1, -.4), ax=(.0, .03, 1), hL=(.32, .10, -.30), eL=(-.5, 1, -.3), sh=((.8, -.2, -.4), (0, -.4, -.9)), **PL)
    u = P(hip=(-.02, .0, .010), hp=-4, cy=-8, cp=-19, head=(0, -22, 0), nk=(-4, -20, 0), jaw=8, hR=(.10, -.20, .42), eR=(0, -1, -.1), ax=(.10, -.10, .99), hL=(.14, .30, .40), eL=(-.1, 1, -.5), sh=SKY, **PL); d = P(hip=(.02, .0, -.11), hp=3, cy=-14, cp=2, cr=2, head=(0, 0, 0), nk=(-7, 0, 0), jaw=10, hR=(.12, -.22, .40), eR=(0, -1, -.1), ax=(.16, -.10, .98), hL=(.44, .06, -.22), eL=(-.2, 1, -.3), sh=((.85, 0, -.45), (-.3, -.3, -.9)), **PL); v = {k: x[0] for k, x in blend(hold(d, 2), hold(u, 2), np.full(2, .62)).items()}
    kv = [(0, s), (9, a), (12, a), (22, u), (25, u), (h, d)]
    for i in range(1, 5): kv += [(h + gap * i - 19, d), (h + gap * i - 8, v), (h + gap * i - 5, v), (h + gap * i, d)]
    p = seq(n, *kv, (h + gap * 4 + 7, d), (n - 1, s), lead=.5); on = np.maximum(bump(n, -2, 0, 11, 15), ease(np.clip((np.arange(n) - (n - 10)) / 7, 0, 1))); p = plant(p, np.tile(V(AG[0], AG[1], .012), (n, 1)), on); y = sum(shake_(n, h + gap * i) * (1 - .1 * i) for i in range(5)); k = sum(spark(n, h + gap * i, 20 + i, .008, 6.) for i in range(5)); hy = noise(n, 5, 77, (2, 3)) * bump(n, 34, 50, 120, 140)
    return {**turn(shift(p, hip=col(0, 0, -.014 * y), hR=col(k, k, 0)), body=pitch(2.4 * y) * yaw(hy), head=pitch(-2 * y) * yaw(hy), ax=roll(120 * k)), 'lift': .8 * bump(n, 12, 24, 130, 156)}, dict(hit=h / (n - 1), hold=(h + gap * 4 + 7) / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 13, (-.03, .008, -.012), -9, -6, 3, -10, jaw=6), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.012, -.03, -.015), 9, 5, -5, 11, jaw=6), {}
@clip('hithard')
def _():   # thrown back a step, catches himself on the staff, glares
    n = 36; F = dict(fL=(.14, .19, 0, 10, 0), fR=(-.44, -.22, 0, -38, 10)); b = P(hip=(-.20, .0, -.12), hy=6, hp=1, cy=18, cp=-6, cr=-8, head=(18, -6, -10), nk=(16, -6, -6), jaw=12, hR=(.38, -.12, -.12), eR=(-.4, -1, -.2), ax=(.16, -.05, .98), hL=(.20, .32, -.12), eL=(-.4, 1, -.4), sh=((.5, .8, .3), (.5, -.2, -.5)), **F); g = P(hip=(-.16, -.01, -.19), hy=-4, hp=5, cy=-10, cp=20, cr=4, head=(0, 4, 3), nk=(-5, 12, 0), hR=(.36, -.10, -.04), eR=(-.4, -1, -.2), ax=(-.06, -.02, 1), hL=(.18, .06, -.36), eL=(-.6, 1, 0), sh=((.2, -.9, -.2), (-.9, -.1, 0)), **F)
    p = seq(n, (0, G1()), (5, b), (9, b), (17, g), (23, g), (35, G1()), lead=.5); return step(step(p, 'R', 0, 6, .07), 'R', 25, 33, .05), {}
@clip('block1')
def _(): return two(guard(G1(), G1(hip=(-.05, 0, -.10), cy=2, cp=3, head=(0, 4, 0), hR=(.34, -.14, -.22), eR=(-.3, -1, -.3), ax=(.05, .60, .80), hL=(.4, .1, .0)), 16, 10, -.04, -3, -3), .36, bump(16, 0, 3, 9, 14)), {}      # staff across the body in both hands
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.05, -.02, -.07), cy=-28, cp=-2, cr=3, head=(0, 2, 0), hR=(.12, -.24, -.20), hL=(.48, .06, .02), eL=(-.1, 1, -.5), sh=STOP), 16, 10, -.03, 4, -2), {}      # stops it with the hand, a wall of air
# ------------------------------------------------ dying
@clip('death', land=52 / FPS)
def _():   # knees give, he holds on to the staff and will not lie down, then falls on his face past it
    n = 88; a = P(hip=(-.02, .0, -.24), hp=4, cy=-2, cp=16, head=(0, 18, 4), nk=(0, 14, 0), jaw=10, hR=(.34, -.10, .0), eR=(-.3, -1, -.2), ax=(.0, 0, 1), hL=(.20, .02, -.32), eL=(-.5, 1, 0), sh=((.0, -.9, -.2), (-.9, 0, 0)), fL=(.14, .17, 0, 12, 0), fR=(-.16, -.18, 0, -20, 34)); b = P(hip=(-.02, .0, -.62), hp=2, cy=0, cp=18, cr=3, head=(-4, 26, 6), nk=(0, 20, 3), jaw=6, hR=(.38, -.10, .20), eR=(-.2, -1, 0), ax=(.04, -.04, 1), hL=(.20, .02, -.34), eL=(-.5, 1, 0), sh=((.0, -.9, -.2), (-.9, 0, 0)), fL=(-.42, .15, .05, 6, 80), fR=(-.46, -.16, .05, -8, 80)); c = {**b, **{k: P(hip=(-.02, 0, -.60), hp=0, cp=6, cr=3, cy=0, head=(0, -4, 0), nk=(0, 0, 0))[k] for k in ('hdR', 'nkR')}}
    f = pose(hip=(.26, .06, -1.02), hy=8, hp=82, cy=10, cp=84, cr=6, head=(52, 82, 10), nk=(34, 82, 6), jaw=4, cf=1, hR=(.38, -.22, .08), eR=(0, -1, .2), ax=((.94, -.34, 0), (0, 0, 1)), hL=(.10, .34, .06), eL=(0, 1, .2), sh=((.5, .85, 0), (0, 0, -1)), fL=(-.60, .18, .06, 22, 84), fR=(-.64, -.16, .06, -16, 84)); g = settle(f, 'death', .4, 200)
    return seq(n, (0, G1()), (10, a), (14, a), (24, b), (30, b), (36, c), (40, c), (52, {**g, 'hdR': f['hdR']}), (59, g), (87, g), lead=.4), {}
@clip('death2', land=26 / FPS)
def _():   # his own lightning throws him on his back, stiff, then limp
    n = 70; a = P(hip=(-.16, 0, -.02), hp=-10, cy=-8, cp=-26, cr=3, head=(-4, -24, 6), nk=(-4, -24, 2), jaw=16, hR=(.14, -.38, .06), eR=(-.2, -1, -.2), ax=(.05, -.45, .89), hL=(.20, .38, .06), eL=(-.2, 1, -.4), sh=((.4, .7, .5), (.4, -.3, .6)), fL=(.20, .18, .10, 10, 0), fR=(-.22, -.19, 0, -24, 20)); f = pose(hip=(-.66, .02, -1.0), hy=2, hp=-86, cy=2, cp=-88, cr=-2, head=(-26, -80, 14), nk=(-12, -84, 6), jaw=8, cf=1, hR=(.02, -.44, .04), eR=(0, -1, .2), ax=((.70, -.71, 0), (0, 0, 1)), hL=(-.06, .40, .06), eL=(0, 1, .2), sh=((-.2, .95, 0), (0, 0, 1)), fL=(.23, .13, .05, 22, -30), fR=(.20, -.13, .05, -20, -38)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (11, a), (26, {**g, 'hdR': f['hdR']}), (33, g), (69, g), lead=.3); k = bump(n, 4, 6, 10, 16); return shift(p, hip=col(.006 * tremble(n, 1, 4) * k, 0, .02 * bump(n, 26, 29, 29, 34)), hL=col(tremble(n, .014, 5) * k, 0, tremble(n, .014, 6) * k)), {}
@clip('death3', land=34 / FPS)
def _():   # spins half round, sits down on his heel and tips over on his side
    n = 76; a = P(hip=(-.02, .02, -.16), hy=24, hp=3, cy=52, cp=10, cr=-6, head=(38, 10, -8), nk=(44, 10, -6), jaw=12, hR=(.36, .02, -.10), eR=(-.2, -1, -.2), ax=(.26, .24, .93), hL=(.02, .22, -.42), eL=(-.7, 1, 0), sh=HANG, fL=(.16, .18, 0, 26, 0), fR=(-.16, -.19, 0, 0, 34)); f = pose(hip=(.10, .28, -.96), hy=16, hp=8, hr=-80, cy=14, cp=14, cr=-82, head=(18, 22, -84), nk=(14, 18, -82), jaw=4, cf=1, hR=(.38, .0, .10), eR=(-.2, -.3, .9), ax=((.90, .44, 0), (0, 0, 1)), hL=(.38, .10, .08), eL=(-.2, .2, -1), sh=((.9, .2, 0), (0, 0, 1)), fL=(-.40, .16, .05, 30, 60), fR=(-.26, -.02, .10, 24, 60)); g = settle(f, 'death3', .4, 200)
    return seq(n, (0, G1()), (10, a), (15, a), (34, {**g, 'hdR': f['hdR']}), (42, g), (75, g), lead=.5), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # staff to the sky, thunder answers three times, he looks at it as at a good soldier
    n = 141; r = N1(); u = P(hip=(.0, .0, .0), hp=-2, cy=-6, cp=-10, head=(0, -14, 0), nk=(-3, -12, 0), hR=(.14, -.20, .40), eR=(-.1, -1, -.2), ax=(.05, -.08, 1), hL=(.04, .22, -.46), eL=(-.6, 1, -.1), sh=((.2, .3, -.9), (0, -.9, -.3)), **ST)
    p = seq(n, (0, r), (6, r), (28, u), (102, u), (132, r), (140, r), lead=.9); d = calm_(r, n, 9, .6); p = shift(p, hip=d['hip'] - r['hip']); y = sum(shake_(n, i) * bump(n, i - 1, i, i + 20, i + 26) for i in (34, 56, 80)); return {**stay(turn(shift(p, hR=col(0, 0, .03 * y)), body=pitch(-2 * y), head=pitch(-1.5 * y)), AT, 1 - bump(n, 8, 16, 110, 124)), 'lift': .5 * bump(n, 16, 36, 96, 122)}, {}
@clip('victory2', True)
def _():   # both hands on the staff, coat and cape in the storm, a short nod to his people
    n = 121; k = bump(n, 50, 60, 68, 82); p = turn(calm_(P(hip=(.0, .0, -.006), hp=-1, cy=-4, cp=-4, head=(6, -2, 0), nk=(2, -2, 0), hR=(.34, -.06, -.16), eR=(-.3, -1, -.5), ax=(0, 0, 1), hL=(.32, .02, -.18), eL=(-.3, 1, -.5), **PL), n, 10, .9), head=pitch(14 * k), body=pitch(2 * k)); u = np.arange(n) / (n - 1) * 2 * np.pi; return {**two(stay(p, (.40, -.20)), -.14), 'lift': .34 + .14 * np.sin(2 * u) + .08 * np.sin(3 * u + 1)}, {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 26, 40, 78, 94); return {**stay(turn(shift(calm_(N1(hip=(-.01, 0, -.008), hr=0, hy=0, cp=-8, head=(0, -16, 0), nk=(0, -13, 0), jaw=6), n, 41, .7), hip=col(-.03 * k, 0, -.012 * k), hL=col(.20 * k, 0, .24 * k)), body=pitch(-3 * k), sh=pitch(-60 * k))), 'lift': .2 * k}, {}
@clip('panic', True)
def _():   # runs, looks back once at a storm that is not his
    m = 22; q, v, u = go(RUN(hp=10, cp=17, head=(0, -2, 0), nk=(0, 6, 0), jaw=10, hL=(.24, .17, -.24)), m, 5.4, .34, .25, .05, .10, (5, -6), strike=-4, off=60); q = tread(q, u, 2 * np.pi * .17, .018, .038, 11, 6, .22); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 22, 40, 52); return {**turn(p, body=yaw(18 * k), head=yaw(50 * k)), 'v': v}, dict(speed=v)
@clip('brace', True)
def _():   # one knee down, the staff rammed in before him, both hands on it
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.02, 0, -.46), hp=8, cy=-4, cp=20, head=(0, 22, 0), nk=(0, 20, 0), hR=(.40, -.06, .10), eR=(-.2, -1, -.1), ax=(.16, 0, .99), hL=(.38, .06, -.1), eL=(-.3, 1, -.3), fL=(.34, .19, 0, 8, 0), fR=(-.46, -.19, .02, -10, 66)), n); return {**two(turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3))), body=pitch(t(1., 7)), head=roll(t(1.6, 8))), -.20), 'v': 2.5}, {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.42, .02), eR=(-.5, -1, -.2), ax=(.5, -.6, .6), hL=(.12, .42, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.4, -.3, .6)), jaw=12, fL=(.10, .20, .30, 8, 30), fR=(-.10, -.22, .32, -16, 32))
@clip('swept', True)
def _(): return {**loose(LO, 61, 2), 'lift': .7}, {}
@clip('swept2', True)
def _(): return {**loose(LO, 71, 6), 'lift': .7}, {}
if __name__ == '__main__': write(sys.argv[1:])
