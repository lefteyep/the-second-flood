"""All movements of Haldor Deepcall, the blind horn blower of the Tideshell.  FIG=haldor python haldor.py [name ...] -> out/haldor.json + .bin
Old, heavy, calm. The great horn stands in his right hand (itemR), the barbed blade in his left (itemL): he cuts with the left while the horn's weight swings against it.
blow(p, on): where on is 1 the mouthpiece sits on his lips (socket MUND, a point fixed to the head) with the horn tilted TIEF degrees lower than in the rest pose, and goes with the head, so he aims it by bowing or lifting his whole trunk.
ax = (horn upwards, knuckles), sh = (blade towards the tip, cutting edge). World directions, he looks along +X."""
import sys
import umotion
from base import *
from robes import robes, ein
UPH = .88
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: k[a] = (w(k[a][0]), w(k[a][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def keys(n, *kv): t = [a for a, _ in kv]; return PchipInterpolator(t, [b for _, b in kv])(np.clip(np.arange(n), t[0], t[-1]))
BL = nrm(V(*FIG['blade'])); FACE = nrm(V(*FIG['edge'])); MUND = V(45 * .0029, -16.7 * .0029, (902 - 282.5) * .0029); TIEF = 10; KIPP = Ro.from_euler('Y', TIEF, degrees=True).as_matrix(); SITZ = MUND + KIPP @ (H('itemR') - MUND); O_ = SITZ - H('head')      # SITZ: horn grip while blowing, in the rest pose of the head
def mouth(R, T, p, loop, weight):      # horn and fist follow the head while he blows
    if 'on' not in p: return
    n = len(R); w = np.broadcast_to(np.asarray(p['on'], float), n)[:, None]; i, h, d = I('itemR'), I('handR'), I('head'); a = Ro.from_matrix(R[:, i]); q = (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(R[:, d] @ KIPP)).as_rotvec() * w)).as_matrix(); t = T[:, i] * (1 - w) + (T[:, d] + ein(R[:, d], O_)) * w
    R[:, i] = R[:, h] = R[:, I('clawR')] = q; T[:, i] = t; T[:, h] = T[:, I('clawR')] = t + ein(q, H('handR') - H('itemR'))
umotion.EXTRA += [mouth, robes]
def bare(f):
    def g(*a, **k):
        h = umotion.EXTRA[:]; umotion.EXTRA[:] = []
        try: return f(*a, **k)
        finally: umotion.EXTRA[:] = h
    return g
settle = bare(umotion.settle)
@bare
def blow(p, on, loop=False, its=4):
    """brings the right hand to where the horn meets the mouth"""
    n = len(p['hip']); on = np.broadcast_to(np.asarray(on, float), n); ax0 = Ro.from_quat(p['ax']); p = {**p, '_fit': 1}
    for _ in range(its):
        M = solve(p, loop); d, i = I('head'), I('itemR'); Rd = M[:, d, :, :3]; w = on[:, None]; z = Ro.from_matrix(Rd @ KIPP @ AX0); p['ax'] = (ax0 * Ro.from_rotvec((ax0.inv() * z).as_rotvec() * w)).as_quat()
        want = ein(Rd, SITZ) + M[:, d, :, 3]; now = ein(M[:, i, :, :3], H('itemR')) + M[:, i, :, 3]; p = shift(p, hR=Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True).inv().apply((want - now) * w))
    return {**p, 'on': on}
