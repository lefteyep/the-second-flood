"""All movements of Yrsa Falkenhall.  python yrsa.py [name ...] -> out/yrsa.json + .bin. A trained captain: economical, upright, long sword in both hands, the hips lead every cut and the point always comes back between her and the enemy."""
import sys, json
from ymotion import *
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
# ------------------------------------------------ guards of the long sword
P1 = but(pose, hip=(.0, -.01, -.115), hy=-24, hp=2, cy=-20, cp=5, head=(0, 3, 0), g=(.25, -.13, -.40), sw=((.82, .14, .50), (.50, 0, -.85)), fL=(.24, .14, 0, 6, 0), fR=(-.30, -.15, 0, -48, 0))                       # plough: hands at the hip, point at the throat
P2 = but(P1, hip=(-.02, -.02, -.10), hy=-32, cy=-36, cp=2, cr=2, head=(-2, 3, 0), g=(.12, -.22, -.13), sw=((-.32, -.10, .94), (.94, .05, .32)), eR=(-.3, -1, -.35), eL=(.1, .6, -1))                                   # roof: sword upright at the right shoulder
P3 = but(P1, hip=(-.03, -.02, -.15), hy=-38, cy=-44, cp=8, head=(-2, 4, 2), g=(.04, -.30, -.46), sw=((-.84, -.16, -.40), (-.4, -.1, -.9)), eR=(-.6, -.9, -.2), eL=(.2, .5, -1), fL=(.28, .14, 0, 4, 0), fR=(-.32, -.15, 0, -56, 0))   # tail: blade hidden behind, inviting
S1 = but(pose, hip=(0, -.015, -.012), hy=-6, cy=-4, cp=-1, head=(2, 0, 0), on=0, g=(.07, -.36, -.56), sw=((.36, -.80, -.46), (-.3, .3, -.9)), eR=(-.8, -.7, -.1), hL=(.05, .25, -.50), eL=(-.7, .8, -.1), fL=(.09, .13, 0, 14, 0), fR=(-.05, -.13, 0, -20, 0))   # at ease, sword low beside her
S2 = but(S1, hip=(-.01, .02, -.02), hy=8, cy=6, cp=-2, cr=-1, head=(-6, 0, 2), on=0, g=(.20, -.25, -.34), sw=((-.42, -.80, .46), (.4, .3, .85)), eR=(-.5, -.9, -.5), hL=(.06, .24, -.48), eL=(-.7, .8, -.1), fL=(.02, .14, 0, 20, 0), fR=(.05, -.14, 0, -14, 0))   # sword over the shoulder
S3 = but(S1, hip=(0, 0, -.03), hy=-10, cy=-10, cp=3, head=(2, 2, 0), on=1, g=(.22, -.18, -.46), sw=((.42, -.78, -.46), (-.3, .3, -.9)), fL=(.14, .13, 0, 10, 0), fR=(-.13, -.14, 0, -30, 0))                              # both hands, point low ahead
# at game distance the blade must stand clear of her outline, from in front and from behind: the waiting guards carry it out to her right
R1 = but(P1, g=(.20, -.24, -.38), sw=((.46, -.74, .50), (.3, -.35, -.88)), eR=(-.7, -.8, -.2), eL=(.1, .7, -.8))
R2 = but(P2, g=(.10, -.26, -.13), sw=((-.28, -.66, .70), (.6, .3, .7)))
R3 = but(P3, g=(.05, -.32, -.44), sw=((-.52, -.78, -.34), (-.3, .3, -.9)))
def alive(p0, n, seed, br=2, s=1.):
    """breath, weight moving between the feet, eyes over the field"""
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, i, f=(1, 2, 3): noise(n, a * s, seed * 31 + i, f); p = hold(p0, n)
    p = shift(p, hip=col(L(.008, 1), L(.014, 2, (1, 2)), -.004 * b - np.abs(L(.005, 3))), g=col(L(.007, 4), L(.006, 5), .008 * b + L(.006, 6)), hL=col(L(.008, 7), L(.007, 8), .007 * b))
    p = turn(p, hipR=yaw(L(1.4, 10)) * roll(L(1.2, 11)), body=pitch(-1.3 * b + L(.8, 12)) * yaw(L(1.8, 13)) * roll(L(.9, 14)), head=yaw(L(4., 15, (1, 2))) * pitch(.6 * b + L(1.2, 16)) * roll(L(1.2, 17)))
    p['sw'] = (pitch(L(2., 18)) * yaw(L(2., 19)) * Ro.from_quat(p['sw'])).as_quat(); return p
@clip('idle', True)
def _(): return alive(S1(), 121, 1, 2), {}
@clip('idle2', True)
def _():   # sword over the shoulder, looks along the line of her soldiers, nods
    n = 151; y = curve(n, (0, 0), (24, 0), (40, 38), (62, 34), (84, -30), (104, -26), (124, 0), (150, 0)); k = bump(n, 50, 54, 55, 61); p = alive(S2(), n, 2, 3); return turn(p, body=yaw(y * .22), head=yaw(y * .9) * pitch(9 * k)), {}
@clip('idle3', True)
def _():   # low guard, tests the balance of the sword with a small circle, rolls the shoulders
    n = 131; k = bump(n, 30, 40, 66, 78); w = (np.arange(n) - 34) / 36 * 2 * np.pi; p = alive(S3(), n, 3, 2); p = shift(p, g=col(-.02 * k, .03 * np.sin(w) * k, .09 * k)); p['sw'] = (yaw(17 * np.sin(w) * k) * pitch(-24 * k + 15 * np.cos(w) * k) * Ro.from_quat(p['sw'])).as_quat(); return turn(p, body=yaw(4 * np.sin(w) * k), head=pitch(5 * k)), {}
