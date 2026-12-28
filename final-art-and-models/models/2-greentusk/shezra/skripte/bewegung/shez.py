"""All movements of Shezra, the orc blade dancer. python shez.py [name ...] -> out/shezra.json + .bin. A hunting cat with a long glaive: narrow track, the hips lead, every blow is a turn of the whole body.
hR: place of the right hand on the haft from the right shoulder, ax: (towards the blade, blade normal) both in the chest's heading; gr: (left hand on the haft 0..1, distance on the haft); hL: free left hand from its shoulder"""
import sys, os, json
from smotion import *
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
UP, DN = (0, 0, 1), (0, 0, -1)      # blade flat, edge to her left / to her right
P0 = dict(hR=(.24, .02, -.46), ax=((.42, .80, .30), (-.1, -.3, 1)), hL=(.20, .10, -.50), eR=(-.5, -1, -.3), eL=(-.4, 1, -.5), sh=((1, 0, 0), UP), gr=(1, .36), fL=(.22, .13, 0, 6, 0), fR=(-.22, -.15, 0, -34, 6))
S1 = but(pose, **{**P0, **dict(hip=(0, 0, -.13), hy=-20, hp=6, cy=-26, cp=10, head=(0, 0, 0), jaw=4)})
S2 = but(S1, hip=(.02, .0, -.25), hy=-28, hp=14, cy=-46, cp=24, head=(2, 4, 6), jaw=9, hR=(-.10, -.20, -.30), ax=((-.22, -.94, .24), (.1, .3, 1)), gr=(0, .36), hL=(.46, -.04, -.30), fL=(.34, .16, 0, 8, 0), fR=(-.30, -.17, 0, -44, 14))      # low, claw ahead, blade held far behind
S3 = but(S1, hip=(0, 0, -.10), hy=12, cy=20, cp=6, cr=-3, head=(0, 2, -5), hR=(.26, .08, -.36), ax=((.30, -.94, .10), (.1, 0, 1)), gr=(1, -.34), fL=(.12, .14, 0, 22, 0), fR=(-.16, -.14, 0, -18, 6))   # blade out to her right, left hand at the lower end
N1 = but(pose, **{**P0, **dict(hip=(-.01, .035, -.045), hy=8, hr=5, cy=-4, cp=2, cr=-3, head=(-10, 2, -5), jaw=2, hR=(.40, .02, -.44), ax=((-.04, -.56, .83), (.80, .30, .50)), gr=(1, .34), fL=(.02, .09, 0, 10, 0), fR=(.06, -.15, 0, -26, 10))})
N2 = but(N1, hip=(-.02, -.035, -.06), hy=-10, hr=-5, cy=-14, cr=4, head=(8, 4, 6), hR=(.10, -.16, -.62), ax=((.72, -.62, .12), (0, 0, 1)), gr=(0, .3), hL=(.02, .12, -.60), fL=(.08, .15, 0, 28, 10), fR=(-.02, -.09, 0, -16, 0))
N3 = but(N1, hip=(0, .03, -.05), hy=4, cy=6, cp=-2, hR=(.12, .12, -.02), ax=((-.60, -.72, .34), (-.3, .1, 1)), eR=(.2, -1, -.6), gr=(0, .3), hL=(.02, .20, -.58))     # glaive across the shoulder
def alive(p0, n, seed, br=2, s=1.):
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, i, f=(1, 2, 3): noise(n, a * s, seed * 31 + i, f); p = hold(p0, n); sw = L(1., 2, (1, 2))
    p = shift(p, hip=col(L(.007, 1), .020 * sw, -.007 * b - np.abs(L(.005, 3))), hR=col(L(.010, 4), L(.008, 5), .008 * b + L(.008, 6)), hL=col(L(.012, 7), L(.010, 8), .008 * b + L(.012, 9)), mis=col(1.2 * b + .8, 0 * b, 0 * b))
    p = turn(p, hipR=yaw(L(1.8, 10)) * roll(2.6 * sw), body=pitch(-1.4 * b + L(1.0, 12)) * yaw(L(2.2, 13)) * roll(-2.0 * sw), head=yaw(L(4, 15, (1, 2))) * pitch(L(1.6, 16)) * roll(L(2.0, 17) + 1.2 * sw))
    p['ax'] = (Ro.from_quat(p['ax']) * pitch(L(1.8, 18)) * yaw(L(2., 19))).as_quat(); return p
@clip('idle', True)
def _(): return alive(N1(), 91, 1, 2), {}
@clip('idle2', True)
def _():   # weight on the other hip, looks slowly round over both shoulders, tosses the mane
    n = 121; y = curve(n, (0, 0), (16, 0), (32, 34), (46, 32), (62, -36), (74, -34), (90, 0), (120, 0)); k = bump(n, 12, 26, 72, 88); s = bump(n, 90, 95, 101, 110); w = np.sin(np.arange(n) * .9) * s; p = alive(N2(), n, 2, 3); p = shift(p, hip=col(0, .035 * np.sin(np.radians(y * 2.4)), -.02 * k), mis=col(9 * bump(n, 88, 92, 100, 108), 0, 0)); return turn(p, body=yaw(y * .30 + 5 * w) * pitch(4 * k), hipR=yaw(y * .12), head=yaw(y + 16 * w) * pitch(5 * k - 12 * s) * roll(12 * w)), {}
