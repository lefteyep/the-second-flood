"""All movements of the Grave Guard.  FIG=guard python guard.py [name ...] -> out/guard.json + .bin
A dead man on dry sinews: stiff, crooked, drags the right leg. He holds still and then snaps, the weapon's weight pulls him along, nothing breathes."""
import sys
from umotion import *
F0 = dict(fL=(.20, .20, 0, 0, 0), fR=(-.20, -.24, 0, -34, 0))
G1 = but(pose, hip=(0, -.02, -.055), hy=-8, hp=3, hr=3, cy=-10, cp=16, cr=8, head=(4, 12, -16), nk=(0, 24, -2), jaw=6, hR=(.10, -.30, -.26), eR=(-.7, -1, .1), ax=((.60, -.18, .78), (.78, 0, -.6)), hL=(.36, .0, -.26), eL=(-.4, 1, -.6), sh=((1, .22, .0), (0, .08, 1)), **F0)
G2 = but(G1, hip=(.03, .01, -.09), hy=-16, cy=-24, cp=22, cr=3, head=(2, 14, 13), nk=(-8, 28, 6), hR=(-.12, -.34, .02), ax=((-.05, -.35, .93), (.95, -.2, 0)), hL=(.42, -.06, -.20), sh=((1, -.05, .05), (0, 0, 1)), fL=(.26, .20, 0, 4, 0))
G3 = but(G1, hip=(-.02, -.03, -.04), hy=4, cy=6, cp=10, cr=10, head=(-6, 8, -20), nk=(0, 16, -4), jaw=12, hR=(.06, -.22, -.48), ax=((.55, -.35, -.70), (.7, -.1, .6)), hL=(.28, .10, -.36), sh=((.9, .42, -.05), (0, .10, 1)))
R1 = but(pose, hip=(0, -.03, -.035), hy=4, hp=2, hr=4, cy=2, cp=15, cr=10, head=(8, 18, -20), nk=(4, 26, -4), jaw=8, hR=(.02, -.16, -.54), eR=(-.8, -1, 0), ax=((.18, -.20, -.95), (.9, -.1, .2)), hL=(.10, .16, -.50), eL=(-.8, 1, 0), sh=((.72, .70, 0), (0, .06, 1)), fL=(.06, .20, 0, 0, 0), fR=(-.10, -.24, 0, -38, 0))
R2 = but(R1, hip=(.0, .03, -.05), hy=-4, hr=-3, cy=-8, cp=19, cr=-7, head=(-4, 28, 14), nk=(-5, 30, 4), jaw=14, hL=(.18, .12, -.48))
R3 = but(R1, cy=8, cp=9, cr=5, head=(14, 2, -22), nk=(10, 14, -8), jaw=4)
def dead(p0, n, seed, s=1., every=16):
    """instead of breathing: stands like nailed, sways as one stiff piece, now and then a joint snaps over"""
    L = lambda a, i: noise(n, a * s, seed * 31 + i, (1, 2)); K = lambda a, i, e=every: ticks(n, a * s, seed * 17 + i, e); p = hold(p0, n)
    p = shift(p, hip=col(L(.010, 1), L(.016, 2), -.5 * np.abs(L(.008, 3))), hR=col(K(.012, 4), K(.010, 5), K(.014, 6)), hL=col(K(.010, 7), K(.008, 8), K(.012, 9)), mis=col(np.abs(K(5, 10, 11)), 0, 0))
    p = turn(p, hipR=roll(L(1.0, 11)), body=yaw(K(2.4, 12)) * pitch(L(1.3, 13)) * roll(L(1.4, 14) + K(1.0, 15)), head=yaw(K(6, 16)) * pitch(K(3.5, 17)) * roll(K(5, 18))); p['ax'] = (Ro.from_quat(p['ax']) * pitch(K(2.5, 19))).as_quat(); return p
def chatter(n, a, b, amp=11): return amp * (.5 + .5 * np.sin(np.arange(n) * 2.6)) * bump(n, a, a + 2, b - 2, b)
def rattle(p, i, a=1., len_=12):
    """bones shake after an impact, faster and drier than flesh"""
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = a * np.exp(-t / 2.6) * np.sin(t * 2.1) * (np.arange(n) >= i); return turn(shift(p, hip=col(0, .006 * r, .018 * r), hR=col(-.02 * r, 0, .035 * r), mis=col(16 * np.abs(r), 0, 0)), body=pitch(-3 * r) * yaw(3 * r), head=pitch(7 * r) * roll(6 * r))
@clip('idle', True)
def _(): return dead(R1(), 91, 1), {}
@clip('idle2', True)
def _():   # the skull sinks onto the chest as if the strings were cut, then jerks up again
    n = 121; k = bump(n, 20, 44, 70, 74); o = bump(n, 71, 75, 77, 86); p = dead(R2(), n, 2, .8); return turn(shift(p, hip=col(0, 0, -.035 * k), hL=col(0, 0, -.02 * k), mis=col(16 * k + chatter(n, 74, 92), 0, 0)), body=pitch(13 * k - 7 * o), head=pitch(24 * k - 16 * o) * roll(9 * k)), {}