def sway(p, n, k, x=.03, z=.012):
    """fencer's weight: small steady rocking"""
    t = np.arange(n) / (n - 1) * 2 * np.pi * k; return turn(shift(p, hip=col(x * np.sin(t), 0, -z * (1 + np.cos(2 * t)) * .5), g=col(-x * .5 * np.sin(t), 0, 0)), body=pitch(1.5 * np.sin(t)))
@clip('ready', True)
def _(): return sway(alive(R1(), 81, 4, 2), 81, 2), {}
@clip('ready2', True)
def _(): return sway(alive(R2(), 91, 5, 2), 91, 2, .025), {}
@clip('ready3', True)
def _():   # tail guard, small feint with the shoulders
    n = 101; k = bump(n, 52, 57, 59, 68); return turn(sway(alive(R3(), n, 6, 2), n, 2, .02), body=yaw(12 * k) * pitch(3 * k)), {}
# ------------------------------------------------ going
def leg(n, ph, a, duty, lift, x0, y, yw, strike=-16, off=46):
    u = (np.arange(n) / (n - 1) + ph) % 1.; f = np.zeros((n, 5)); st = u < duty; s = np.where(st, u / duty, 0); w = np.where(st, 0, (u - duty) / (1 - duty)); f[:, 0] = x0 + np.where(st, a - 2 * a * s, -a + 2 * a * (w * .3 + .7 * ease(w * 1.02))); f[:, 1] = y; f[:, 2] = lift * np.sin(np.pi * np.clip(w, 0, 1) ** .75) * (~st); f[:, 3] = yw
    f[:, 4] = np.where(st, strike * (1 - ease(s / .16)) + off * ease((s - .58) / .42), off + (strike - off) * ease(w * 1.1)); return f
def gait(base, n, a, duty, lift, x0, dy=.09, yw=(5, -6), **k): p = hold(base, n); p['fL'] = leg(n, 0, a, duty, lift, x0, dy, yw[0], **k); p['fR'] = leg(n, .5, a, duty, lift, x0, -dy, yw[1], **k); return p, 2 * a / (duty * (n - 1) / FPS)
@clip('walk', True)
def _():   # upright stride, sword low beside her, free arm swings
    n = 33; p, v = gait(pose(hip=(.02, 0, -.045), cp=3, hp=2, head=(0, 0, 0), on=0, g=(.05, -.36, -.56), sw=((.42, -.78, -.46), (-.3, .3, -.9)), eR=(-.9, -.6, -.1), hL=(.03, .12, -.53), eL=(-1, .4, -.1)), n, .33, .60, .07, .03); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .020 * np.sin(u - .1), .020 * np.cos(2 * u - 2.4)), g=col(.10 * c, 0, .02 * np.cos(2 * u)), hL=col(-.22 * c, -.02 * c, .05 * c * c)); p['sw'] = (pitch(-7 * c) * Ro.from_quat(p['sw'])).as_quat(); return turn(p, hipR=yaw(-7 * c) * roll(3.0 * s), body=yaw(6 * np.cos(u - .25)) * roll(-1.8 * s) * pitch(1.2 * np.cos(2 * u - 1.6)), head=yaw(-1.5 * c)), dict(speed=v)
@clip('walk2', True)
def _():   # advances in guard, both hands on the sword
    n = 34; p, v = gait(pose(hip=(.02, 0, -.085), hy=-10, cy=-14, cp=6, hp=4, head=(0, 3, 0), g=(.20, -.22, -.36), sw=((.46, -.70, .54), (.3, -.35, -.88))), n, .32, .60, .07, .03, dy=.11); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .020 * s, .016 * np.cos(2 * u - 2.4)), g=col(.015 * c, 0, .012 * np.cos(2 * u - 1.4))); return turn(p, hipR=yaw(-6 * c) * roll(2.5 * s), body=yaw(3.5 * np.cos(u - .3)) * pitch(1.2 * np.cos(2 * u - 1.6))), dict(speed=v)
@clip('run', True)
def _():   # runs with the sword trailing low behind the right hip, cloak flying
    n = 21; p, v = gait(pose(hip=(.05, 0, -.075), cp=14, hp=8, head=(0, 2, 0), on=0, g=(-.12, -.34, -.50), sw=((-.62, -.76, -.20), (-.2, .1, -.95)), eR=(-1, -.6, .1), hL=(.12, .06, -.36), eL=(-1, .5, -.3)), n, .52, .33, .20, .0, dy=.07, off=62, strike=-6); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .012 * np.sin(u - .2), .038 * np.cos(2 * u + 1.2)), g=col(.12 * c, 0, .03 * np.cos(2 * u)), hL=col(-.26 * c, -.05 * c, .06 - .10 * c)); p['sw'] = (pitch(-6 * c) * Ro.from_quat(p['sw'])).as_quat(); return turn(p, hipR=yaw(-11 * c) * roll(3 * s), body=yaw(11 * np.cos(u - .2)) * roll(-2.5 * s) * pitch(2.5 * np.cos(2 * u + .4))), dict(speed=v)
