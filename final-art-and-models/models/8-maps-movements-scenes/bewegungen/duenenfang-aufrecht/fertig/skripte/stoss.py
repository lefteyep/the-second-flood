"""All movements of the tusk thrower (Dunefang).  FIG=stoss python stoss.py [name ...] -> out/stoss.json + .bin
The hyena warrior's body and manners (steps, hits, deaths come from him), but a hunter's weapon: the spear lies ready beside his ear, the free claw points at the victim. The throw starts in the hind paw, hips and chest open, the arm comes last. Then the LEFT claw reaches over the shoulder into the quiver, pulls the next spear and gives it to the right.
The spear in the hand is the joint itemR. From the picture after `release` until `draw` it waits 6 m under the ground (the game shows the flying one); from `draw` to `take` it is in the left claw."""
import sys, json
import hyk
from hyk import *
import umotion
S = lambda d: (d, (0, 0, -1) if abs(d[2]) < .8 else (1, 0, 0))
for k in ('attack5', 'attack6'): umotion.C.pop(k)
AIM = dict(hL=(.62, .16, -.12), eL=(-.3, 1, -.7), sh=C((.93, .05, -.1), (.2, 0, 1)))
CARRY = dict(hR=(.26, -.34, -.46), eR=(-.8, -1, .1), ax=S((.86, -.12, .46)))
UPR = dict(hR=(.0, -.24, .39), eR=(-.2, -1, -.4), ax=S((.96, -.02, .24)))
R1, R2, R3 = [but(r, **CARRY) for r in (hyk.R1, hyk.R2, hyk.R3)]
G1 = but(hyk.G1, hip=(.0, -.01, -.13), hy=-18, hp=2, cy=-38, cp=8, cr=6, head=(0, 0, -4), nk=(-16, 6, 0), **UPR, **AIM); G2 = but(G1, hip=(.04, .02, -.18), cy=-28, cp=16, head=(-4, -2, 6), jaw=28); G3 = but(G1, hip=(-.03, -.03, -.10), cy=-46, cp=4, head=(6, 2, -10), jaw=12)
RUN = but(hyk.RUN, hR=(.16, -.34, -.36), eR=(-1, -.8, 0), ax=S((.93, -.10, .30)), hL=(.26, .18, -.48), sh=C((.6, 0, -.8), (.8, 0, .6)))
for k, v in dict(R1=R1, R2=R2, R3=R3, G1=G1, G2=G2, G3=G3, RUN=RUN).items(): setattr(hyk, k, v)      # everything taken over from him now starts and ends in these stances
@clip('idle3', True)
def _():   # scratches himself behind the ear with the tusk, one eye shut, then looks at the point
    n = 121; r = R3(); a = R3(hip=(.0, .03, -.06), cp=10, cr=-6, head=(-10, 14, 20), nk=(-4, 12, 8), jaw=16, hR=(.10, -.30, .16), eR=(-.2, -1, -.3), ax=S((-.16, .50, .85))); b = R3(cp=8, head=(-14, 18, -6), nk=(-6, 12, 0), jaw=14, hR=(.34, -.16, -.12), eR=(-.4, -1, -.3), ax=S((.42, .30, .86)))
    p = seq(n, (0, r), (10, r), (26, a), (62, a), (78, b), (96, b), (114, r), (120, r), lead=.7); t = np.arange(n); k = bump(n, 26, 30, 58, 62); w = np.sin((t - 26) * 2 * np.pi / 8); d = mangy(r, n, 3, .5); return turn(shift(p, hip=d['hip'] - r['hip'], hR=col(0, .012 * k * w, .035 * k * w)), head=roll(3 * k * w)), {}
