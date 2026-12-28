"""All movements of the orc warrior.  python orc.py [name ...] -> out/orc.json + .bin. A beast: heavy, low, head in front, whole body behind every blow, never quite still."""
import sys, os, json
from omotion import *
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
# ------------------------------------------------ stances (after orcs-krieger-v4-kampfhaltung.png)
W1 = but(pose, hip=(.02, -.01, -.19), hy=-14, hp=4, cy=-14, cp=6, cr=-2, head=(2, 2, 0), jaw=5)
W2 = but(pose, hip=(.04, .02, -.21), hy=-20, hp=8, cy=-26, cp=16, cr=4, head=(3, 6, 4), jaw=9, hR=(-.05, -.46, .16), ax=((.10, -.15, .98), (.95, -.25, -.1)), hL=(.62, -.02, -.22), sh=((1, -.05, .10), (0, 0, 1)), fL=(.36, .48, 0, 20, 0), fR=(-.34, -.50, 0, -44, 0))
W3 = but(pose, hip=(0, 0, -.19), hy=6, hp=6, cy=8, cp=12, cr=0, head=(0, 2, -4), jaw=3, hR=(.10, -.36, -.52), eR=(-.5, -1, .1), ax=((.72, -.42, .30), (.45, -.1, -.9)), hL=(.50, .10, -.42), sh=((1, .35, .0), (0, .12, 1)), fL=(.22, .50, 0, 30, 0), fR=(-.16, -.50, 0, -32, 0))
N1 = but(pose, hip=(0, 0, -.05), hy=4, hp=2, cy=5, cp=4, head=(0, 4, 0), jaw=2, hR=(.06, -.24, -.74), eR=(-.7, -1, .1), ax=((.80, -.35, -.05), (.0, -.1, -1)), hL=(.34, .16, -.60), eL=(-.7, 1, .0), sh=((.86, .55, -.05), (0, .05, 1)), fL=(.12, .36, 0, 20, 0), fR=(-.04, -.36, 0, -24, 0))
N2 = but(N1, hip=(-.01, -.03, -.07), hy=-6, cy=-10, cp=9, head=(4, 0, 5), hR=(.16, -.26, -.62), ax=((.55, -.50, .55), (.55, -.2, -.7)), hL=(.30, .20, -.60), fL=(.18, .34, 0, 16, 0), fR=(-.10, -.38, 0, -30, 0))
N3 = but(N1, hip=(.0, .03, -.04), cy=10, cp=0, cr=3, head=(-4, 2, -4), hR=(.02, -.28, -.75), ax=((.9, -.3, -.25), (-.2, -.1, -1)), hL=(.44, .04, -.46), sh=((1, .2, .05), (0, 0, 1)))
def alive(p0, n, seed, br=2, s=1.):
    """deep breath through the whole trunk, weight rolling from foot to foot, head hunting for a scent"""
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, i, f=(1, 2, 3): noise(n, a * s, seed * 31 + i, f); p = hold(p0, n)
    p = shift(p, hip=col(L(.014, 1), L(.024, 2, (1, 2)), -.012 * b - np.abs(L(.008, 3))), hR=col(L(.016, 4), L(.012, 5), .018 * b + L(.014, 6)), hL=col(L(.010, 7), L(.008, 8), .016 * b + L(.010, 9)), mis=col(2.5 * b + 1.5, 0 * b, 0 * b))
    p = turn(p, hipR=yaw(L(1.8, 10)) * roll(L(1.6, 11)), body=pitch(-2.4 * b + L(1.4, 12)) * yaw(L(2.6, 13)) * roll(L(1.6, 14)), head=yaw(L(5, 15, (1, 2))) * pitch(1.5 * b + L(2, 16)) * roll(L(2.4, 17)))
    p['ax'] = (Ro.from_quat(p['ax']) * pitch(L(3, 18)) * yaw(L(2.5, 19))).as_quat(); return p
@clip('idle', True)
def _(): return alive(N1(), 91, 1, 2), {}
@clip('idle2', True)
def _():   # sniffs along the ground to both sides, snorts, shakes the mane
    n = 121; k = bump(n, 10, 24, 62, 76); y = curve(n, (0, 0), (18, 0), (32, 26), (42, 24), (58, -28), (66, -26), (80, 0), (120, 0)); s = bump(n, 82, 86, 98, 104); w = np.sin(np.arange(n) * 1.25) * s; p = alive(N2(), n, 2, 3); p = shift(p, hip=col(.03 * k, .02 * np.sin(np.radians(y * 3)), -.05 * k), mis=col(10 * bump(n, 78, 81, 84, 90), 0, 0)); return turn(p, body=pitch(13 * k) * yaw(y * .3 + 6 * w), head=yaw(y + 13 * w) * pitch(12 * k - 5 * s) * roll(9 * w)), {}
@clip('idle3', True)
def _():   # rolls the shoulder under the anvil, stamps, growls
    n = 121; k = bump(n, 12, 26, 34, 46); r = np.sin((np.arange(n) - 12) / 34 * 2 * np.pi) * k; up = bump(n, 62, 68, 70, 73); g = bump(n, 70, 78, 96, 108); p = alive(N3(), n, 3, 3); f = p['fR'].copy(); f[:, 2] += .13 * up; f[:, 4] += 18 * bump(n, 61, 66, 68, 72); p['fR'] = f; hit = np.exp(-np.maximum(0, np.arange(n) - 73) / 4.) * (np.arange(n) >= 73)
    p = shift(p, hip=col(0, .05 * bump(n, 56, 64, 70, 82), .03 * up - .05 * hit), mis=col(13 * g, 0, 0), hR=col(0, 0, .10 * k)); return turn(p, body=roll(-7 * r) * pitch(-5 * k + 7 * hit) * yaw(7 * r), head=roll(8 * r) * pitch(-6 * g)), {}
@clip('ready', True)
def _(): return alive(W1(), 61, 4, 2, 1.2), {}
@clip('ready2', True)
def _():   # low, rocks back and forth like before a leap
    n = 85; t = np.arange(n) / (n - 1) * 2 * np.pi; p = alive(W2(), n, 5, 3, 1.1); r = np.sin(3 * t); return turn(shift(p, hip=col(.045 * r, 0, -.02 * np.abs(r)), hR=col(-.03 * r, 0, .03 * r)), body=pitch(3.5 * r)), {}
@clip('ready3', True)
def _():   # beats the rim of the axe against the ground side, threatens, shield opens
    n = 109; p = alive(W3(), n, 6, 3); k = bump(n, 30, 42, 58, 72); s = np.sin(np.arange(n) * .95) * bump(n, 40, 46, 54, 60); p = shift(p, hip=col(.05 * k, 0, -.03 * k), hL=col(-.12 * k, .22 * k, .06 * k), hR=col(.02 * k, -.16 * k, .30 * k), mis=col(24 * k, 0, 0)); return turn(p, body=pitch(5 * k) * yaw(-5 * k), head=pitch(-7 * k) * yaw(4 * s) * roll(5 * s)), {}