@clip('idle3', True)
def _():   # turns the head much too far, step by step, and grinds it back
    n = 121; y = curve(n, (0, 0), (16, 0), (20, 26), (32, 27), (36, 54), (48, 55), (52, 82), (74, 83), (79, 30), (88, 29), (93, 0), (120, 0)); p = dead(R3(), n, 3, .7); return turn(shift(p, mis=col(chatter(n, 54, 72, 8), 0, 0)), head=yaw(y) * roll(-.12 * y), body=yaw(.10 * y)), {}
@clip('ready', True)
def _(): return dead(G1(), 61, 4, 1., 12), {}
@clip('ready2', True)
def _():   # rocks stiffly from one leg to the other, the raised blade twitches
    n = 91; r = np.sin(np.arange(n) / (n - 1) * 4 * np.pi); r = np.sign(r) * np.abs(r) ** .6; p = dead(G2(), n, 5, 1.1, 10); return turn(shift(p, hip=col(.0 * r, .032 * r, -.012 * np.abs(r))), hipR=roll(-2.5 * r), body=roll(-4 * r), head=roll(5 * r)), {}
@clip('ready3', True)
def _():   # lets the blade hang, then snaps it up: three hard jerks, the jaw rattles
    n = 111; u = curve(n, (0, 0), (40, 0), (43, .36), (50, .36), (53, .70), (60, .70), (63, 1), (84, 1), (100, 0), (110, 0)); p = blend(dead(G3(), n, 6), dead(G2(fL=(.20, .20, 0, 0, 0)), n, 7), u); return shift(p, mis=col(chatter(n, 62, 84, 12), 0, 0)), {}
# ------------------------------------------------ going: the left leg steps, the right one is dragged after it
def limp(base, n, v, dl, dr, aR0, liftL, liftR, yw=(4, -42), dy=.17, ph=.40, kl={}, kr={}):
    T = (n - 1) / FPS; p = hold(base, n); p['fL'] = leg(n, 0, v * dl * T / 2, dl, liftL, .05, dy, yw[0], **kl); p['fR'] = leg(n, ph, v * dr * T / 2, dr, liftR, aR0, -dy - .05, yw[1], **kr); return p, v
@clip('walk', True)
def _():
    n = 39; p, v = limp(pose(hip=(.0, -.01, -.075), hp=10, cp=30, cr=6, cy=-12, head=(8, 20, -20), nk=(2, 40, -6), jaw=8, hR=(-.02, -.16, -.52), eR=(-.9, -1, 0), ax=((-.12, -.24, -.95), (.95, -.1, -.1)), hL=(.26, .10, -.40), sh=((.92, .40, 0), (0, .08, 1))), n, .82, .64, .43, -.17, .095, .008, yw=(2, -58), kl=dict(strike=-18, off=26), kr=dict(strike=14, off=32)); u = np.arange(n) / (n - 1) * 2 * np.pi; a = 2 * np.pi * .32; b = 2 * np.pi * .84; q = np.cos(u - b); q3 = np.exp(3 * (q - 1))
    p = shift(p, hip=col(.03 * np.cos(u - .9), .072 * np.cos(u - a), .022 * np.cos(u - a) - .055 * q3), hR=col(.05 * np.cos(u + .4), 0, .02 * q3), hL=col(-.03 * np.cos(u), 0, -.03 * q3), mis=col(8 * q3 + np.abs(ticks(n, 3, 5)), 0, 0))
    return turn(p, hipR=yaw(-7 * np.cos(u)) * roll(-5 * np.cos(u - a)), body=roll(20 * q3 - 4 * np.cos(u - a)) * yaw(8 * np.cos(u - .2) - 10 * q3) * pitch(8 * q3), head=roll(-14 * q3) * pitch(10 * q3) * yaw(ticks(n, 4, 8, 10))), dict(speed=v)
@clip('walk2', True)
def _():   # presses forward behind the coffin lid, in short hard steps
    n = 33; p, v = limp(pose(hip=(.03, 0, -.10), hp=6, cy=-20, cp=16, cr=2, head=(0, 8, 9), jaw=12, hR=(-.12, -.32, .04), ax=((-.1, -.3, .95), (.95, -.2, .05)), hL=(.44, -.04, -.18), sh=((1, 0, .06), (0, 0, 1))), n, .86, .62, .44, -.13, .07, .010, kl=dict(strike=-8, off=22), kr=dict(strike=12, off=26)); u = np.arange(n) / (n - 1) * 2 * np.pi; a = 2 * np.pi * .32; q3 = np.exp(3 * (np.cos(u - 2 * np.pi * .84) - 1))
    p = shift(p, hip=col(0, .038 * np.cos(u - a), .012 * np.cos(u - a) - .022 * q3), hR=col(-.03 * q3, 0, .03 * q3), hL=col(.03 * q3, 0, -.02 * q3), mis=col(8 * q3, 0, 0)); return turn(p, hipR=yaw(-6 * np.cos(u)) * roll(-4 * np.cos(u - a)), body=roll(7 * q3) * pitch(5 * q3), head=roll(-6 * q3) * yaw(ticks(n, 3, 9, 9))), dict(speed=v)
