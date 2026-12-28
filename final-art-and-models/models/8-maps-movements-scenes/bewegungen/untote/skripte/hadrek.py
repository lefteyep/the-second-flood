"""All movements of Hadrek, the grave king (Undead hero).  FIG=hadrek python hadrek.py [name ...] -> out/hadrek.json + .bin
2.75 m of dead weight with his own tomb on his back. He never hurries and never breathes. The right fist holds the end of the shaft, the left one carries the gravestone and slides back to the right before a blow; when the stone falls, his whole body goes down behind it."""
import sys
from base import *
HM = lambda d, e=(0, 0, 1): (d, e)      # shaft towards the gravestone, way of the blow
EL = dict(eR=(-.5, -1, -.25), eL=(-.4, 1, -.3))
ST = dict(fL=(.30, .50, 0, 14, 0), fR=(-.22, -.52, 0, -26, 6)); LF = dict(fL=(.66, .48, 0, 8, 0), fR=(-.30, -.52, 0, -26, 30))
R1 = but(pose, hip=(0, .02, -.055), hy=-3, hp=1, hr=1.5, cy=-5, cp=4, cr=2, head=(6, 8, -3), nk=(2, 7, 0), hR=(.33, .10, -.84), ax=HM((.16, .93, -.33), (1, 0, 0)), fL=(.22, .49, 0, 12, 0), fR=(.10, -.49, 0, -14, 0), **EL)
R2 = but(R1, hip=(.02, .0, -.07), hy=0, hr=0, cy=0, cp=9, cr=0, head=(0, 14, 0), nk=(0, 12, 0), hR=(.56, .40, -.40), ax=HM((.10, .02, -.99), (1, 0, .1)), eR=(-.3, -1, -.1), eL=(-.3, 1, -.1), fL=(.16, .50, 0, 14, 0), fR=(.14, -.50, 0, -16, 0))      # the stone stands on the ground, both fists on the shaft
G1 = but(pose, hip=(.04, 0, -.15), hy=-10, hp=4, cy=-14, cp=13, cr=2, head=(6, 8, -2), nk=(-2, 11, 0), hR=(.44, .12, -.66), ax=HM((.42, .80, .42), (.8, -.3, -.4)), **ST, **EL)
G2 = but(G1, hip=(.0, .03, -.19), hy=6, cy=12, cp=15, head=(-2, 8, 2), nk=(4, 12, 0), hR=(.42, .30, -.68), ax=HM((-.10, .93, -.34), (1, .1, 0)))
G3 = but(G1, hip=(.06, -.02, -.12), cy=-20, cp=9, head=(10, 8, -4), hR=(.46, .06, -.52), ax=HM((.30, .62, .73), (.8, -.2, -.3)))
def two(p, s=.95, on=1.): return {**p, 's2': s, 'on2': on}
def tomb(p0, n, seed, s=1.):
    """a dead giant: weight sinks from one leg to the other over seconds, the head turns like a stone lid and stops"""
    L = lambda a, i: noise(n, a * s, seed * 37 + i, (1, 2)); K = lambda a, i: ticks(n, a * s, seed * 19 + i, 34, 12); p = hold(p0, n)
    p = shift(p, hip=col(L(.010, 1), L(.030, 2), -.5 * np.abs(L(.008, 3))), hR=col(L(.010, 4), L(.008, 5), L(.012, 6))); return turn(p, hipR=roll(L(1.1, 7)), body=yaw(L(1.6, 8)) * pitch(L(.9, 9)) * roll(L(1.3, 10)), head=yaw(K(8, 11)) * pitch(K(2.5, 12)) * roll(K(2, 13)), ax=pitch(L(1.2, 14)))
@clip('idle', True)
def _(): return two(tomb(R1(), 141, 1), .93), {}
@clip('idle2', True)
def _():   # stands behind his own stone, looks slowly over the living
    n = 171; y = curve(n, (0, 0), (30, 0), (56, 32), (84, 32), (124, -28), (146, -28), (168, 0), (170, 0)); return two(turn(tomb(R2(), n, 2, .5), body=yaw(.16 * y), head=yaw(y)), .17), {}