# ------------------------------------------------ going
def leg(n, ph, a, duty, lift, x0, y, yw, strike=-14, off=48):
    """one foot over the loop: planted and carried back by the ground, rolled off over the toes, thrown forward"""
    u = (np.arange(n) / (n - 1) + ph) % 1.; f = np.zeros((n, 5)); st = u < duty; s = np.where(st, u / duty, 0); w = np.where(st, 0, (u - duty) / (1 - duty)); f[:, 0] = x0 + np.where(st, a - 2 * a * s, -a + 2 * a * (w * .35 + .65 * ease(w * 1.02))); f[:, 1] = y * (1 + .08 * np.sin(np.pi * w)); f[:, 2] = lift * np.sin(np.pi * np.clip(w, 0, 1) ** .8) * (~st); f[:, 3] = yw
    f[:, 4] = np.where(st, strike * (1 - ease(s / .18)) + off * ease((s - .55) / .45), off + (strike - off) * ease(w * 1.15)); return f
def gait(base, n, a, duty, lift, x0, ph=(0, .5), dy=.33, yw=(12, -14), **k): p = hold(base, n); p['fL'] = leg(n, ph[0], a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, ph[1], a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
@clip('walk', True)
def _():   # prowls: shoulders roll like a gorilla's, the body falls onto every step
    n = 34; p, v = gait(pose(hip=(.03, 0, -.115), cp=12, hp=6, head=(0, 4, 0), jaw=4, hR=(.06, -.28, -.66), eR=(-.7, -1, .1), ax=((.70, -.35, .25), (.4, -.1, -.9)), hL=(.44, .06, -.44), sh=((1, .3, .02), (0, 0, 1))), n, .30, .60, .13, .04); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .050 * np.sin(u - .3 + .35), .022 * np.cos(2 * u - 2.2)), hR=col(.17 * c, 0, .05 * s), hL=col(-.09 * c, 0, .03 * s)); p = turn(p, hipR=yaw(-9 * c) * roll(4.5 * np.sin(u)), body=yaw(11 * np.cos(u - .35)) * roll(-6 * np.sin(u - .1)) * pitch(3 * np.cos(2 * u - 1.6)), head=yaw(-3 * c) * roll(3 * s)); return p, dict(speed=v)
@clip('walk2', True)
def _():   # stalks towards the enemy: axe raised, shield pushed ahead
    n = 36; p, v = gait(pose(hip=(.03, 0, -.15), cp=17, hp=8, cy=-10, head=(2, 6, 0), jaw=10, hR=(-.02, -.44, .20), ax=((.15, -.1, .98), (.95, -.1, -.1)), hL=(.60, -.02, -.24), sh=((1, .05, .08), (0, 0, 1))), n, .31, .60, .11, .04); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .045 * np.sin(u), .020 * np.cos(2 * u - 2.2)), hR=col(.06 * c, 0, .05 * np.cos(2 * u)), hL=col(-.04 * c, 0, .03 * s)); p = turn(p, hipR=yaw(-9 * c) * roll(4 * s), body=yaw(7 * np.cos(u - .3)) * roll(-5 * s) * pitch(2.5 * np.cos(2 * u - 1.6)), head=yaw(-2 * c) * roll(-4 * s)); return p, dict(speed=v)
@clip('run', True)
def _():   # charge: shield as a ram, axe dragged behind, ready to come over
    n = 21; p, v = gait(pose(hip=(.05, 0, -.10), cp=26, hp=14, cy=-8, head=(2, 8, 0), jaw=16, hR=(-.34, -.36, -.30), eR=(-1, -.8, .3), ax=((-.55, -.35, .75), (.2, -.9, -.3)), hL=(.62, -.06, -.20), sh=((1, .0, .12), (0, 0, 1))), n, .43, .36, .24, .02, dy=.27, off=62, strike=-8); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .035 * np.sin(u - .2), .050 * np.cos(2 * u + 1.1)), hR=col(.16 * c, 0, .06 * np.cos(2 * u)), hL=col(-.05 * c, 0, .05 * np.cos(2 * u + .6))); p = turn(p, hipR=yaw(-13 * c) * roll(4 * s), body=yaw(12 * np.cos(u - .3)) * roll(-6 * s) * pitch(4 * np.cos(2 * u + .4)), head=pitch(3 * np.cos(2 * u))); return p, dict(speed=v)
@clip('run2', True)
def _():   # gallops: both arms reach like forelegs, then the hind legs land close together
    n = 23; p, v = gait(pose(hip=(.04, 0, -.13), cp=38, hp=24, head=(0, 6, 0), jaw=14, hR=(.10, -.20, -.60), eR=(-.8, -.9, .3), ax=((.75, -.45, .40), (.45, -.1, -.9)), hL=(.36, .14, -.58), eL=(-.8, 1, .2), sh=((.75, .60, .25), (-.2, .1, 1))), n, .42, .34, .22, .06, ph=(0, .80), dy=.27, off=66, strike=-6); u = np.arange(n) / (n - 1) * 2 * np.pi; c = np.cos(u - .9); q = np.cos(u - 4.3)
    p = shift(p, hip=col(.02 * c, .015 * np.sin(u), .075 * np.cos(u - 4.0)), hR=col(.36 * np.cos(u - 3.7), 0, .14 * np.cos(u - 2.4)), hL=col(.24 * np.cos(u - 4.1), 0, .10 * np.cos(u - 2.8))); p = turn(p, hipR=pitch(-10 * np.cos(u - .8)) * yaw(-5 * np.sin(u)), body=pitch(11 * np.cos(u - 1.3)) * roll(4 * np.sin(u)), head=pitch(-9 * np.cos(u - 1.3))); return p, dict(speed=v)
# ------------------------------------------------ blows: start and end in the stance
def step(p, s, a, b, h=.12, tilt=16):
    n = len(p['hip']); m = (a + b) / 2; k = bump(n, a, m, m, b); f = p['f' + s].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 2, a + (b - a) * .3, a + (b - a) * .35, b - 1); p = dict(p); p['f' + s] = f; return p