@clip('run', True)
def _():   # hobbles at a frightening pace: throws himself off the good leg, the stiff one swings round in an arc, blade trailing
    n = 23; p, v = limp(pose(hip=(.05, 0, -.085), hp=12, cp=27, cr=2, cy=-10, head=(0, 6, -8), jaw=18, hR=(-.30, -.24, -.28), eR=(-1, -.8, .3), ax=((-.70, -.45, -.42), (.3, -.5, .8)), hL=(.34, .02, -.28), sh=((1, .15, .05), (0, .05, 1))), n, 3.15, .40, .34, .02, .17, .06, yw=(2, -26), dy=.12, ph=.50, kl=dict(strike=-10, off=52), kr=dict(strike=-4, off=34)); u = np.arange(n) / (n - 1) * 2 * np.pi; st = (u / (2 * np.pi) + .5) % 1; f = p['fR'].copy(); f[:, 1] -= .10 * np.sin(np.pi * np.clip((st - .34) / .66, 0, 1)); p['fR'] = f; a = 2 * np.pi * .20; q = np.cos(u - a - np.pi)
    p = shift(p, hip=col(0, .040 * np.cos(u - a), .030 * np.cos(2 * u + 1.1) + .018 * np.cos(u - 2 * np.pi * .42)), hR=col(.07 * np.cos(u), 0, .04 * np.cos(2 * u)), hL=col(-.05 * np.cos(u), 0, .04 * np.cos(2 * u + .6)), mis=col(6 * np.cos(2 * u), 0, 0)); return turn(p, hipR=yaw(-11 * np.cos(u)) * roll(-6 * np.cos(u - a)), body=yaw(10 * np.cos(u - .3)) * roll(9 * q) * pitch(4 * np.cos(2 * u + .4)), head=roll(-6 * q) * pitch(4 * np.cos(2 * u))), dict(speed=v)
@clip('run2', True)
def _():   # storms on with the blade stiffly raised, the head flung back
    n = 24; p, v = limp(pose(hip=(.05, 0, -.075), hp=8, cp=16, cr=-2, cy=-14, head=(0, -10, 14), jaw=26, hR=(-.06, -.24, .40), eR=(-.3, -1, .2), ax=((-.35, -.10, .93), (.93, 0, .35)), hL=(.30, .12, -.34), sh=((.92, .38, .05), (0, .08, 1))), n, 3.0, .41, .34, .0, .16, .05, yw=(2, -30), dy=.12, ph=.50, kl=dict(strike=-10, off=50), kr=dict(strike=-4, off=36)); u = np.arange(n) / (n - 1) * 2 * np.pi; st = (u / (2 * np.pi) + .5) % 1; f = p['fR'].copy(); f[:, 1] -= .10 * np.sin(np.pi * np.clip((st - .34) / .66, 0, 1)); p['fR'] = f; a = 2 * np.pi * .20; q = np.cos(u - a - np.pi)
    p = shift(p, hip=col(0, .038 * np.cos(u - a), .030 * np.cos(2 * u + 1.1) + .016 * np.cos(u - 2 * np.pi * .42)), hR=col(.05 * np.cos(u), 0, .04 * np.cos(2 * u)), hL=col(-.07 * np.cos(u), 0, .04 * np.cos(2 * u + .6))); return turn(p, hipR=yaw(-10 * np.cos(u)) * roll(-6 * np.cos(u - a)), body=yaw(9 * np.cos(u - .3)) * roll(8 * q) * pitch(3 * np.cos(2 * u + .4)), head=roll(-9 * q) * pitch(6 * np.cos(2 * u + 1))), dict(speed=v)
# ------------------------------------------------ blows
FW = dict(fL=(.20, .20, 0, 0, 0), fR=(-.20, -.24, 0, -34, 0)); FF = dict(fL=(.44, .19, 0, 2, 0), fR=(-.20, -.24, 0, -30, 30))
@clip('attack')
def _():   # hoists the blade in two jerks and lets it drop, the falling iron drags the whole body down with it
    n = 43; s = G1(); w0 = pose(hip=(-.02, -.01, -.05), hy=-14, cy=-20, cp=2, cr=5, head=(2, 2, -10), jaw=8, hR=(-.02, -.32, .22), ax=((-.15, -.2, .95), (.97, -.1, .1)), hL=(.36, .02, -.22), **FW); w = pose(hip=(-.05, .0, -.03), hy=-18, hp=-6, cy=-28, cp=-12, cr=6, head=(-4, -10, 8), jaw=26, hR=(-.14, -.16, .50), eR=(0, -1, .1), ax=((-.80, .10, .42), (.42, .05, .85)), hL=(.36, .10, -.12), sh=((.95, .2, .15), (-.1, 0, 1)), **FW)
    h = pose(hip=(.20, .0, -.17), hy=12, hp=18, cy=20, cp=38, cr=-6, head=(4, 30, 6), jaw=18, hR=(.48, .06, -.26), eR=(-.2, -1, .3), ax=((.88, .06, -.42), (-.42, 0, -.9)), hL=(-.10, .34, -.32), eL=(-.8, .7, 0), sh=((.3, .95, 0), (.2, 0, 1)), **FF); hh = pose(hip=(.20, .0, -.20), hy=14, hp=20, cy=24, cp=45, cr=-8, head=(8, 40, 10), jaw=22, hR=(.44, .10, -.36), eR=(-.2, -1, .3), ax=((.76, .10, -.64), (-.64, 0, -.76)), hL=(-.14, .34, -.30), eL=(-.8, .7, 0), sh=((.2, .97, 0), (.25, 0, 1)), **FF)
    r = pose(hip=(.08, -.02, -.10), hy=0, hp=8, cy=2, cp=24, cr=4, head=(4, 20, -4), jaw=8, hR=(.24, -.18, -.40), ax=((.66, -.10, -.70), (.7, 0, .7)), hL=(.20, .16, -.34), sh=((.8, .6, 0), (0, 0, 1)), fL=(.40, .19, 0, 2, 0), fR=(-.20, -.24, 0, -32, 14))
    p = seq(n, (0, s), (4, w0), (7, w0), (11, w), (14, w), (17, h), (19, hh), (27, hh), (31, r), (34, r), (42, s), lead=.7); p = step(step(p, 'L', 12, 17, .10), 'L', 33, 41, .05); return rattle(p, 18, 1.), dict(hit=17 / (n - 1))
