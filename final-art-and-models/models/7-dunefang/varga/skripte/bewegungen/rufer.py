"""All movements of the salt caller (Dunefang).  FIG=rufer python rufer.py [name ...] -> out/rufer.json + .bin
The hyena warrior's body gone holy: bent, twitching, half mad. The tall staff (2.7 m, fist 1.43 m above its foot) stands on the ground beside him like a third leg, he climbs up on it, stamps it, shakes it. The left claw does the calling: it scoops, rakes and throws.
Hands, staff and claw are written in world directions (he looks along +X). sh = (where the claws point, where the back of the hand looks)."""
import sys
import hyk
from hyk import *
import umotion
GRIP = 1.43; Cl = umotion.C
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if 'ax' in k: d = k['ax']; e = (1, 0, 0) if abs(d[2]) > .6 else (0, 0, -1); k['ax'] = (w(d), w(e))
    if 'sh' in k: k['sh'] = (w(k['sh'][0]), w(k['sh'][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
UPC = ((.30, .15, .94), (-.9, 0, .3)); BOWL = ((.85, -.20, .30), (.0, .85, -.5)); FORTH = ((.80, 0, .55), (-.5, 0, .8)); HANG = ((.45, .1, -.88), (.88, 0, .45))
R1 = B(hip=(.0, .02, -.05), hy=-4, hp=4, hr=2, cy=-4, cp=9, cr=3, head=(4, 6, -4), nk=(0, 8, -2), jaw=9, hR=(.32, -.16, -.10), eR=(-.4, -1, -.5), ax=(.02, 0, 1), hL=(.22, .10, -.46), eL=(-1, .8, 0), sh=HANG, fL=(.18, .38, 0, 14, 0), fR=(.0, -.40, 0, -18, 0))
R2 = lambda **q: R1(**{**dict(hip=(.03, -.05, -.09), hr=-3, cy=8, cp=17, cr=-5, head=(-8, 4, 10), hL=(.36, .0, -.26), eL=(-.7, 1, -.2), sh=BOWL), **q}); R3 = lambda **q: R1(**{**dict(hip=(-.01, .0, -.04), cy=-10, cp=5, head=(8, 2, -8)), **q})
G1 = B(hip=(.02, .0, -.13), hy=8, hp=6, cy=16, cp=14, cr=-2, head=(-6, 4, 4), nk=(8, 8, 0), jaw=24, hR=(.36, -.14, -.06), eR=(-.4, -1, -.5), ax=(.04, 0, 1), hL=(.28, .20, .10), eL=(-.2, .8, -1), sh=UPC, **FT)
G2 = lambda **q: G1(**{**dict(hip=(.05, .03, -.18), cy=6, cp=22, head=(0, 0, 10), jaw=32, hL=(.42, .10, .0), sh=FORTH), **q}); G3 = lambda **q: G1(**{**dict(hip=(-.02, -.03, -.09), cy=24, cp=8, head=(-10, 6, -10), jaw=14, hL=(.20, .28, .18)), **q})
RUN = B(hip=(.07, 0, -.19), hp=16, cy=0, cp=40, head=(0, 2, 0), nk=(0, 24, 0), jaw=26, hR=(.12, -.14, -.42), eR=(-1, -.7, 0), ax=(.90, -.12, .42), hL=(.26, .10, -.46), eL=(-1, .8, 0), sh=((.6, 0, -.8), (.8, 0, .6)))
for k, v in dict(R1=R1, R2=R2, R3=R3, G1=G1, G2=G2, G3=G3, RUN=RUN).items(): setattr(hyk, k, v)
def holy(p0, n, seed, s=1.):
    """the hyena's hot breath and jerking head, and the free claw is never still: it plucks at the air"""
    p = mangy(p0, n, seed, .75 * s); L = lambda a, i, f=(1, 2, 3): noise(n, a * s, seed * 53 + i, f); return turn(shift(p, hL=col(L(.03, 1), L(.03, 2), L(.04, 3))), sh=pitch(L(12, 4, (2, 3, 5))) * roll(L(14, 5, (1, 3, 4))))
def plant(p, tip, on, loop=False, its=4):
    """moves the right hand so that the foot of the staff really stands at tip (world) where on is 1"""
    foot = H('itemR') - GRIP * np.array(FIG['blade'])
    for _ in range(its): M_ = solve(p, loop)[:, I('itemR')]; now = np.einsum('nij,j->ni', M_[..., :3], foot) + M_[..., 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((tip - now) * on[:, None]))
    return p
AT = (.32, -.46); AG = (.36, -.44)
def stay(p, at=AG, on=None, loop=True, z=None): n = len(p['hip']); t = np.tile(V(at[0], at[1], .012), (n, 1)); t[:, 2] += 0 if z is None else z; return plant(p, t, np.ones(n) if on is None else on, loop)
def knock(n, *im, h=.10, up=7, dn=3):
    """height of the staff's foot over the ground: lifted and stamped down at the pictures im"""
    z = np.zeros(n); t = np.arange(n)
    for i in im: z += h * np.where(t < i, ease((t - i + up + dn) / up) * (1 - ease((t - i + dn) / dn) ** 1.5), 0) * (t > i - up - dn)
    return z
def shock(p, i, a=1.): n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = np.exp(-t / 3.5) * np.sin(t * 1.4) * (np.arange(n) >= i); return turn(shift(p, hip=col(0, 0, .02 * a * r)), body=pitch(-3 * a * r), head=pitch(4 * a * r))
@clip('idle', True)
def _(): return stay(holy(R1(), 109, 1), AT), {}
@clip('idle2', True)
def _():   # smells at the salt in his palm, licks it, shudders
    n = 131; r = R2(); a = R2(hip=(.03, -.05, -.12), cp=26, head=(2, 24, 6), nk=(0, 26, 0), hL=(.40, -.16, -.10), eL=(-.4, 1, -.4)); p = seq(n, (0, r), (14, r), (32, a), (80, a), (102, r), (130, r), lead=.7); d = holy(r, n, 2, .6); t = np.arange(n); o = bump(n, 54, 60, 74, 80); k = bump(n, 82, 86, 94, 102); return stay(turn(shift(p, hip=d['hip'] - r['hip'], mis=col(16 * o, 0, 0)), head=pitch(7 * o * np.sin((t - 54) * .8)) * roll(14 * k * np.sin(t * 1.3)), body=roll(5 * k * np.sin(t * 1.3 - .6))), AT), {}
@clip('idle3', True)
def _():   # stamps the staff twice and listens with a tilted head to what answers
    n = 121; r = R3(); a = R3(hip=(.03, .0, -.13), cp=22, cy=-22, head=(-6, 8, 32), nk=(-10, 16, 10), jaw=6, hL=(.24, .30, -.02), eL=(-.4, 1, -.6), sh=((.4, .5, .7), (-.6, .3, .6))); p = seq(n, (0, r), (34, r), (48, a), (90, a), (110, r), (120, r), lead=.7); d = holy(r, n, 3, .6); return stay(shock(shock(shift(p, hip=d['hip'] - r['hip']), 20), 34), AT, z=knock(n, 20, 34)), {}
@clip('ready', True)
def _(): return stay(holy(G1(), 85, 4)), {}
@clip('ready2', True)
def _():   # rocks from paw to paw round the staff, the claw rakes the air
    n = 81; u = np.arange(n) / (n - 1) * 2 * np.pi * 2; p = holy(G2(), n, 5, .5); a = np.sin(u); p = shift(p, hip=col(0, .06 * a, .03 * np.abs(np.cos(u))), hL=col(.10 * np.cos(u), .04 * a, .10 * np.sin(u - .8)))
    for s, q in (('fL', np.maximum(0, -a) ** 2), ('fR', np.maximum(0, a) ** 2)): p[s] = p[s] + col(0, 0, .08 * q, 0, 18 * q)
    return stay(turn(p, hipR=roll(-5 * a), body=roll(6 * np.sin(u - .5)), sh=pitch(34 * np.sin(u - .8)), head=roll(-9 * np.sin(u - .9)))), {}
@clip('ready3', True)
def _():   # draws circles with the claw, the eyes roll after it
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi * 2; return stay(turn(shift(holy(G3(), n, 6, .5), hL=col(.05 * np.cos(u), .13 * np.sin(u), .13 * np.cos(u)), hip=col(0, .02 * np.sin(u - .4), 0)), body=yaw(5 * np.sin(u - .4)), sh=roll(20 * np.sin(u - .6)), head=yaw(9 * np.sin(u - .3)) * roll(9 * np.cos(u - .5)))), {}
# ------------------------------------------------ going: the staff is his third leg
def striding(p, n, a, duty, x0, y, ph, lift=.09, share=.42):
    f = umotion.leg(n, ph, a, duty, lift, x0, y, 0); tip = f[:, :3] + V(0, 0, .012); hx = (tip[:, 0] - x0) * share; p = shift(p, hR=col(hx, 0, 0)); d = nrm(np.stack([hx + x0 - tip[:, 0], 0 * hx, np.full(n, GRIP)], 1)); p['ax'] = np.array([umotion.axe(tuple(Ro.from_euler('Z', -c, degrees=True).apply(v)), (1, 0, 0)) for v, c in zip(d, np.broadcast_to(p['mis'][:, 1], n))]); return plant(p, tip, np.ones(n), True)
@clip('walk', True)
def _(): n = 33; p, v, u = go(R1(hip=(.03, 0, -.11), hy=0, hp=8, hr=0, cy=0, cp=22, cr=0, head=(0, 4, 0), nk=(0, 14, 0), jaw=16), n, 1.5, .61, .12, .04, .24, (8, -10), strike=-6, off=38); return striding(tread(p, u, 2 * np.pi * .30, .045, .022, 7, 6, .8), n, 1.5 * .61 * (n - 1) / FPS / 2, .61, .34, -.46, 0.), dict(speed=v)
@clip('walk2', True)
def _(): n = 32; p, v, u = go(G1(hip=(.03, 0, -.19), hy=0, hp=8, cy=6, cp=26, cr=0, head=(0, 0, 0)), n, 1.35, .63, .10, .04, .28, (10, -12), strike=-4, off=34); return striding(tread(p, u, 2 * np.pi * .31, .04, .018, 5, 5, .25), n, 1.35 * .63 * (n - 1) / FPS / 2, .63, .38, -.46, 0.), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(RUN(), 19, 4.6, .34, .24, .08, .20, (5, -7), strike=-4, off=52); return tread(p, u, 2 * np.pi * .17, .030, .050, 10, 6, .8), dict(speed=v)
@clip('run2', True)
def _():   # the claw already high with the salt in it
    p, v, u = go(RUN(jaw=36, cp=34, hL=(.16, .30, .22), eL=(-.4, 1, -.7), sh=UPC), 19, 4.6, .34, .24, .08, .20, (5, -7), strike=-4, off=52); return tread(p, u, 2 * np.pi * .17, .030, .050, 9, 6, .25), dict(speed=v)
# ------------------------------------------------ salt: gathers, throws
def back(p, on0, on1, n): return stay(p, AG, 1 - bump(n, 0, 6, on0, on1), False)
@clip('attack')
def _():   # rakes the claw back and throws from the shoulder
    n = 50; s = G1(); w = P(hip=(-.07, .02, -.10), hy=26, hp=0, cy=56, cp=-4, cr=-8, head=(-8, 0, 6), nk=(26, 0, 0), jaw=16, hR=(.36, -.12, -.06), eR=(-.4, -1, -.5), ax=(.02, 0, 1), hL=(-.30, .20, .28), eL=(-.6, 1, -.2), sh=((-.5, .1, .85), (-.7, 0, -.5)), **ST); e = P(hip=(.15, .0, -.16), hy=-14, hp=8, cy=-34, cp=24, cr=4, head=(2, 4, -2), nk=(-14, 14, 0), jaw=40, hR=(.22, -.16, -.10), eR=(-.7, -1, -.4), ax=(.03, 0, 1), hL=(.66, -.06, .02), eL=(-.2, 1, -.4), sh=((.95, -.1, .1), (.1, 0, 1)), **LF)
    p = seq(n, (0, s), (10, w), (13, w), (18, e), (25, e), (49, s), lead=.9); return stay(step(step(p, 'L', 12, 18, .09), 'L', 32, 44, .06), AG, None, False), dict(hit=18 / (n - 1), release=18 / (n - 1), left=1)
@clip('attack2')
def _():   # the spear head of the staff comes down on the target like a pointing finger, the whole body behind it
    n = 50; s = G1(); w = P(hip=(-.07, -.02, -.07), hy=-18, hp=-2, cy=-42, cp=-8, cr=6, head=(0, 2, -4), nk=(-18, 0, 0), jaw=14, hR=(.02, -.18, .10), eR=(-.6, -1, -.2), ax=(-.40, -.10, .91), hL=(.46, .06, .02), eL=(-.3, 1, -.5), sh=FORTH, **ST); e = P(hip=(.16, .01, -.18), hy=12, hp=10, cy=24, cp=28, cr=-4, head=(2, 6, 2), nk=(10, 16, 0), jaw=42, hR=(.56, .06, -.04), eR=(-.2, -1, -.1), ax=(.86, .06, .50), hL=(-.12, .30, -.16), eL=(-1, .7, 0), sh=((-.47, .33, -.7), (.64, .28, -.3)), **LF)
    p = seq(n, (0, s), (10, w), (14, w), (19, e), (26, e), (49, s), lead=.9); p = step(step(p, 'L', 12, 18, .09), 'L', 33, 44, .06); return thud(back(p, 38, 48, n), 20, .015), dict(hit=19 / (n - 1), release=19 / (n - 1))
@clip('attack3')
def _():   # stamps the staff, scoops with the claw and tears the salt up out of the ground
    n = 52; s = G1(); w = P(hip=(.04, .02, -.30), hy=2, hp=14, cy=-6, cp=44, cr=4, head=(0, 6, 4), nk=(0, 30, 0), jaw=12, hR=(.30, -.12, .10), eR=(-.4, -1, -.2), ax=(.06, 0, 1), hL=(.36, .06, -.62), eL=(-.6, 1, 0), sh=((.6, 0, -.8), (.4, .8, .3)), **FT); e = P(hip=(.02, .0, -.05), hy=6, hp=-4, cy=14, cp=-12, cr=-4, head=(-2, -8, 4), nk=(4, -10, 0), jaw=42, hR=(.40, -.12, -.14), eR=(-.3, -1, -.5), ax=(.02, 0, 1), hL=(.44, .10, .44), eL=(-.1, 1, -.6), sh=((.3, .1, .95), (-.9, 0, .3)), **FT)
    p = seq(n, (0, s), (12, w), (15, w), (20, e), (29, e), (51, s), lead=.6); k = bump(n, 20, 22, 27, 32); return stay(shock(turn(shift(p, hL=col(0, 0, tremble(n, .012, 3) * k)), head=yaw(tremble(n, 4, 5) * k)), 20, 1.2), AG, None, False, z=knock(n, 18, h=.22, up=9, dn=4)), dict(hit=19 / (n - 1), release=19 / (n - 1), left=1)
@clip('attack4')
def _():   # swings the head of the staff round in a flat arc and flings the salt off it
    n = 52; s = G1(); w = P(hip=(-.04, -.05, -.14), hy=-30, hp=4, cy=-66, cp=8, cr=10, head=(-4, 4, -6), nk=(-32, 8, 0), jaw=14, hR=(-.04, -.30, .06), eR=(-.6, -.7, -.5), ax=(-.50, -.62, .60), hL=(.44, .12, -.12), eL=(-.4, 1, -.3), sh=FORTH, **ST); m = P(hip=(.12, .0, -.17), hy=2, hp=8, cy=0, cp=20, head=(2, 6, 0), nk=(0, 14, 0), jaw=40, hR=(.54, -.16, -.02), eR=(-.2, -1, -.4), ax=(.82, -.22, .52), hL=(.04, .32, -.20), eL=(-1, .8, 0), sh=((-.1, .6, -.6), (.7, .2, 0)), **LF); f = P(hip=(.13, .06, -.17), hy=26, hp=8, cy=54, cp=20, cr=-8, head=(18, 6, 8), nk=(34, 14, 0), jaw=28, hR=(.44, .26, .0), eR=(-.1, -1, -.3), ax=(.48, .64, .60), hL=(-.26, .20, -.20), eL=(-1, .5, 0), sh=((-.6, .05, -.7), (.35, .5, -.5)), **{**LF, 'fR': (-.22, -.42, 0, -8, 44)})
    p = seq(n, (0, s), (10, w), (14, w), (19, m), (23, f), (28, f), (51, s), lead=.9); return back(step(step(p, 'L', 12, 18, .08), 'L', 35, 46, .06), 40, 50, n), dict(hit=19 / (n - 1), release=19 / (n - 1))
@clip('cast')
def _():   # the great call: climbs up on the staff, claw and muzzle to the sky, screams and shakes
    n = 84; s = G1(); w = P(hip=(.02, .0, -.24), hp=12, cy=10, cp=34, head=(0, 10, 0), nk=(4, 26, 0), jaw=10, hR=(.32, -.12, .06), eR=(-.4, -1, -.3), ax=(.05, 0, 1), hL=(.30, -.04, -.36), eL=(-.7, 1, -.2), sh=BOWL, **FT); e = P(hip=(.05, .0, .02), hy=4, hp=-4, cy=16, cp=-16, cr=-4, head=(0, -26, 4), nk=(4, -20, 0), jaw=44, hR=(.34, -.10, -.18), eR=(-.3, -1, -.6), ax=(.0, 0, 1), hL=(.22, .22, .56), eL=(-.1, 1, -.3), sh=((.1, .15, .98), (-.9, 0, .1)), **FT)
    p = seq(n, (0, s), (7, w), (13, e), (52, e), (83, s), lead=.5); k = bump(n, 13, 16, 46, 54); return stay(turn(shift(p, hL=col(tremble(n, .02, 3) * k, tremble(n, .02, 4) * k, 0), hip=col(0, 0, tremble(n, .006, 6) * k)), head=yaw(tremble(n, 5, 5) * k), body=roll(3 * k * np.sin(np.arange(n) * .5))), AG, None, False), dict(hit=12 / (n - 1), release=12 / (n - 1), left=1)
# ------------------------------------------------ being hit, dying: his cousin's falls, but with a tall staff in the fist
def stood(fn, on=None): return lambda: (stay(fn()[0], AG, on, False), {})
def tall(fn, up, down):
    def pose_(**k):
        if 'ax' in k: k['ax'] = S_(down if k.get('cf') else up)
        return pose(**k)
    def f():
        hyk.pose = pose_
        try: return fn()
        finally: hyk.pose = pose
    return f
S_ = lambda d: (d, (1, 0, 0) if abs(d[2]) > .6 else (0, 0, -1))
for _n, _u, _d in (('hithard', (.10, -.12, .98), None), ('death', (.30, -.25, .92), (.86, -.50, .02)), ('death2', (-.05, -.45, .89), (.45, -.89, .02)), ('death3', (.25, .30, .92), (.95, .30, .02))): Cl[_n] = (tall(Cl[_n][0], _u, _d), *Cl[_n][1:])
for _n in ('hit1', 'hit2', 'hithard'): Cl[_n] = (stood(Cl[_n][0]), *Cl[_n][1:])
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.05, 0, -.14), cy=0, cp=12, head=(0, 8, 0), hR=(.46, .02, .16), eR=(-.2, -1, -.2), ax=(.0, .42, .91), hL=(.44, .02, .06), eL=(-.2, 1, -.5), sh=((.2, -.4, .9), (-.9, 0, .2))), 15, 9, -.04, -4, -4), {}      # staff across
@clip('block2')
def _(): return stay(guard(G1(), G1(hip=(-.08, -.05, -.28), hy=-14, cy=-30, cp=30, cr=8, head=(-8, 12, -10), nk=(-14, 24, 0), hR=(.40, -.06, .14), eR=(-.3, -1, -.2), ax=(.05, 0, 1), hL=(.34, -.04, .10), eL=(-.2, 1, -.2), sh=((.2, -.7, .7), (-.8, 0, .4))), 15, 9, -.04, 6, -3), AG, None, False), {}      # ducks behind it
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # dances round his staff, stamps it at every second step
    n = 121; u = np.arange(n) / (n - 1) * 2 * np.pi * 4; a = np.sin(u); p = hold(R1(hip=(.0, 0, -.10), hy=0, hr=0, cy=0, cr=0, cp=8, jaw=30, hL=(.26, .26, .30), eL=(-.2, 1, -.6), sh=UPC), n); L_, R_ = np.maximum(0, a) ** 1.5, np.maximum(0, -a) ** 1.5; p = shift(p, hip=col(0, -.07 * a, .06 * np.abs(a)), hL=col(.05 * np.cos(u), .06 * a, .12 * np.abs(a)), mis=col(10 * np.abs(a), 0, 0)); p['fL'] = p['fL'] + col(.06 * L_, 0, .22 * L_, 0, 26 * L_); p['fR'] = p['fR'] + col(.06 * R_, 0, .22 * R_, 0, 26 * R_)
    return stay(turn(p, hipR=roll(-7 * a), body=roll(8 * np.sin(u - .35)) * yaw(10 * np.sin(u / 2)), head=roll(-12 * np.sin(u - .8)) * pitch(-6 + 8 * np.cos(2 * u))), AT, z=knock(n, 15, 45, 75, 105, h=.16)), {}