@clip('run2', True)
def _():   # charge: sword raised at the shoulder in both hands
    n = 21; p, v = gait(pose(hip=(.05, 0, -.085), hy=-8, cy=-22, cp=15, hp=9, head=(0, 3, 0), jaw=8, g=(.14, -.20, -.12), sw=((-.28, -.66, .70), (.6, .3, .7)), eR=(-.3, -1, -.35), eL=(.1, .6, -1)), n, .50, .33, .19, .0, dy=.08, off=62, strike=-6); u = np.arange(n) / (n - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u)
    p = shift(p, hip=col(0, .012 * np.sin(u - .2), .038 * np.cos(2 * u + 1.2)), g=col(.03 * c, -.02 * c, .025 * np.cos(2 * u + .8))); return turn(p, hipR=yaw(-10 * c) * roll(3 * s), body=yaw(7 * np.cos(u - .2)) * roll(-2.5 * s) * pitch(2.5 * np.cos(2 * u + .4))), dict(speed=v)
# ------------------------------------------------ cuts: start and end in the plough
def step(p, s, a, b, h=.07, tilt=14):
    n = len(p['hip']); m = (a + b) / 2; k = bump(n, a, m, m, b); f = p['f' + s].copy(); f[:, 2] += h * k; f[:, 4] += tilt * bump(n, a - 2, a + (b - a) * .3, a + (b - a) * .35, b - 1); p = dict(p); p['f' + s] = f; return p
def bite(p, i, x=.03, z=.02, tw=0.):
    """the edge meets something: hands stop short, a shiver runs up the arms"""
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 2.6) * np.sin(t * 1.7) * (np.arange(n) >= i); return turn(shift(p, hip=col(-.4 * x * r, 0, 0), g=col(-x * r, 0, z * r)), body=pitch(-1.8 * r) * yaw(tw * r))
FWD = dict(fL=(.24, .14, 0, 14, 34), fR=(.46, -.13, 0, -4, 0))          # after a passing step: right foot in front
@clip('attack')
def _():   # wrath cut: from the right shoulder down through to the left hip, right foot passes
    n = 42; s = P1(); w = P2(hip=(-.05, -.03, -.09), cy=-46, cp=-4, g=(.02, -.24, .02), sw=((-.70, -.05, .70), (.65, .1, .75)), head=(-4, 2, 0), jaw=4)
    m = pose(hip=(.14, .0, -.13), hy=8, hp=6, cy=6, cp=16, head=(0, 5, 0), jaw=14, g=(.46, -.02, -.18), sw=((.93, -.10, .32), (.30, .45, -.84)), **{**FWD, 'fL': (.24, .14, 0, 14, 20)}); e = pose(hip=(.20, .02, -.17), hy=26, hp=10, cy=38, cp=24, cr=-4, head=(4, 8, 0), jaw=8, g=(.26, .16, -.46), sw=((.46, .66, -.58), (-.5, .75, .45)), eR=(-.1, -1, -.2), **FWD); r = pose(hip=(.10, .0, -.13), hy=4, cy=6, cp=8, head=(0, 3, 0), g=(.30, .02, -.40), sw=((.84, .22, .46), (.46, 0, -.86)), fL=(.24, .14, 0, 10, 8), fR=(.30, -.14, 0, -14, 6))
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (24, e), (32, r), (41, s)); return bite(step(step(p, 'R', 11, 16, .08), 'R', 30, 39, .06), 16, tw=3), dict(hit=16.5 / (n - 1))
@clip('attack2')
def _():   # rising cut out of the tail guard, from low right to high left
    n = 42; s = P1(); w = P3(hip=(-.05, -.04, -.18), cy=-56, cp=14, g=(-.02, -.32, -.44), sw=((-.86, -.26, -.42), (-.3, -.35, -.85)), head=(-4, 3, 2)); m = pose(hip=(.14, .0, -.15), hy=6, hp=4, cy=0, cp=10, head=(0, 3, 0), jaw=14, g=(.44, -.08, -.40), sw=((.92, -.25, -.12), (.2, .72, .66)), **{**FWD, 'fL': (.24, .14, 0, 14, 20)}); e = pose(hip=(.17, .03, -.09), hy=26, hp=-2, cy=42, cp=-6, cr=-3, head=(6, -2, 0), jaw=8, g=(.24, .16, .08), sw=((.02, .55, .83), (-.6, .65, -.4)), eR=(.1, -1, -.3), eL=(-.4, 1, -.3), **FWD); r = pose(hip=(.10, .0, -.12), hy=4, cy=6, cp=5, head=(0, 3, 0), g=(.28, .0, -.30), sw=((.70, .24, .68), (.68, 0, -.7)), fL=(.24, .14, 0, 10, 8), fR=(.30, -.14, 0, -14, 6))
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (24, e), (32, r), (41, s)); return bite(step(step(p, 'R', 11, 16, .08), 'R', 30, 39, .06), 16, .03, -.02, 3), dict(hit=16.5 / (n - 1))
@clip('attack3')
def _():   # thrust: hands go back to the hip, then the whole body behind the point in a long lunge
    n = 40; s = P1(); w = P1(hip=(-.10, -.02, -.13), cy=-40, hy=-32, cp=2, g=(.10, -.24, -.34), sw=((.97, .16, .14), (.14, 0, -1)), head=(0, 3, 0), eR=(-1, -.4, -.2)); m = pose(hip=(.27, .0, -.25), hy=-12, hp=12, cy=-6, cp=24, head=(0, 4, 0), jaw=14, g=(.56, -.02, -.12), sw=((1, .02, .02), (0, .25, -1)), fL=(.62, .11, 0, 2, 0), fR=(-.32, -.15, 0, -46, 34)); r = P1(hip=(.10, 0, -.15), cp=10, g=(.30, -.08, -.32), fL=(.46, .12, 0, 4, 0), fR=(-.31, -.15, 0, -46, 14))
    p = seq(n, (0, s), (9, w), (11, w), (15, m), (19, m), (28, r), (39, s)); return bite(step(step(p, 'L', 10, 15, .08), 'L', 26, 36, .05), 15, .04, 0), dict(hit=15.5 / (n - 1))