@clip('attack2')
def _():   # swings from the hip like a gate on a rusty hinge: arm and trunk in one stiff piece
    n = 43; s = G1(); w = pose(hip=(-.03, -.03, -.06), hy=-30, hp=3, cy=-72, cp=8, cr=8, head=(-20, 6, -14), jaw=12, hR=(.06, -.50, -.04), eR=(-.4, -.3, -.8), ax=((-.10, -.98, .15), (.98, -.1, .0)), hL=(.34, .10, -.20), sh=((.8, .6, 0), (0, 0, 1)), **FW); m = pose(hip=(.07, .0, -.09), hy=6, hp=8, cy=2, cp=16, cr=0, head=(6, 10, 0), jaw=22, hR=(.48, -.26, -.10), eR=(-.2, -.6, -.8), ax=((.90, -.42, -.05), (.42, .9, 0)), hL=(-.06, .38, -.28), eL=(-.8, .6, -.2), sh=((.2, .97, 0), (0, 0, 1)), fL=(.30, .20, 0, 6, 0), fR=(-.20, -.24, 0, -20, 20)); e = pose(hip=(.07, .04, -.10), hy=30, hp=8, cy=62, cp=20, cr=-10, head=(44, 18, 12), jaw=14, hR=(.42, -.02, -.12), eR=(-.2, -.7, -.7), ax=((.55, .82, -.10), (-.82, .55, 0)), hL=(-.16, .36, -.26), eL=(-.8, .6, -.2), sh=((.1, .99, 0), (0, 0, 1)), fL=(.30, .20, 0, 14, 0), fR=(-.20, -.24, 0, -8, 34)); r = pose(hip=(.02, .0, -.07), hy=8, cy=16, cp=12, cr=2, head=(14, 12, 0), jaw=8, hR=(.22, -.14, -.34), ax=((.80, .2, -.4), (.4, 0, .9)), hL=(.24, .14, -.30), sh=((.85, .5, 0), (0, 0, 1)), fL=(.28, .20, 0, 4, 0), fR=(-.20, -.24, 0, -28, 12))
    p = seq(n, (0, s), (6, w), (13, w), (17, m), (20, e), (27, e), (31, r), (33, r), (42, s), lead=.4); p = step(p, 'L', 12, 17, .06); return rattle(p, 20, .7), dict(hit=17 / (n - 1))