@clip('idle3', True)
def _():   # lifts the stone a little and lets it sink: counts its weight
    n = 131; k = bump(n, 24, 48, 66, 74); q = bump(n, 74, 77, 78, 90); p = tomb(R1(cp=3), n, 3, .7); return two(turn(shift(p, hR=col(.05 * k, 0, .16 * k - .03 * q), hip=col(-.02 * k, 0, .012 * k - .03 * q)), body=pitch(-4 * k + 4 * q), head=pitch(9 * k + 4 * q), ax=pitch(-6 * k)), .93), {}
@clip('ready', True)
def _(): return two(tomb(G1(), 101, 4, .8), .78), {}
@clip('ready2', True)
def _(): return two(tomb(G2(), 111, 5, .8), .86), {}
@clip('ready3', True)
def _():   # weighs from leg to leg, slowly
    n = 111; u = np.arange(n) / (n - 1) * 2 * np.pi; return two(turn(shift(tomb(G3(), n, 6, .5), hip=col(0, .05 * np.sin(u), -.02 * np.cos(2 * u))), hipR=roll(-2.4 * np.sin(u)), body=roll(3.6 * np.sin(u - .5)) * yaw(4 * np.sin(u - .4)), head=yaw(-3 * np.sin(u - .4))), .72), {}
# ------------------------------------------------ going: every step falls, the tomb sways after it
def tread(p, u, a, sw, up, tw, rl, bob):
    q = np.cos(u - a); return turn(shift(p, hip=col(.018 * np.cos(2 * u), sw * q, up * np.cos(2 * u + .9)), hR=col(.02 * np.cos(u), .02 * np.cos(u - .4), bob * np.cos(2 * u + .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.6 * rl * q), body=yaw(.9 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .5)) * pitch(2.2 * np.cos(2 * u + .6)), head=yaw(-.8 * tw * np.cos(u - .4)) * roll(.7 * rl * np.cos(u - a - .7)) * pitch(1.6 * np.cos(2 * u + 1.6)), ax=pitch(2.5 * np.cos(2 * u + .1)) * yaw(3 * np.cos(u - .6)))
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.05, 0, -.11), hy=0, hp=3, hr=0, cy=0, cp=9, cr=0, head=(0, 7, 0), nk=(0, 9, 0)), 41, 1.45, .64, .11, .08, .30, (9, -10), strike=-16, off=38); return two(tread(p, u, 2 * np.pi * .32, .060, .026, 6, 4.5, .02), .93), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.05, 0, -.19), hy=0, hp=5, hr=0, cy=-8, cr=0, cp=15, head=(0, 8, 0)), 40, 1.3, .66, .10, .06, .36, (10, -12), strike=-10, off=32); return two(tread(p, u, 2 * np.pi * .33, .060, .022, 5, 4, .02), .78), dict(speed=v)
RUN = but(G1, hip=(.10, 0, -.20), hy=0, hp=9, hr=0, cy=0, cp=23, cr=0, head=(0, 8, 0), nk=(0, 17, 0))
@clip('run', True)
def _(): p, v, u = go(RUN(hR=(.42, .14, -.64), ax=HM((.20, .92, .06), (1, 0, 0))), 25, 4.4, .42, .22, .10, .26, (6, -8), strike=-8, off=50); return two(tread(p, u, 2 * np.pi * .20, .045, .060, 10, 5, .035), .80), dict(speed=v)
@clip('run2', True)
def _():   # the stone up at the left shoulder, ready to fall
    p, v, u = go(RUN(cy=-10, hR=(.46, .16, -.40), ax=HM((.10, .50, .86), (.9, 0, -.2))), 25, 4.4, .42, .22, .10, .26, (6, -8), strike=-8, off=50); return two(tread(p, u, 2 * np.pi * .20, .045, .060, 8, 5, .03), .58), dict(speed=v)