@clip('idle3', True)
def _():   # the glaive spins once in her hands and comes to rest again
    n = 121; k = bump(n, 14, 26, 74, 90); a = 720 * ramp(n, 22, 78); p = alive(N1(), n, 3, 3, .8); q = hold(N1(hR=(.42, .02, -.30), gr=(0, .3), hL=(.12, .26, -.44), cp=6, eR=(-.4, -1, -.4), head=(-6, 2, 4)), n); o = blend(p, q, k); r = Ro.from_quat(o['ax']); o['ax'] = (roll(-a) * r).as_quat(); return turn(o, body=yaw(-7 * np.sin(np.radians(a)) * k), hipR=roll(3 * np.sin(np.radians(a / 2)) * k)), {}
@clip('ready', True)
def _(): return alive(S1(), 61, 4, 2, 1.2), {}
@clip('ready2', True)
def _():   # low on her haunches, claw ahead, sways like a snake
    n = 85; t = np.arange(n) / (n - 1) * 2 * np.pi; p = alive(S2(), n, 5, 3, 1.); r = np.sin(2 * t); return turn(shift(p, hip=col(.02 * np.cos(2 * t), .05 * r, -.02 * np.abs(r)), hL=col(.05 * np.sin(3 * t), .05 * r, .03 * np.cos(3 * t))), body=roll(-4 * r) * yaw(4 * r), head=roll(5 * r)), {}
@clip('ready3', True)
def _():   # draws a slow lying eight with the blade
    n = 109; t = np.arange(n) / (n - 1) * 2 * np.pi; p = alive(S3(), n, 6, 3); a = 46 * np.sin(t); b = 16 * np.sin(2 * t); p['ax'] = (yaw(a) * pitch(b) * Ro.from_quat(p['ax'])).as_quat(); p = shift(p, hip=col(0, .035 * np.sin(t), -.02 * np.cos(2 * t)), hR=col(.03 * np.cos(2 * t) - .03, .05 * np.sin(t), .03 * np.sin(2 * t))); return turn(p, body=yaw(12 * np.sin(t)), hipR=yaw(8 * np.sin(t)) * roll(4 * np.sin(t))), {}
# ------------------------------------------------ going
def leg(n, ph, a, duty, lift, x0, y, yw, strike=8, off=46):
    """lands on the ball, never on the heel"""
    u = (np.arange(n) / (n - 1) + ph) % 1.; f = np.zeros((n, 5)); st = u < duty; s = np.where(st, u / duty, 0); w = np.where(st, 0, (u - duty) / (1 - duty)); f[:, 0] = x0 + np.where(st, a - 2 * a * s, -a + 2 * a * (w * .35 + .65 * ease(w * 1.02))); f[:, 1] = y * (1 + .5 * np.sin(np.pi * w)); f[:, 2] = lift * np.sin(np.pi * np.clip(w, 0, 1) ** .8) * (~st); f[:, 3] = yw
    f[:, 4] = np.where(st, strike * (1 - ease(s / .25)) + off * ease((s - .55) / .45), off + (strike - off) * ease(w * 1.15)); return f
def gait(base, n, a, duty, lift, x0, ph=(0, .5), dy=.06, yw=(6, -6), **k): p = hold(base, n); p['fL'] = leg(n, ph[0], a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, ph[1], a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
CARRY = dict(hR=(.06, -.14, -.66), eR=(-.8, -1, 0), ax=((.88, -.46, -.02), (0, 0, 1)), gr=(0, .3), hL=(.02, .14, -.58), eL=(-.9, 1, 0))
@clip('walk', True)
def _():   # one foot before the other, hips swing, glaive carried low at her side
    n = 31; p, v = gait(pose(**{**P0, **CARRY, **dict(hip=(.02, 0, -.075), cp=5, hp=4, head=(0, 2, 0), jaw=2)}), n, .30, .60, .12, .03); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .042 * np.sin(u + .05), .018 * np.cos(2 * u - 2.2)), hR=col(.07 * c, 0, .015 * s), hL=col(-.20 * c, -.03 * np.abs(c), .05 * np.abs(c))); return turn(p, hipR=yaw(-12 * c) * roll(8 * np.sin(u)), body=yaw(9 * np.cos(u - .3)) * roll(-5 * np.sin(u - .1)) * pitch(1.5 * np.cos(2 * u - 1.6)), head=yaw(-3 * c) * roll(2 * s)), dict(speed=v)
@clip('walk2', True)
def _():   # stalks: deep, blade ready across the body
    n = 34; p, v = gait(S1(hip=(.03, 0, -.19), hy=-8, hp=10, cy=-16, cp=17, head=(0, 4, 0), jaw=7), n, .31, .60, .12, .03, dy=.09); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .030 * s, .014 * np.cos(2 * u - 2.2)), hR=col(.03 * c, 0, .02 * np.cos(2 * u))); return turn(p, hipR=yaw(-10 * c) * roll(6 * s), body=yaw(6 * np.cos(u - .3)) * roll(-4 * s) * pitch(1.5 * np.cos(2 * u)), head=yaw(-2 * c) * roll(-3 * s)), dict(speed=v)