@clip('attack4')
def _():   # crosswise cut from the left at head height, hands high in front of the face
    n = 42; s = P1(); w = pose(hip=(-.04, .03, -.12), hy=4, cy=36, cp=2, cr=2, head=(4, 2, 0), g=(.12, .16, -.02), sw=((-.45, .45, .77), (.5, -.75, .3)), eR=(.2, -1, -.4), eL=(-.4, 1, -.4), fL=(.24, .14, 0, 8, 0), fR=(-.30, -.15, 0, -30, 12)); m = pose(hip=(.10, -.02, -.13), hy=-14, cy=-6, cp=10, cr=3, head=(0, 3, 0), jaw=14, g=(.42, -.02, .04), sw=((.93, .28, .02), (.28, -.95, .0)), eR=(-.2, -1, -.2), eL=(-.2, 1, -.5), fL=(.40, .16, 0, 4, 0), fR=(-.24, -.16, 0, -46, 16)); e = pose(hip=(.10, -.05, -.13), hy=-36, cy=-50, cp=8, cr=5, head=(-6, 3, 0), jaw=8, g=(.24, -.30, .0), sw=((.05, -.98, .12), (-1, -.05, .05)), eR=(-.5, -.8, -.3), eL=(.4, .4, -1), fL=(.40, .16, 0, -4, 0), fR=(-.24, -.16, 0, -62, 6)); r = P1(hip=(.05, -.01, -.12), cy=-28, g=(.24, -.18, -.28), sw=((.62, -.12, .77), (.77, 0, -.62)), fL=(.36, .15, 0, 2, 0), fR=(-.27, -.15, 0, -50, 0))
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (24, e), (32, r), (41, s)); return bite(step(step(p, 'L', 11, 16, .06), 'L', 30, 38, .04), 16, tw=-3), dict(hit=16.5 / (n - 1))
@clip('attack5')
def _():   # splitting blow straight from above, everything in it
    n = 46; s = P1(); w = pose(hip=(-.04, .0, -.04), hy=-14, hp=-6, cy=-14, cp=-14, head=(0, -2, 0), jaw=12, g=(.0, -.05, .36), sw=((-.80, .0, .45), (.45, 0, .8)), eR=(.3, -1, .1), eL=(.3, 1, .1), fL=(.24, .14, 0, 6, 0), fR=(-.24, -.15, 0, -40, 26)); m = pose(hip=(.17, .0, -.18), hy=8, hp=12, cy=2, cp=26, head=(0, 6, 0), jaw=18, g=(.50, .0, -.14), sw=((.96, .0, .20), (.2, 0, -.98)), **{**FWD, 'fL': (.24, .14, 0, 14, 24)}); e = pose(hip=(.22, .0, -.25), hy=10, hp=18, cy=6, cp=38, head=(0, 8, 0), jaw=8, g=(.42, .02, -.44), sw=((.86, .06, -.50), (-.5, 0, -.86)), **{**FWD, 'fL': (.24, .14, 0, 14, 42)}); r = pose(hip=(.12, .0, -.15), hy=2, cy=0, cp=12, head=(0, 4, 0), g=(.30, -.03, -.40), sw=((.88, .12, .40), (.4, 0, -.9)), fL=(.24, .14, 0, 10, 10), fR=(.30, -.14, 0, -14, 6))
    p = seq(n, (0, s), (10, w), (14, w), (18, m), (21, e), (26, e), (35, r), (45, s)); return bite(step(step(p, 'R', 13, 18, .10), 'R', 33, 42, .06), 18), dict(hit=18.5 / (n - 1))
@clip('attack6')
def _():   # turns once around herself and lets the long sword run in a full circle
    n = 50; s = P1(); w = pose(hip=(-.02, .02, -.16), hy=14, cy=34, cp=8, head=(10, 3, 0), g=(.20, .16, -.30), sw=((.10, .95, .10), (.9, -.1, -.3)), eR=(.2, -1, -.3), fL=(.22, .15, 0, 20, 0), fR=(-.26, -.15, 0, -30, 14)); a = pose(hip=(.02, .0, -.16), hy=-16, cy=-30, cp=8, cr=3, head=(-24, 3, 0), jaw=10, g=(.44, -.12, -.24), sw=((.74, -.66, .0), (-.66, -.75, .0)), fL=(.18, .15, 0, 0, 10), fR=(-.18, -.15, 0, -20, 20)); b = pose(hip=(.05, .0, -.17), hy=-14, cy=-24, cp=12, cr=3, head=(-6, 4, 0), jaw=16, g=(.48, -.10, -.22), sw=((.90, -.44, .0), (-.44, -.90, .0)), fL=(.28, .15, 0, 4, 0), fR=(-.26, -.15, 0, -34, 14)); e = pose(hip=(.05, -.03, -.16), hy=-34, cy=-48, cp=10, cr=4, head=(-6, 4, 0), jaw=8, g=(.28, -.30, -.26), sw=((.10, -.98, -.05), (-1, -.1, 0)), eL=(.4, .4, -1), fL=(.28, .15, 0, -4, 0), fR=(-.28, -.15, 0, -56, 0))
    p = seq(n, (0, s), (8, w), (11, w), (16, a), (24, b), (28, e), (32, e), (49, s)); p['mis'][:, 2] = -360 * ease((np.arange(n) - 9) / 16.); k = p['mis'][:, 2]; p = step(step(step(p, 'R', 10, 17, .10), 'L', 16, 23, .09), 'L', 37, 45, .03); p['mis'][:, 2] = k; return bite(p, 25, .02, 0, -3), dict(hit=24.5 / (n - 1))