# ------------------------------------------------ blows: slow up, a breath of stillness, then the stone falls
def blow(n, s, w, m, h, e, hit, kv, slide, lift=.12, x=.05, rest=None):
    a, b, c, d, f = kv; r = rest or G1(hip=(.14, 0, -.24), cy=-4, cp=22, hR=(.46, .14, -.70), ax=HM((.62, .74, -.10), (1, 0, 0)), **LF)
    p = seq(n, (0, s), (a, w), (b, w), (c, m), (hit, h), (d, e), (f, r), (n - 1, s), lead=.8); p = step(step(p, 'L', b - 2, hit - 3, lift), 'L', n - 13, n - 2, .06); return two(thud(p, hit + 1, x), .78 + (slide - .78) * bump(n, 2, a, d, f + 4))
@clip('attack')
def _():   # over the head, straight down
    w = pose(hip=(-.08, -.02, -.07), hy=6, hp=-3, cy=12, cp=-9, cr=-4, head=(-4, 5, 2), nk=(3, 0, 0), hR=(.40, .22, .22), ax=HM((-.16, .30, .94), (.95, 0, .2)), eR=(-.1, -1, -.2), eL=(-.1, 1, -.1), **ST); m = pose(hip=(.14, 0, -.12), hy=0, hp=4, cy=0, cp=9, head=(0, 6, 0), nk=(0, 8, 0), hR=(.62, .30, .06), ax=HM((.60, .04, .80), (.8, 0, -.6)), eR=(-.1, -1, -.2), eL=(-.1, 1, -.1), **LF); h = pose(hip=(.24, 0, -.36), hy=-4, hp=12, cy=-4, cp=36, cr=2, head=(2, 14, 0), nk=(-2, 26, 0), hR=(.62, .32, -.60), ax=HM((.80, .02, -.60), (-.6, 0, -.8)), **{**EL, **LF})
    n = 56; return blow(n, G1(), w, m, h, h, 23, (11, 14, 20, 33, 45), .36), dict(hit=24 / (n - 1))
@clip('attack2')
def _():   # flat, from the left through everything
    w = pose(hip=(-.05, .06, -.16), hy=24, hp=3, cy=52, cp=9, cr=-5, head=(6, 6, 3), nk=(26, 7, 0), hR=(.44, .30, -.48), ax=HM((-.10, .99, .08), (.98, .1, 0)), **{**EL, **ST}); m = pose(hip=(.12, 0, -.20), hy=2, hp=6, cy=8, cp=15, head=(0, 7, 0), nk=(2, 10, 0), hR=(.66, .22, -.50), ax=HM((.90, .42, -.04), (.42, -.9, 0)), **{**EL, **LF}); h = pose(hip=(.14, -.03, -.20), hy=-8, hp=6, cy=-14, cp=16, cr=3, head=(-6, 7, -2), nk=(-10, 11, 0), hR=(.66, .20, -.50), ax=HM((.98, .08, -.05), (.08, -.98, 0)), **{**EL, **LF}); e = pose(hip=(.08, -.08, -.17), hy=-24, hp=6, cy=-46, cp=14, cr=7, head=(-22, 7, -4), nk=(-34, 10, 0), hR=(.56, .14, -.46), ax=HM((.50, -.86, .06), (-.86, -.5, 0)), eR=(-.5, -1, 0), eL=(0, 1, -.3), **LF)
    n = 56; return blow(n, G1(), w, m, h, e, 22, (11, 14, 19, 29, 45), .42, x=.01), dict(hit=22 / (n - 1))
