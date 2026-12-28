"""All movements of the Greentusk ogre.  python oger_bew.py [name ...] -> out/oger.json + .bin
A walking furnace: short thick legs, long arms, belly first. He waddles, everything takes him a moment to start and to stop, and then the ground shakes."""
import sys, os, json
from omotion import *
import orc_b as B
from orc_b import alive, leg, step, thud, recoil
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
def gait(base, n, a, duty, lift, x0, ph=(0, .5), dy=.44, yw=(16, -18), **k): p = hold(base, n); p['fL'] = leg(n, ph[0], a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, ph[1], a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
P0 = but(pose, hip=(0, 0, -.05), cp=3, head=(0, -4, 0), hR=(.26, -.26, -.86), eR=(-.6, -1, .1), ax=((.76, -.30, -.56), (-.55, 0, -.82)), hL=(.28, .34, -1.0), eL=(-.6, 1, .1), fL=(.08, .48, 0, 16, 0), fR=(-.08, -.48, 0, -18, 0))
SCHULTER = dict(hR=(.40, -.10, -.44), eR=(-.4, -1, -.3), ax=((-.42, -.34, .84), (-.85, 0, -.42)))      # hammer over the right shoulder, clear of the chimney
W1 = but(P0, hip=(.02, 0, -.10), hy=-10, hp=3, cy=-14, cp=9, cr=-2, head=(2, -2, 0), jaw=9, hR=(.30, -.42, -.30), eR=(-.3, -1, -.4), ax=((.30, -.34, .89), (.95, 0, -.30)), hL=(.66, .20, -.52), eL=(-.3, 1, -.3), fL=(.18, .50, 0, 16, 0), fR=(-.16, -.50, 0, -26, 0))
W2 = but(W1, hip=(.0, .02, -.13), hy=-16, cy=-24, cp=12, cr=3, head=(4, 0, 3), hR=(.58, .06, -.46), ax=((.50, -.52, .69), (.8, .1, -.55)), gr=(1, -.46, 0))
W3 = but(W1, hy=4, cy=8, cp=13, cr=0, head=(0, 0, -4), jaw=5, hR=(.44, -.30, -.80), ax=((.80, -.42, -.40), (-.4, 0, -.9)), hL=(.60, .30, -.62), fL=(.12, .50, 0, 20, 0), fR=(-.10, -.50, 0, -22, 0))
N1 = P0
N2 = but(P0, hip=(-.02, -.03, -.05), cy=-6, cp=6, head=(6, 0, 4), hR=(.62, -.34, -.40), eR=(-.3, -1, .2), ax=((.20, -.22, -.95), (.96, 0, .20)), hL=(.24, .36, -1.0))      # leans on the anvil
N3 = but(P0, cp=1, cr=2, head=(-4, -4, -3), **SCHULTER)
def bauch(p, k): return shift(p, hip=col(0, 0, -.012 * k))
@clip('idle', True)
def _(): return alive(N1(), 101, 1, 2, .9), {}
@clip('idle2', True)
def _():   # leans on the anvil, scratches the belly beside the grate, yawns
    n = 131; k = bump(n, 14, 28, 66, 82); s = np.sin(np.arange(n) * .62) * bump(n, 28, 34, 58, 66); g = bump(n, 84, 94, 104, 116); p = alive(N2(), n, 2, 3, .7); p = shift(p, hL=col(.42 * k + .02 * s, -.05 * k, .30 * k + .07 * s), mis=col(30 * g, 0, 0)); return turn(p, body=pitch(3 * k - 5 * g), head=pitch(10 * k - 14 * g) * yaw(12 * k) * roll(6 * k)), {}
@clip('idle3', True)
def _():   # shifts the hammer on the shoulder, stamps, snorts
    n = 121; k = bump(n, 14, 24, 28, 38); up = bump(n, 60, 68, 70, 74); hit = np.exp(-np.maximum(0, np.arange(n) - 74) / 5.) * (np.arange(n) >= 74); g = bump(n, 74, 82, 96, 108); p = alive(N3(), n, 3, 3, .8); f = p['fL'].copy(); f[:, 2] += .15 * up; f[:, 4] += 14 * bump(n, 59, 65, 68, 73); p['fL'] = f
    p = shift(p, hip=col(0, -.07 * bump(n, 52, 64, 70, 84), -.04 * hit), hR=col(.02 * k, 0, .10 * k), mis=col(14 * g, 0, 0)); return turn(p, body=roll(5 * bump(n, 52, 64, 70, 84)) * pitch(-4 * k + 5 * hit), head=pitch(-8 * g) * roll(-6 * k)), {}
@clip('ready', True)
def _(): return alive(W1(), 71, 4, 2, 1.), {}
@clip('ready2', True)
def _():   # two hands on the haft, sways the weight from leg to leg
    n = 91; t = np.arange(n) / (n - 1) * 2 * np.pi; r = np.sin(2 * t); p = alive(W2(), n, 5, 2, .7); return turn(shift(p, hip=col(0, .05 * r, -.015 * np.abs(r))), body=roll(-4 * r)), {}
@clip('ready3', True)
def _():   # beats on the belly grate with the left fist, growls
    n = 111; p = alive(W3(), n, 6, 3, .9); k = bump(n, 26, 36, 66, 78); s = np.sin((np.arange(n) - 36) * .63) * bump(n, 34, 38, 62, 68); return turn(shift(p, hL=col(.24 * k + .10 * s, -.34 * k, .12 * k + .03 * s), mis=col(20 * k, 0, 0), hip=col(0, 0, -.012 * np.maximum(-s, 0))), body=pitch(-4 * k), head=pitch(-8 * k) * roll(4 * s)), {}
# ------------------------------------------------ going
def watschel(p, n, hipy=.07, rl=5., yw=8., bob=.018, ph=-.3):
    u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u); p = shift(p, hip=col(0, hipy * np.sin(u - ph * -1 + .1), bob * np.cos(2 * u - 2.1)))
    return turn(p, hipR=yaw(-yw * c) * roll(rl * .7 * np.sin(u)), body=yaw(yw * .8 * np.cos(u - .4)) * roll(-rl * 1.4 * np.sin(u - .15)) * pitch(2 * np.cos(2 * u - 1.5)), head=roll(rl * .8 * s) * yaw(-2 * c))
