"""All movements of the Necromancer.  FIG=nekro python nekro.py [name ...] -> out/nekro.json + .bin
He carries two coffins on a crooked back and creeps: head ahead of the feet, staff set down first and the body pulled after it. The left claw is never still. When he casts, the old bones suddenly jerk far too fast."""
import sys
from base import *
S = lambda d, e=(1, 0, 0): (d, e); UP = S((.02, 0, 1)); C = lambda d, u=(0, 0, 1): (d, u); STAFF = 1.40
FT = dict(fL=(.20, .19, 0, 10, 0), fR=(-.10, -.22, 0, -22, 0))
R1 = but(pose, hip=(.0, -.01, -.05), hy=-4, hp=2, hr=-2, cy=-6, cp=2, cr=-3, head=(6, 2, 6), nk=(2, 4, 2), jaw=10, hR=(.30, -.16, -.07), eR=(-.5, -1, -.5), ax=UP, hL=(.26, .16, -.20), eL=(-.6, 1, -.4), sh=C((.96, .1, -.2)), fL=(.14, .17, 0, 10, 0), fR=(-.04, -.20, 0, -20, 0))
R2 = but(R1, hip=(.03, -.03, -.08), cp=9, cy=-12, head=(12, -4, -8), hL=(.18, .20, -.26), sh=C((.9, .3, -.3)))
R3 = but(R1, hip=(-.01, .01, -.05), cy=4, head=(-10, 4, 12), hL=(.28, .10, -.10), sh=C((.9, -.2, .3)))
G1 = but(pose, hip=(.02, -.01, -.13), hy=-10, hp=4, hr=0, cy=-18, cp=10, cr=-2, head=(6, -4, 6), nk=(8, 0, 2), jaw=20, hR=(.26, -.22, .02), eR=(-.5, -1, -.4), ax=S((.16, -.10, 1)), hL=(.42, .12, -.10), eL=(-.4, 1, -.5), sh=C((.95, -.1, .2)), **FT)
G2 = but(G1, hip=(.04, .02, -.16), cy=-26, cp=15, head=(12, -8, -8), hL=(.44, .04, -.02), sh=C((.9, -.2, .4)))
G3 = but(G1, hip=(-.02, -.03, -.11), cy=-6, cp=6, head=(-2, 0, 12), hL=(.30, .22, -.16), sh=C((.9, .2, -.2)))
def creepy(p0, n, seed, s=1.):
    """shallow quick breath, the head searches in small bird jerks, the claw's fingers play on the air"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 31 + i, f); K = lambda a, i, e=13: ticks(n, a * s, seed * 17 + i, e); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 28))); p = hold(p0, n)
    p = shift(p, hip=col(L(.012, 1), L(.014, 2), .004 * b), hR=col(0, 0, .004 * b), hL=col(L(.030, 4), L(.022, 5), L(.030, 6, (1, 2, 3)) + .008 * b), mis=col(3 + 3 * b + np.abs(K(5, 7)), 0, 0))
    p = turn(p, hipR=roll(L(.8, 8)), body=yaw(L(2, 9)) * pitch(L(1.2, 10) - 1.2 * b) * roll(L(1.2, 11)), head=yaw(K(9, 12)) * pitch(L(2, 13)) * roll(K(7, 14, 17))); p['sh'] = (Ro.from_quat(p['sh']) * pitch(L(12, 15, (2, 3, 5))) * roll(L(14, 16, (1, 2, 3)))).as_quat(); return p
def plant(p, tip, on, loop=False, speed=0., its=4):
    """moves the hand so that the staff's foot really stands at tip (world) where on is 1"""
    foot = H('handR') - V(0, 0, STAFF)
    for _ in range(its):
        M = solve(p, loop, speed)[:, I('handR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=(tip - now) * on[:, None])
    return p
def stay(p, at, on=None, loop=False, fl=.012): n = len(p['hip']); return plant(p, np.tile(V(at[0], at[1], fl), (n, 1)), np.ones(n) if on is None else on, loop)
AT = (.33, -.40); AG = (.16, -.36)
@clip('idle', True)
def _(): return stay(creepy(R1(), 97, 1), AT, loop=True), {}
@clip('idle2', True)
def _():   # listens to the skull in his staff: brings his ear to it, nods, giggles
    n = 131; a = R2(); b = R2(hip=(.03, -.06, -.07), cy=-26, cp=6, cr=8, head=(-34, -14, 26), nk=(-20, -8, 12), jaw=6, hL=(.22, .06, -.12), sh=C((.7, -.6, .3))); p = seq(n, (0, a), (12, a), (30, b), (88, b), (108, a), (130, a), lead=.8); d = creepy(a, n, 2, .6); p = shift(p, hip=d['hip'] - a['hip']); t = np.arange(n); nod = bump(n, 48, 52, 64, 68) * np.sin((t - 48) * .75); g = bump(n, 72, 76, 88, 94) * np.sin(t * 1.9); return stay(turn(shift(p, hip=col(0, 0, .010 * g), mis=col(9 * np.abs(g), 0, 0)), body=pitch(2.5 * g), head=pitch(8 * nod + 4 * g)), AT, loop=True), {}
@clip('idle3', True)
def _():   # counts something on his claw, holds it before his glowing eyes and turns it
    n = 121; a = R3(); b = R3(cp=8, head=(8, 10, -8), nk=(4, 8, 0), jaw=16, hL=(.36, -.10, .06), eL=(-.2, 1, -.8), sh=C((.35, -.35, .87), (-.9, .1, .4))); p = seq(n, (0, a), (10, a), (28, b), (84, b), (104, a), (120, a), lead=.4); d = creepy(a, n, 3, .7); p = shift(p, hip=d['hip'] - a['hip']); t = np.arange(n); k = bump(n, 28, 34, 78, 84); p['sh'] = (Ro.from_quat(p['sh']) * yaw(34 * k * np.sin((t - 28) * .115))).as_quat(); tick = np.zeros(n)
    for i in (36, 46, 56, 66): tick += recoil(n, 1., 4., .3)[(t - i) % n] * (t >= i)
    return stay(turn(shift(p, hL=col(0, 0, .03 * tick * k)), head=roll(9 * k * np.sin(t * .08)) * pitch(6 * tick * k)), AT, loop=True), {}
@clip('ready', True)
def _(): return stay(creepy(G1(), 71, 4, 1.1), AG, loop=True), {}
@clip('ready2', True)
def _():   # sways low like a snake, the claw weaves
    n = 91; u = np.arange(n) / (n - 1) * 4 * np.pi; p = creepy(G2(), n, 5, .7); return stay(turn(shift(p, hip=col(0, .035 * np.sin(u), -.012 * np.cos(2 * u)), hL=col(.03 * np.cos(u), .09 * np.sin(u - .6), .06 * np.sin(2 * u - .6))), body=roll(-5 * np.sin(u - .4)), head=roll(9 * np.sin(u - 1.)) * yaw(5 * np.sin(u - .8))), AG, loop=True), {}
@clip('ready3', True)
def _():   # knocks the staff twice on the ground: the dead should wake up
    n = 97; a = G3(); p = creepy(a, n, 6, .7); t = np.arange(n); z = np.zeros(n)
    for i in (30, 48): z += .16 * bump(n, i - 12, i - 4, i - 2, i + 1)
    p = shift(p, hip=col(0, 0, .15 * z)); p = plant(p, np.stack([np.full(n, AG[0]), np.full(n, AG[1]), .012 + z], 1), np.ones(n), True); return thud(thud(p, 31, .012), 49, .014), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl): q = np.cos(u - a); return turn(shift(p, hip=col(.012 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hL=col(-.09 * np.cos(u - .5), .03 * np.sin(u), .05 * np.sin(2 * u - .5)), mis=col(5 * np.cos(2 * u + 1), 0, 0)), hipR=yaw(-tw * np.cos(u)) * roll(-.6 * rl * q), body=yaw(.8 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(2.5 * np.cos(2 * u + .7)), head=yaw(-.6 * tw * np.cos(u - .5)) * roll(1.5 * rl * np.cos(u - a - 1.)) * pitch(3.5 * np.cos(2 * u + 1.6)))
def poled(p, n, v, x1, y, duty=.60, lift=.12, at=.10):
    """the staff walks along: set down far ahead, stands on the ground while he pulls himself past it, picked up and thrown forward again"""
    T = (n - 1) / FPS; s = (np.arange(n) / (n - 1) - at) % 1.; st = s < duty; k = np.clip((s - duty) / (1 - duty), 0, 1); a = v * duty * T; x = np.where(st, x1 - a * s / duty, x1 - a + a * ease(k)); z = .012 + np.where(st, 0, lift * np.sin(np.pi * k) ** 1.3); mid = x1 - a / 2; h = np.stack([mid + .10 + .45 * (x - mid), np.full(n, y + .02), np.zeros(n)], 1); dx = (h[:, 0] - x) / STAFF; p = dict(p); p['ax'] = np.stack([axe((d_, .03, np.sqrt(1 - d_ * d_)), (1, 0, 0)) for d_ in dx]); return plant(p, np.stack([x, np.full(n, y), z], 1), np.ones(n), True, .5 * v)
@clip('walk', True)
def _():   # creeps: staff, short step, short step, neck stretched out in front
    n = 39; v = 1.0; p, v, u = go(R1(hip=(.03, 0, -.12), hy=0, hr=0, cy=-4, cp=12, cr=0, head=(0, -10, 0), nk=(0, 2, 0), jaw=16), n, v, .66, .07, .02, .12, (12, -14), strike=-8, off=30); return poled(tread(p, u, 2 * np.pi * .33, .040, .012, 6, 5), n, v, .62, -.40), dict(speed=v)
@clip('walk2', True)
def _(): n = 37; p, v, u = go(G1(hip=(.03, 0, -.16), hy=0, hr=0, cy=-14, cr=0, cp=16, head=(0, -14, 0)), n, .95, .66, .06, .02, .14, (14, -16), strike=-6, off=28); return poled(tread(p, u, 2 * np.pi * .33, .034, .010, 5, 4), n, v, .52, -.42), dict(speed=v)
def scurry(b, n, v, **k): p, v, u = go(b, n, v, .42, .11, .02, .11, (6, -8), strike=-6, off=46, **k); return tread(p, u, 2 * np.pi * .21, .022, .018, 7, 4), v, u
@clip('run', True)
def _():   # hurries like a spider: many small quick steps under a trunk that hardly moves, the staff thrust ahead
    p, v, u = scurry(G1(hip=(.05, 0, -.13), hy=0, hr=0, hp=8, cy=-4, cp=20, cr=0, head=(0, -16, 0), nk=(0, -4, 0), jaw=24, hR=(.34, -.14, -.04), ax=S((.52, .04, .85)), hL=(.30, .20, -.14), sh=C((.9, .1, -.3))), 17, 3.6); return shift(p, hR=col(.05 * np.cos(u), 0, .015 * np.cos(2 * u))), dict(speed=v)
@clip('run2', True)
def _(): p, v, u = scurry(G1(hip=(.05, 0, -.14), hy=0, hr=0, hp=8, cy=-10, cp=24, cr=0, head=(0, -18, 0), nk=(0, -4, 0), jaw=30, hR=(.10, -.30, -.22), eR=(-1, -.8, .0), ax=S((-.62, -.12, .78)), hL=(.42, .14, .02), sh=C((.9, 0, .4))), 17, 3.6); return shift(p, hR=col(.07 * np.cos(u), 0, .015 * np.cos(2 * u))), dict(speed=v)
# ------------------------------------------------ magic: slow gathering, sudden release, the body is thrown back by it
LF = dict(fL=(.40, .20, 0, 6, 0), fR=(-.18, -.23, 0, -28, 26)); ST = dict(fL=(.18, .20, 0, 10, 0), fR=(-.12, -.23, 0, -24, 0))
def shake(p, a, b, s=1., seed=3): n = len(p['hip']); k = bump(n, a, a + 4, b - 2, b + 1) * s; return turn(shift(p, hL=col(tremble(n, .012, seed) * k, tremble(n, .012, seed + 1) * k, tremble(n, .012, seed + 2) * k), mis=col(np.abs(tremble(n, 6, seed + 3)) * k, 0, 0)), body=pitch(tremble(n, 1.2, seed + 4) * k), head=yaw(tremble(n, 3, seed + 5) * k))
def fire(p, i, a=1.): n = len(p['hip']); t = np.arange(n); r = np.where(t >= i, recoil(n, 1., 2.6, .32)[np.clip(t - i, 0, n - 1)], 0) * a * (1 - ramp(n, n - 8, n - 1)); return turn(shift(p, hip=col(-.030 * r, 0, -.01 * np.abs(r)), hL=col(-.07 * r, 0, .05 * r), hR=col(-.03 * r, 0, 0)), body=pitch(-7 * r), head=pitch(-6 * r))
@clip('attack')
def _():   # the claw: draws a soul to his chest and throws it
    n = 50; s = G1(); w = pose(hip=(-.05, .02, -.12), hy=12, hp=0, cy=34, cp=-2, cr=-6, head=(-10, 4, 8), nk=(-8, 6, 2), jaw=8, hR=(.24, -.22, .02), eR=(-.5, -1, -.4), ax=S((.10, -.05, 1)), hL=(.02, .26, .10), eL=(-.8, .8, -.3), sh=C((.5, -.4, .75), (-.8, 0, .6)), **ST); h = pose(hip=(.12, -.01, -.17), hy=-14, hp=8, cy=-34, cp=18, cr=4, head=(4, -10, -4), nk=(10, -6, 0), jaw=36, hR=(.10, -.30, -.02), eR=(-.8, -1, -.2), ax=S((.02, -.05, 1)), hL=(.62, .02, .10), eL=(-.2, 1, -.4), sh=C((.96, 0, .25), (-.25, 0, .96)), **LF)
    p = seq(n, (0, s), (13, w), (19, w), (23, h), (29, h), (49, s), lead=.4); return fire(shake(step(step(p, 'L', 17, 23, .07), 'L', 37, 47, .04), 8, 21), 23), dict(hit=23 / (n - 1))
@clip('attack2')
def _():   # thrusts the staff with the burning coffin at the enemy
    n = 52; s = G1(); w = pose(hip=(-.06, -.03, -.11), hy=-16, hp=0, cy=-40, cp=-4, cr=6, head=(12, 2, -6), nk=(14, 4, 0), jaw=10, hR=(-.06, -.24, .10), eR=(-.9, -.6, -.4), ax=S((-.16, -.10, 1)), hL=(.44, .06, -.06), eL=(-.3, 1, -.5), sh=C((.9, -.3, .2)), **ST); h = pose(hip=(.14, .01, -.18), hy=12, hp=8, cy=26, cp=16, cr=-4, head=(-6, -10, 4), nk=(-10, -6, 0), jaw=36, hR=(.54, -.02, .06), eR=(-.2, -1, -.5), ax=S((.70, .04, .72)), hL=(.04, .34, -.12), eL=(-.8, 1, -.2), sh=C((.3, .9, .1)), **LF)
    p = seq(n, (0, s), (12, w), (18, w), (22, h), (29, h), (51, s), lead=.6); return fire(shake(step(step(p, 'L', 16, 22, .07), 'L', 39, 49, .04), 8, 20, .7, 9), 22), dict(hit=22 / (n - 1))
@clip('attack3')
def _():   # circles the staff head once, the candles draw a ring, then he lets it snap down
    n = 58; s = G1(); a = pose(hip=(-.02, 0, -.10), hy=0, hp=0, cy=4, cp=-6, head=(0, -4, 0), jaw=14, hR=(.30, -.10, .20), eR=(-.3, -1, -.3), ax=S((-.10, -.30, .95)), hL=(.20, .34, .06), eL=(-.5, 1, -.3), sh=C((.5, .8, .3)), **ST); h = pose(hip=(.10, 0, -.19), hy=6, hp=8, cy=12, cp=20, head=(-2, -12, 2), nk=(-4, -8, 0), jaw=36, hR=(.50, -.06, .00), eR=(-.3, -1, -.4), ax=S((.62, .02, .78)), hL=(.46, .16, .08), eL=(-.3, 1, -.4), sh=C((.9, -.1, .3)), **LF); p = seq(n, (0, s), (9, a), (24, a), (29, h), (35, h), (57, s), lead=.4); k = bump(n, 6, 12, 22, 27); w = (np.arange(n) - 8) / 9 * 2 * np.pi; p['ax'] = (Ro.from_euler('YX', np.stack([26 * k * np.cos(w), 26 * k * np.sin(w)], 1), degrees=True) * Ro.from_quat(p['ax'])).as_quat()
    p = turn(shift(p, hR=col(.08 * k * np.cos(w - .4), .08 * k * np.sin(w - .4), 0), hL=col(-.07 * k * np.cos(w), .07 * k * np.sin(w), 0)), body=pitch(5 * k * np.cos(w - .5)) * roll(-5 * k * np.sin(w - .5)), head=roll(8 * k * np.sin(w - 1.))); return fire(step(step(p, 'L', 23, 29, .07), 'L', 44, 54, .04), 29), dict(hit=29 / (n - 1))
@clip('attack4')
def _():   # rips both arms up: pillars of the dead
    n = 54; s = G1(); w = pose(hip=(.02, 0, -.24), hy=0, hp=10, cy=0, cp=26, head=(0, 6, 0), nk=(0, 6, 0), jaw=6, hR=(.26, -.14, .10), eR=(-.4, -1, -.2), ax=S((.24, .02, .97)), hL=(.30, .08, -.44), eL=(-.6, 1, .1), sh=C((.6, -.1, -.8), (.8, 0, .6)), **ST); h = pose(hip=(-.01, 0, .0), hy=-4, hp=-6, cy=-6, cp=-18, head=(0, -22, 0), nk=(0, -14, 0), jaw=40, hR=(.26, -.22, .34), eR=(-.2, -1, -.4), ax=S((.02, -.12, 1)), hL=(.22, .24, .52), eL=(-.2, 1, -.5), sh=C((.2, .2, .96), (-.96, 0, .2)), **ST)
    p = seq(n, (0, s), (13, w), (20, w), (25, h), (34, h), (53, s), lead=.5); return shake(shake(p, 9, 22), 25, 36, 1.2, 12), dict(hit=25 / (n - 1))
@clip('attack5')
def _():   # flat sweep of the claw from the right shoulder outwards, as if tearing a curtain
    n = 48; s = G1(); w = pose(hip=(-.02, -.02, -.14), hy=-18, hp=4, cy=-46, cp=8, cr=6, head=(18, -4, -8), nk=(18, 0, -2), jaw=10, hR=(.18, -.26, .02), eR=(-.6, -1, -.3), ax=S((.04, -.10, 1)), hL=(.30, -.30, .10), eL=(.2, 1, -.4), sh=C((.3, -.9, .3)), **ST); h = pose(hip=(.05, .04, -.15), hy=14, hp=4, cy=38, cp=6, cr=-8, head=(-14, -6, 8), nk=(-14, -4, 2), jaw=36, hR=(.30, -.18, .02), eR=(-.4, -1, -.4), ax=S((.12, -.05, 1)), hL=(.30, .52, .10), eL=(-.6, .7, -.6), sh=C((.5, .85, .1)), **ST); m = pose(hip=(.03, .01, -.16), hp=6, cy=-6, cp=12, head=(2, -8, 0), jaw=34, hR=(.24, -.22, .02), eR=(-.5, -1, -.4), ax=S((.08, -.08, 1)), hL=(.60, .06, .08), eL=(-.2, 1, -.5), sh=C((1, .1, .1)), **ST)
    p = seq(n, (0, s), (11, w), (16, w), (20, m), (23, h), (30, h), (47, s), lead=.5); return shake(p, 7, 18), dict(hit=20 / (n - 1))
@clip('attack6')
def _():   # summons: strikes the staff on the ground, drags something heavy out of the earth with the claw
    n = 62; s = G1(); u = pose(hip=(-.02, 0, -.02), hp=-2, cy=-8, cp=-8, head=(2, -4, 0), jaw=20, hR=(.26, -.20, .26), eR=(-.3, -1, -.4), ax=S((.04, -.05, 1)), hL=(.40, .10, .16), eL=(-.3, 1, -.5), sh=C((.8, -.1, .5)), **ST); g = pose(hip=(.06, .02, -.32), hy=-6, hp=14, cy=-12, cp=34, cr=-4, head=(4, -18, 0), nk=(4, -8, 0), jaw=12, hR=(.26, -.18, .22), eR=(-.4, -1, -.1), ax=S((.16, -.06, .98)), hL=(.42, .04, -.46), eL=(-.5, 1, .1), sh=C((.5, 0, -.86), (.86, 0, .5)), **LF); d = pose(hip=(-.05, .01, -.08), hy=8, hp=-2, cy=16, cp=-8, cr=-6, head=(-6, -8, 4), nk=(-6, -6, 0), jaw=40, hR=(.22, -.22, .06), eR=(-.5, -1, -.4), ax=S((.06, -.05, 1)), hL=(.34, .18, .34), eL=(-.3, 1, -.5), sh=C((.35, 0, .93), (-.93, 0, .35)), **LF)
    p = seq(n, (0, s), (9, u), (14, g), (22, g), (34, d), (42, d), (61, s), lead=.4); p = shake(step(step(p, 'L', 8, 14, .08), 'L', 48, 58, .04), 15, 38, 1.4); return thud(p, 14, .02), dict(hit=33 / (n - 1))
# ------------------------------------------------ being hit: brittle, thrown about
@clip('hit1')
def _(): return jolt(G1(), 13, (-.05, .01, -.02), -16, -12, 6, -24, f=3, z=.26, jaw=26), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.02, -.05, -.03), 14, 8, -12, 20, f=3, z=.26, jaw=26), {}
@clip('hithard')
def _():   # doubles up, only the staff keeps him on his feet
    n = 30; F = dict(fL=(.04, .22, 0, 10, 0), fR=(-.28, -.24, 0, -24, 0)); b = pose(hip=(-.16, .02, -.18), hy=14, hp=10, cy=26, cp=34, cr=-14, head=(20, 10, -26), nk=(16, 14, -12), jaw=34, hR=(.34, -.06, .18), eR=(-.4, -1, 0), ax=S((-.10, .06, 1)), hL=(.10, .10, -.30), eL=(-.8, 1, 0), sh=C((-.2, -.9, 0)), **F); p = seq(n, (0, G1()), (5, b), (12, b), (21, G1(hip=(-.08, 0, -.20), cp=18, head=(0, 8, 14), **F)), (29, G1()), lead=.5); return step(step(p, 'R', 0, 6, .06, 6), 'L', 20, 28, .05), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.05, 0, -.20), cy=14, cp=14, head=(0, 16, 0), nk=(0, 8, 0), hR=(.36, .10, .08), eR=(-.3, -1, -.2), ax=S((.10, .34, .93)), hL=(.36, .06, -.10)), 15, 9, -.05, -5, -6), {}
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.05, .02, -.24), hy=16, cy=52, cp=24, cr=-8, head=(-20, 18, 4), nk=(-8, 14, 0), hL=(.14, .06, .02), eL=(-.2, 1, 0), sh=C((-.1, -.6, .8))), 15, 9, -.04, 6, -4), {}      # turns the coffin on his back to the blow
# ------------------------------------------------ dying
@clip('death', land=28 / FPS)
def _():   # hangs on his staff, slides down along it, falls on his face
    n = 68; a = pose(hip=(.04, -.03, -.26), hp=10, cy=-12, cp=24, cr=8, head=(4, 10, -20), nk=(0, 10, -8), jaw=34, hR=(.36, -.06, .22), eR=(-.4, -1, .1), ax=S((.06, -.02, 1)), hL=(.36, -.10, .16), eL=(-.2, 1, -.3), sh=C((.4, -.8, .3)), fL=(.10, .19, 0, 10, 10), fR=(-.18, -.22, 0, -20, 30)); b = pose(hip=(.04, -.02, -.52), hp=14, cy=-10, cp=30, cr=10, head=(6, 24, -14), nk=(0, 20, -6), jaw=26, hR=(.36, -.04, .40), eR=(-.3, -1, .1), ax=S((.16, .0, .98)), hL=(.34, -.10, .28), eL=(-.2, 1, -.2), sh=C((.3, -.7, .6)), fL=(-.36, .16, .02, 6, 80), fR=(-.40, -.18, .02, -10, 80))
    f = pose(hip=(.34, .0, -.82), hp=80, cp=76, cr=-6, head=(-30, 70, -20), nk=(-14, 74, -8), jaw=20, cf=1, hR=(.02, -.34, .36), eR=(-.3, -1, 0), ax=S((.96, -.24, .08), (0, 0, 1)), hL=(.0, .26, .42), eL=(-.3, 1, 0), sh=C((.0, .2, .98), (-1, 0, 0)), fL=(-.52, .16, .04, 12, 100), fR=(-.58, -.18, .04, -16, 100)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (7, a), (13, a), (20, b), (22, b), (29, {**g, 'hdR': f['hdR']}), (35, g), (67, g), lead=.5); return shift(p, hip=col(0, 0, .02 * bump(n, 29, 31, 31, 36))), {}