@clip('ready2', True)
def _():   # feints: lunges as if to throw, laughs at whoever ducks
    n = 87; s = G1(); f = G2(hip=(.13, .01, -.20), hy=-4, cy=-12, cp=20, jaw=36, hR=(.22, -.30, .36), hL=(.40, .28, -.24), fL=(.46, .37, 0, 8, 0), fR=(-.12, -.42, 0, -22, 22)); p = seq(n, (0, s), (12, s), (18, f), (22, f), (36, s), (48, s), (54, f), (57, f), (72, s), (86, s), lead=.6); d = mangy(s, n, 5, .5)
    for i in (12, 48): p = step(step(p, 'L', i, i + 6, .08), 'L', i + 13, i + 22, .06)
    k = bump(n, 58, 63, 72, 80); l = np.sin(np.arange(n) * 1.7) * k; return turn(shift(p, hip=d['hip'] - s['hip'] + col(0, 0, .01 * l), mis=col(12 * np.abs(l), 0, 0)), body=pitch(2.5 * l), head=pitch(3 * l)), {}
@clip('run2', True)
def _():   # already cocked for the throw
    p, v, u = go(RUN(**UPR, hL=(.46, .20, -.28), eL=(-.4, 1, -.5), sh=C((.8, 0, .1), (0, 0, 1)), jaw=34, cy=-14, cp=34, hp=12), 19, 4.6, .34, .24, .08, .20, (5, -7), strike=-4, off=52); return tread(p, u, 2 * np.pi * .17, .030, .050, 10, 6, .35), dict(speed=v)
# ------------------------------------------------ throws
REACH = dict(hR=(.30, -.30, -.30), eR=(-.7, -1, 0), ax=S((.50, .55, .66)), hL=(-.17, .02, .36), eL=(.2, 1, .4), sh=C((-.55, -.1, .7), (-.7, .1, -.6)))
GIVE = dict(hR=(.38, .08, -.18), eR=(-.5, -1, -.2), ax=S((.40, .72, .56)), hL=(.49, -.28, -.03), eL=(-.2, 1, -.3), sh=C((.4, -.7, .3), (-.5, -.4, -.5)))
def reach(**q): return pose(**{**dict(hip=(.06, .0, -.15), hy=-2, hp=6, cy=-2, cp=10, cr=-6, head=(4, 2, -4), nk=(0, 10, 0), jaw=14, fL=(.44, .36, 0, 12, 0), fR=(-.18, -.42, 0, -24, 16), **REACH), **q})
def throw(n, r, g, h, *kv, st=None, lead=.9, **m):
    """r: the spear leaves the hand; g: the left claw pulls the next one; h: the right takes it"""
    k = [i for i, _ in kv][-2]; p = seq(n, *kv[:-1], (g - 2, reach(**m)), (g + 1, reach(**m)), (h - 1, reach(**{**m, **GIVE})), (h + 1, reach(**{**m, **GIVE})), kv[-1], lead=lead)
    if st: p = step(p, *st)
    return step(p, 'L', h, n - 2, .06), dict(hit=r / (n - 1), release=r / (n - 1), draw=g / (n - 1), take=h / (n - 1))
@clip('attack')
def _():   # one long step, over the head
    n = 53; s = G1(); w = pose(hip=(-.12, -.04, -.12), hy=-40, hp=-6, cy=-76, cp=-14, cr=14, head=(0, 2, -6), nk=(-34, 2, 0), jaw=12, hR=(-.36, -.34, .28), eR=(-.4, -1, -.3), ax=S((.90, .02, .42)), hL=(.62, .30, .10), eL=(-.3, 1, -.5), sh=C((.9, .2, .3), (-.3, 0, 1)), fL=(.24, .34, .10, 18, 14), fR=(-.24, -.42, 0, -46, 0)); m = pose(hip=(.12, .0, -.12), hy=4, hp=2, cy=-20, cp=-6, cr=8, head=(0, 6, 0), nk=(0, 6, 0), jaw=34, hR=(-.02, -.22, .48), eR=(.1, -1, -.1), ax=S((.95, .02, .30)), hL=(.34, .40, -.24), eL=(-.8, 1, 0), sh=C((.5, .5, -.4)), **LF); e = pose(hip=(.20, .02, -.16), hy=18, hp=10, cy=26, cp=18, cr=-4, head=(0, 8, 0), nk=(8, 14, 0), jaw=40, hR=(.56, -.14, .34), eR=(.0, -1, .1), ax=S((.99, .02, .06)), hL=(-.06, .42, -.36), eL=(-1, .6, 0), sh=C((-.2, .4, -.8), (.8, 0, -.2)), **LF); f = pose(hip=(.24, .04, -.24), hy=26, hp=16, cy=50, cp=38, cr=-10, head=(-4, 6, 6), nk=(16, 24, 0), jaw=26, hR=(.46, .20, -.44), eR=(-.3, -1, .2), ax=S((.70, .50, -.50)), hL=(-.24, .36, -.30), eL=(-1, .5, .1), sh=C((-.5, .4, -.7), (.7, 0, -.5)), **{**LF, 'fR': (-.14, -.42, .04, -16, 50)})
    return throw(n, 18, 32, 39, (0, s), (8, w), (12, w), (15, m), (18, e), (22, f), (24, f), (52, s), st=('L', 10, 16, .08))