@clip('attack3')
def _():   # rams the coffin lid forward with his whole falling weight
    n = 41; s = G1(); w = pose(hip=(-.09, 0, -.07), hy=12, hp=0, cy=30, cp=-2, cr=4, head=(2, 2, -8), jaw=8, hR=(-.06, -.26, -.36), ax=((.1, -.5, -.85), (.9, 0, .1)), hL=(.08, .14, -.22), sh=((.98, .1, .1), (-.1, 0, 1)), fL=(.12, .20, 0, 0, 0), fR=(-.22, -.24, 0, -34, 0)); h = pose(hip=(.22, .02, -.13), hy=-18, hp=16, cy=-34, cp=24, cr=-4, head=(0, 18, 10), jaw=24, hR=(-.26, -.28, -.30), eR=(-1, -.8, .2), ax=((-.6, -.5, -.6), (.3, -.4, .85)), hL=(.52, -.06, -.06), sh=((.98, .05, .12), (-.12, 0, 1)), fL=(.46, .18, 0, 0, 0), fR=(-.20, -.24, 0, -28, 34))
    p = seq(n, (0, s), (8, w), (13, w), (17, h), (25, h), (30, but(G1, hip=(.08, 0, -.08), cp=16, fL=(.46, .18, 0, 0, 0), fR=(-.20, -.24, 0, -30, 12))()), (40, s), lead=.5); p = step(step(p, 'L', 12, 17, .10), 'L', 30, 38, .05); return rattle(p, 17, 1.1), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # backhand: the blade is jerked across from low left
    n = 42; s = G2(); w = pose(hip=(.0, .03, -.09), hy=20, hp=8, cy=48, cp=22, cr=-8, head=(24, 16, 12), jaw=10, hR=(.38, .10, -.30), eR=(-.1, -1, .1), ax=((.15, .92, -.35), (.9, -.2, -.2)), hL=(.10, .30, -.32), sh=((.5, .85, 0), (0, 0, 1)), **FW); m = pose(hip=(.05, .0, -.07), hy=-4, hp=4, cy=-4, cp=10, head=(0, 6, 0), jaw=22, hR=(.52, -.18, -.04), eR=(-.1, -.6, -.8), ax=((.95, .05, .20), (.1, -.99, 0)), hL=(.06, .34, -.30), sh=((.4, .9, 0), (0, 0, 1)), fL=(.28, .20, 0, 0, 0), fR=(-.20, -.24, 0, -34, 10)); e = pose(hip=(.02, -.04, -.05), hy=-26, hp=0, cy=-60, cp=-2, cr=10, head=(-34, -2, -16), jaw=26, hR=(.26, -.44, .16), eR=(-.4, -.4, -.8), ax=((.10, -.85, .50), (-.95, -.2, -.1)), hL=(.10, .32, -.30), sh=((.6, .8, 0), (0, 0, 1)), fL=(.28, .20, 0, -6, 0), fR=(-.20, -.24, 0, -44, 0))
    p = seq(n, (0, s), (7, w), (13, w), (17, m), (20, e), (27, e), (31, but(G1, cy=-26, hy=-14)()), (41, G1()), lead=.4); p = blend(p, hold(G1(), n), 1 - ramp(n, 0, 5)); p = step(p, 'L', 12, 17, .05); return rattle(p, 20, .7), dict(hit=17 / (n - 1))
@clip('attack5')
def _():   # straight thrust: pulls the elbow far back, then falls into the stab
    n = 42; s = G1(); w = pose(hip=(-.07, -.02, -.07), hy=-26, hp=2, cy=-52, cp=6, cr=6, head=(-4, 8, -12), jaw=8, hR=(-.16, -.27, -.34), eR=(-1, -.7, .2), ax=((.97, .12, .20), (0, 0, -1)), hL=(.42, -.04, -.18), sh=((1, .1, 0), (0, 0, 1)), fL=(.18, .20, 0, 0, 0), fR=(-.22, -.24, 0, -40, 0)); h = pose(hip=(.24, .02, -.17), hy=20, hp=14, cy=40, cp=22, cr=-6, head=(6, 14, 12), jaw=28, hR=(.55, .06, -.02), eR=(-.2, -1, -.3), ax=((.99, -.02, -.10), (-.1, 0, -1)), hL=(-.16, .34, -.30), eL=(-.8, .7, 0), sh=((.1, .99, 0), (.1, 0, 1)), fL=(.50, .18, 0, 0, 0), fR=(-.20, -.24, 0, -16, 38))
    p = seq(n, (0, s), (8, w), (13, w), (17, h), (25, h), (31, but(G1, hip=(.10, 0, -.09), cp=14, fL=(.50, .18, 0, 0, 0), fR=(-.20, -.24, 0, -30, 14))()), (41, s), lead=.4); p = step(step(p, 'L', 12, 17, .10), 'L', 31, 39, .05); return rattle(p, 17, .8), dict(hit=17 / (n - 1))
@clip('attack6')
def _():   # throws himself into the blow and breaks onto one knee, hauls himself up jerk by jerk
    n = 52; s = G1(); w = pose(hip=(-.04, 0, .0), hy=-10, hp=-8, cy=-22, cp=-18, cr=4, head=(0, -16, -10), jaw=32, hR=(-.10, -.10, .52), eR=(.1, -1, .1), ax=((-.92, .10, .15), (.15, .05, .98)), hL=(.30, .24, -.02), eL=(-.4, 1, -.3), sh=((.85, .4, .3), (-.25, 0, 1)), fL=(.18, .20, 0, 0, 6), fR=(-.20, -.24, 0, -34, 10)); KN = dict(fL=(.46, .20, 0, 4, 0), fR=(-.30, -.20, .02, -14, 74)); h = pose(hip=(.12, .0, -.45), hy=10, hp=18, cy=22, cp=44, cr=-4, head=(6, 34, 8), jaw=20, hR=(.46, .06, -.24), eR=(-.2, -1, .3), ax=((.94, .05, -.28), (-.28, 0, -.95)), hL=(-.06, .40, -.24), eL=(-.6, .9, 0), sh=((.2, .97, .1), (.2, 0, 1)), **KN); u = pose(hip=(.12, .0, -.40), hy=4, hp=10, cy=6, cp=26, cr=6, head=(4, 26, -14), jaw=10, hR=(.30, -.14, -.36), ax=((.70, -.1, -.70), (.7, 0, .7)), hL=(.30, .16, -.32), sh=((.9, .4, 0), (0, 0, 1)), **KN); v_ = pose(hip=(.10, .02, -.22), hy=0, hp=8, cy=-4, cp=22, cr=8, head=(4, 20, -16), jaw=10, hR=(.20, -.20, -.40), ax=((.66, -.1, -.74), (.74, 0, .66)), hL=(.32, .08, -.30), sh=((.95, .3, 0), (0, 0, 1)), fL=(.46, .20, 0, 4, 0), fR=(-.24, -.24, 0, -26, 40))
    p = seq(n, (0, s), (9, w), (15, w), (20, h), (28, h), (32, u), (35, u), (39, v_), (42, v_), (51, s), lead=.6); p = step(step(p, 'L', 13, 19, .14), 'L', 43, 50, .04); return rattle(p, 20, 1.3), dict(hit=20 / (n - 1))
