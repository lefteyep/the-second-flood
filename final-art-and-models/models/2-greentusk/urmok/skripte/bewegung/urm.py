"""All movements of Urmok, the orc shaman. python urm.py [name ...] -> out/urmok.json + .bin. An old hunched ape with a glowing kettle on his back: broad waddle, long arms hanging to the ground, the kettle always arrives late.
hL/hR: wrist from the shoulder in the chest's heading (arm 1.10 m long); wL/wR: hand turned round the forearm, bent (minus = fingers forward), fingers curled"""
import sys, os, json
from umotion import *
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
P0 = dict(hL=(.20, .15, -.86), hR=(.20, -.15, -.86), eL=(-.8, 1, .1), eR=(-.8, -1, .1), wL=(0, -4, 8), wR=(0, -4, 8), fL=(.12, .36, 0, 14, 0), fR=(.02, -.36, 0, -16, 0))
N1 = but(pose, **{**P0, **dict(hip=(0, .02, -.03), hy=3, hr=2, cy=-3, cp=-2, head=(4, 2, 4), jaw=2, hL=(.60, .02, -.50), hR=(.56, .02, -.54), eL=(-.5, 1, -.35), eR=(-.5, -1, -.35), wL=(24, 26, 20), wR=(24, 30, 22))})
N2 = but(N1, hip=(-.02, -.03, -.05), hy=-5, hr=-3, cy=-8, cp=2, head=(8, 4, -5), hL=(.66, .02, -.36), wL=(20, -10, 26), hR=(.52, .02, -.58), fL=(.18, .34, 0, 20, 0), fR=(-.04, -.37, 0, -14, 6))      # one claw half raised, as if he counted coals
N3 = but(N1, hip=(0, 0, -.12), hp=6, cp=10, head=(0, 6, 0), hL=(.42, .02, -.86), hR=(.42, -.02, -.86), wL=(30, -8, 20), wR=(30, -8, 20))      # leans on both knuckles
S1 = but(pose, **{**P0, **dict(hip=(.02, 0, -.13), hy=-8, hp=4, cy=-12, cp=6, head=(0, 2, 0), jaw=7, hL=(.62, .06, -.40), eL=(-.6, 1, -.2), wL=(10, -44, 24), hR=(.26, -.26, -.62), eR=(-1, -.8, .2), wR=(10, -34, 26), fL=(.30, .36, 0, 10, 0), fR=(-.16, -.38, 0, -26, 10))})
S2 = but(S1, hip=(.04, 0, -.22), hy=0, hp=10, cy=0, cp=16, head=(0, 4, 0), jaw=12, hL=(.46, .30, -.62), hR=(.46, -.30, -.62), eR=(-.8, -1, .1), eL=(-.8, 1, .1), wL=(0, -36, 30), wR=(0, -36, 30), fL=(.14, .42, 0, 20, 0), fR=(.06, -.42, 0, -20, 0))      # crouched wide, both claws out
S3 = but(S1, hip=(-.02, -.03, -.10), hy=10, cy=14, cp=2, cr=-3, head=(-2, 2, -5), hR=(.60, -.10, -.34), wR=(10, -50, 24), eR=(-.6, -1, -.2), hL=(.22, .28, -.64), fL=(-.08, .37, 0, 26, 8), fR=(.28, -.36, 0, -10, 0))
def alive(p0, n, seed, br=2, s=1.):
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, i, f=(1, 2, 3): noise(n, a * s, seed * 31 + i, f); p = hold(p0, n); sw = L(1., 2, (1, 2))
    p = shift(p, hip=col(L(.008, 1), .026 * sw, -.009 * b - np.abs(L(.005, 3))), hR=col(L(.016, 4), L(.012, 5), .012 * b + L(.010, 6)), hL=col(L(.016, 7), L(.012, 8), .012 * b + L(.010, 9)), mis=col(1.6 * b + 1.2, 0 * b, 0 * b), wL=col(L(4, 21), L(4, 22), L(7, 23)), wR=col(L(4, 24), L(4, 25), L(7, 26)))
    return turn(p, hipR=yaw(L(1.4, 10)) * roll(1.8 * sw), body=pitch(-2.0 * b + L(1.0, 12)) * yaw(L(1.8, 13)) * roll(-2.2 * sw), head=yaw(L(5, 15, (1, 2))) * pitch(L(2., 16)) * roll(L(3.0, 17) + 1.5 * sw))
@clip('idle', True)
def _(): return alive(N1(), 97, 1, 2), {}
@clip('idle2', True)
def _():   # reaches back over the shoulder, warms his claw at the coals and shakes it
    n = 121; w = np.arange(n); a = N1(hip=(-.02, .02, -.04), cy=-16, cp=-6, cr=5, head=(-26, -8, 12), jaw=8, hR=(-.10, -.10, .56), eR=(.2, -1, .3), wR=(0, -30, 26)); b = N1(hip=(.0, 0, -.05), cy=4, cp=4, head=(-6, 12, 0), jaw=14, hR=(.56, .10, -.22), eR=(-.4, -1, -.4), wR=(60, -34, 34))
    p = seq(n, (0, N1()), (22, a), (48, a), (64, b), (92, b), (120, N1())); k = bump(n, 62, 66, 78, 84); q = np.sin(w * 1.5) * k; j = bump(n, 22, 28, 44, 48); return shift(p, hR=col(.02 * q + .012 * np.sin(w * .5) * j, .05 * q, .012 * np.sin(w * .7) * j), wR=col(0, 14 * q, 16 * np.sin(w * .8) * j), hip=col(0, .008 * np.sin(w * .16), -.006 * np.sin(w * .2) ** 2)), {}