@clip('death2', land=24 / FPS)
def _():   # torn backwards by the weight of the coffins, arms fly up, staff falls beside him
    n = 62; F = dict(fL=(.04, .20, 0, 10, 0), fR=(-.28, -.24, 0, -24, 0)); a = pose(hip=(-.16, 0, -.08), hy=-6, hp=-12, cy=-10, cp=-24, cr=4, head=(-6, -26, 6), nk=(-6, -22, 2), jaw=40, hR=(.18, -.36, .30), eR=(-.3, -1, -.2), ax=S((-.40, -.34, .85)), hL=(.28, .30, .40), eL=(-.2, 1, -.4), sh=C((.4, .4, .8), (-.8, 0, .4)), **F); f = pose(hip=(-.70, 0, -.86), hy=-4, hp=-72, cy=-6, cp=-44, cr=5, head=(16, -62, 24), nk=(4, -56, 12), jaw=34, cf=1, hR=(.02, -.46, .16), eR=(-.4, -.8, .3), ax=S((-.55, -.83, .05), (0, 0, 1)), hL=(.10, .40, .22), eL=(-.3, 1, .2), sh=C((.3, .5, .8)), fL=(.06, .24, .04, 24, -50), fR=(-.16, -.28, .02, -34, -8)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (7, a), (11, a), (24, {**g, 'hdR': f['hdR']}), (30, g), (61, g), lead=.3); p = step(p, 'R', 1, 7, .07, 4); k = bump(n, 24, 27, 27, 32); return turn(shift(p, hip=col(0, 0, .035 * k)), body=pitch(5 * k), head=pitch(12 * k)), {}