# ------------------------------------------------ being hit: no pain, only bones knocked out of place
@clip('hit1')
def _(): n = 12; r = recoil(n, 1., 3.4, .3); return turn(shift(hold(G1(), n), hip=col(-.035 * r, .01 * r, -.015 * np.abs(r)), hR=col(-.05 * r, -.03 * r, .05 * r), hL=col(-.06 * r, .04 * r, -.02 * r), mis=col(20 * np.abs(r), 0, 0)), body=pitch(-7 * r) * yaw(-15 * r), head=yaw(-34 * r) * roll(14 * r)), {}
@clip('hit2')
def _(): n = 12; r = recoil(n, 1., 3.4, .3); return turn(shift(hold(G1(), n), hip=col(-.02 * r, -.03 * r, -.025 * np.abs(r)), hR=col(.03 * r, -.05 * r, -.05 * r), hL=col(-.04 * r, .06 * r, .03 * r), mis=col(24 * np.abs(r), 0, 0)), body=pitch(8 * r) * yaw(13 * r) * roll(9 * r), head=yaw(18 * r) * pitch(18 * r) * roll(-24 * r)), {}
@clip('hithard')
def _():   # folded backwards, stands bent for a moment like a broken puppet, snaps upright again
    n = 28; F = dict(fL=(.10, .20, 0, 0, -8), fR=(-.40, -.24, 0, -36, 0)); b = pose(hip=(-.17, -.02, -.08), hy=-14, hp=-10, cy=-30, cp=-32, cr=14, head=(-30, -38, 24), jaw=32, hR=(-.10, -.42, .06), ax=((-.4, -.8, .4), (.6, -.5, -.4)), hL=(.16, .40, -.08), sh=((.5, .8, .3), (0, 0, 1)), **F)
    p = seq(n, (0, G1()), (4, b), (12, b), (16, but(G1, hip=(-.10, 0, -.07), cp=16, head=(6, 18, -18), jaw=16, **F)()), (19, but(G1, hip=(-.09, 0, -.07), cp=14, **F)()), (27, G1()), lead=.5); return rattle(step(step(p, 'R', 0, 5, .02, 6), 'L', 19, 26, .05), 16, .7), {}
@clip('block1')
def _(): n = 14; b = G1(hip=(-.02, 0, -.08), cp=10, cy=4, hL=(.42, -.10, -.02), sh=((.94, -.05, .30), (-.3, 0, .95)), head=(2, 16, 0), hR=(-.06, -.30, -.10), ax=((-.1, -.3, .95), (.9, -.3, .1))); r = recoil(n, 1., 3.6, .3); k = ramp(n, 0, 2) * (1 - ramp(n, 7, 13)); return turn(shift(blend(hold(G1(), n), hold(b, n), k), hip=col(-.045 * r, 0, -.02 * np.abs(r)), hL=col(-.10 * r, 0, -.03 * r), mis=col(14 * np.abs(r), 0, 0)), body=pitch(-5 * r), head=pitch(9 * r)), {}
@clip('block2')
def _(): n = 14; b = G1(hip=(.02, .02, -.07), cp=8, cy=-36, hL=(.44, -.20, -.18), sh=((.80, -.58, .05), (0, -.05, 1)), head=(0, 6, 10), jaw=14); r = recoil(n, 1., 3.6, .3); k = ramp(n, 0, 3) * (1 - ramp(n, 7, 13)); return turn(shift(blend(hold(G1(), n), hold(b, n), k), hL=col(-.05 * r, .05 * r, 0)), body=yaw(8 * r), head=yaw(-10 * r)), {}
# ------------------------------------------------ dying
@clip('death', land=17 / FPS)
def _():   # the strings are cut: he drops straight down into himself and tips over as a heap
    n = 48; K = dict(fL=(.22, .24, 0, 14, 30), fR=(-.10, -.26, 0, -44, 60)); a = pose(hip=(.0, 0, -.40), hp=6, cp=20, cr=6, head=(4, 40, -14), jaw=26, hR=(.04, -.20, -.44), ax=((.6, -.75, -.15), (.6, 0, .6)), hL=(.16, .20, -.40), sh=((.7, .7, .1), (0, 0, 1)), **K); b = pose(hip=(-.06, 0, -.78), hp=-8, cp=34, cr=8, head=(6, 62, -16), jaw=30, hR=(.10, -.34, -.30), ax=((.5, -.85, .06), (.4, 0, .9)), hL=(.20, .32, -.26), sh=((.5, .8, .2), (0, 0, 1)), fL=(.40, .28, 0, 26, 10), fR=(.10, -.36, .0, -56, 30))
    f = pose(hip=(-.04, -.06, -.86), hy=-10, hp=20, hr=62, cy=-14, cp=40, cr=74, head=(-20, 60, 70), nk=(-16, 52, 72), jaw=24, cf=1, hR=(.34, .10, -.22), eR=(-.2, -.8, .4), ax=((.8, .5, .0), (.2, 0, .95)), hL=(.36, .10, -.12), eL=(-.4, 1, .2), sh=((.2, .5, .85), (.9, -.3, 0)), fL=(.40, .06, .05, 0, 40), fR=(.24, -.40, .02, -60, 40)); g = settle(f, 'death', .5, 200)
    p = seq(n, (0, G1()), (3, but(G1, head=(4, -12, 8), jaw=30)()), (10, a), (17, b), (21, b), (29, {**g, 'hdR': f['hdR']}), (33, g), (47, g), lead=.5); return shift(p, hip=col(0, 0, .025 * bump(n, 17, 19, 19, 22))), {}