@clip('attack3')
def _():   # the way back: from the right hip rising to the left
    w = pose(hip=(-.03, -.07, -.19), hy=-24, hp=6, cy=-50, cp=17, cr=7, head=(-10, 7, -3), nk=(-30, 12, 0), hR=(.34, .10, -.62), ax=HM((.20, -.93, -.30), (.9, .2, 0)), eR=(-.8, -.8, 0), eL=(0, 1, -.4), **ST); m = pose(hip=(.12, 0, -.17), hy=0, hp=4, cy=-4, cp=11, head=(0, 7, 0), hR=(.66, .20, -.46), ax=HM((.94, -.34, -.08), (.34, .94, .1)), **{**EL, **LF}); h = pose(hip=(.12, .02, -.16), hy=8, hp=4, cy=14, cp=10, cr=-2, head=(4, 7, 2), nk=(8, 8, 0), hR=(.66, .24, -.42), ax=HM((.99, .10, .06), (-.1, .98, .2)), **{**EL, **LF}); e = pose(hip=(.05, .07, -.09), hy=24, hp=0, cy=46, cp=-1, cr=-7, head=(20, 6, 4), nk=(32, 3, 0), hR=(.52, .28, -.16), ax=HM((.36, .84, .42), (-.8, .4, .3)), **{**EL, **LF})
    n = 56; return blow(n, G1(), w, m, h, e, 22, (11, 14, 19, 29, 45), .40, x=.01), dict(hit=22 / (n - 1))
@clip('attack4')
def _():   # drags the stone along the ground and rips it up under the shield
    w = pose(hip=(-.06, .06, -.25), hy=20, hp=7, cy=40, cp=22, cr=-8, head=(6, 5, 3), nk=(22, 13, 0), hR=(.36, .30, -.66), ax=HM((-.52, .74, -.42), (.5, 0, -.8)), **{**EL, **ST}); m = pose(hip=(.12, .0, -.24), hy=2, hp=6, cy=8, cp=17, head=(0, 7, 0), hR=(.58, .26, -.62), ax=HM((.82, .22, -.53), (.53, 0, .82)), **{**EL, **LF}); h = pose(hip=(.14, 0, -.14), hy=-2, hp=2, cy=0, cp=6, head=(0, 5, 0), hR=(.66, .28, -.36), ax=HM((.97, .10, .20), (-.2, 0, .97)), **{**EL, **LF}); e = pose(hip=(.08, -.02, -.02), hy=-8, hp=-4, cy=-16, cp=-10, cr=3, head=(-6, -4, -2), nk=(-10, -6, 0), hR=(.50, .26, .12), ax=HM((.22, .10, .97), (-.97, 0, .2)), eR=(-.1, -1, -.2), eL=(0, 1, -.2), **LF)
    n = 56; return blow(n, G1(), w, m, h, e, 23, (11, 14, 19, 30, 45), .44, x=0.), dict(hit=23 / (n - 1))
@clip('attack5')
def _():   # rams the gravestone forward like a gate
    w = pose(hip=(-.12, -.02, -.20), hy=-20, hp=4, cy=-38, cp=12, cr=4, head=(2, 7, -2), nk=(-18, 9, 0), hR=(-.10, .02, -.52), ax=HM((.97, .20, .10), (.1, 0, -.9)), eR=(-1, -.7, .1), eL=(-.2, 1, -.4), **ST); h = pose(hip=(.26, .02, -.24), hy=10, hp=9, cy=16, cp=20, cr=-2, head=(-2, 7, 0), nk=(6, 13, 0), hR=(.72, .22, -.40), ax=HM((.99, .02, .06), (0, 0, -1)), eR=(-.5, -1, .1), eL=(-.2, 1, -.4), **LF); m = pose(hip=(.10, 0, -.22), hy=-4, hp=7, cy=-8, cp=17, head=(0, 7, 0), hR=(.36, .12, -.46), ax=HM((.98, .12, .08), (0, 0, -1)), eR=(-.8, -.8, .1), eL=(-.2, 1, -.4), **LF)
    n = 54; return blow(n, G1(), w, m, h, h, 22, (11, 15, 19, 30, 43), .62, x=.02), dict(hit=22 / (n - 1))