@clip('idle3', True)
def _():   # leans on his knuckles, sniffs to both sides, the bells tremble when he scratches the ground
    n = 121; y = curve(n, (0, 0), (18, 26), (40, 24), (56, -30), (78, -26), (96, 0), (120, 0)); s = np.sin(np.arange(n) * 1.3); k = bump(n, 22, 26, 36, 40) + bump(n, 60, 64, 74, 78); c = bump(n, 84, 88, 104, 110); p = alive(N3(), n, 3, 3, .7); p = shift(p, hL=col(.06 * np.sin(np.arange(n) * .55) * c, 0, .02 * c), wL=col(0, 0, 14 * np.sin(np.arange(n) * .55) * c)); return turn(p, body=yaw(y * .22), head=yaw(y) * pitch(2.5 * s * k - 3 * k) * roll(y * .2)), {}
@clip('ready', True)
def _(): return alive(S1(), 65, 4, 2, 1.2), {}
@clip('ready2', True)
def _():   # rocks from foot to foot like an ape before the charge
    n = 81; t = np.arange(n) / (n - 1) * 2 * np.pi; r = np.sin(2 * t); p = alive(S2(), n, 5, 3); return turn(shift(p, hip=col(0, .08 * r, .02 * np.abs(r)), hL=col(0, -.03 * r, .05 * r), hR=col(0, -.03 * r, -.05 * r)), hipR=roll(-4 * r), body=roll(6 * r), head=roll(-4 * r) * yaw(5 * np.sin(t))), {}
@clip('ready3', True)
def _():   # draws circles in the air with the front claw, kneading the heat
    n = 97; t = np.arange(n) / (n - 1) * 2 * np.pi; p = alive(S3(), n, 6, 3); return turn(shift(p, hR=col(.05 * np.cos(2 * t), .11 * np.sin(2 * t), .10 * np.cos(2 * t)), wR=col(16 * np.sin(2 * t), 10 * np.cos(2 * t), 14 * np.sin(4 * t))), body=yaw(4 * np.sin(2 * t)), head=yaw(4 * np.sin(2 * t - .5))), {}
# ------------------------------------------------ going
def leg(n, ph, a, duty, lift, x0, y, yw, strike=-10, off=38):
    """flat heavy feet, set down wide"""
    u = (np.arange(n) / (n - 1) + ph) % 1.; f = np.zeros((n, 5)); st = u < duty; s = np.where(st, u / duty, 0); w = np.where(st, 0, (u - duty) / (1 - duty)); f[:, 0] = x0 + np.where(st, a - 2 * a * s, -a + 2 * a * (w * .35 + .65 * ease(w * 1.02))); f[:, 1] = y * (1 + .16 * np.sin(np.pi * w)); f[:, 2] = lift * np.sin(np.pi * np.clip(w, 0, 1) ** .85) * (~st); f[:, 3] = yw
    f[:, 4] = np.where(st, strike * (1 - ease(s / .2)) + off * ease((s - .62) / .38), off + (strike - off) * ease(w * 1.15)); return f