def thud(p, i, z=.035, x=0., tw=0., len_=14):
    """the weapon meets something: the whole beast shudders"""
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 3.2) * np.sin(t * 1.55) * (np.arange(n) >= i); return turn(shift(p, hip=col(-x * r, 0, z * r), hR=col(-.03 * r, 0, .05 * r)), body=pitch(-4 * r) * yaw(tw * r), head=pitch(5 * r))
@clip('attack')
def _():   # the blow of the sheet: axe far behind the head, he throws himself forward onto the right foot, axe to the ground, shield flung back
    n = 46; s = W1(); w0 = pose(hip=(-.05, .02, -.20), hy=-22, hp=2, cy=-32, cp=8, cr=4, head=(0, 6, 0), jaw=8, hR=(-.02, -.46, .36), ax=((-.1, -.1, 1), (.98, -.1, .1)), hL=(.62, -.02, -.20), fL=(.32, .48, 0, 20, 0)); w = pose(hip=(-.03, .04, -.03), hy=-24, hp=-10, cy=-38, cp=-18, cr=8, head=(-2, -6, 4), jaw=30, hR=(-.16, -.30, .68), eR=(-.1, -1, .1), ax=((-.86, .1, .28), (.25, .1, .96)), hL=(.60, .10, .02), sh=((.95, .1, .25), (-.2, 0, 1)), fR=(-.32, -.52, 0, -40, 24))
    h = pose(hip=(.27, -.03, -.25), hy=16, hp=22, cy=24, cp=40, cr=-6, head=(4, 14, 0), jaw=26, hR=(.64, .10, -.38), eR=(-.2, -1, .3), ax=((.93, .05, .16), (-.15, 0, -.98)), hL=(-.42, .42, -.02), eL=(-.2, .6, -1), sh=((-.35, .92, .2), (.35, 0, .95)), fL=(.32, .48, 0, 20, 40), fR=(.60, -.46, 0, -14, 0)); hh = pose(hip=(.28, -.03, -.29), hy=18, hp=26, cy=30, cp=46, cr=-7, head=(4, 16, 0), jaw=14, hR=(.62, .14, -.38), eR=(-.2, -1, .3), ax=((.94, .10, .12), (-.12, 0, -.98)), hL=(-.50, .40, .08), eL=(-.2, .6, -1), sh=((-.5, .84, .2), (.35, 0, .95)), fL=(.32, .48, 0, 20, 46), fR=(.60, -.46, 0, -14, 0))
    r = pose(hip=(.14, -.02, -.20), hy=2, hp=12, cy=0, cp=24, head=(2, 6, 0), jaw=8, hR=(.36, -.34, -.34), ax=((.80, -.25, .55), (.55, 0, -.83)), hL=(.20, .34, -.30), sh=((.75, .6, .05), (0, 0, 1)), fL=(.32, .48, 0, 20, 10), fR=(.40, -.42, 0, -20, 10))
    p = seq(n, (0, s), (8, w0), (14, w), (16, w), (19, h), (22, hh), (25, hh), (34, r), (45, s)); p = step(step(p, 'R', 14, 19, .16), 'R', 33, 42, .10); return thud(p, 19), dict(hit=21 / (n - 1))
@clip('attack2')
def _():   # wide mowing cut from the right, the body spins behind it
    n = 44; s = W1(); w = pose(hip=(-.04, -.06, -.18), hy=-34, hp=6, cy=-66, cp=12, cr=8, head=(-8, 6, 6), jaw=12, hR=(-.30, -.62, .06), eR=(-.6, -.6, -.4), ax=((-.55, -.75, .35), (.55, -.80, .0)), hL=(.60, -.10, -.18), sh=((.8, .6, .1), (0, 0, 1)), fR=(-.32, -.42, 0, -50, 0)); m = pose(hip=(.10, -.02, -.22), hy=4, hp=12, cy=-6, cp=22, cr=-4, head=(0, 8, 0), jaw=28, hR=(.62, -.42, -.20), ax=((.86, -.50, -.02), (.50, .86, -.05)), hL=(.10, .52, -.22), sh=((.3, .95, .1), (0, 0, 1)), fL=(.42, .46, 0, 14, 0), fR=(-.32, -.52, 0, -26, 26)); e = pose(hip=(.10, .06, -.21), hy=30, hp=10, cy=52, cp=20, cr=-10, head=(14, 6, -6), jaw=18, hR=(.42, .34, .02), eR=(.3, -1, .1), ax=((.15, .95, .25), (-.95, .2, .1)), hL=(-.36, .52, -.20), sh=((-.4, .9, .1), (0, 0, 1)), fL=(.42, .46, 0, 20, 0), fR=(-.32, -.52, 0, -10, 44)); r = pose(hip=(.05, .02, -.17), hy=8, cy=14, cp=12, head=(4, 4, 0), jaw=6, hR=(.36, -.10, .16), ax=((.35, .45, .82), (.8, -.5, -.1)), hL=(.36, .30, -.30), sh=((.85, .5, .05), (0, 0, 1)), fL=(.38, .47, 0, 14, 0), fR=(-.32, -.52, 0, -30, 14))
    p = seq(n, (0, s), (11, w), (14, w), (18, m), (22, e), (26, e), (34, r), (43, s)); p = step(p, 'L', 13, 18, .09); return thud(p, 18, .01, 0, 5), dict(hit=20 / (n - 1))