@clip('attack6')
def _():   # lifts the stone straight up and stamps it down on whoever lies there
    w = pose(hip=(-.02, .0, -.05), hy=-4, hp=-2, cy=-6, cp=-6, cr=0, head=(0, 12, 0), nk=(0, 4, 0), hR=(.56, .34, .30), ax=HM((.30, .10, -.95), (1, 0, .3)), eR=(-.1, -1, .2), eL=(-.1, 1, .1), **ST); m = pose(hip=(.12, 0, -.14), hp=4, cp=10, head=(0, 14, 0), hR=(.66, .36, .02), ax=HM((.28, .06, -.96), (1, 0, .3)), eR=(-.2, -1, .1), eL=(-.2, 1, 0), **LF); h = pose(hip=(.20, 0, -.32), hp=9, cp=27, head=(0, 20, 0), nk=(0, 22, 0), hR=(.66, .38, -.32), ax=HM((.24, .02, -.97), (1, 0, .3)), eR=(-.3, -1, .1), eL=(-.3, 1, 0), **LF)
    n = 56; return blow(n, G1(), w, m, h, h, 23, (13, 18, 21, 33, 45), .34, x=.05), dict(hit=23 / (n - 1))
# ------------------------------------------------ magic
@clip('cast')
def _():   # Q, gravestone throw: the hammer rips a stone out of the ground and hurls it
    n = 66; s = G1(); w = pose(hip=(-.10, .07, -.32), hy=28, hp=9, cy=56, cp=26, cr=-10, head=(8, 5, 3), nk=(32, 15, 0), hR=(.32, .30, -.66), ax=HM((-.66, .64, -.40), (.5, 0, -.8)), **{**EL, **ST}); m = pose(hip=(.12, .0, -.28), hy=2, hp=8, cy=8, cp=20, head=(0, 7, 0), hR=(.58, .26, -.64), ax=HM((.78, .18, -.60), (.6, 0, .8)), **{**EL, **LF}); h = pose(hip=(.16, 0, -.13), hy=-6, hp=0, cy=-8, cp=2, head=(0, 3, 0), hR=(.66, .28, -.22), ax=HM((.93, .06, .36), (-.36, 0, .93)), **{**EL, **LF}); e = pose(hip=(.10, -.05, .0), hy=-22, hp=-6, cy=-42, cp=-14, cr=6, head=(-10, -6, -4), nk=(-26, -8, 0), hR=(.40, .16, .26), ax=HM((-.10, -.40, .91), (-.9, -.2, 0)), eR=(-.2, -1, -.1), eL=(0, 1, -.2), **LF)
    p = seq(n, (0, s), (15, w), (22, w), (27, m), (30, h), (36, e), (44, e), (65, s), lead=.8); return two(thud(step(step(p, 'L', 20, 28, .14), 'L', 50, 62, .07), 27, .02), .78 + (.42 - .78) * bump(n, 3, 14, 44, 58)), dict(hit=30 / (n - 1))
@clip('castw')
def _():   # W, rise: the stone is set on the ground, the left hand pulls the dead up out of it
    n = 88; s = G1(); a = R2(hip=(.06, 0, -.16), hp=4, cp=20, head=(0, 22, 0), nk=(0, 20, 0), hR=(.60, .30, -.36), ax=HM((.16, -.06, -.985), (1, 0, .1)), hL=(.62, .16, -.92), eL=(-.6, 1, .1), sh=((.3, 1, 0), (0, 0, 1)), **ST); u = R2(hip=(-.02, .02, -.07), hy=4, hp=-4, cy=10, cp=-9, cr=-3, head=(4, -4, 0), nk=(6, -5, 0), hR=(.52, .34, -.34), ax=HM((.16, -.06, -.985), (1, 0, .1)), hL=(.58, .30, .34), eL=(-.1, 1, -.4), sh=((.2, .9, .3), (-.8, 0, .6)), **ST); p = seq(n, (0, s), (14, a), (28, a), (50, u), (62, u), (87, s), lead=.5); k = bump(n, 26, 32, 52, 62)
    return two(turn(shift(thud(p, 14, .04), hL=col(tremble(n, .010, 3) * k, 0, tremble(n, .012, 4) * k)), head=pitch(tremble(n, .8, 5) * k)), .78 + (.17 - .78) * bump(n, 0, 12, 72, 86), 1 - bump(n, 13, 21, 64, 80)), dict(hit=30 / (n - 1))
