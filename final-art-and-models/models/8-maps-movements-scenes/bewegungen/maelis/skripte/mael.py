"""All movements of Maelis, queen, mage and healer of the Silentwing.  FIG=mael python mael.py [name ...] -> out/mael.json + .bin
2.1 m to the crown of the head. She never hurries: every movement starts in the breastbone, the arm follows, the fingers open last, cape and hair arrive a breath later. The tall staff (2.37 m, grip 1.2 m above its foot) stands or strides at her right side, the left hand is free for the spells.
Hands and staff are written in world directions (she looks along +X). sh = (where the fingers point, where the palm looks)."""
import sys
import umotion
from base import *
from robes import robes
umotion.EXTRA.append(robes)
GRIP = 1.203
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if 'ax' in k: d = k['ax']; e = (1, 0, 0) if abs(d[2]) > .6 else (0, 0, -1); k['ax'] = (w(d), w(e))
    if 'sh' in k: k['sh'] = (w(k['sh'][0]), w(k['sh'][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
DOWN = ((.25, .10, -.95), (0, -1, 0)); FORTH = ((.35, 0, .94), (1, 0, -.3)); BOWL = ((.90, -.20, .20), (-.2, 0, 1)); SKY = ((.15, .1, .98), (.6, -.7, 0))
ST = dict(fL=(.15, .115, 0, 12, 0), fR=(.03, -.125, 0, -16, 0)); WD = dict(fL=(.36, .15, 0, 8, 0), fR=(-.16, -.18, 0, -34, 8)); FW = dict(fL=(.52, .15, 0, 6, 0), fR=(-.18, -.18, 0, -34, 44))
STAFF = dict(hR=(.23, -.20, -.33), eR=(-.5, -1, -.4), ax=(.02, 0, 1))
N1 = B(hip=(.0, .015, -.008), hr=1.5, hy=2, cy=0, cp=-3, cr=-1, head=(0, -3, 0), nk=(0, -3, 0), hL=(.13, .12, -.50), eL=(-.6, 1, -.3), sh=((.55, -.25, -.80), (-.2, -.9, 0)), **STAFF, **ST)
N2 = lambda **q: N1(**{**dict(hip=(.0, -.018, -.008), hr=-1.5, hy=-3, cy=4, cr=1, head=(6, -2, 0), hL=(.30, -.06, -.36), eL=(-.3, 1, -.7), sh=((.30, -.90, .05), (-.7, -.2, -.3))), **q})      # left hand laid before the waist
G1 = B(hip=(.0, .0, -.05), hy=-6, hp=1, cy=-14, cp=1, head=(0, 1, 0), nk=(-6, 0, 0), hR=(.24, -.20, -.30), eR=(-.5, -1, -.4), ax=(.10, -.03, .99), hL=(.40, .06, -.24), eL=(-.3, 1, -.7), sh=((.75, -.1, .5), (.45, -.2, -.6)), **WD)
G2 = lambda **q: G1(**{**dict(hip=(.03, .01, -.06), cy=-22, hL=(.44, .0, -.12), sh=FORTH), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.02, -.01, -.04), cy=-4, hL=(.32, .18, -.30), sh=BOWL), **q})
def calm_(p0, n, seed, s=1.):
    """long breath from the breastbone, hardly any sway, the head stays level, the fingers of the free hand are never quite still"""
    L = lambda a, i: noise(n, a * s, seed * 31 + i, (1, 2)); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 66))); p = hold(p0, n)
    p = shift(p, hip=col(L(.004, 1), L(.007, 2), .003 * b), hR=col(0, 0, .004 * b), hL=col(L(.006, 3), L(.005, 4), .009 * b + L(.004, 5))); return turn(p, hipR=roll(L(.5, 6)), body=pitch(-1.5 * b) * yaw(L(1.2, 7)), head=yaw(L(2.4, 8)) * pitch(L(.8, 9) + .9 * b), sh=pitch(L(4, 10) + 2 * b) * roll(L(4, 11)))
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the foot of the staff really stands at tip (world) where on is 1"""
    foot = H('itemR') - GRIP * np.array(FIG['blade']); h_ = umotion.EXTRA[:]; umotion.EXTRA.clear()
    for _ in range(its): M = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M[..., :3], foot) + M[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    umotion.EXTRA.extend(h_); return p
def settle(*a, _s=umotion.settle, **k):
    h_ = umotion.EXTRA[:]; umotion.EXTRA.clear()
    try: return _s(*a, **k)
    finally: umotion.EXTRA.extend(h_)
AT = (.23, -.40); AG = (.26, -.36)
def stay(p, at=AT, on=None, loop=True): n = len(p['hip']); return plant(p, np.tile(V(at[0], at[1], .012), (n, 1)), np.ones(n) if on is None else on, loop)
@clip('idle', True)
def _(): return stay(calm_(N1(), 133, 1)), {}
@clip('idle2', True)
def _():   # hand before the waist, her eyes go slowly over the field
    n = 161; y = curve(n, (0, 0), (24, 0), (58, 30), (84, 30), (122, -24), (142, -24), (158, 0), (160, 0)); return stay(turn(calm_(N2(), n, 2, .8), body=yaw(.22 * y), head=yaw(.9 * y))), {}
@clip('idle3', True)
def _():   # opens the hand and looks at the light in it, closes it again
    n = 151; r = N1(); b = N1(hip=(.0, .015, -.012), cy=8, cp=3, head=(16, 17, 4), nk=(10, 9, 0), hL=(.36, .06, -.14), eL=(-.3, 1, -.8), sh=BOWL); p = seq(n, (0, r), (16, r), (46, b), (104, b), (134, r), (150, r), lead=.8); d = calm_(r, n, 3, .7); p = shift(p, hip=d['hip'] - r['hip']); k = bump(n, 46, 56, 94, 104); t = np.arange(n); return stay(turn(shift(p, hL=col(0, 0, .03 * k * np.sin(t * .13))), sh=pitch(8 * k * np.sin(t * .17)), head=pitch(-3 * k * np.sin(t * .13)))), {}
@clip('ready', True)
def _(): return stay(calm_(G1(), 101, 4), AG), {}
@clip('ready2', True)
def _(): return stay(calm_(G2(), 111, 5), AG), {}
@clip('ready3', True)
def _():   # draws a slow line through the air with the open hand
    n = 121; u = np.arange(n) / (n - 1) * 2 * np.pi; return stay(turn(shift(calm_(G3(), n, 6, .6), hL=col(.05 * np.cos(u), .12 * np.sin(u), .05 * np.sin(2 * u)), hip=col(0, .012 * np.sin(u - .4), 0)), body=yaw(4 * np.sin(u - .3)), sh=yaw(14 * np.sin(u - .8)), head=yaw(4 * np.sin(u - .5))), AG), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.008 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hL=col(armL * np.cos(u - .15), -.10 * armL * np.cos(u), .22 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.0 * tw * np.cos(u - .25)) * roll(-.3 * rl * np.cos(u - a - .4)) * pitch(.8 * np.cos(2 * u + .7)), head=yaw(-1. * tw * np.cos(u - .3)) * roll(.2 * rl * np.cos(u - a - .8)) * pitch(.8 * np.cos(2 * u + 1.7)))
def striding(p, n, a, duty, x0, y, ph, lift=.07, share=.42):
    """the staff walks with her: its foot stands, stays behind and is set forward again with the left leg"""
    f = leg(n, ph, a, duty, lift, x0, y, 0); tip = f[:, :3] + V(0, 0, .012); h = np.array(p['hR']); hx = (tip[:, 0] - x0) * share; p = shift(p, hR=col(hx, 0, 0)); d = nrm(np.stack([hx + x0 - tip[:, 0], 0 * hx, np.full(n, GRIP)], 1)); p['ax'] = np.array([axe(tuple(Ro.from_euler('Z', -c, degrees=True).apply(v)), (1, 0, 0)) for v, c in zip(d, np.broadcast_to(p['mis'][:, 1], n))]); return plant(p, tip, np.ones(n), True)
@clip('walk', True)
def _():
    n = 37; v = 1.35; p, v, u = go(N1(hip=(.02, 0, -.030), hy=0, hr=0, hp=1, cp=-2, cr=0, hL=(.08, .13, -.52), eL=(-1, .7, 0), sh=DOWN), n, v, .63, .08, .03, .075, (5, -6), strike=-13, off=42); a = v * .63 * (n - 1) / FPS / 2; p = striding(tread(p, u, 2 * np.pi * .315, .018, .014, 5, 3, .13), n, a, .63, .26, -.38, 0.); return {**p, 'v': v}, dict(speed=v)
@clip('walk2', True)
def _():   # with the casting hand raised
    n = 38; v = 1.2; p, v, u = go(G2(hip=(.02, 0, -.045), hy=0, cy=-8, cp=1), n, v, .65, .07, .03, .09, (7, -8), strike=-10, off=36); a = v * .65 * (n - 1) / FPS / 2; p = striding(tread(p, u, 2 * np.pi * .32, .018, .010, 3, 2, .02), n, a, .65, .26, -.38, 0.); return {**p, 'v': v}, dict(speed=v)
RUN = B(hip=(.06, 0, -.03), hp=6, cy=-4, cp=9, head=(0, 0, 0), nk=(0, 3, 0), hR=(.14, -.24, -.38), eR=(-1, -.7, 0), ax=(.72, -.10, .69), hL=(.10, .16, -.40), eL=(-1, .6, .1), sh=((.6, .1, -.6), (0, -1, 0)))
@clip('run', True)
def _(): p, v, u = go(RUN(), 25, 4.7, .37, .22, .05, .085, (3, -4), strike=-6, off=58); p = tread(p, u, 2 * np.pi * .185, .014, .032, 8, 4, .18); return {**shift(p, hR=col(-.05 * np.cos(u), 0, .02 * np.cos(2 * u + .7))), 'v': v}, dict(speed=v)
@clip('run2', True)
def _():   # staff low and level, the left hand holds the light ready before her
    p, v, u = go(RUN(ax=(.93, -.12, .30), hR=(.06, -.24, -.44), hL=(.36, .08, -.20), eL=(-.4, 1, -.5), sh=BOWL), 25, 4.7, .37, .22, .05, .085, (3, -4), strike=-6, off=58); p = tread(p, u, 2 * np.pi * .185, .014, .032, 7, 4, .03); return {**shift(p, hR=col(-.04 * np.cos(u), 0, .02 * np.cos(2 * u + .7))), 'v': v}, dict(speed=v)
# ------------------------------------------------ basic spell throws: gathers, sends, lets the staff ring out
def ring(p, i, a=1.): n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 4.) * np.sin(t * 1.3) * (np.arange(n) >= i); return turn(p, ax=pitch(-3.5 * a * r), body=pitch(-1.8 * a * r), head=pitch(1.5 * a * r))
@clip('attack')
def _():   # the head of the staff is lowered at the target
    n = 48; s = G1(); w = P(hip=(-.06, -.01, -.04), hy=-14, hp=-1, cy=-32, cp=-5, cr=2, head=(0, 0, -2), nk=(-14, -2, 0), hR=(.10, -.22, -.12), eR=(-.6, -1, -.2), ax=(-.34, -.08, .94), hL=(.42, .04, -.10), eL=(-.2, 1, -.6), sh=((.8, 0, .5), (.4, -.3, -.8)), **WD); e = P(hip=(.10, .0, -.07), hy=6, hp=3, cy=16, cp=5, head=(0, 2, 0), nk=(6, 2, 0), hR=(.48, -.04, -.10), eR=(-.2, -1, -.2), ax=(.80, .04, .60), hL=(.04, .26, -.40), eL=(-.8, .8, 0), sh=((.2, .5, -.8), (.3, -.6, -.4)), **FW)
    p = seq(n, (0, s), (11, w), (13, w), (18, e), (25, e), (47, s), lead=.9); p = step(step(p, 'L', 12, 18, .05), 'L', 30, 43, .04); return ring(stay(p, AG, 1 - bump(n, 1, 6, 36, 45), False), 19), dict(hit=18 / (n - 1), release=18 / (n - 1))
@clip('attack2')
def _():   # the staff sweeps from left to right and flings the light off its top
    n = 48; s = G1(); w = P(hip=(-.03, .02, -.05), hy=12, hp=0, cy=34, cp=-2, cr=-2, head=(4, 0, 2), nk=(18, -1, 0), hR=(.38, .16, -.10), eR=(0, -1, -.4), ax=(-.10, .52, .85), hL=(.10, .24, -.42), eL=(-.7, 1, 0), sh=((.4, .4, -.8), (0, -.8, -.3)), **WD); e = P(hip=(.09, -.01, -.07), hy=-10, hp=3, cy=-20, cp=5, cr=2, head=(0, 2, 0), nk=(-8, 2, 0), hR=(.46, -.16, -.10), eR=(-.3, -1, -.2), ax=(.76, -.26, .60), hL=(.12, .34, -.30), eL=(-.7, 1, 0), sh=((.4, .7, -.4), (.5, -.5, -.6)), **FW)
    p = seq(n, (0, s), (11, w), (13, w), (18, e), (25, e), (47, s), lead=.9); p = step(step(p, 'L', 12, 18, .05), 'L', 30, 43, .04); return ring(stay(p, AG, 1 - bump(n, 1, 6, 36, 45), False), 19), dict(hit=18 / (n - 1), release=18 / (n - 1))
@clip('attack3')
def _():   # the staff stands, the open hand sends it
    n = 48; s = G1(); w = P(hip=(-.05, .0, -.045), hy=12, hp=-1, cy=30, cp=-4, cr=-3, head=(0, 0, 0), nk=(14, -2, 0), hR=(.24, -.18, -.30), eR=(-.4, -1, -.4), ax=(.04, 0, 1), hL=(.06, .20, -.04), eL=(-.7, 1, -.4), sh=((.1, .2, .97), (.9, 0, -.2)), **WD); e = P(hip=(.09, .01, -.06), hy=-10, hp=3, cy=-24, cp=5, cr=2, head=(0, 2, 0), nk=(-10, 2, 0), hR=(.20, -.20, -.30), eR=(-.6, -1, -.4), ax=(.04, 0, 1), hL=(.52, .02, -.02), eL=(-.1, 1, -.6), sh=FORTH, **FW)
    p = seq(n, (0, s), (11, w), (13, w), (18, e), (26, e), (47, s), lead=.9); p = step(step(p, 'L', 12, 18, .05), 'L', 30, 43, .04); return ring(stay(p, AG, None, False), 19, .7), dict(hit=18 / (n - 1), release=18 / (n - 1), left=1)
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q with the open hand: takes the light out of the evening air, turns the palm and lets it go
    n = 58; s = G1(); w = P(hip=(-.04, .02, -.04), hy=16, hp=-2, cy=40, cp=-8, cr=-4, head=(6, -4, 2), nk=(20, -5, 0), hR=(.24, -.16, -.30), eR=(-.4, -1, -.4), ax=(.03, 0, 1), hL=(.04, .34, .22), eL=(-.6, 1, -.6), sh=((-.1, .4, .9), (.3, -.3, .5)), **WD); e = P(hip=(.10, .01, -.08), hy=-10, hp=4, cy=-26, cp=6, cr=2, head=(0, 2, 0), nk=(-11, 3, 0), hR=(.18, -.22, -.30), eR=(-.6, -1, -.4), ax=(.05, 0, 1), hL=(.53, .03, .02), eL=(-.1, 1, -.6), sh=FORTH, **FW)
    p = seq(n, (0, s), (6, w), (7, w), (11, e), (32, e), (57, s), lead=.5); k = bump(n, 11, 14, 28, 34); p = step(step(p, 'L', 6, 11, .06), 'L', 38, 52, .04); return {**stay(turn(shift(p, hL=col(tremble(n, .004, 3) * k, 0, tremble(n, .005, 4) * k)), sh=pitch(5 * k)), AG, None, False), 'lift': .35 * bump(n, 3, 10, 24, 42)}, dict(hit=11 / (n - 1), release=11 / (n - 1), left=1)
@clip('castw')
def _():   # W, moonlight that heals: the open hand gives it forward to her people, then rises with the light while cape and hair lift
    n = 92; s = G1(); a = P(hip=(.0, .01, -.07), hy=0, hp=2, cy=4, cp=9, head=(0, 20, 0), nk=(2, 14, 0), hR=(.32, -.14, -.28), eR=(-.3, -1, -.4), ax=(.0, 0, 1), hL=(.30, -.02, -.30), eL=(-.4, 1, -.5), sh=((.5, -.6, -.2), (-.4, -.2, .9)), **ST); u = P(hip=(.02, .0, .0), hy=0, hp=-2, cy=6, cp=-13, head=(0, -12, 0), nk=(2, -12, 0), hR=(.30, -.15, -.28), eR=(-.4, -1, -.3), ax=(.0, 0, 1), hL=(.20, .20, .46), eL=(-.1, 1, -.2), sh=SKY, **ST); g = P(hip=(.03, .0, -.02), hy=4, hp=0, cy=12, cp=-3, head=(0, 2, 0), nk=(4, 0, 0), hR=(.28, -.16, -.28), eR=(-.5, -1, -.3), ax=(.0, 0, 1), hL=(.46, .26, .02), eL=(-.2, 1, -.5), sh=((.85, .35, .1), (.15, -.1, -1)), **ST)
    p = seq(n, (0, s), (4, {**a, 'hip': s['hip'], 'hdR': s['hdR'], 'nkR': s['nkR']}), (9, g), (16, g), (32, u), (54, u), (72, g), (91, s), lead=.6); k = bump(n, 32, 38, 50, 56); return {**stay(turn(shift(p, hL=col(0, 0, .012 * k * np.sin(np.arange(n) * .35)), hip=col(0, 0, .006 * k)), head=pitch(1.2 * k * np.sin(np.arange(n) * .3))), AG, None, False), 'lift': 1. * bump(n, 6, 30, 50, 80)}, dict(hit=9 / (n - 1), release=9 / (n - 1), left=1)
@clip('ult')
def _():   # R: the evening comes. Lifts the staff to the sky with both arms open, everything on her floats, then sets it on the ground and the sleep runs out over the field
    n = 112; s = G1(); a = P(hip=(-.02, .0, -.09), hp=3, cy=-4, cp=12, head=(0, 20, 0), nk=(-2, 16, 0), hR=(.26, -.10, -.26), eR=(-.4, -1, -.4), ax=(.0, .05, 1), hL=(.28, .06, -.34), eL=(-.5, 1, -.3), sh=((.4, -.7, -.3), (-.4, -.2, .8)), **WD); u = P(hip=(.02, .0, .012), hp=-3, cy=-4, cp=-18, head=(0, -20, 0), nk=(-2, -18, 0), hR=(.12, -.22, .46), eR=(0, -1, -.1), ax=(.06, -.12, .99), hL=(.10, .40, .34), eL=(-.1, 1, -.5), sh=((.1, .5, .85), (.3, -.7, .5)), fL=(.20, .13, 0, 10, 0), fR=(-.08, -.15, 0, -20, 20)); d = P(hip=(.08, .0, -.20), hp=5, cy=0, cp=17, head=(0, 6, 0), nk=(0, 10, 0), hR=(.42, -.06, -.12), eR=(-.2, -1, -.2), ax=(.0, 0, 1), hL=(.34, .40, -.22), eL=(-.4, 1, 0), sh=((.6, .6, 0), (.2, 0, -1)), **FW)
    p = seq(n, (0, s), (7, a), (8, a), (13, u), (14, u), (18, d), (22, d), (72, {**d, 'hip': d['hip'] + V(0, 0, .10)}), (111, s), lead=.5); k = bump(n, 19, 24, 60, 76); p = step(step(p, 'L', 13, 18, .08), 'L', 78, 96, .05); f = np.array([[.46, -.22, .012]]); on = bump(n, 17, 18, 74, 84); p = plant(p, np.repeat(f, n, 0), on); return {**ring(turn(shift(p, hL=col(tremble(n, .006, 5) * k, .05 * k * np.sin(np.arange(n) * .10), tremble(n, .006, 6) * k)), head=pitch(tremble(n, .5, 7) * k)), 19, 1.), 'lift': 1.25 * bump(n, 3, 13, 16, 24) + 1. * bump(n, 18, 28, 58, 90)}, dict(hit=18 / (n - 1), hold=72 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 13, (-.03, .008, -.012), -8, -6, 3, -9, jaw=5), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.012, -.03, -.015), 8, 5, -5, 10, jaw=5), {}
@clip('hithard')
def _():   # gives way one step, leans on the staff, straightens up again
    n = 34; F = dict(fL=(.16, .15, 0, 10, 0), fR=(-.40, -.18, 0, -34, 10)); b = P(hip=(-.18, .0, -.10), hy=4, hp=2, cy=14, cp=-4, cr=-7, head=(16, -6, -10), nk=(14, -6, -6), jaw=8, hR=(.36, -.16, -.22), eR=(-.4, -1, -.2), ax=(.14, -.05, .98), hL=(.26, .16, -.20), eL=(-.4, 1, -.4), sh=((.6, -.5, .3), (.5, .2, -.5)), **F); g = P(hip=(-.14, -.01, -.14), hy=-4, hp=4, cy=-8, cp=16, cr=4, head=(0, 16, 4), nk=(-4, 14, 0), hR=(.34, -.12, -.14), eR=(-.4, -1, -.2), ax=(-.06, -.02, 1), hL=(.22, -.02, -.28), eL=(-.5, 1, -.2), sh=((.1, -.9, .1), (-.8, 0, 0)), **F)
    p = seq(n, (0, G1()), (5, b), (9, b), (17, g), (22, g), (33, G1()), lead=.5); return step(step(p, 'R', 0, 6, .06), 'R', 23, 31, .05), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.04, 0, -.07), cy=6, cp=-2, head=(0, 2, 0), hR=(.42, .0, -.10), eR=(-.1, -1, -.3), ax=(.0, .42, .90), hL=(.40, .06, .06), eL=(-.1, 1, -.5), sh=FORTH), 16, 10, -.03, -3, -3), {}      # staff across, the open palm behind it
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.05, -.02, -.06), cy=-26, cp=-3, cr=3, head=(0, 2, 0), hR=(.12, -.26, -.28), hL=(.50, .06, .02), eL=(-.1, 1, -.5), sh=FORTH), 16, 10, -.03, 4, -2), {}      # stops it with the raised hand alone
# ------------------------------------------------ dying
@clip('death', land=44 / FPS)
def _():   # sinks slowly along her staff onto her knees, bows her head and lies down on her side
    n = 80; a = P(hip=(-.02, .0, -.20), hp=2, cy=-2, cp=12, head=(0, 18, 4), nk=(0, 12, 0), hR=(.32, -.10, -.10), eR=(-.3, -1, -.2), ax=(.0, 0, 1), hL=(.24, -.02, -.26), eL=(-.5, 1, -.2), sh=((.0, -.9, .2), (-.8, 0, 0)), fL=(.10, .12, 0, 12, 10), fR=(-.12, -.14, 0, -16, 30)); b = P(hip=(.0, .0, -.64), hp=-2, cy=0, cp=20, cr=3, head=(-4, 34, 6), nk=(0, 24, 3), hR=(.36, -.10, .06), eR=(-.2, -1, 0), ax=(.05, -.04, 1), hL=(.24, -.04, -.28), eL=(-.5, 1, -.2), sh=((.0, -.9, .2), (-.8, 0, 0)), fL=(-.40, .11, .05, 6, 80), fR=(-.44, -.12, .05, -8, 80)); f = pose(hip=(.18, .22, -1.04), hy=10, hp=8, hr=-80, cy=6, cp=10, cr=-82, head=(10, 16, -84), nk=(8, 14, -82), cf=1, hR=(.36, -.02, .10), eR=(-.2, -.3, .9), ax=((.93, .36, 0), (0, 0, 1)), hL=(.42, .08, .06), eL=(-.2, .2, -1), sh=((.9, .2, 0), (0, 0, 1)), fL=(-.44, .10, .05, 30, 60), fR=(-.34, -.06, .10, 24, 60)); g = settle(f, 'death', .4, 160)
    return seq(n, (0, G1()), (12, a), (16, a), (28, b), (33, b), (46, {**g, 'hdR': f['hdR']}), (54, g), (79, g), lead=.4), {}
@clip('death2', land=28 / FPS)
def _():   # falls back with open arms, the cape spreads under her
    n = 70; a = P(hip=(-.14, 0, -.02), hp=-10, cy=-6, cp=-26, cr=3, head=(-4, -26, 6), nk=(-4, -26, 2), jaw=8, hR=(.16, -.38, .04), eR=(-.2, -1, -.2), ax=(.10, -.40, .90), hL=(.26, .36, .08), eL=(-.2, 1, -.4), sh=((.5, .6, .5), (.4, -.3, .6)), fL=(.20, .13, .08, 10, 0), fR=(-.20, -.15, 0, -20, 20)); f = pose(hip=(-.66, .02, -1.05), hy=2, hp=-86, cy=2, cp=-88, cr=-2, head=(18, -82, -14), nk=(8, -86, -6), jaw=4, cf=1, hR=(.02, -.46, .04), eR=(0, -1, .2), ax=((.75, -.66, 0), (0, 0, 1)), hL=(.10, .44, .06), eL=(0, 1, .2), sh=((.2, .95, 0), (0, 0, 1)), fL=(.10, .16, .05, 24, -36), fR=(.14, -.12, .05, -20, -44)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (8, a), (12, a), (28, {**g, 'hdR': f['hdR']}), (35, g), (69, g), lead=.3); return shift(p, hip=col(0, 0, .02 * bump(n, 28, 31, 31, 36))), {}
@clip('death3', land=32 / FPS)
def _():   # turns away and sinks forward over the staff
    n = 72; a = P(hip=(.0, .02, -.12), hy=20, hp=3, cy=44, cp=10, cr=-6, head=(34, 8, -8), nk=(38, 8, -6), jaw=8, hR=(.38, .0, -.16), eR=(-.2, -1, -.2), ax=(.30, .20, .93), hL=(.12, .10, -.32), eL=(-.7, 1, 0), sh=((.2, -.8, 0), (-.8, 0, 0)), fL=(.16, .14, 0, 24, 0), fR=(-.14, -.15, 0, 0, 34)); f = pose(hip=(.34, .06, -1.06), hy=20, hp=84, cy=22, cp=84, cr=4, head=(58, 80, 10), nk=(40, 82, 6), cf=1, hR=(.34, -.28, .10), eR=(0, -1, .2), ax=((.80, -.60, 0), (0, 0, 1)), hL=(.28, .26, .08), eL=(0, 1, .2), sh=((.8, .3, 0), (0, 0, -1)), fL=(-.62, .22, .06, 26, 84), fR=(-.66, -.08, .06, 0, 84)); g = settle(f, 'death3', .4, 200)
    return seq(n, (0, G1()), (10, a), (14, a), (32, {**g, 'hdR': f['hdR']}), (39, g), (71, g), lead=.5), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # raises the staff slowly, opens the other hand to her people, bows her head to them
    n = 151; r = N1(); u = P(hip=(.0, .0, .0), hp=-2, cy=2, cp=-9, head=(0, -10, 0), nk=(0, -10, 0), hR=(.16, -.20, .30), eR=(-.1, -1, -.2), ax=(.05, -.08, 1), hL=(.24, .38, -.04), eL=(-.3, 1, -.5), sh=((.5, .75, .2), (.3, 0, .9)), **ST); b = N1(hp=2, cp=7, head=(0, 20, 0), nk=(0, 12, 0), hL=(.28, -.04, -.18), eL=(-.4, 1, -.5), sh=((.0, -.95, .15), (-.8, 0, 0)))
    p = seq(n, (0, r), (6, r), (34, u), (78, u), (102, b), (120, b), (142, r), (150, r), lead=1.); d = calm_(r, n, 9, .6); p = shift(p, hip=d['hip'] - r['hip']); return {**stay(p, AT, 1 - bump(n, 8, 18, 84, 98)), 'lift': .45 * bump(n, 14, 40, 70, 96)}, {}
@clip('victory2', True)
def _():   # stands high, both hands on the staff, lets the evening wind go through hair and cape
    n = 121; p = calm_(P(hip=(.0, .0, -.004), hp=-1, cy=-4, cp=-5, head=(-10, -8, 0), nk=(-6, -6, 0), hR=(.32, -.02, -.28), eR=(-.3, -1, -.4), ax=(0, 0, 1), hL=(.32, .02, -.18), eL=(-.3, 1, -.5), sh=((.35, -.90, .0), (-.4, -.3, -.2)), **ST), n, 10, .9); u = np.arange(n) / (n - 1) * 2 * np.pi; return {**two(stay(p, (.36, -.16)), .13), 'lift': .32 + .14 * np.sin(2 * u) + .08 * np.sin(3 * u + 1)}, {}
def two(p, s, on=1.): return {**p, 's2': s, 'on2': on}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 26, 40, 78, 94); return {**stay(turn(shift(calm_(N1(hip=(-.01, 0, -.008), hr=0, hy=0, cp=-9, head=(0, -18, 0), nk=(0, -14, 0), jaw=3), n, 41, .7), hip=col(-.02 * k, 0, -.01 * k), hL=col(.14 * k, 0, .24 * k)), body=pitch(-3 * k), sh=pitch(-50 * k))), 'lift': .25 * k}, {}
@clip('panic', True)
def _():   # even now upright: gathers speed, looks back once
    m = 23; q, v, u = go(RUN(hp=9, cp=14, head=(0, -2, 0), nk=(0, 6, 0), jaw=5, hL=(.24, .16, -.28), sh=((.8, .2, .1), (0, -.6, -.7))), m, 5.4, .34, .25, .05, .085, (3, -4), strike=-4, off=60); q = tread(q, u, 2 * np.pi * .17, .016, .036, 10, 5, .20); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 22, 40, 52); return {**turn(p, body=yaw(18 * k), head=yaw(50 * k)), 'v': v}, dict(speed=v)
@clip('brace', True)
def _():   # kneels behind her staff, the open hand against the water
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.02, 0, -.50), hp=6, cy=-10, cp=16, head=(0, 22, 0), nk=(0, 20, 0), hR=(.34, -.12, .02), eR=(-.2, -1, -.1), ax=(.12, 0, .99), hL=(.48, .06, .06), eL=(-.1, 1, -.4), sh=FORTH, fL=(.34, .14, 0, 8, 0), fR=(-.46, -.15, .02, -8, 66)), n); return {**turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3)), hL=col(t(.008, 4), 0, t(.006, 5))), body=pitch(t(1., 7)), head=roll(t(1.6, 8))), 'v': 2.5}, {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.44, .02), eR=(-.5, -1, -.2), ax=(.5, -.6, .6), hL=(.12, .44, .06), eL=(-.5, 1, -.2), sh=((.4, .8, .2), (.4, -.3, .6)), jaw=8, fL=(.10, .16, .30, 8, 30), fR=(-.10, -.18, .32, -16, 32))
@clip('swept', True)
def _(): return {**loose(LO, 61, 2), 'lift': .8}, {}
@clip('swept2', True)
def _(): return {**loose(LO, 71, 6), 'lift': .8}, {}
if __name__ == '__main__': write(sys.argv[1:])