ST = dict(fL=(.07, .20, 0, 20, 0), fR=(-.03, -.21, 0, -24, 0)); WD = dict(fL=(.30, .22, 0, 8, 0), fR=(-.26, -.25, 0, -46, 0)); BK = dict(fL=(.22, .22, 0, 10, 0), fR=(-.26, -.25, 0, -46, 0)); FW = dict(fL=(.52, .21, 0, 6, 0), fR=(-.26, -.25, 0, -42, 44))
ER, EL_ = (-.4, -1, -.7), (-.4, 1, -.3)
RL = dict(hR=(.25, -.09, -.13), eR=ER, ax=((-.05, -.26, .96), (.95, .25, .10)))      # horn lowered from the mouth, before the right shoulder
N1 = B(hip=(.0, .010, -.012), hr=1, cp=1, cr=-1, head=(0, 3, 0), nk=(0, 3, 0), **RL, hL=(.03, .16, -.545), eL=(-.6, 1, .1), sh=((.42, .06, -.90), (.90, 0, .42)), **ST)
G1 = B(hip=(-.02, 0, -.10), hy=-18, hp=3, cy=-22, cp=6, cr=1, head=(0, 3, 0), nk=(-9, 4, 0), hR=(.12, -.17, -.10), eR=(-.5, -1, -.6), ax=((-.26, -.30, .92), (.93, .10, .28)), hL=(.36, .06, -.24), eL=EL_, sh=((.80, -.16, .56), (.54, 0, -.80)), **WD)
G2 = lambda **q: G1(**{**dict(hip=(.0, 0, -.14), cp=11, hL=(.32, .12, -.34), sh=((.90, -.10, .22), (.2, 0, -.95))), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.03, 0, -.09), cy=-30, hL=(.26, .10, -.06), sh=((.30, -.20, .93), (.93, 0, -.25))), **q})
def breath(p0, n, seed, s=1.):
    L = lambda a, i: noise(n, a * s, seed * 41 + i, (1, 2)); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 68))); p = hold(p0, n)
    p = shift(p, hip=col(L(.005, 1), .010 * s * np.sin(u) + L(.003, 2), .005 * b), hR=col(L(.003, 3), 0, .006 * b), hL=col(L(.004, 8), 0, .006 * b)); return turn(p, hipR=roll(.9 * s * np.sin(u)), body=pitch(-1.8 * b) * roll(-1.2 * s * np.sin(u - .4)) * yaw(L(1.2, 5)), head=yaw(L(3, 6)) * pitch(L(1., 7) + 1. * b) * roll(1. * s * np.sin(u - .9)))
@clip('idle', True)
def _(): return breath(N1(), 137, 1), {}
@clip('idle2', True)
def _():   # sets the horn to his lips and gives one low call over the water
    n = 161; k = bump(n, 22, 48, 112, 138); u = np.arange(n); p = turn(breath(N1(), n, 2, .8), body=pitch(-5 * k), head=pitch(-6 * k)); return blow(shift(p, hip=col(0, 0, .004 * k * np.sin(u * .4))), k, True), {}
@clip('idle3', True)
def _():   # the blind man listens: head tilted, first to one side, then to the other
    n = 151; y = curve(n, (0, 0), (20, 0), (46, 34), (70, 34), (104, -30), (126, -30), (148, 0), (150, 0)); return turn(breath(N1(hip=(0, -.012, -.014), hr=-1, cr=1), n, 3, .8), body=yaw(.25 * y), head=yaw(.8 * y) * roll(-.35 * y) * pitch(4 * np.abs(y) / 34)), {}
@clip('ready', True)
def _(): return breath(G1(), 101, 4, .8), {}
@clip('ready2', True)
def _(): return breath(G2(), 111, 5, 1.), {}
@clip('ready3', True)
def _(): n = 121; u = np.arange(n) / (n - 1) * 2 * np.pi; return turn(shift(breath(G3(), n, 6, .5), hip=col(.035 * np.sin(u), 0, -.012 * np.cos(2 * u))), sh=pitch(7 * np.sin(u - .7)) * roll(4 * np.sin(2 * u))), {}
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.010 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), 0, .25 * armR * np.cos(2 * u + .7)), hL=col(armL * np.cos(u - .15), -.12 * armL * np.cos(u), .30 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.2 * tw * np.cos(u - .25)) * roll(-.5 * rl * np.cos(u - a - .4)) * pitch(1.6 * np.cos(2 * u + .7)), head=yaw(-.9 * tw * np.cos(u - .4)) * roll(.4 * rl * np.cos(u - a - .8)) * pitch(1.4 * np.cos(2 * u + 1.7)))
@clip('walk', True)
def _(): v = 1.35; p, v, u = go(N1(hip=(.02, 0, -.035), hp=2, cp=3, hL=(.05, .16, -.53)), 37, v, .63, .09, .03, .125, (8, -10), strike=-15, off=44); return {**tread(p, u, 2 * np.pi * .315, .028, .020, 6, 5, .02, .15), 'v': v}, dict(speed=v)
@clip('walk2', True)
def _(): v = 1.3; p, v, u = go(G1(hip=(.02, 0, -.10), hy=-8, hr=0, cy=-14, cp=9), 37, v, .65, .08, .03, .15, (10, -14), strike=-10, off=36); return {**tread(p, u, 2 * np.pi * .325, .026, .013, 4, 3, .02, .03), 'v': v}, dict(speed=v)
@clip('run', True)
def _():   # horn held close, the blade trails back
    v = 4.7; p, v, u = go(P(hip=(.07, 0, -.06), hp=8, cy=8, cp=14, head=(0, 1, 0), nk=(0, 6, 0), hR=(.22, -.08, -.14), eR=ER, ax=((-.20, -.30, .93), (.95, .15, .2)), hL=(-.10, .24, -.46), eL=(-1, .6, .1), sh=((-.55, .35, -.55), (.4, .3, -.8))), 24, v, .33, .23, .05, .13, (6, -8), strike=-6, off=58); return {**tread(p, u, 2 * np.pi * .165, .022, .042, 8, 5, .03, .07), 'v': v}, dict(speed=v)