def gait(base, n, a, duty, lift, x0, ph=(0, .5), dy=.33, yw=(12, -12), **k): p = hold(base, n); p['fL'] = leg(n, ph[0], a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, ph[1], a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
def swing(p, n, arm, roll_, yaw_, bob, side, cr=5, ph=0.):
    u = np.arange(n) / (n - 1) * 2 * np.pi + ph; c, s = np.cos(u), np.sin(u); p = shift(p, hip=col(0, side * np.sin(u + .05), bob * np.cos(2 * u - 2.2)), hR=col(arm * c, -.03 * np.abs(s), .30 * arm * np.abs(c)), hL=col(-arm * c, .03 * np.abs(s), .30 * arm * np.abs(c)), wR=col(0, -10 * c, 0), wL=col(0, 10 * c, 0), mis=col(2 * np.cos(2 * u), 0, 0))
    return turn(p, hipR=yaw(-yaw_ * c) * roll(roll_ * s), body=yaw(yaw_ * .9 * np.cos(u - .4)) * roll(-cr * np.sin(u - .7)) * pitch(2 * np.cos(2 * u - 1.4)), head=yaw(-2 * c) * roll(cr * .6 * s))
@clip('walk', True)
def _():   # waddles, the kettle tips from side to side
    n = 33; p, v = gait(N1(hip=(.02, 0, -.07), hy=0, hr=0, cy=0, cp=4, head=(0, 2, 0), hL=(.18, .17, -.80), hR=(.18, -.17, -.80)), n, .28, .62, .10, .06); return swing(p, n, .20, 6, 9, .018, .060, 6), dict(speed=v)
@clip('walk2', True)
def _():   # creeps on, claws ready
    n = 36; p, v = gait(S2(hip=(.03, 0, -.19)), n, .29, .62, .10, .05, dy=.35); return swing(p, n, .07, 5, 8, .014, .050, 5), dict(speed=v)
@clip('run', True)
def _():   # knuckle gallop on two legs: long arms reach far ahead and pull him on
    n = 21; p, v = gait(N1(hip=(.05, 0, -.12), hy=0, hr=0, hp=12, cy=0, cp=18, head=(0, 4, 0), jaw=10, hL=(.30, .16, -.70), hR=(.30, -.16, -.70), wL=(0, -20, 16), wR=(0, -20, 16)), n, .43, .36, .20, .05, dy=.29, off=52); return swing(p, n, .44, 6, 13, .042, .036, 7), dict(speed=v)
@clip('run2', True)
def _():   # both arms swing together, the body heaves
    n = 23; p, v = gait(S2(hip=(.05, 0, -.12), hp=12, cp=20, head=(0, 4, 0), jaw=12), n, .44, .34, .24, .05, dy=.31, off=52); u = np.arange(n) / (n - 1) * 2 * np.pi; c2 = np.cos(u); p = swing(p, n, .12, 6, 9, .055, .040, 7); return turn(shift(p, hL=col(.24 * np.sin(u), 0, .12 * c2), hR=col(.24 * np.sin(u), 0, .12 * c2)), body=pitch(6 * np.sin(u - .4)), head=pitch(-2 * np.sin(u - .4))), dict(speed=v)
# ------------------------------------------------ blows: he tears heat out of the kettle and flings it
def step(p, s, a, b, h=.10, tilt=14):
    n = len(p['hip']); m = (a + b) / 2; k = bump(n, a, m, m, b); f = p['f' + s].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 2, a + (b - a) * .3, a + (b - a) * .35, b - 1); p = dict(p); p['f' + s] = f; return p
def thud(p, i, z=.02, x=0., tw=0.):
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 3.2) * np.sin(t * 1.5) * (np.arange(n) >= i); return turn(shift(p, hip=col(-x * r, 0, z * r), hR=col(-.02 * r, 0, .03 * r), hL=col(-.02 * r, 0, .03 * r)), body=pitch(-4 * r) * yaw(tw * r), head=pitch(4 * r))
def mir(k):
    """the same pose for the other side"""
    o = dict(k); f = lambda v: (v[0], -v[1], *v[2:]); g = lambda v: (v[0], -v[1], v[2], -v[3], v[4]); M = lambda v: v
    if 'hip' in k: o['hip'] = f(k['hip'])
    for a in ('hy', 'hr', 'cy', 'cr'):
        if a in k: o[a] = -k[a]
    if 'head' in k: h = k['head']; o['head'] = (-h[0], h[1], -h[2])
    for a, fn in (('h', f), ('e', f), ('w', M), ('f', g)):
        for x, y in ('LR', 'RL'): o.pop(a + x, None)
        for x, y in ('LR', 'RL'):
            if a + y in k: o[a + x] = fn(k[a + y])
    return o
def fling(m=False):
    """right claw into the coals over the shoulder, whole body throws"""
    f = mir if m else (lambda k: k); w = f(dict(hip=(-.10, -.04, -.12), hy=-22, hp=-4, cy=-38, cp=-10, cr=8, head=(-6, -4, 6), jaw=10, hR=(-.14, -.14, .52), eR=(.1, -1, .3), wR=(0, -34, 30), hL=(.66, .12, -.24), eL=(-.5, 1, -.3), wL=(10, -46, 16), fL=(.32, .36, 0, 8, 0), fR=(-.20, -.38, 0, -34, 0)))
    h = f(dict(hip=(.12, .02, -.16), hy=10, hp=10, cy=18, cp=14, cr=-4, head=(2, 4, 0), jaw=28, hR=(.92, .04, .06), eR=(-.2, -1, -.5), wR=(0, -58, -6), hL=(.10, .34, -.60), eL=(-1, .8, .2), wL=(0, -20, 26), fL=(.46, .36, 0, 4, 0), fR=(-.20, -.38, 0, -30, 24)))
    e = f(dict(hip=(.14, .04, -.20), hy=22, hp=14, cy=38, cp=24, cr=-8, head=(4, 6, -4), jaw=18, hR=(.62, .30, -.52), eR=(-.3, -1, -.1), wR=(20, -20, 16), hL=(-.06, .34, -.62), eL=(-1, .8, .2), wL=(0, -14, 26), fL=(.46, .36, 0, 8, 0), fR=(-.20, -.38, 0, -20, 38))); return S1(**w), S1(**h), S1(**e)
def flung(n, t, m=False):
    w, h, e = fling(m); s = S1(); a = 'R' if m else 'L'; p = seq(n, (0, s), (t - 6, w), (t - 4, w), (t, h), (t + 4, e), (t + 8, e), (n - 1, s)); return thud(step(step(p, a, t - 5, t, .10), a, t + 11, n - 3, .06), t, .012, 0, -3 if m else 3), dict(hit=t / (n - 1))