@clip('attack3')
def _():   # shield slam: lifts the slab and drives it into the enemy with the shoulder
    n = 42; s = W1(); w = pose(hip=(-.12, .0, -.20), hy=16, hp=2, cy=40, cp=4, cr=-6, head=(4, 6, -4), jaw=8, hR=(-.10, -.40, -.10), ax=((-.2, -.4, .9), (.7, -.7, -.1)), hL=(.16, .22, -.18), sh=((.95, .1, .2), (-.2, 0, 1)), fL=(.18, .38, 0, 14, 0)); h = pose(hip=(.24, .0, -.18), hy=-22, hp=16, cy=-40, cp=28, cr=6, head=(4, 8, 4), jaw=30, hR=(-.42, -.40, -.16), eR=(-.7, -.8, .2), ax=((-.7, -.4, .6), (.3, -.9, -.2)), hL=(.78, -.02, -.02), sh=((.96, .1, .22), (-.2, 0, 1)), fL=(.60, .36, 0, 10, 0), fR=(-.26, -.42, 0, -34, 46)); u = pose(hip=(.20, .0, -.14), hy=-24, hp=8, cy=-44, cp=12, cr=10, head=(2, 0, 4), jaw=22, hR=(-.36, -.46, .04), eR=(-.7, -.8, .1), ax=((-.5, -.4, .75), (.5, -.85, -.1)), hL=(.66, .16, .26), sh=((.80, .35, .48), (-.5, 0, .9)), fL=(.60, .36, 0, 10, 0), fR=(-.26, -.42, 0, -34, 40))
    p = seq(n, (0, s), (10, w), (13, w), (17, h), (19, h), (24, u), (41, s)); p = step(step(p, 'L', 12, 17, .13), 'L', 28, 37, .08); return thud(p, 17, .015, .06), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # backhand ripped up from low left
    n = 44; s = W2(); w = pose(hip=(.02, .06, -.25), hy=26, hp=14, cy=50, cp=30, cr=-8, head=(8, 6, -6), jaw=10, hR=(.44, .28, -.44), eR=(.2, -1, .3), ax=((.10, .92, -.30), (.75, .1, -.65)), hL=(.10, .46, -.30), sh=((.3, .95, .0), (0, 0, 1)), fL=(.36, .48, 0, 22, 0), fR=(-.32, -.52, 0, -20, 30)); m = pose(hip=(.12, .0, -.17), hy=-4, hp=4, cy=4, cp=10, cr=2, head=(0, 2, 0), jaw=30, hR=(.70, -.22, -.12), ax=((.92, .10, .36), (.25, -.95, .1)), hL=(.02, .48, -.28), sh=((.2, .98, .1), (0, 0, 1)), fL=(.42, .46, 0, 14, 0), fR=(-.32, -.52, 0, -34, 14)); e = pose(hip=(.05, -.06, -.09), hy=-28, hp=-6, cy=-52, cp=-12, cr=10, head=(-6, -6, 6), jaw=26, hR=(.06, -.66, .40), eR=(-.3, -.8, -.6), ax=((-.35, -.55, .75), (-.4, -.75, -.5)), hL=(.10, .52, -.16), sh=((.35, .93, .1), (0, 0, 1)), fL=(.42, .46, 0, 6, 0), fR=(-.32, -.52, 0, -50, 0))
    p = seq(n, (0, s), (11, w), (14, w), (18, m), (22, e), (27, e), (43, W1())); p = blend(p, hold(W1(), n), 1 - ramp(n, 0, 6)); p = step(p, 'L', 13, 18, .08); return thud(p, 18, .01, 0, -5), dict(hit=20 / (n - 1))
@clip('attack5')
def _():   # gores: drops the head and rams with tusks and the anvil shoulder
    n = 42; s = W1(); w = pose(hip=(-.16, .0, -.24), hy=-6, hp=12, cy=-4, cp=28, head=(0, 22, 0), jaw=4, hR=(-.36, -.46, -.16), eR=(-.6, -.9, .3), ax=((-.5, -.5, .7), (.4, -.85, -.2)), hL=(.36, .26, -.34), sh=((.8, .6, .05), (0, 0, 1)), fL=(.24, .38, 0, 14, 0)); h = pose(hip=(.28, .0, -.22), hy=8, hp=26, cy=22, cp=44, cr=4, head=(8, 34, 6), nk=(12, 40, 5), jaw=4, hR=(-.46, -.42, -.10), eR=(-.4, -.8, .4), ax=((-.8, -.4, .45), (.2, -.9, -.3)), hL=(-.24, .50, -.20), sh=((-.1, .98, .1), (0, 0, 1)), fL=(.62, .36, 0, 10, 0), fR=(-.22, -.42, 0, -30, 50)); u = pose(hip=(.22, .0, -.07), hy=2, hp=-4, cy=4, cp=-6, cr=-6, head=(-8, -34, -14), nk=(-2, -18, -8), jaw=26, hR=(-.30, -.50, .02), eR=(-.6, -.9, .1), ax=((-.5, -.5, .7), (.4, -.85, -.1)), hL=(.06, .56, -.10), sh=((.2, .96, .1), (0, 0, 1)), fL=(.62, .36, 0, 10, 0), fR=(-.22, -.42, 0, -30, 40))
    p = seq(n, (0, s), (10, w), (13, w), (17, h), (18, h), (23, u), (27, u), (41, s)); p = step(step(p, 'L', 12, 17, .14), 'L', 29, 38, .08); return p, dict(hit=17 / (n - 1))
@clip('attack6')
def _():   # leaps up and comes down with everything he weighs
    n = 52; s = W1(); c = pose(hip=(-.04, 0, -.31), hy=-14, hp=20, cy=-22, cp=34, head=(2, 14, 0), jaw=6, hR=(-.24, -.44, -.30), eR=(-.8, -.9, .2), ax=((-.3, -.5, .8), (.6, -.75, -.2)), hL=(.44, .10, -.36), sh=((.9, .4, .05), (0, 0, 1)), fL=(.24, .38, 0, 14, 0), fR=(-.22, -.42, 0, -30, 14)); a = pose(hip=(.12, 0, .22), hy=-16, hp=-6, cy=-28, cp=-24, cr=4, head=(0, -4, 2), jaw=34, hR=(-.10, -.26, .70), eR=(-.1, -1, .1), ax=((-.90, .05, .30), (.25, 0, .96)), hL=(.40, .36, .24), sh=((.7, .6, .35), (-.3, 0, 1)), fL=(.18, .34, .26, 14, 40), fR=(-.30, -.36, .30, -24, 62)); h = pose(hip=(.20, 0, -.32), hy=8, hp=28, cy=14, cp=46, head=(4, 18, 0), jaw=28, hR=(.62, .04, -.36), eR=(-.2, -1, .3), ax=((.92, .1, .12), (-.15, 0, -.98)), hL=(-.20, .56, -.16), sh=((0, .98, .15), (.2, 0, 1)), fL=(.44, .42, 0, 22, 0), fR=(.30, -.44, 0, -24, 0)); r = pose(hip=(.12, 0, -.20), cy=-2, hp=10, cp=22, head=(2, 6, 0), jaw=8, hR=(.34, -.36, -.30), ax=((.8, -.25, .55), (.55, 0, -.83)), hL=(.34, .28, -.32), sh=((.85, .5, .05), (0, 0, 1)), fL=(.40, .40, 0, 18, 0), fR=(.08, -.43, 0, -30, 14))
    p = seq(n, (0, s), (10, c), (12, c), (17, a), (19, a), (22, h), (28, h), (39, r), (51, s)); p = step(step(p, 'R', 32, 40, .06), 'L', 41, 48, .06); return thud(p, 22, .06), dict(hit=24 / (n - 1), air=1)