@clip('run2', True)
def _():   # blade levelled ahead
    v = 4.7; p, v, u = go(P(hip=(.08, 0, -.08), hy=-6, hp=10, cy=-18, cp=18, head=(0, 1, 0), nk=(-6, 9, 0), hR=(.10, -.16, -.14), eR=ER, ax=((-.34, -.30, .89), (.92, .1, .35)), hL=(.42, .04, -.18), eL=EL_, sh=((.90, -.10, .40), (.4, 0, -.9))), 24, v, .33, .23, .05, .13, (6, -8), strike=-6, off=58); return {**tread(p, u, 2 * np.pi * .165, .022, .038, 6, 5, .03, .03), 'v': v}, dict(speed=v)
# ------------------------------------------------ blows
def heavy(p, i, a=1.): return thud(p, i, .018 * a, .045 * a)
def go_in(p, a, b, back, n, h=.08): return step(step(p, 'L', a, b, h), 'L', back, n - 3, .05)
HB = dict(hR=(.10, -.20, -.10), eR=(-.6, -1, -.5), ax=((-.34, -.38, .86), (.90, 0, .36)))      # horn swung out as counterweight
HF = dict(hR=(.20, -.12, -.10), eR=(-.5, -1, -.6), ax=((-.12, -.34, .93), (.95, .1, .15)))
@clip('attack')
def _():   # chop from above, across to his right knee
    n = 46; s = G1(); w = P(hip=(-.06, 0, -.04), hy=10, hp=-3, cy=26, cp=-8, cr=-5, head=(0, 2, 0), nk=(10, -3, 0), **HF, hL=(-.02, .18, .30), eL=(-.5, 1, .1), sh=((-.55, .10, .83), (.83, 0, .55)), **BK); m = P(hip=(.10, 0, -.12), hy=-10, hp=6, cy=-14, cp=12, head=(0, 5, 0), **HB, hL=(.48, -.02, .04), eL=(-.2, 1, -.2), sh=((.92, -.08, .38), (.38, 0, -.92)), **FW); e = P(hip=(.14, 0, -.23), hy=-26, hp=10, cy=-46, cp=24, cr=4, head=(-6, 8, 0), nk=(-24, 14, 0), **HB, hL=(.30, -.30, -.36), eL=(.1, 1, -.1), sh=((.50, -.66, -.56), (-.5, 0, -.8)), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (16, m), (20, e), (26, e), (n - 1, s), lead=.8); return heavy(go_in(p, 11, 16, 32, n), 18, .8), dict(hit=17 / (n - 1))