@clip('attack')
def _(): return flung(42, 16)
@clip('attack2')
def _(): return flung(42, 16, True)
@clip('attack3')
def _():   # tears both claws out of the heat and pushes it away from the chest
    n = 44; s = S1(); w = S2(hip=(-.12, 0, -.16), hp=-4, cp=-14, head=(0, -4, 0), jaw=12, hL=(.02, .26, .22), hR=(.02, -.26, .22), eL=(-.3, 1, -.3), eR=(-.3, -1, -.3), wL=(0, -40, 34), wR=(0, -40, 34), fL=(.20, .38, 0, 14, 0), fR=(-.16, -.40, 0, -26, 0)); h = S2(hip=(.16, 0, -.20), hp=14, cp=20, head=(0, 6, 0), jaw=32, hL=(.94, -.08, -.10), hR=(.94, .08, -.10), eL=(-.3, 1, -.4), eR=(-.3, -1, -.4), wL=(20, -84, -8), wR=(20, -84, -8), fL=(.46, .38, 0, 10, 0), fR=(-.16, -.40, 0, -26, 30))
    p = seq(n, (0, s), (10, w), (12, w), (16, h), (22, h), (43, s)); return thud(step(step(p, 'L', 11, 16, .10), 'L', 30, 40, .06), 16, .012, .03), dict(hit=16 / (n - 1))
def swipe(n, t, m=False):
    f = mir if m else (lambda k: k); s = S1(); w = S1(**f(dict(hip=(-.04, -.05, -.18), hy=-28, hp=6, cy=-52, cp=8, cr=6, head=(-4, 4, 4), jaw=12, hR=(-.10, -.66, -.22), eR=(-.8, -.6, .6), wR=(0, -30, 40), hL=(.52, .10, -.44), fL=(.26, .37, 0, 6, 0), fR=(-.18, -.39, 0, -38, 0)))); h = S1(**f(dict(hip=(.12, 0, -.20), hy=8, hp=12, cy=10, cp=20, head=(0, 6, 0), jaw=28, hR=(.88, -.06, -.36), eR=(-.4, -1, .3), wR=(0, -46, 20), hL=(.10, .36, -.60), eL=(-1, .8, .2), fL=(.44, .37, 0, 4, 0), fR=(-.18, -.39, 0, -30, 24)))); e = S1(**f(dict(hip=(.12, .05, -.18), hy=28, hp=8, cy=54, cp=16, cr=-6, head=(6, 6, -4), jaw=18, hR=(.50, .42, -.34), eR=(-.2, -1, .2), wR=(0, -20, 40), hL=(-.08, .36, -.60), eL=(-1, .8, .2), fL=(.44, .37, 0, 10, 0), fR=(-.18, -.39, 0, -16, 40))))
    a = 'R' if m else 'L'; p = seq(n, (0, s), (t - 6, w), (t - 4, w), (t, h), (t + 4, e), (t + 8, e), (n - 1, s)); return thud(step(step(p, a, t - 5, t, .10), a, t + 12, n - 3, .06), t, .010, 0, -4 if m else 4), dict(hit=t / (n - 1))
@clip('attack4')
def _(): return swipe(42, 16)      # wide rake with the claw, embers in its trail
@clip('attack5')
def _(): return swipe(42, 16, True)
@clip('attack6')
def _():   # throws himself forward on both fists, the kettle spills over his head
    n = 50; s = S1(); w = S2(hip=(-.08, 0, .02), hp=-10, cp=-22, head=(0, -10, 0), jaw=20, hL=(.10, .30, .50), hR=(.10, -.30, .50), eL=(-.2, 1, 0), eR=(-.2, -1, 0), wL=(0, -20, 60), wR=(0, -20, 60), fL=(.18, .38, 0, 14, 0), fR=(-.10, -.40, 0, -20, 0)); h = S2(hip=(.16, 0, -.32), hp=20, cp=40, head=(0, 12, 0), jaw=34, hL=(.68, .06, -.62), hR=(.68, -.06, -.62), wL=(0, 10, 70), wR=(0, 10, 70), fL=(.34, .42, 0, 18, 0), fR=(-.10, -.42, 0, -22, 26))
    p = seq(n, (0, s), (11, w), (15, w), (19, h), (27, h), (49, s)); return thud(step(step(p, 'L', 14, 19, .12), 'L', 36, 46, .07), 19, .035), dict(hit=19 / (n - 1))
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, fire totem: scoops coals with both claws over the head, rams them into the ground, drags the totem up
    n = 44; s = S1(); w = S2(hip=(-.06, 0, -.04), hp=-8, cp=-16, head=(0, -12, 0), jaw=16, hL=(-.12, .06, .56), hR=(-.12, -.06, .56), eL=(.2, 1, .2), eR=(.2, -1, .2), wL=(0, -30, 50), wR=(0, -30, 50), fL=(.14, .38, 0, 16, 0), fR=(-.02, -.38, 0, -18, 0)); h = S2(hip=(.10, 0, -.36), hp=20, cp=44, head=(0, 16, 0), jaw=24, hL=(.66, -.12, -.66), hR=(.66, .12, -.66), wL=(30, -10, 20), wR=(30, -10, 20), fL=(.30, .42, 0, 20, 0), fR=(-.10, -.42, 0, -22, 26)); u = S2(hip=(-.02, 0, -.08), hp=0, cp=-4, head=(0, -4, 0), jaw=32, hL=(.62, .14, .10), hR=(.62, -.14, .10), eL=(-.4, 1, -.4), eR=(-.4, -1, -.4), wL=(70, -30, 46), wR=(70, -30, 46))
    p = seq(n, (0, s), (8, w), (11, w), (15, h), (19, h), (27, u), (32, u), (43, s)); t = np.sin(np.arange(n) * 1.7) * bump(n, 18, 21, 28, 33); return thud(shift(p, hL=col(0, 0, .02 * t), hR=col(0, 0, -.02 * t)), 15, .03), dict(hit=15 / (n - 1))