@clip('run', True)
def _():   # sprints bent low, glaive trailing out behind on the right, left claw reaching
    n = 19; p, v = gait(pose(**{**P0, **dict(hip=(.05, 0, -.11), cp=26, hp=14, cy=-10, head=(0, 4, 0), jaw=8, hR=(-.20, -.28, -.40), eR=(-1, -.7, .2), ax=((-.30, -.92, .22), (0, .2, 1)), gr=(0, .3), hL=(.16, .06, -.34), eL=(-1, .8, 0))}), n, .46, .34, .26, .02, dy=.07, off=64, strike=4); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .022 * np.sin(u - .2), .045 * np.cos(2 * u + 1.1)), hR=col(.08 * c, 0, .04 * np.cos(2 * u)), hL=col(-.34 * c, -.05 * np.abs(c), .14 * np.maximum(0, -c))); return turn(p, hipR=yaw(-15 * c) * roll(6 * s), body=yaw(13 * np.cos(u - .3)) * roll(-6 * s) * pitch(3 * np.cos(2 * u + .4)), head=pitch(2 * np.cos(2 * u))), dict(speed=v)
@clip('run2', True)
def _():   # long flat leaps, glaive across the body in both hands
    n = 22; p, v = gait(S1(hip=(.05, 0, -.08), hy=-6, hp=12, cy=-12, cp=24, head=(0, 4, 0), jaw=10, ax=((.50, .82, .22), (0, 0, 1)), hR=(.24, .0, -.40)), n, .47, .30, .32, .03, dy=.07, off=66, strike=4); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .018 * np.sin(u - .2), .065 * np.cos(2 * u + 1.1)), hR=col(.05 * c, 0, .05 * np.cos(2 * u + .5))); return turn(p, hipR=yaw(-14 * c) * roll(5 * s), body=yaw(10 * np.cos(u - .3)) * roll(-6 * s) * pitch(4 * np.cos(2 * u + .4)), head=pitch(2 * np.cos(2 * u))), dict(speed=v)
# ------------------------------------------------ blows
def step(p, s, a, b, h=.10, tilt=16):
    n = len(p['hip']); m = (a + b) / 2; k = bump(n, a, m, m, b); f = p['f' + s].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 2, a + (b - a) * .3, a + (b - a) * .35, b - 1); p = dict(p); p['f' + s] = f; return p
def thud(p, i, z=.02, x=0., tw=0.):
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 2.6) * np.sin(t * 1.7) * (np.arange(n) >= i); return turn(shift(p, hip=col(-x * r, 0, z * r), hR=col(-.02 * r, 0, .03 * r)), body=pitch(-3 * r) * yaw(tw * r), head=pitch(4 * r))
R1 = but(S1, hip=(.06, 0, -.18), hy=-4, cy=-4, cp=14, fL=(.36, .15, 0, 4, 0), fR=(-.22, -.15, 0, -34, 14))
@clip('attack')
def _():   # wide mowing cut from the right, whole body behind it
    n = 42; s = S1(); F = dict(fL=(.42, .16, 0, 4, 0), fR=(-.24, -.16, 0, -40, 14))
    w = S1(hip=(-.06, -.03, -.20), hy=-44, hp=8, cy=-82, cp=12, cr=6, head=(-4, 4, 5), jaw=8, hR=(-.02, -.12, -.30), ax=((-.28, -.94, .16), (0, 0, 1)), gr=(1, -.30), fR=(-.24, -.16, 0, -46, 0)); m = S1(hip=(.12, 0, -.22), hy=6, hp=12, cy=2, cp=20, head=(0, 6, 0), jaw=26, hR=(.44, .02, -.34), ax=((.96, -.12, -.10), (.05, 0, 1)), gr=(1, -.30), **F)
    e = S1(hip=(.12, .03, -.20), hy=36, hp=8, cy=62, cp=14, cr=-6, head=(8, 6, -5), jaw=16, hR=(.34, .22, -.32), ax=((.10, .98, .06), (.05, 0, 1)), gr=(1, -.28), fL=(.42, .16, 0, 12, 0), fR=(-.24, -.16, 0, -18, 42))
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (24, e), (32, R1()), (41, s)); return thud(step(p, 'L', 11, 16, .09), 16, .008, 0, 3), dict(hit=16 / (n - 1))
@clip('attack2')
def _():   # backhand, ripped back from her left with a turn of the hips
    n = 42; s = S1(); F = dict(fL=(.14, .14, 0, 20, 14), fR=(.32, -.16, 0, -10, 0))
    w = S1(hip=(.0, .04, -.22), hy=34, hp=10, cy=66, cp=16, cr=-6, head=(4, 4, -5), jaw=8, hR=(.30, .26, -.36), ax=((-.10, .98, .05), (0, 0, -1)), gr=(1, .32), fR=(-.12, -.15, 0, -14, 34)); m = S1(hip=(.12, 0, -.20), hy=-4, hp=10, cy=2, cp=16, head=(0, 4, 0), jaw=26, hR=(.46, .0, -.28), ax=((.98, .10, -.06), (0, 0, -1)), gr=(1, .32), **F)
    e = S1(hip=(.10, -.04, -.17), hy=-34, hp=4, cy=-66, cp=6, cr=6, head=(-8, 2, 6), jaw=16, hR=(.24, -.28, -.18), ax=((.06, -.98, .18), (0, 0, -1)), gr=(0, .32), hL=(-.10, .44, -.16), eL=(-.5, .6, -.8), **F)
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (25, e), (33, S1(hip=(.08, -.02, -.18), fL=(.18, .14, 0, 10, 6), fR=(.10, -.16, 0, -24, 0))), (41, s)); return thud(step(step(p, 'R', 11, 16, .09), 'R', 32, 40, .06), 16, .008, 0, -3), dict(hit=16 / (n - 1))
@clip('attack3')
def _():   # full turn on one leg, blade level at arm's length
    n = 48; s = S1(); c = S1(hip=(-.02, -.01, -.24), hy=-34, hp=10, cy=-72, cp=16, head=(-2, 6, 4), jaw=6, hR=(-.02, -.12, -.32), ax=((-.36, -.92, .1), (0, 0, 1)), gr=(1, -.28)); a = S1(hip=(.10, 0, -.10), hy=6, hp=4, cy=16, cp=6, cr=-6, head=(20, 0, 0), jaw=28, hR=(.40, -.10, -.24), ax=((.72, -.70, .05), (0, 0, 1)), gr=(1, -.28), fL=(.10, .05, 0, 0, 30), fR=(-.16, -.22, .24, -20, 62)); e = S1(hip=(.10, .02, -.23), hy=24, hp=12, cy=46, cp=20, head=(-14, 6, -4), jaw=16, hR=(.38, .12, -.32), ax=((.52, .84, -.06), (0, 0, 1)), gr=(1, -.28), fL=(.10, .16, 0, 10, 10), fR=(-.30, -.18, 0, -30, 20))
    p = seq(n, (0, s), (9, c), (12, c), (17, a), (24, a), (28, e), (33, e), (47, s)); return thud(p, 28, .015), dict(hit=19 / (n - 1), spin=360 * ramp(n, 11, 28))