@clip('walk', True)
def _():   # waddles, hammer over the shoulder, the free arm swings low
    n = 37; p, v = gait(but(P0, hip=(.02, 0, -.10), hp=4, cp=8, head=(0, 0, 0), jaw=5, **SCHULTER, hL=(.24, .36, -.98))(), n, .25, .62, .10, .02); c = np.cos(np.arange(n) / (n - 1) * 2 * np.pi); return shift(watschel(p, n), hL=col(-.24 * c, .02 * np.abs(c), .06 * np.abs(c)), hR=col(0, 0, .02 * np.cos(2 * np.arange(n) / (n - 1) * 2 * np.pi - 2))), dict(speed=v)
@clip('walk2', True)
def _():   # goes at the enemy: hammer raised in the right, the left paw open in front
    n = 37; p, v = gait(but(W1, hip=(.03, 0, -.12), hy=0, cy=-6, cp=13, fL=(0, 0, 0, 0, 0))(), n, .25, .62, .09, .02); c = np.cos(np.arange(n) / (n - 1) * 2 * np.pi); return shift(watschel(p, n, .06, 4., 7.), hL=col(-.06 * c, 0, .03 * np.abs(c)), hR=col(.05 * c, 0, .03 * np.abs(c))), dict(speed=v)
@clip('run', True)
def _():   # a boulder gets going: belly ahead, hammer trailing on the right
    n = 23; p, v = gait(but(P0, hip=(.05, 0, -.10), hp=9, cy=-6, cp=18, head=(0, -2, 0), jaw=18, hR=(-.22, -.44, -.62), eR=(-1, -.8, .2), ax=((-.62, -.60, .50), (.2, -.8, -.5)), hL=(.50, .26, -.66), eL=(-.8, 1, .1))(), n, .36, .42, .17, .02, dy=.40, off=56, strike=-6); u = np.arange(n) / (n - 1) * 2 * np.pi; c = np.cos(u)
    p = shift(watschel(p, n, .05, 5., 11., 0.), hip=col(0, 0, .045 * np.cos(2 * u + 1.0)), hL=col(-.34 * c, 0, .12 * np.abs(c)), hR=col(.10 * c, 0, .05 * np.cos(2 * u))); return turn(p, body=pitch(3 * np.cos(2 * u + .4))), dict(speed=v)
@clip('run2', True)
def _():   # charge with the hammer high in both hands
    n = 23; p, v = gait(but(W1, hip=(.05, 0, -.10), hy=0, hp=8, cy=-10, cp=15, head=(2, -2, 0), jaw=30, hR=(.34, -.02, .30), ax=((-.20, -.52, .83), (.9, 0, .2)), gr=(1, -.48, 0))(), n, .36, .42, .17, .02, dy=.40, off=56, strike=-6); u = np.arange(n) / (n - 1) * 2 * np.pi; p = shift(watschel(p, n, .05, 5., 9., 0.), hip=col(0, 0, .045 * np.cos(2 * u + 1.0)), hR=col(0, 0, .04 * np.cos(2 * u + .4))); return turn(p, body=pitch(3 * np.cos(2 * u + .4))), dict(speed=v)