# ------------------------------------------------ Gorrak's three spells
@clip('cast')
def _():   # Q, blow all around: coils up, then whirls once around himself with the cleaver at arm's length, cape and chains flying
    n = 38; s = W1(); c = pose(hip=(-.04, .02, -.30), hy=-26, hp=10, cy=-52, cp=22, cr=4, head=(16, 8, 0), jaw=10, hR=(-.42, -.46, -.10), eR=(-.5, -.8, .2), ax=((-.75, -.62, .15), (.55, -.8, 0)), hL=(.48, -.14, -.10), sh=((1, 0, .1), (0, 0, 1)), fL=(.26, .44, 0, 14, 0), fR=(-.24, -.46, 0, -34, 0))
    a = pose(hip=(.0, .05, -.22), hy=10, hp=6, cy=22, cp=16, cr=-10, head=(14, 2, 0), jaw=36, hR=(.22, -.66, .02), eR=(-.4, -.6, .6), ax=((.10, -.99, .02), (.99, .10, 0)), hL=(-.10, .62, .10), eL=(-.5, .7, .5), sh=((.1, .98, .1), (0, 0, 1)), fL=(.10, .40, 0, 14, 0), fR=(-.10, -.42, 0, -20, 26))
    e = pose(hip=(.06, .0, -.28), hy=14, hp=12, cy=40, cp=26, cr=-4, head=(-16, 8, 0), jaw=24, hR=(.56, -.10, -.24), ax=((.62, .72, -.2), (-.7, .7, 0)), hL=(-.14, .52, -.20), sh=((.1, .98, .1), (0, 0, 1)), fL=(.34, .46, 0, 18, 0), fR=(-.28, -.50, 0, -30, 20))
    p = seq(n, (0, s), (7, c), (9, c), (13, a), (22, a), (25, e), (28, e), (37, s)); p = step(step(step(p, 'R', 10, 16, .12), 'L', 14, 20, .12), 'R', 18, 24, .10); f = np.arange(n); return thud(p, 25, .03), dict(hit=16 / (n - 1), spin=360 * ramp(n, 9, 25))
@clip('castw')
def _():   # W, war roar: beats his chest door once, then rears up, arms wide, and bellows until the mane shakes
    n = 56; s = W1(); F = dict(fL=(.16, .46, 0, 24, 0), fR=(-.10, -.46, 0, -28, 0)); c = pose(hip=(.04, 0, -.30), hp=14, cp=34, head=(0, 20, 0), jaw=6, hR=(.24, -.24, -.50), ax=((.75, -.3, .55), (.6, 0, -.8)), hL=(.40, .02, -.44), sh=((1, 0, .05), (0, 0, 1)), **F)
    u = pose(hip=(.02, 0, -.10), hp=-4, cp=-14, head=(0, -22, 0), nk=(0, -18, 0), jaw=40, hR=(-.04, -.62, .34), eR=(-.3, -1, -.2), ax=((.0, -.55, .83), (.95, -.1, 0)), hL=(.04, .70, .16), eL=(-.4, .7, -.8), sh=((.5, .85, .2), (-.1, -.2, 1)), **F)
    p = seq(n, (0, s), (8, c), (12, c), (18, u), (42, u), (55, s)); k = bump(n, 17, 21, 38, 44); w = np.sin(np.arange(n) * 1.15) * k; p = step(p, 'R', 14, 19, .10); p = shift(p, hip=col(0, .010 * w, .008 * w), hR=col(.03 * w, 0, .04 * np.abs(w)), hL=col(-.03 * w, 0, .04 * np.abs(w))); return turn(thud(p, 19, .03), body=yaw(4 * w) * pitch(6 * k), head=yaw(9 * w) * roll(5 * w)), dict(hit=20 / (n - 1))
@clip('ult')
def _():   # R, splits the ground: rears up with cleaver and fist over the head, whole weight down on both
    n = 60; s = W1(); c = pose(hip=(-.08, 0, -.33), hy=-6, hp=20, cy=-8, cp=36, head=(0, 12, 0), jaw=6, hR=(-.20, -.44, -.30), eR=(-.8, -.9, .2), ax=((-.3, -.5, .8), (.6, -.75, -.2)), hL=(.0, .46, -.34), eL=(-.8, .9, .2), sh=((.5, .85, .05), (0, 0, 1)), fL=(.20, .42, 0, 14, 0), fR=(-.22, -.44, 0, -24, 14))
    a = pose(hip=(.06, 0, .16), hy=-4, hp=-8, cy=-6, cp=-28, head=(0, -2, 0), jaw=38, hR=(-.12, -.22, .70), eR=(-.1, -1, .1), ax=((-.90, .05, .35), (.3, 0, .95)), hL=(-.06, .24, .70), eL=(-.1, 1, .1), sh=((.3, .3, .9), (-.8, 0, .4)), fL=(.14, .38, .18, 14, 40), fR=(-.24, -.40, .20, -24, 56))
    h = pose(hip=(.20, 0, -.36), hp=30, cp=50, head=(0, 6, 0), jaw=34, hR=(.64, .06, -.34), eR=(-.2, -1, .3), ax=((.94, .05, .10), (-.12, 0, -.99)), hL=(.60, .02, -.42), eL=(-.2, 1, .3), sh=((.9, .1, -.4), (.4, 0, .9)), fL=(.36, .46, 0, 22, 0), fR=(.16, -.46, 0, -24, 0))
    r = pose(hip=(.10, 0, -.24), hp=12, cp=26, head=(0, 0, 0), jaw=22, hR=(.40, -.30, -.34), ax=((.8, -.25, .50), (.5, 0, -.83)), hL=(.30, .32, -.36), sh=((.8, .6, .05), (0, 0, 1)), fL=(.32, .44, 0, 18, 0), fR=(.0, -.45, 0, -28, 14))
    p = seq(n, (0, s), (11, c), (14, c), (20, a), (23, a), (27, h), (38, h), (48, r), (59, s)); q = np.sin(np.arange(n) * 1.3) * bump(n, 27, 28, 32, 38); p = shift(p, hip=col(0, 0, .012 * q)); p = step(step(p, 'R', 40, 47, .06), 'L', 49, 56, .06); return thud(p, 27, .08), dict(hit=27 / (n - 1), air=1)