@clip('attack2')
def _():   # backhand from his right side outwards
    n = 46; s = G1(); w = P(hip=(-.05, 0, -.12), hy=-36, hp=4, cy=-60, cp=8, cr=4, head=(-8, 3, 0), nk=(-32, 5, 0), hR=(.02, -.20, -.12), eR=(-.8, -1, -.4), ax=((-.36, -.30, .88), (.8, -.4, .2)), hL=(.20, -.38, -.06), eL=(.5, .8, -.3), sh=((-.30, -.92, .25), (.92, -.30, 0)), **BK); m = P(hip=(.10, 0, -.16), hy=-8, hp=5, cy=-6, cp=11, head=(0, 5, 0), **HF, hL=(.50, .02, -.12), eL=(-.2, 1, -.3), sh=((.99, .0, .1), (0, 1, 0)), **FW); e = P(hip=(.08, .02, -.15), hy=20, hp=4, cy=40, cp=8, cr=-4, head=(12, 4, 0), nk=(24, 5, 0), **HF, hL=(.10, .52, .02), eL=(-.8, .4, -.5), sh=((-.10, .95, .30), (-.95, -.10, 0)), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (27, e), (n - 1, s), lead=.8); return go_in(p, 11, 16, 32, n), dict(hit=17 / (n - 1))
@clip('attack3')
def _():   # wide cut from the left
    n = 46; s = G1(); w = P(hip=(-.05, .02, -.12), hy=16, hp=4, cy=42, cp=6, cr=-4, head=(8, 4, 0), nk=(22, 4, 0), **HF, hL=(-.12, .46, .0), eL=(-1, .5, -.2), sh=((-.62, .74, .26), (.76, .64, 0)), **BK); m = P(hip=(.10, 0, -.17), hy=-8, hp=6, cy=-8, cp=13, head=(0, 5, 0), **HB, hL=(.50, .06, -.16), eL=(-.2, 1, -.3), sh=((.99, .02, .06), (0, -1, 0)), **FW); e = P(hip=(.06, -.02, -.17), hy=-36, hp=5, cy=-58, cp=9, cr=5, head=(-8, 4, 0), nk=(-30, 5, 0), **HB, hL=(.20, -.36, -.14), eL=(.3, .9, -.3), sh=((.05, -.97, .20), (-.97, -.05, 0)), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, m), (22, e), (27, e), (n - 1, s), lead=.8); return go_in(p, 11, 16, 32, n), dict(hit=17 / (n - 1))
@clip('attack4')
def _():   # long thrust
    n = 44; s = G2(); w = P(hip=(-.12, 0, -.13), hy=14, hp=2, cy=34, cp=4, head=(0, 3, 0), nk=(16, 3, 0), **HF, hL=(-.16, .16, -.26), eL=(-1, .7, .0), sh=((.99, -.06, .08), (0, 0, -1)), **BK); e = P(hip=(.24, 0, -.20), hy=-20, hp=10, cy=-34, cp=18, head=(0, 4, 0), nk=(-16, 11, 0), **HB, hL=(.60, -.02, -.02), eL=(-.2, 1, -.4), sh=((.99, -.03, .02), (0, 0, -1)), **FW)
    p = seq(n, (0, s), (9, w), (12, w), (17, e), (22, e), (n - 1, s), lead=.8); return go_in(p, 11, 16, 30, n), dict(hit=17 / (n - 1))
@clip('attack5')
def _():   # swings the heavy horn down like a club
    n = 48; s = G1(); w = P(hip=(-.07, 0, -.04), hy=-30, hp=-3, cy=-44, cp=-8, cr=5, head=(0, 2, 0), nk=(-20, -3, 0), hR=(-.02, -.16, .16), eR=(-.7, -1, .1), ax=((-.70, -.30, .64), (.70, 0, .70)), hL=(.34, .20, -.26), eL=EL_, sh=((.80, .20, .56), (.54, 0, -.80)), **BK); e = P(hip=(.17, 0, -.22), hy=14, hp=11, cy=24, cp=24, cr=-3, head=(0, 8, 0), nk=(10, 14, 0), hR=(.50, .06, -.04), eR=(-.3, -1, -.2), ax=((.93, .04, .30), (.28, 0, -.95)), hL=(-.08, .34, -.40), eL=(-1, .6, .1), sh=((-.3, .5, -.7), (.5, .3, -.6)), fL=(.50, .22, 0, 6, 0), fR=(-.20, -.24, 0, -36, 40))
    p = seq(n, (0, s), (10, w), (13, w), (18, e), (24, e), (n - 1, s), lead=.8); return heavy(go_in(p, 12, 17, 34, n), 19, 1.5), dict(hit=18 / (n - 1))