# ------------------------------------------------ blows: start and end in the stance
VOR = dict(fL=(.20, .50, 0, 16, 0), fR=(.32, -.50, 0, -14, 0))
@clip('attack')
def _():   # the great blow: both hands, the anvil comes over the right shoulder and into the ground
    n = 50; s = W1(); g = dict(gr=(1, -.48, 0)); w0 = W1(hip=(-.04, .02, -.14), cy=-24, cp=10, hR=(.36, -.10, .02), ax=((.05, -.45, .89), (.95, 0, 0)), **g)
    w = W1(hip=(-.07, .03, -.03), hy=-16, hp=-6, cy=-26, cp=-13, cr=6, head=(-2, -14, 4), jaw=32, hR=(.16, -.02, .72), eR=(-.1, -1, .2), ax=((-.58, -.46, .67), (.6, -.1, .75)), fR=(-.16, -.50, 0, -30, 18), **g)
    h = W1(hip=(.20, -.02, -.20), hy=8, hp=15, cy=10, cp=33, cr=-4, head=(2, 4, 0), jaw=26, hR=(.86, .30, -.34), eR=(-.2, -1, .3), ax=((.80, .02, -.60), (-.6, 0, -.8)), gr=(1, -.42, 0), fL=(.20, .50, 0, 16, 26), fR=(.32, -.50, 0, -14, 0)); hh = W1(hip=(.21, -.02, -.23), hy=9, hp=17, cy=12, cp=37, cr=-4, head=(2, 6, 0), jaw=14, hR=(.86, .30, -.36), eR=(-.2, -1, .3), ax=((.79, .02, -.61), (-.6, 0, -.8)), gr=(1, -.42, 0), fL=(.20, .50, 0, 16, 28), fR=(.32, -.50, 0, -14, 0))
    r = W1(hip=(.10, 0, -.14), hy=0, hp=8, cy=-4, cp=18, head=(2, 0, 0), jaw=8, hR=(.62, -.10, -.46), ax=((.80, -.25, .54), (.5, 0, -.85)), fL=(.20, .50, 0, 16, 6), fR=(.16, -.50, 0, -20, 6), gr=(.4, -.45, 0))
    p = seq(n, (0, s), (9, w0), (16, w), (18, w), (22, h), (25, hh), (29, hh), (38, r), (49, s)); p = step(step(p, 'R', 16, 22, .14), 'R', 36, 46, .09); return thud(p, 22, .045), dict(hit=22 / (n - 1))
@clip('attack2')
def _():   # mows: the hammer at arm's length once across everything in front
    n = 48; s = W1(); w = W1(hip=(-.03, -.06, -.12), hy=-24, cy=-52, cp=8, cr=7, head=(-10, -2, 6), jaw=12, hR=(-.12, -.86, -.34), eR=(-.7, -.5, -.3), ax=((-.55, -.82, .15), (.82, -.55, 0)), hL=(.66, .02, -.42)); m = W1(hip=(.08, 0, -.15), hy=2, hp=7, cy=-4, cp=16, cr=-4, head=(0, 0, 0), jaw=30, hR=(.86, -.44, -.52), ax=((.88, -.44, -.14), (.44, .88, 0)), hL=(.12, .70, -.50), fL=(.28, .50, 0, 12, 0)); e = W1(hip=(.07, .06, -.15), hy=22, hp=5, cy=42, cp=14, cr=-9, head=(12, -2, -6), jaw=18, hR=(.80, .26, -.32), eR=(.2, -1, .1), ax=((.30, .94, .10), (-.94, .30, .1)), hL=(-.36, .62, -.46), fL=(.28, .50, 0, 20, 0), fR=(-.16, -.50, 0, -12, 30)); r = W1(hip=(.03, .02, -.13), hy=2, cy=8, cp=12, hR=(.60, .0, -.10), ax=((.35, .30, .88), (.9, -.2, -.3)), hL=(.42, .40, -.60), fL=(.24, .50, 0, 14, 0), fR=(-.16, -.50, 0, -26, 10))
    p = seq(n, (0, s), (12, w), (15, w), (20, m), (24, e), (28, e), (37, r), (47, s)); p = step(p, 'L', 14, 20, .08); return thud(p, 20, .01, 0, 6), dict(hit=21 / (n - 1))