@clip('attack2')
def _():   # crow hop: the hind paw overtakes, then everything goes over the front leg
    n = 54; s = G1(); w = pose(hip=(.04, -.02, -.04), hy=-50, hp=-6, cy=-84, cp=-20, cr=14, head=(0, 2, -6), nk=(-40, -2, 0), jaw=14, hR=(-.38, -.36, .22), eR=(-.4, -1, -.3), ax=S((.88, .04, .47)), hL=(.60, .34, .12), eL=(-.3, 1, -.5), sh=C((.9, .2, .3), (-.3, 0, 1)), fL=(.40, .30, .22, 10, 10), fR=(.14, -.30, .06, -50, 14)); e = pose(hip=(.24, .02, -.14), hy=20, hp=12, cy=30, cp=22, cr=-6, head=(0, 8, 0), nk=(8, 16, 0), jaw=40, hR=(.58, -.12, .30), eR=(.0, -1, .1), ax=S((.99, .02, -.02)), hL=(-.08, .42, -.36), eL=(-1, .6, 0), sh=C((-.2, .4, -.8), (.8, 0, -.2)), fL=(.62, .34, 0, 4, 0), fR=(-.10, -.40, 0, -26, 44)); f = pose(hip=(.32, .04, -.24), hy=30, hp=20, cy=54, cp=46, cr=-12, head=(-4, 4, 6), nk=(16, 28, 0), jaw=26, hR=(.42, .22, -.46), eR=(-.3, -1, .2), ax=S((.66, .52, -.54)), hL=(-.24, .36, -.30), eL=(-1, .5, .1), sh=C((-.5, .4, -.7), (.7, 0, -.5)), fL=(.62, .34, 0, 4, 0), fR=(-.02, -.42, .16, -10, 60))
    p, m_ = throw(n, 18, 33, 40, (0, s), (9, w), (12, w), (18, e), (22, f), (24, f), (53, s), hip=(.12, .0, -.16), fL=(.46, .36, 0, 12, 0), fR=(-.14, -.42, 0, -24, 12)); return shift(step(p, 'R', 3, 9, .10), hip=col(0, 0, .05 * bump(n, 4, 9, 9, 15))), m_
@clip('attack3')
def _():   # low from the hip, sidearm, skims over the ground
    n = 52; s = G1(); w = pose(hip=(-.08, -.05, -.20), hy=-42, hp=6, cy=-84, cp=12, cr=16, head=(0, 4, -4), nk=(-42, 8, 0), jaw=12, hR=(-.26, -.60, -.14), eR=(-.7, -.5, -.6), ax=S((.92, .16, .12)), hL=(.54, .16, -.26), eL=(-.4, 1, -.4), sh=C((.9, .1, -.1), (0, 0, 1)), fL=(.28, .36, .06, 20, 8), fR=(-.24, -.44, 0, -52, 0)); e = pose(hip=(.17, .0, -.23), hy=12, hp=10, cy=14, cp=24, cr=6, head=(0, 6, -4), nk=(2, 12, 0), jaw=40, hR=(.60, -.32, -.06), eR=(-.2, -1, -.4), ax=S((.99, .0, .08)), hL=(-.04, .46, -.34), eL=(-1, .6, 0), sh=C((-.1, .6, -.8), (.8, 0, 0)), **LF); f = pose(hip=(.18, .06, -.22), hy=32, hp=10, cy=66, cp=24, cr=-10, head=(6, 6, 8), nk=(28, 12, 0), jaw=24, hR=(.46, .30, .02), eR=(.1, -1, -.3), ax=S((.40, .88, .22)), hL=(-.28, .38, -.30), eL=(-1, .4, 0), sh=C((-.6, .4, -.6), (.6, 0, -.6)), **{**LF, 'fR': (-.18, -.42, .02, -6, 50)})
    return throw(n, 17, 31, 38, (0, s), (8, w), (12, w), (17, e), (21, f), (24, f), (51, s), st=('L', 10, 16, .07))