@clip('death2', land=25 / FPS)
def _():   # stands dead still, then falls backwards stiff as a plank
    n = 50; a = pose(hip=(-.02, 0, -.03), hp=-3, cp=-6, head=(0, -16, 10), jaw=34, hR=(.0, -.16, -.55), ax=((.1, -.25, -.96), (.95, 0, .1)), hL=(.10, .16, -.53), sh=((.8, .6, 0), (0, .05, 1)), fL=(.02, .20, 0, 0, 0), fR=(-.12, -.24, 0, -30, 0)); L = dict(cf=1, eR=(-.4, -1, 0), eL=(-.4, 1, 0), hR=(-.04, -.30, -.46), hL=(-.02, .30, -.46), ax=((.05, -.5, -.86), (.3, -.8, .5)), sh=((.95, .30, .0), (0, .05, 1)))
    f = pose(hip=(-1.02, 0, -.87), hp=-88, cp=-88, head=(4, -86, 6), nk=(2, -88, 4), jaw=30, fL=(-.16, .22, .10, 6, -80), fR=(-.16, -.24, .10, -24, -80), **L); g = settle(f, 'death2', .5, 160); m = pose(hip=(-.52, 0, -.16), hp=-36, cp=-38, head=(2, -44, 8), nk=(2, -40, 5), jaw=32, fL=(-.02, .20, .0, 0, -34), fR=(-.14, -.24, .0, -28, -34), **L)
    p = seq(n, (0, G1()), (5, a), (11, a), (20, m), (25, f), (28, {**g, 'hdR': f['hdR']}), (32, g), (49, g), lead=0.); k = bump(n, 25, 28, 28, 32); return turn(shift(p, hip=col(0, 0, .05 * k)), body=pitch(5 * k), head=pitch(12 * k)), {}
@clip('death3', land=33 / FPS)
def _():   # to his knees in two breaks, sits there with hanging skull, then falls onto his face
    n = 62; K = dict(fL=(-.34, .20, .02, 6, 82), fR=(-.38, -.22, .02, -10, 82)); a = pose(hip=(.0, 0, -.22), hp=4, cp=14, cr=10, head=(6, 20, -20), jaw=20, hR=(.06, -.20, -.48), ax=((.4, -.4, -.8), (.8, 0, .4)), hL=(.24, .14, -.38), sh=((.9, .4, 0), (0, 0, 1)), fL=(.18, .22, 0, 6, 10), fR=(-.20, -.24, 0, -30, 40)); b = pose(hip=(.06, 0, -.47), hp=4, cp=18, cr=6, head=(4, 52, -12), nk=(2, 34, -4), jaw=28, hR=(.08, -.22, -.46), ax=((.5, -.6, -.55), (.7, 0, .7)), hL=(.20, .20, -.42), sh=((.75, .65, .1), (0, 0, 1)), **K)
    f = pose(hip=(.36, .02, -.80), hp=74, cp=84, cr=5, head=(22, 74, 18), nk=(12, 80, 8), jaw=20, cf=1, hR=(-.05, -.42, .26), eR=(-.5, -1, 0), ax=((.1, -.5, .85), (.3, .8, .4)), hL=(.0, .38, .20), eL=(-.5, 1, 0), sh=((.95, .1, -.15), (0, .6, .8)), fL=(-.46, .22, .03, 12, 100), fR=(-.50, -.24, .03, -16, 100)); g = settle(f, 'death3', .5, 200)
    p = seq(n, (0, G1()), (5, a), (9, a), (14, b), (24, b), (33, {**g, 'hdR': f['hdR'], 'hL': f['hL']}), (38, g), (61, g), lead=.4); return shift(p, hip=col(0, 0, .03 * bump(n, 33, 35, 35, 39))), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # raises the blade upright before the skull, holds the grave salute, the jaw rattles, the arm drops
    n = 101; r = R1(); u = pose(hip=(0, 0, -.02), cp=-6, cr=2, head=(0, -14, -6), jaw=10, hR=(.22, .10, .02), eR=(-.2, -1, -.5), ax=((.04, .06, 1), (1, 0, 0)), hL=(.14, .18, -.48), sh=((.8, .6, 0), (0, .05, 1)), fL=(.06, .20, 0, 0, 0), fR=(-.10, -.24, 0, -38, 0)); h = but(lambda **k: {**u, **k}, hR=V(.10, -.04, .52), ax=axe((.10, -.06, 1), (1, 0, 0)))(); p = seq(n, (0, r), (6, r), (10, u), (24, u), (28, h), (66, h), (72, r), (100, r), lead=.4); d = dead(r, n, 9, .6); p = shift(p, hip=d['hip'] - r['hip'], mis=col(chatter(n, 28, 62, 20), 0, 0)); return rattle(turn(p, head=roll(ticks(n, 5, 4, 12))), 72, .6), {}
