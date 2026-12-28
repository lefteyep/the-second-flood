"""All movements of the orc axe thrower.  FIG=axt python axt.py [name ...] -> out/axt.json + .bin
Lean, long-armed, always on the jump: a hunter who plays with his axes. The throw comes from the feet: hips open first, the chest snaps, the long arm cracks last like a whip. Then he reaches over the shoulder into the rack for the next one.
The axe in the hand is the joint itemR. From the picture after the throw until the hand is at the rack it waits under the ground (away), the game shows the flying one. In idle3 it really flies (toss)."""
import sys
from base import *
from scipy.ndimage import gaussian_filter1d
import umotion
def hem(R, T, p, loop, weight):
    """the ragged cloth between the legs: swings towards the knee that is in front, a little late, and never hangs quite still"""
    n = len(R); h = R[:, I('hips')]; d = np.einsum('nji,nj->ni', h, T[:, I('shinL')] - T[:, I('shinR')])[:, 0]; g = lambda x: gaussian_filter1d(x, 2., mode='wrap' if loop else 'nearest') if n > 8 else x; d = g(np.clip(d / .35, -1, 1)); d = np.roll(d[:-1], 3) if loop and n > 8 else d; d = np.r_[d, d[:1]] if len(d) < n else d
    up = np.clip((h[:, 2, 2] - .4) / .3, 0, 1); w = noise(n, 1., 77, (1, 2, 3)) if loop and n > 8 else np.zeros(n); w2 = noise(n, 1., 78, (1, 2)) if loop and n > 8 else np.zeros(n)
    for b, k in (('skirtF', 1.), ('skirtB', -.6)): R[:, I(b)] = h @ (roll(up * (13 * k * d + 3.5 * w)) * pitch(up * (-k * (5 + 4 * np.abs(d)) + 3 * w2))).as_matrix() @ np.swapaxes(h, 1, 2) @ R[:, I(b)]
