"""All movements of Varga (Dunefang).  FIG=varga python varga.py [name ...] -> out/varga.json + .bin
An old she-wolf who has all the time in the world: low, still, limping a little, the net drags behind her. The spear is held in the middle of the shaft; she never hews, she thrusts, hooks and drags. The net has its own chain of joints and lies on the ground by itself.
ax = (where the point goes, where the ground EDGE looks); the barbs are opposite the edge."""
import sys
import hyk
from hyk import *
import umotion
KEEP = ('hit1', 'hit2', 'death', 'death2', 'death3', 'swept', 'swept2', 'awe', 'panic', 'brace')
for k in list(umotion.C):
    if k not in KEEP: umotion.C.pop(k)
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if 'ax' in k: d, e = (nrm(V(*x)) for x in k['ax']); e = nrm(e - d * (e @ d)); k['ax'] = (w(d), w(e))
    if 'sh' in k: k['sh'] = (w(k['sh'][0]), w(k['sh'][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
CLAW = ((.80, -.15, .35), (.2, 0, 1)); HANGC = ((.45, .05, -.9), (.9, 0, .4)); OPEN = ((.6, .4, .6), (-.6, 0, .6)); BACKC = ((-.5, .5, -.6), (.6, 0, -.5))
UPR = ((.10, -.08, .99), (1, -.2, 0)); LEVEL = ((.96, -.12, -.10), (0, -.3, -1))
ST = dict(fL=(.26, .28, 0, 12, 0), fR=(-.26, -.32, 0, -30, 8)); LF = dict(fL=(.54, .26, 0, 4, 0), fR=(-.30, -.32, 0, -30, 36))
# at ease as on the sheet: leaning on the upright spear, back bent, head low before the shoulders
R1 = B(hip=(-.02, .0, -.03), hy=-4, hp=5, hr=2, cy=-8, cp=20, cr=2, head=(2, 6, 0), nk=(0, 14, 0), jaw=8, hR=(.36, -.16, -.44), eR=(-.7, -1, -.1), ax=UPR, hL=(.02, .20, -.50), eL=(-1, .8, 0), sh=HANGC, fL=(-.14, .28, 0, 16, 0), fR=(.20, -.28, 0, -14, 0))
R2 = lambda **q: R1(**{**dict(hip=(-.01, -.03, -.05), hy=4, hr=-2, cy=2, cp=23, cr=-2, head=(6, 8, 2), hL=(.08, .20, -.48)), **q}); R3 = lambda **q: R1(**{**dict(hip=(-.03, .02, -.02), cy=-4, cp=17, head=(-2, 4, 0)), **q})
# on guard: side on, spear level beside the hip with its point at the enemy's belly, left claw spread before her
G1 = B(hip=(.0, .0, -.16), hy=-18, hp=8, hr=0, cy=-30, cp=28, cr=2, head=(0, 8, -2), nk=(-12, 18, 0), jaw=16, hR=(.10, -.26, -.34), eR=(-1, -.7, .3), ax=((.90, -.22, .22), (.1, -.3, -1)), hL=(.40, .14, -.24), eL=(-.4, 1, -.4), sh=CLAW, **ST)
G2 = lambda **q: G1(**{**dict(hip=(.03, .02, -.20), cy=-22, cp=33, head=(-2, 10, 4), hR=(.18, -.24, -.38), ax=((.90, .20, .16), (.1, -.3, -1)), hL=(.34, .20, -.32), jaw=22), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.02, -.02, -.13), cy=-40, cp=22, head=(2, 6, -5), nk=(-20, 14, 0), hR=(-.04, -.30, .16), eR=(-.5, -1, .1), ax=((.92, -.16, -.10), (.1, -.4, -1)), hL=(.44, .14, -.18)), **q})      # overhand, spear beside the ear
def prowl(p0, n, seed, s=1.):
    """slow rattling breath, the nose works, the head tilts to bring the good right eye round, the weight creeps off the bad leg"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 23 + i, f); K = lambda a, i, e=34: ticks(n, a * s, seed * 29 + i, e); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 42))); p = hold(p0, n)
    p = shift(p, hip=col(L(.010, 1), L(.016, 2), L(.005, 3) + .008 * b), hR=col(L(.008, 4), L(.008, 5), .005 * b), hL=col(L(.014, 6), L(.014, 7), .009 * b), mis=col(3.5 + 3.5 * b, 0, 0))
    return turn(p, hipR=roll(L(1.6, 8)), body=yaw(L(1.8, 9)) * pitch(L(.8, 10) - 2.2 * b) * roll(L(1.4, 11)), head=yaw(5 * s + K(6, 12)) * pitch(L(1.2, 13) + 1.6 * b) * roll(K(4.5, 14, 41)), ax=pitch(L(1.2, 15)) * yaw(L(1.2, 16)), sh=pitch(L(6, 17)))
RUN = B(hip=(.06, 0, -.16), hy=0, hp=18, hr=0, cy=-4, cp=48, cr=0, head=(0, 6, 0), nk=(0, 28, 0), jaw=18, hR=(-.02, -.30, -.30), eR=(-1, -.8, .3), ax=((.90, -.30, .10), (.1, -.3, -1)), hL=(.24, .18, -.44), eL=(-1, .8, 0), sh=((.6, 0, -.8), (.8, 0, .6)))
for k, v in dict(R1=R1, R2=R2, R3=R3, G1=G1, G2=G2, G3=G3, RUN=RUN, mangy=prowl).items(): setattr(hyk, k, v)
@clip('idle', True)
def _(): return prowl(R1(), 127, 1), {}
@clip('idle2', True)
def _():   # smells blood: the muzzle goes up, sniffs, snaps round to the good side and locks on
    n = 141; k = bump(n, 14, 30, 92, 114); y = curve(n, (0, 0), (46, 0), (52, 28), (88, 28), (110, 0), (140, 0)); s = bump(n, 26, 32, 44, 48) * np.sin(np.arange(n) * 1.3); lo = bump(n, 48, 56, 90, 108); p = prowl(R2(), n, 2, .7); return turn(shift(p, hip=col(.03 * lo, 0, -.06 * lo), hL=col(.14 * lo, 0, .10 * lo)), body=yaw(.4 * y) * pitch(-10 * k + 18 * lo), head=yaw(y) * pitch(-30 * k + 30 * lo + 3 * s)), {}
@clip('idle3', True)
def _():   # lifts a fold of the net and tries whether the hooks are still sharp
    n = 131; r = R3(); a = R3(hip=(-.02, .01, -.05), cp=24, cy=10, head=(26, 18, -6), nk=(16, 16, -2), hL=(.24, .20, -.18), eL=(-.4, 1, -.2), sh=((.3, -.7, .5), (.8, 0, .5)), jaw=4); b = {**a, 'hL': a['hL'] + V(.06, -.04, .12)}
    p = seq(n, (0, r), (12, r), (32, a), (40, a), (56, b), (64, a), (80, b), (88, b), (112, r), (130, r), lead=.7); d = prowl(r, n, 3, .7); return shift(p, hip=d['hip'] - r['hip']), {}
@clip('ready', True)
def _(): return prowl(G1(), 91, 4), {}
@clip('ready2', True)
def _():   # the point draws slow circles, the claw beckons
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; return turn(shift(prowl(G2(), n, 5, .8), hR=col(0, .03 * np.sin(u), .03 * np.cos(u) - .03), hL=col(0, .04 * np.sin(2 * u), .04 * np.sin(2 * u + 1))), ax=yaw(7 * np.sin(u)) * pitch(5 * np.cos(u) - 5)), {}
@clip('ready3', True)
def _():   # circles her prey: sways from one paw to the other, the head stays where it is
    n = 97; u = np.arange(n) / (n - 1) * 2 * np.pi; p = shift(prowl(G3(), n, 6, .6), hip=col(.02 * np.sin(2 * u), .06 * np.sin(u), -.02 * np.cos(2 * u))); return turn(p, hipR=roll(-3 * np.sin(u)), body=roll(5 * np.sin(u - .3)) * yaw(4 * np.sin(u - .6)), head=roll(-4 * np.sin(u - .3))), {}
def limp(p, u): return turn(shift(p, hip=col(0, 0, -.018 * np.maximum(0, np.cos(u - 2.2)))), body=roll(2.5 * np.cos(u - 2.2)), head=pitch(3 * np.cos(u - 2.0)))
@clip('walk', True)
def _():   # the spear is her stick: it goes along with the left foot
    p, v, u = go(R1(hip=(.03, 0, -.10), hy=0, hp=9, hr=0, cy=-4, cp=30, cr=0, head=(0, 8, 0), nk=(0, 18, 0), jaw=12, hR=(.26, -.22, -.42), eR=(-.8, -1, 0), ax=((.40, -.24, .88), (1, 0, -.5))), 37, 1.45, .62, .11, .02, .16, (7, -9), strike=-5, off=38); return limp(tread(p, u, 2 * np.pi * .31, .035, .014, 8, 4, .5), u), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.03, 0, -.18), hy=0, hp=10, hr=0, cy=-14, cp=34, cr=0, head=(0, 6, 0), nk=(-4, 20, 0)), 35, 1.35, .64, .10, .02, .17, (8, -10), strike=-5, off=34); return limp(tread(p, u, 2 * np.pi * .31, .03, .014, 6, 4, .35), u), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(RUN(), 20, 4.5, .34, .24, .06, .14, (4, -6), strike=-4, off=54); return tread(p, u, 2 * np.pi * .17, .022, .045, 12, 5, .7), dict(speed=v)
@clip('run2', True)
def _():   # spear beside the ear, ready to go in
    p, v, u = go(RUN(hR=(-.06, -.28, .16), eR=(-.5, -1, .1), ax=((.95, -.16, -.10), (.1, -.4, -1)), hL=(.36, .16, -.26), sh=CLAW, jaw=30, cy=-14, cp=40), 20, 4.5, .34, .24, .06, .14, (4, -6), strike=-4, off=54); return tread(p, u, 2 * np.pi * .17, .022, .045, 9, 5, .3), dict(speed=v)
# ------------------------------------------------ thrusts: draw back, straight in, twist, tear out with the barbs
TH = B(hip=(.18, .0, -.24), hy=16, hp=14, cy=28, cp=34, cr=-4, head=(0, 12, 2), nk=(12, 22, 0), jaw=36, hR=(.52, -.12, -.14), eR=(-.4, -1, .1), ax=((.98, -.06, .0), (0, -.3, -1)), hL=(-.04, .36, -.26), eL=(-1, .6, 0), sh=BACKC, **LF)
DR = B(hip=(-.06, -.02, -.18), hy=-30, hp=6, cy=-56, cp=20, cr=6, head=(0, 8, -4), nk=(-28, 14, 0), jaw=12, hR=(-.26, -.30, -.26), eR=(-1, -.8, .3), ax=((.95, -.14, .10), (.1, -.3, -1)), hL=(.46, .10, -.16), eL=(-.3, 1, -.4), sh=CLAW, **ST)
def twist(p, a, b, deg):
    """turns the spear about its own shaft between two pictures"""
    n = len(p['hip']); w = ramp(n, a, a + 3) * (1 - ramp(n, b, b + 6)); r = Ro.from_quat(p['ax']); ax = r.as_matrix()[:, :, 0]; ax = r.apply(np.array([[0, 0, 0.]]) + AX0.T @ V(*FIG['blade'])) if 0 else np.array([Ro.from_quat(q).as_matrix()[:, 0] for q in p['ax']]); o = dict(p); o['ax'] = (Ro.from_rotvec(ax * np.radians(deg * w)[:, None]) * r).as_quat(); return o
@clip('attack')
def _():   # low thrust into the belly, twist, out
    n = 44; s = G1(); p = seq(n, (0, s), (8, DR()), (11, DR()), (15, TH()), (20, TH(hip=(.20, .0, -.25))), (26, TH(hip=(.10, 0, -.20), hR=(.26, -.22, -.22), cy=8)), (43, s), lead=.7); return step(step(p, 'L', 9, 15, .08), 'L', 27, 39, .06), dict(hit=15 / (n - 1))
@clip('attack2')
def _():   # two quick stabs: high, then low
    n = 52; s = G2(); w = DR(hR=(-.16, -.30, .10), ax=((.96, -.14, .0), (.1, -.4, -1))); h = TH(hip=(.12, 0, -.18), hR=(.52, -.12, .16), cp=26, ax=((.97, -.05, .08), (0, -.3, -1)), fL=(.40, .28, 0, 8, 0)); w2 = DR(hip=(.04, -.02, -.24), hR=(-.14, -.30, -.30), cy=-40, fL=(.40, .28, 0, 8, 0), fR=(-.28, -.32, 0, -30, 20)); h2 = TH(hR=(.52, -.10, -.26), ax=((.96, -.05, -.16), (0, -.3, -1)), cp=40)
    p = seq(n, (0, s), (6, w), (8, w), (12, h), (15, h), (21, w2), (22, w2), (26, h2), (31, h2), (51, s), lead=.6); return step(step(step(p, 'L', 7, 12, .06), 'L', 21, 26, .06), 'L', 35, 47, .06), dict(hit=12 / (n - 1))
@clip('attack3')
def _():   # the claw first: tears the guard aside, the point goes in behind it
    n = 48; s = G1(); w = P(hip=(-.02, .02, -.15), hy=4, hp=4, cy=14, cp=16, cr=-8, head=(0, 6, 4), nk=(6, 10, 0), jaw=20, hR=(-.06, -.32, -.28), eR=(-.9, -1, .2), ax=((.94, -.16, .14), (.1, -.3, -1)), hL=(.10, .38, .16), eL=(-.6, .8, -.3), sh=((.3, .5, .8), (-.8, 0, .3)), **ST); h = DR(hip=(.10, .0, -.20), hy=-20, cy=-44, cp=30, hL=(.46, -.10, -.18), eL=(-.2, 1, 0), sh=((.7, -.6, -.4), (.3, .2, .9)), jaw=36, **LF)
    p = seq(n, (0, s), (7, w), (9, w), (14, h), (17, h), (21, TH()), (26, TH()), (47, s), lead=.7); return step(step(p, 'L', 8, 14, .09), 'L', 31, 42, .06), dict(hit=14 / (n - 1), left=1)
AIR = B(hip=(.12, .0, .26), hy=-10, hp=0, cy=-22, cp=2, cr=3, head=(0, 14, 0), nk=(-6, 10, 0), jaw=40, hR=(-.02, -.28, .40), eR=(-.3, -1, .1), ax=((.80, -.12, -.55), (-.5, -.2, -.8)), hL=(.44, .16, .04), eL=(-.4, 1, -.5), sh=CLAW, fL=(.36, .24, .42, 4, 24), fR=(-.16, -.28, .38, -20, 54))
LAND = B(hip=(.20, .02, -.38), hy=12, hp=20, cy=20, cp=48, cr=-4, head=(2, 16, 2), nk=(8, 32, 0), jaw=30, hR=(.44, -.04, -.26), eR=(-.5, -1, .1), ax=((.82, -.02, -.52), (-.5, -.2, -.8)), hL=(-.06, .36, -.26), eL=(-1, .5, 0), sh=BACKC, fL=(.54, .28, 0, 4, 0), fR=(-.24, -.32, 0, -26, 46))
CR = B(hip=(-.05, .0, -.34), hy=-16, hp=16, cy=-30, cp=38, cr=4, head=(0, 6, 0), nk=(-14, 20, 0), jaw=8, hR=(-.14, -.32, -.14), eR=(-.9, -.8, .2), ax=((.92, -.24, .16), (.1, -.3, -1)), hL=(.38, .12, -.32), eL=(-.6, 1, 0), sh=CLAW, **ST)
@clip('attack4')
def _():   # pounces, both paws off the ground, the spear comes down with her whole weight
    n = 56; s = G1(); p = seq(n, (0, s), (8, CR()), (12, CR()), (18, AIR()), (20, AIR()), (25, LAND()), (32, LAND()), (55, s), lead=.6); return thud(step(p, 'L', 40, 51, .06), 25, .03), dict(hit=25 / (n - 1), air=1)
@clip('attack5')
def _():   # hooks the leg with the barbs and drags it away
    n = 50; s = G1(); w = DR(hip=(-.02, 0, -.26), cp=34, hR=(-.12, -.32, -.30), ax=((.90, -.20, -.30), (0, -1, -.2))); h = TH(hip=(.18, 0, -.34), cp=46, hR=(.48, -.20, -.34), ax=((.90, .05, -.40), (0, -1, -.2))); d = G1(hip=(-.10, -.02, -.22), hy=-26, cy=-54, cp=20, hR=(-.24, -.34, -.18), eR=(-1, -.8, .3), ax=((.90, .22, -.16), (0, -1, -.2)), jaw=30)
    p = seq(n, (0, s), (8, w), (10, w), (15, h), (18, h), (25, d), (30, d), (49, s), lead=.7); return step(step(p, 'L', 9, 15, .06), 'L', 20, 28, .07), dict(hit=15 / (n - 1))
@clip('attack6')
def _():   # overhand stab down past the shield
    n = 46; s = G3(); w = DR(hip=(-.04, -.02, -.08), cp=8, hR=(-.14, -.28, .40), eR=(-.4, -1, .2), ax=((.86, -.14, -.34), (-.3, -.2, -1))); h = TH(hip=(.18, 0, -.18), cp=32, hR=(.50, -.10, .10), eR=(-.2, -1, .3), ax=((.86, -.05, -.46), (-.4, -.2, -.9)))
    p = seq(n, (0, s), (8, w), (11, w), (16, h), (22, h), (45, s), lead=.8); return step(step(p, 'L', 9, 15, .08), 'L', 29, 41, .06), dict(hit=16 / (n - 1))
# ------------------------------------------------ hurt, guard
@clip('hithard')
def _():
    n = 30; F = dict(fL=(.04, .30, 0, 14, 0), fR=(-.42, -.34, 0, -34, 10)); b = P(hip=(-.18, .0, -.22), hy=12, hp=6, cy=30, cp=22, cr=-12, head=(20, -4, -14), nk=(22, 8, -8), jaw=38, hR=(.16, -.28, -.24), eR=(-.8, -1, 0), ax=((.70, -.10, .65), (.6, 0, -.7)), hL=(.24, .28, -.10), eL=(-.6, 1, 0), sh=OPEN, **F); c = G1(hip=(-.10, 0, -.26), cy=-20, cp=36, jaw=32, **F); p = seq(n, (0, G1()), (5, b), (9, b), (18, c), (29, G1()), lead=.5); return step(step(p, 'R', 0, 6, .08, 6), 'R', 20, 28, .06), {}
@clip('block1')
def _(): return guard(G1(), P(hip=(-.04, 0, -.18), hy=-10, hp=6, cy=-18, cp=20, head=(0, 10, 2), nk=(-8, 14, 0), jaw=18, hR=(.36, -.20, .02), eR=(-.4, -1, -.1), ax=((.10, .75, .62), (1, 0, 0)), hL=(.34, .20, -.14), eL=(-.5, 1, -.3), sh=CLAW, **ST), 16, 10, -.04, -4, -4), {}
@clip('block2')
def _(): return guard(G1(), P(hip=(-.06, .02, -.22), hy=4, hp=8, cy=10, cp=26, cr=-6, head=(0, 10, -4), nk=(6, 18, 0), jaw=18, hR=(.34, -.10, -.16), eR=(-.6, -1, .1), ax=((.15, -.30, .94), (1, 0, 0)), hL=(.18, .32, -.22), eL=(-.8, 1, 0), sh=CLAW, **ST), 16, 10, -.04, 5, -3), {}
# ------------------------------------------------ spells
@clip('cast')
def _():   # hook net: gathers it behind her, whips it round and lets go with the open claw
    n = 62; s = G1(); w = P(hip=(-.06, .05, -.22), hy=26, hp=8, cy=58, cp=26, cr=-8, head=(4, 8, 4), nk=(28, 16, 0), jaw=14, hR=(.22, -.18, -.26), eR=(-.5, -1, 0), ax=((.60, -.45, .66), (.8, 0, -.6)), hL=(-.30, .38, -.16), eL=(-.8, .6, .2), sh=((-.4, .5, .5), (.6, 0, .6)), fL=(-.16, .30, 0, 26, 0), fR=(.22, -.28, 0, -6, 0)); m = P(hip=(.06, .01, -.14), hy=0, hp=6, cy=10, cp=14, cr=-4, head=(0, 8, 0), nk=(2, 10, 0), jaw=32, hR=(.0, -.34, -.24), eR=(-.9, -1, .1), ax=((.60, -.45, .66), (.8, 0, -.6)), hL=(.08, .40, .30), eL=(-.6, 1, -.3), sh=((.5, .3, .8), (-.8, 0, .4)), fL=(.40, .28, 0, 8, 0), fR=(-.24, -.32, 0, -26, 20)); t = P(hip=(.18, .0, -.22), hy=-20, hp=12, cy=-40, cp=30, cr=6, head=(0, 10, -4), nk=(-18, 20, 0), jaw=44, hR=(-.18, -.34, -.24), eR=(-1, -.8, .1), ax=((.60, -.45, .66), (.8, 0, -.6)), hL=(.54, .02, .08), eL=(-.2, 1, -.4), sh=((.9, -.1, .2), (0, 0, 1)), fL=(.52, .26, 0, 4, 0), fR=(-.28, -.32, 0, -30, 40))
    p = seq(n, (0, s), (11, w), (16, w), (20, m), (24, t), (33, t), (61, s), lead=.9); return step(step(step(p, 'L', 2, 10, .06), 'L', 17, 24, .10), 'L', 42, 55, .06), dict(hit=23 / (n - 1), left=1)
@clip('castw')
def _():   # leap into the back: crouch, long flight, spear between the shoulder blades
    n = 58; s = G1(); hi = AIR(hip=(.16, 0, .40), cp=-2, fL=(.30, .24, .62, 4, 34), fR=(-.24, -.28, .54, -20, 60)); p = seq(n, (0, s), (8, CR(hip=(-.07, 0, -.40))), (12, CR(hip=(-.07, 0, -.40))), (19, hi), (23, hi), (29, LAND()), (37, LAND(hip=(.20, .02, -.40))), (57, s), lead=.6); return thud(step(p, 'L', 42, 53, .06), 29, .05), dict(hit=29 / (n - 1), air=1)
@clip('ult')
def _():   # rip the prey: throws herself on it and stabs again and again, then howls over it
    n = 104; s = G1(); up = LAND(hip=(.10, .0, -.22), hy=-10, cy=-26, cp=24, hR=(.06, -.28, .30), eR=(-.3, -1, .2), ax=((.50, -.10, -.86), (-.8, -.2, -.5)), hL=(.34, .16, -.30), sh=((.5, 0, -.85), (.85, 0, .5)), jaw=40); dn = LAND(hR=(.40, -.08, -.30), ax=((.50, -.04, -.86), (-.8, -.2, -.5)), hL=(.36, .14, -.38), sh=((.5, 0, -.85), (.85, 0, .5)), cp=54); hw = P(hip=(.10, .0, -.10), hp=2, cy=-4, cp=-14, head=(0, -46, 0), nk=(0, -30, 0), jaw=42, hR=(.20, -.42, .06), eR=(-.5, -1, -.2), ax=((.10, -.45, .88), (1, 0, 0)), hL=(.14, .46, -.04), eL=(-.5, 1, -.3), sh=OPEN, fL=(.40, .28, 0, 8, 0), fR=(-.24, -.32, 0, -26, 16))
    p = seq(n, (0, s), (7, CR()), (10, CR()), (16, AIR()), (22, dn), (23, dn), (26, up), (30, dn), (31, dn), (34, up), (37, dn), (38, dn), (41, up), (45, dn), (46, dn), (49, up), (53, dn), (60, dn), (73, hw), (86, hw), (103, s), lead=.35)      # five stabs, a quarter of a second apart as in the rules
    for i in (22, 30, 37, 45, 53): p = thud(p, i, .022)
    return step(step(p, 'L', 64, 74, .05), 'L', 88, 100, .05), dict(hit=22 / (n - 1), air=1)
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # howls, old and hoarse, leaning on the spear
    n = 131; r = R1(); a = R1(hip=(.0, 0, -.10), hp=10, cp=28, head=(0, 14, 0), nk=(0, 20, 0)); u = R1(hip=(.02, .0, .02), hp=-6, cy=0, cp=-14, head=(0, -52, 0), nk=(0, -34, 0), jaw=34, hR=(.34, -.24, -.40), hL=(.0, .38, -.38), eL=(-.8, 1, 0), sh=((.2, .5, -.8), (.8, 0, .2)))
    p = seq(n, (0, r), (6, r), (20, a), (24, a), (42, u), (92, u), (116, r), (130, r), lead=.7); k = bump(n, 42, 50, 84, 94); t = np.arange(n); return turn(shift(p, hip=col(0, 0, .006 * k * np.sin(t * .9))), body=pitch(-3 * k), head=pitch(2.0 * k * np.sin(t * .9)) * yaw(8 * k * np.sin(t * .10))), {}
@clip('victory2', True)
def _():   # beats the butt on the ground, three times, slowly
    n = 121; r = R2(); u = R2(hip=(-.01, -.02, -.01), cp=12, hR=(.34, -.18, -.22), jaw=26, head=(0, 0, 0)); d = R2(hip=(.0, -.02, -.07), cp=26, hR=(.36, -.18, -.45), jaw=10); p = seq(n, (0, r), (14, u), (17, u), (21, d), (29, d), (40, u), (43, u), (47, d), (55, d), (66, u), (69, u), (73, d), (84, d), (104, r), (120, r), lead=.4)
    for i in (21, 47, 73): p = thud(p, i, .02)
    return p, {}
if __name__ == '__main__': write(sys.argv[1:])