@clip('attack4')
def _():   # cleaves down from over the shoulder, sinks into the lunge
    n = 44; s = S1(); w = S1(hip=(-.04, 0, -.05), hy=-16, hp=-4, cy=-24, cp=-12, cr=4, head=(0, -4, 3), jaw=14, hR=(.06, .06, .28), eR=(.1, -1, .2), ax=((-.82, -.10, .55), (0, 1, .1)), gr=(1, -.30), fR=(-.24, -.15, 0, -36, 18)); h = S1(hip=(.22, 0, -.30), hy=8, hp=18, cy=10, cp=36, head=(0, 8, 0), jaw=28, hR=(.52, .16, -.36), ax=((.95, .06, -.20), (0, 1, .25)), gr=(1, -.30), fL=(.54, .15, 0, 4, 0), fR=(-.26, -.16, 0, -34, 46))
    p = seq(n, (0, s), (9, w), (13, w), (17, h), (23, h), (32, R1()), (43, s)); return thud(step(step(p, 'L', 12, 17, .13), 'L', 33, 42, .06), 17, .025, .02), dict(hit=17 / (n - 1))
@clip('attack5')
def _():   # long thrust, the haft runs through the front hand
    n = 40; s = S1(); w = S1(hip=(-.12, 0, -.20), hy=-30, hp=6, cy=-56, cp=8, head=(0, 4, 3), jaw=5, hR=(-.24, -.10, -.22), eR=(-1, -.6, .4), ax=((.62, .78, .02), (0, .1, 1)), gr=(1, .50), fL=(.20, .13, 0, 4, 0)); h = S1(hip=(.28, 0, -.26), hy=2, hp=16, cy=14, cp=30, head=(0, 6, 0), jaw=28, hR=(.62, .16, -.14), ax=((.97, -.18, .02), (0, .1, 1)), gr=(1, .20), fL=(.62, .14, 0, 2, 0), fR=(-.24, -.15, 0, -30, 50))
    p = seq(n, (0, s), (9, w), (12, w), (16, h), (20, h), (29, R1()), (39, s)); return thud(step(step(p, 'L', 11, 16, .10), 'L', 30, 38, .06), 16, .006, .03), dict(hit=16 / (n - 1))
@clip('attack6')
def _():   # pounces: up from the crouch, claw first, the blade follows through from above
    n = 52; s = S1(); c = S2(hip=(-.04, 0, -.34), hp=22, cp=34, cy=-36, head=(2, 6, 4)); a = S1(hip=(.16, 0, .24), hy=-20, hp=-4, cy=-40, cp=-10, cr=4, head=(0, 4, 0), jaw=34, hR=(-.10, -.18, .34), eR=(-.1, -1, .3), ax=((-.75, -.35, .55), (0, .9, .5)), gr=(0, .3), hL=(.56, .02, .02), eL=(-.2, 1, -.4), fL=(.28, .10, .34, 4, 40), fR=(-.34, -.14, .40, -20, 70)); h = S1(hip=(.24, 0, -.32), hy=14, hp=22, cy=26, cp=42, head=(0, 8, 0), jaw=30, hR=(.50, .12, -.38), ax=((.90, .22, -.16), (-.2, .75, .6)), gr=(0, .3), hL=(-.10, .46, -.20), eL=(-.6, .8, -.4), fL=(.46, .16, 0, 8, 0), fR=(.02, -.18, 0, -30, 34))
    p = seq(n, (0, s), (10, c), (12, c), (17, a), (19, a), (23, h), (29, h), (40, R1()), (51, s)); p = step(step(p, 'R', 32, 40, .06), 'L', 41, 49, .05); return thud(p, 23, .04), dict(hit=23 / (n - 1), air=1)
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, leap onto the target: springs, turns in the air, blade comes down
    n = 40; s = S1(); c = S2(hip=(-.02, 0, -.36), hp=24, cp=36, cy=-50, head=(4, 4, 4)); a = S1(hip=(.10, 0, .30), hy=-10, hp=0, cy=-30, cp=-8, head=(6, 2, 0), jaw=36, hR=(.02, .02, .30), eR=(.0, -1, .2), ax=((-.70, -.40, .60), (0, .8, .6)), gr=(1, -.30), fL=(.16, .10, .46, 4, 50), fR=(-.24, -.12, .50, -20, 72)); h = S1(hip=(.18, 0, -.36), hy=10, hp=22, cy=16, cp=42, head=(-4, 6, 0), jaw=32, hR=(.52, .16, -.36), ax=((.94, .10, -.16), (0, .8, .6)), gr=(1, -.30), fL=(.40, .20, 0, 12, 0), fR=(-.20, -.22, 0, -40, 40))
    p = seq(n, (0, s), (6, c), (8, c), (13, a), (15, a), (19, h), (25, h), (39, s)); return thud(p, 19, .05), dict(hit=19 / (n - 1), air=1, spin=-360 * ramp(n, 8, 18))