@clip('attack4')
def _():   # leaps and throws steeply down from the top
    n = 58; s = G1(); c = pose(hip=(-.05, -.01, -.34), hy=-20, hp=12, cy=-44, cp=26, cr=6, head=(0, -4, -4), nk=(-18, 12, 0), jaw=10, hR=(-.20, -.38, .06), eR=(-.7, -1, -.1), ax=S((.80, -.05, .60)), hL=(.42, .16, -.34), eL=(-.6, 1, 0), sh=C((.8, .1, -.4)), **ST); a = pose(hip=(.10, .0, .26), hy=-26, hp=-10, cy=-54, cp=-22, cr=8, head=(0, 10, 0), nk=(-22, 6, 0), jaw=36, hR=(-.32, -.30, .40), eR=(-.2, -1, -.2), ax=S((.94, .02, .20)), hL=(.60, .30, .16), eL=(-.3, 1, -.4), sh=C((.8, .3, .4), (-.4, 0, 1)), fL=(.30, .30, .36, 6, 36), fR=(-.22, -.34, .36, -18, 60)); e = pose(hip=(.20, 0, .16), hy=14, hp=14, cy=24, cp=22, cr=-2, head=(0, 14, 0), nk=(6, 16, 0), jaw=40, hR=(.56, -.12, .32), eR=(0, -1, 0), ax=S((.90, .02, -.40)), hL=(-.06, .44, -.24), eL=(-1, .6, 0), sh=C((-.2, .6, -.7), (.7, 0, -.2)), fL=(.44, .32, .14, 6, 10), fR=(-.10, -.38, .22, -14, 50)); l = pose(hip=(.24, .02, -.34), hy=20, hp=18, cy=36, cp=48, cr=-6, head=(-4, 6, 4), nk=(10, 32, 0), jaw=26, hR=(.40, .18, -.46), eR=(-.4, -1, .1), ax=S((.70, .40, -.55)), hL=(.10, .36, -.50), eL=(-.8, .9, 0), sh=C((.4, .1, -.9), (.9, 0, .4)), fL=(.54, .36, 0, 10, 0), fR=(.0, -.42, 0, -24, 24))
    p, m_ = throw(n, 21, 38, 45, (0, s), (8, c), (11, c), (17, a), (19, a), (21, e), (26, l), (29, l), (57, s), lead=.6, hip=(.16, 0, -.18), fL=(.54, .36, 0, 10, 0), fR=(.0, -.42, 0, -24, 8)); return thud(step(p, 'R', 47, 56, .05), 26, .03), {**m_, 'air': 1}
@clip('strike')
def _():   # somebody came too close: stabs low, tears the tusk out again
    n = 46; s = G1(); w = pose(hip=(-.08, -.04, -.18), hy=-32, hp=4, cy=-62, cp=8, cr=8, head=(0, 4, -4), nk=(-28, 8, 0), jaw=14, hR=(-.24, -.42, -.10), eR=(-.9, -.8, -.2), ax=S((.96, .10, .14)), hL=(.50, .16, -.24), eL=(-.4, 1, -.3), sh=C((.8, .1, .3)), **ST); e = pose(hip=(.20, .0, -.26), hy=14, hp=12, cy=26, cp=34, cr=-4, head=(0, 8, 0), nk=(8, 22, 0), jaw=40, hR=(.66, -.10, -.14), eR=(-.4, -1, .1), ax=S((.99, .04, -.06)), hL=(-.10, .42, -.28), eL=(-1, .6, 0), sh=C((-.3, .5, -.7), (.7, 0, -.3)), **LF); t = pose(hip=(.10, -.02, -.20), hy=-6, hp=6, cy=-14, cp=14, cr=4, head=(0, 0, -4), nk=(-6, 10, 0), jaw=30, hR=(.24, -.36, .02), eR=(-.7, -1, 0), ax=S((.90, .10, .42)), hL=(.36, .22, -.20), eL=(-.6, 1, 0), sh=C((.7, .1, .2)), **LF)
    p = seq(n, (0, s), (8, w), (11, w), (15, e), (20, e), (27, t), (31, t), (45, s), lead=.8); return step(step(p, 'L', 9, 15, .09), 'L', 34, 43, .06), dict(hit=15 / (n - 1))
