"""All movements of the Crypt Colossus.  FIG=col python colo.py [name ...] -> out/col.json + .bin
3.8 m of tomb stones. Nothing about him is quick: the hips start, the stones follow, and what moves cannot be stopped. Short legs, so he rolls from one foot to the other and every step shakes him. The column has grown into his right fist and works like a longer forearm; the left is a bare fist of stone."""
import sys
from base import *
import umotion
def sink(R, T, p, loop, weight):
    """he lies on his face: the back cloth sinks onto his hips and the backs of his legs instead of standing up"""
    if weight or loop: return
    from robes import minrot; from scipy.ndimage import gaussian_filter1d as gf; n = len(R); down = ease(np.clip((-R[:, I('chest'), 2, 0] - .45) / .4, 0, 1)); b = I('capeB'); e = V(*FIG['ends']['capeB']) - H('capeB'); L = np.linalg.norm(e); d = np.einsum('nij,j->ni', R[:, b], e) / L
    z = np.maximum((T[:, I('shinL'), 2] + T[:, I('shinR'), 2]) / 2 + .42, .1); w = np.minimum(d[:, 2], (z - T[:, b, 2]) / L); w = np.clip(d[:, 2] + (w - d[:, 2]) * down, -.98, .98); f = np.sqrt((1 - w ** 2) / np.maximum(d[:, 0] ** 2 + d[:, 1] ** 2, 1e-6)); t = np.stack([d[:, 0] * f, d[:, 1] * f, w], 1); t = nrm(gf(t, 1.5, axis=0, mode='nearest')) if n > 8 else t; R[:, b] = minrot(d, t) @ R[:, b]
