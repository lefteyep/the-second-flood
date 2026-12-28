"""All movements of the hyena warrior (Dunefang).  FIG=hyk python hyk.py [name ...] -> out/hyk.json + .bin
A slinking, giggling coward in a pack: shoulders high, head low, never still. The spiked ball on its chain is a real pendulum: he has to throw his whole body to get it going and then it drags him along."""
import sys
from base import *
M = lambda d: (d, (.7, .1, -.7) if abs(d[2]) < .9 else (1, 0, 0)); C = lambda d, u=(0, 0, 1): (d, u)
FT = dict(fL=(.34, .36, 0, 14, 0), fR=(-.12, -.42, 0, -24, 6)); ST = dict(fL=(.26, .36, 0, 14, 0), fR=(-.18, -.42, 0, -26, 8)); LF = dict(fL=(.58, .34, 0, 6, 0), fR=(-.26, -.42, 0, -26, 34))
# stalking (second version, wish of the body's thread): knees deeper, back nearly level, shoulders far forward, the head hangs below them and looks up from under the brows
R1 = but(pose, hip=(-.05, .02, -.13), hy=-6, hp=12, hr=2, cy=-8, cp=30, cr=3, head=(6, 9, -6), nk=(0, 33, -2), jaw=10, hR=(.32, -.22, -.42), eR=(-.7, -1, .1), ax=M((.86, -.12, .02)), hL=(.24, .20, -.50), eL=(-1, .8, 0), sh=C((.5, .1, -.85), (.85, 0, .5)), fL=(.22, .38, 0, 14, 0), fR=(-.04, -.40, 0, -18, 0))
R2 = but(R1, hip=(-.03, -.03, -.16), hy=4, hr=-3, cy=8, cp=36, cr=-4, head=(-8, 4, 8), hL=(.32, .18, -.42)); R3 = but(R1, hip=(-.05, .0, -.11), cy=0, cp=25, head=(0, 5, 0), nk=(0, 28, 0))
G1 = but(pose, hip=(-.03, .0, -.23), hy=-12, hp=16, hr=0, cy=-22, cp=38, cr=2, head=(2, 6, -4), nk=(-6, 38, 0), jaw=20, hR=(.42, -.24, -.06), eR=(-.5, -1, -.2), ax=M((.62, -.36, .62)), hL=(.42, .20, -.30), eL=(-.6, 1, -.1), sh=C((.9, .1, .2)), **FT)
G2 = but(G1, hip=(.0, .03, -.27), cy=-14, cp=44, head=(-6, 2, 8), jaw=28); G3 = but(G1, hip=(-.06, -.03, -.20), cy=-32, cp=32, head=(8, 8, -12), jaw=12)
def mangy(p0, n, seed, s=1.):
    """hot quick panting, weight shifts from paw to paw, the head jerks about, now and then a silent giggle shakes the shoulders"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 37 + i, f); K = lambda a, i, e=15: ticks(n, a * s, seed * 19 + i, e); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 17))); p = hold(p0, n); g = np.zeros(n); i = int(n * .55); g[:] = bump(n, i, i + 3, i + 12, i + 17) * np.sin(np.arange(n) * 1.9) * s
    p = shift(p, hip=col(L(.014, 1), L(.030, 2), L(.010, 3) + .005 * b + .008 * g), hR=col(L(.02, 4), L(.02, 5), .006 * b + .010 * g), hL=col(L(.03, 6), L(.03, 7), .008 * b + .012 * g), mis=col(4 + 4 * b + 8 * np.abs(g), 0, 0))
    return turn(p, hipR=roll(L(2.4, 8)), body=yaw(L(3, 9)) * pitch(L(1.6, 10) - 1.8 * b + 2.5 * g) * roll(L(2.4, 11)), head=yaw(K(12, 12)) * pitch(L(3, 13) + 2 * b + 3 * g) * roll(K(8, 14, 21)))
@clip('idle', True)
def _(): return mangy(R1(), 97, 1), {}
@clip('idle2', True)
def _():   # smells blood: nose to the ground, follows it, looks up and licks his teeth
    n = 131; k = bump(n, 12, 30, 80, 98); p = mangy(R2(), n, 2, .7); y = curve(n, (0, 0), (32, 0), (42, 26), (54, 20), (62, -24), (76, -18), (86, 0), (130, 0)); sn = 4 * k * np.abs(np.sin(np.arange(n) * .7)); o = bump(n, 92, 98, 112, 122); return turn(shift(p, hip=col(.03 * k, 0, -.13 * k), hR=col(-.06 * k, 0, .14 * k), hL=col(.12 * k, 0, .02 * k), mis=col(14 * o * (.6 + .4 * np.sin(np.arange(n) * .9)), 0, 0)), hipR=pitch(8 * k), body=pitch(36 * k - 6 * o) * yaw(.4 * y), head=yaw(y) * pitch(-14 * k - sn - 12 * o)), {}
@clip('idle3', True)
def _():   # shakes his coat from the snout to the tail
    n = 111; t = np.arange(n); w = lambda d: bump(n, 28 + d, 36 + d, 54 + d, 66 + d); s = lambda d: np.sin((t - d) * 1.15); p = mangy(R3(), n, 3, .8); k = bump(n, 14, 28, 60, 80); return turn(shift(p, hip=col(-.02 * k, .02 * w(6) * s(5), -.05 * k), hL=col(0, .05 * w(3) * s(3), .03 * w(3) * s(4)), hR=col(0, .02 * w(3) * s(3), 0), mis=col(10 * w(0), 0, 0)), hipR=yaw(5 * w(7) * s(6)) * roll(4 * w(7) * s(6)), body=pitch(16 * k) * yaw(12 * w(3) * s(3)) * roll(12 * w(3) * s(3)), head=roll(34 * w(0) * s(0)) * yaw(8 * w(0) * s(1))), {}
@clip('ready', True)
def _(): return mangy(G1(), 69, 4), {}
def whirl(p, n, turns, a=.10, i=0, j=None, plane='xz'):
    """drives the ball round: the hand leads a small circle"""
    k = bump(n, i, i + 6, j, j + 6) if j else 1.; u = np.arange(n) / (n - 1) * 2 * np.pi * turns; c, s = np.cos(u) * k * a, np.sin(u) * k * a; return shift(p, hR=col(c, 0 * c, s) if plane == 'xz' else col(c, s, 0 * c))
@clip('ready2', True)
def _():   # lets the ball whirl beside him, laughs at you
    n = 81; p = mangy(G1(hR=(.40, -.38, .02), eR=(-.4, -1, -.3), ax=M((.55, -.55, .62)), cy=-16, cr=5), n, 5, .7); u = np.arange(n) / (n - 1) * 2 * np.pi * 4; return turn(whirl(p, n, 4, .10), body=roll(2.5 * np.sin(u)) * yaw(3 * np.cos(u))), {}
@clip('ready3', True)
def _():   # hops from paw to paw, wants to come and does not dare
    n = 81; p = hold(G2(), n); u = np.arange(n) / (n - 1) * 2 * np.pi * 2; d = mangy(G2(), n, 6, .6); a = np.sin(u); hop = np.abs(np.cos(u)); q = shift(p, hip=d['hip'] - p['hip'] + col(.03 * np.sin(u / 2), .06 * a, .035 * hop), mis=col(8 * hop, 0, 0)); fl = np.maximum(0, -a) ** 2; fr = np.maximum(0, a) ** 2; q['fL'] = q['fL'] + col(0, 0, .09 * fl, 0, 20 * fl); q['fR'] = q['fR'] + col(0, 0, .09 * fr, 0, 20 * fr); return turn(q, hipR=roll(-5 * a), body=roll(6 * np.sin(u - .5)) * pitch(4 * hop), head=roll(-9 * np.sin(u - .9)) * yaw(9 * np.sin(u / 2))), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, arm): q = np.cos(u - a); return turn(shift(p, hip=col(.015 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-.10 * arm * np.cos(u), 0, .03 * np.cos(2 * u + .7)), hL=col(-.26 * arm * np.cos(u - .3), 0, .08 * arm * (1 + np.cos(u + 2.8))), mis=col(6 * np.cos(2 * u + 1), 0, 0)), hipR=yaw(-tw * np.cos(u)) * roll(-.6 * rl * q), body=yaw(1.0 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(4 * np.cos(2 * u + .7)), head=yaw(-.7 * tw * np.cos(u - .5)) * roll(1.5 * rl * np.cos(u - a - 1.)) * pitch(6 * np.cos(2 * u + 1.8)))
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.0, 0, -.17), hy=0, hp=12, hr=0, cy=0, cp=36, cr=0, head=(0, 6, 0), nk=(0, 34, 0), jaw=16, hR=(.26, -.26, -.40), ax=M((.80, -.20, .30))), 31, 1.55, .60, .12, .04, .24, (8, -10), strike=-6, off=38); return tread(p, u, 2 * np.pi * .30, .045, .022, 9, 6, 1), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.0, 0, -.25), hy=0, hp=14, hr=0, cy=-12, cp=40, cr=0, head=(0, 0, 0), jaw=24), 30, 1.4, .62, .10, .04, .28, (10, -12), strike=-4, off=34); return tread(p, u, 2 * np.pi * .31, .04, .018, 7, 5, .5), dict(speed=v)
RUN = but(G1, hip=(.07, 0, -.19), hy=0, hp=16, hr=0, cy=0, cp=44, cr=0, head=(0, 4, 0), nk=(0, 26, 0), jaw=26)
@clip('run', True)
def _(): p, v, u = go(RUN(hR=(.24, -.30, -.24), ax=M((.62, -.42, .60)), hL=(.26, .18, -.48), sh=C((.6, 0, -.8), (.8, 0, .6))), 19, 4.6, .34, .24, .08, .20, (5, -7), strike=-4, off=52); return tread(p, u, 2 * np.pi * .17, .030, .050, 13, 6, 1), dict(speed=v)
@clip('run2', True)
def _():   # ball swinging overhead
    p, v, u = go(RUN(hR=(.16, -.34, .30), eR=(-.2, -1, -.3), ax=M((.20, -.40, .88)), hL=(.34, .20, -.36), jaw=34, cy=-8), 19, 4.6, .34, .24, .08, .20, (5, -7), strike=-4, off=52); return whirl(tread(p, u, 2 * np.pi * .17, .030, .050, 10, 6, .5), 19, 1, .10, plane='xy'), dict(speed=v)
# ------------------------------------------------ blows: the ball hangs behind, the hips pull, the arm follows, the chain comes last
REST = lambda **k: G1(**{**dict(hip=(.12, .02, -.24), cy=6, cp=34, head=(0, 6, 0), jaw=22, hR=(.40, -.16, -.34), ax=M((.85, -.15, .15)), hL=(.10, .34, -.40), sh=C((.3, .4, -.8), (.8, 0, .3))), **{**LF, **k}})
@clip('attack')
def _():   # over the head and down on the skull
    n = 48; s = G1(); w = pose(hip=(-.07, -.02, -.07), hy=-22, hp=-4, cy=-46, cp=-10, cr=6, head=(-6, 4, -6), nk=(-20, 2, -2), jaw=14, hR=(-.16, -.32, .46), eR=(-.3, -1, .2), ax=M((-.80, -.20, .50)), hL=(.50, .08, -.10), eL=(-.4, 1, -.3), sh=C((.9, 0, .3)), **ST); m = pose(hip=(.14, .01, -.14), hy=6, hp=8, cy=6, cp=16, cr=-2, head=(2, 6, 0), nk=(2, 14, 0), jaw=40, hR=(.52, -.10, .28), eR=(-.2, -1, -.2), ax=M((.86, .02, .50)), hL=(.06, .38, -.30), eL=(-1, .7, 0), sh=C((-.1, .5, -.8), (.8, 0, 0)), **LF); h = pose(hip=(.20, .02, -.28), hy=16, hp=14, cy=26, cp=44, cr=-6, head=(4, 14, 2), nk=(10, 32, 0), jaw=30, hR=(.52, -.02, -.34), eR=(-.4, -1, .1), ax=M((.86, .06, -.50)), hL=(-.06, .40, -.36), eL=(-1, .6, 0), sh=C((-.3, .4, -.8), (.8, 0, -.3)), **LF)
    p = seq(n, (0, s), (9, w), (14, w), (18, m), (21, h), (27, h), (36, REST()), (47, s), lead=.9); return thud(step(step(p, 'L', 12, 18, .12), 'L', 37, 46, .06), 22, .02), dict(hit=21 / (n - 1))
@clip('attack2')
def _():   # flat round blow from the right, the ball carries on and turns him
    n = 48; s = G1(); w = pose(hip=(-.06, -.05, -.16), hy=-34, hp=4, cy=-72, cp=12, cr=10, head=(-10, 6, -8), nk=(-40, 10, 0), jaw=14, hR=(-.02, -.60, .00), eR=(-.4, -.6, -.8), ax=M((-.70, -.70, .10)), hL=(.46, .06, -.22), eL=(-.4, 1, -.2), sh=C((.9, .1, .1)), **ST); m = pose(hip=(.10, .01, -.20), hy=2, hp=8, cy=-4, cp=18, head=(2, 6, 0), nk=(0, 14, 0), jaw=38, hR=(.64, -.20, -.06), eR=(-.2, -.7, -.7), ax=M((.90, -.42, .05)), hL=(.08, .42, -.30), eL=(-1, .6, 0), sh=C((-.1, .6, -.7), (.8, 0, 0)), fL=(.44, .37, 0, 14, 0), fR=(-.20, -.42, 0, -14, 24)); e = pose(hip=(.10, .07, -.20), hy=34, hp=8, cy=68, cp=20, cr=-10, head=(40, 10, 10), nk=(52, 16, 0), jaw=28, hR=(.50, .10, -.06), eR=(-.1, -.8, -.6), ax=M((.40, .90, .05)), hL=(-.28, .38, -.30), eL=(-1, .4, 0), sh=C((-.6, .4, -.6), (.6, 0, -.6)), fL=(.44, .37, 0, 24, 0), fR=(-.20, -.42, 0, 6, 46))
    p = seq(n, (0, s), (9, w), (14, w), (18, m), (22, e), (28, e), (37, REST(cy=26, fL=(.44, .37, 0, 14, 0))), (47, s), lead=.9); return step(step(p, 'L', 12, 18, .09), 'L', 38, 46, .05), dict(hit=19 / (n - 1))
@clip('attack3')
def _():   # and back again, from the left hip up over
    n = 48; s = G1(); w = pose(hip=(.0, .07, -.20), hy=26, hp=8, cy=58, cp=22, cr=-10, head=(24, 8, 8), nk=(40, 16, 0), jaw=14, hR=(.42, .16, -.26), eR=(.0, -1, -.2), ax=M((.10, .98, -.05)), hL=(-.14, .38, -.44), eL=(-1, .5, 0), sh=C((-.4, .4, -.8), (.8, 0, -.4)), **ST); m = pose(hip=(.10, .0, -.15), hy=0, hp=4, cy=2, cp=12, head=(0, 6, 0), jaw=38, hR=(.62, -.20, .08), eR=(-.1, -.7, -.7), ax=M((.94, .20, .25)), hL=(.10, .42, -.36), eL=(-1, .7, 0), sh=C((.2, .5, -.8), (.8, 0, .2)), fL=(.44, .37, 0, 6, 0), fR=(-.20, -.42, 0, -26, 16)); e = pose(hip=(.05, -.07, -.12), hy=-30, hp=0, cy=-62, cp=2, cr=12, head=(-34, 2, -12), nk=(-46, 2, 0), jaw=28, hR=(.18, -.56, .24), eR=(-.4, -.4, -.8), ax=M((-.20, -.88, .42)), hL=(.44, .22, -.24), eL=(-.5, 1, -.2), sh=C((.8, .3, -.2)), fL=(.44, .37, 0, -4, 0), fR=(-.20, -.42, 0, -38, 0))
    p = seq(n, (0, s), (9, w), (14, w), (18, m), (22, e), (28, e), (47, s), lead=.9); return step(step(p, 'L', 12, 18, .09), 'L', 36, 45, .05), dict(hit=19 / (n - 1))
@clip('attack4')
def _():   # leaps with a scream, whole weight behind the ball
    n = 56; s = G1(); c = pose(hip=(-.06, -.01, -.34), hy=-16, hp=12, cy=-34, cp=30, cr=4, head=(-2, 0, -4), nk=(-14, 16, 0), jaw=10, hR=(-.10, -.40, -.10), eR=(-.8, -.8, 0), ax=M((-.70, -.40, .50)), hL=(.40, .14, -.30), eL=(-.6, 1, 0), sh=C((.9, 0, 0)), **ST); a = pose(hip=(.10, .0, .24), hy=-8, hp=-4, cy=-18, cp=-14, cr=2, head=(0, 4, 0), nk=(-6, 0, 0), jaw=40, hR=(.02, -.22, .56), eR=(-.2, -1, .1), ax=M((-.62, -.05, .78)), hL=(.46, .18, .10), eL=(-.4, 1, -.5), sh=C((.8, .1, .5)), fL=(.40, .30, .44, 6, 30), fR=(-.10, -.34, .40, -20, 46)); h = pose(hip=(.20, .02, -.40), hy=14, hp=18, cy=22, cp=52, cr=-6, head=(4, 14, 2), nk=(8, 36, 0), jaw=28, hR=(.50, -.02, -.30), eR=(-.4, -1, .1), ax=M((.86, .06, -.50)), hL=(-.10, .40, -.30), eL=(-1, .6, 0), sh=C((-.3, .4, -.7), (.7, 0, -.3)), fL=(.58, .36, 0, 8, 0), fR=(-.12, -.44, 0, -26, 30))
    p = seq(n, (0, s), (9, c), (13, c), (20, a), (26, h), (33, h), (42, REST(fR=(-.12, -.44, 0, -26, 20))), (55, s), lead=.7); g = lambda q, i, j, l: q; return thud(step(p, 'L', 44, 53, .06), 26, .05), dict(hit=26 / (n - 1))
@clip('attack5')
def _():   # swings the ball low past his knee and up under the chin
    n = 48; s = G1(); w = pose(hip=(-.05, -.06, -.24), hy=-26, hp=10, cy=-52, cp=28, cr=14, head=(-10, 2, -8), nk=(-28, 16, 0), jaw=14, hR=(-.24, -.42, -.36), eR=(-.9, -.6, .2), ax=M((-.86, -.30, -.10)), hL=(.46, .08, -.26), eL=(-.5, 1, -.1), sh=C((.9, 0, .1)), **ST); m = pose(hip=(.12, .0, -.22), hy=0, hp=8, cy=-6, cp=18, cr=2, head=(0, 4, 0), jaw=38, hR=(.44, -.24, -.46), eR=(-.6, -1, 0), ax=M((.92, -.10, -.30)), hL=(.04, .40, -.34), eL=(-1, .7, 0), sh=C((-.1, .5, -.8), (.8, 0, -.1)), fL=(.46, .36, 0, 8, 0), fR=(-.22, -.42, 0, -20, 32)); e = pose(hip=(.10, .04, -.04), hy=20, hp=-2, cy=38, cp=-12, cr=-8, head=(14, -6, 8), nk=(22, -6, 0), jaw=40, hR=(.40, .02, .50), eR=(.0, -1, -.3), ax=M((.10, .25, .96)), hL=(-.16, .38, -.36), eL=(-1, .6, 0), sh=C((-.4, .4, -.7), (.7, 0, -.4)), fL=(.46, .36, 0, 16, 0), fR=(-.22, -.42, 0, -6, 52))
    p = seq(n, (0, s), (10, w), (14, w), (18, m), (22, e), (28, e), (38, REST(fL=(.46, .36, 0, 8, 0))), (47, s), lead=.8); return step(step(p, 'L', 12, 18, .08), 'L', 39, 46, .05), dict(hit=20 / (n - 1))
@clip('attack6')
def _():   # drops all manners: rakes with the claw and bites
    n = 50; s = G1(); w = pose(hip=(-.05, .04, -.16), hy=18, hp=4, cy=44, cp=8, cr=-10, head=(-14, -4, 10), nk=(10, 2, 0), jaw=22, hR=(.20, -.42, -.28), eR=(-.8, -1, 0), ax=M((.40, -.70, .50)), hL=(-.02, .46, .24), eL=(-.7, .7, -.4), sh=C((.3, .5, .8), (-.8, 0, .3)), **ST); h = pose(hip=(.14, .0, -.22), hy=-18, hp=10, cy=-42, cp=28, cr=8, head=(-6, 2, -8), nk=(-20, 14, 0), jaw=34, hR=(-.10, -.46, -.30), eR=(-1, -.7, 0), ax=M((-.10, -.80, .50)), hL=(.58, -.16, -.20), eL=(-.2, 1, 0), sh=C((.7, -.6, -.4)), **LF); b0 = over(h, hdR=E(4, -14, 10), nkR=E(-8, 4, 4), mis=V(44, -42, 0)); b = pose(hip=(.26, .0, -.24), hy=-10, hp=14, cy=-24, cp=40, cr=4, head=(8, 16, 26), nk=(-4, 30, 10), jaw=0, hR=(-.16, -.44, -.24), eR=(-1, -.7, 0), ax=M((-.10, -.80, .50)), hL=(.44, .04, -.26), eL=(-.4, 1, 0), sh=C((.7, -.2, -.5), (.5, 0, .7)), **LF)
    p = seq(n, (0, s), (9, w), (12, w), (17, h), (21, b0), (25, b), (33, b), (49, s), lead=.5); p = step(step(p, 'L', 11, 17, .10), 'L', 37, 47, .05); k = bump(n, 25, 27, 32, 35); t = np.arange(n); return turn(p, head=yaw(16 * k * np.sin((t - 25) * 1.15)) * roll(12 * k * np.sin((t - 25) * 1.15 + .6)), body=yaw(4 * k * np.sin((t - 25) * 1.15 - .5))), dict(hit=17 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 13, (-.045, .01, -.03), -14, -9, 6, -22, f=2.9, z=.28, jaw=24), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.02, -.045, -.04), 14, 8, -10, 22, f=2.9, z=.28, jaw=24), {}
@clip('hithard')
def _():   # yelps, tucks everything in, springs back
    n = 28; F = dict(fL=(.08, .38, 0, 12, 0), fR=(-.42, -.44, 0, -26, 10)); b = pose(hip=(-.20, .02, -.24), hy=12, hp=8, cy=26, cp=28, cr=-14, head=(26, -10, -18), nk=(22, 12, -8), jaw=40, hR=(.26, -.36, -.20), eR=(-.8, -1, 0), ax=M((.50, -.60, .50)), hL=(.22, .10, -.10), eL=(-.6, 1, 0), sh=C((.3, -.6, .7)), **F); p = seq(n, (0, G1()), (5, b), (10, b), (18, G1(hip=(-.09, 0, -.24), cp=28, jaw=34, **F)), (27, G1()), lead=.5); return step(step(p, 'R', 0, 6, .08, 6), 'L', 18, 26, .07), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.05, 0, -.22), cy=-8, cp=20, head=(8, 16, 6), hR=(.44, -.02, .06), eR=(-.3, -1, 0), ax=M((.10, .90, .40)), hL=(.42, .10, .02), eL=(-.3, 1, -.3), sh=C((.5, -.5, .7))), 15, 9, -.04, -5, -4), {}
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.08, -.04, -.30), hy=-26, cy=-52, cp=30, cr=10, head=(-20, 20, -8), hL=(.40, .10, .10), eL=(-.2, 1, -.3), sh=C((.1, -.4, .9), (-.9, 0, .1))), 15, 9, -.04, 7, -3), {}      # ducks behind his bone shoulder
# ------------------------------------------------ dying
@clip('death', land=24 / FPS)
def _():   # the knees go, he falls on his snout, one last kick
    n = 66; a = pose(hip=(.04, .02, -.34), hp=12, cy=-14, cp=30, cr=6, head=(4, -10, -14), nk=(-4, 14, -4), jaw=40, hR=(.30, -.34, -.28), ax=M((.7, -.5, .1)), hL=(.14, -.06, -.36), eL=(-.7, 1, 0), sh=C((-.2, -.9, -.1)), fL=(.20, .38, 0, 14, 10), fR=(-.30, -.42, 0, -24, 40)); f = pose(hip=(.42, .02, -.80), hp=80, cp=80, cr=8, head=(24, 72, 26), nk=(12, 78, 12), jaw=20, cf=1, hR=(.02, -.46, .30), eR=(-.3, -1, 0), ax=M((.60, -.70, .10)), hL=(-.10, .40, .10), eL=(-.4, 1, 0), sh=C((.0, .3, .9), (-1, 0, 0)), fL=(-.48, .34, .06, 16, 70), fR=(-.54, -.32, .06, -18, 76)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (8, a), (14, a), (25, {**g, 'hdR': f['hdR']}), (31, g), (65, g), lead=.5); t = np.arange(n); k = np.exp(-np.maximum(0, t - 32) / 6.) * (t >= 32) * np.sin((t - 32) * 1.1); p = shift(p, hip=col(0, 0, .03 * bump(n, 25, 27, 27, 32))); p['fR'] = p['fR'] + col(.05 * k, 0, .05 * np.abs(k), 0, 10 * k); return p, {}
@clip('death2', land=22 / FPS)
def _():   # knocked off his feet, back first
    n = 62; a = pose(hip=(-.18, 0, -.02), hy=-8, hp=-16, cy=-14, cp=-28, cr=6, head=(-6, -30, 10), nk=(-8, -26, 4), jaw=42, hR=(.18, -.42, .34), eR=(-.2, -1, -.2), ax=M((-.10, -.60, .80)), hL=(.34, .34, .30), eL=(-.2, 1, -.4), sh=C((.5, .3, .8)), fL=(.24, .36, .16, 12, 0), fR=(-.24, -.42, 0, -24, 20)); f = pose(hip=(-.82, 0, -.78), hy=-6, hp=-80, cy=-10, cp=-82, cr=6, head=(20, -74, 34), nk=(6, -80, 16), jaw=34, cf=1, hR=(.02, -.50, .16), eR=(-.4, -.8, .3), ax=M((-.3, -.9, .1)), hL=(.10, .46, .18), eL=(-.3, 1, .2), sh=C((.4, .5, .7)), fL=(.02, .42, .12, 24, -40), fR=(.0, -.42, .08, -36, -34)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (10, a), (22, {**g, 'hdR': f['hdR']}), (28, g), (61, g), lead=.3); k = bump(n, 22, 25, 25, 30); t = np.arange(n); tw = np.exp(-np.maximum(0, t - 30) / 7.) * (t >= 30) * np.sin((t - 30) * 1.0); p['fL'] = p['fL'] + col(.04 * tw, 0, .05 * tw, 0, 0); return turn(shift(p, hip=col(0, 0, .04 * k)), body=pitch(5 * k), head=pitch(12 * k)), {}
@clip('death3', land=24 / FPS)
def _():   # spins once after his own ball and drops on his side
    n = 66; a = pose(hip=(.02, .05, -.18), hy=30, hp=8, cy=62, cp=20, cr=-14, head=(50, -4, -20), nk=(54, 8, -10), jaw=40, hR=(.40, .06, -.06), eR=(-.1, -1, -.3), ax=M((.40, .88, .1)), hL=(-.20, .40, -.20), eL=(-1, .5, 0), sh=C((-.4, .7, -.2)), fL=(.24, .36, 0, 34, 0), fR=(-.10, -.40, .04, 10, 46)); f = pose(hip=(.04, .40, -.80), hy=40, hp=10, hr=-78, cy=34, cp=14, cr=-80, head=(54, 10, -94), nk=(44, 12, -88), jaw=26, cf=1, hR=(.40, .10, .10), eR=(-.2, -.4, .9), ax=M((.90, .30, .0)), hL=(.36, .10, .16), eL=(-.2, .2, -1), sh=C((.8, .3, .0)), fL=(.70, .18, .06, 40, 40), fR=(.60, -.10, .12, 30, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (8, a), (12, a), (25, {**g, 'hdR': f['hdR']}), (31, g), (65, g), lead=.5); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # throws the head back and laughs, whirls the ball over it
    n = 121; r = R1(); u = pose(hip=(-.02, 0, -.02), hp=-4, cy=-8, cp=-12, head=(4, -38, 0), nk=(0, -24, 0), jaw=40, hR=(.10, -.22, .60), eR=(0, -1, -.1), ax=M((.10, -.10, .98)), hL=(.26, .36, .20), eL=(-.3, 1, -.5), sh=C((.4, .3, .86), (-.8, 0, .4)), fL=(.18, .38, 0, 14, 0), fR=(.02, -.40, 0, -18, 0)); p = seq(n, (0, r), (6, r), (20, u), (92, u), (110, r), (120, r), lead=.6); t = np.arange(n); k = bump(n, 26, 32, 84, 92); g = k * np.sin(t * 1.6) * (.5 + .5 * np.sin(t * .21) ** 2); w = (t - 22) / 18 * 2 * np.pi; kk = bump(n, 20, 30, 82, 92); return turn(shift(p, hip=col(0, 0, .016 * g), hR=col(.09 * kk * np.cos(w), .09 * kk * np.sin(w), 0), hL=col(0, 0, .03 * g), mis=col(-10 * np.abs(g), 0, 0)), body=pitch(4 * g), head=pitch(6 * g) * yaw(12 * k * np.sin(t * .09))), {}
@clip('victory2', True)
def _():   # beats the ground with the ball, three times
    n = 121; r = R2(); w = R2(hip=(-.03, 0, -.02), cp=-6, cy=-14, head=(0, -6, 0), jaw=36, hR=(.12, -.26, .52), eR=(-.1, -1, .1), ax=M((-.35, -.10, .92)), hL=(.34, .26, -.10), sh=C((.8, .1, .4))); h = R2(hip=(.05, 0, -.24), hp=12, cp=42, cy=6, head=(0, 10, 0), nk=(0, 28, 0), jaw=18, hR=(.50, -.06, -.26), eR=(-.4, -1, .1), ax=M((.88, .04, -.42)), hL=(.06, .36, -.40), eL=(-1, .7, 0)); p = seq(n, (0, r), (14, w), (17, w), (24, h), (28, h), (40, w), (43, w), (50, h), (54, h), (66, w), (69, w), (76, h), (84, h), (108, r), (120, r), lead=.8)
    for i in (25, 51, 77): p = thud(p, i, .02)
    return p, {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = mangy(over(R3(), chR=E(-4, -6, 2), hdR=E(2, -30, -8), nkR=E(0, -16, -2)), n, 41, .8); return turn(shift(p, hip=col(-.05 * k, 0, -.08 * k), hL=col(.10 * k, 0, .22 * k), mis=col(18 * k, 0, 0)), hipR=pitch(4 * k), body=pitch(-4 * k)), {}
@clip('panic', True)
def _():   # bolts, almost on all fours, looks back once
    m = 17; q, v, u = go(RUN(hp=22, cp=54, hip=(.10, 0, -.23), head=(0, 6, 0), jaw=38, hR=(.10, -.38, -.30), eR=(-1, -.8, 0), ax=M((.30, -.80, .40)), hL=(.34, .14, -.52), sh=C((.5, 0, -.85), (.85, 0, .5))), m, 5.6, .32, .28, .10, .26, (5, -7), strike=-4, off=56); q = tread(q, u, 2 * np.pi * .16, .03, .06, 15, 7, 1.2); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 18, 36, 44); return turn(p, body=yaw(-22 * k), head=yaw(-50 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(.0, 0, -.42), hy=0, hp=16, cy=0, cp=44, cr=0, head=(0, 34, 0), nk=(0, 40, 0), jaw=10, hR=(.34, -.10, .06), eR=(-.3, -1, 0), ax=M((.30, .60, -.70)), hL=(.36, .04, .16), eL=(-.2, 1, 0), sh=C((.2, -.6, .8), (-.8, 0, .2)), fL=(.36, .40, 0, 14, 0), fR=(-.26, -.44, 0, -26, 16)), n); return turn(shift(p, hip=col(t(.007, 1), t(.007, 2), t(.004, 3)), mis=col(np.abs(t(8, 6)), 0, 0)), body=pitch(t(1.6, 7)), head=roll(t(4, 8))), {}
LO = pose(hip=(0, 0, -.08), cp=10, hR=(.14, -.48, .02), eR=(-.5, -1, -.2), ax=M((.4, -.6, .6)), hL=(.18, .46, .06), eL=(-.5, 1, -.2), sh=C((.4, .8, .2)), jaw=34, fL=(.14, .34, .30, 8, 30), fR=(-.12, -.36, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