# ------------------------------------------------ her abilities
@clip('cast')
def _():   # Q: drives shoulder and pommel into the enemy
    n = 34; s = P1(); w = pose(hip=(-.12, -.02, -.17), hy=-30, cy=-44, cp=8, head=(0, 4, 0), g=(.16, -.22, -.20), sw=((-.45, -.35, .82), (.7, -.6, .1)), eL=(.3, .8, -.6), fL=(.18, .14, 0, 4, 0), fR=(-.32, -.15, 0, -50, 0)); m = pose(hip=(.26, .0, -.19), hy=-6, hp=14, cy=-14, cp=24, head=(0, 6, 0), jaw=18, g=(.42, .0, -.10), sw=((-.80, -.20, .56), (.5, -.2, .8)), eL=(.0, 1, -.1), eR=(-.2, -1, .1), fL=(.54, .13, 0, 4, 0), fR=(-.24, -.15, 0, -40, 40)); r = P1(hip=(.10, 0, -.14), cp=9, g=(.26, -.12, -.30), sw=((.45, .0, .88), (.88, 0, -.45)), fL=(.44, .13, 0, 4, 0), fR=(-.28, -.15, 0, -46, 14))
    p = seq(n, (0, s), (7, w), (9, w), (13, m), (17, m), (24, r), (33, s)); return bite(step(step(p, 'L', 8, 13, .09), 'L', 23, 31, .05), 13, .06), dict(hit=14 / (n - 1))
@clip('castw')
def _():   # W, rally: sword to the sky in one hand, the free arm calls the line forward
    n = 58; s = P1(); d = pose(hip=(-.02, 0, -.12), hy=-14, cy=-20, cp=8, head=(0, 8, 0), on=0, g=(.18, -.24, -.34), sw=((.50, -.30, .80), (.8, 0, -.5)), eR=(-.1, -1, -.35), hL=(.26, -.06, -.30), eL=(-.4, 1, -.4)); u = pose(hip=(.03, -.01, -.02), hy=-4, hp=-3, cy=8, cp=-9, cr=2, head=(8, -10, 0), nk=(8, -8, 0), jaw=26, on=0, g=(.10, -.20, .38), sw=((.12, -.06, .99), (1, 0, -.1)), eR=(.1, -1, -.2), hL=(.10, .44, .02), eL=(-.5, .2, -1), fL=(.24, .14, 0, 8, 0), fR=(-.20, -.15, 0, -34, 14)); f = pose(hip=(.10, .0, -.10), hy=-12, hp=4, cy=-20, cp=8, head=(0, 0, 0), jaw=22, on=0, g=(.44, -.20, -.02), sw=((.97, -.02, .22), (.2, 0, -1)), eR=(-.2, -1, -.4), hL=(-.08, .34, -.34), eL=(-.7, .4, -.6), fL=(.40, .14, 0, 4, 0), fR=(-.24, -.15, 0, -44, 18))
    v = pose(hip=(.0, -.01, -.06), hy=-9, hp=-1, cy=-6, cp=0, head=(4, 0, 0), jaw=12, on=0, g=(.38, -.30, .03), sw=((.30, -.20, .93), (.95, 0, -.3)), eR=(.0, -1, -.35), hL=(.18, .20, -.14), eL=(-.5, .7, -.7), fL=(.24, .14, 0, 8, 0), fR=(-.24, -.15, 0, -40, 8))   # the hand travels in front of the shoulder, not through it
    p = seq(n, (0, s), (6, d), (10, v), (14, u), (29, u), (35, f), (44, f), (57, s)); w = np.sin(np.arange(n) * 1.3) * bump(n, 14, 17, 26, 29); p = shift(p, g=col(0, 0, .012 * w)); return step(step(p, 'L', 30, 35, .06), 'L', 46, 54, .04), dict(hit=14 / (n - 1))
@clip('ult')
def _():   # R, falcon storm: low start, long flying lunge behind the point, sweeping cut out of it
    n = 54; s = P1(); c = P1(hip=(-.12, -.02, -.27), hy=-36, hp=12, cy=-44, cp=26, head=(0, 6, 0), jaw=4, g=(.06, -.28, -.30), sw=((.95, .18, .22), (.22, 0, -1)), eR=(-1, -.5, -.1), fL=(.26, .14, 0, 4, 0), fR=(-.36, -.16, 0, -50, 10)); L = dict(hip=(.30, .0, -.23), hy=-8, hp=26, cy=-8, cp=42, head=(0, 8, 0), jaw=22, g=(.54, -.02, .02), sw=((.99, .0, .06), (.05, .2, -1)), fL=(.66, .11, 0, 0, 0), fR=(-.50, -.13, .04, -30, 60)); l = pose(**L); e = pose(hip=(.22, .02, -.18), hy=24, hp=10, cy=44, cp=20, cr=-4, head=(6, 6, 0), jaw=16, g=(.20, .28, -.20), sw=((-.15, .97, .15), (-1, -.15, .1)), eR=(.1, -1, -.2), eL=(-.4, 1, -.2), fL=(.52, .13, 0, 14, 0), fR=(-.24, -.15, 0, -20, 34)); r = P1(hip=(.08, 0, -.13), cy=-4, g=(.28, -.04, -.32), sw=((.74, .18, .65), (.65, 0, -.74)), fL=(.42, .13, 0, 6, 0), fR=(-.27, -.15, 0, -42, 10))
    p = seq(n, (0, s), (9, c), (12, c), (17, l), (29, l), (34, e), (39, e), (53, s)) if 0 else seq(n, (0, s), (9, c), (12, c), (17, l), (28, l), (33, e), (37, e), (45, r), (53, s)); return step(step(p, 'L', 11, 17, .12), 'L', 43, 51, .05), dict(hit=17 / (n - 1))