@clip('death3', land=30 / FPS)
def _():   # his own magic leaves him: spine stiffens in jerks, then he collapses into a heap on his left side
    n = 72; a = pose(hip=(-.02, 0, -.02), hp=-6, cy=8, cp=-20, cr=-6, head=(10, -30, 16), nk=(4, -20, 6), jaw=40, hR=(.24, -.22, .16), eR=(-.4, -1, -.3), ax=S((-.04, -.10, 1)), hL=(.16, .36, .10), eL=(-.6, .8, -.5), sh=C((.3, .4, .85), (-.8, 0, .4)), **ST); f = pose(hip=(.02, .30, -.76), hy=14, hp=16, hr=-72, cy=10, cp=20, cr=-76, head=(24, 24, -90), nk=(12, 24, -84), jaw=26, cf=1, hR=(.44, .06, -.16), eR=(-.2, -.6, .6), ax=S((.85, -.20, .40), (-.3, 0, .9)), hL=(.42, .06, .06), eL=(-.2, .2, -1), sh=C((.8, -.4, .1)), fL=(.26, .30, .04, 12, 50), fR=(.30, .02, .12, -8, 56)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (6, a), (18, a), (30, {**g, 'hdR': f['hdR']}), (36, g), (71, g), lead=.4); return shake(p, 6, 19, 2.4, 21), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # raises staff and claw, laughs in fits
    n = 121; r = R1(); u = pose(hip=(-.01, 0, -.01), hp=-4, cp=-16, cy=-6, head=(4, -22, 4), nk=(0, -14, 2), jaw=30, hR=(.28, -.18, .40), eR=(-.1, -1, -.4), ax=S((.04, -.08, 1)), hL=(.26, .24, .44), eL=(-.2, 1, -.5), sh=C((.3, .2, .93), (-.93, 0, .3)), fL=(.14, .17, 0, 10, 0), fR=(-.04, -.20, 0, -20, 0)); p = seq(n, (0, r), (8, r), (22, u), (92, u), (110, r), (120, r), lead=.6); t = np.arange(n); k = bump(n, 28, 34, 86, 92) * (.35 + .65 * np.maximum(0, np.sin((t - 28) * 2 * np.pi / 30))); g = k * np.sin(t * 1.75); return turn(shift(p, hip=col(0, 0, .014 * g), hL=col(0, 0, .03 * g), hR=col(0, 0, .02 * g), mis=col(12 * np.abs(g), 0, 0)), body=pitch(4 * g) * roll(4 * np.sin(t * .1) * bump(n, 24, 36, 84, 94)), head=pitch(6 * g) * yaw(10 * np.sin(t * .11) * bump(n, 24, 36, 84, 94))), {}