# ------------------------------------------------ being hit: he hardly gives way and answers
def recoil(n, peak, f=2.4, z=.35): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(W1(), n), hip=col(-.05 * r, .01 * r, -.03 * np.abs(r)), hR=col(-.06 * r, -.04 * r, .06 * r), hL=col(-.07 * r, .05 * r, -.03 * r), mis=col(22 * np.abs(r), 0, 0)), body=pitch(-9 * r) * yaw(-11 * r), head=yaw(-14 * r) * pitch(5 * r) * roll(6 * r)), {}
@clip('hit2')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(W1(), n), hip=col(-.02 * r, -.04 * r, -.05 * np.abs(r)), hR=col(.03 * r, -.06 * r, -.07 * r), hL=col(-.05 * r, .07 * r, .04 * r), mis=col(16 * np.abs(r), 0, 0)), body=pitch(10 * r) * yaw(12 * r) * roll(7 * r), head=yaw(12 * r) * pitch(8 * r) * roll(-9 * r)), {}
@clip('hithard')
def _():   # thrown back one step, digs the claws in, bellows
    n = 28; b = pose(hip=(-.22, -.02, -.12), hy=-20, hp=-10, cy=-34, cp=-18, cr=8, head=(-18, -8, 10), jaw=26, hR=(-.10, -.60, .10), ax=((-.5, -.6, .6), (.4, -.8, -.3)), hL=(.34, .44, -.10), sh=((.5, .8, .3), (0, 0, 1)), fL=(.24, .38, 0, 14, -10), fR=(-.52, -.42, 0, -40, 0)); g = pose(hip=(-.16, 0, -.24), hy=-14, hp=14, cy=-14, cp=30, head=(2, 8, -4), jaw=32, hR=(-.06, -.56, -.10), ax=((.1, -.7, .7), (.75, -.6, -.2)), hL=(.38, .32, -.30), sh=((.8, .6, .05), (0, 0, 1)), fL=(.24, .38, 0, 14, 0), fR=(-.52, -.42, 0, -40, 0))
    p = seq(n, (0, W1()), (5, b), (8, b), (14, g), (18, g), (27, W1())); return step(step(p, 'R', 0, 5, .08), 'R', 19, 25, .07), {}
@clip('block1')
def _():   # takes it on the slab, high
    n = 15; b = W1(hip=(-.02, 0, -.20), cp=14, cy=8, hL=(.60, -.16, .04), sh=((.92, -.05, .38), (-.4, 0, .92)), head=(2, 12, 0), hR=(-.12, -.46, .10), ax=((-.2, -.3, .93), (.9, -.3, .1))); r = recoil(n, 1., 3.); k = ramp(n, 0, 2) * (1 - ramp(n, 7, 14)); return turn(shift(blend(hold(W1(), n), hold(b, n), k), hip=col(-.05 * r, 0, -.04 * np.abs(r)), hL=col(-.12 * r, 0, -.05 * r)), body=pitch(-5 * r)), {}
@clip('block2')
def _():   # bats the blow aside with the shield, snarling
    n = 15; b = W1(hip=(.03, .02, -.16), cp=10, cy=-34, hL=(.62, -.30, -.26), sh=((.80, -.55, .1), (0, -.1, 1)), head=(4, 4, 6), jaw=20); r = recoil(n, 1., 3.); k = ramp(n, 0, 3) * (1 - ramp(n, 8, 14)); return turn(shift(blend(hold(W1(), n), hold(b, n), k), hL=col(-.06 * r, .06 * r, 0)), body=yaw(7 * r)), {}
# ------------------------------------------------ dying: a big animal goes down
@clip('death', land=24 / FPS)
def _():   # felled: knees break, he crashes onto his face
    n = 50; a = pose(hip=(-.05, 0, -.10), hp=-6, cp=-14, cy=-10, head=(-6, -22, 6), jaw=34, hR=(.10, -.60, .06), ax=((.2, -.8, .5), (.7, -.4, -.6)), hL=(.36, .40, -.20), sh=((.7, .7, .1), (0, 0, 1))); K = dict(fL=(-.42, .30, .03, 8, 84), fR=(-.48, -.32, .03, -10, 84)); k = pose(hip=(.05, 0, -.42), hp=10, cp=16, head=(4, 24, 8), jaw=20, hR=(.16, -.44, -.50), eR=(-.6, -1, 0), ax=((.7, -.6, -.1), (.1, -.2, -1)), hL=(.32, .34, -.46), sh=((.6, .75, .2), (0, 0, 1)), **K)
    f = pose(hip=(.20, .02, -.50), hp=48, cp=56, cr=4, head=(18, 20, 10), nk=(8, 40, 6), jaw=26, cf=1, hR=(-.02, -.62, .34), eR=(-.5, -1, 0), ax=((.1, -.6, .8), (-.1, -.8, -.6)), hL=(.06, .62, .20), eL=(-.4, 1, 0), sh=((.95, .1, -.1), (0, .5, .9)), fL=(-.56, .30, .02, 10, 96), fR=(-.60, -.32, .02, -14, 96)); g = pose(hip=(.20, .02, -.58), hp=50, cp=58, cr=7, head=(30, 30, 24), nk=(14, 46, 14), jaw=18, cf=1, hR=(.02, -.62, .30), eR=(-.5, -1, 0), ax=((.1, -.6, .8), (-.1, -.8, -.6)), hL=(.10, .62, .14), eL=(-.4, 1, 0), sh=((.95, .1, -.1), (0, .5, .9)), fL=(-.66, .34, .0, 16, 108), fR=(-.70, -.36, .0, -20, 108))
    g = settle(g, 'death', .5, 220); f = {**g, 'mis': f['mis']}; p = seq(n, (0, W1()), (6, a), (14, k), (17, k), (24, f), (33, g), (49, g)); b = bump(n, 24, 27, 27, 31); return turn(shift(p, hip=col(0, 0, .05 * b)), hipR=pitch(-5 * b), body=pitch(-4 * b)), {}