# ------------------------------------------------ being hit
def recoil(n, peak, f=2.6, z=.38): t = np.arange(n) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(P1(), n), hip=col(-.06 * r, .01 * r, -.03 * np.abs(r)), g=col(-.06 * r, .02 * r, .04 * r), mis=col(0 * r, 0, 0, 14 * np.abs(r))), body=pitch(-9 * r) * yaw(-12 * r), head=yaw(-13 * r) * pitch(-3 * r) * roll(5 * r)), {}
@clip('hit2')
def _(): n = 13; r = recoil(n, 1.); return turn(shift(hold(P1(), n), hip=col(-.03 * r, -.04 * r, -.05 * np.abs(r)), g=col(-.03 * r, -.02 * r, -.03 * r), mis=col(0 * r, 0, 0, 12 * np.abs(r))), body=pitch(10 * r) * yaw(12 * r) * roll(7 * r), head=yaw(12 * r) * pitch(7 * r) * roll(-7 * r)), {}
@clip('hithard')
def _():   # driven back a step, catches herself, point up again at once
    n = 28; b = pose(hip=(-.24, -.02, -.12), hy=-26, hp=-8, cy=-38, cp=-14, cr=6, head=(-14, -8, 8), jaw=20, g=(.14, -.24, -.20), sw=((.10, -.45, .88), (.9, 0, -.1)), fL=(.16, .14, 0, 6, -12), fR=(-.52, -.16, 0, -44, 0)); g = pose(hip=(-.18, 0, -.20), hy=-22, hp=8, cy=-22, cp=18, head=(0, 6, 0), jaw=8, g=(.24, -.12, -.38), sw=((.78, .08, .60), (.6, 0, -.8)), fL=(.18, .14, 0, 6, 0), fR=(-.52, -.16, 0, -44, 0))
    p = seq(n, (0, P1()), (5, b), (8, b), (14, g), (18, g), (27, P1())); return step(step(p, 'R', 0, 5, .06), 'R', 19, 26, .05), {}
def parry(b, back, up): n = 15; r = recoil(n, 1., 3.); k = ramp(n, 0, 2.5) * (1 - ramp(n, 7, 14)); return shift(blend(hold(P1(), n), hold(b, n), k), hip=col(-.04 * r, 0, -.02 * np.abs(r)), g=col(-back * r, 0, up * r))
@clip('block1')
def _(): return parry(P1(hip=(-.02, 0, -.14), cy=-8, cp=2, head=(0, 6, 0), g=(.34, -.10, .06), sw=((.30, .92, .24), (.6, -.3, .75)), eR=(-.2, -1, -.4), eL=(-.1, 1, -.5)), .06, -.06), {}   # high parry, blade across above the head
@clip('block2')
def _(): return turn(parry(P1(hip=(.0, .02, -.13), cy=16, cp=4, head=(2, 4, 0), g=(.32, .12, -.34), sw=((.42, .22, .88), (.5, .85, -.4))), .04, 0), body=yaw(6 * recoil(15, 1., 3.))), {}    # beats the blow aside to her left
# ------------------------------------------------ dying
@clip('death', land=30 / FPS)
def _():   # sinks to her knees, the sword holds her for a moment, then falls forward onto her side
    n = 58; K = dict(fL=(-.30, .13, .02, 6, 78), fR=(-.40, -.14, .02, -8, 80)); a = pose(hip=(-.05, 0, -.12), hp=-4, cp=-12, cy=-22, head=(-8, -16, 6), jaw=22, g=(.20, -.20, -.34), sw=((.60, -.40, .60), (.7, 0, -.6))); k = pose(hip=(.02, 0, -.52), hp=4, cp=14, head=(4, 24, 6), jaw=12, g=(.34, -.10, -.36), sw=((.62, -.1, -.78), (-.7, 0, -.6)), **K); b = pose(hip=(.05, 0, -.53), hp=10, cp=26, cy=6, head=(6, 36, 8), jaw=10, on=.3, g=(.34, -.10, -.34), sw=((.70, -.2, -.70), (-.7, 0, -.7)), hL=(.26, .10, -.36), **K)
    g = pose(hip=(.26, .02, -.90), hy=8, hp=76, hr=18, cy=12, cp=82, cr=26, head=(40, 78, 30), nk=(26, 80, 26), jaw=10, on=0, cf=1, g=(.06, -.30, .42), sw=((-.2, -.55, .8), (.5, -.7, -.3)), eR=(-.2, -1, .1), hL=(.10, .28, .34), eL=(-.3, 1, .1), fL=(-.50, .16, .05, 14, 96), fR=(-.60, -.12, .02, -14, 100)); g = settle(g, 'death', .5, 200); f = {**g, 'mis': g['mis']}
    p = seq(n, (0, P1()), (6, a), (15, k), (19, b), (24, b), (32, f), (40, g), (57, g)); q = bump(n, 32, 35, 35, 39); return turn(shift(p, hip=col(0, 0, .025 * q)), body=pitch(-2 * q)), {}