@clip('attack3')
def _():   # swats with the free paw, claws spread
    n = 42; s = W1(); w = W1(hip=(-.04, .05, -.12), hy=14, cy=34, cp=6, cr=-8, head=(10, -4, -6), jaw=10, hL=(-.02, .82, .14), eL=(-.6, .6, -.4), hR=(.40, -.30, -.40)); h = W1(hip=(.14, .02, -.14), hy=-16, hp=8, cy=-30, cp=20, cr=6, head=(-2, 0, 4), jaw=32, hL=(1.0, .10, -.34), eL=(-.1, 1, .3), hR=(-.10, -.48, -.40), ax=((-.1, -.6, .79), (.9, -.3, -.1)), fL=(.40, .48, 0, 8, 0), fR=(-.16, -.50, 0, -30, 34)); e = W1(hip=(.13, .0, -.14), hy=-22, hp=8, cy=-46, cp=20, cr=8, head=(-6, 0, 6), jaw=20, hL=(.78, -.30, -.56), eL=(.1, 1, .2), hR=(-.16, -.50, -.36), ax=((-.2, -.6, .77), (.9, -.3, -.1)), fL=(.40, .48, 0, 8, 0), fR=(-.16, -.50, 0, -30, 34))
    p = seq(n, (0, s), (11, w), (14, w), (18, h), (22, e), (25, e), (41, s)); p = step(step(p, 'L', 13, 18, .10), 'L', 29, 38, .07); return thud(p, 18, .012, .03, 5), dict(hit=18 / (n - 1))
@clip('attack4')
def _():   # rams with the glowing belly
    n = 44; s = W1(); w = W1(hip=(-.16, 0, -.18), hy=0, hp=9, cy=0, cp=24, head=(0, 8, 0), jaw=6, hR=(-.10, -.52, -.50), ax=((.0, -.60, .80), (.9, 0, 0)), hL=(-.06, .58, -.62), eL=(-.8, 1, 0)); h = W1(hip=(.34, 0, -.04), hy=4, hp=-14, cy=6, cp=-17, head=(0, -16, 0), jaw=36, hR=(-.36, -.70, -.34), eR=(-.8, -.8, .2), ax=((-.35, -.72, .60), (.8, -.4, 0)), hL=(-.32, .76, -.30), eL=(-.8, .8, .2), fL=(.50, .46, 0, 14, 0), fR=(.02, -.50, 0, -26, 38)); u = W1(hip=(.26, 0, -.12), hp=4, cy=0, cp=6, head=(0, -6, 0), jaw=20, hR=(-.10, -.62, -.40), ax=((-.1, -.6, .79), (.9, -.2, 0)), hL=(.10, .66, -.56), fL=(.50, .46, 0, 14, 0), fR=(.02, -.50, 0, -26, 14))
    p = seq(n, (0, s), (11, w), (14, w), (19, h), (21, h), (28, u), (43, s)); p = step(step(step(step(p, 'L', 13, 18, .12), 'R', 15, 21, .06), 'L', 28, 35, .07), 'R', 34, 41, .07); return thud(p, 19, .03, .06), dict(hit=19 / (n - 1))
@clip('attack5')
def _():   # stamps the enemy into the ground
    n = 46; s = W1(); L = dict(fL=(.10, .44, 0, 12, 0)); w = W1(hip=(-.02, .16, -.03), hy=-4, hp=-4, cy=-8, cp=2, cr=12, hr=7, head=(0, 4, 8), jaw=14, hR=(.24, -.62, -.10), ax=((.1, -.62, .78), (.95, 0, -.1)), hL=(.36, .66, -.40), fR=(.24, -.46, .40, -10, 12), **L); h = W1(hip=(.14, -.06, -.20), hy=2, hp=10, cy=4, cp=26, cr=-5, head=(0, 8, -2), jaw=30, hR=(.20, -.66, -.44), ax=((.3, -.6, .74), (.9, 0, -.3)), hL=(.44, .62, -.60), fR=(.40, -.48, 0, -12, 0), **L)
    p = seq(n, (0, s), (12, w), (16, w), (20, h), (25, h), (45, s)); p = step(step(p, 'L', 4, 10, .04), 'R', 30, 40, .10); return thud(p, 20, .06), dict(hit=20 / (n - 1))
@clip('attack6')
def _():   # upwards: drags the anvil over the ground and rips it up in both hands
    n = 50; s = W1(); w = W1(hip=(-.03, -.06, -.20), hy=-22, hp=8, cy=-44, cp=24, cr=8, head=(-8, 0, 4), jaw=8, hR=(.10, -.44, -.86), eR=(-.8, -.8, .1), ax=((-.30, -.80, -.45), (.6, .2, -.75)), hL=(.50, .10, -.70)); m = W1(hip=(.10, 0, -.16), hy=0, hp=6, cy=2, cp=16, head=(0, 0, 0), jaw=30, hR=(.90, .06, -.62), ax=((.94, -.10, -.33), (-.33, 0, .94)), gr=(1, -.46, 0), fL=(.28, .50, 0, 12, 0)); e = W1(hip=(.10, .05, -.04), hy=14, hp=-6, cy=24, cp=-10, cr=-6, head=(4, -12, -4), jaw=36, hR=(.62, .34, .34), eR=(0, -1, .2), ax=((.36, .30, .88), (-.9, 0, .4)), gr=(1, -.48, 0), fL=(.28, .50, 0, 12, 0), fR=(-.16, -.50, 0, -24, 26)); r = W1(hip=(.04, .02, -.12), cy=2, cp=8, hR=(.52, .0, -.06), ax=((.10, -.10, .99), (.98, 0, -.1)), gr=(.6, -.46, 0), fL=(.24, .50, 0, 14, 0), fR=(-.16, -.50, 0, -26, 8))
    p = seq(n, (0, s), (13, w), (17, w), (22, m), (26, e), (30, e), (39, r), (49, s)); p = step(p, 'L', 16, 22, .07); return thud(p, 22, .01, 0, -5), dict(hit=22 / (n - 1))
