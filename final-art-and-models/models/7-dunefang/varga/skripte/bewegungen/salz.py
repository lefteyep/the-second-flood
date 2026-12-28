"""All movements of Hekka, the skull hyena (second Dunefang hero); her three spells follow the rules in regeln/neue-voelker.md.  FIG=salz python salz.py [name ...] -> out/salz.json + .bin
An old shaman in a hyena's body: twice the hyena warrior's weight, slower, bent and patient; carries the giant chain mace over the shoulder like a yoke. Poses are written in the hyena warrior's size (fig 'scale'); blows, hits and deaths come from him and are played heavier (fig 'slow')."""
import sys
from hyk import *
from scipy.interpolate import CubicSpline
import umotion; C = umotion.C
def heavy(name, k=FIG['slow']):
    fn, loop, meta = C[name]
    def f():
        p, e = fn(); n = len(p['hip']); m = round((n - 1) * k) + 1; x = np.linspace(0, n - 1, m); o = {}
        for a in POS + ROT:
            q = np.array(p[a], float)
            if a in ROT:
                for i in range(1, n):
                    if q[i] @ q[i - 1] < 0: q[i] = -q[i]
            y = CubicSpline(np.arange(n), q)(x); o[a] = y / np.linalg.norm(y, axis=1, keepdims=True) if a in ROT else y
        for a in ('fL', 'fR'): o[a][:, 2] = np.maximum(o[a][:, 2], 0)
        return o, ({**e, 'hit': e['hit'] - 1.5 / (m - 1)} if name == 'attack' else e)
    C[name] = (f, loop, {a: v * k if a == 'land' else v for a, v in meta.items()})
for _n in list(C):
    if _n.startswith(('attack', 'hit', 'block', 'death')): heavy(_n, FIG['slow'] if _n[0] in 'ad' else 1.1)