@clip('ult')
def _():   # R, the funeral march: lifts the hammer high, brings it down before him, and shows the dead the way
    n = 108; s = G1(); u = pose(hip=(-.05, 0, -.055), hp=-4, cp=-11, head=(0, -8, 0), nk=(0, -8, 0), hR=(.44, .40, .32), ax=HM((.02, .03, 1), (1, 0, 0)), eR=(0, -1, -.1), eL=(0, 1, -.1), **ST); h = pose(hip=(.24, 0, -.42), hp=12, cp=38, head=(0, 14, 0), nk=(0, 28, 0), hR=(.64, .32, -.58), ax=HM((.80, .02, -.60), (-.6, 0, -.8)), **{**EL, **LF}); g = pose(hip=(.12, 0, -.20), hy=14, hp=4, cy=30, cp=10, cr=-2, head=(-4, 4, 0), nk=(12, 7, 0), hR=(.20, -.08, -.72), ax=HM((.62, -.30, -.72), (1, 0, 0)), eR=(-1, -.8, 0), hL=(1.0, -.42, .02), eL=(0, 1, -.5), sh=((0, 1, .1), (.2, -.1, .97)), **LF)
    p = seq(n, (0, s), (18, u), (28, u), (34, over(u, hip=V(.12, 0, -.12), ax=axe((.62, .02, .78), (.78, 0, -.6)))), (39, h), (52, h), (66, g), (86, g), (107, s), lead=.7); k = bump(n, 19, 23, 29, 32); p = turn(shift(thud(step(step(p, 'L', 31, 38, .13), 'L', 92, 104, .07), 40, .07), hR=col(tremble(n, .006, 6) * k, 0, tremble(n, .008, 7) * k)), head=pitch(tremble(n, .8, 8) * k)); return two(p, .78 + (.34 - .78) * bump(n, 2, 14, 48, 98), 1 - bump(n, 50, 58, 84, 98)), dict(hit=39 / (n - 1))
# ------------------------------------------------ being hit: hardly moves
@clip('hit1')
def _(): return two(jolt(G1(), 14, (-.022, .008, -.012), -5, -4, 2, -8, jaw=0), .78), {}
@clip('hit2')
def _(): return two(jolt(G1(), 14, (-.012, -.026, -.016), 5, 3, -4, 8, jaw=0), .78), {}
@clip('hithard')
def _():
    n = 32; F = dict(fL=(.18, .52, 0, 12, 0), fR=(-.50, -.54, 0, -26, 10)); b = G1(hip=(-.20, .02, -.20), hy=4, hp=0, cy=12, cp=2, cr=-7, head=(16, -4, -8), nk=(12, 0, -3), hR=(.44, .16, -.50), **F); return two(step(step(seq(n, (0, G1()), (5, b), (12, b), (21, G1(hip=(-.10, 0, -.20), cp=19, **F)), (31, G1()), lead=.5), 'R', 0, 6, .08, 6), 'L', 21, 30, .07), .78), {}