# ------------------------------------------------ being hit: the fat takes most of it
@clip('hit1')
def _(): n = 14; r = recoil(n, 1., 2.0); return turn(shift(hold(W1(), n), hip=col(-.04 * r, .01 * r, -.02 * np.abs(r)), hR=col(-.05 * r, -.04 * r, .05 * r), hL=col(-.08 * r, .06 * r, -.03 * r), mis=col(20 * np.abs(r), 0, 0)), body=pitch(-7 * r) * yaw(-8 * r), head=yaw(-10 * r) * pitch(3 * r) * roll(6 * r)), {}
@clip('hit2')
def _(): n = 14; r = recoil(n, 1., 2.0); return turn(shift(hold(W1(), n), hip=col(-.02 * r, -.04 * r, -.03 * np.abs(r)), hR=col(.03 * r, -.06 * r, -.06 * r), hL=col(-.05 * r, .07 * r, .04 * r), mis=col(15 * np.abs(r), 0, 0)), body=pitch(6 * r) * yaw(9 * r) * roll(6 * r), head=yaw(9 * r) * pitch(4 * r) * roll(-8 * r)), {}
@clip('hithard')
def _():   # one stamping step back, arms rowing, then he bellows
    n = 32; b = W1(hip=(-.18, -.02, -.08), hy=-14, hp=-8, cy=-24, cp=-14, cr=7, head=(-12, -14, 8), jaw=26, hR=(.0, -.70, .06), ax=((-.2, -.6, .77), (.8, -.4, -.2)), hL=(.42, .62, -.06), fL=(.18, .50, 0, 16, -10), fR=(-.40, -.50, 0, -34, 0)); g = W1(hip=(-.10, 0, -.17), hy=-8, hp=8, cy=-10, cp=20, head=(2, -4, -4), jaw=34, hR=(.10, -.60, -.36), ax=((.2, -.6, .77), (.9, -.2, -.3)), hL=(.50, .46, -.50), fL=(.18, .50, 0, 16, 0), fR=(-.40, -.50, 0, -34, 0))
    p = seq(n, (0, W1()), (6, b), (9, b), (16, g), (21, g), (31, W1())); return step(step(p, 'R', 0, 6, .07), 'R', 22, 29, .07), {}
QUER = dict(hR=(.66, -.18, -.16), eR=(-.2, -1, -.2), ax=((.12, .96, .24), (.9, -.1, .3)), gr=(1, .50, 0))
@clip('block1')
def _():   # haft across, takes it with both arms
    n = 17; b = W1(hip=(-.02, 0, -.13), cy=2, cp=8, head=(2, 4, 0), **QUER); r = recoil(n, 1., 2.6); k = ramp(n, 0, 5) * (1 - ramp(n, 8, 16)); return turn(shift(blend(hold(W1(), n), hold(b, n), k), hip=col(-.05 * r, 0, -.03 * np.abs(r)), hR=col(-.08 * r, 0, -.03 * r)), body=pitch(-4 * r)), {}
@clip('block2')
def _():   # lets the belly grate take it, arms aside, grins
    n = 17; b = W1(hip=(.05, 0, -.08), cy=0, cp=-8, hp=-5, head=(0, -8, 0), jaw=24, hR=(.10, -.70, -.30), ax=((.05, -.6, .8), (.95, 0, 0)), hL=(.20, .72, -.44)); r = recoil(n, 1., 2.6); k = ramp(n, 0, 3) * (1 - ramp(n, 8, 16)); return turn(shift(blend(hold(W1(), n), hold(b, n), k), hip=col(-.07 * r, 0, -.02 * np.abs(r))), body=pitch(4 * r)), {}