# ------------------------------------------------ spells: all with the horn
SPR = dict(hL=(.02, .40, -.34), eL=(-.8, .7, 0), sh=((.30, .62, -.72), (.8, .1, .4)))
def quake(p, k, a, seed): n = len(k); return turn(shift(p, hip=col(tremble(n, .004 * a, seed) * k, 0, tremble(n, .003 * a, seed + 1) * k)), body=pitch(tremble(n, .5 * a, seed + 2) * k), head=roll(tremble(n, .5 * a, seed + 3) * k))
@clip('cast')
def _():   # Q, horn blast in a cone: draws breath, then bows and throws the sound forward out of the horn
    n = 66; s = G1(); w = P(hip=(-.07, 0, -.05), hy=-6, hp=-6, cy=-8, cp=-17, head=(0, -14, 0), nk=(-4, -15, 0), **RL, **SPR, fL=(.24, .23, 0, 10, 0), fR=(-.26, -.25, 0, -44, 0)); e = P(hip=(.10, 0, -.24), hy=0, hp=16, cy=0, cp=34, head=(0, 34, 0), nk=(0, 34, 0), **RL, hL=(-.20, .40, -.26), eL=(-.9, .6, .3), sh=((-.40, .70, -.50), (.4, .5, .3)), fL=(.44, .24, 0, 8, 0), fR=(-.30, -.26, 0, -44, 20))
    p = seq(n, (0, s), (8, w), (10, w), (14, e), (42, e), (n - 1, s), lead=.4); k = bump(n, 12, 15, 38, 46); p = step(step(quake(p, k, 1.6, 3), 'L', 9, 14, .10), 'L', 50, 62, .05); return {**blow(p, bump(n, 1, 8, 44, 56)), 'lift': .25 * k}, dict(hit=13 / (n - 1), hold=42 / (n - 1))
@clip('castw')
def _():   # W, spring tide: lifts the horn to the sky and turns with the call from one side to the other, the water answers all round
    n = 78; s = G1(); w = P(hip=(.0, 0, -.16), hp=6, cp=13, head=(0, 12, 0), nk=(0, 12, 0), **RL, hL=(.18, .20, -.42), eL=(-.6, 1, 0), sh=((.4, .2, -.88), (.88, 0, .4)), fL=(.14, .27, 0, 20, 0), fR=(-.14, -.28, 0, -34, 0)); u = lambda y: P(hip=(.0, 0, -.03), hy=.3 * y, hp=-4, cy=y, cp=-12, head=(y, -12, 0), nk=(y, -13, 0), **{**RL, 'ax': ((-.05, -.26, .96), (.95, .25, .10))}, hL=(.06, .50, .04), eL=(-.6, .6, -.5), sh=((.10, .80, .58), (.5, .4, -.6)), fL=(.14, .27, 0, 20, 0), fR=(-.14, -.28, 0, -34, 0))
    p = seq(n, (0, s), (7, w), (8, w), (13, u(-22)), (30, u(0)), (48, u(24)), (54, u(20)), (n - 1, s), lead=.4); k = bump(n, 11, 15, 46, 56); return {**blow(quake(p, k, 1.2, 13), bump(n, 1, 7, 54, 66)), 'lift': .6 * k}, dict(hit=11 / (n - 1), hold=54 / (n - 1))