@clip('victory2', True)
def _():   # strikes the coffin lid with the pommel side, four dead slow knocks
    n = 97; F = dict(fL=(.10, .20, 0, 0, 0), fR=(-.14, -.24, 0, -36, 0)); a = pose(hip=(0, 0, -.05), cy=-16, cp=6, cr=5, head=(2, 6, -12), jaw=8, hR=(.16, -.26, .02), ax=((-.1, .15, .98), (.6, .8, 0)), hL=(.36, -.02, -.24), sh=((.95, .1, .05), (0, 0, 1)), **F); h = pose(hip=(.02, 0, -.07), cy=8, cp=12, cr=2, head=(2, 16, -6), jaw=18, hR=(.42, .16, -.02), eR=(-.1, -1, .1), ax=((.35, .55, .75), (.6, .5, -.6)), hL=(.36, -.04, -.26), sh=((.92, -.2, .05), (0, 0, 1)), **F); k = [(0, a)]
    for i in range(4): k += [(i * 24 + 12, a), (i * 24 + 15, h), (i * 24 + 18, h), (i * 24 + 24, a)]
    p = seq(n, *k, lead=.3)
    for i in range(4): p = rattle(p, i * 24 + 15, .5)
    return turn(p, head=yaw(ticks(n, 5, 6, 14))), {}
# ------------------------------------------------ the great flood: the dead do not fear it, but it takes them too
@clip('awe', True)
def _(): n = 91; k = ramp(n, 0, 1) * 0 + bump(n, 34, 38, 60, 64); p = dead(but(R1, cp=-4, head=(4, -24, -10), nk=(3, -16, -4), jaw=22, fL=(.10, .20, 0, 0, 0))(), n, 41, .8); return turn(p, head=roll(20 * k) * yaw(6 * k)), {}
@clip('panic', True)
def _():   # the same hobbling run, arms loose and flung about
    m = 20; n = 3 * (m - 1) + 1; q, v = limp(pose(hip=(.05, 0, -.085), hp=12, cp=22, head=(0, 0, 0), jaw=24, hR=(.0, -.38, -.20), eR=(-.8, -1, .1), ax=((.2, -.8, .5), (.8, 0, -.3)), hL=(.14, .36, -.24), eL=(-.8, 1, .1), sh=((.6, .8, 0), (0, 0, 1))), m, 4.2, .37, .32, .02, .19, .08, yw=(2, -24), dy=.12, ph=.50, kl=dict(strike=-10, off=58), kr=dict(strike=-4, off=40)); p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; k = bump(n, 14, 18, 36, 40); a = 2 * np.pi * .20; w = np.cos(u - a - np.pi)
    p = shift(p, hip=col(0, .038 * np.cos(u - a), .034 * np.cos(2 * u + 1.1)), hR=col(.24 * np.cos(u), 0, .16 * np.sin(u + 4)), hL=col(-.22 * np.cos(u), 0, .14 * np.sin(u + 1))); return turn(p, hipR=yaw(-12 * np.cos(u)) * roll(-6 * np.cos(u - a)), body=yaw(12 * np.cos(u - .3) - 14 * k) * roll(10 * w) * pitch(4 * np.cos(2 * u + .4)), head=yaw(-80 * k) * roll(-8 * w)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = dead(G1(hip=(.03, 0, -.24), hy=-10, hp=12, cy=-14, cp=22, head=(0, 22, -12), hR=(-.10, -.22, -.40), ax=((.3, -.4, -.85), (.9, 0, .3)), hL=(.38, -.08, -.02), sh=((1, .02, -.12), (0, 0, 1)), fL=(.30, .20, 0, 0, 0), fR=(-.32, -.24, 0, -36, 16)), n, 43, .5); return turn(shift(p, hip=col(t(.004, 1), t(.004, 2), 0), mis=col(6 + t(5, 6), 0, 0)), body=pitch(t(.8, 3)), head=roll(t(2, 7))), {}
LO = pose(hip=(0, 0, -.08), cp=8, hR=(.08, -.40, .0), eR=(-.5, -1, -.2), hL=(.14, .40, .0), eL=(-.5, 1, -.2), sh=((.6, .8, .1), (0, 0, 1)), jaw=26, fL=(.10, .20, .26, 6, 36), fR=(-.12, -.24, .28, -14, 38))
@clip('swept', True)
def _(): return loose(LO, 61, 1), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 2), {}
if __name__ == '__main__': write(sys.argv[1:])