@clip('castw')
def _():   # W, bloodlust: beats his chest with both fists, then roars with arms flung wide, all bells shaking
    n = 60; s = S1(); a = S2(hip=(0, 0, -.12), hp=0, cp=-6, head=(0, -6, 0), jaw=14, hL=(.30, -.16, -.36), hR=(.44, .02, -.10), eL=(-.4, 1, .1), eR=(-.4, -1, .1), wL=(60, 20, 70), wR=(60, 0, 70)); b = but(S2, **mir(dict(hip=(0, 0, -.12), hp=0, cp=-6, head=(0, -6, 0), jaw=14, hL=(.30, -.16, -.36), hR=(.44, .02, -.10), eL=(-.4, 1, .1), eR=(-.4, -1, .1), wL=(60, 20, 70), wR=(60, 0, 70))))(); u = S2(hip=(.02, 0, -.04), hp=-8, cp=-22, head=(0, -26, 0), nk=(0, -22, 0), jaw=38, hL=(.16, .82, .22), hR=(.16, -.82, .22), eL=(-.6, .6, -.7), eR=(-.6, -.6, -.7), wL=(40, -30, 24), wR=(40, -30, 24))
    p = seq(n, (0, s), (6, a), (10, b), (14, a), (18, b), (24, u), (44, u), (59, s), lead=.5); q = np.sin(np.arange(n) * 1.7) * bump(n, 23, 26, 38, 46); return turn(shift(p, hip=col(0, .03 * q, .012 * np.abs(q)), hL=col(0, 0, .05 * q), hR=col(0, 0, -.05 * q)), body=roll(-4 * q) * yaw(3 * q), head=yaw(7 * q) * roll(6 * q)), dict(hit=24 / (n - 1))
@clip('ult')
def _():   # R, burning ground: gathers the heat in slow circles, rises to his full height, brings both fists down
    n = 84; s = S1(); a = S2(hip=(-.02, 0, -.30), hp=16, cp=34, head=(0, 22, 0), jaw=6, hL=(.52, .10, -.60), hR=(.52, -.10, -.60), wL=(60, -20, 40), wR=(60, -20, 40)); u = S2(hip=(-.02, 0, .05), hp=-14, cp=-34, head=(0, -34, 0), nk=(0, -30, 0), jaw=38, hL=(.02, .30, .86), hR=(.02, -.30, .86), eL=(-.3, 1, .1), eR=(-.3, -1, .1), wL=(20, -34, -6), wR=(20, -34, -6), fL=(.12, .38, 0, 16, 10), fR=(.02, -.38, 0, -18, 10)); h = S2(hip=(.12, 0, -.42), hp=24, cp=50, head=(0, 18, 0), jaw=34, hL=(.64, .20, -.66), hR=(.64, -.20, -.66), wL=(0, 10, 70), wR=(0, 10, 70), fL=(.28, .44, 0, 22, 0), fR=(-.06, -.44, 0, -24, 20))
    p = seq(n, (0, s), (12, a), (20, a), (34, u), (44, u), (49, h), (66, h), (83, s)); w = np.arange(n); g = bump(n, 8, 12, 20, 26); q = np.sin(w * 1.8) * bump(n, 30, 35, 42, 45); r = np.sin(w * 1.9) * bump(n, 50, 53, 58, 66)
    p = shift(p, hL=col(.10 * np.sin(w * .5) * g, .08 * np.cos(w * .5) * g, .03 * q), hR=col(-.10 * np.sin(w * .5) * g, .08 * np.cos(w * .5) * g, -.03 * q), hip=col(0, .012 * q, .010 * r)); return thud(turn(p, body=roll(2.5 * q) * pitch(1.5 * r), head=roll(-5 * q) * yaw(6 * r)), 49, .05), dict(hit=49 / (n - 1))