@clip('ult')
def _():   # R, three waves: points the blade at the enemy, then three blasts, each throws his whole weight forward ('waves' = picture shares)
    n = 124; s = G1(); LG = dict(fL=(.42, .25, 0, 8, 0), fR=(-.32, -.27, 0, -46, 0)); PT = dict(hL=(.54, .10, .02), eL=(-.3, 1, -.4), sh=((.97, -.04, .22), (.2, 0, -.97))); w = P(hip=(-.14, 0, -.08), hy=-10, hp=-7, cy=-14, cp=-19, head=(0, -16, 0), nk=(-7, -17, 0), **RL, **PT, **LG); e = P(hip=(.10, 0, -.23), hy=-4, hp=13, cy=-6, cp=28, head=(0, 26, 0), nk=(-3, 27, 0), **RL, **PT, **LG)
    p = seq(n, (0, s), (11, w), (14, w), (18, e), (29, e), (36, w), (38, w), (42, e), (53, e), (60, w), (62, w), (66, e), (94, e), (n - 1, s), lead=.4); k = np.maximum.reduce([bump(n, 16, 19, 28, 33), bump(n, 40, 43, 52, 57), 1.3 * bump(n, 64, 67, 88, 98)]); p = step(step(quake(p, k, 1.7, 23), 'L', 4, 11, .09), 'L', 104, 118, .06); return {**blow(p, bump(n, 1, 9, 97, 110)), 'lift': .5 * np.clip(k, 0, 1)}, dict(hit=17 / (n - 1), hold=94 / (n - 1), wave2=41 / (n - 1), wave3=65 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 14, (-.022, .006, -.012), -6, -5, 2, -7, jaw=5), {}
@clip('hit2')
def _(): return jolt(G1(), 14, (-.010, -.024, -.014), 6, 4, -4, 8, jaw=5), {}
@clip('hithard')
def _():
    n = 30; F = dict(fL=(.16, .22, 0, 10, 0), fR=(-.46, -.26, 0, -46, 10)); b = G1(hip=(-.16, .0, -.12), cy=-36, cp=-7, cr=6, head=(-12, -9, 7), nk=(-24, -7, 5), jaw=9, hL=(.24, .20, -.16), **F); g = G1(hip=(-.13, .0, -.21), cp=18, head=(2, 9, -2), **F); return step(step(step(seq(n, (0, G1()), (5, b), (9, b), (17, g), (21, g), (n - 1, G1()), lead=.4), 'R', 0, 6, .06), 'R', 20, 27, .05), 'L', 1, 8, .05), {}