# ------------------------------------------------ dying: the furnace topples
KN = dict(fL=(-.22, .40, .03, 10, 80), fR=(-.26, -.40, .03, -12, 80))
@clip('death', land=30 / FPS)
def _():   # knees give, he hits the ground with the belly and rocks on it
    n = 60; a = W1(hip=(-.05, 0, -.08), hp=-5, cp=-12, cy=-10, head=(-6, -22, 6), jaw=34, hR=(.10, -.68, -.02), ax=((.1, -.8, .58), (.7, -.4, -.6)), hL=(.44, .56, -.24)); k = P0(hip=(.06, 0, -.34), hp=10, cp=14, head=(4, 10, 8), jaw=20, hR=(.30, -.56, -.62), ax=((.6, -.75, -.25), (-.2, -.1, -1)), hL=(.40, .44, -.70), **KN)
    L = dict(cf=1, hR=(.30, -.66, .30), eR=(-.4, -1, 0), ax=((.65, -.72, .2), (-.6, -.5, -.6)), hL=(.36, .72, .34), eL=(-.4, 1, 0), fL=(-.52, .42, .05, 14, 104), fR=(-.56, -.42, .05, -16, 104)); f = P0(hip=(.30, .02, -.20), hp=62, cp=74, cr=3, head=(12, 44, 8), nk=(6, 60, 5), jaw=28, **L); g = P0(hip=(.30, .02, -.22), hp=74, cp=84, cr=5, head=(26, 58, 14), nk=(12, 72, 8), jaw=16, **L)
    g = settle(g, 'death', .5, 160); f = {**g, 'mis': f['mis']}; q = {**g, 'chR': (Ro.from_quat(g['chR']) * pitch(-5)).as_quat().reshape(4), 'hip': g['hip'] + [0, 0, .015]}; p = seq(n, (0, W1()), (8, a), (18, k), (21, k), (30, f), (38, q), (46, g), (59, g)); b = bump(n, 30, 33, 33, 38); return turn(shift(p, hip=col(0, 0, .035 * b)), body=pitch(-3 * b)), {}
@clip('death2', land=36 / FPS)
def _():   # staggers back, sits down heavily, tips over to the side
    n = 70; a = W1(hip=(-.12, 0, -.08), hp=-8, cp=-18, cy=-16, head=(-10, -24, 6), jaw=36, hR=(.05, -.80, .02), ax=((-.1, -.7, .7), (.6, -.6, -.5)), hL=(.20, .80, -.02), fL=(.18, .50, 0, 16, -6), fR=(-.40, -.50, 0, -34, 0)); b = P0(hip=(-.34, 0, -.52), hp=-12, cp=4, head=(4, 6, -6), jaw=22, hR=(.36, -.62, -.44), ax=((.6, -.75, -.15), (0, -.2, -1)), hL=(.34, .62, -.62), fL=(.34, .52, .03, 26, -34), fR=(.30, -.52, .03, -30, -34))
    L = dict(cf=1, hR=(.50, .02, -.70), eR=(-.3, -.9, -.2), ax=((.75, .1, -.6), (-.6, .1, -.75)), hL=(.62, .24, -.52), eL=(-.5, .8, -.2)); f = P0(hip=(-.30, -.10, -.30), hy=-8, hp=4, hr=64, cy=-10, cp=8, cr=74, head=(-10, 6, 62), nk=(-8, 6, 68), jaw=26, fL=(.30, .14, .40, 10, 10), fR=(.24, -.30, .04, -10, 10), **L); g = P0(hip=(-.30, -.12, -.34), hy=-10, hp=6, hr=76, cy=-12, cp=10, cr=86, head=(-14, 14, 84), nk=(-10, 12, 84), jaw=14, fL=(.24, .06, .34, 12, 14), fR=(.12, -.26, .04, -10, 14), **L)
    g = settle(g, 'death2', .5, 160); f = {**g, 'mis': f['mis'], 'hdR': f['hdR']}; p = seq(n, (0, W1()), (7, a), (18, b), (24, b), (36, f), (44, g), (69, g)); p = step(p, 'R', 1, 7, .08); bb = bump(n, 18, 20, 20, 24); return shift(p, hip=col(0, 0, .03 * bb + .04 * bump(n, 36, 39, 39, 43))), {}