# ------------------------------------------------ being hit: the kettle swings him round
def recoil(n, peak, f=2.2, z=.35): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 15; r = recoil(n, 1.); return turn(shift(hold(S1(), n), hip=col(-.06 * r, .02 * r, -.04 * np.abs(r)), hL=col(-.08 * r, .04 * r, .06 * r), hR=col(-.04 * r, -.05 * r, .05 * r), mis=col(22 * np.abs(r), 0, 0)), body=pitch(-10 * r) * yaw(-10 * r), head=yaw(-14 * r) * pitch(8 * r) * roll(8 * r)), {}
@clip('hit2')
def _(): n = 15; r = recoil(n, 1.); return turn(shift(hold(S1(), n), hip=col(-.02 * r, -.05 * r, -.05 * np.abs(r)), hL=col(.03 * r, 0, -.05 * r), hR=col(.03 * r, 0, -.05 * r), mis=col(16 * np.abs(r), 0, 0)), body=pitch(10 * r) * yaw(10 * r) * roll(9 * r), head=yaw(12 * r) * pitch(6 * r) * roll(-10 * r)), {}
@clip('hithard')
def _():   # driven back, catches himself on one fist
    n = 30; b = S2(hip=(-.20, 0, -.08), hp=-12, cy=-18, cp=-24, cr=6, head=(-10, -10, 8), jaw=26, hL=(.44, .54, .06), hR=(.20, -.66, .02), fL=(.12, .38, .05, 14, 0), fR=(-.42, -.38, 0, -26, 0)); g = S2(hip=(-.20, 0, -.30), hp=16, cp=32, cy=14, head=(4, 6, 0), jaw=28, hR=(.62, .0, -.70), wR=(0, 10, 70), hL=(.20, .40, -.44), fL=(.12, .40, 0, 16, 0), fR=(-.42, -.40, 0, -28, 22)); p = seq(n, (0, S1()), (5, b), (8, b), (14, g), (19, g), (29, S1())); return step(step(p, 'R', 0, 6, .08), 'R', 20, 27, .06), {}
@clip('block1')
def _():   # both wrapped forearms crossed over the face
    n = 16; b = S2(hip=(-.02, 0, -.22), cp=8, head=(0, 14, 0), hL=(.50, -.24, .02), hR=(.44, .24, .06), eL=(-.1, 1, -.5), eR=(-.1, -1, -.5), wL=(40, -10, 40), wR=(40, -10, 40)); r = recoil(n, 1., 3.); k = ramp(n, 0, 3) * (1 - ramp(n, 8, 15)); return turn(shift(blend(hold(S1(), n), hold(b, n), k), hip=col(-.05 * r, 0, -.05 * np.abs(r)), hL=col(-.05 * r, 0, -.04 * r), hR=col(-.05 * r, 0, -.04 * r)), body=pitch(-5 * r)), {}
@clip('block2')
def _():   # turns the iron kettle into the blow
    n = 16; b = S2(hip=(.02, .02, -.26), hy=30, cy=64, cp=22, cr=-6, head=(20, 14, -6), jaw=14, hL=(.36, .10, -.60), hR=(.44, .10, -.46)); r = recoil(n, 1., 3.); k = ramp(n, 0, 3) * (1 - ramp(n, 9, 15)); return turn(shift(blend(hold(S1(), n), hold(b, n), k), hip=col(.04 * r, .04 * r, -.03 * np.abs(r))), body=yaw(6 * r) * roll(-4 * r)), {}