@clip('death2', land=30 / FPS)
def _():   # staggers back, arms flung wide, falls like a tree onto his hump and rolls to the side
    n = 58; a = pose(hip=(-.16, 0, -.12), hy=-10, hp=-10, cp=-22, cy=-20, head=(-12, -26, 6), jaw=36, hR=(-.05, -.66, .22), ax=((-.2, -.7, .7), (.6, -.6, -.5)), hL=(.10, .66, .05), sh=((.4, .9, .2), (0, 0, 1)), fL=(.20, .38, 0, 14, -8), fR=(-.56, -.42, 0, -36, 0)); b = pose(hip=(-.42, 0, -.18), hy=4, hp=-20, cp=-34, cy=8, head=(10, -30, -8), jaw=26, hR=(.12, -.66, .20), ax=((.2, -.6, .75), (.7, -.5, -.5)), hL=(.02, .64, .22), sh=((.3, .85, .45), (0, 0, 1)), fL=(-.30, .40, 0, 20, 0), fR=(-.60, -.42, 0, -36, 10))
    L = dict(cf=1, hR=(-.06, -.70, -.10), eR=(-.4, -.6, -.6), ax=((.15, -.95, -.1), (.95, .2, .1)), hL=(.04, .62, .06), eL=(-.5, .6, -.6), sh=((.35, .85, .1), (0, 0, 1))); f = pose(hip=(-.80, .02, -.50), hy=6, hp=-58, cp=-74, cy=6, cr=0, head=(8, -58, 0), nk=(6, -70, 0), jaw=30, fL=(-.12, .44, .12, 22, -34), fR=(-.16, -.44, .04, -36, -10), **L); g = pose(hip=(-.84, .06, -.57), hy=10, hp=-66, hr=-12, cp=-84, cy=10, cr=-16, head=(24, -76, -26), nk=(16, -80, -22), jaw=18, fL=(-.22, .46, .02, 34, -14), fR=(-.16, -.50, .02, -58, -26), **{**L, 'hR': (.30, -.60, .10), 'ax': ((.55, -.80, .1), (.8, .55, 0))})
    g = settle(g, 'death2', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis'], 'fL': f['fL'], 'hL': f['hL']}; p = seq(n, (0, W1()), (6, a), (15, b), (18, b), (30, f), (34, f), (42, g), (57, g)); p = step(step(p, 'R', 1, 6, .08), 'L', 7, 14, .12); return shift(p, hip=col(0, 0, .04 * bump(n, 30, 33, 33, 37))), {}
@clip('death3', land=36 / FPS)
def _():   # sinks onto one knee, props himself on the shield, roars once more, tips over sideways
    n = 66; K = dict(fL=(.26, .40, 0, 18, 0), fR=(-.46, -.34, .03, -14, 80)); a = pose(hip=(0, -.02, -.33), hy=-8, hp=12, cy=-6, cp=28, head=(0, 28, 6), jaw=12, hR=(.10, -.44, -.52), eR=(-.6, -1, 0), ax=((.75, -.55, -.05), (0, -.1, -1)), hL=(.50, .10, -.42), sh=((1, .2, .1), (0, 0, 1)), **K); b = pose(hip=(0, -.02, -.31), hy=-8, hp=4, cy=-10, cp=4, head=(4, -24, -4), jaw=38, hR=(.02, -.60, -.28), ax=((.3, -.8, .4), (.6, -.3, -.7)), hL=(.52, .10, -.32), sh=((1, .2, .1), (0, 0, 1)), **K)
    L = dict(cf=1, hR=(.55, .34, -.24), eR=(-.2, -.9, -.4), ax=((.75, .1, -.6), (-.6, .1, -.75)), hL=(.62, .02, .06), eL=(-.6, .5, -.4), sh=((.15, .97, .0), (.6, -.1, .8))); f = pose(hip=(.02, .26, -.40), hy=10, hp=14, hr=-58, cy=12, cp=16, cr=-66, head=(10, 14, -56), nk=(10, 16, -62), jaw=22, fL=(.24, .30, .02, 10, 20), fR=(-.30, -.10, .06, -10, 60), **L); g = pose(hip=(.02, .30, -.46), hy=12, hp=14, hr=-68, cy=14, cp=16, cr=-80, head=(14, 24, -84), nk=(12, 20, -80), jaw=14, fL=(.24, .30, .02, 14, 24), fR=(-.24, -.04, .06, -8, 62), **L)
    g = settle(g, 'death3'); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis'], 'hR': f['hR'] + [0, -.2, .1]}
    return seq(n, (0, W1()), (8, a), (13, a), (20, b), (25, b), (36, f), (40, f), (46, g), (65, g)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # arms wide, chest out, bellows at the sky and shakes himself
    n = 101; F = dict(fL=(.10, .44, 0, 26, 0), fR=(-.04, -.44, 0, -28, 0)); r = pose(hip=(0, 0, -.12), cp=10, head=(0, 2, 0), jaw=6, hR=(.10, -.44, -.40), ax=((.5, -.6, .6), (.6, -.4, -.7)), hL=(.36, .30, -.42), sh=((.8, .6, .05), (0, 0, 1)), **F); c = pose(hip=(.04, 0, -.22), hp=10, cp=30, head=(0, 22, 0), jaw=8, hR=(.26, -.26, -.50), ax=((.75, -.3, .55), (.6, 0, -.8)), hL=(.42, .10, -.44), sh=((1, .2, .05), (0, 0, 1)), **F); u = pose(hip=(-.02, 0, -.03), hp=-8, cp=-22, head=(0, -34, 0), nk=(0, -30, 0), jaw=38, hR=(-.02, -.50, .58), eR=(-.3, -1, -.3), ax=((.05, -.35, .94), (.95, -.1, 0)), hL=(.10, .70, .22), eL=(-.4, .7, -.8), sh=((.55, .80, .25), (-.1, -.2, 1)), **F)
    p = seq(n, (0, r), (12, c), (15, c), (22, u), (62, u), (74, c), (80, but(lambda **q: r)()), (100, r)); k = bump(n, 22, 27, 56, 64); w = np.sin(np.arange(n) * 1.05) * k; b = alive(r, n, 9, 4, .5); p = shift(p, hip=b['hip'] - r['hip'] + col(0, .012 * w, .008 * w), hR=col(.03 * w, 0, .05 * np.abs(w))); return turn(p, body=yaw(4 * w) * roll(1.5 * w), head=yaw(9 * w) * roll(6 * w)), {}
@clip('victory2', True)
def _():   # stamps left and right and hammers the axe on the shield
    n = 81; F = dict(fL=(.08, .46, 0, 30, 0), fR=(.0, -.46, 0, -30, 0)); a = pose(hip=(0, 0, -.18), cp=14, cy=-14, head=(0, 6, 0), jaw=22, hR=(.24, -.40, .24), ax=((.1, .25, .96), (.45, .9, -.2)), hL=(.62, -.10, -.14), sh=((.85, -.40, .2), (0, 0, 1)), **F); h = pose(hip=(.02, 0, -.23), cp=22, cy=12, head=(0, 10, 0), jaw=8, hR=(.62, .16, -.02), eR=(.1, -1, .1), ax=((.55, .75, .35), (.25, .5, -.85)), hL=(.60, -.12, -.16), sh=((.85, -.45, .25), (0, 0, 1)), **F); k = [(0, a)]
    for i in range(4): k += [(i * 20 + 9, h), (i * 20 + 11, h), (i * 20 + 20, a)]
    p = seq(n, *k); s = np.array([1, -1, 1, -1]);
    for i in range(4): e = i * 20; f = 'fL' if i % 2 else 'fR'; q = p[f].copy(); q[:, 2] += .17 * bump(n, e, e + 6, e + 7, e + 10); q[:, 4] += 20 * bump(n, e, e + 4, e + 6, e + 10); p[f] = q; sw = (-1 if i % 2 else 1) * bump(n, e, e + 5, e + 8, e + 16); p = turn(shift(p, hip=col(0, .06 * sw, 0)), hipR=roll(-6 * sw), body=roll(-5 * sw), head=roll(7 * sw))
    return p, {}
# ------------------------------------------------ the great flood
def loose(p0, n, seed):
    """limp body in the water: arms and legs drift behind the turning trunk"""
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(p0(hip=(0, 0, -.12), cp=8, hR=(.10, -.52, .02), eR=(-.4, -1, -.2), hL=(.20, .52, .02), eL=(-.4, 1, -.2), sh=((.6, .8, .1), (0, 0, 1)), jaw=30, fL=(.10, .30, .34, 10, 38), fR=(-.12, -.32, .38, -14, 40)), n)
    p = shift(p, hR=col(w(.26, 3.4), w(.10, 4), w(.36, 5)), hL=col(w(.24, 0), w(.10, 1), w(.36, 2)), fL=col(w(.34, 1), w(.08, 2), w(.16, 3), 0 * u, w(18, 1)), fR=col(w(.34, 4.2), w(.08, 0), w(.16, 6), 0 * u, w(18, 4)), mis=col(w(8, 2, 2), 0, 0)); p['ax'] = (Ro.from_quat(p['ax']) * pitch(w(30, 2)) * yaw(w(24, 3))).as_quat(); return turn(p, body=pitch(w(18, 0)) * yaw(w(14, 2)) * roll(w(10, 3)), head=pitch(w(20, 5)) * roll(w(18, 1)))
@clip('awe', True)
def _():   # drops the snarl: axe hangs, slab sinks, he straightens up and stares at the wall of water, sniffs, gives ground
    n = 91; k = bump(n, 30, 48, 58, 80); s = np.sin(np.arange(n) * 2.2) * bump(n, 8, 12, 20, 26); p = alive(but(N1, hip=(-.05, 0, -.02), hp=-6, cp=-12, head=(8, -26, 0), nk=(4, -22, 0), jaw=20, hR=(.0, -.30, -.76), hL=(.24, .30, -.62), fL=(.10, .38, 0, 22, 0), fR=(-.16, -.40, 0, -28, 0))(), n, 41, 4, .9); return turn(shift(p, hip=col(-.06 * k, 0, 0 * k), mis=col(8 * k, 0, 0)), body=pitch(-5 * k), head=pitch(-6 * k + 1.5 * s) * yaw(8 * k)), {}
@clip('panic', True)
def _():   # flees on all he has, the axe flung about, looks back every third stride
    m = 20; n = 3 * (m - 1) + 1; p, v = gait(pose(hip=(.05, 0, -.10), cp=20, hp=12, head=(0, 2, 0), jaw=26, hR=(.02, -.50, -.10), eR=(-.8, -1, .2), ax=((.2, -.6, .8), (.8, -.4, -.4)), hL=(.26, .48, -.20), eL=(-.8, 1, .1), sh=((.6, .8, .0), (0, 0, 1))), m, .46, .34, .26, .02, dy=.27, off=62, strike=-8); p = {q: np.concatenate([x[:-1]] * 3 + [x[:1]]) for q, x in p.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u); k = bump(n, 14, 24, 34, 46)
    p = shift(p, hip=col(0, .040 * np.sin(u - .2), .055 * np.cos(2 * u + 1.1)), hR=col(.30 * c, 0, .16 * np.sin(u + 4)), hL=col(-.28 * c, 0, .14 * np.sin(u + 1))); return turn(p, hipR=yaw(-13 * c) * roll(4 * s), body=yaw(13 * np.cos(u - .3) - 20 * k) * roll(-8 * s) * pitch(4 * np.cos(2 * u + .4)), head=yaw(-44 * k) * pitch(3 * np.cos(2 * u) - 10 * k)), dict(speed=v)
@clip('brace', True)
def _():   # digs the claws in behind the slab, head down, trembles, growls
    n = 61; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); p = alive(pose(hip=(.04, 0, -.30), hy=-12, hp=14, cy=-14, cp=26, head=(0, 14, 0), jaw=12, hR=(-.10, -.40, -.42), eR=(-.8, -1, .2), ax=((.6, -.5, -.4), (.3, -.1, -.9)), hL=(.50, -.16, .06), sh=((1, .02, -.16), (0, 0, 1)), fL=(.40, .46, 0, 16, 0), fR=(-.42, -.50, 0, -44, 0)), n, 43, 3, .5); return turn(shift(p, hip=col(t(.005, 1), t(.005, 2), .015 * k), hL=col(0 * k, t(.006, 4), t(.006, 5) - .04 * k), mis=col(12 * k, 0, 0)), body=pitch(t(.7, 3)), head=pitch(-14 * k)), {}
@clip('swept', True)
def _(): return loose(pose, 61, 1), {}
@clip('swept2', True)
def _(): return loose(pose, 71, 2), {}
if __name__ == '__main__':
    import clips as K; m = np.array(MESH['v']); K._V, K._J, K._W = m[:, :3], m[:, 3:7].astype(int), m[:, 7:]; K._dom = K._J[np.arange(len(m)), K._W.argmax(1)]; K.I, K.H = I, H
    want = sys.argv[1:] or list(C); G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); out = D + '/out'; os.makedirs(out, exist_ok=True); js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); data = []; at = 0
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, e = fn()
        if name not in ('cast', 'castw', 'ult', 'victory') and name[:5] not in ('swept', 'death'):      # no shield: the free hand hangs lower and further out, open, so the furnace door stays in sight
            h = p['hL'].copy(); k_ = np.clip((h[:, 0] - .15) / .35, 0, 1); h += k_[:, None] * np.array([-.20, .30, -.22])
            if name in ('run', 'run2'): c_ = np.cos(np.linspace(0, 2 * np.pi, len(h))); h += np.outer(c_, [-.24, 0, 0]) + np.outer(np.abs(c_), [0, 0, .08]) - np.array([.10, 0, 0])
            p['hL'] = h
        e = {**meta, **e}; air = e.pop('air', 0); spin = e.pop('spin', None); dead = name.startswith('death'); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else 1., .35 if dead else 1., 0. if dead else 1.); assert np.isfinite(M).all(), name
        if spin is not None: Z = yaw(spin).as_matrix(); M = np.einsum('fij,fbjk->fbik', Z, M)
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .25))
        print(f"      {name}: wrist twist L {TW['L']:.0f} R {TW['R']:.0f}, leg too short by {max(MISS.values()) * 100:.0f} cm"); R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T
        if name.startswith('swept'): pass
        elif air: z = K.lowest(R, T, ~np.isin(K._dom, [I(x) for x in ('itemL', 'itemR', 'skirtF', 'skirtB', 'handR', 'clawR', 'foreR')])); T = T.copy(); T[..., 1] += np.maximum(.004 - z, 0)[:, None]
        else: T = K.ground('run' if name[:3] in ('run', 'pan') else 'dead' if dead else name, R, T, loop)
        name.startswith('swept') or K.items(name, R, T, loop); data.append(np.concatenate([R, T[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(out + '/orc.bin'); json.dump(js, open(out + '/orc.json', 'w'), indent=1); print(at, 'pictures', round(at / FPS, 1), 's'); print([(c['name'], c['frames'], c.get('speed')) for c in js['clips'] if c.get('speed')])