@clip('castw')
def _():   # W, mirror images: folds up behind the blade, then bursts open to both sides, head thrown back
    n = 50; s = S1(); c = S1(hip=(.0, 0, -.34), hy=0, hp=20, cy=0, cp=38, head=(0, 34, 0), jaw=2, hR=(.30, .16, -.36), ax=((.0, .98, .1), (1, 0, .1)), gr=(1, .30), fL=(.12, .15, 0, 18, 10), fR=(-.12, -.15, 0, -18, 14)); u = S1(hip=(.02, 0, -.02), hy=0, hp=-6, cy=0, cp=-16, head=(0, -24, 0), nk=(0, -18, 0), jaw=36, hR=(.06, -.54, .14), eR=(-.3, -1, -.4), ax=((.42, -.35, .83), (.9, .1, -.3)), gr=(0, .3), hL=(.02, .60, .20), eL=(-.3, 1, -.4), fL=(.08, .16, 0, 20, 12), fR=(-.08, -.16, 0, -20, 12))
    p = seq(n, (0, s), (9, c), (14, c), (19, u), (33, u), (49, s)); q = np.sin(np.arange(n) * 1.5) * bump(n, 18, 20, 28, 36); return turn(shift(p, hip=col(0, .05 * q, 0), hR=col(0, .03 * q, .03 * q), hL=col(0, .03 * q, -.03 * q)), body=roll(-5 * q) * yaw(5 * q), head=yaw(8 * q) * roll(7 * q)), dict(hit=19 / (n - 1))
@clip('ult')
def _():   # R, dance of a thousand cuts: three whirls, the blade high and low in turn, eight cuts
    n = 90; s = S1(); c = S2(cy=-66, hip=(-.02, 0, -.30)); K = [(0, s), (8, c), (11, c)]; T_ = [16 + 6.6 * i for i in range(8)]
    for i, t in enumerate(T_):
        hi = i % 2; r = i % 4 < 2; K.append((t, S1(hip=(.03 * (1 if r else -1), .03 * (1 if hi else -1), (-.05 if hi else -.27)), hy=8, hp=2 if hi else 16, cy=14, cp=-4 if hi else 26, cr=-10 if hi else 8, head=(16, -6 if hi else 8, 0), jaw=34 if hi else 18, hR=(.38, -.14, .04 if hi else -.46), ax=((.58, -.78, .26 if hi else -.10), (.1, .1 if hi else -.1, 1)), gr=(0 if i in (3, 7) else 1, -.28), hL=(-.10, .56, .10), eL=(-.4, .8, -.5), fL=(.08, .10, .0 if r else .20, 6, 26 if r else 50), fR=(-.08, -.12, .20 if r else 0, -14, 50 if r else 26))))
    e = S1(hip=(.10, .02, -.32), hy=22, hp=18, cy=40, cp=32, head=(-12, 6, -4), jaw=26, hR=(.40, .10, -.38), ax=((.60, .78, -.04), (0, 0, 1)), gr=(0, .3), hL=(-.20, .50, .02), eL=(-.4, .6, -.8), fL=(.30, .18, 0, 12, 0), fR=(-.32, -.20, 0, -36, 28)); K += [(69, e), (76, e), (89, s)]
    p = seq(n, *K, lead=.6); return thud(p, 69, .03), dict(hit=16 / (n - 1), spin=1080 * (.25 * ramp(n, 10, 24) + .75 * np.clip((np.arange(n) - 13) / 53., 0, 1)))
# ------------------------------------------------ being hit: gives way like a cat and is back at once
def recoil(n, peak, f=2.6, z=.4): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(S1(), n), hip=col(-.06 * r, .02 * r, -.03 * np.abs(r)), hR=col(-.05 * r, 0, .05 * r), mis=col(22 * np.abs(r), 0, 0)), body=pitch(-12 * r) * yaw(-13 * r), head=yaw(-16 * r) * pitch(6 * r) * roll(8 * r)), {}
@clip('hit2')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(S1(), n), hip=col(-.03 * r, -.05 * r, -.05 * np.abs(r)), hR=col(.02 * r, -.03 * r, -.05 * r), mis=col(16 * np.abs(r), 0, 0)), body=pitch(11 * r) * yaw(14 * r) * roll(9 * r), head=yaw(14 * r) * pitch(8 * r) * roll(-10 * r)), {}
@clip('hithard')
def _():   # thrown back, lands low on three limbs, hisses
    n = 28; b = S1(hip=(-.24, -.02, -.12), hy=-16, hp=-12, cy=-34, cp=-24, cr=8, head=(-14, -10, 10), jaw=24, hR=(-.02, -.40, -.10), ax=((-.2, -.9, .4), UP), gr=(0, .3), hL=(.30, .36, -.05), fL=(.12, .16, .05, 14, 20), fR=(-.50, -.18, 0, -40, 0)); g = S2(hip=(-.24, 0, -.36), hp=26, cp=44, cy=-20, head=(2, 2, 0), jaw=32, hL=(.30, .10, -.62), eL=(-.3, 1, 0), hR=(-.16, -.36, -.16), ax=((-.20, -.94, .22), UP), fL=(.10, .20, 0, 14, 20), fR=(-.50, -.20, 0, -40, 20))
    p = seq(n, (0, S1()), (5, b), (7, b), (13, g), (18, g), (27, S1())); return step(step(p, 'R', 0, 5, .08), 'R', 19, 25, .06), {}