# ------------------------------------------------ dying
@clip('death', land=30 / FPS)
def _():   # sinks to his knees, the kettle pulls him over on his side
    n = 60; a = S2(hip=(-.04, 0, -.06), hp=-6, cy=16, cp=-18, head=(16, -18, 8), jaw=32, hL=(.20, .54, -.10), hR=(.30, -.40, -.30)); k = S2(hip=(-.02, .04, -.44), hy=14, hp=8, hr=-8, cy=20, cp=20, cr=-10, head=(18, 28, -10), jaw=18, hL=(.36, .24, -.62), hR=(.40, -.10, -.60), fL=(.02, .38, .02, 26, 60), fR=(-.22, -.36, .02, -14, 70))
    f = pose(**{**P0, **dict(hip=(.02, .34, -.56), hy=26, hp=12, hr=-66, cy=30, cp=16, cr=-74, head=(30, 20, -70), nk=(30, 18, -72), jaw=24, cf=1, hL=(.50, .10, -.10), hR=(.60, .10, -.10), fL=(.30, .40, .04, 40, 30), fR=(.10, .10, .20, 20, 50))}); g = settle(f, 'death', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis']}
    p = seq(n, (0, S1()), (8, a), (12, a), (20, k), (24, k), (32, f), (38, g), (59, g)); return p, {}
@clip('death2', land=22 / FPS)
def _():   # topples back over the kettle and rolls onto its side
    n = 58; a = S2(hip=(-.16, 0, -.04), hp=-14, cp=-34, head=(-4, -30, 6), jaw=36, hL=(.30, .60, .30), hR=(.30, -.60, .30), fL=(.10, .38, .06, 14, -6), fR=(-.36, -.38, 0, -24, 0))
    f = pose(**{**P0, **dict(hip=(-.50, .12, -.40), hy=-10, hp=-52, hr=-30, cp=-62, cy=-10, cr=-34, head=(-6, -46, -34), nk=(-8, -52, -34), jaw=28, cf=1, hL=(-.30, .74, -.05), hR=(-.30, -.74, .05), eL=(-.4, .6, -.6), eR=(-.4, -.6, -.6), fL=(.24, .40, .30, 20, -40), fR=(.14, -.24, .22, -20, -30))}); g = settle(f, 'death2', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis']}
    p = seq(n, (0, S1()), (7, a), (11, a), (23, f), (28, f), (36, g), (57, g)); return shift(step(p, 'R', 1, 6, .08), hip=col(0, 0, .04 * bump(n, 23, 26, 26, 30))), {}
@clip('death3', land=40 / FPS)
def _():   # one last claw at the coals, then slowly down on his face, the kettle on top of him
    n = 70; a = S2(hip=(-.02, 0, -.34), hp=6, cp=2, head=(-8, -12, 6), jaw=30, hR=(-.04, -.10, .52), eR=(.1, -1, .3), wR=(0, -30, 26), hL=(.50, .10, -.70), wL=(0, 10, 60), fL=(.10, .40, 0, 18, 30), fR=(-.30, -.36, .03, -14, 74)); b = S2(hip=(.04, 0, -.48), hp=20, cp=34, head=(4, 26, 10), jaw=14, hL=(.60, .10, -.60), hR=(.60, -.10, -.50), fL=(-.16, .38, .02, 16, 78), fR=(-.30, -.36, .02, -14, 84))
    f = pose(**{**P0, **dict(hip=(.18, .0, -.68), hp=60, cp=58, cr=5, cy=6, head=(26, 36, 24), nk=(12, 46, 12), jaw=20, cf=1, hL=(.30, .40, .60), hR=(.10, -.44, .56), wL=(0, 0, 10), wR=(0, 0, 10), fL=(-.60, .30, .02, 14, 96), fR=(-.64, -.30, .02, -16, 96))}); g = settle(f, 'death3', .5, 160); f = {**g, 'hdR': f['hdR'], 'nkR': f['nkR'], 'mis': f['mis']}
    return seq(n, (0, S1()), (10, a), (20, a), (28, b), (31, b), (41, f), (45, f), (52, g), (69, g)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # stamps in a circle dance step, claws to the sky, howls
    n = 101; r = N1(); u = S2(hip=(-.02, 0, .0), hp=-10, cp=-24, head=(0, -28, 0), nk=(0, -24, 0), jaw=38, hL=(.10, .44, .74), hR=(.10, -.44, .74), eL=(-.4, 1, 0), eR=(-.4, -1, 0), wL=(20, -30, 20), wR=(20, -30, 20), fL=(.12, .37, 0, 14, 0), fR=(.02, -.37, 0, -16, 0)); c = S2(hip=(.0, 0, -.24), cp=22, head=(0, 16, 0))
    p = seq(n, (0, r), (12, c), (15, c), (23, u), (64, u), (82, r), (100, r)); k = bump(n, 23, 28, 58, 66); w = np.sin(np.arange(n) * .7) * k; p = turn(shift(p, hip=col(0, .03 * w, .02 * np.abs(w)), hL=col(0, 0, .08 * w), hR=col(0, 0, -.08 * w)), body=roll(-6 * w), head=yaw(8 * w) * roll(6 * w)); return p, {}
@clip('victory2', True)
def _():   # hops from foot to foot, bells ringing
    n = 81; t = np.arange(n) / (n - 1) * 2 * np.pi; s = np.sin(2 * t); p = alive(S2(hip=(0, 0, -.10), cp=2, head=(0, -4, 0), jaw=18, hL=(.40, .46, -.10), hR=(.40, -.46, -.10), wL=(20, -40, 20), wR=(20, -40, 20)), n, 12, 4, .5); p = shift(p, hip=col(0, .09 * s, .03 * np.cos(4 * t)), hL=col(0, 0, .16 * s), hR=col(0, 0, -.16 * s))
    for i in range(4): p = step(p, 'RL'[i % 2], i * 20 + 2, i * 20 + 17, .16)
    return turn(p, hipR=roll(-7 * s), body=roll(10 * s) * yaw(8 * np.sin(t)), head=roll(-8 * s) * yaw(10 * np.sin(t))), {}
# ------------------------------------------------ the great flood
def loose(n, seed):
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); p = hold(S2(hip=(0, 0, -.10), cp=6, hL=(.30, .56, .10), hR=(.30, -.56, .10), eL=(-.5, 1, -.3), eR=(-.5, -1, -.3), jaw=28, fL=(.16, .36, .24, 14, 36), fR=(.0, -.38, .28, -16, 38)), n)
    p = shift(p, hR=col(w(.26, 3.4), w(.12, 4), w(.34, 5)), hL=col(w(.26, 0), w(.12, 1), w(.36, 2)), fL=col(w(.26, 1), w(.05, 2), w(.12, 3), 0 * u, w(18, 1)), fR=col(w(.26, 4.2), w(.05, 0), w(.12, 6), 0 * u, w(18, 4)), mis=col(w(8, 2, 2), 0, 0), wL=col(0, w(24, 1), w(20, 2)), wR=col(0, w(24, 3), w(20, 5))); return turn(p, body=pitch(w(14, 0)) * yaw(w(14, 2)) * roll(w(10, 3)), head=pitch(w(18, 5)) * roll(w(16, 1)))
@clip('awe', True)
def _():   # stares up, one claw half raised against the sight, steps back
    n = 91; k = bump(n, 30, 48, 58, 80); p = alive(N1(hip=(-.05, 0, -.03), hp=-6, cp=-14, head=(4, -24, 0), nk=(2, -20, 0), jaw=18, hL=(.46, .24, -.20), eL=(-.4, 1, -.2), wL=(20, -54, 6)), n, 41, 4, .8); return turn(shift(p, hip=col(-.05 * k, 0, 0 * k), hL=col(0, 0, .22 * k), mis=col(8 * k, 0, 0)), body=pitch(-5 * k), head=pitch(-5 * k) * yaw(8 * k)), {}
@clip('panic', True)
def _():   # flees with flying arms, looks back every third stride
    m = 19; n = 3 * (m - 1) + 1; p, v = gait(N1(hip=(.05, 0, -.10), hy=0, hr=0, hp=10, cy=0, cp=12, head=(0, 2, 0), jaw=26, hL=(.40, .36, -.14), hR=(.40, -.36, -.14), eL=(-.5, 1, -.3), eR=(-.5, -1, -.3), wL=(0, -40, 10), wR=(0, -40, 10)), m, .43, .34, .20, .05, dy=.29, off=52); p = swing(p, m, .20, 6, 12, .042, .036, 8); p = {q: np.concatenate([x[:-1]] * 3 + [x[:1]]) for q, x in p.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; k = bump(n, 12, 22, 32, 44)
    return turn(shift(p, hL=col(0, 0, .20 * np.sin(u)), hR=col(0, 0, -.20 * np.sin(u))), body=yaw(-20 * k), head=yaw(-46 * k) * pitch(-8 * k)), dict(speed=v)
@clip('brace', True)
def _():   # digs both fists into the ground and turns the kettle against the wave
    n = 61; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); p = alive(S2(hip=(.0, 0, -.36), hp=20, cp=42, head=(0, 28, 0), jaw=8, hL=(.62, .16, -.70), hR=(.62, -.16, -.70), wL=(0, 10, 70), wR=(0, 10, 70), fL=(.18, .44, 0, 22, 0), fR=(-.24, -.44, 0, -28, 20)), n, 43, 3, .35); return turn(shift(p, hip=col(t(.005, 1), t(.005, 2), .012 * k), mis=col(12 * k, 0, 0)), body=pitch(t(.7, 3)), head=pitch(-14 * k)), {}
@clip('swept', True)
def _(): return loose(61, 1), {}
@clip('swept2', True)
def _(): return loose(71, 2), {}
def make(name):
    import contextlib, io, clips as K; m = np.array(MESH['v']); K._V, K._J, K._W = m[:, :3], m[:, 3:7].astype(int), m[:, 7:]; K._dom = K._J[np.arange(len(m)), K._W.argmax(1)]; K.I, K.H = I, H; G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); fn, loop, meta = C[name]; log = io.StringIO()
    with contextlib.redirect_stdout(log):
        p, e = fn(); e = {**meta, **e}; air = e.pop('air', 0); spin = e.pop('spin', None); dead = name.startswith('death'); p = p if dead or name in ('victory', 'castw', 'awe') or name.startswith('swept') else turn(p, head=pitch(np.full(len(p['hip']), -19.))); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else .7, .35 if dead else 1., 0. if dead else 1.); assert np.isfinite(M).all(), name
        if spin is not None: Z = yaw(spin).as_matrix(); M = np.einsum('fij,fbjk->fbik', Z, M)
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .25))
        R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T
        if name.startswith('swept'): pass
        elif air: z = K.lowest(R, T, ~np.isin(K._dom, [I(x) for x in ('itemL', 'itemR', 'skirtF', 'skirtB')])); T = T.copy(); T[..., 1] += np.maximum(.004 - z, 0)[:, None]
        else: T = K.ground('run' if name[:3] in ('run', 'pan') else 'dead' if dead else name, R, T, loop)
    print(f"{name:9s} jump {JUMP['L']:.0f}/{JUMP['R']:.0f}  leg short {max(MISS.values()) * 100:.0f} cm | {log.getvalue().strip().splitlines()[-1:]}", flush=True)
    return np.concatenate([R, T[..., None]], -1).astype('<f4'), dict(name=name, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})
if __name__ == '__main__':
    from multiprocessing import Pool
    want = [n for n in C if not sys.argv[1:] or n in sys.argv[1:]]; out = D + '/out'; os.makedirs(out, exist_ok=True)
    with Pool(int(os.environ.get('J', '3'))) as po: res = po.map(make, want, 1)
    js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); at = 0
    for d, c in res: js['clips'].append({'name': c.pop('name'), 'start': at, **c}); at += len(d)
    nm = 'urmok' if len(want) == len(C) else 'teil'; np.concatenate([d for d, _ in res]).tofile(f'{out}/{nm}.bin'); json.dump(js, open(f'{out}/{nm}.json', 'w'), indent=1); print(at, 'pictures', [(c['name'], c['speed']) for c in js['clips'] if c.get('speed')])