@clip('block1')
def _(): return two(guard(G1(), G1(hip=(-.03, 0, -.18), cy=0, cp=9, hR=(.52, .02, -.26), eR=(-.2, -1, -.2), ax=HM((.10, .97, .20), (1, 0, 0))), 16, 10, -.04, -3, -3), .85), {}      # the shaft across
@clip('block2')
def _(): return two(guard(G1(), G1(hip=(-.04, .02, -.20), hy=16, cy=34, cp=12, cr=-4, head=(-8, 10, 0), nk=(12, 11, 0), hR=(.50, .20, -.44), ax=HM((.30, .60, .74), (.8, -.3, 0))), 16, 10, -.04, 4, -3), .74), {}      # the gravestone as a shield
# ------------------------------------------------ dying
def off(p, n, a, b, s=.78): return two(p, s, 1 - ramp(n, a, b))
@clip('death', land=44 / FPS)
def _():   # sinks to his knees behind the stone, holds on to it, and the tomb presses him to the ground
    n = 92; K = dict(fL=(.10, .44, 0, 10, 34), fR=(-.46, -.44, 0, -10, 62)); a = pose(hip=(.02, 0, -.62), hy=-4, hp=9, cy=-4, cp=18, cr=3, head=(2, 26, -3), nk=(0, 20, 0), hR=(.56, .36, -.10), ax=HM((.22, .02, -.97), (1, 0, .2)), eR=(-.3, -1, -.1), eL=(-.3, 1, -.1), fL=(.46, .46, 0, 12, 0), fR=(-.50, -.44, 0, -10, 60)); b = over(a, hip=V(.0, .0, -.66), chR=E(-4, 26, 4), nkR=E(0, 36, 0), hdR=E(4, 50, -6)); f = pose(hip=(.42, .03, -1.16), hp=80, cp=82, cr=-4, head=(-20, 78, -12), nk=(-8, 80, -4), cf=1, hR=(.02, -.34, .60), eR=(-.4, -1, 0), ax=HM((.92, .20, .10), (.2, 0, .9)), hL=(.0, .40, .64), eL=(-.3, 1, 0), sh=((0, 1, .2), (1, 0, 0)), fL=(-.86, .40, .10, 12, 76), fR=(-.94, -.40, .10, -12, 76)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (15, a), (22, a), (32, b), (36, b), (46, {**g, 'hdR': f['hdR']}), (52, g), (91, g), lead=.4); return off(shift(thud(p, 15, .02), hip=col(0, 0, .02 * bump(n, 46, 48, 48, 53))), n, 36, 44, .78 + (.20 - .78) * ramp(n, 0, 13)), {}
@clip('death2', land=30 / FPS)
def _():   # goes over backwards, the tomb hits first and he lies in it
    n = 74; a = pose(hip=(-.18, 0, -.06), hy=4, hp=-10, cy=8, cp=-18, cr=-3, head=(4, -12, -4), nk=(4, -12, 0), hR=(.44, .02, -.20), ax=HM((.45, .60, .66), (.8, 0, -.4)), **{**EL, 'fL': (.30, .52, .10, 12, 0), 'fR': (-.30, -.54, 0, -24, 14)}); f = pose(hip=(-1.15, 0, -.92), hy=4, hp=-66, cy=5, cp=-70, cr=-3, head=(-14, -50, -16), nk=(-4, -58, -6), cf=1, hR=(.10, -.60, -.42), eR=(-.3, -1, .2), ax=HM((.30, -.80, -.30), (0, 0, 1)), hL=(.10, .62, -.40), eL=(-.4, 1, .2), sh=((0, 1, 0), (0, 0, 1)), fL=(.10, .50, .12, 22, -40), fR=(.04, -.52, .10, -28, -34)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (9, a), (15, a), (30, {**g, 'hdR': f['hdR']}), (37, g), (73, g), lead=.3); k = bump(n, 30, 33, 33, 40); return off(turn(shift(p, hip=col(0, 0, .035 * k)), body=pitch(4 * k), head=pitch(10 * k)), n, 9, 16), {}