YOKE = dict(hR=(.40, -.10, .02), eR=(-.4, -1, -.7), ax=M((.76, -.62, .16)))
S1 = but(pose, hip=(.0, .02, -.06), hy=-4, hp=4, hr=2, cy=-4, cp=12, cr=3, head=(4, 8, -4), nk=(0, 12, -2), jaw=8, hL=(.18, .16, -.60), eL=(-1, .8, 0), sh=((.45, .1, -.88), (.88, 0, .45)), fL=(.16, .38, 0, 14, 0), fR=(.0, -.40, 0, -18, 0), **YOKE)
S2 = but(S1, hip=(.0, -.03, -.09), hr=-2, cy=6, cp=16, cr=-3, head=(-8, 6, 10)); S3 = but(S1, hip=(-.01, .02, -.05), cy=-8, cp=9, head=(8, 4, -8))
def old(p0, n, seed, s=1.):
    """long rattling breath, weight on the good leg, the skull tilts slowly like a bird's"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 43 + i, f); K = lambda a, i: ticks(n, a * s, seed * 29 + i, 26, 9); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 44))); p = hold(p0, n)
    p = shift(p, hip=col(L(.012, 1), L(.030, 2), .010 * b), hR=col(0, 0, .010 * b), hL=col(L(.03, 3), L(.02, 4), .012 * b), mis=col(4 + 4 * b, 0, 0)); return turn(p, hipR=roll(L(1.8, 5)), body=yaw(L(2., 6)) * pitch(L(1., 7) - 2.4 * b) * roll(L(1.6, 8)), head=yaw(K(7, 9)) * pitch(L(2, 10) + 1.5 * b) * roll(K(11, 11)))
def spin(p, a):
    """turns the whole body about its own standing point (degrees per picture)"""
    a = np.asarray(a, float); r = yaw(a); o = dict(p)
    for k in ('hipR', 'spR', 'chR', 'nkR', 'hdR'): o[k] = (r * Ro.from_quat(p[k])).as_quat()
    o['hip'] = r.apply(p['hip']); o['mis'] = p['mis'] + col(0, a, 0); return {**o, **{k: np.c_[r.apply(np.c_[p[k][:, :2], p[k][:, 2]]), p[k][:, 3] + a, p[k][:, 4]] for k in ('fL', 'fR')}}
@clip('idle', True)
def _(): return old(S1(), 127, 1), {}
@clip('idle2', True)
def _():   # sinks onto his free hand, scrapes the ground, smells what he found
    n = 151; a = S2(); b = S2(hip=(.06, .03, -.36), hy=6, hp=22, hr=4, cy=10, cp=54, cr=6, head=(6, 22, -10), nk=(8, 44, 0), jaw=10, hL=(.34, .06, -.60), eL=(-.6, 1, .2), sh=((.4, .0, -.92), (.92, 0, .4)), fL=(.26, .40, 0, 16, 0), fR=(-.14, -.42, 0, -22, 14)); c = over(b, hL=V(.50, -.04, -.36) * FIG['scale'], hdR=E(4, 40, 6), mis=V(4, 10, 0)); p = seq(n, (0, a), (14, a), (36, b), (74, b), (88, c), (108, c), (134, a), (150, a), lead=.7); d = old(a, n, 2, .5); t = np.arange(n); k = bump(n, 38, 42, 68, 73); w = np.sin((t - 38) * 2 * np.pi / 17); return turn(shift(p, hip=d['hip'] - a['hip'], hL=col(.09 * k * w, .02 * k * w, .03 * k * np.maximum(0, np.cos((t - 38) * 2 * np.pi / 17)))), body=yaw(3 * k * w), head=pitch(-3 * bump(n, 88, 92, 104, 108) * np.abs(np.sin(t * .6)))), {}
@clip('idle3', True)
def _():   # hears something that nobody else hears: the skull tips over to one side, then the other, the teeth click
    n = 131; y = curve(n, (0, 0), (18, 0), (30, 34), (58, 38), (70, -30), (96, -34), (112, 0), (130, 0)); c = sum(bump(n, i, i + 2, i + 3, i + 5) for i in (40, 46, 52, 80, 86)); return turn(shift(old(S3(), n, 3, .6), mis=col(18 * c, 0, 0)), body=roll(.12 * y) * pitch(5 * np.abs(y) / 38), head=roll(y) * yaw(-.5 * y)), {}
@clip('ready', True)
def _(): return old(G1(hip=(.02, 0, -.17), cp=22), 91, 4, .9), {}
@clip('ready2', True)
def _():   # lets the great ball go round, slowly, his whole body answers
    n = 91; p = old(G1(hR=(.42, -.36, .04), eR=(-.4, -1, -.3), ax=M((.50, -.55, .67)), cy=-16, cr=5), n, 5, .6); u = np.arange(n) / (n - 1) * 2 * np.pi * 3; return turn(shift(whirl(p, n, 3, .15), hip=col(-.03 * np.cos(u - .6), 0, -.02 * np.sin(u - .6))), body=roll(4 * np.sin(u - .3)) * pitch(3 * np.cos(u - .3)), head=pitch(-3 * np.cos(u - .3))), {}
@clip('ready3', True)
def _(): n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; return turn(shift(old(G2(), n, 6, .6), hip=col(0, .06 * np.sin(u), -.02 * np.cos(2 * u)), hL=col(.05 * np.cos(u), .08 * np.sin(u), .05 * np.sin(2 * u))), hipR=roll(-4 * np.sin(u)), body=roll(6 * np.sin(u - .5)), head=roll(-16 * np.sin(u - .9)) * yaw(8 * np.sin(u - .4))), {}
# ------------------------------------------------ going: limps on the right leg, the ball swings the yoke
@clip('walk', True)
def _():
    n = 39; p, v, u = go(S1(hip=(.04, 0, -.12), hy=0, hr=0, cy=0, cp=22, cr=0, head=(0, 8, 0), nk=(0, 16, 0), jaw=14), n, 1.5, .62, .12, .06, .30, (8, -14), strike=-6, off=36); p['fR'][:, 2] *= .5; p['fR'][:, 3] -= 6; k = np.maximum(0, np.cos(u + 1.2)); return turn(shift(tread(p, u, 2 * np.pi * .31, .055, .020, 7, 6, .5), hip=col(0, 0, -.035 * k)), body=roll(5 * k)), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.04, 0, -.21), hy=0, hp=8, hr=0, cy=-10, cp=30, cr=0, head=(0, 2, 0), jaw=22), 38, 1.4, .64, .10, .05, .34, (10, -14), strike=-4, off=32); return tread(p, u, 2 * np.pi * .32, .05, .018, 6, 5, .4), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(RUN(hip=(.08, 0, -.18), cp=38, **{**YOKE, 'hR': (.40, -.14, -.04)}, hL=(.28, .18, -.50), sh=((.6, 0, -.8), (.8, 0, .6))), 23, 4.7, .38, .24, .10, .26, (5, -7), strike=-4, off=50); return tread(p, u, 2 * np.pi * .19, .04, .055, 11, 6, .8), dict(speed=v)
@clip('run2', True)
def _(): p, v, u = go(RUN(hR=(.16, -.34, .34), eR=(-.2, -1, -.3), ax=M((.16, -.36, .92)), hL=(.34, .20, -.36), jaw=34, cy=-8), 23, 4.7, .38, .24, .10, .26, (5, -7), strike=-4, off=50); return whirl(tread(p, u, 2 * np.pi * .19, .04, .055, 8, 5, .5), 23, 1, .14, plane='xy'), dict(speed=v)
# ------------------------------------------------ magic
UP = dict(hR=(.14, -.30, .50), eR=(-.1, -1, 0), ax=M((.10, -.12, .98)))
@clip('cast')
def _():   # Q, a short swing over the head, after 0.4 s the ball flies out along a line; she stands against its pull and tears it back
    n = 62; s = G1(); a = pose(hip=(-.05, -.02, -.10), hy=-14, hp=0, cy=-28, cp=-4, cr=4, head=(-4, 0, -4), nk=(-10, 0, 0), jaw=20, hL=(.48, .10, -.06), eL=(-.4, 1, -.3), sh=((.9, 0, .3), (-.3, 0, .9)), **UP, **ST); h = pose(hip=(.22, .01, -.26), hy=14, hp=12, cy=30, cp=34, cr=-4, head=(2, 4, 2), nk=(12, 22, 0), jaw=38, hR=(.70, -.10, .06), eR=(-.2, -1, -.2), ax=M((.98, .04, -.04)), hL=(-.10, .42, -.30), eL=(-1, .6, 0), sh=((-.3, .5, -.8), (.8, 0, -.3)), **LF); b = REST(hip=(-.02, 0, -.20), cy=-16, cp=14, hR=(.24, -.34, -.10), eR=(-.8, -1, 0), ax=M((.96, -.06, .20)), **ST); p = seq(n, (0, s), (4, a), (7, a), (12, h), (24, h), (31, b), (36, b), (61, s), lead=.6); w = (np.arange(n) - 10) / 9 * 2 * np.pi * .9; k = bump(n, 1, 4, 7, 11); p = turn(shift(p, hR=col(.16 * k * np.cos(w), .16 * k * np.sin(w), 0), hip=col(-.03 * k * np.cos(w), -.03 * k * np.sin(w), 0)), body=roll(5 * k * np.sin(w)) * pitch(-5 * k * np.cos(w))); return step(step(p, 'L', 6, 12, .14), 'L', 26, 33, .08), dict(hit=12 / (n - 1), back=28 / (n - 1))
@clip('castw')
def _():   # W, a full turn on his feet, the ball mows everything round him
    n = 58; s = G1(); w = pose(hip=(-.02, -.03, -.20), hy=-26, hp=6, cy=-58, cp=16, cr=8, head=(-14, 6, -6), nk=(-34, 12, 0), jaw=16, hR=(.10, -.58, -.06), eR=(-.4, -.7, -.7), ax=M((-.50, -.86, .05)), hL=(.46, .10, -.24), eL=(-.4, 1, -.2), sh=((.9, .1, .1), (0, 0, 1)), fL=(.20, .40, 0, 14, 0), fR=(-.16, -.42, 0, -26, 0)); h = pose(hip=(.02, .02, -.24), hy=0, hp=6, cy=6, cp=18, cr=-8, head=(24, 8, 6), nk=(14, 14, 0), jaw=38, hR=(.40, -.62, -.10), eR=(-.3, -.7, -.7), ax=M((.60, -.80, .0)), hL=(-.12, .50, -.10), eL=(-.8, .7, 0), sh=((-.3, .8, -.2), (.2, 0, 1)), fL=(.20, .40, 0, 14, 0), fR=(-.16, -.42, 0, -26, 0)); p = seq(n, (0, s), (5, w), (6, w), (11, h), (30, h), (57, s), lead=.6); a = 360 * ease((np.arange(n) - 4) / 27.); p = spin(p, a)
    for q, i in (('L', 5), ('R', 11), ('L', 17), ('R', 23)): p = step(p, q, i, i + 7, .10)
    return step(p, 'L', 40, 52, .06), dict(hit=9 / (n - 1))
@clip('ult')
def _():   # R, three full turns with the ball flying flat round her (0.4, 0.8, 1.2 s after the start; the game plays everything after `hit` 1.15 times faster, so 14 pictures apart), the third throws her up, both fists and the ball break the ground (picture 55), a scream
    n = 98; s = G1(); LEGS = dict(fL=(.20, .40, 0, 14, 0), fR=(-.16, -.42, 0, -26, 0)); a = pose(hip=(-.02, -.03, -.22), hy=-26, hp=8, cy=-52, cp=18, cr=8, head=(-10, 6, -6), nk=(-30, 12, 0), jaw=20, hR=(.10, -.56, -.04), eR=(-.4, -.7, -.7), ax=M((-.50, -.86, .05)), hL=(.46, .10, -.20), eL=(-.4, 1, -.2), sh=((.9, .1, .1), (0, 0, 1)), **LEGS)
    o = pose(hip=(-.02, .04, -.20), hy=0, hp=2, cy=4, cp=8, cr=-14, head=(10, 0, 8), nk=(8, 4, 0), jaw=40, hR=(.34, -.66, .06), eR=(-.3, -.7, -.7), ax=M((.40, -.90, .12)), hL=(-.06, .56, .0), eL=(-.8, .7, 0), sh=((-.1, .9, 0), (.1, 0, 1)), **LEGS); c = over(o, hip=V(-.02, .02, -.34) * FIG['scale'])
    j = pose(hip=(.10, 0, .30), hp=-6, cy=-14, cp=-18, head=(0, 4, 0), nk=(0, -2, 0), jaw=40, hR=(.02, -.22, .58), eR=(-.1, -1, .1), ax=M((-.60, -.05, .80)), hL=(.30, .16, .52), eL=(-.1, 1, -.4), sh=((.5, .1, .85), (-.85, 0, .5)), fL=(.40, .32, .50, 6, 30), fR=(-.10, -.36, .46, -20, 46)); h = pose(hip=(.20, .0, -.44), hy=6, hp=20, cy=8, cp=56, cr=0, head=(2, 16, 0), nk=(4, 38, 0), jaw=28, hR=(.52, -.04, -.28), eR=(-.4, -1, .1), ax=M((.86, .02, -.50)), hL=(.44, .02, -.52), eL=(-.5, 1, .2), sh=((.4, 0, -.9), (.9, 0, .4)), fL=(.56, .40, 0, 10, 0), fR=(-.14, -.46, 0, -28, 30)); q = over(h, hdR=E(0, -22, 0), nkR=E(0, 14, 0), mis=V(40, 8, 0))
    p = seq(n, (0, s), (6, a), (12, o), (36, o), (41, c), (47, j), (55, h), (62, h), (67, q), (80, q), (97, s), lead=.6); t = np.arange(n); x = np.clip((t - 5) / 38., 0, 1); p = spin(p, 1080 * (x + .16 * np.sin(2 * np.pi * x) / -(2 * np.pi) * 2 * .9))
    for i in range(6): p = step(p, 'LR'[i % 2], 7 + 6 * i, 12 + 6 * i, .09)
    r = bump(n, 66, 69, 77, 82); return turn(shift(thud(p, 55, .08), hip=col(tremble(n, .006, 3) * r, 0, 0)), head=yaw(tremble(n, 4, 4) * r)), dict(hit=12 / (n - 1), every=14, blows=3, land=55)
# ------------------------------------------------ winning: an old dance, foot to foot
@clip('victory', True)
def _():
    n = 121; p = hold(S1(hip=(.0, 0, -.12), hy=0, hr=0, cy=0, cr=0, cp=14, jaw=22, hL=(.34, .30, .06), eL=(-.4, 1, -.5), sh=((.7, .3, .6), (-.6, 0, .7))), n); t = np.arange(n) / (n - 1); u = t * 2 * np.pi * 4; a = np.sin(u); L_, R_ = np.maximum(0, a) ** 1.5, np.maximum(0, -a) ** 1.5; p = shift(p, hip=col(0, -.08 * a, .05 * np.abs(a)), hL=col(.05 * np.cos(u), .05 * a, .10 * np.abs(a)), mis=col(12 * np.abs(a), 0, 0)); p['fL'] = p['fL'] + col(.06 * L_, 0, .24 * L_, 0, 26 * L_); p['fR'] = p['fR'] + col(.06 * R_, 0, .24 * R_, 0, 26 * R_); return turn(p, hipR=roll(-7 * a), body=roll(9 * np.sin(u - .35)) * yaw(10 * np.sin(u / 2)), head=roll(-14 * np.sin(u - .8)) * pitch(8 * np.cos(2 * u))), {}
@clip('panic', True)
def _():
    m = 21; q, v, u = go(RUN(hp=20, cp=50, hip=(.09, 0, -.20), head=(0, 6, 0), jaw=38, hR=(.10, -.38, -.28), eR=(-1, -.8, 0), ax=M((.30, -.80, .40)), hL=(.34, .14, -.52), sh=((.5, 0, -.85), (.85, 0, .5))), m, 5.2, .35, .28, .10, .28, (5, -7), strike=-4, off=52); q = tread(q, u, 2 * np.pi * .18, .04, .06, 13, 7, 1.1); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 16, 24, 46, 56); return turn(p, body=yaw(-20 * k), head=yaw(-46 * k)), dict(speed=v)
if __name__ == '__main__': write(sys.argv[1:])