umotion.EXTRA.append(sink)
fist = lambda d, u=(.7, 0, .7): (d, u); club = lambda d: (d, (0, -1, .01) if abs(d[1]) < .8 else (0, 0, 1))
FT = dict(fL=(.44, .64, 0, 10, 0), fR=(.10, -.68, 0, -14, 0)); HG = dict(hL=(.36, .16, -1.10), eL=(-1, .7, 0), sh=fist((.35, -.05, -.94)))
R1 = but(pose, hip=(0, .02, -.05), hy=-3, hp=1, hr=1, cy=-4, cp=2, cr=2, head=(2, 4, -4), nk=(0, 2, -2), jaw=3, hR=(.20, -.24, -1.42), eR=(-1, -.6, 0), ax=club((.72, .20, -.66)), fL=(.40, .62, 0, 6, 0), fR=(.26, -.64, 0, -10, 0), **HG)
R2 = but(R1, hip=(0, -.08, -.06), hr=-3, cr=-4, cy=3, head=(-4, 6, 6)); R3 = but(R1, hip=(.01, .07, -.05), hr=3, cr=4, cy=-8, cp=4, head=(6, 8, -6))
G1 = but(pose, hip=(.02, .02, -.17), hy=-8, hp=4, hr=1, cy=-16, cp=11, cr=3, head=(0, 6, -4), nk=(-6, 7, 0), jaw=14, hR=(.40, -.36, -1.10), eR=(-1, -.8, 0), ax=club((.90, .30, -.32)), hL=(.74, .10, -.62), eL=(-.8, 1, 0), sh=fist((.75, -.2, -.62)), **FT)
G2 = but(G1, hip=(.03, .08, -.20), cy=-20, cp=14, cr=0, hR=(.30, -.42, -1.14)); G3 = but(G1, hip=(.0, -.07, -.15), cy=-8, cp=8, cr=6, head=(-2, 4, -8))
def heavy(p0, n, seed, s=1.):
    """a tomb that breathes: very slow swell of the whole trunk, the hanging skull sways after it"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 23 + i, f); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 70))); p = hold(p0, n)
    p = shift(p, hip=col(L(.012, 1), L(.028, 2), .014 * b * s), hR=col(L(.012, 3), 0, .022 * b * s), hL=col(L(.03, 4), L(.02, 5), .022 * b * s), mis=col(3 + 3 * b, 0, 0))
    return turn(p, hipR=roll(L(1., 6)), body=yaw(L(1.4, 7)) * pitch(L(.7, 8) - 1.6 * b * s) * roll(L(1.2, 9)), head=yaw(L(4, 10)) * pitch(2 * b + L(1.5, 11)) * roll(L(3, 12)))
@clip('idle', True)
def _(): return heavy(R1(), 121, 1), {}
@clip('idle2', True)
def _():   # sets the broken end of the column on the ground and grinds it round while he looks along the row
    n = 161; a = R2(); d = R2(hip=(.05, -.10, -.12), cp=9, cy=-10, hR=(.46, -.12, -1.02), ax=club((.45, .10, -.89)), head=(-12, 12, 4), nk=(-6, 8, 2), jaw=8); p = seq(n, (0, a), (12, a), (40, d), (118, d), (146, a), (160, a), lead=.6); h = heavy(a, n, 2, .6); p = shift(p, hip=h['hip'] - a['hip']); k = bump(n, 44, 56, 104, 114); w = np.sin((np.arange(n) - 44) * .10); return turn(thud(shift(p, hR=col(.03 * k * w, .04 * k * np.cos(np.arange(n) * .1), 0)), 39, .012), head=yaw(18 * k * w)), {}
@clip('idle3', True)
def _():   # raises the left fist, opens his weight onto it and lets it fall again; dust would trickle out
    n = 131; a = R3(); u = R3(hip=(-.02, -.06, -.04), cy=-4, cp=-3, cr=-3, hL=(.86, .02, -.24), eL=(-.4, 1, -.5), sh=fist((.72, -.1, .68)), head=(16, 14, 6), nk=(10, 8, 2), jaw=6); p = seq(n, (0, a), (10, a), (40, u), (84, u), (100, over(a, hip=(.02, .08, -.09))), (112, a), (130, a), lead=.5); h = heavy(a, n, 3, .6); return turn(thud(shift(p, hip=h['hip'] - a['hip']), 99, .014), head=roll(10 * bump(n, 44, 56, 70, 82))), {}
@clip('ready', True)
def _(): return heavy(G1(), 91, 4, .9), {}
@clip('ready2', True)
def _():   # rocks from foot to foot, the column sways like a pendulum
    n = 97; p = heavy(G2(), n, 5, .6); w = np.sin(np.arange(n) / (n - 1) * 4 * np.pi); c = np.cos(np.arange(n) / (n - 1) * 4 * np.pi); return turn(shift(p, hip=col(0, .06 * w, -.02 * c), hR=col(.14 * c, .03 * w, -.02 * np.abs(c))), hipR=roll(-1.5 * w), body=roll(-3 * w) * yaw(3 * c), ax=pitch(-7 * c), head=roll(3 * w)), {}
@clip('ready3', True)
def _():   # beats the ground once with the end of the column: come
    n = 111; a = G3(); u = G3(hip=(-.03, -.04, -.10), cy=-20, cp=0, cr=6, hR=(.62, -.36, -.62), ax=club((.78, .24, .20)), jaw=24, head=(-2, -2, -4)); h = G3(hip=(.08, .02, -.26), cy=-10, cp=22, cr=2, hR=(.76, -.20, -1.02), ax=club((.68, .10, -.73)), jaw=10, head=(0, 14, 0)); p = seq(n, (0, a), (8, a), (30, u), (38, u), (45, h), (62, h), (92, a), (110, a), lead=.7); g = heavy(a, n, 6, .5); return thud(shift(p, hip=g['hip'] - a['hip']), 45, .035), {}
# ------------------------------------------------ going: every step a blow
def tread(p, u, a, sw, up, tw, rl, arm):
    q = np.cos(u - a); fall = np.exp(5 * (np.cos(2 * u - .25) - 1)); return turn(shift(p, hip=col(.02 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.) - .7 * up * fall), hR=col(-.24 * arm * np.cos(u), 0, .03 * np.cos(2 * u + .7) - .03 * fall), hL=col(.24 * arm * np.cos(u - .2), 0, .04 * np.cos(2 * u + .7) - .03 * fall), mis=col(4 * np.cos(2 * u + 1), 0, 0)), hipR=yaw(-tw * np.cos(u)) * roll(-.5 * rl * q), body=yaw(1.0 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .3)) * pitch(2.2 * np.cos(2 * u + .7) + 1.5 * fall), head=yaw(-.7 * tw * np.cos(u - .5)) * roll(1.5 * rl * np.cos(u - a - 1.)) * pitch(3.5 * np.cos(2 * u + 1.6)), ax=pitch(6 * arm * np.cos(u - .5)))
WK = dict(hy=0, hr=0, cy=0, cr=0)
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.03, 0, -.15), cp=7, head=(0, 6, 0), **WK), 41, 1.30, .64, .13, .26, .56, (6, -8), strike=-8, off=26); return tread(p, u, 2 * np.pi * .32, .13, .035, 7, 6, .8), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.04, 0, -.20), cp=13, head=(0, 6, 0), **WK), 39, 1.30, .64, .12, .26, .58, (6, -8), strike=-6, off=24); return tread(p, u, 2 * np.pi * .32, .11, .030, 6, 5, .4), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(R1(hip=(.10, 0, -.22), hp=6, cp=20, head=(0, 6, 0), nk=(0, 10, 0), jaw=16, hR=(.10, -.34, -1.24), hL=(.50, .22, -.86), sh=fist((.55, -.1, -.80)), **WK), 23, 3.4, .42, .22, .28, .52, (5, -6), strike=-6, off=38); return tread(p, u, 2 * np.pi * .21, .09, .065, 10, 7, 1.1), dict(speed=v)
@clip('run2', True)
def _(): p, v, u = go(G1(hip=(.10, 0, -.22), hp=6, cp=22, head=(0, 4, 0), nk=(0, 10, 0), jaw=22, hR=(-.10, -.52, -1.06), ax=club((-.05, -.42, -.90)), hL=(.78, .12, -.50), **WK), 23, 3.4, .42, .22, .28, .52, (5, -6), strike=-6, off=38); return tread(p, u, 2 * np.pi * .21, .09, .065, 9, 7, .6), dict(speed=v)
# ------------------------------------------------ blows
ST = dict(fL=(.44, .64, 0, 10, 0), fR=(.02, -.70, 0, -18, 0)); LF = dict(fL=(.72, .60, 0, 6, 0), fR=(.0, -.68, 0, -16, 22)); GL = dict(hL=(.30, .44, -.92), eL=(-1, .8, 0), sh=fist((.2, .3, -.9)))
def back(**k): return G1(**{**dict(hip=(.12, .02, -.22), cy=-4, cp=18, jaw=12, hR=(.56, -.30, -1.10), ax=club((.80, .20, -.55)), fL=(.72, .60, 0, 6, 0), fR=(.0, -.68, 0, -16, 6)), **k})
@clip('attack')
def _():   # the column from above: heaves it over the shoulder, then the whole tomb falls after it
    n = 62; s = G1(); w = pose(hip=(-.14, -.05, -.06), hy=-10, hp=-5, cy=-24, cp=-15, cr=8, head=(-4, -4, -6), nk=(-10, -8, -2), jaw=26, hR=(.16, -.34, .86), eR=(-.5, -1, .1), ax=club((-.62, .06, .78)), hL=(.84, .06, -.44), eL=(-.4, 1, 0), sh=fist((.88, -.1, -.4)), **ST); m = over(w, hR=(.95, -.12, .62), ax=axe((.45, .10, .88), (0, -1, 0)), chR=E(-4, 6, 2), spR=E(-2, 4, 1)); h = pose(hip=(.22, .02, -.36), hy=8, hp=14, cy=10, cp=34, cr=-3, head=(2, 20, 2), nk=(4, 26, 0), jaw=12, hR=(1.06, .12, -1.00), eR=(-.6, -1, .2), ax=club((.66, .04, -.75)), **LF, **GL); hh = over(h, hip=(.22, .02, -.40), hR=(1.02, .10, -1.04))
    p = seq(n, (0, s), (15, w), (20, w), (24, m), (27, h), (31, hh), (40, hh), (50, back()), (61, s), lead=.9); p = step(step(p, 'L', 20, 27, .20), 'L', 51, 60, .08); return thud(p, 27, .07), dict(hit=27 / (n - 1))
@clip('attack2')
def _():   # mows from right to left, knee high, the trunk is dragged round
    n = 62; s = G1(); w = pose(hip=(-.06, -.12, -.20), hy=-24, hp=4, cy=-58, cp=9, cr=8, head=(-10, 6, -8), nk=(-34, 8, 0), jaw=12, hR=(-.10, -.74, -.78), eR=(-1, -.5, -.3), ax=club((-.45, -.78, -.42)), hL=(.86, -.06, -.50), sh=fist((.85, -.3, -.4)), **ST); m = pose(hip=(.14, .0, -.27), hy=2, hp=8, cy=-2, cp=20, cr=2, head=(2, 8, 0), jaw=24, hR=(1.10, -.40, -.62), eR=(-.5, -1, -.4), ax=club((.93, -.10, -.34)), fL=(.60, .62, 0, 10, 0), fR=(.02, -.70, 0, -12, 12), **GL); e = pose(hip=(.14, .12, -.24), hy=26, hp=7, cy=56, cp=16, cr=-8, head=(32, 8, 8), nk=(44, 12, 0), jaw=18, hR=(.98, .30, -.66), eR=(-.2, -1, -.4), ax=club((.55, .80, -.22)), fL=(.60, .62, 0, 16, 0), fR=(.02, -.70, 0, 4, 34), hL=(-.10, .60, -.86), eL=(-1, .4, 0), sh=fist((-.2, .4, -.88)))
    p = seq(n, (0, s), (14, w), (19, w), (25, m), (30, e), (38, e), (49, back(cy=18, hy=10, fL=(.60, .62, 0, 10, 0), hR=(.70, -.10, -1.0), ax=club((.8, .4, -.4)))), (61, s), lead=.9); return step(step(p, 'L', 17, 24, .12), 'L', 50, 60, .08), dict(hit=25 / (n - 1))
@clip('attack3')
def _():   # the same way back, rising, backhand
    n = 62; s = G1(); w = pose(hip=(.04, .12, -.24), hy=20, hp=8, cy=46, cp=18, cr=-8, head=(24, 8, 8), nk=(34, 12, 0), jaw=12, hR=(.96, .34, -.80), eR=(-.2, -1, -.3), ax=club((.50, .76, -.42)), hL=(.0, .56, -.90), eL=(-1, .4, 0), sh=fist((-.1, .4, -.9)), **ST); m = pose(hip=(.12, .0, -.20), hy=-2, hp=4, cy=-2, cp=8, head=(0, 6, 0), jaw=26, hR=(1.22, -.36, -.40), eR=(-.4, -1, -.4), ax=club((.96, .18, -.10)), fL=(.60, .62, 0, 6, 0), fR=(.02, -.70, 0, -20, 8), **GL); e = pose(hip=(.04, -.12, -.15), hy=-24, hp=0, cy=-54, cp=-2, cr=10, head=(-34, 2, -10), nk=(-44, 0, 0), jaw=20, hR=(.62, -.86, .10), eR=(-.6, -.6, -.8), ax=club((.10, -.86, .50)), hL=(.76, .20, -.60), sh=fist((.8, .1, -.6)), fL=(.60, .62, 0, -4, 0), fR=(.02, -.70, 0, -30, 0))
    p = seq(n, (0, s), (13, w), (19, w), (25, m), (30, e), (38, e), (49, back(cy=-20, hy=-8, fL=(.60, .62, 0, 6, 0), hR=(.40, -.50, -.90), ax=club((.7, -.2, -.3)))), (61, s), lead=.9); return step(step(p, 'L', 17, 24, .12), 'L', 50, 60, .08), dict(hit=25 / (n - 1))
@clip('attack4')
def _():   # the bare fist: a hammer of stone from above, the right side swings back
    n = 58; s = G1(); w = pose(hip=(-.12, .08, -.08), hy=16, hp=-4, cy=32, cp=-12, cr=-9, head=(10, -2, 6), nk=(18, -6, 0), jaw=26, hR=(.60, -.30, -.98), ax=club((.85, .3, -.4)), hL=(.10, .30, .92), eL=(-.5, 1, .1), sh=fist((-.35, -.1, .93), (.9, 0, .4)), **ST); m = over(w, hL=(.84, .12, .72), sh=shield((.6, -.1, .8), (-.8, 0, .6)), chR=E(6, 4, -2), spR=E(4, 2, -1)); h = pose(hip=(.24, -.04, -.38), hy=-14, hp=16, cy=-26, cp=42, cr=4, head=(-6, 24, -2), nk=(-14, 32, 0), jaw=12, hR=(-.24, -.60, -1.06), eR=(-1, -.6, 0), ax=club((.05, -.40, -.90)), hL=(1.02, -.10, -.66), eL=(-.5, 1, 0), sh=fist((.55, -.1, -.83)), **LF)
    p = seq(n, (0, s), (13, w), (18, w), (21, m), (24, h), (34, h), (45, back()), (57, s), lead=.8); p = step(step(p, 'L', 17, 24, .18), 'L', 47, 56, .08); return thud(p, 24, .06), dict(hit=24 / (n - 1))
@clip('attack5')
def _():   # tramples: hauls the right leg up and drives it down in front of him
    n = 58; s = G1(); w = pose(hip=(-.04, .30, -.05), hy=6, hp=-4, hr=-8, cy=10, cp=-4, cr=-12, head=(4, 16, 6), nk=(6, 6, 0), jaw=22, hR=(.36, -.60, -.96), eR=(-1, -.8, 0), ax=club((.70, -.40, -.55)), hL=(.56, .50, -.72), sh=fist((.6, .4, -.66)), fL=(.36, .60, 0, 14, 0), fR=(.62, -.46, .52, -6, -14)); h = pose(hip=(.36, -.14, -.30), hy=18, hp=10, hr=3, cy=20, cp=26, cr=6, head=(6, 26, -2), nk=(12, 24, 0), jaw=12, hR=(.0, -.56, -1.10), eR=(-1, -.6, 0), ax=club((.35, -.40, -.84)), hL=(.66, .40, -.76), sh=fist((.6, .3, -.72)), fL=(.36, .60, 0, 14, 18), fR=(.90, -.50, 0, -4, 0))
    p = seq(n, (0, s), (15, w), (20, w), (24, h), (34, h), (46, G1(hip=(.12, -.02, -.20), fL=(.36, .60, 0, 14, 0), fR=(.90, -.50, 0, -4, 0))), (57, s), lead=.6); p = step(step(p, 'R', 44, 53, .14), 'L', 50, 57, .06); return thud(p, 24, .07), dict(hit=24 / (n - 1))
@clip('attack6')
def _():   # both arms at once: the tomb slab falls shut
    n = 68; s = G1(); w = pose(hip=(-.14, 0, -.03), hy=0, hp=-6, cy=-4, cp=-19, cr=0, head=(0, -10, 0), nk=(0, -12, 0), jaw=34, hR=(.22, -.10, .92), eR=(-.3, -1, .1), ax=club((-.50, .22, .84)), hL=(.26, -.06, .90), eL=(-.3, 1, .1), sh=fist((-.3, -.15, .94), (.94, 0, .3)), **ST); m = over(w, hR=(.98, .10, .56), ax=axe((.55, .12, .83), (0, -1, 0)), hL=(.86, -.16, .56), sh=shield((.6, -.1, .8), (-.8, 0, .6)), chR=E(-2, 8, 0), spR=E(-1, 5, 0)); h = pose(hip=(.24, 0, -.46), hy=0, hp=20, cy=0, cp=46, cr=0, head=(0, 28, 0), nk=(0, 36, 0), jaw=12, hR=(1.06, .16, -.86), eR=(-.5, -1, .2), ax=club((.68, .10, -.73)), hL=(.92, -.12, -.76), eL=(-.5, 1, 0), sh=fist((.6, -.1, -.8)), **LF)
    p = seq(n, (0, s), (17, w), (24, w), (28, m), (31, h), (44, h), (55, back(hip=(.12, .02, -.26))), (67, s), lead=.8); p = step(step(p, 'L', 23, 31, .22), 'L', 57, 66, .08); return thud(p, 31, .09), dict(hit=31 / (n - 1))
# ------------------------------------------------ being hit: he hardly answers
@clip('hit1')
def _(): return jolt(G1(), 14, (-.03, .01, -.015), -5, -3, 3, -9, f=2.2, jaw=10), {}
@clip('hit2')
def _(): return jolt(G1(), 14, (-.015, -.035, -.02), 5, 3, -4, 9, f=2.2, jaw=10), {}
@clip('hithard')
def _():
    n = 38; F = dict(fL=(.26, .66, 0, 10, 0), fR=(-.26, -.70, 0, -20, 0)); b = pose(hip=(-.24, -.05, -.18), hy=-10, hp=-6, cy=-24, cp=-13, cr=8, head=(-16, -12, 10), nk=(-20, -12, 4), jaw=30, hR=(.30, -.74, -.92), ax=club((.50, -.62, -.50)), hL=(.62, .60, -.48), eL=(-.4, .8, -.4), sh=fist((.6, .6, -.4)), **F); p = seq(n, (0, G1()), (6, b), (13, b), (25, G1(hip=(-.14, 0, -.26), cp=20, head=(4, 14, -6), **F)), (37, G1()), lead=.5); return thud(step(step(p, 'R', 0, 7, .08, 6), 'L', 26, 36, .08), 7, .02), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.03, 0, -.20), cy=-6, cp=9, cr=0, head=(0, 10, 0), hR=(.94, .04, -.52), eR=(-.4, -1, 0), ax=club((.10, .92, .36)), hL=(.70, .20, -.60)), 17, 10, -.03, -3, -3), {}    # the column across
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.03, .02, -.20), hy=-16, cy=-36, cp=13, cr=6, head=(-10, 14, -4), hL=(.72, -.10, -.04), eL=(-.3, 1, -.6), sh=fist((.15, -.35, .92), (.9, 0, -.2))), 17, 10, -.03, 5, -2), {}   # behind the forearm of stone
# ------------------------------------------------ dying: a building comes down
KN2 = dict(fL=(-.42, .56, .03, 4, 80), fR=(-.46, -.58, .03, -6, 80))
@clip('death', land=43 / FPS)
def _():   # the legs give way, he comes down on his knees, holds for a moment, then falls on his face like a wall
    n = 92; a = pose(hip=(-.02, .06, -.22), hp=2, cy=-6, cp=6, cr=8, head=(4, 20, -12), nk=(0, 14, -6), jaw=26, hR=(.30, -.40, -1.20), ax=club((.6, 0, -.8)), hL=(.50, .30, -.86), sh=fist((.4, .2, -.88)), fL=(.40, .62, 0, 6, 0), fR=(.0, -.66, 0, -10, 24)); b = pose(hip=(.10, 0, -.72), hp=6, cy=-4, cp=16, cr=3, head=(4, 28, -6), nk=(2, 24, -2), jaw=20, hR=(.62, -.26, -.86), ax=club((.86, .1, -.42)), hL=(.74, .20, -.66), sh=fist((.7, .1, -.7)), **KN2)
    f = pose(hip=(.70, .02, -.84), hp=74, cp=82, cr=2, head=(10, 62, 10), nk=(6, 72, 4), jaw=10, cf=1, hR=(.30, -.60, .90), eR=(-.2, -1, 0), ax=((.3, -.35, .88), (0, 1, .4)), hL=(.26, .62, .55), eL=(-.2, 1, 0), sh=fist((.2, .5, .8), (.9, 0, -.3)), fL=(-.70, .56, .05, 4, 84), fR=(-.74, -.58, .05, -6, 84)); g = settle(f, 'death', 2., 200)
    p = seq(n, (0, G1()), (8, a), (13, a), (21, b), (31, b), (37, over(b, chR=E(-2, 34, 3), hip=(.26, 0, -.72), hipR=E(0, 26, 0))), (43, g), (91, g), lead=.4); return thud(thud(p, 21, .04), 43, .05), {}
@clip('death2', land=38 / FPS)
def _():   # tips backwards like a gate torn from its hinges
    n = 84; a = pose(hip=(-.20, 0, -.10), hy=-4, hp=-8, cy=-10, cp=-16, cr=4, head=(-4, -14, 6), nk=(-6, -14, 2), jaw=36, hR=(.60, -.50, -.50), eR=(-.4, -1, 0), ax=club((.72, -.20, .30)), hL=(.72, .40, -.20), eL=(-.3, 1, 0), sh=fist((.7, .3, .5)), fL=(.44, .64, 0, 10, -8), fR=(.10, -.68, 0, -14, -8))
    f = pose(hip=(-1.05, 0, -.72), hp=-84, cp=-86, cr=2, head=(0, -72, 8), nk=(0, -80, 4), jaw=26, cf=1, hR=(.20, -.86, .40), eR=(.0, -1, -.3), ax=((.10, -.90, .30), (0, 0, 1)), hL=(.30, .80, .30), eL=(.0, 1, -.3), sh=fist((.2, .8, .4), (.9, 0, -.2)), fL=(.36, .66, .28, 14, -58), fR=(.30, -.70, .28, -16, -58)); g = settle(f, 'death2', 2., 200)
    p = seq(n, (0, G1()), (9, a), (18, over(a, hip=(-.30, 0, -.12), chR=E(-8, -24, 3))), (29, over(a, hip=(-.70, 0, -.34), hipR=E(-2, -46, 0), chR=E(-4, -54, 2), spR=E(-3, -50, 1))), (38, g), (83, g), lead=.3); return thud(p, 38, .06), {}
@clip('death3', land=42 / FPS)
def _():   # one knee breaks, he props himself on the column, it slips, he turns round it and falls on his shoulder
    n = 90; a = pose(hip=(.04, -.16, -.40), hy=-6, hp=6, hr=8, cy=-10, cp=16, cr=16, head=(-2, 22, 4), nk=(-4, 18, 6), jaw=24, hR=(.62, -.30, -.96), ax=club((.45, -.10, -.88)), hL=(.60, .30, -.60), sh=fist((.6, .3, -.7)), fL=(.44, .64, 0, 10, 0), fR=(-.34, -.62, .03, -8, 74))
    f = pose(hip=(.30, -.30, -.86), hy=30, hp=60, hr=10, cy=42, cp=80, cr=16, head=(60, 60, 30), nk=(50, 70, 24), jaw=20, cf=1, hR=(.40, -.40, 1.0), eR=(-.2, -1, 0), ax=((.3, .1, .92), (0, 1, 0)), hL=(-.30, .70, -.50), eL=(-.4, 1, 0), sh=fist((-.4, .6, -.6), (.6, .6, 0)), fL=(-.20, .70, .05, 30, 80), fR=(-.72, -.30, .05, 20, 84)); g = settle(f, 'death3', 2., 200)
    p = seq(n, (0, G1()), (11, a), (24, a), (32, over(a, hip=(.10, -.26, -.62), chR=E(14, 38, 18), hipR=E(8, 20, 10), hdR=E(14, 40, 20), hR=(.90, -.20, -.70), ax=axe(*club((.85, .1, -.4))))), (42, g), (89, g), lead=.4); return thud(thud(p, 11, .03), 42, .05), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # column and fist to the sky, the skull roars
    n = 131; r = R1(); u = pose(hip=(-.04, 0, -.04), hp=-3, cp=-15, cy=-2, head=(0, -16, 0), nk=(0, -13, 0), jaw=36, hR=(.30, -.56, .92), eR=(-.2, -1, -.1), ax=club((.12, -.10, .98)), hL=(.30, .46, .84), eL=(-.2, 1, -.2), sh=fist((.1, .1, 1), (1, 0, 0)), fL=(.40, .64, 0, 10, 0), fR=(.26, -.66, 0, -12, 0)); p = seq(n, (0, r), (8, r), (28, u), (98, u), (120, r), (130, r), lead=.7); t = np.arange(n); k = bump(n, 32, 44, 84, 96); w = (t - 30) / 26 * 2 * np.pi; return turn(shift(p, hip=col(0, .05 * k * np.sin(w), 0), hR=col(0, 0, .06 * k * np.sin(w)), hL=col(0, 0, -.06 * k * np.sin(w)), mis=col(3 * k * np.sin(t * 1.1), 0, 0)), body=roll(-3 * k * np.sin(w - .4)), head=yaw(9 * k * np.sin(t * .08))), {}
@clip('victory2', True)
def _():   # beats fist against his coffin door, twice, and nods with the skull
    n = 131; r = R1(); a = R1(cp=-4, hL=(.86, .10, -.52), eL=(-.3, 1, -.3), sh=fist((.35, -.72, -.55)), head=(0, -4, 0), jaw=20); b = R1(cp=4, hL=(.76, -.34, -.92), eL=(-.3, 1, -.3), sh=fist((.05, -.86, -.45)), head=(0, 10, 0), jaw=8); p = seq(n, (0, r), (8, r), (26, a), (33, b), (38, b), (52, a), (59, b), (64, b), (84, R1(hip=(.0, .0, -.08), cp=8, head=(0, 16, 0))), (100, R1(cp=0, head=(0, -8, 0), jaw=20)), (122, r), (130, r), lead=.4); return thud(thud(p, 33, .016), 59, .016), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 121; k = bump(n, 30, 42, 84, 100); p = heavy(over(R1(), chR=E(-4, -5, 3), hdR=E(2, -16, -4), nkR=E(0, -10, -2)), n, 41, .8); return turn(shift(p, hip=col(-.05 * k, 0, -.03 * k), hL=col(.20 * k, .08 * k, .26 * k), mis=col(16 * k, 0, 0)), body=pitch(-4 * k)), {}
@clip('panic', True)
def _():
    m = 21; q, v, u = go(G1(hip=(.12, 0, -.22), hp=8, cp=23, head=(0, 2, 0), nk=(0, 10, 0), jaw=32, hR=(.0, -.56, -1.0), ax=club((.30, -.50, -.80)), hL=(.66, .44, -.50), eL=(-1, .8, 0), sh=fist((.6, .4, -.6)), **WK), m, 4.0, .38, .24, .28, .50, (5, -6), strike=-6, off=42); q = tread(q, u, 2 * np.pi * .19, .08, .07, 11, 8, 1.2); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 18, 36, 44); return turn(p, body=yaw(-14 * k), head=yaw(-22 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(.06, 0, -.42), hy=0, hp=12, cy=0, cp=26, cr=0, head=(0, 22, 0), nk=(0, 24, 0), hR=(.84, -.16, -.84), eR=(-.6, -1, 0), ax=club((.55, .06, -.83)), hL=(.90, -.06, -.50), eL=(-.3, 1, 0), sh=fist((.7, -.4, -.5)), fL=(.62, .66, 0, 8, 0), fR=(-.16, -.70, 0, -18, 14)), n); return turn(shift(p, hip=col(t(.007, 1), t(.007, 2), t(.004, 3)), mis=col(6 + np.abs(t(4, 6)), 0, 0)), body=pitch(t(.8, 7)), head=roll(t(1.8, 8))), {}
LO = pose(hip=(0, 0, -.14), cp=6, hR=(.30, -.90, -.10), eR=(-.5, -1, -.2), ax=club((.5, -.7, .2)), hL=(.40, .80, -.10), eL=(-.5, 1, -.2), sh=fist((.4, .7, -.2)), jaw=26, fL=(.36, .62, .30, 8, 26), fR=(.16, -.66, .34, -12, 28))
@clip('swept', True)
def _(): return loose(LO, 71, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 81, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