@clip('death3', land=34 / FPS)
def _():   # one last blow at nothing: the stone pulls him round and lays him on his left side
    n = 80; a = pose(hip=(.04, .05, -.20), hy=20, hp=5, cy=42, cp=14, cr=-8, head=(26, 6, -6), nk=(34, 9, 0), hR=(.56, .30, -.40), ax=HM((.36, .92, .06), (-.9, .3, 0)), **{**EL, 'fL': (.34, .48, 0, 26, 10), 'fR': (-.16, -.52, 0, -8, 20)}); f = pose(hip=(.04, .62, -1.02), hy=24, hp=6, hr=-76, cy=20, cp=10, cr=-78, head=(30, 8, -84), nk=(26, 8, -80), cf=1, hR=(.52, .02, -.50), eR=(-.2, -.6, .6), ax=HM((.80, .40, -.20), (.4, .0, .9)), hL=(.62, .10, .20), eL=(-.2, .2, -1), sh=((.6, .6, 0), (0, 0, 1)), fL=(.80, .30, .10, 30, 40), fR=(.70, -.02, .24, 20, 40)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (11, a), (17, a), (34, {**g, 'hdR': f['hdR']}), (41, g), (79, g), lead=.5); return off(shift(p, hip=col(0, 0, .025 * bump(n, 34, 36, 36, 42))), n, 20, 28), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # lifts the gravestone over the crown, slowly, and holds it there
    n = 141; r = R1(); u = R1(hip=(-.03, 0, -.055), hy=0, hp=-3, cy=0, cp=-9, head=(0, -6, 0), nk=(0, -6, 0), hR=(.40, .30, .30), ax=HM((.10, .60, .79), (.9, 0, -.1)), eR=(0, -1, -.1), eL=(0, 1, -.1)); p = seq(n, (0, r), (8, r), (38, u), (104, u), (130, r), (140, r), lead=.5); k = bump(n, 40, 46, 96, 104); t = np.arange(n); return two(turn(shift(p, hR=col(0, 0, tremble(n, .006, 3) * k + .02 * k * np.sin((t - 40) * .1))), head=yaw(9 * k * np.sin((t - 40) * .098))), .93 + (.5 - .93) * bump(n, 8, 34, 106, 130)), {}
@clip('victory2', True)
def _():   # behind his stone: bows the crown to the fallen, twice stamps the shaft
    n = 131; q = R2(); k = bump(n, 14, 34, 60, 76); b = [84, 100]; t = np.arange(n); up = sum(bump(n, j - 8, j - 3, j - 2, j) for j in b); z = sum((t >= j) * np.exp(-np.maximum(0, t - j) / 2.8) * np.sin(np.maximum(0, t - j) * 1.5) for j in b); return two(turn(shift(tomb(q, n, 8, .4), hR=col(0, 0, .13 * up), hip=col(0, 0, .01 * z)), body=pitch(9 * k - 2 * up + 2.5 * z), head=pitch(17 * k + 3 * z)), .17), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 121; k = bump(n, 30, 46, 84, 102); return two(turn(shift(tomb(over(R1(), chR=E(-3, -3, 1), hdR=E(2, -16, -2), nkR=E(0, -9, 0)), n, 41, .6), hip=col(-.03 * k, 0, -.02 * k)), body=pitch(-3 * k), head=pitch(-5 * k)), .93), {}
@clip('panic', True)
def _():   # a king does not flee well: heavy, bent, the stone dragging low at his side
    m = 24; q, v, u = go(RUN(hip=(.11, 0, -.23), hp=12, cp=31, nk=(0, 22, 0), hR=(.36, .26, -.70), ax=HM((-.28, .93, -.22), (1, .2, 0))), m, 4.8, .39, .25, .11, .27, (6, -8), strike=-8, off=52); q = tread(q, u, 2 * np.pi * .19, .05, .065, 12, 6, .04); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 20, 30, 52, 64); return two(turn(p, body=yaw(12 * k), head=yaw(38 * k)), .84), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); return two(turn(shift(hold(R2(hip=(.08, 0, -.36), hp=9, cp=27, head=(0, 28, 0), nk=(0, 27, 0), hR=(.62, .40, -.20), ax=HM((.30, .02, -.95), (1, 0, .3)), fL=(.52, .54, 0, 14, 0), fR=(-.36, -.56, 0, -24, 22)), n), hip=col(t(.004, 1), t(.004, 2), t(.003, 3))), body=pitch(t(.9, 7)), head=roll(t(1.5, 8))), .30), {}
LO = pose(hip=(0, 0, -.10), cp=6, hR=(.20, -.62, -.30), eR=(-.5, -1, -.2), ax=HM((.5, .2, -.6)), hL=(.20, .62, -.36), eL=(-.5, 1, -.2), sh=((.4, .8, -.3), (0, 0, 1)), fL=(.18, .42, .34, 8, 30), fR=(-.16, -.44, .36, -14, 32))
@clip('swept', True)
def _(): return loose(LO, 71, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 81, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
