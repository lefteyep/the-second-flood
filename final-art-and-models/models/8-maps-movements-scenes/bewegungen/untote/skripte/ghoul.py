"""All movements of the Grave Ghoul.  FIG=ghoul python ghoul.py [name ...] -> out/ghoul.json + .bin
A rotten gravedigger, bent under his coffin. The two iron shovels pull his long arms down; he throws them ahead and falls after them, every blow costs him his balance."""
import sys
from umotion import *
def A(d, e=(.7, -.7, 0)): return (d, e)          # right shovel: where it points, across its blade
def B(d, e=(.7, .7, 0)): return (d, e)           # left shovel
FT = dict(fL=(.20, .25, 0, 4, 0), fR=(-.14, -.28, 0, -10, 0))
G1 = but(pose, hip=(.02, .01, -.10), hy=-6, hp=4, hr=2, cy=-8, cp=8, cr=4, head=(4, -6, -8), nk=(-2, 4, -2), jaw=16, hR=(.30, -.20, -.48), eR=(-.6, -1, .1), ax=A((.62, -.20, -.76)), hL=(.40, .16, -.44), eL=(-.6, 1, .1), sh=B((.70, .16, -.70)), **FT)
G2 = but(G1, hip=(.0, .03, -.15), hy=8, cy=16, cp=14, cr=-6, head=(-4, -14, 12), jaw=26, hR=(.42, -.14, -.36), ax=A((.80, .05, -.55)), hL=(.22, .24, -.52), sh=B((.55, .30, -.78)))
G3 = but(G1, hip=(.04, -.03, -.08), cy=-20, cp=2, cr=10, head=(0, -4, -20), jaw=8, hR=(.12, -.24, -.60), ax=A((.25, -.25, -.93)), hL=(.44, .10, -.34), sh=B((.85, -.10, -.45)))
R1 = but(pose, hip=(.0, -.01, -.05), hy=4, hp=2, hr=3, cy=6, cp=4, cr=6, head=(6, 8, -14), nk=(4, 8, -6), jaw=12, hR=(.02, -.16, -.62), eR=(-.8, -1, 0), ax=A((.10, -.10, -.98)), hL=(.08, .14, -.61), eL=(-.8, 1, 0), sh=B((.08, .12, -.98)), fL=(.14, .22, 0, 6, 0), fR=(-.02, -.25, 0, -14, 0))
R2 = but(R1, hip=(.0, .03, -.07), hy=-4, hr=-3, cy=-6, cp=10, cr=-7, head=(-6, 4, 14), nk=(-4, 8, 6), jaw=20)
R3 = but(R1, hip=(.02, .0, -.09), cy=0, cp=12, cr=2, head=(0, -2, 4), jaw=10)
def sick(p0, n, seed, s=1., every=11):
    """rotten balance: he sways slowly like a drunk, small twitches in neck and hands, jaw hangs and works"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 29 + i, f); K = lambda a, i: ticks(n, a * s, seed * 13 + i, every); p = hold(p0, n)
    p = shift(p, hip=col(L(.018, 1), L(.026, 2), -.4 * np.abs(L(.016, 3))), hR=col(L(.025, 4), L(.015, 5), K(.014, 6)), hL=col(L(.025, 7), L(.015, 8), K(.014, 9)), mis=col(np.abs(L(6, 10, (2, 3, 5))) + np.abs(K(4, 11)), 0, 0))
    p = turn(p, hipR=roll(L(2.0, 12)), body=yaw(L(2.6, 13)) * pitch(L(2.4, 14)) * roll(L(3.0, 15)), head=yaw(K(7, 16)) * pitch(L(3, 17)) * roll(K(7, 18))); p['ax'] = (Ro.from_quat(p['ax']) * pitch(L(4, 19))).as_quat(); p['sh'] = (Ro.from_quat(p['sh']) * pitch(L(4, 20))).as_quat(); return p
def reel(p, i, a=1., side=1., len_=20):
    """after the blow he overbalances and catches himself: one slow heavy sway"""
    n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = a * np.exp(-t / 9.) * np.sin(t * 2 * np.pi / len_) * (np.arange(n) >= i) * (1 - ramp(n, n - 8, n - 1)); return turn(shift(p, hip=col(.03 * r, .05 * side * r, -.02 * np.abs(r)), mis=col(10 * np.abs(r), 0, 0)), hipR=roll(5 * side * r), body=roll(10 * side * r) * pitch(5 * r), head=roll(-8 * side * r) * yaw(8 * side * r))
@clip('idle', True)
def _(): return sick(R1(), 97, 1), {}
@clip('idle2', True)
def _():   # smells something: the head goes low and forward, sniffs in jerks from side to side, comes up with the jaw open
    n = 127; k = bump(n, 14, 34, 82, 104); p = sick(R3(), n, 2, .7); y = curve(n, (0, 0), (34, 0), (39, 24), (52, 24), (57, -22), (72, -22), (78, 0), (126, 0)); sn = 5 * k * np.abs(np.sin(np.arange(n) * .55)); o = bump(n, 86, 98, 106, 120); return turn(shift(p, hip=col(.05 * k, 0, -.07 * k), hR=col(.06 * k, 0, .05 * k), hL=col(.06 * k, 0, .05 * k), mis=col(24 * o, 0, 0)), body=pitch(20 * k - 6 * o) * yaw(.35 * y), head=yaw(y) * pitch(-16 * k - sn - 14 * o)), {}
@clip('idle3', True)
def _():   # lifts the bloody shovel to his mouth and tears something off it
    n = 131; a = R2(); b = R2(cp=6, cr=-4, head=(-10, 10, -6), nk=(-8, 12, -4), jaw=28, hR=(.36, .02, -.22), eR=(-.2, -1, -.4), ax=A((.05, .52, .85), (1, 0, 0)), hL=(.14, .16, -.58)); p = seq(n, (0, a), (12, a), (30, b), (84, b), (102, a), (130, a), lead=.4); d = sick(a, n, 3, .6); p = shift(p, hip=d['hip'] - a['hip']); t = np.arange(n); k = bump(n, 32, 38, 78, 84); pull = k * np.maximum(0, np.sin(t * 2 * np.pi / 17)) ** 3; ch = bump(n, 84, 90, 112, 122) * (.5 + .5 * np.sin(t * .9)); return turn(shift(p, mis=col(-20 * pull + 12 * ch, 0, 0), hR=col(.05 * pull, 0, -.04 * pull)), head=pitch(-16 * pull) * roll(12 * pull) * yaw(-10 * pull)), {}
@clip('ready', True)
def _(): return sick(G1(), 67, 4, .8, 9), {}
@clip('ready2', True)
def _():   # sways wide from foot to foot, shovels swing, snaps with the teeth
    n = 91; u = np.arange(n) / (n - 1) * 2 * np.pi; s = np.sin(2 * u); p = sick(G2(), n, 5, .5, 9); b = bump(n, 50, 53, 55, 62); return turn(shift(p, hip=col(.05 * b, .055 * s, -.02 * np.abs(s)), hR=col(.05 * np.sin(2 * u - .8), .04 * np.sin(2 * u - .8), 0), hL=col(-.05 * np.sin(2 * u - .8), .04 * np.sin(2 * u - .8), 0), mis=col(22 * bump(n, 44, 50, 52, 54) - 18 * b, 0, 0)), hipR=roll(-4 * s), body=roll(-8 * np.sin(2 * u - .4)) * pitch(8 * b), head=roll(9 * s) * pitch(-14 * b)), {}
@clip('ready3', True)
def _():   # beats the shovels together twice in front of him, stretches the neck and screams without a voice
    n = 111; a = G1(); o = G1(hip=(.0, 0, -.12), cy=0, cp=6, cr=0, hR=(.36, -.30, -.26), ax=A((.80, -.20, .20)), hL=(.36, .30, -.26), sh=B((.80, .20, .20)), head=(0, -8, 0)); c = but(lambda **k: {**o, **k}, hR=V(.46, -.07, -.24), hL=V(.46, .07, -.24), ax=axe((.80, .25, .30), (.5, -.7, 0)), sh=shield((.80, -.25, .30), (.5, .7, 0)))(); y = G1(hip=(.05, 0, -.13), cy=0, cp=-4, cr=0, hR=(.10, -.42, -.36), ax=A((.55, -.60, -.45)), hL=(.10, .42, -.36), sh=B((.55, .60, -.45)), head=(0, -26, 0), jaw=38)
    p = seq(n, (0, a), (12, o), (17, o), (20, c), (23, o), (30, o), (33, c), (37, o), (50, y), (78, y), (98, a), (110, a), lead=.3); d = sick(a, n, 6, .5); q = bump(n, 48, 54, 74, 82); p = shift(p, hip=d['hip'] - a['hip'], mis=col(tremble(n, 5, 3) * q, 0, 0)); return turn(p, head=roll(tremble(n, 4, 5) * q) * yaw(12 * q * np.sin(np.arange(n) * .22))), {}
# ------------------------------------------------ going: never two equal steps
def shamble(base, m, a, duty, lift, x0, ph, dy, yw, dl=(0, 0), **k):
    """two double steps; the second one of each foot falls shorter or wider, so that he staggers"""
    p, v = gait(base, m, a, duty, lift, x0, ph, dy, yw, **k); p = {q: np.concatenate([x[:-1], x[:-1], x[:1]]) for q, x in p.items()}; n = 2 * (m - 1) + 1; u = np.arange(n) / (m - 1) * 2 * np.pi
    for s, h, w in (('fL', ph[0], dl[0]), ('fR', ph[1], dl[1])): c = (np.arange(n) / (m - 1) + h); e = np.floor(c) % 2 == 1; t = c % 1; z = np.where(t < duty, 1., 1 - ease((t - duty) / (1 - duty))); z0 = np.where(t >= duty, ease((t - duty) / (1 - duty)), 0); g = np.where(e, z, z0); f = p[s].copy(); f[:, 1] += w * g; f[-1] = f[0]; p[s] = f
    return p, v, n, u
@clip('walk', True)
def _():   # shuffles bent low, the shovel edges drag over the floor, now and then a leg gives way sideways
    m = 36; p, v, n, u = shamble(pose(hip=(.02, 0, -.10), hp=6, cp=14, head=(0, -4, 0), nk=(0, 6, 0), jaw=16, hR=(-.02, -.14, -.63), eR=(-.9, -1, 0), ax=A((-.30, -.14, -.94)), hL=(-.02, .14, -.63), eL=(-.9, 1, 0), sh=B((-.30, .14, -.94))), m, .30, .64, .085, -.02, (0, .46), .17, (10, -18), (.0, -.10), strike=-8, off=40); a = 2 * np.pi * .30; q = np.cos(u - a); g = np.cos(u / 2 - 2.4)
    p = shift(p, hip=col(.02 * np.cos(2 * u), .062 * q - .035 * np.maximum(0, g), .022 * np.cos(2 * u + 1.) - .035 * np.maximum(0, g) ** 3), hR=col(.13 * np.cos(u - .5), 0, .02), hL=col(-.13 * np.cos(u - .5), 0, .02), mis=col(6 * np.maximum(0, g), 0, 0)); return turn(p, hipR=yaw(-9 * np.cos(u)) * roll(-6 * q), body=roll(-9 * np.cos(u - a - .5) - 9 * np.maximum(0, g) ** 2) * yaw(10 * np.cos(u - .3)) * pitch(5 * np.cos(2 * u + .8) + 7 * np.maximum(0, g) ** 3), head=roll(12 * np.cos(u - a - 1.) + 8 * np.maximum(0, g)) * yaw(-8 * np.cos(u - .6))), dict(speed=v)
@clip('walk2', True)
def _():   # stalks in fighting crouch, shovels ahead, head low
    m = 32; p, v, n, u = shamble(G1(hip=(.02, 0, -.16), hy=0, hr=0, cy=0, cr=0, cp=12, head=(0, -12, 0), nk=(0, 0, 0), jaw=22), m, .30, .62, .10, .0, (0, .5), .20, (12, -16), (.04, -.04), strike=-6, off=38); a = 2 * np.pi * .31; q = np.cos(u - a); g = np.cos(u / 2 - .7)
    p = shift(p, hip=col(0, .05 * q, .018 * np.cos(2 * u + 1.)), hR=col(.09 * np.cos(u - .5), 0, .03 * g), hL=col(-.09 * np.cos(u - .5), 0, -.03 * g)); return turn(p, hipR=yaw(-9 * np.cos(u)) * roll(-5 * q), body=roll(-7 * np.cos(u - a - .4)) * yaw(9 * np.cos(u - .3) + 5 * g) * pitch(3 * np.cos(2 * u + .8)), head=roll(8 * np.cos(u - a - .9)) * yaw(-7 * np.cos(u - .4) - 9 * g)), dict(speed=v)
def lope(n, v, hR, ax, hL, sh, cp, jaw, sw):
    """half run, half fall: long step left, short catching step right, the trunk drops and is thrown up again"""
    T = (n - 1) / FPS; p = hold(pose(hip=(.05, 0, -.11), hp=10, cp=cp, head=(0, -14, 0), nk=(0, -4, 0), jaw=jaw, hR=hR, eR=(-.9, -1, .2), ax=ax, hL=hL, eL=(-.9, 1, .2), sh=sh), n); p['fL'] = leg(n, 0, v * .36 * T / 2, .36, .22, .04, .16, 8, strike=-6, off=54); p['fR'] = leg(n, .58, v * .36 * T / 2, .36, .17, .0, -.19, -16, strike=-4, off=50); u = np.arange(n) / (n - 1) * 2 * np.pi; a = 2 * np.pi * .18; q = np.cos(u - a)
    p = shift(p, hip=col(.03 * np.cos(u - 1.2), .045 * q, .040 * np.cos(2 * u + 1.3) + .022 * np.cos(u + 2.6)), hR=col(sw * np.cos(u - .3), 0, .3 * sw * np.sin(u)), hL=col(-sw * np.cos(u - .3), 0, -.3 * sw * np.sin(u)), mis=col(8 * np.cos(2 * u), 0, 0)); return turn(p, hipR=yaw(-13 * np.cos(u)) * roll(-6 * q) * pitch(4 * np.cos(u + .6)), body=roll(-9 * np.cos(u - a - .4)) * yaw(14 * np.cos(u - .3)) * pitch(9 * np.cos(u + .9)), head=roll(8 * np.cos(u - a - .8)) * yaw(-9 * np.cos(u - .5)) * pitch(-7 * np.cos(u + .7))), v
@clip('run', True)
def _(): p, v = lope(24, 3.5, (-.06, -.24, -.52), A((-.45, -.30, -.84)), (-.06, .24, -.52), B((-.45, .30, -.84)), 20, 24, .20); return p, dict(speed=v)
@clip('run2', True)
def _(): p, v = lope(23, 3.7, (.30, -.24, -.30), A((.86, -.14, -.34)), (.34, .22, -.24), B((.90, .10, -.25)), 14, 32, .13); return p, dict(speed=v)   # shovels stretched out towards the prey
# ------------------------------------------------ blows: throws the iron and falls after it
W_ = dict(fL=(.16, .25, 0, 4, 0), fR=(-.20, -.28, 0, -16, 0)); L_ = dict(fL=(.50, .24, 0, 2, 0), fR=(-.22, -.27, 0, -18, 40)); LR = dict(fL=(-.20, .27, 0, 16, 40), fR=(.46, -.24, 0, -4, 0))
def back(**k): return G1(**{**dict(hip=(.12, .0, -.13), cp=14, jaw=24, fL=(.50, .24, 0, 2, 0), fR=(-.18, -.28, 0, -14, 16)), **k})
@clip('attack')
def _():   # right shovel swung high over the coffin and slammed down with a long lunge
    n = 50; s = G1(); w = pose(hip=(-.06, -.02, -.05), hy=-16, hp=-4, cy=-30, cp=-22, cr=10, head=(-2, -8, -14), nk=(-10, -8, -4), jaw=30, hR=(-.02, -.20, .50), eR=(-.1, -1, .1), ax=A((-.80, -.10, .45)), hL=(.42, .12, -.26), sh=B((.8, 0, -.4)), **W_); h = pose(hip=(.24, .0, -.24), hy=14, hp=16, cy=26, cp=30, cr=-8, head=(-4, 0, 6), nk=(6, 14, 0), jaw=20, hR=(.50, .02, -.32), eR=(-.3, -1, .3), ax=A((.78, .10, -.62)), hL=(-.20, .30, -.46), eL=(-.9, .7, 0), sh=B((-.55, .4, -.7)), **L_); hh = but(lambda **k: {**h, **k}, hip=V(.25, .03, -.27), hR=V(.44, .08, -.44))()
    p = seq(n, (0, s), (9, w), (14, w), (18, h), (21, hh), (28, hh), (37, back()), (49, s), lead=.8); p = step(step(p, 'L', 12, 18, .12), 'L', 38, 47, .06); return reel(thud(p, 18, .03), 24, .8, 1), dict(hit=18 / (n - 1))
@clip('attack2')
def _():   # left shovel as a scythe, flat across, the swing turns him almost right round
    n = 50; s = G1(); w = pose(hip=(-.03, .04, -.13), hy=26, hp=4, cy=62, cp=6, cr=-10, head=(14, -10, 14), jaw=24, hR=(.36, -.10, -.40), ax=A((.7, 0, -.7)), hL=(.02, .56, -.12), eL=(-.4, .5, -.8), sh=B((-.20, .95, .10)), **W_); m = pose(hip=(.12, .0, -.17), hy=-6, hp=8, cy=-4, cp=16, head=(-4, -8, 0), jaw=30, hR=(-.10, -.34, -.44), eR=(-.9, -.8, 0), ax=A((-.3, -.5, -.7)), hL=(.60, .18, -.18), eL=(-.2, .6, -.8), sh=B((.92, .36, -.05)), fL=(-.06, .27, .0, -4, 20), fR=(.30, -.26, 0, -8, 0)); e = pose(hip=(.14, -.04, -.18), hy=-34, hp=8, cy=-70, cp=18, cr=12, head=(-46, -4, -12), jaw=26, hR=(-.20, -.40, -.36), eR=(-.9, -.8, 0), ax=A((-.6, -.6, -.4)), hL=(.44, -.04, -.18), eL=(-.2, .8, -.6), sh=B((.45, -.88, -.05)), fL=(-.06, .27, 0, -14, 36), fR=(.30, -.26, 0, -18, 0))
    p = seq(n, (0, s), (9, w), (14, w), (18, m), (22, e), (29, e), (38, G1(hip=(.08, 0, -.14), cy=-14, fL=(.0, .27, 0, 0, 14), fR=(.24, -.27, 0, -12, 0))), (49, s), lead=.5); p = step(step(step(p, 'R', 12, 18, .10), 'R', 38, 47, .06), 'L', 30, 39, .05); return reel(p, 24, .9, -1), dict(hit=18 / (n - 1))
@clip('attack3')
def _():   # both shovels together: heaves them up over his head, holds, and drops them like a gravestone
    n = 54; s = G1(); w = pose(hip=(-.06, 0, -.02), hp=-6, cp=-30, head=(0, -14, 0), nk=(0, -12, 0), jaw=38, hR=(.06, -.10, .52), eR=(-.1, -1, .1), ax=A((-.62, .06, .66)), hL=(.06, .10, .52), eL=(-.1, 1, .1), sh=B((-.62, -.06, .66)), **W_); h = pose(hip=(.20, .0, -.33), hp=18, cp=36, head=(0, -2, 0), nk=(0, 14, 0), jaw=18, hR=(.50, -.10, -.36), eR=(-.3, -1, .2), ax=A((.72, .04, -.68)), hL=(.50, .10, -.36), eL=(-.3, 1, .2), sh=B((.72, -.04, -.68)), fL=(.46, .28, 0, 10, 0), fR=(-.22, -.30, 0, -20, 44)); hh = but(lambda **k: {**h, **k}, hip=V(.20, 0, -.37), hR=V(.46, -.10, -.42), hL=V(.46, .10, -.42))()
    p = seq(n, (0, s), (11, w), (17, w), (21, h), (24, hh), (32, hh), (42, back(cp=16)), (53, s), lead=.8); p = step(step(p, 'L', 15, 21, .12), 'L', 43, 51, .06); return reel(thud(p, 21, .045), 32, .5, -1), dict(hit=21 / (n - 1))
@clip('attack4')
def _():   # shears: both arms wide open, then clap shut on the prey
    n = 48; s = G1(); w = pose(hip=(-.05, 0, -.10), hp=0, cp=-10, head=(0, -14, 0), jaw=36, hR=(.06, -.62, -.06), eR=(-.5, -.4, -.8), ax=A((.20, -.96, .1)), hL=(.06, .62, -.06), eL=(-.5, .4, -.8), sh=B((.20, .96, .1)), **W_); h = pose(hip=(.20, .0, -.20), hp=12, cp=18, head=(0, -10, 0), jaw=22, hR=(.56, -.13, -.20), eR=(-.2, -.7, -.7), ax=A((.88, .42, -.05), (0, 0, 1)), hL=(.56, .13, -.16), eL=(-.2, .7, -.7), sh=B((.88, -.42, .03), (0, 0, 1)), **L_); x = but(lambda **k: {**h, **k}, hR=V(.52, .02, -.22), hL=V(.50, .0, -.14), ax=axe((.72, .68, -.1), (0, 0, 1)), sh=shield((.72, -.68, .05), (0, 0, 1)))()
    p = seq(n, (0, s), (9, w), (14, w), (18, h), (20, x), (28, x), (36, back()), (47, s), lead=.4); p = step(step(p, 'L', 12, 18, .11), 'L', 37, 45, .06); q = bump(n, 19, 22, 26, 30); return reel(turn(thud(p, 18, .012), body=yaw(6 * q * np.sin(np.arange(n) * 1.1)), head=yaw(-12 * q * np.sin(np.arange(n) * 1.1))), 28, .7, 1), dict(hit=18 / (n - 1))
@clip('attack5')
def _():   # throws himself forward and bites, both shovels hook behind the prey
    n = 50; s = G1(); w = pose(hip=(-.12, 0, -.26), hp=8, cp=14, head=(0, -22, 0), nk=(0, -6, 0), jaw=8, hR=(-.10, -.42, -.36), eR=(-1, -.8, .2), ax=A((-.2, -.7, -.6)), hL=(-.10, .42, -.36), eL=(-1, .8, .2), sh=B((-.2, .7, -.6)), fL=(.10, .26, 0, 6, 0), fR=(-.22, -.28, 0, -14, 14))
    f = pose(hip=(.22, 0, -.06), hp=14, cp=20, head=(0, -26, 0), nk=(0, -10, 0), jaw=40, hR=(.50, -.30, .02), eR=(-.3, -1, -.3), ax=A((.80, .30, .45)), hL=(.50, .30, .02), eL=(-.3, 1, -.3), sh=B((.80, -.30, .45)), fL=(.36, .24, .10, 2, 10), fR=(-.24, -.27, 0, -14, 56)); h = pose(hip=(.32, .0, -.25), hp=16, cp=30, head=(0, -10, 10), nk=(0, 10, 4), jaw=4, hR=(.48, -.12, -.10), eR=(-.3, -1, 0), ax=A((.30, .85, -.40)), hL=(.48, .12, -.10), eL=(-.3, 1, 0), sh=B((.30, -.85, -.40)), fL=(.56, .24, 0, 2, 0), fR=(-.22, -.27, 0, -18, 54))
    p = seq(n, (0, s), (9, w), (13, w), (17, f), (19, h), (33, h), (40, back(hip=(.16, 0, -.13), fL=(.56, .24, 0, 2, 0))), (49, s), lead=.3); p = step(p, 'L', 40, 48, .06); q = bump(n, 20, 22, 30, 33); t = np.arange(n); return turn(p, head=yaw(20 * q * np.sin(t * 1.25)) * roll(14 * q * np.sin(t * 1.25 + .6)) * pitch(-10 * q * np.maximum(0, np.sin(t * .6))), body=yaw(6 * q * np.sin(t * 1.25 - .5))), dict(hit=19 / (n - 1))
@clip('attack6')
def _():   # digs: drives the right shovel low past his foot and rips it up through the enemy
    n = 50; s = G1(); w = pose(hip=(-.02, -.05, -.30), hy=-24, hp=10, cy=-46, cp=22, cr=16, head=(-10, -10, -12), nk=(-16, 6, 0), jaw=16, hR=(-.22, -.34, -.50), eR=(-.8, -.9, .2), ax=A((-.66, -.36, -.64)), hL=(.40, .14, -.34), sh=B((.8, -.1, -.4)), fL=(.20, .26, 0, 8, 0), fR=(-.20, -.30, 0, -20, 20)); m = pose(hip=(.12, .0, -.17), hy=6, hp=4, cy=2, cp=8, cr=0, head=(0, -10, 0), jaw=30, hR=(.52, -.16, -.24), eR=(-.4, -1, -.2), ax=A((.94, -.05, .10)), hL=(-.04, .36, -.44), eL=(-.8, .8, 0), sh=B((-.3, .5, -.75)), fL=(.36, .25, 0, 6, 0), fR=(-.20, -.29, 0, -14, 40)); e = pose(hip=(.10, .03, -.04), hy=22, hp=-6, cy=40, cp=-20, cr=-10, head=(14, -20, 6), jaw=36, hR=(.34, .02, .46), eR=(.0, -1, -.2), ax=A((-.10, .30, .95), (1, 0, 0)), hL=(-.16, .40, -.40), eL=(-.8, .8, 0), sh=B((-.6, .5, -.55)), fL=(.36, .25, 0, 14, 0), fR=(-.20, -.29, 0, -4, 60))
    p = seq(n, (0, s), (9, w), (14, w), (18, m), (22, e), (28, e), (38, back(fL=(.36, .25, 0, 6, 0))), (49, s), lead=.5); p = step(step(p, 'L', 12, 18, .06), 'L', 38, 47, .05); return reel(p, 26, 1., 1), dict(hit=18 / (n - 1))
# ------------------------------------------------ being hit
def jolt(n, bx, by, bz, y, pt, r_, hy): r = recoil(n, 1., 2.7, .28); return turn(shift(hold(G1(), n), hip=col(bx * r, by * r, bz * np.abs(r)), hR=col(-.06 * r, -.05 * r, .03 * r), hL=col(-.06 * r, .05 * r, .02 * r), mis=col(24 * np.abs(r), 0, 0)), hipR=roll(.4 * r_ * r), body=pitch(pt * r) * yaw(y * r) * roll(r_ * r), head=yaw(hy * r) * pitch(-1.2 * pt * r) * roll(-1.6 * r_ * r))
@clip('hit1')
def _(): return jolt(13, -.05, .02, -.02, -16, -10, 7, -22), {}
@clip('hit2')
def _(): return jolt(13, -.02, -.05, -.04, 14, 8, -12, 20), {}
@clip('hithard')
def _():   # staggers two steps back, the coffin pulls him over, catches himself with a shovel
    n = 32; F = dict(fL=(-.22, .28, 0, 10, 0), fR=(-.42, -.30, 0, -18, 0)); b = pose(hip=(-.28, -.03, -.12), hy=-12, hp=-12, cy=-26, cp=-34, cr=14, head=(-18, -24, 16), nk=(-20, -30, 14), jaw=38, hR=(-.06, -.50, -.10), eR=(-.5, -.7, -.5), ax=A((-.2, -.9, .2)), hL=(.26, .50, .06), eL=(-.4, .8, -.5), sh=B((.5, .7, .5)), **F); c = pose(hip=(-.24, .02, -.24), hp=8, cy=10, cp=18, cr=-8, head=(4, -4, 8), jaw=22, hR=(.24, -.28, -.52), ax=A((.45, -.3, -.8)), hL=(.34, .24, -.48), sh=B((.5, .2, -.8)), **F)
    p = seq(n, (0, G1()), (5, b), (10, b), (17, c), (20, c), (31, G1()), lead=.5); return step(step(step(step(p, 'R', 0, 5, .07, 6), 'L', 3, 9, .08, 6), 'R', 18, 25, .06), 'L', 23, 30, .07), {}
@clip('block1')
def _(): n = 15; b = G1(hip=(-.03, 0, -.15), cy=0, cp=6, cr=0, head=(0, 4, 0), jaw=6, hR=(.42, -.10, -.12), ax=A((.12, .55, .82), (0, -.8, .5)), hL=(.46, .10, -.12), sh=B((.12, -.55, .82), (0, .8, .5))); r = recoil(n, 1., 3.2, .3); k = ramp(n, 0, 2) * (1 - ramp(n, 8, 14)); return turn(shift(blend(hold(G1(), n), hold(b, n), k), hip=col(-.05 * r, 0, -.03 * np.abs(r)), hR=col(-.09 * r, 0, -.04 * r), hL=col(-.09 * r, 0, -.04 * r)), body=pitch(-7 * r), head=pitch(8 * r)), {}   # shovels crossed
@clip('block2')
def _(): n = 15; b = G1(hip=(-.04, -.02, -.20), hy=20, cy=60, cp=20, cr=-14, head=(30, 14, -6), nk=(44, 22, -8), jaw=8, hR=(.36, -.02, -.44), ax=A((.6, .1, -.75)), hL=(.14, .24, -.52)); r = recoil(n, 1., 3.2, .3); k = ramp(n, 0, 3) * (1 - ramp(n, 8, 14)); return turn(shift(blend(hold(G1(), n), hold(b, n), k), hip=col(-.03 * r, .04 * r, -.02 * np.abs(r))), body=roll(8 * r) * yaw(-7 * r), head=roll(-6 * r)), {}   # ducks behind the coffin on his back
# ------------------------------------------------ dying
@clip('death', land=24 / FPS)
def _():   # knees give way, the coffin on his back presses him flat onto the face
    n = 56; K = dict(fL=(-.22, .24, .02, 8, 80), fR=(-.40, -.26, .02, -10, 80)); a = pose(hip=(.04, 0, -.24), hp=8, cp=6, cr=8, head=(4, -20, -14), jaw=38, hR=(.16, -.34, -.44), ax=A((.3, -.5, -.8)), hL=(.30, .28, -.40), sh=B((.4, .5, -.7)), **W_); b = pose(hip=(.12, 0, -.47), hp=10, cp=18, cr=4, head=(6, 4, -10), jaw=26, hR=(.34, -.30, -.36), ax=A((.7, -.4, -.5)), hL=(.36, .30, -.34), sh=B((.7, .4, -.5)), **K)
    f = pose(hip=(.34, .02, -.76), hp=62, cp=40, cr=6, head=(24, 26, 22), nk=(12, 40, 10), jaw=24, cf=1, hR=(.05, -.46, .34), eR=(-.4, -1, 0), ax=A((.6, -.4, .5)), hL=(.05, .44, .36), eL=(-.4, 1, 0), sh=B((.6, .4, .5)), fL=(-.56, .22, .03, 14, 100), fR=(-.60, -.26, .03, -16, 100)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (6, a), (13, b), (17, b), (24, {**g, 'hdR': f['hdR']}), (29, g), (55, g), lead=.4); return shift(p, hip=col(0, 0, .025 * bump(n, 24, 26, 26, 30))), {}
@clip('death2', land=22 / FPS)
def _():   # thrown over backwards: lands on the coffin, arms and head hang over its edges
    n = 58; F = dict(fL=(-.10, .28, 0, 10, 0), fR=(-.36, -.30, 0, -18, 0)); a = pose(hip=(-.24, 0, -.14), hp=-16, cp=-42, cr=6, head=(6, -30, -8), nk=(4, -36, -4), jaw=38, hR=(.0, -.56, .16), eR=(-.4, -.6, -.6), ax=A((-.2, -.8, .5)), hL=(.10, .54, .22), eL=(-.4, .6, -.6), sh=B((-.1, .8, .5)), **F)
    f = pose(hip=(-.62, .02, -.62), hy=6, hp=-62, cy=8, cp=-116, cr=4, head=(10, -140, 14), nk=(8, -128, 8), jaw=38, cf=1, hR=(-.34, -.52, -.10), eR=(-.6, -.4, .6), ax=A((-.2, -.95, -.2)), hL=(-.30, .54, .0), eL=(-.6, .4, .6), sh=B((.1, .97, -.2)), fL=(.02, .34, 0, 24, 0), fR=(.14, -.24, .05, -26, -60)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (10, a), (22, {**g, 'hdR': f['hdR']}), (28, g), (57, g), lead=.3); p = step(p, 'R', 0, 6, .08, 4); k = bump(n, 22, 25, 25, 30); return turn(shift(p, hip=col(0, 0, .04 * k)), body=pitch(-6 * k), head=pitch(14 * k)), {}
@clip('death3', land=32 / FPS)
def _():   # reels in a half circle, one leg buckles, tips over onto his side
    n = 66; a = G1(hip=(-.04, -.06, -.16), hy=-26, cy=-54, cp=2, cr=22, head=(-60, -10, 30), jaw=34, hR=(.0, -.52, -.24), ax=A((-.2, -.8, -.5)), hL=(.34, .20, -.36), fL=(.16, .20, 0, -20, 0), fR=(-.20, -.32, 0, -40, 0)); b = G1(hip=(.0, .08, -.20), hy=14, cy=24, cp=14, cr=-24, head=(30, 6, -22), jaw=20, hR=(.36, -.10, -.42), hL=(.10, .40, -.46), sh=B((.0, .6, -.8)), fL=(.16, .30, 0, 10, 0), fR=(-.14, -.20, 0, -20, 20)); c = pose(hip=(.02, .14, -.46), hy=10, hp=10, hr=-14, cy=20, cp=26, cr=-34, head=(20, 20, -40), jaw=26, hR=(.40, -.10, -.36), ax=A((.7, .1, -.6)), hL=(.14, .40, -.46), sh=B((.2, .8, -.5)), fL=(-.24, .20, .02, 10, 80), fR=(.14, -.22, 0, -14, 0))
    f = pose(hip=(-.02, .34, -.76), hy=10, hp=16, hr=-74, cy=6, cp=10, cr=-80, head=(20, 10, -96), nk=(10, 14, -92), jaw=30, cf=1, hR=(.44, .10, -.30), eR=(-.4, -.8, 0), ax=A((.95, .1, -.2)), hL=(.56, .02, .16), eL=(-.2, .1, -1), sh=B((.95, -.2, .15), (0, 1, .2)), fL=(.40, .50, .04, 10, 70), fR=(.16, .20, .14, -10, 70)); g = settle(f, 'death3', .3, 260)
    p = seq(n, (0, G1()), (8, a), (16, b), (24, c), (27, c), (33, {**g, 'hdR': f['hdR']}), (39, g), (65, g), lead=.5); return step(step(p, 'R', 1, 7, .07), 'L', 9, 15, .07), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # hammers the shovels together over his head, reeling
    n = 97; P0 = dict(fL=(.12, .28, 0, 10, 0), fR=(-.08, -.30, 0, -16, 0)); o = pose(hip=(-.02, 0, -.08), cp=-26, head=(0, -10, 0), nk=(0, -12, 0), jaw=36, hR=(.16, -.34, .42), eR=(-.3, -1, -.2), ax=A((.10, -.30, .94), (1, 0, 0)), hL=(.16, .34, .42), eL=(-.3, 1, -.2), sh=B((.10, .30, .94), (1, 0, 0)), **P0); c = but(lambda **k: {**o, **k}, hip=V(-.02, 0, -.11), hR=V(.20, -.12, .46), hL=V(.20, .12, .46), ax=axe((.10, .36, .92), (1, 0, 0)), sh=shield((.10, -.36, .92), (1, 0, 0)))(); k = [(0, o)]
    for i in range(6): k += [(i * 16 + 7, o), (i * 16 + 10, c), (i * 16 + 12, c), (i * 16 + 16, o)]
    p = seq(n, *k, lead=.2); u = np.arange(n) / (n - 1) * 2 * np.pi
    return turn(shift(p, hip=col(0, .05 * np.sin(u), 0)), hipR=roll(-4 * np.sin(u)), body=roll(-9 * np.sin(u - .4)) * yaw(10 * np.sin(2 * u)), head=roll(12 * np.sin(u - .9)) * yaw(-8 * np.sin(2 * u))), {}
@clip('victory2', True)
def _():   # crouches over the fallen, digs in with both shovels and eats
    n = 121; P0 = dict(fL=(.20, .32, 0, 20, 0), fR=(-.20, -.32, 0, -26, 52)); c = pose(hip=(.02, 0, -.46), hp=10, cp=28, head=(0, 14, 0), nk=(0, 16, 0), jaw=18, hR=(.46, -.18, -.30), eR=(-.4, -1, .1), ax=A((.66, .20, -.72)), hL=(.46, .18, -.30), eL=(-.4, 1, .1), sh=B((.66, -.20, -.72)), **P0); u = np.arange(n) / (n - 1) * 2 * np.pi; g = np.sin(6 * u); k = np.maximum(0, np.sin(u * 2)) ** 2; up = bump(n, 84, 94, 104, 116); p = hold(c, n)
    return turn(shift(p, hip=col(0, .02 * np.sin(u), .04 * up), hR=col(.07 * g, 0, .06 * np.maximum(0, np.cos(6 * u))), hL=col(-.07 * g, 0, .06 * np.maximum(0, -np.cos(6 * u))), mis=col(16 * np.abs(np.sin(9 * u)) * (1 - up) + 16 * up, 0, 0)), body=pitch(6 * k - 16 * up) * yaw(5 * g), head=pitch(14 * k * (1 - up) - 30 * up) * yaw(8 * np.sin(3 * u) * (1 - up)) * roll(12 * np.sin(4 * u) * (1 - up))), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 91; k = bump(n, 30, 36, 58, 66); p = sick(but(R1, cp=-8, head=(4, -26, -8), nk=(3, -20, -4), jaw=34)(), n, 41, .8); return turn(shift(p, hip=col(-.03 * k, 0, -.03 * k)), head=roll(16 * k) * yaw(8 * k)), {}
@clip('panic', True)
def _():   # nearly on all fours, coffin bouncing, looks back once
    m = 20; q, v = lope(m, 4.4, (.18, -.40, -.34), A((.4, -.7, -.5)), (.18, .40, -.34), B((.4, .7, -.5)), 22, 36, .28); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 14, 19, 36, 42); return turn(p, body=yaw(-26 * k), head=yaw(-62 * k) * roll(-10 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(-.02, 0, -.40), hp=14, cy=0, cp=26, cr=0, head=(0, 26, 0), nk=(0, 28, 0), jaw=10, hR=(.42, -.18, -.16), ax=A((.05, .35, .93), (1, 0, 0)), hL=(.42, .18, -.16), sh=B((.05, -.35, .93), (1, 0, 0)), fL=(.26, .28, 0, 10, 0), fR=(-.26, -.30, 0, -20, 44)), n); return turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3)), hR=col(0, 0, t(.012, 4)), hL=col(0, 0, t(.012, 5)), mis=col(6 + np.abs(t(6, 6)), 0, 0)), body=pitch(t(1.4, 7)), head=roll(t(3, 8))), {}
LO = pose(hip=(0, 0, -.08), cp=-10, hR=(.08, -.48, -.10), eR=(-.5, -1, -.2), ax=A((.3, -.8, -.3)), hL=(.14, .48, -.10), eL=(-.5, 1, -.2), sh=B((.3, .8, -.3)), jaw=30, fL=(.06, .24, .26, 6, 36), fR=(-.14, -.28, .28, -14, 38))
@clip('swept', True)
def _(): return loose(LO, 61, 3), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 5), {}
if __name__ == '__main__': write(sys.argv[1:])