@clip('death2', land=26 / FPS)
def _():   # struck in the chest, staggers back and falls on her back, sword arm flung out
    n = 54; a = pose(hip=(-.14, 0, -.10), hy=-20, hp=-8, cp=-20, cy=-34, head=(-16, -22, 6), jaw=22, on=.2, g=(.12, -.36, -.12), sw=((.2, -.7, .70), (.7, 0, -.5)), hL=(.24, .30, -.12), fL=(.18, .14, 0, 6, -10), fR=(-.50, -.16, 0, -40, 0)); b = pose(hip=(-.42, 0, -.20), hy=-6, hp=-20, cp=-34, cy=-8, head=(4, -26, -6), jaw=16, on=0, g=(.16, -.44, -.02), sw=((.35, -.75, .55), (.5, 0, -.8)), hL=(.26, .34, .02), fL=(-.24, .16, 0, 10, 0), fR=(-.54, -.18, 0, -36, 10))
    A = dict(cf=1, on=0, g=(-.02, -.62, -.02), eR=(-.3, -.4, -.8), sw=((.25, -.95, .0), (.9, .2, -.1)), hL=(.02, .42, -.26), eL=(-.4, .7, -.5)); g = pose(hip=(-.72, .02, -.90), hy=6, hp=-82, hr=-4, cp=-88, cy=8, cr=-6, head=(16, -78, -18), nk=(10, -84, -10), jaw=10, fL=(.02, .22, .02, 22, -20), fR=(-.06, -.20, .02, -34, -40), **A); g = settle(g, 'death2', .5, 160); f = {**g, 'hip': g['hip'] + [0, 0, .04]}
    p = seq(n, (0, P1()), (6, a), (15, b), (18, b), (28, f), (34, g), (53, g)); p = step(step(p, 'R', 1, 6, .06), 'L', 7, 14, .08); return shift(p, hip=col(0, 0, .02 * bump(n, 28, 31, 31, 35))), {}
@clip('death3', land=36 / FPS)
def _():   # one knee, leans on the sword, looks up once more, slides down along it to the side
    n = 66; K = dict(fL=(.22, .15, 0, 10, 0), fR=(-.40, -.14, .02, -10, 80)); a = pose(hip=(-.02, -.01, -.42), hy=-10, hp=6, cy=-8, cp=22, head=(0, 28, 4), jaw=10, g=(.40, -.08, -.12), sw=((.38, -.05, -.92), (.9, 0, .4)), **K); b = pose(hip=(-.02, -.01, -.41), hy=-10, hp=2, cy=-8, cp=6, head=(6, -12, 0), jaw=8, g=(.42, -.08, .0), sw=((.32, -.05, -.94), (.9, 0, .4)), **K)
    g = pose(hip=(.0, -.24, -.88), hy=-6, hp=8, hr=80, cy=-8, cp=14, cr=84, head=(-10, 20, 76), nk=(-8, 18, 80), jaw=8, cf=1, on=0, g=(.44, -.10, -.16), eR=(-.4, -.8, -.4), sw=((.6, .1, -.8), (-.8, 0, -.6)), hL=(.32, .0, -.34), eL=(-.5, .7, -.4), fL=(.20, -.10, .08, -10, 10), fR=(-.34, -.26, .04, -14, 50)); g = settle(g, 'death3', .5, 200); f = {**g, 'hip': g['hip'] + [0, 0, .06], 'hdR': (Ro.from_quat(g['hdR']) * roll([-18.])).as_quat()[0]}
    return seq(n, (0, P1()), (9, a), (14, a), (21, b), (27, b), (38, f), (45, g), (65, g)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # lifts the sword to the sky with both hands, lowers it, breathes out
    n = 121; F = dict(fL=(.10, .14, 0, 14, 0), fR=(-.10, -.14, 0, -22, 0)); r = S3(**F); u = pose(hip=(.02, 0, -.005), hp=-3, cp=-10, cy=2, head=(0, -14, 0), nk=(0, -12, 0), jaw=20, on=0, g=(.10, -.18, .40), sw=((.08, -.10, .99), (1, 0, -.1)), eR=(.1, -1, -.2), hL=(.04, .32, -.34), eL=(-.7, .5, -.5), **F); p = seq(n, (0, r), (14, S3(hip=(0, 0, -.06), cp=10, head=(0, 8, 0), **F)), (26, u), (72, u), (92, r), (120, r)); b = alive(r, n, 9, 3, .8); k = np.sin(np.arange(n) * .55) * bump(n, 26, 32, 62, 70); return turn(shift(p, hip=b['hip'] - r['hip'], g=col(0, 0, .02 * k)), body=pitch(-1.5 * k)), {}
@clip('victory2', True)
def _():   # salute: hilt before the face, blade upright, then the blade sweeps down to the side
    n = 131; F = dict(fL=(.04, .11, 0, 14, 0), fR=(.0, -.11, 0, -16, 0)); r = S1(**F); u = pose(hip=(0, 0, -.005), cp=0, head=(0, 6, 0), on=0, g=(.30, -.03, -.06), sw=((.05, .02, 1), (0, 1, 0)), eR=(-.2, -1, -.6), hL=(.03, .13, -.54), eL=(-.9, .5, -.1), **F); w = pose(hip=(.01, -.01, -.01), cy=-14, cp=1, head=(-6, 0, 0), on=0, g=(.16, -.48, -.40), sw=((.45, -.75, -.48), (-.3, .3, -.9)), eR=(-.5, -.8, -.3), hL=(.03, .13, -.54), eL=(-.9, .5, -.1), **F); p = seq(n, (0, r), (18, u), (56, u), (66, w), (84, w), (108, r), (130, r)); b = alive(r, n, 11, 3, .7); return turn(shift(p, hip=b['hip'] - r['hip']), head=pitch(8 * bump(n, 26, 36, 44, 54))), {}
# ------------------------------------------------ the great flood
def loose(n, seed):
    """limp body in the water: arms and legs drift behind the turning trunk, the sword stays in her right hand"""
    u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); F = dict(fL=(.08, .14, .26, 8, 34), fR=(-.10, -.15, .30, -10, 38)); p = hold(pose(hip=(0, 0, -.06), cp=6, on=0, jaw=22, g=(.18, -.38, .0), sw=((.4, -.7, .4), (.3, -.2, -.9)), eR=(-1, -.25, -.5), hL=(.14, .38, .0), eL=(-.4, 1, -.2), **F), n)
    p = shift(p, g=col(w(.20, 3.4), w(.08, 4), w(.28, 5)), hL=col(w(.20, 0), w(.10, 1), w(.32, 2)), fL=col(w(.28, 1), w(.05, 2), w(.14, 3), 0 * u, w(18, 1)), fR=col(w(.28, 4.2), w(.05, 0), w(.14, 6), 0 * u, w(18, 4))); p['sw'] = (pitch(w(30, 2)) * yaw(w(24, 3)) * Ro.from_quat(p['sw'])).as_quat(); return turn(p, body=pitch(w(18, 0)) * yaw(w(14, 2)) * roll(w(10, 3)), head=pitch(w(20, 5)) * roll(w(16, 1)))
