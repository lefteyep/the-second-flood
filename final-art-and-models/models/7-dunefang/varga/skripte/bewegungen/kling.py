"""All movements of the blade wolf (Dunefang).  FIG=kling python kling.py [name ...] -> out/kling.json + .bin
The hyena warrior's build, but the opposite of him: a hunter who wastes nothing. He is still, low and aimed, only the eyes, ears and the point of the sabre move; then two or three cuts in one breath and he is still again. The curved sabre is quick, its edge leads every cut; the free left claw holds the distance, grabs and rakes.
P(...) takes hands, blade and edge in world directions (he looks along +X): ax = (where the point goes, where the EDGE looks)."""
import sys
import hyk
from hyk import *
import umotion
for k in list(umotion.C):
    if k not in ('hit1', 'hit2', 'death', 'death2', 'death3', 'swept', 'swept2', 'awe', 'panic', 'brace', 'walk2'): umotion.C.pop(k)
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if 'ax' in k:
        d, e = (nrm(V(*x)) for x in k['ax']); e = nrm(e - d * (e @ d)); a = np.radians(-80.2); k['ax'] = (w(d), w(e * np.cos(a) + np.cross(d, e) * np.sin(a)))      # the hand turns with the edge
    if 'sh' in k: k['sh'] = (w(k['sh'][0]), w(k['sh'][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
CLAW = ((.80, -.15, .35), (.2, 0, 1)); HANGC = ((.45, .05, -.9), (.9, 0, .4)); OPEN = ((.6, .4, .6), (-.6, 0, .6)); BACKC = ((-.5, .5, -.6), (.6, 0, -.5))
ST = dict(fL=(.30, .34, 0, 12, 0), fR=(-.24, -.38, 0, -34, 8)); LF = dict(fL=(.60, .30, 0, 4, 0), fR=(-.28, -.38, 0, -34, 40)); LR = dict(fL=(.22, .34, 0, 18, 0), fR=(.36, -.30, 0, -4, 0))
# at ease: the sabre hangs across before his thighs, point to the left, edge down, as on the sheet
R1 = B(hip=(.0, .015, -.05), hy=-4, hp=5, hr=2, cy=-6, cp=9, cr=2, head=(2, 4, 0), nk=(0, 9, 0), jaw=4, hR=(.26, -.17, -.52), eR=(-.7, -1, .1), ax=((.36, .90, -.24), (.75, -.1, -.65)), hL=(.18, .22, -.52), eL=(-1, .8, 0), sh=HANGC, fL=(.17, .36, 0, 16, 0), fR=(.0, -.38, 0, -22, 0))
R2 = lambda **q: R1(**{**dict(hip=(.01, -.02, -.06), hy=4, hr=-2, cy=6, cp=12, cr=-2, head=(4, 5, 2), hL=(.24, .18, -.46)), **q}); R3 = lambda **q: R1(**{**dict(hip=(-.01, .0, -.04), cy=0, cp=7, head=(0, 2, 0)), **q})
# on guard: deep, side on, blade low and drawn back, claw before him
G1 = B(hip=(.02, .0, -.20), hy=-20, hp=8, hr=0, cy=-34, cp=25, cr=2, head=(0, 6, -2), nk=(-14, 16, 0), jaw=14, hR=(.12, -.32, -.38), eR=(-.9, -.8, .3), ax=((.92, -.12, .28), (.2, .1, -1)), hL=(.50, .12, -.24), eL=(-.4, 1, -.5), sh=CLAW, **ST)
G2 = lambda **q: G1(**{**dict(hip=(.05, .02, -.24), cy=-26, cp=32, head=(-2, 8, 4), hR=(.34, -.20, -.36), ax=((.80, .52, .10), (.2, .1, -1)), hL=(.36, .24, -.34), jaw=20), **q})
G3 = lambda **q: G1(**{**dict(hip=(-.02, -.02, -.17), cy=-46, cp=20, head=(2, 4, -5), nk=(-22, 12, 0), hR=(-.04, -.30, .18), eR=(-.4, -1, -.2), ax=((.80, .12, .58), (.55, .1, -.82)), hL=(.54, .10, -.16)), **q})      # blade over the shoulder, ready to fall
def prowl(p0, n, seed, s=1.):
    """slow deep breath through the open mouth, the weight creeps, the head stays on its aim and only now and then corrects itself"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 23 + i, f); K = lambda a, i, e=34: ticks(n, a * s, seed * 29 + i, e); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 40))); p = hold(p0, n)
    p = shift(p, hip=col(L(.012, 1), L(.018, 2), L(.005, 3) + .006 * b), hR=col(L(.010, 4), L(.012, 5), .006 * b), hL=col(L(.014, 6), L(.012, 7), .007 * b), mis=col(2.5 + 2.5 * b, 0, 0))
    return turn(p, hipR=roll(L(1.4, 8)), body=yaw(L(1.8, 9)) * pitch(L(.8, 10) - 1.6 * b) * roll(L(1.2, 11)), head=yaw(K(4, 12)) * pitch(L(1., 13) + 1.4 * b) * roll(K(2.5, 14, 41)), ax=pitch(L(2.5, 15)) * yaw(L(2.5, 16)), sh=pitch(L(5, 17)))
RUN = B(hip=(.08, 0, -.19), hy=0, hp=18, hr=0, cy=-4, cp=46, cr=0, head=(0, 6, 0), nk=(0, 28, 0), jaw=16, hR=(-.06, -.36, -.30), eR=(-1, -.8, .3), ax=((.40, -.62, .22), (.3, 0, -1)), hL=(.28, .18, -.46), eL=(-1, .8, 0), sh=((.6, 0, -.8), (.8, 0, .6)))
for k, v in dict(R1=R1, R2=R2, R3=R3, G1=G1, G2=G2, G3=G3, RUN=RUN, mangy=prowl).items(): setattr(hyk, k, v)      # what is taken over from the hyena now starts and ends in the wolf's stances
@clip('idle', True)
def _(): return prowl(R1(), 121, 1), {}
@clip('idle2', True)
def _():   # nose into the wind: lifts the muzzle, sniffs, the head snaps round to the scent and locks on it
    n = 141; k = bump(n, 14, 30, 92, 114); y = curve(n, (0, 0), (46, 0), (52, 30), (88, 30), (110, 0), (140, 0)); s = bump(n, 26, 32, 44, 48) * np.sin(np.arange(n) * 1.3); lo = bump(n, 48, 56, 90, 108); p = prowl(R2(), n, 2, .7); return turn(shift(p, hip=col(.03 * lo, 0, -.07 * lo), hL=col(.10 * lo, 0, .06 * lo)), body=yaw(.4 * y) * pitch(-8 * k + 18 * lo), head=yaw(y) * pitch(-26 * k + 28 * lo + 3 * s)), {}
@clip('idle3', True)
def _():   # draws the claws along the blade and looks at the edge
    n = 131; r = R3(); a = R3(hip=(0, .01, -.06), cp=12, cy=4, head=(6, 22, 6), nk=(4, 18, 2), hR=(.30, -.10, -.28), eR=(-.7, -1, 0), ax=((.55, .80, .22), (.5, -.2, .8)), hL=(.36, .06, -.18), eL=(-.4, 1, -.2), sh=((.3, -.9, .2), (-.3, -.2, -.9))); b = {**a, 'hL': a['hL'] + V(.10, .22, .06)}
    p = seq(n, (0, r), (12, r), (32, a), (40, a), (76, b), (84, b), (112, r), (130, r), lead=.7); d = prowl(r, n, 3, .7); return shift(p, hip=d['hip'] - r['hip']), {}
@clip('ready', True)
def _(): return prowl(G1(), 91, 4), {}
@clip('ready2', True)
def _():   # the point draws a slow snake before the enemy's eyes
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; return turn(shift(prowl(G2(), n, 5, .8), hR=col(0, .06 * np.sin(u), .05 * np.sin(2 * u))), ax=yaw(14 * np.sin(u - .5)) * pitch(8 * np.sin(2 * u - .5))), {}
@clip('ready3', True)
def _():   # weaves from one paw to the other, the head does not move
    n = 97; u = np.arange(n) / (n - 1) * 2 * np.pi; p = shift(prowl(G3(), n, 6, .6), hip=col(.02 * np.sin(2 * u), .07 * np.sin(u), -.02 * np.cos(2 * u))); return turn(p, hipR=roll(-3 * np.sin(u)), body=roll(5 * np.sin(u - .3)) * yaw(4 * np.sin(u - .6)), head=roll(-4 * np.sin(u - .3))), {}
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.03, 0, -.13), hy=0, hp=9, hr=0, cy=-4, cp=28, cr=0, head=(0, 7, 0), nk=(0, 17, 0), jaw=8, hR=(.10, -.28, -.46), ax=((.80, .10, -.06), (.1, .1, -1))), 33, 1.45, .62, .11, .04, .17, (7, -9), strike=-5, off=38); return tread(p, u, 2 * np.pi * .31, .035, .014, 8, 4, .8), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(RUN(), 19, 4.5, .34, .24, .08, .15, (4, -6), strike=-4, off=54); return tread(p, u, 2 * np.pi * .17, .022, .045, 13, 5, .9), dict(speed=v)
@clip('run2', True)
def _():   # blade already high for the cut
    p, v, u = go(RUN(hR=(-.02, -.32, .20), eR=(-.4, -1, -.1), ax=((-.10, -.25, .96), (.9, -.1, .2)), hL=(.44, .16, -.24), sh=CLAW, jaw=28, cy=-14, cp=40), 19, 4.5, .34, .24, .08, .15, (4, -6), strike=-4, off=54); return tread(p, u, 2 * np.pi * .17, .022, .045, 9, 5, .35), dict(speed=v)
# ------------------------------------------------ cuts: short gathering, very quick, follow through, back into the crouch
@clip('attack')
def _():   # falls from the right shoulder to the left hip
    n = 42; s = G1(); w = P(hip=(-.06, -.03, -.14), hy=-30, hp=2, cy=-58, cp=6, cr=8, head=(0, 6, -4), nk=(-28, 6, 0), jaw=12, hR=(-.16, -.34, .34), eR=(-.4, -1, .1), ax=((-.45, -.30, .85), (.8, 0, .5)), hL=(.56, .10, -.10), eL=(-.3, 1, -.4), sh=CLAW, **ST); m = P(hip=(.14, .0, -.20), hy=0, hp=10, cy=2, cp=22, cr=0, head=(0, 8, 0), nk=(0, 16, 0), jaw=34, hR=(.54, -.10, .02), eR=(-.2, -1, -.2), ax=((.90, .06, .30), (.15, .55, -.8)), hL=(.10, .38, -.30), eL=(-1, .7, 0), sh=BACKC, **LF); e = P(hip=(.18, .03, -.27), hy=20, hp=14, cy=38, cp=38, cr=-8, head=(4, 12, 4), nk=(20, 26, 0), jaw=26, hR=(.40, .22, -.42), eR=(-.3, -1, .1), ax=((.35, .80, -.45), (-.4, .2, -.8)), hL=(-.12, .40, -.30), eL=(-1, .5, 0), sh=BACKC, **LF)
    p = seq(n, (0, s), (7, w), (10, w), (14, m), (17, e), (22, e), (41, s), lead=.8); return step(step(p, 'L', 8, 14, .09), 'L', 26, 37, .06), dict(hit=14 / (n - 1))
@clip('attack2')
def _():   # two cuts in one breath: from the left, then back from the right
    n = 50; s = G2(); w = P(hip=(.0, .04, -.22), hy=16, hp=8, cy=44, cp=22, cr=-8, head=(4, 8, 4), nk=(24, 14, 0), jaw=12, hR=(.24, .20, -.02), eR=(.1, -1, -.2), ax=((-.20, .95, .25), (.2, .1, -1)), hL=(-.08, .38, -.34), eL=(-1, .6, 0), sh=BACKC, **ST); m = P(hip=(.10, .0, -.22), hy=-4, hp=10, cy=0, cp=20, cr=2, head=(0, 8, 0), nk=(0, 14, 0), jaw=34, hR=(.54, -.16, -.06), eR=(-.1, -1, -.3), ax=((.96, .10, .08), (.1, -.95, -.2)), hL=(.02, .40, -.26), eL=(-1, .6, 0), sh=BACKC, fL=(.44, .34, 0, 8, 0), fR=(-.24, -.38, 0, -26, 22)); e = P(hip=(.10, -.05, -.20), hy=-26, hp=8, cy=-56, cp=14, cr=8, head=(-4, 8, -6), nk=(-30, 12, 0), jaw=20, hR=(.10, -.60, .06), eR=(-.4, -.6, -.6), ax=((-.10, -.96, .24), (-.6, -.1, .6)), hL=(.44, .22, -.20), eL=(-.4, 1, -.3), sh=CLAW, fL=(.44, .34, 0, 0, 0), fR=(-.24, -.38, 0, -38, 6)); m2 = P(hip=(.18, .01, -.25), hy=6, hp=12, cy=12, cp=30, cr=-3, head=(0, 10, 0), nk=(5, 20, 0), jaw=38, hR=(.54, -.04, -.12), eR=(-.2, -1, -.1), ax=((.97, .10, -.05), (.1, .9, -.4)), hL=(-.02, .42, -.26), eL=(-1, .6, 0), sh=BACKC, fL=(.60, .32, 0, 4, 0), fR=(-.22, -.38, 0, -28, 40)); e2 = P(hip=(.18, .05, -.27), hy=26, hp=12, cy=52, cp=32, cr=-8, head=(6, 12, 4), nk=(28, 22, 0), jaw=24, hR=(.30, .32, -.28), eR=(-.2, -1, 0), ax=((-.10, .96, -.20), (-.8, 0, -.4)), hL=(-.18, .38, -.30), eL=(-1, .4, 0), sh=BACKC, fL=(.60, .32, 0, 4, 0), fR=(-.22, -.38, 0, -20, 44))
    p = seq(n, (0, s), (6, w), (8, w), (12, m), (15, e), (18, e), (22, m2), (25, e2), (29, e2), (49, s), lead=.6); return step(step(step(p, 'L', 7, 12, .06), 'L', 17, 22, .06), 'L', 33, 44, .06), dict(hit=12 / (n - 1))
@clip('attack3')
def _():   # the claw first: hooks the shield aside, the point goes in behind it
    n = 48; s = G1(); w = P(hip=(-.02, .02, -.18), hy=4, hp=4, cy=14, cp=12, cr=-8, head=(0, 4, 4), nk=(6, 8, 0), jaw=18, hR=(.0, -.38, -.30), eR=(-.9, -1, .2), ax=((.94, -.06, .20), (.2, .1, -1)), hL=(.10, .44, .20), eL=(-.6, .8, -.3), sh=((.3, .5, .8), (-.8, 0, .3)), **ST); h = P(hip=(.12, .0, -.23), hy=-20, hp=10, cy=-44, cp=28, cr=6, head=(0, 8, -6), nk=(-20, 16, 0), jaw=36, hR=(-.22, -.40, -.26), eR=(-1, -.7, .1), ax=((.97, .02, .12), (.2, .1, -1)), hL=(.52, -.10, -.18), eL=(-.2, 1, 0), sh=((.7, -.6, -.4), (.3, .2, .9)), **LF); t = P(hip=(.24, .02, -.27), hy=16, hp=14, cy=30, cp=32, cr=-4, head=(0, 12, 2), nk=(14, 22, 0), jaw=30, hR=(.60, -.06, .0), eR=(-.4, -1, .1), ax=((.99, .06, -.06), (.05, .2, -1)), hL=(.02, .40, -.24), eL=(-1, .6, 0), sh=BACKC, fL=(.62, .30, 0, 4, 0), fR=(-.20, -.38, 0, -26, 46))
    p = seq(n, (0, s), (7, w), (9, w), (14, h), (17, h), (21, t), (26, t), (47, s), lead=.7); return step(step(p, 'L', 8, 14, .09), 'L', 31, 42, .06), dict(hit=14 / (n - 1), left=1)
@clip('attack4')
def _():   # pounces: off all he has, blade over the head, lands on the victim
    n = 54; s = G1(); c = P(hip=(-.05, .0, -.38), hy=-16, hp=16, cy=-30, cp=36, cr=4, head=(0, 6, 0), nk=(-14, 20, 0), jaw=8, hR=(-.14, -.38, -.20), eR=(-.9, -.8, .2), ax=((.40, -.60, .50), (.6, 0, -.7)), hL=(.42, .12, -.34), eL=(-.6, 1, 0), sh=CLAW, **ST); a = P(hip=(.14, .0, .26), hy=-10, hp=0, cy=-20, cp=-6, cr=3, head=(0, 12, 0), nk=(-6, 6, 0), jaw=38, hR=(.04, -.24, .52), eR=(-.2, -1, .1), ax=((-.40, -.10, .90), (.85, .05, .5)), hL=(.52, .16, .06), eL=(-.4, 1, -.5), sh=CLAW, fL=(.42, .28, .46, 4, 24), fR=(-.16, -.32, .40, -20, 54)); m = P(hip=(.22, .01, -.18), hy=6, hp=14, cy=8, cp=34, cr=0, head=(0, 14, 0), nk=(4, 24, 0), jaw=36, hR=(.54, -.06, -.02), eR=(-.2, -1, 0), ax=((.90, .04, .10), (.1, .1, -1)), hL=(.10, .38, -.20), eL=(-1, .6, 0), sh=BACKC, fL=(.60, .32, 0, 4, 0), fR=(-.20, -.38, .04, -28, 40)); h = P(hip=(.22, .02, -.42), hy=12, hp=20, cy=20, cp=48, cr=-4, head=(2, 16, 2), nk=(8, 34, 0), jaw=24, hR=(.44, .06, -.38), eR=(-.4, -1, .1), ax=((.80, .30, -.30), (-.2, .1, -1)), hL=(-.10, .40, -.26), eL=(-1, .5, 0), sh=BACKC, fL=(.60, .32, 0, 4, 0), fR=(-.20, -.38, 0, -28, 48))
    p = seq(n, (0, s), (8, c), (11, c), (17, a), (19, a), (23, m), (26, h), (31, h), (53, s), lead=.6); return thud(step(p, 'L', 38, 49, .06), 24, .03), dict(hit=23 / (n - 1), air=1)
@clip('attack5')
def _():   # drops under the guard and mows at the legs
    n = 46; s = G1(); w = P(hip=(-.04, -.04, -.30), hy=-34, hp=12, cy=-68, cp=30, cr=10, head=(0, 6, -6), nk=(-34, 18, 0), jaw=12, hR=(-.24, -.56, -.30), eR=(-.7, -.6, .4), ax=((-.55, -.80, .10), (.7, -.6, -.2)), hL=(.50, .08, -.24), eL=(-.4, 1, -.1), sh=CLAW, **ST); m = P(hip=(.12, .0, -.40), hy=0, hp=18, cy=-4, cp=44, cr=0, head=(0, 8, 0), nk=(0, 26, 0), jaw=34, hR=(.48, -.18, -.30), eR=(-.3, -1, .2), ax=((.95, -.05, -.22), (.05, .97, -.2)), hL=(.06, .42, -.24), eL=(-1, .6, 0), sh=BACKC, fL=(.52, .36, 0, 10, 0), fR=(-.28, -.40, 0, -30, 40)); e = P(hip=(.12, .05, -.37), hy=30, hp=16, cy=58, cp=38, cr=-8, head=(6, 8, 4), nk=(30, 22, 0), jaw=22, hR=(.22, .36, -.32), eR=(-.1, -1, .1), ax=((.0, .98, .10), (-.9, 0, -.2)), hL=(-.20, .36, -.24), eL=(-1, .4, 0), sh=BACKC, fL=(.52, .36, 0, 16, 0), fR=(-.28, -.40, 0, -16, 48))
    p = seq(n, (0, s), (8, w), (11, w), (15, m), (18, e), (23, e), (45, s), lead=.8); return step(step(p, 'L', 9, 15, .06), 'L', 29, 41, .05), dict(hit=15 / (n - 1))
@clip('attack6')
def _():   # rising cut: from beside the knee up under the chin
    n = 44; s = G1(); w = P(hip=(-.02, -.03, -.27), hy=-26, hp=12, cy=-52, cp=34, cr=10, head=(0, 6, -4), nk=(-26, 20, 0), jaw=12, hR=(-.18, -.36, -.42), eR=(-1, -.7, .2), ax=((-.20, -.45, -.62), (.8, 0, -.4)), hL=(.50, .08, -.20), eL=(-.4, 1, -.2), sh=CLAW, **ST); m = P(hip=(.14, .0, -.20), hy=-4, hp=8, cy=-6, cp=16, cr=2, head=(0, 6, 0), nk=(0, 12, 0), jaw=34, hR=(.48, -.14, -.20), eR=(-.6, -1, .1), ax=((.95, .10, .10), (-.1, .1, 1)), hL=(.08, .40, -.30), eL=(-1, .6, 0), sh=BACKC, **LF); e = P(hip=(.14, .02, -.08), hy=14, hp=0, cy=26, cp=-8, cr=-6, head=(0, 0, 4), nk=(12, -4, 0), jaw=36, hR=(.30, .02, .44), eR=(.0, -1, -.1), ax=((.05, .35, .93), (-.95, .1, .1)), hL=(-.12, .40, -.32), eL=(-1, .5, 0), sh=BACKC, **LF)
    p = seq(n, (0, s), (8, w), (10, w), (14, m), (17, e), (22, e), (43, s), lead=.8); return step(step(p, 'L', 8, 14, .08), 'L', 27, 39, .06), dict(hit=14 / (n - 1))
# ------------------------------------------------ hurt, guard
@clip('hithard')
def _():   # rolls with the blow, a paw back, blade between him and them
    n = 28; F = dict(fL=(.06, .36, 0, 14, 0), fR=(-.46, -.40, 0, -34, 10)); b = P(hip=(-.20, .0, -.26), hy=12, hp=6, cy=30, cp=20, cr=-12, head=(20, -4, -14), nk=(22, 8, -8), jaw=34, hR=(.20, -.26, -.26), eR=(-.8, -1, 0), ax=((.70, .30, .55), (.5, 0, -.8)), hL=(.26, .30, -.10), eL=(-.6, 1, 0), sh=OPEN, **F); c = G1(hip=(-.12, 0, -.32), cy=-20, cp=36, jaw=30, **F); p = seq(n, (0, G1()), (5, b), (9, b), (17, c), (27, G1()), lead=.5); return step(step(p, 'R', 0, 6, .08, 6), 'R', 19, 26, .06), {}
@clip('block1')
def _(): return guard(G1(), P(hip=(-.04, 0, -.22), hy=-10, hp=6, cy=-18, cp=18, head=(0, 8, 2), nk=(-8, 12, 0), jaw=16, hR=(.40, -.22, .10), eR=(-.4, -1, -.1), ax=((.20, .92, .30), (.9, -.2, .3)), hL=(.36, .22, -.16), eL=(-.5, 1, -.3), sh=CLAW, **ST), 15, 9, -.04, -4, -4), {}
@clip('block2')
def _(): return guard(G1(), P(hip=(-.07, .02, -.26), hy=4, hp=8, cy=10, cp=24, cr=-6, head=(0, 8, -4), nk=(6, 16, 0), jaw=16, hR=(.36, -.08, -.26), eR=(-.6, -1, .1), ax=((.45, .80, -.35), (.6, 0, -.8)), hL=(.20, .34, -.24), eL=(-.8, 1, 0), sh=CLAW, **ST), 15, 9, -.04, 5, -3), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # howls: once long, blade let down, claws open
    n = 131; r = R1(); a = R1(hip=(.0, 0, -.13), hp=10, cp=24, head=(0, 14, 0), nk=(0, 20, 0)); u = P(hip=(.02, .0, .0), hp=-6, cy=0, cp=-18, head=(0, -52, 0), nk=(0, -34, 0), jaw=30, hR=(.02, -.38, -.46), eR=(-.8, -1, 0), ax=((.45, -.55, -.45), (.4, 0, -.8)), hL=(.0, .42, -.40), eL=(-.8, 1, 0), sh=((.2, .5, -.8), (.8, 0, .2)), fL=(.17, .36, 0, 16, 0), fR=(.0, -.38, 0, -22, 0))
    p = seq(n, (0, r), (6, r), (20, a), (24, a), (42, u), (92, u), (116, r), (130, r), lead=.7); k = bump(n, 42, 50, 84, 94); t = np.arange(n); return turn(shift(p, hip=col(0, 0, .006 * k * np.sin(t * .9))), body=pitch(-3 * k), head=pitch(2.0 * k * np.sin(t * .9)) * yaw(8 * k * np.sin(t * .10))), {}
@clip('victory2', True)
def _():   # sabre to the sky, two short barks to the pack
    n = 111; r = R2(); u = P(hip=(.0, .0, -.02), hp=-2, cy=-8, cp=-6, head=(4, -10, 0), nk=(0, -8, 0), jaw=12, hR=(.14, -.28, .52), eR=(-.1, -1, .1), ax=((.10, -.15, .98), (.95, 0, 0)), hL=(.26, .30, -.28), eL=(-.6, 1, -.2), sh=OPEN, fL=(.17, .36, 0, 16, 0), fR=(.0, -.38, 0, -22, 0)); p = seq(n, (0, r), (6, r), (24, u), (78, u), (100, r), (110, r), lead=.7); b = bump(n, 34, 37, 39, 46) + bump(n, 54, 57, 59, 66); return turn(shift(p, hR=col(0, 0, .06 * b), mis=col(30 * b, 0, 0), hip=col(0, 0, -.02 * b)), body=pitch(7 * b), head=pitch(-14 * b)), {}
if __name__ == '__main__': write(sys.argv[1:])