umotion.EXTRA.append(hem)
A = lambda d, e=(0, 0, -1): (d, e); C = lambda d, u=(1, 0, .3): (d, u)
FT = dict(fL=(.34, .32, 0, 14, 0), fR=(-.16, -.36, 0, -34, 4)); LF = dict(fL=(.50, .30, 0, 8, 0), fR=(-.24, -.36, 0, -30, 40))
N1 = but(pose, hip=(.0, .0, .05), hy=4, hp=-4, cy=5, cp=-10, head=(0, -6, 0), nk=(0, -8, 0), jaw=8, hR=(.20, -.50, -.34), eR=(-.5, -1, -.4), ax=A((.30, -.80, .52), (.95, .28, -.12)), hL=(.22, .20, -.82), eL=(-.8, .8, 0), sh=C((.25, .10, -.95)), fL=(.18, .31, 0, 8, 0), fR=(.02, -.33, 0, -14, 0))
N2 = but(N1, hip=(.01, -.04, .04), hr=3, cy=-8, cr=-4, head=(-4, -4, 6), hR=(.26, -.46, -.26), ax=A((.40, -.74, .54), (.90, .38, -.14)), hL=(.10, .26, -.80)); N3 = but(N1, hip=(-.01, .03, .07), cy=10, cp=-16, head=(4, -4, -4))
W1 = but(pose, hip=(.03, .0, .0), hy=-16, hp=0, cy=-30, cp=-6, cr=2, head=(0, -2, -4), nk=(-10, -4, 0), jaw=16, hR=(.04, -.52, -.12), eR=(-.7, -1, -.4), ax=A((.12, -.80, .58), (.98, .15, -.02)), hL=(.52, .16, -.50), eL=(-.5, 1, -.2), sh=C((.80, .05, -.40), (.3, 0, 1)), **FT)
W2 = but(W1, hip=(.05, .03, -.06), cy=-18, cp=4, head=(-4, 2, 6), jaw=24, hR=(.20, -.50, -.28), ax=A((.40, -.74, .54), (.90, .38, -.14))); W3 = but(W1, hip=(.0, -.03, .03), cy=-38, cp=-12, head=(6, -4, -8), jaw=8)
def spry(p0, n, seed, s=1.):
    """springs on his toes, quick breath in the thin ribs, the head darts after every movement, the free fingers never rest"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 41 + i, f); K = lambda a, i, e=17: ticks(n, a * s, seed * 23 + i, e); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 24))); p = hold(p0, n)
    p = shift(p, hip=col(L(.014, 1), L(.026, 2), L(.010, 3) + .007 * b), hR=col(L(.022, 4), L(.018, 5), .008 * b + L(.012, 6)), hL=col(L(.03, 7), L(.026, 8), .010 * b + L(.016, 9)), mis=col(3 * b + 3, 0, 0))
    p = turn(p, hipR=roll(L(2, 10)) * yaw(L(2, 11)), body=yaw(L(3, 12)) * pitch(L(1.6, 13) - 1.8 * b) * roll(L(2, 14)), head=yaw(K(11, 15)) * pitch(L(2.6, 16) + b) * roll(K(6, 17, 23)), sh=pitch(L(8, 18, (2, 3))) * roll(L(8, 19, (1, 3)))); p['ax'] = (Ro.from_quat(p['ax']) * pitch(L(6, 20)) * yaw(L(3, 21))).as_quat(); return p
@clip('idle', True)
def _(): return spry(N1(), 91, 1), {}
@clip('idle2', True)
def _():   # shades his eyes with the free hand and searches the horizon
    n = 131; k = bump(n, 12, 28, 92, 110); a = N2(); b = N2(hip=(.02, 0, .13), hp=-6, cp=-24, cy=0, cr=0, head=(0, -6, 0), nk=(0, -14, 0), hL=(.36, -.06, .20), eL=(-.1, 1, -.1), sh=C((.30, -.94, .10), (.4, .1, .9))); p = blend(spry(a, n, 2, .8), spry(b, n, 2, .6), k); y = curve(n, (0, 0), (28, 0), (42, 30), (56, 30), (72, -28), (86, -28), (100, 0), (130, 0)); return turn(p, body=yaw(.3 * y), head=yaw(y)), {}
@clip('idle3', True)
def _():   # tosses the axe up, lets it turn once in the air and catches it by the haft; nods
    n = 101; r = N3(); d = N3(hip=(0, 0, .0), hR=(.36, -.16, -.62), eR=(-.8, -.8, -.1), ax=A((.75, -.05, .62), (.6, 0, -.78))); u = N3(hip=(0, 0, .11), cp=-20, hR=(.46, -.10, -.22), eR=(-.6, -1, -.2), ax=A((.55, 0, .82), (.8, 0, -.55)), head=(-6, -16, 0), nk=(-2, -12, 0)); c = N3(hip=(0, 0, .03), hR=(.42, -.12, -.42), eR=(-.7, -.9, -.1), ax=A((.75, 0, .66), (.66, 0, -.75)), head=(-6, 0, 0))
    p = seq(n, (0, r), (14, r), (26, d), (32, u), (44, u), (50, c), (55, d), (74, r), (100, r), lead=.4); q = spry(r, n, 3, .6); h = hold(r, n); p = shift(p, hip=q['hip'] - h['hip'], hL=q['hL'] - h['hL'], mis=col(14 * bump(n, 28, 34, 44, 60), 0, 0)); return turn(p, head=pitch(-14 * bump(n, 33, 38, 42, 47) + 7 * bump(n, 58, 62, 64, 70))), dict(toss=33, catch=49)
@clip('ready', True)
def _(): return spry(W1(), 69, 4), {}
@clip('ready2', True)
def _():   # hops from foot to foot, weighs the axe
    n = 81; u = np.arange(n) / (n - 1) * 2 * np.pi * 2; p = spry(W2(), n, 5, .6); a = np.sin(u); hop = np.abs(np.cos(u)); p = shift(p, hip=col(0, .06 * a, .035 * hop), hR=col(.05 * np.sin(2 * u), 0, .05 * np.cos(2 * u))); f = p['fL'].copy(); f[:, 2] += .07 * np.maximum(0, -a) ** 2; f[:, 4] += 16 * np.maximum(0, -a); p['fL'] = f; f = p['fR'].copy(); f[:, 2] += .07 * np.maximum(0, a) ** 2; f[:, 4] += 16 * np.maximum(0, a); p['fR'] = f; return turn(p, hipR=roll(-4 * a), body=roll(-5 * a), head=roll(6 * a)), {}
@clip('ready3', True)
def _():   # takes aim along the outstretched left arm, hisses
    n = 101; k = bump(n, 14, 28, 66, 84); a = W3(); b = W3(hip=(-.05, 0, .06), hy=-30, cy=-62, cp=-16, head=(0, 0, -6), nk=(-20, -6, 0), jaw=30, hR=(-.20, -.40, .06), eR=(-.5, -.9, -.3), ax=A((-.3, -.1, .95), (.95, 0, .3)), hL=(.62, .62, -.06), eL=(-.3, .8, -.6), sh=C((.70, .70, .0), (0, 0, 1))); p = blend(spry(a, n, 6, .8), spry(b, n, 6, .4), k); return turn(p, head=roll(4 * k * np.sin(np.arange(n) * .3))), {}
# ------------------------------------------------ going: long springy strides
def tread(p, u, a, sw, up, tw, rl, arm): q = np.cos(u - a); return turn(shift(p, hip=col(.012 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-.20 * arm * np.cos(u), 0, .05 * arm * np.cos(2 * u + .7)), hL=col(.24 * arm * np.cos(u - .2), 0, .06 * arm * (1 + np.cos(u - .4)))), hipR=yaw(-tw * np.cos(u)) * roll(-.5 * rl * q), body=yaw(1.1 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(3 * np.cos(2 * u + .7)), head=yaw(-.7 * tw * np.cos(u - .5)) * roll(1.2 * rl * np.cos(u - a - 1.)) * pitch(4 * np.cos(2 * u + 1.8)))
@clip('walk', True)
def _(): p, v, u = go(N1(hip=(.05, 0, .02), hy=0, hp=2, cy=0, cp=0, head=(0, -4, 0), hR=(.16, -.50, -.34), hL=(.14, .22, -.76)), 32, 1.5, .60, .13, .05, .22, (6, -8), strike=-10, off=42); p = tread(p, u, 2 * np.pi * .30, .04, .022, 9, 5, 1); return shift(p, hR=col(.12 * np.cos(u), 0, 0)), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(W1(hip=(.05, 0, -.03), hy=-6, cy=-20, cp=4, jaw=20), 30, 1.35, .62, .10, .05, .25, (10, -14), strike=-6, off=36); return tread(p, u, 2 * np.pi * .31, .035, .018, 7, 4, .35), dict(speed=v)
RUN = but(pose, hip=(.10, 0, .02), hp=10, cp=12, head=(0, -4, 0), nk=(0, 2, 0), jaw=18, hR=(.02, -.30, -.52), eR=(-1, -.7, .1), ax=A((.75, -.25, .50), (.5, 0, -.8)), hL=(.10, .28, -.56), eL=(-1, .7, .1), sh=C((.75, .10, -.6)))
@clip('run', True)
def _(): p, v, u = go(RUN(), 20, 4.4, .34, .26, .09, .17, (4, -5), strike=-8, off=58); return tread(p, u, 2 * np.pi * .17, .028, .055, 13, 5, 1.5), dict(speed=v)
@clip('run2', True)
def _(): p, v, u = go(RUN(hR=(-.14, -.46, .02), eR=(-.6, -.8, -.4), ax=A((-.1, -.2, .97), (.97, 0, .1)), hL=(.44, .22, -.34), cy=-14, jaw=30), 20, 4.4, .34, .26, .09, .17, (4, -5), strike=-8, off=58); return tread(p, u, 2 * np.pi * .17, .028, .055, 11, 5, .6), dict(speed=v)   # already cocked for the throw
# ------------------------------------------------ throws: feet, hips, chest, arm, axe; then over the shoulder into the rack
RACK = dict(hR=(-.10, -.20, .42), eR=(-.1, -1, .5), ax=A((-.30, .0, .95), (.95, 0, .3)))
def reach(k=1, **q): return pose(**{**dict(hip=(.06, .0, .02), hy=-10, hp=0, cy=-22 * k, cp=-6, cr=8, head=(4, -2, -10), nk=(-4, -4, 0), jaw=14, hL=(.42, .22, -.56), eL=(-.5, 1, -.2), sh=C((.70, .1, -.6)), fL=(.44, .31, 0, 10, 0), fR=(-.18, -.36, 0, -32, 16), **RACK), **q})
def throw(name, n, r, g, *kv, st=None, lead=.9):
    """r: the axe leaves the hand, g: the next one is drawn"""
    p = seq(n, *kv, lead=lead)
    if st: p = step(p, *st)
    return step(p, 'L', g + 4, n - 3, .06), dict(hit=r / (n - 1), release=r / (n - 1), draw=g / (n - 1))
@clip('attack')
def _():   # overhand, a long step and the arm comes over like a whip
    n = 50; s = W1(); w = pose(hip=(-.12, -.03, .10), hy=-40, hp=-8, cy=-74, cp=-26, cr=12, head=(0, 0, -6), nk=(-30, -8, 0), jaw=12, hR=(-.34, -.44, .30), eR=(-.3, -1, -.2), ax=A((-.80, -.10, .55), (.55, 0, .8)), hL=(.66, .34, .10), eL=(-.3, 1, -.4), sh=C((.85, .3, .3), (-.3, 0, 1)), fL=(.26, .30, .10, 18, 20), fR=(-.22, -.36, 0, -56, 0)); m = pose(hip=(.12, .0, .06), hy=4, hp=0, cy=-20, cp=-14, cr=8, head=(0, 2, 0), jaw=34, hR=(-.10, -.34, .56), eR=(.2, -1, .0), ax=A((-.70, 0, .70), (.7, 0, .7)), hL=(.36, .44, -.24), sh=C((.5, .5, -.4)), **LF); h = pose(hip=(.20, .02, .0), hy=18, hp=10, cy=26, cp=14, cr=-4, head=(0, 6, 0), nk=(8, 6, 0), jaw=38, hR=(.62, -.10, .42), eR=(.0, -1, .1), ax=A((.62, .05, .78), (.78, 0, -.62)), hL=(-.10, .46, -.40), eL=(-1, .5, 0), sh=C((-.2, .4, -.9)), **LF); f = pose(hip=(.24, .04, -.08), hy=26, hp=18, cy=48, cp=36, cr=-10, head=(-4, 0, 6), nk=(14, 14, 0), jaw=24, hR=(.48, .26, -.52), eR=(-.3, -1, .2), ax=A((.7, .5, -.5), (-.5, 0, -.8)), hL=(-.30, .40, -.36), eL=(-1, .5, 0), sh=C((-.5, .4, -.7)), **{**LF, 'fR': (-.16, -.36, .05, -20, 58)})
    return throw('attack', n, 19, 35, (0, s), (9, w), (13, w), (17, m), (19, h), (23, f), (26, f), (34, reach()), (37, reach()), (49, s), st=('L', 12, 17, .08))
@clip('attack2')
def _():   # flat from the side, skimming low
    n = 48; s = W1(); w = pose(hip=(-.08, -.05, -.02), hy=-46, hp=2, cy=-88, cp=0, cr=14, head=(0, 2, -4), nk=(-40, 0, 0), jaw=12, hR=(-.10, -.78, -.10), eR=(-.6, -.4, -.7), ax=A((-.60, -.75, .25), (-.7, .6, 0)), hL=(.56, .20, -.30), sh=C((.8, .2, -.2)), fL=(.28, .30, .06, 20, 10), fR=(-.24, -.38, 0, -60, 0)); h = pose(hip=(.16, .0, -.08), hy=10, hp=10, cy=4, cp=18, cr=6, head=(0, 2, -4), jaw=38, hR=(.72, -.36, -.18), eR=(-.1, -1, -.2), ax=A((.80, -.55, .15), (.55, .8, 0)), hL=(-.02, .50, -.40), eL=(-1, .5, 0), sh=C((-.1, .6, -.8)), **LF); f = pose(hip=(.18, .06, -.09), hy=32, hp=10, cy=66, cp=20, cr=-12, head=(6, 4, 8), nk=(26, 8, 0), jaw=22, hR=(.50, .36, -.12), eR=(.1, -1, -.2), ax=A((.1, .98, .1), (-.98, .1, 0)), hL=(-.34, .42, -.36), eL=(-1, .5, 0), sh=C((-.5, .5, -.7)), **{**LF, 'fR': (-.18, -.38, .03, -10, 56)})
    return throw('attack2', n, 18, 34, (0, s), (9, w), (13, w), (18, h), (22, f), (25, f), (33, reach()), (36, reach()), (47, s), st=('L', 12, 17, .07))
@clip('attack3')
def _():   # spins once on the left foot, the axe leaves the hand out of the turn
    n = 54; s = W1(); w = pose(hip=(-.03, .04, -.10), hy=34, hp=8, cy=70, cp=16, cr=-10, head=(30, 2, 6), nk=(44, 6, 0), jaw=10, hR=(.44, .26, -.42), eR=(-.2, -1, .1), ax=A((.2, .95, -.1), (-.9, .2, -.2)), hL=(-.20, .46, -.36), eL=(-1, .6, 0), sh=C((-.3, .6, -.7)), **FT); m = pose(hip=(.02, .0, .02), hy=-10, hp=0, cy=-6, cp=-4, cr=0, head=(4, 0, 0), jaw=28, hR=(.52, -.28, -.06), eR=(-.2, -1, -.2), ax=A((.70, .55, .35), (-.5, .7, 0)), hL=(.10, .50, -.30), sh=C((.1, .7, -.7)), fL=(.34, .32, 0, 0, 0), fR=(-.10, -.34, .08, -30, 40)); h = pose(hip=(.06, -.05, .04), hy=-34, hp=-4, cy=-58, cp=-10, cr=10, head=(-2, 0, -4), nk=(-26, -6, 0), jaw=38, hR=(.36, -.70, .06), eR=(-.4, -.7, -.6), ax=A((.55, -.80, .20), (-.8, -.55, 0)), hL=(.44, .42, -.36), sh=C((.5, .5, -.6)), fL=(.34, .32, 0, 0, 0), fR=(-.34, -.44, 0, -50, 10)); f = pose(hip=(.02, -.07, .0), hy=-48, hp=-2, cy=-92, cp=-4, cr=14, head=(-6, 0, -10), nk=(-46, -4, 0), jaw=24, hR=(-.10, -.76, .16), eR=(-.6, -.6, -.6), ax=A((-.5, -.8, .3), (-.8, .5, 0)), hL=(.56, .30, -.40), sh=C((.7, .3, -.5)), fL=(.34, .32, 0, 4, 0), fR=(-.34, -.44, 0, -60, 0))
    return throw('attack3', n, 21, 38, (0, s), (10, w), (14, w), (18, m), (21, h), (25, f), (28, f), (37, reach(1.4)), (40, reach(1.4)), (53, s), st=('R', 14, 21, .05))       # backhand
@clip('attack4')
def _():   # leaps and hurls it down from the top of the jump
    n = 56; s = W1(); c = pose(hip=(-.04, 0, -.16), hy=-20, hp=12, cy=-40, cp=16, cr=6, head=(0, -8, 0), nk=(-16, 2, 0), jaw=8, hR=(-.24, -.42, -.24), eR=(-.8, -.8, -.1), ax=A((-.5, -.3, .8), (.8, 0, .5)), hL=(.40, .20, -.46), sh=C((.7, .1, -.6)), **FT); a = pose(hip=(.10, 0, .34), hy=-26, hp=-14, cy=-50, cp=-32, cr=8, head=(0, 6, 0), nk=(-20, -6, 0), jaw=34, hR=(-.30, -.34, .46), eR=(-.1, -1, -.1), ax=A((-.85, 0, .5), (.5, 0, .85)), hL=(.60, .36, .20), eL=(-.3, 1, -.3), sh=C((.8, .3, .4), (-.4, 0, 1)), fL=(.20, .28, .22, 8, 40), fR=(-.24, -.30, .30, -16, 70)); h = pose(hip=(.20, 0, .26), hy=14, hp=14, cy=22, cp=18, cr=-2, head=(0, 12, 0), jaw=38, hR=(.60, -.12, .38), eR=(0, -1, 0), ax=A((.65, 0, .75), (.75, 0, -.65)), hL=(-.08, .48, -.28), eL=(-1, .5, 0), sh=C((-.2, .6, -.7)), fL=(.40, .28, .14, 6, 10), fR=(-.10, -.32, .22, -14, 60)); l = pose(hip=(.26, .02, -.20), hy=20, hp=20, cy=36, cp=38, cr=-6, head=(-4, -4, 4), nk=(10, 12, 0), jaw=24, hR=(.42, .22, -.62), eR=(-.4, -1, .1), ax=A((.7, .4, -.6), (-.6, 0, -.8)), hL=(.14, .36, -.70), eL=(-.8, .9, 0), sh=C((.4, .1, -.9)), fL=(.52, .32, 0, 10, 0), fR=(.02, -.38, 0, -24, 26))
    b = reach(hip=(.16, 0, -.06), fL=(.52, .32, 0, 10, 0), fR=(.02, -.38, 0, -24, 10)); p, m_ = throw('attack4', n, 21, 41, (0, s), (8, c), (11, c), (17, a), (19, a), (21, h), (26, l), (30, l), (40, b), (43, b), (55, s), lead=.6); return thud(step(p, 'R', 44, 54, .05), 26, .03), {**m_, 'air': 1}
@clip('strike')
def _():   # somebody came too close: hooks with the axe, claws after it
    n = 46; s = W1(); w = pose(hip=(-.06, -.03, .02), hy=-26, cy=-50, cp=-14, cr=8, head=(0, 0, -4), nk=(-20, -4, 0), jaw=14, hR=(-.24, -.50, .22), eR=(-.4, -1, -.2), ax=A((-.6, -.3, .75), (.7, 0, .6)), hL=(.50, .18, -.30), sh=C((.8, .1, -.3)), **FT); h = pose(hip=(.16, .0, -.12), hy=18, hp=12, cy=34, cp=28, cr=-4, head=(0, 2, 0), jaw=36, hR=(.70, .06, -.24), eR=(-.1, -1, .2), ax=A((.80, .35, -.20), (.0, .3, -.95)), hL=(-.18, .46, -.20), eL=(-1, .5, 0), sh=C((-.1, .7, .2)), **LF); c = pose(hip=(.20, .0, -.12), hy=-14, hp=12, cy=-32, cp=30, cr=4, head=(4, 0, 6), jaw=38, hR=(.14, -.40, -.50), eR=(-.8, -.8, 0), ax=A((.7, -.4, -.3)), hL=(.72, -.02, -.20), eL=(-.2, 1, 0), sh=C((.80, -.40, -.3), (.2, .3, .9)), **LF)
    p = seq(n, (0, s), (8, w), (11, w), (16, h), (19, h), (25, c), (28, c), (45, s), lead=.8); return step(step(p, 'L', 10, 16, .08), 'L', 34, 43, .06), dict(hit=16 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(W1(), 13, (-.05, .01, -.03), -14, -11, 6, -18, f=2.8, z=.28, jaw=24), {}
@clip('hit2')
def _(): return jolt(W1(), 13, (-.02, -.05, -.04), 15, 9, -10, 18, f=2.8, z=.28, jaw=24), {}
@clip('hithard')
def _():   # folds over the blow, stumbles back, catches himself on the long left hand
    n = 30; F = dict(fL=(.06, .34, 0, 12, 0), fR=(-.44, -.38, 0, -28, 10)); b = pose(hip=(-.20, .02, -.10), hy=10, hp=4, cy=22, cp=26, cr=-12, head=(20, -2, -14), nk=(16, 8, -6), jaw=40, hR=(.20, -.48, -.34), eR=(-.8, -1, 0), ax=A((.40, -.60, .6)), hL=(.42, .20, -.40), sh=C((.7, 0, -.3)), **F); g = pose(hip=(-.14, 0, -.22), hy=-10, hp=12, cy=-18, cp=26, cr=6, head=(0, -12, 4), nk=(-8, 0, 0), jaw=34, hR=(-.02, -.52, -.24), eR=(-.8, -.9, 0), ax=A((.3, -.5, .8), (.8, 0, -.3)), hL=(.44, .24, -.80), eL=(-.4, 1, 0), sh=C((.5, .1, -.85)), **F)
    p = seq(n, (0, W1()), (5, b), (8, b), (15, g), (19, g), (29, W1())); return step(step(p, 'R', 0, 5, .08), 'R', 20, 27, .07), {}
@clip('block1')
def _(): return guard(W1(), W1(hip=(-.05, 0, -.10), cy=-6, cp=8, head=(8, 8, 6), hR=(.50, -.02, .10), eR=(-.2, -1, 0), ax=A((.10, .95, .30), (.9, -.1, 0)), hL=(.44, .12, .04), eL=(-.2, 1, -.2), sh=C((.4, -.6, .7), (.6, 0, 0))), 15, 9, -.04, -5, -4), {}
@clip('block2')
def _(): return guard(W1(), W1(hip=(-.10, -.05, -.20), hy=-24, cy=-50, cp=20, cr=14, head=(-16, 6, -10), hL=(.44, .10, -.10), eL=(-.2, 1, -.2), sh=C((.3, -.3, .9), (-.9, 0, .3))), 15, 9, -.04, 7, -3), {}   # ducks away under it
# ------------------------------------------------ dying
@clip('death', land=25 / FPS)
def _():   # the legs give way, he falls forward over his long arms
    n = 64; a = pose(hip=(.02, .02, -.26), hp=10, cy=-14, cp=14, cr=6, head=(4, -10, -10), nk=(-4, 4, -4), jaw=40, hR=(.34, -.30, -.70), ax=A((.7, -.5, .1)), hL=(.10, -.10, -.50), eL=(-.7, 1, 0), sh=C((-.2, -.9, -.1)), fL=(.20, .32, 0, 14, 10), fR=(-.26, -.36, 0, -24, 40)); f = pose(hip=(.36, .02, -.72), hp=66, cp=52, cr=8, head=(24, 44, 22), nk=(12, 50, 10), jaw=20, cf=1, hR=(.40, -.46, .10), eR=(-.3, -1, 0), ax=A((.80, -.60, .10)), hL=(.02, .50, .14), eL=(-.4, 1, 0), sh=C((.3, .5, .4)), fL=(-.52, .30, .06, 16, 70), fR=(-.58, -.32, .06, -18, 76)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, W1()), (8, a), (14, a), (25, {**g, 'hdR': f['hdR']}), (31, g), (63, g), lead=.5); t = np.arange(n); k = np.exp(-np.maximum(0, t - 32) / 6.) * (t >= 32) * np.sin((t - 32) * 1.1); p = shift(p, hip=col(0, 0, .03 * bump(n, 25, 27, 27, 32)), hL=col(.03 * k, 0, 0)); return p, {}
@clip('death2', land=23 / FPS)
def _():   # knocked off his feet; he falls on the rack and rolls off it onto his side
    n = 64; a = pose(hip=(-.18, 0, .04), hy=-8, hp=-14, cy=-14, cp=-34, cr=6, head=(-6, -30, 10), nk=(-8, -26, 4), jaw=42, hR=(.18, -.60, .34), eR=(-.2, -1, -.2), ax=A((-.10, -.60, .80), (.9, 0, .1)), hL=(.50, .46, .30), eL=(-.2, 1, -.4), sh=C((.6, .3, .7), (-.6, 0, .6)), fL=(.24, .32, .16, 12, 0), fR=(-.24, -.38, 0, -24, 20)); f = pose(hip=(-.66, .10, -.60), hy=6, hp=-60, hr=-34, cy=8, cp=-74, cr=-38, head=(20, -60, -40), nk=(10, -68, -38), jaw=34, cf=1, hR=(.30, -.40, .30), eR=(-.2, -.8, .4), ax=A((.3, -.9, .2)), hL=(.30, .40, .10), eL=(-.2, 1, .2), sh=C((.4, .5, .5)), fL=(.02, .40, .10, 40, -20), fR=(.0, -.10, .06, 20, -20)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, W1()), (6, a), (10, a), (23, {**g, 'hdR': f['hdR']}), (29, g), (63, g), lead=.3); return shift(p, hip=col(0, 0, .04 * bump(n, 23, 26, 26, 31))), {}
@clip('death3', land=26 / FPS)
def _():   # spins round the hit and drops on his left side
    n = 66; a = pose(hip=(.02, .05, -.10), hy=30, hp=4, cy=62, cp=8, cr=-14, head=(50, -4, -20), nk=(54, 2, -10), jaw=40, hR=(.50, .10, -.20), eR=(-.1, -1, -.3), ax=A((.40, .88, .1)), hL=(-.20, .46, -.40), eL=(-1, .5, 0), sh=C((-.4, .7, -.4)), fL=(.24, .32, 0, 34, 0), fR=(-.10, -.36, .04, 10, 46)); f = pose(hip=(.04, .36, -.64), hy=40, hp=10, hr=-74, cy=34, cp=6, cr=-78, head=(54, 0, -88), nk=(44, 4, -84), jaw=26, cf=1, hR=(.60, .10, .10), eR=(-.2, -.4, .9), ax=A((.90, .30, 0)), hL=(.60, .10, .16), eL=(-.2, .2, -1), sh=C((.8, .3, 0)), fL=(.60, .18, .06, 40, 40), fR=(.50, -.10, .12, 30, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, W1()), (8, a), (12, a), (26, {**g, 'hdR': f['hdR']}), (32, g), (65, g), lead=.5); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # axe and fist to the sky, jumps on the spot and howls
    n = 121; r = N1(); u = pose(hip=(0, 0, .16), hp=-8, cp=-34, head=(0, -30, 0), nk=(0, -28, 0), jaw=40, hR=(.10, -.36, .78), eR=(-.1, -1, 0), ax=A((.10, -.15, .98), (.98, 0, -.1)), hL=(.10, .40, .72), eL=(-.1, 1, 0), sh=C((.1, .1, .98), (-.9, 0, .1)), fL=(.14, .32, 0, 10, 0), fR=(.04, -.33, 0, -12, 0)); p = seq(n, (0, r), (6, r), (20, u), (92, u), (110, r), (120, r), lead=.6); t = np.arange(n); k = bump(n, 22, 28, 82, 90); j = k * np.maximum(0, np.sin((t - 22) * 2 * np.pi / 20)); d = k * np.maximum(0, -np.sin((t - 22) * 2 * np.pi / 20)); p = shift(p, hip=col(0, 0, .16 * j - .12 * d), hR=col(0, 0, .06 * j - .22 * d), hL=col(0, 0, .06 * j - .22 * d))
    for s in ('fL', 'fR'): f = p[s].copy(); f[:, 2] += .15 * j; f[:, 4] += 40 * j; p[s] = f
    return turn(p, body=pitch(6 * d), head=yaw(10 * k * np.sin(t * .11))), {}
@clip('victory2', True)
def _():   # leans back, laughs, beckons with the long claws: who is next?
    n = 111; p = spry(N3(hip=(-.03, 0, .12), hp=-6, cp=-28, head=(0, -8, 0), nk=(0, -18, 0), jaw=26, hR=(-.02, -.40, -.62), ax=A((.6, -.6, .4)), hL=(.52, .16, -.16), eL=(-.5, .9, -.5), sh=C((.80, .10, .40), (-.4, 0, .9))), n, 8, .9); t = np.arange(n); k = .5 + .5 * np.sin(t * 2 * np.pi / 110 * 5); l = np.sin(t * 2 * np.pi / 110 * 12) * (.5 + .5 * np.sin(t * 2 * np.pi / 110)); return turn(shift(p, hL=col(-.14 * k, 0, .10 * k), hip=col(0, 0, .010 * l), mis=col(6 * l, 0, 0)), sh=pitch(-46 * k), body=pitch(2.5 * l), head=pitch(3 * l) * roll(6 * np.sin(t * 2 * np.pi / 110 * 2))), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = spry(N3(hip=(-.03, 0, .10), hp=-6, cp=-30, head=(0, -26, 0), nk=(0, -24, 0), jaw=22, hR=(.06, -.30, -.76), hL=(.30, .24, -.60)), n, 41, .6); return turn(shift(p, hip=col(-.05 * k, 0, -.06 * k), hL=col(.12 * k, 0, .26 * k), mis=col(14 * k, 0, 0)), body=pitch(-4 * k)), {}
@clip('panic', True)
def _():   # runs for his life, looks back once
    m = 18; q, v, u = go(RUN(hp=14, cp=16, hip=(.12, 0, .0), head=(0, -8, 0), jaw=38, hR=(.06, -.40, -.36), ax=A((.5, -.6, .5)), hL=(.10, .40, -.36), sh=C((.8, .3, 0))), m, 5.4, .32, .30, .10, .17, (5, -6), strike=-6, off=60); q = tread(q, u, 2 * np.pi * .16, .03, .06, 15, 7, 1.7); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 14, 20, 38, 46); return turn(p, body=yaw(-22 * k), head=yaw(-48 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(pose(hip=(.0, 0, -.30), hp=12, cp=24, head=(0, 20, 0), nk=(0, 24, 0), jaw=10, hR=(.46, -.10, .02), eR=(-.1, -1, .1), ax=A((.30, .60, .70), (.7, 0, -.3)), hL=(.46, .06, .10), eL=(-.1, 1, .1), sh=C((.2, -.7, .7), (-.8, 0, .2)), fL=(.36, .36, 0, 14, 0), fR=(-.26, -.40, 0, -26, 16)), n); return turn(shift(p, hip=col(t(.007, 1), t(.007, 2), t(.004, 3)), mis=col(np.abs(t(8, 6)), 0, 0)), body=pitch(t(1.6, 7)), head=roll(t(4, 8))), {}
LO = pose(hip=(0, 0, .02), cp=-6, hR=(.14, -.70, .02), eR=(-.5, -1, -.2), ax=A((.4, -.6, .6)), hL=(.18, .70, .06), eL=(-.5, 1, -.2), sh=C((.4, .8, .2)), jaw=34, fL=(.14, .32, .30, 8, 30), fR=(-.12, -.34, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
def finish():
    """the axe leaves the hand: gone under the ground, or tossed and caught"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); B = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR'); h = H('itemR')[[1, 2, 0]]
    for c in J['clips']:
        q = B[c['start']:c['start'] + c['frames'], i]; g = np.einsum('nij,j->ni', q[:, :, :3], h) + q[:, :, 3]
        m = c['frames'] - 1
        if 'release' in c: q[round(c['release'] * m) + 1:round(c['draw'] * m), 1, 3] -= 6.
        if 'toss' in c:
            a, b, w = int(c.pop('toss')), int(c.pop('catch')), 1; Ra, Rb = Ro.from_matrix(q[a, :, :3]), Ro.from_matrix(q[b, :, :3]); d = (Rb * Ra.inv()).as_rotvec(); dt = (b - a) / FPS
            for j in range(a + 1, b): s = (j - a) / (b - a); t = s * dt; R = Ro.from_rotvec([-2 * np.pi * w * s, 0, 0]) * Ro.from_rotvec(d * s) * Ra; x = g[a] * (1 - s) + g[b] * s; x[1] += 4.905 * t * (dt - t); q[j, :, :3] = R.as_matrix(); q[j, :, 3] = x - q[j, :, :3] @ h
    B.tofile(f + '.bin'); json.dump(J, open(f + '.json', 'w'))
if __name__ == '__main__': write(sys.argv[1:]); finish()