@clip('death3', land=42 / FPS)
def _():   # leans on the hammer, roars once more at the sky, slides down over it
    n = 76; H_ = dict(hR=(.74, .02, -.42), eR=(-.3, -1, .2), ax=((.12, 0, -.99), (.99, 0, .12))); a = P0(hip=(.0, 0, -.22), hp=8, cp=20, head=(0, 14, 6), jaw=12, hL=(.36, .44, -.90), **H_); b = P0(hip=(.02, 0, -.10), hp=-4, cp=-8, head=(4, -26, -4), jaw=40, hL=(.20, .74, -.40), **H_)
    k = P0(hip=(.04, .04, -.34), hp=12, cp=18, cr=-8, head=(4, 20, -8), jaw=20, hL=(.50, .40, -.66), hR=(.72, .06, -.36), ax=((.3, .1, -.95), (.95, 0, .3)), **KN); L = dict(cf=1, hR=(.62, .20, -.10), eR=(-.2, -.9, -.4), ax=((.7, .3, -.6), (-.6, .1, -.75)), hL=(.40, .44, -.30), eL=(-.5, .8, -.4), fL=(-.40, .30, .06, 10, 60), fR=(-.46, -.20, .20, -10, 60)); f = P0(hip=(.10, .26, -.28), hp=16, hr=-62, cp=20, cr=-72, head=(10, 16, -58), nk=(8, 16, -66), jaw=22, **L); g = P0(hip=(.10, .28, -.32), hp=18, hr=-76, cp=22, cr=-88, head=(14, 22, -86), nk=(10, 20, -86), jaw=14, **L)
    g = settle(g, 'death3', .5, 160); f = {**g, 'mis': f['mis'], 'hdR': f['hdR']}; return seq(n, (0, W1()), (9, a), (13, a), (20, b), (26, b), (34, k), (42, f), (50, g), (75, g)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # drums on the grate until sparks should fly, then bellows with the hammer held high
    n = 111; F = dict(fL=(.08, .50, 0, 24, 0), fR=(-.06, -.50, 0, -26, 0)); r = P0(hip=(0, 0, -.09), cp=5, head=(0, -4, 0), jaw=8, hR=(.40, -.30, -.66), ax=((.55, -.45, .70), (.8, 0, -.6)), hL=(.62, .02, -.70), **F); u = P0(hip=(-.02, 0, -.04), hp=-6, cp=-13, head=(0, -26, 0), nk=(0, -20, 0), jaw=39, hR=(.20, -.30, .84), eR=(-.2, -1, 0), ax=((.05, -.42, .90), (.95, 0, 0)), hL=(.24, .86, .16), eL=(-.3, .7, -.6), **F)
    p = seq(n, (0, r), (34, r), (44, u), (82, u), (100, r), (110, r)); t = np.arange(n); k = bump(n, 2, 6, 28, 34); s = np.sin(t * .75) * k; e = bump(n, 44, 48, 74, 82); w = np.sin(t * 1.0) * e; p = shift(p, hL=col(.14 * s, 0, .04 * s), hip=col(0, .012 * w, .008 * w - .014 * np.maximum(-s, 0)), hR=col(0, 0, .05 * np.abs(w))); return turn(p, body=yaw(3 * w) * pitch(1.5 * s), head=yaw(7 * w) * roll(5 * w + 3 * s)), {}
@clip('victory2', True)
def _():   # stamps from one leg to the other and swings the hammer over his head
    n = 91; F = dict(fL=(.08, .50, 0, 26, 0), fR=(.0, -.50, 0, -28, 0)); a = P0(hip=(0, 0, -.09), cp=2, head=(0, -8, 0), jaw=26, hR=(.20, -.26, .74), eR=(-.2, -1, 0), ax=((.1, -.55, .83), (.95, 0, 0)), hL=(.44, .60, -.30), **F); p = hold(a, n); t = np.arange(n)
    for i in range(6): e = i * 15; f = 'fL' if i % 2 else 'fR'; q = p[f].copy(); k = bump(n, e, e + 6, e + 7, e + 11); q[:, 2] += .15 * k; q[:, 4] += 14 * k; p[f] = q; sw = (-1 if i % 2 else 1) * bump(n, e, e + 5, e + 8, e + 14); hit = np.exp(-np.maximum(0, t - e - 11) / 3.) * (t >= e + 11) * (t < e + 15); p = turn(shift(p, hip=col(0, .09 * sw, -.03 * hit), hL=col(0, 0, .10 * sw), hR=col(0, 0, .06 * np.abs(sw))), hipR=roll(5 * sw), body=roll(9 * sw), head=roll(-4 * sw))
    return p, {}
# ------------------------------------------------ the great flood
def loose(n, seed):
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(P0(hip=(0, 0, -.08), cp=6, hR=(.30, -.70, -.30), eR=(-.4, -1, -.2), hL=(.30, .70, -.30), jaw=30, fL=(.08, .42, .20, 10, 30), fR=(-.10, -.44, .22, -14, 32)), n)
    p = shift(p, hR=col(w(.28, 3.4), w(.08, 4), w(.36, 5)), hL=col(w(.26, 0), w(.08, 1), w(.40, 2)), fL=col(w(.22, 1), w(.06, 2), w(.08, 3), 0 * u, w(16, 1)), fR=col(w(.22, 4.2), w(.06, 0), w(.08, 6), 0 * u, w(16, 4)), mis=col(w(8, 2, 2), 0, 0)); p['ax'] = (Ro.from_quat(p['ax']) * pitch(w(26, 2)) * yaw(w(20, 3))).as_quat(); return turn(p, body=pitch(w(14, 0)) * yaw(w(12, 2)) * roll(w(9, 3)), head=pitch(w(14, 5)) * roll(w(14, 1)))
@clip('awe', True)
def _():   # the jaw drops, the hammer sinks, half a step back
    n = 91; k = bump(n, 30, 48, 58, 80); p = alive(P0(hip=(-.04, 0, -.03), hp=-4, cp=-8, head=(6, -24, 0), nk=(3, -16, 0), jaw=26), n, 41, 4, .8); return turn(shift(p, hip=col(-.05 * k, 0, 0), mis=col(8 * k, 0, 0), hL=col(.05 * k, .10 * k, .22 * k)), body=pitch(-4 * k), head=pitch(-4 * k) * yaw(8 * k)), {}
@clip('panic', True)
def _():   # runs as fast as the short legs allow, hammer flung about, looks back
    m = 19; n = 3 * (m - 1) + 1; p, v = gait(P0(hip=(.05, 0, -.10), hp=8, cp=13, head=(0, -6, 0), jaw=30, hR=(.20, -.70, -.20), eR=(-.8, -1, .2), ax=((.1, -.7, .7), (.9, -.2, -.3)), hL=(.36, .70, -.30), eL=(-.8, 1, .1)), m, .37, .40, .18, .02, dy=.40, off=56, strike=-6); p = {q: np.concatenate([x[:-1]] * 3 + [x[:1]]) for q, x in p.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u); k = bump(n, 14, 24, 32, 44)
    p = shift(p, hip=col(0, .05 * np.sin(u - .2), .045 * np.cos(2 * u + 1.0)), hR=col(.28 * c, 0, .16 * np.sin(u + 4)), hL=col(-.30 * c, 0, .18 * np.sin(u + 1))); return turn(p, hipR=yaw(-11 * c) * roll(4 * s), body=yaw(10 * np.cos(u - .3) - 16 * k) * roll(-8 * s), head=yaw(-34 * k) * pitch(-6 * k)), dict(speed=v)
@clip('brace', True)
def _():   # rams the anvil into the ground, hangs on to the haft with both hands
    n = 61; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); p = alive(P0(hip=(.0, 0, -.16), hp=8, cp=18, head=(0, 6, 0), jaw=12, hR=(.76, .20, -.34), eR=(-.3, -1, .1), ax=((.10, .10, -.99), (.99, 0, .1)), gr=(1, -.45, 45), fL=(.22, .52, 0, 16, 0), fR=(-.22, -.52, 0, -30, 0)), n, 43, 3, .4); return turn(shift(p, hip=col(t(.005, 1), t(.005, 2), .012 * k), mis=col(14 * k, 0, 0)), body=pitch(t(.7, 3)), head=pitch(-12 * k)), {}