@clip('victory2', True)
def _():   # lifts the staff to the sky with a long howl and shakes it
    n = 121; r = R1(); u = P(hip=(-.01, 0, -.02), hp=-6, cy=0, cp=-16, head=(0, -34, 0), nk=(0, -24, 0), jaw=42, hR=(.20, -.14, .44), eR=(-.1, -1, -.2), ax=(.12, -.10, .98), hL=(.16, .32, .40), eL=(-.1, 1, -.4), sh=((.1, .3, .95), (-.9, 0, .1)), fL=(.18, .38, 0, 14, 0), fR=(.02, -.40, 0, -18, 0)); p = seq(n, (0, r), (6, r), (22, u), (90, u), (110, r), (120, r), lead=.6); t = np.arange(n); k = bump(n, 26, 32, 82, 90); w = np.sin(t * .8); return stay(turn(shift(p, hR=col(0, 0, .05 * k * w), hip=col(0, 0, .012 * k * w)), ax=roll(3 * k * np.sin(t * .8 + 1)), head=yaw(8 * k * np.sin(t * 2 * np.pi / 60))), AT, 1 - bump(n, 6, 14, 100, 112)), {}
# ------------------------------------------------ the great flood
_aw = Cl['awe'][0]; Cl['awe'] = (lambda: (stay(_aw()[0], AT), {}), *Cl['awe'][1:])
@clip('panic', True)
def _():
    m = 17; q, v, u = go(RUN(hp=20, cp=48, hip=(.10, 0, -.21), head=(0, 4, 0), jaw=40, hL=(.34, .08, -.46)), m, 5.6, .32, .28, .10, .24, (5, -7), strike=-4, off=56); q = tread(q, u, 2 * np.pi * .16, .03, .06, 12, 7, 1.1); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 14, 22, 40, 50); return turn(p, body=yaw(18 * k), head=yaw(48 * k)), dict(speed=v)
@clip('brace', True)
def _():   # both hands on the staff, head down behind it
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(.04, 0, -.38), hp=16, cy=0, cp=36, head=(0, 28, 0), nk=(0, 34, 0), jaw=10, hR=(.38, .02, .20), eR=(-.2, -1, 0), ax=(.10, 0, .99), hL=(.42, -.22, .06), eL=(-.2, 1, -.2), sh=((.2, -.9, .3), (.3, .2, .9)), fL=(.36, .40, 0, 14, 0), fR=(-.30, -.44, 0, -26, 20)), n); return stay(turn(shift(p, hip=col(t(.007, 1), t(.007, 2), t(.004, 3)), mis=col(np.abs(t(8, 6)), 0, 0)), body=pitch(t(1.6, 7)), head=roll(t(4, 8))), (.42, -.24)), {}
for _n in ('attack5', 'attack6'): Cl.pop(_n)
if __name__ == '__main__': write(sys.argv[1:])