@clip('block1')
def _():   # haft raised in both hands over the head
    n = 15; b = S1(hip=(-.02, 0, -.24), cy=0, cp=4, head=(0, 6, 0), hR=(.34, -.06, .20), eR=(-.1, -1, -.2), ax=((.10, .96, .22), (1, 0, .2)), gr=(1, .52)); r = recoil(n, 1., 3.); k = ramp(n, 0, 2) * (1 - ramp(n, 7, 14)); return turn(shift(blend(hold(S1(), n), hold(b, n), k), hip=col(-.04 * r, 0, -.05 * np.abs(r)), hR=col(-.05 * r, 0, -.07 * r)), body=pitch(-4 * r)), {}
@clip('block2')
def _():   # turns the blow aside with the haft
    n = 15; b = S1(hip=(.0, -.05, -.18), cy=-40, cp=6, head=(2, 2, 6), jaw=18, hR=(.30, .12, -.50), ax=((.20, .12, .97), (.9, -.4, 0)), gr=(1, .46)); r = recoil(n, 1., 3.); k = ramp(n, 0, 3) * (1 - ramp(n, 8, 14)); return turn(shift(blend(hold(S1(), n), hold(b, n), k), hR=col(-.05 * r, -.05 * r, 0)), body=yaw(-8 * r) * roll(-5 * r)), {}