@clip('swept', True)
def _(): return loose(61, 1), {}
@clip('swept2', True)
def _(): return loose(71, 2), {}
def eine(name):
    import clips as K; m = np.array(MESH['v']); K._V, K._J, K._W = m[:, :3], m[:, 3:7].astype(int), m[:, 7:]; K._dom = K._J[np.arange(len(m)), K._W.argmax(1)]; K.I, K.H = I, H; G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]])
    fn, loop, meta = C[name]; p, e = fn(); e = {**meta, **e}; dead = name.startswith('death'); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else 1., .35 if dead else 1., 0. if dead else 1.); assert np.isfinite(M).all(), name
    if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .25))
    msg = f"      {name}: wrist twist L {TW['L']:.0f} R {TW['R']:.0f}, leg short {max(MISS.values()) * 100:.0f} cm, left hand off the haft {GREIF['miss'] * 100:.0f} cm"; R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T
    if not name.startswith('swept'): T = K.ground('run' if name[:3] in ('run', 'pan') else 'dead' if dead else name, R, T, loop); K.items(name, R, T, loop)
    return name, np.concatenate([R, T[..., None]], -1).astype('<f4'), loop, e, msg
if __name__ == '__main__':
    from multiprocessing import get_context
    want = sys.argv[1:] or list(C); out = D + '/out'; os.makedirs(out, exist_ok=True)
    with get_context('fork').Pool(int(os.environ.get('N', '4'))) as pool: A = pool.map(eine, [n for n in C if n in want], 1)
    js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); data = []; at = 0
    for name, M, loop, e, msg in A: print(msg); data.append(M); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(out + '/oger.bin'); json.dump(js, open(out + '/oger.json', 'w'), indent=1); print(at, 'pictures', [(c['name'], c['speed']) for c in js['clips'] if c.get('speed')])