@clip('awe', True)
def _():   # the sword sinks, she looks up at the wall of water, free hand half raised, then gives one breath of ground
    n = 91; k = bump(n, 30, 48, 58, 80); p = alive(but(S1, hip=(-.02, 0, -.01), cp=-7, hp=-2, head=(4, -22, 0), nk=(2, -14, 0), jaw=10, hL=(.20, .16, -.34), eL=(-.6, .8, -.3))(), n, 41, 4, .9); return turn(shift(p, hip=col(-.035 * k, 0, 0 * k), hL=col(.05 * k, .02 * k, .09 * k)), body=pitch(-4 * k), head=pitch(-5 * k) * yaw(6 * k)), {}
@clip('panic', True)
def _():   # sprints for the high ground, sword in one hand, waves her line along and looks back
    m = 20; n = 3 * (m - 1) + 1; p, v = gait(pose(hip=(.05, 0, -.075), cp=17, hp=9, head=(0, 0, 0), jaw=14, on=0, g=(.02, -.32, -.40), sw=((-.45, -.55, .35), (.2, -.3, -.9)), eR=(-1, -.7, .1), hL=(.14, .12, -.30), eL=(-1, .6, -.2)), m, .54, .33, .22, .0, dy=.07, off=62, strike=-6); p = {q: np.concatenate([x[:-1]] * 3 + [x[:1]]) for q, x in p.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; c, s = np.cos(u), np.sin(u); k = bump(n, 14, 24, 34, 46)
    p = shift(p, hip=col(0, .012 * np.sin(u - .2), .040 * np.cos(2 * u + 1.2)), g=col(.22 * c, 0, .10 * np.sin(u + 4)), hL=col(-.30 * c, -.05 * c, .08 - .14 * c)); p['sw'] = (pitch(-14 * c) * Ro.from_quat(p['sw'])).as_quat(); return turn(p, hipR=yaw(-12 * c) * roll(3 * s), body=yaw(12 * np.cos(u - .2) - 22 * k) * roll(-4 * s) * pitch(2.5 * np.cos(2 * u + .4)), head=yaw(-44 * k) * pitch(-8 * k)), dict(speed=v)
@clip('brace', True)
def _():   # one knee low, sword planted slanting before her in both hands, face turned away behind the arm
    n = 61; k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); p = alive(pose(hip=(.0, 0, -.30), hy=-16, hp=10, cy=-22, cp=20, head=(-6, 14, 0), jaw=4, g=(.34, -.10, -.14), sw=((.30, .45, .84), (.8, -.5, 0)), fL=(.30, .15, 0, 6, 0), fR=(-.38, -.17, 0, -36, 20)), n, 43, 3, .5); return turn(shift(p, hip=col(t(.004, 1), t(.004, 2), .012 * k), g=col(0 * k, t(.004, 4), t(.005, 5))), body=pitch(t(.6, 3)), head=pitch(-12 * k)), {}
@clip('swept', True)
def _(): return loose(61, 1), {}
@clip('swept2', True)
def _(): return loose(71, 2), {}
if __name__ == '__main__':
    want = sys.argv[1:] or list(C); G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); out = D + '/out'; os.makedirs(out, exist_ok=True); js = dict(fps=FPS, joints=NB, names=NAMES, clips=[]); data = []; at = 0
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, e = fn(); e = {**meta, **e}; dead = name.startswith('death'); M = solve(p, loop, e.get('speed', 0) * (1 if name[:3] in ('run', 'pan') else .5), 0. if dead else 1., 1, .3 if dead else 1., name); assert np.isfinite(M).all(), name; M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .18)) if name.startswith('swept') else ground(M, 'run' if name == 'panic' else name, loop)
        R = G @ M[..., :3] @ G.T; T = M[..., 3] @ G.T; data.append(np.concatenate([R, T[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in e.items()})); at += len(M)
    np.concatenate(data).tofile(out + '/yrsa.bin'); json.dump(js, open(out + '/yrsa.json', 'w'), indent=1); print(at, 'pictures', round(at / FPS, 1), 's'); print([(c['name'], c['frames'], c.get('speed')) for c in js['clips'] if c.get('speed')])