# ------------------------------------------------ dying
LIE = dict(gr=(0, .3), cf=1)
@clip('death', land=26 / FPS)
def _():   # struck in the turn, spins round and falls on her side
    n = 54; a = S1(hip=(-.04, 0, -.08), hy=20, hp=-6, cy=50, cp=-16, head=(40, -14, 8), jaw=30, hR=(.20, -.46, -.05), ax=((.3, -.9, .2), UP), gr=(0, .3), hL=(-.10, .48, -.10), fL=(.10, .12, 0, 30, 20), fR=(-.14, -.16, 0, -10, 30)); k = S1(hip=(.0, .05, -.46), hy=30, hp=8, hr=-10, cy=48, cp=20, cr=-16, head=(40, 24, -12), jaw=20, hR=(.24, -.40, -.36), ax=((.55, -.80, .0), UP), gr=(0, .3), hL=(.20, .30, -.50), fL=(.12, .16, .0, 34, 40), fR=(-.46, -.14, .03, 10, 82))
    f = pose(**{**P0, **LIE, **dict(hip=(.05, .32, -.74), hy=36, hp=14, hr=-68, cy=44, cp=18, cr=-76, head=(46, 24, -70), nk=(44, 20, -72), jaw=24, hR=(.42, -.10, -.30), ax=((.70, -.10, -.65), (-.65, .1, -.75)), hL=(.40, .10, .20), fL=(.16, .30, .03, 40, 40), fR=(-.36, -.02, .05, 20, 76))}); g = {**f}; g = settle(g, 'death', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis']}
    p = seq(n, (0, S1()), (7, a), (15, k), (18, k), (26, f), (31, g), (53, g)); return step(p, 'R', 2, 9, .08), {}
@clip('death2', land=24 / FPS)
def _():   # knocked backwards off her feet, arms open
    n = 54; a = S1(hip=(-.18, 0, -.08), hy=-6, hp=-16, cy=-14, cp=-36, head=(-8, -34, 6), jaw=36, hR=(.05, -.52, .10), ax=((-.2, -.9, .4), UP), gr=(0, .3), hL=(.10, .52, .10), fL=(.12, .16, .06, 14, -6), fR=(-.46, -.18, 0, -36, 10))
    f = pose(**{**P0, **LIE, **dict(hip=(-.62, .02, -.76), hy=4, hp=-72, cp=-82, cy=6, head=(14, -76, -10), nk=(8, -78, -6), jaw=28, hR=(.08, -.62, .04), eR=(-.4, -.6, -.6), ax=((.25, -.95, -.05), (.05, 0, 1)), hL=(.04, .60, .10), eL=(-.5, .6, -.6), fL=(-.02, .26, .12, 22, -30), fR=(-.10, -.24, .04, -36, -10))}); g = settle(f, 'death2', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis'], 'fL': f['fL'], 'hL': f['hL']}
    p = seq(n, (0, S1()), (6, a), (10, a), (24, f), (28, f), (36, g), (53, g)); return shift(step(p, 'R', 1, 6, .08), hip=col(0, 0, .05 * bump(n, 24, 27, 27, 31))), {}
@clip('death3', land=38 / FPS)
def _():   # sinks down along the planted glaive, one last hiss, slides off to the front
    n = 66; K = dict(fL=(.22, .16, 0, 14, 10), fR=(-.38, -.15, .03, -12, 80)); a = S1(hip=(0, 0, -.42), hy=-6, hp=10, cy=-6, cp=22, head=(0, 26, 6), jaw=10, hR=(.40, .18, -.10), eR=(-.3, -1, -.3), ax=((.08, .05, .99), (.9, 0, 0)), gr=(1, .24), **K); b = S1(hip=(0, 0, -.44), hy=-6, hp=6, cy=-8, cp=6, head=(6, -18, -4), jaw=36, hR=(.40, .18, -.06), eR=(-.3, -1, -.3), ax=((.08, .05, .99), (.9, 0, 0)), gr=(1, .24), **K)
    f = pose(**{**P0, **LIE, **dict(hip=(.22, .0, -.74), hp=64, cp=74, cr=6, cy=6, head=(26, 48, 20), nk=(12, 58, 12), jaw=20, hR=(-.10, -.40, .42), eR=(-.5, -1, 0), ax=((.1, -.5, .85), (1, 0, -.1)), hL=(.06, .40, .40), eL=(-.4, 1, 0), fL=(-.46, .16, .02, 10, 100), fR=(-.50, -.18, .02, -14, 100))}); g = settle(f, 'death3', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis']}
    return seq(n, (0, S1()), (9, a), (15, a), (21, b), (27, b), (38, f), (42, f), (48, g), (65, g)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # glaive flung high in one hand, head back, howls
    n = 101; r = N2(); c = S1(hip=(.02, 0, -.26), hy=-10, hp=12, cy=-20, cp=26, head=(0, 18, 0), jaw=6, hR=(.20, -.10, -.50), ax=((.5, -.8, -.1), UP), gr=(0, .3), hL=(.16, .10, -.52), fL=(.10, .15, 0, 28, 10), fR=(-.04, -.12, 0, -16, 0)); u = N2(hip=(0, -.02, -.01), hr=-6, hp=-6, cy=4, cp=-16, cr=6, head=(4, -26, 0), nk=(2, -22, 0), jaw=38, hR=(.06, -.18, .52), eR=(-.1, -1, -.2), ax=((.12, -.62, .78), (.9, .2, .2)), hL=(-.06, .52, -.04), eL=(-.4, .8, -.6))
    p = seq(n, (0, r), (12, c), (15, c), (22, u), (62, u), (80, r), (100, r)); k = bump(n, 22, 27, 56, 64); w = np.sin(np.arange(n) * .8) * k; b = alive(r, n, 9, 4, .5); p = shift(p, hip=b['hip'] - r['hip'] + col(0, .012 * w, 0 * w), hR=col(0, 0, .03 * np.abs(w))); return turn(p, body=yaw(3 * w) * roll(2 * w), head=yaw(8 * w) * roll(7 * w)), {}
@clip('victory2', True)
def _():   # dances: glaive whirls round her, hips against it
    n = 81; t = np.arange(n) / (n - 1) * 2 * np.pi; p = alive(S3(hip=(0, 0, -.08), cp=2, hR=(.40, -.04, -.20), gr=(0, .3), hL=(.0, .50, -.05), eL=(-.4, .8, -.7), ax=((.0, -1, .1), UP), jaw=16, head=(0, -4, 0)), n, 12, 4, .6); p['ax'] = (yaw(np.degrees(2 * t)) * pitch(10 * np.sin(2 * t)) * Ro.from_quat(p['ax'])).as_quat(); s = np.sin(2 * t); p = shift(p, hip=col(0, .06 * s, .02 * np.cos(4 * t)), hR=col(-.05 * s, 0, .10 + .06 * np.cos(2 * t)))
    for i in range(4): p = step(p, 'LR'[i % 2], i * 20 + 3, i * 20 + 15, .12)
    return turn(p, hipR=roll(9 * s) * yaw(12 * np.cos(2 * t)), body=roll(-7 * s) * yaw(-8 * np.cos(2 * t)), head=roll(8 * s) * yaw(10 * np.sin(t))), {}
# ------------------------------------------------ the great flood
def loose(n, seed):
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(S1(hip=(0, 0, -.12), cp=8, hR=(.10, -.46, .02), eR=(-.4, -1, -.2), gr=(0, .3), ax=((.4, -.8, .3), UP), hL=(.16, .46, .02), eL=(-.4, 1, -.2), jaw=26, fL=(.10, .16, .34, 10, 38), fR=(-.12, -.18, .38, -14, 40)), n)
    p = shift(p, hR=col(w(.24, 3.4), w(.10, 4), w(.32, 5)), hL=col(w(.24, 0), w(.10, 1), w(.34, 2)), fL=col(w(.32, 1), w(.06, 2), w(.14, 3), 0 * u, w(18, 1)), fR=col(w(.32, 4.2), w(.06, 0), w(.14, 6), 0 * u, w(18, 4)), mis=col(w(8, 2, 2), 0, 0)); p['ax'] = (Ro.from_quat(p['ax']) * pitch(w(30, 2)) * yaw(w(24, 3))).as_quat(); return turn(p, body=pitch(w(18, 0)) * yaw(w(14, 2)) * roll(w(10, 3)), head=pitch(w(20, 5)) * roll(w(18, 1)))
@clip('awe', True)
def _():   # rises out of her stance, blade sinks, steps back, stares up
    n = 91; k = bump(n, 30, 48, 58, 80); p = alive(N2(hip=(-.05, 0, -.03), hp=-6, cp=-10, head=(6, -22, 0), nk=(4, -18, 0), jaw=16, hL=(.10, .20, -.50), fL=(.10, .12, 0, 14, 0), fR=(-.16, -.14, 0, -28, 8)), n, 41, 4, .8); return turn(shift(p, hip=col(-.05 * k, 0, 0 * k), hL=col(.10 * k, 0, .14 * k), mis=col(8 * k, 0, 0)), body=pitch(-5 * k), head=pitch(-6 * k) * yaw(8 * k)), {}
@clip('panic', True)
def _():   # flees, looks back every third stride
    m = 18; n = 3 * (m - 1) + 1; p, v = gait(pose(**{**P0, **dict(hip=(.05, 0, -.10), cp=20, hp=12, head=(0, 2, 0), jaw=22, hR=(.0, -.34, -.34), eR=(-.9, -1, .2), ax=((.5, -.82, .2), UP), gr=(0, .3), hL=(.16, .16, -.26), eL=(-1, 1, 0))}), m, .48, .33, .28, .02, dy=.08, off=64, strike=4); p = {q: np.concatenate([x[:-1]] * 3 + [x[:1]]) for q, x in p.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u); k = bump(n, 12, 21, 30, 42)
    p = shift(p, hip=col(0, .028 * np.sin(u - .2), .05 * np.cos(2 * u + 1.1)), hR=col(.20 * c, 0, .10 * np.sin(u + 4)), hL=col(-.32 * c, 0, .14 * np.sin(u + 1))); return turn(p, hipR=yaw(-15 * c) * roll(5 * s), body=yaw(14 * np.cos(u - .3) - 20 * k) * roll(-7 * s) * pitch(3 * np.cos(2 * u + .4)), head=yaw(-44 * k) * pitch(3 * np.cos(2 * u) - 8 * k)), dict(speed=v)
@clip('brace', True)
def _():   # rams the glaive's foot into the ground, bows behind it, trembles
    n = 61; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); p = alive(S1(hip=(.02, 0, -.34), hy=-10, hp=16, cy=-12, cp=30, head=(0, 18, 0), jaw=10, hR=(.42, .16, -.20), eR=(-.4, -1, -.1), ax=((.30, .02, .95), (.9, 0, -.3)), gr=(1, .28), fL=(.34, .16, 0, 6, 0), fR=(-.42, -.18, 0, -40, 14)), n, 43, 3, .4); return turn(shift(p, hip=col(t(.005, 1), t(.005, 2), .012 * k), mis=col(10 * k, 0, 0)), body=pitch(t(.7, 3)), head=pitch(-12 * k)), {}
@clip('swept', True)
def _(): return loose(61, 1), {}
@clip('swept2', True)
def _(): return loose(71, 2), {}
def make(name):
    import contextlib, io, clips as K; m = np.array(MESH['v']); K._V, K._J, K._W = m[:, :3], m[:, 3:7].astype(int), m[:, 7:]; K._dom = K._J[np.arange(len(m)), K._W.argmax(1)]; K.I, K.H = I, H; G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); fn, loop, meta = C[name]; log = io.StringIO()
    with contextlib.redirect_stdout(log):
        p, e = fn(); e = {**meta, **e}; air = e.pop('air', 0); spin = e.pop('spin', None); dead = name.startswith('death'); p = p if dead or name in ('victory', 'castw', 'awe') or name.startswith('swept') else turn(p, head=pitch(np.full(len(p['hip']), -13.))); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else .7, .35 if dead else 1., 0. if dead else 1.); assert np.isfinite(M).all(), name
        if spin is not None: Z = yaw(spin).as_matrix(); M = np.einsum('fij,fbjk->fbik', Z, M)
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .25))
        R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T
        if name.startswith('swept'): pass
        elif air: z = K.lowest(R, T, ~np.isin(K._dom, [I(x) for x in ('itemL', 'itemR', 'skirtF', 'skirtB', 'handR', 'clawR', 'foreR')])); T = T.copy(); T[..., 1] += np.maximum(.004 - z, 0)[:, None]
        else: T = K.ground('run' if name[:3] in ('run', 'pan') else 'dead' if dead else name, R, T, loop)
    print(f"{name:9s} twist L {TW['L']:.0f} R {TW['R']:.0f}  wrist L {BEND['L']:.0f}@{BEND['Li']} R {BEND['R']:.0f}@{BEND['Ri']} jump {JUMP['L']:.0f}/{JUMP['Lh']:.0f} {JUMP['R']:.0f}/{JUMP['Rh']:.0f}  slip {SLIP[0] * 100:.0f} cm  leg short {max(MISS.values()) * 100:.0f} cm | {log.getvalue().strip().splitlines()[-1:]}", flush=True)
    return np.concatenate([R, T[..., None]], -1).astype('<f4'), dict(name=name, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})
if __name__ == '__main__':
    from multiprocessing import Pool
    want = [n for n in C if not sys.argv[1:] or n in sys.argv[1:]]; out = D + '/out'; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get('J', '3'))) as po: res = po.map(make, want, 1)
    js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); at = 0
    for d, c in res: js['clips'].append({'name': c.pop('name'), 'start': at, **c}); at += len(d)
    nm = 'shezra' if len(want) == len(C) else 'teil'; np.concatenate([d for d, _ in res]).tofile(f'{out}/{nm}.bin'); json.dump(js, open(f'{out}/{nm}.json', 'w'), indent=1); print(at, 'pictures', [(c['name'], c['speed']) for c in js['clips'] if c.get('speed')])