@clip('block1')
def _(): return guard(G1(), P(hip=(-.05, 0, -.16), hy=-10, hp=2, cy=-14, cp=2, head=(0, 7, 0), nk=(-4, 5, 0), **HB, hL=(.40, -.04, .12), eL=(-.1, 1, -.4), sh=((.20, -.88, .42), (.9, .2, .1)), **WD), 16, 11, -.03, -2, -3), {}      # blade across before the brow
@clip('block2')
def _(): return guard(G1(), P(hip=(-.05, .02, -.13), hy=8, hp=3, cy=22, cp=7, cr=-2, head=(0, 7, 0), nk=(10, 5, 0), hR=(.38, .02, -.04), eR=(-.3, -1, -.4), ax=((.18, .10, .97), (.97, 0, -.18)), hL=(.12, .24, -.34), eL=(-.6, 1, 0), sh=((.7, .3, .5), (.5, 0, -.8)), **WD), 16, 11, -.03, 4, -2), {}      # behind the thick horn
# ------------------------------------------------ dying
@clip('death', land=46 / FPS)
def _():   # knee, both knees, then forward over the horn arm
    n = 82; a = P(hip=(.0, .0, -.22), hy=-6, hp=2, cy=-8, cp=18, head=(0, 22, 4), nk=(0, 14, 0), jaw=8, hR=(.26, -.16, -.30), eR=(-.5, -1, -.2), ax=((.10, -.50, .85), (.95, .2, 0)), hL=(.20, .20, -.44), eL=(-.5, 1, .1), sh=((.5, .2, -.8), (.8, 0, .5)), fL=(.18, .21, 0, 14, 0), fR=(-.18, -.23, 0, -18, 30)); b = P(hip=(.02, .0, -.58), hy=-4, cy=-4, cp=24, cr=4, head=(-6, 34, 8), nk=(0, 24, 4), hR=(.34, -.24, -.40), eR=(-.4, -1, .1), ax=((.60, -.60, .40), (.7, .6, -.2)), hL=(.26, .24, -.44), eL=(-.4, 1, .1), sh=((.8, .3, -.4), (.4, 0, .8)), fL=(-.34, .19, .05, 8, 78), fR=(-.38, -.21, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(.16, -.42, .32), eR=(0, -1, .3), ax=((.70, -.70, 0), (.7, .7, 0)), hL=(.10, .40, .24), eL=(0, 1, .2), sh=((.85, .50, 0), (.5, -.85, 0)), fL=(-.56, .21, .06, 14, 80), fR=(-.60, -.22, .06, -16, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (12, a), (17, a), (28, b), (34, b), (46, {**g, 'hdR': f['hdR']}), (53, g), (n - 1, g), lead=.4); return heavy(p, 47, .8), {}
@clip('death2', land=28 / FPS)
def _():   # thrown on his back
    n = 72; a = P(hip=(-.16, 0, -.04), hy=-8, hp=-13, cy=-12, cp=-28, cr=5, head=(-4, -28, 6), nk=(-6, -26, 2), jaw=14, hR=(.10, -.34, -.02), eR=(-.3, -1, -.2), ax=((-.1, -.70, .70), (.95, 0, .1)), hL=(.34, .30, .16), eL=(-.2, 1, -.4), sh=((.6, .2, .76), (.76, 0, -.6)), fL=(.26, .21, .12, 10, 0), fR=(-.26, -.25, 0, -30, 20)); f = pose(hip=(-.62, .04, -.90), hy=4, hp=-84, cy=6, cp=-86, cr=-4, head=(26, -80, -20), nk=(12, -84, -10), jaw=8, cf=1, hR=(.10, -.44, .06), eR=(0, -1, .3), ax=((-.50, -.86, 0), (.6, -.4, .6)), hL=(.10, .46, .08), eL=(0, 1, .3), sh=((.30, .95, 0), (.95, -.30, 0)), fL=(.04, .27, .05, 34, -30), fR=(.10, -.23, .05, -26, -40)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (8, a), (12, a), (28, {**g, 'hdR': f['hdR']}), (35, g), (n - 1, g), lead=.3); return shift(p, hip=col(0, 0, .03 * bump(n, 28, 31, 31, 37))), {}
@clip('death3', land=33 / FPS)
def _():   # turns and falls on his left side
    n = 76; a = P(hip=(.0, .03, -.12), hy=-4, hp=4, cy=20, cp=14, cr=-12, head=(40, 8, -14), nk=(30, 8, -10), jaw=12, hR=(.30, .0, -.20), eR=(-.3, -1, -.3), ax=((.30, .30, .90), (.9, 0, -.3)), hL=(-.04, .30, -.44), eL=(-1, .5, 0), sh=((-.4, .5, -.76), (.8, 0, -.4)), fL=(.20, .23, 0, 24, 0), fR=(-.16, -.23, .03, -10, 40)); f = pose(hip=(.04, .30, -.88), hy=40, hp=6, hr=-82, cy=36, cp=4, cr=-84, head=(52, 0, -90), nk=(44, 2, -86), jaw=8, cf=1, hR=(.44, .0, .06), eR=(-.2, -.3, .9), ax=((.80, .60, 0), (.5, -.8, 0)), hL=(.40, .10, .10), eL=(-.2, .2, -1), sh=((.40, .90, 0), (.9, -.4, 0)), fL=(.34, .17, .05, 40, 40), fR=(.22, -.08, .10, 30, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (10, a), (15, a), (33, {**g, 'hdR': f['hdR']}), (40, g), (n - 1, g), lead=.5); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # blade to the sky, and one long call
    n = 141; r = N1(); i = P(hip=(.0, 0, -.06), hp=3, cp=8, head=(0, 8, 0), nk=(0, 8, 0), **RL, hL=(.16, .28, -.36), eL=(-.6, 1, 0), sh=((.6, .3, -.3), (.4, 0, .9)), **ST); u = P(hip=(.0, 0, .0), hp=-3, cp=-9, head=(0, -9, 0), nk=(0, -10, 0), **RL, hL=(.06, .20, .46), eL=(-.2, 1, -.2), sh=((.10, .16, .98), (.98, 0, -.1)), **ST)
    p = seq(n, (0, r), (6, r), (20, i), (34, u), (92, u), (112, i), (130, r), (n - 1, r), lead=.8); k = bump(n, 34, 42, 82, 94); t = np.arange(n); return {**blow(turn(quake(p, k, .8, 33), body=yaw(7 * k * np.sin(t * .11))), bump(n, 8, 24, 96, 116), True), 'lift': .2 * k}, {}
@clip('victory2', True)
def _():   # lowers horn and blade, bows his blind head to the fallen
    n = 141; k = bump(n, 14, 36, 100, 126); p = breath(N1(), n, 9, .8); q = breath(N1(cp=10, head=(0, 24, 0), nk=(0, 17, 0), hR=(.27, -.10, -.24), hL=(.22, -.02, -.34), eL=(-.4, 1, -.2), sh=((.55, -.30, -.78), (.8, 0, .55))), n, 9, .8); return blend(p, q, k), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 26, 38, 78, 94); return turn(shift(breath(N1(hip=(-.02, 0, -.01), cp=-6, head=(0, -17, 0), nk=(0, -12, 0), jaw=5), n, 41, .7), hip=col(-.02 * k, 0, -.02 * k)), body=pitch(-3 * k)), {}
@clip('panic', True)
def _():
    m = 23; q, v, u = go(P(hip=(.09, 0, -.06), hp=11, cy=-6, cp=18, head=(0, -2, 0), nk=(0, 8, 0), jaw=9, hR=(.20, -.10, -.18), eR=ER, ax=((-.30, -.36, .88), (.93, 0, .3)), hL=(.10, .22, -.36), eL=(-1, .6, .1), sh=((.5, .3, -.6), (.6, 0, .6))), m, 5.3, .30, .26, .05, .13, (6, -8), strike=-4, off=62); q = tread(q, u, 2 * np.pi * .15, .022, .045, 11, 6, .05, .22); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 22, 40, 52); return {**turn(p, body=yaw(18 * k), head=yaw(44 * k)), 'v': v}, dict(speed=v)
@clip('brace', True)
def _():   # kneels, arm round the horn, the blade driven into the ground
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.06, 0, -.46), hp=10, cp=26, head=(0, 28, 0), nk=(0, 28, 0), hR=(.26, .0, -.16), eR=(-.3, -1, -.4), ax=((.05, -.12, .99), (.99, .1, 0)), hL=(.40, .10, -.36), eL=(-.3, 1, .1), sh=((.45, .05, -.89), (.89, 0, .45)), fL=(.28, .24, 0, 10, 0), fR=(-.42, -.24, .02, -10, 62)), n); return {**turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3))), body=pitch(t(1., 7)), head=roll(t(1.6, 8))), 'v': 2.5}, {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.16, -.34, .02), eR=(-.5, -1, -.2), ax=((.1, -.6, .8), (.9, .1, 0)), hL=(.12, .46, .06), eL=(-.5, 1, -.2), sh=((.5, .7, .3), (.5, 0, -.8)), jaw=10, fL=(.10, .23, .30, 8, 30), fR=(-.10, -.25, .32, -16, 32))
@clip('swept', True)
def _(): return {**loose(LO, 61, 2), 'lift': .8}, {}
@clip('swept2', True)
def _(): return {**loose(LO, 71, 6), 'lift': .8}, {}
def finish():
    """a dead man's horn comes to rest on the ground, turned about the grip"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); Q = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR'); P_ = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); g = H('itemR')
    for c in J['clips']:
        if not c['name'].startswith('death'): continue
        n = c['frames']; q = Q[c['start']:c['start'] + n, i]; R = P_.T @ q[:, :, :3].astype(float) @ P_; T = q[:, :, 3] @ P_ + np.einsum('nij,j->ni', R, g); d = R[-1] @ BL; s = np.clip((.16 - T[-1, 2]) / (UPH - .3), -.95, .95); d = nrm(d * V(1, 1, 0)) * np.sqrt(1 - s * s) + Z * s; e = R[-1] @ FACE
        E = (frame(d, e) @ frame(BL, FACE).T); a = Ro.from_matrix(R); m = round(c['land'] * J['fps']); w = ease(np.clip((np.arange(n) - m + 14) / 16, 0, 1)); R = (a * Ro.from_rotvec((a.inv() * Ro.from_matrix(np.broadcast_to(E, R.shape))).as_rotvec() * w[:, None])).as_matrix(); q[:, :, :3] = P_ @ R @ P_.T; q[:, :, 3] = (T - np.einsum('nij,j->ni', R, g)) @ P_.T
    Q.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