@clip('victory', True)
def _():   # spear and claw to the sky, hops and howls
    n = 121; r = R1(); u = pose(hip=(0, 0, -.03), hp=-6, cy=0, cp=-18, head=(0, -34, 0), nk=(0, -24, 0), jaw=42, hR=(.08, -.30, .54), eR=(-.1, -1, -.1), ax=S((.25, -.20, .94)), hL=(.16, .36, .44), eL=(-.2, 1, -.3), sh=C((.1, .2, .98), (-.9, 0, .1)), fL=(.18, .38, 0, 14, 0), fR=(.02, -.40, 0, -18, 0)); p = seq(n, (0, r), (6, r), (20, u), (92, u), (110, r), (120, r), lead=.6); t = np.arange(n); k = bump(n, 22, 28, 82, 90); w = np.sin((t - 22) * 2 * np.pi / 20); j, d = k * np.maximum(0, w), k * np.maximum(0, -w); p = shift(p, hip=col(0, 0, .13 * j - .10 * d), hR=col(0, 0, .04 * j - .16 * d), hL=col(0, 0, .04 * j - .18 * d))
    for s in ('fL', 'fR'): f = p[s].copy(); f[:, 2] += .13 * j; f[:, 4] += 34 * j; p[s] = f
    return turn(p, body=pitch(6 * d), head=yaw(10 * k * np.sin(t * 2 * np.pi / 60))), {}
def finish(S_=.27):
    """the spear: thrown (under the ground), pulled out of the quiver by the left claw, given to the right"""
    f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); B = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i, l, c_ = [J['names'].index(x) for x in ('itemR', 'itemL', 'chest')]; bk = lambda v: np.array(v, float)[[1, 2, 0]]; hR, hL, b = bk(H('itemR')), bk(H('itemL')), bk(FIG['blade'])
    for c in J['clips']:
        if 'release' not in c: continue
        q = B[c['start']:c['start'] + c['frames']]; m = c['frames'] - 1; r, g, h = [round(c[x] * m) for x in ('release', 'draw', 'take')]; q[r + 1:g, i, 1, 3] -= 6.
        Rh = Ro.from_matrix(q[h, i, :, :3]); d0 = q[g, c_, :, :3] @ bk(nrm(V(-.12, .24, .96))); dh = Rh.apply(b); x = np.cross(dh, d0); s = np.linalg.norm(x); Rg = Ro.from_rotvec(x / s * np.arctan2(s, dh @ d0)) * Rh; dv = (Rg * Rh.inv()).as_rotvec()
        for j in range(g, h):
            e = (j - g) / (h - g); e = e * e * (3 - 2 * e); R = Ro.from_rotvec(dv * (1 - e)) * Rh; p = q[j, l, :, :3] @ hL + q[j, l, :, 3] - R.apply(b) * S_; own = q[j, i, :, :3] @ hR + q[j, i, :, 3]; w = np.clip((j - (h - 4)) / 4, 0, 1); w = w * w * (3 - 2 * w); p = p * (1 - w) + own * w; q[j, i, :, :3] = R.as_matrix(); q[j, i, :, 3] = p - R.apply(hR)
        a = q[h, l, :, :3] @ hL + q[h, l, :, 3]; o = q[h, i, :, :3] @ hR + q[h, i, :, 3]; print(c['name'], 'left claw off the shaft at the hand-over %.3f m, along it %.3f' % (np.linalg.norm(np.cross(a - o, dh)), (a - o) @ dh))
    B.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