@clip('victory2', True)
def _():   # bows to the dead, one claw on his heart, and gathers their souls into the staff
    n = 121; r = R1(); u = R1(hip=(-.03, 0, -.12), hp=8, cp=26, cy=-10, head=(0, 16, -10), nk=(0, 14, -4), jaw=4, hL=(.16, -.10, -.06), eL=(-.3, 1, -.3), sh=C((-.1, -.95, .2)), hR=(.30, -.12, .10)); w = R1(cp=4, cy=8, head=(-8, -10, 8), jaw=26, hL=(.44, .24, -.10), eL=(-.4, 1, -.5), sh=C((.8, .5, .2))); e = R1(cp=2, cy=-20, head=(-16, -14, 10), nk=(-10, -8, 0), jaw=30, hL=(.36, -.20, .14), eL=(0, 1, -.5), sh=C((.4, -.8, .4))); p = seq(n, (0, r), (16, u), (40, u), (56, w), (62, w), (80, e), (94, e), (112, r), (120, r), lead=.5); return stay(shake(p, 74, 96, 1.), AT, loop=True), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = creepy(over(R1(), chR=E(-4, -14, 2), hdR=E(2, -26, 6), nkR=E(0, -20, 2)), n, 41, .7); return stay(turn(shift(p, hip=col(-.04 * k, 0, -.03 * k), hL=col(.06 * k, .04 * k, .22 * k), mis=col(20 * k, 0, 0)), body=pitch(-7 * k)), (.26, -.40), loop=True), {}
@clip('panic', True)
def _():   # robe gathered, staff under his arm, coffins rattling
    m = 15; q, v, u = scurry(G1(hip=(.07, 0, -.12), hy=0, hr=0, hp=10, cy=0, cp=26, cr=0, head=(0, -10, 0), nk=(0, 0, 0), jaw=38, hR=(.06, -.26, -.18), eR=(-1, -.8, .0), ax=S((.62, -.10, .78)), hL=(.26, .24, .06), eL=(-.6, 1, -.3), sh=C((.5, .5, .7))), m, 4.6); q = shift(q, hL=col(0, 0, .06 * np.sin(2 * u))); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 18, 34, 42); return turn(p, body=yaw(24 * k), head=yaw(44 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(.02, 0, -.30), hy=0, hp=14, cy=0, cp=26, cr=0, head=(0, 14, 0), nk=(0, 16, 0), hR=(.34, -.02, .26), eR=(-.3, -1, 0), ax=S((-.06, .10, 1)), hL=(.36, -.08, .12), eL=(-.2, 1, 0), sh=C((.5, -.7, .5)), fL=(.28, .22, 0, 10, 0), fR=(-.28, -.25, 0, -28, 20)), n); return stay(turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.003, 3)), mis=col(10 + np.abs(t(7, 6)), 0, 0)), body=pitch(t(1.4, 7)), head=roll(t(4, 8))), (.40, -.26), loop=True), {}
LO = pose(hip=(0, 0, -.08), cp=4, hR=(.14, -.38, .04), eR=(-.5, -1, -.2), ax=S((.4, -.5, .75)), hL=(.16, .36, .06), eL=(-.5, 1, -.2), sh=C((.4, .8, .2)), jaw=34, fL=(.10, .18, .28, 8, 36), fR=(-.12, -.20, .30, -16, 38))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
