"""All movements of the human Rune Guard.  FIG=rune python rune.py [name ...] -> out/rune.json + .bin
A silent spell breaker under a closed helmet, in feathers and an ankle-long coat. He wastes nothing: a quiet stand, one short breath, then the rune hammer swings and STOPS dead in the air, and what flies on is the magic. Weapon only in the right hand, the left is a closed glove.
Hands and hammer are written in world directions (he looks along +X); P turns them into the heading of the chest. The hammer rolls in the fist so that a striking face leads."""
import sys
import umotion
from base import *
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: d = k[a]; d = (d, (0, 0, -1) if abs(d[2]) < .8 else (1, 0, 0)) if np.ndim(d[0]) == 0 else d; k[a] = (w(d[0]), w(d[1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def two(p, s=.45, on=1., sl=0.): return {**p, 's2': s, 'on2': on, 'sl': sl}      # the left hand holds the shaft s metres before the right one
def keys(n, *kv): t = [a for a, _ in kv]; return PchipInterpolator(t, [b for _, b in kv])(np.clip(np.arange(n), t[0], t[-1]))
AXE = nrm(V(*FIG['axe'])); BL = nrm(V(*FIG['blade']))
def shaft(R, T, p, loop, weight):
    """the halberd in the fist: turns about the shaft until the axe edge points where the pose wants it, slides by sl"""
    n = len(R); i = I('itemR'); hd = Ro.from_euler('Z', p['mis'][:, 1:2], degrees=True); ch = Ro.from_quat(p['chR']); F = hd * Ro.from_rotvec((hd.inv() * ch).as_rotvec() * p['mis'][:, 2:3])
    e = F.apply(Ro.from_quat(p['ax']).as_matrix()[:, :, 1]); d = R[:, i] @ BL; R[:, i] = frame(d, e) @ frame(BL, AXE).T; T[:, i] = T[:, i] + d * np.broadcast_to(np.asarray(p.get('sl', 0.), float), n)[:, None]
def skirt(R, T, p, loop, weight):
    """long heavy split skirt: the back lifts half as far as a short one, the front goes with the thigh a little more"""
    if not weight and not loop: return
    h = R[:, I('hips')]; m = np.swapaxes(h, 1, 2)
    for b, k in (('skirtF', 1.25), ('skirtB', .6)): R[:, I(b)] = h @ Ro.from_rotvec(Ro.from_matrix(m @ R[:, I(b)]).as_rotvec() * k).as_matrix()
def sink(R, T, p, loop, weight):
    """a dead man on his back: the front of the coat falls onto the legs instead of standing open"""
    if 'sink' in p: q = Ro.from_euler('Y', np.asarray(p['sink'], float)[:, None], degrees=True).as_matrix(); i = I('skirtF'); R[:, i] = q @ R[:, i]
INCOAT = [0.]
def incoat(R, T, p, loop, weight):
    """lying on his side the legs stay inside the long coat: thighs and knees are taken back almost to the straight leg, in the frame of the hips"""
    n = len(R); w = np.asarray(p['coat'], float) if 'coat' in p else np.full(n, INCOAT[0])
    if not w.any(): return
    h = R[:, I('hips')]
    for s, k, dn in (('L', .15, 6), ('R', .0, 28)):      # dn: the upper leg sinks onto the lower one
        t, c, f = (I(x + s) for x in ('thigh', 'shin', 'foot')); a = Ro.from_matrix(np.swapaxes(h, 1, 2) @ R[:, t]).as_rotvec(); b = Ro.from_matrix(np.swapaxes(R[:, t], 1, 2) @ R[:, c]).as_rotvec(); fo = np.swapaxes(R[:, c], 1, 2) @ R[:, f]
        R[:, t] = h @ (Ro.from_euler('X', (w * dn)[:, None], degrees=True) * Ro.from_rotvec(a * (1 - w * (1 - k))[:, None])).as_matrix(); T[:, c] = T[:, t] + np.einsum('nij,j->ni', R[:, t], H('shin' + s) - H('thigh' + s))
        R[:, c] = R[:, t] @ Ro.from_rotvec(b * (1 - w * (.75 - k))[:, None]).as_matrix(); T[:, f] = T[:, c] + np.einsum('nij,j->ni', R[:, c], H('foot' + s) - H('shin' + s)); R[:, f] = R[:, c] @ fo
    for x in ('skirtF', 'skirtB'): i = I(x); R[:, i] = h @ Ro.from_rotvec(Ro.from_matrix(np.swapaxes(h, 1, 2) @ R[:, i]).as_rotvec() * (1 - .9 * w)[:, None]).as_matrix()
umotion.EXTRA += [shaft, incoat, skirt, sink]
ST = dict(fL=(.09, .15, 0, 14, 0), fR=(-.04, -.16, 0, -20, 0)); LU = dict(fL=(.27, .15, 0, 4, 0), fR=(-.25, -.20, 0, -44, 0)); BK = dict(fL=(.22, .14, 0, 6, 0), fR=(-.28, -.19, 0, -46, 0)); FW = dict(fL=(.54, .14, 0, 2, 0), fR=(-.28, -.19, 0, -38, 42))
GF = ((.86, -.35, -.05), (.10, .10, .98)); HG = dict(hL=(.08, .10, -.52), eL=(-1, .7, 0), sh=((.15, -.15, -1), (1, -.25, .1)))
# standing: the hammer hangs at his side, head to the front and down
N1 = B(hip=(0, .02, -.008), hy=-3, hr=1.5, cy=2, cp=0, cr=-1, head=(4, 2, 0), nk=(2, 1, 0), hR=(.10, -.20, -.50), eR=(-1, -.9, 0), ax=((.76, -.32, -.56), (-.58, 0, -.80)), **HG, **ST)
N2 = lambda **q: N1(**{**dict(hy=3, hr=-1.5, hip=(0, -.028, -.010), cy=-3, cr=1, head=(-4, 2, 0), nk=(-2, 1, 0)), **q})
# guard: left side ahead, left fist low before him, the hammer upright at the right shoulder
G1 = B(hip=(-.01, 0, -.09), hy=-26, hp=3, cy=-36, cp=6, cr=1, head=(0, 4, 0), nk=(-16, 4, 0), hR=(.25, -.26, -.27), eR=(-.5, -1, -.1), ax=((.72, -.32, .61), (.60, 0, -.66)), hL=(.36, .08, -.24), eL=(-.3, 1, -.7), sh=GF, **LU)
G2 = lambda **q: G1(**{**dict(hip=(-.02, 0, -.08), cp=4, hR=(.17, -.27, -.40), ax=((.82, -.36, -.44), (-.4, 0, -.76))), **q})
G3 = lambda **q: G1(**{**dict(hip=(.03, 0, -.13), cp=11, hR=(.30, -.24, -.20), ax=((.84, -.24, .48), (.50, 0, -.80)), head=(1, 5, 0)), **q})
def breath(p0, n, seed, s=1.):
    """slow and even, like a man who counts; the heavy coat keeps him still"""
    L = lambda a, i: noise(n, a * s, seed * 31 + i, (1, 2)); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 60))); p = hold(p0, n)
    p = shift(p, hip=col(L(.004, 1), .007 * s * np.sin(u) + L(.003, 2), .003 * b), hR=col(L(.004, 3), 0, .006 * b), hL=col(L(.005, 4), 0, .006 * b)); return turn(p, hipR=roll(.7 * s * np.sin(u)), body=pitch(-1.3 * b) * roll(-.9 * s * np.sin(u - .4)) * yaw(L(1.2, 5)), head=yaw(L(2.6, 6)) * pitch(L(.8, 7) + .7 * b) * roll(.8 * s * np.sin(u - .9)), ax=pitch(1.5 * s * np.sin(u - .8)))
@clip('idle', True)
def _(): return breath(N1(), 121, 1), {}
@clip('idle2', True)
def _():   # lifts the hammer before the visor and reads the runes on its head
    n = 141; r = N1(); b = N1(hip=(0, .01, -.012), hy=2, cy=8, cp=3, head=(-10, 14, -3), nk=(-4, 9, 0), hR=(.34, .04, -.17), eR=(-.4, -1, -.4), ax=((.22, .30, .93), (.80, .50, -.35))); p = seq(n, (0, r), (12, r), (40, b), (96, b), (124, r), (140, r), lead=.6); d = breath(r, n, 2, .7); p = shift(p, hip=d['hip'] - r['hip']); k = bump(n, 42, 52, 84, 94); t = np.arange(n); return turn(p, ax=Ro.from_rotvec(V(.22, .30, .93)[None] * (np.radians(38) * k * np.sin(t * .09))[:, None]), head=yaw(5 * k * np.sin(t * .09)) * roll(3 * k * np.sin(t * .07))), {}
@clip('idle3', True)
def _():   # lets the hammer fall into motion once round the wrist, watches the field
    n = 121; p = breath(N2(), n, 3, .8); y = curve(n, (0, 0), (16, 0), (36, -34), (58, -34), (86, 28), (102, 28), (118, 0), (120, 0)); k = bump(n, 44, 52, 62, 72); w = 2 * np.pi * ramp(n, 46, 70); return turn(shift(p, hR=col(.03 * np.sin(w), -.05 * k, .05 * k)), body=yaw(.18 * y), head=yaw(y), ax=pitch(-np.degrees(w))), {}
@clip('ready', True)
def _(): return breath(G1(), 91, 4, .8), {}
@clip('ready2', True)
def _(): return breath(G2(), 97, 5, 1.), {}
@clip('ready3', True)
def _():   # shifts over the stance, the hammer sways like a pendulum that measures the enemy
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; p = breath(G3(), n, 6, .5); return turn(shift(p, hip=col(.035 * np.sin(u), 0, -.008 * np.cos(2 * u)), hR=col(-.02 * np.sin(u - .5), 0, .02 * np.sin(2 * u))), body=pitch(1.6 * np.sin(u - .4)), ax=yaw(9 * np.sin(2 * u - .5)) * pitch(4 * np.sin(u))), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, armR, armL): q = np.cos(u - a); return turn(shift(p, hip=col(.008 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-armR * np.cos(u), 0, .3 * armR * np.cos(2 * u + .7)), hL=col(armL * np.cos(u - .15), -.12 * armL * np.cos(u), .30 * armL * np.cos(u - .3))), hipR=yaw(-tw * np.cos(u)) * roll(-.8 * rl * q), body=yaw(1.2 * tw * np.cos(u - .25)) * roll(-.5 * rl * np.cos(u - a - .4)) * pitch(1.5 * np.cos(2 * u + .7)), head=yaw(-1.05 * tw * np.cos(u - .4)) * roll(.3 * rl * np.cos(u - a - .8)) * pitch(1.2 * np.cos(2 * u + 1.7)), ax=pitch(-40 * armR * np.cos(u - .6)))
@clip('walk', True)
def _(): p, v, u = go(N1(hip=(.02, 0, -.030), hy=0, hr=0, hp=2, cy=0, cr=0, cp=2, head=(0, 3, 0)), 35, 1.3, .62, .08, .03, .085, (6, -7), strike=-14, off=44); return tread(p, u, 2 * np.pi * .31, .020, .016, 5, 3, .11, .14), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.02, 0, -.08), hy=-10, hr=0, cy=-22, cp=7, head=(0, 4, 0), nk=(-10, 4, 0)), 35, 1.3, .64, .07, .03, .11, (9, -10), strike=-10, off=36); return tread(p, u, 2 * np.pi * .31, .022, .012, 4, 3, .02, .03), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(N1(hip=(.07, 0, -.03), hy=0, hr=0, hp=7, cy=0, cr=0, cp=11, head=(0, 2, 0), nk=(0, 6, 0), hR=(.12, -.22, -.40), eR=(-1, -.8, 0), ax=((.74, -.24, -.08), (0, 0, -1)), hL=(.14, .10, -.36), eL=(-1, .5, 0), sh=((.80, -.25, -.40), (.4, .1, .9))), 23, 4.1, .38, .20, .06, .10, (4, -5), strike=-6, off=56); return tread(p, u, 2 * np.pi * .18, .018, .036, 9, 5, .17, .19), dict(speed=v)
@clip('run2', True)
def _():   # hammer drawn back at the shoulder, ready to throw the blow
    p, v, u = go(G1(hip=(.08, 0, -.05), hy=-6, hp=8, cy=-18, cp=14, head=(0, 2, 0), nk=(-8, 7, 0), hR=(.06, -.30, -.12), ax=((-.20, -.42, .88), (.96, 0, .24)), hL=(.34, .02, -.22)), 23, 4.1, .38, .20, .06, .11, (5, -6), strike=-6, off=56); return tread(p, u, 2 * np.pi * .18, .018, .034, 7, 4, .04, .07), dict(speed=v)
# ------------------------------------------------ blows: the hammer stops, the magic flies on
BM = dict(hy=-38, cy=-60, nk=(-26, 4, 0)); LB = dict(hL=(-.14, .24, -.34), eL=(-1, .5, 0), sh=((.45, -.05, -.85), (.85, .1, .45)))
def stop(p, i, a=1.): n = len(p['hip']); q = tremble(n, 1., i) * bump(n, i, i + 1, i + 3, i + 9); return turn(shift(p, hip=col(-.012 * a * bump(n, i, i + 2, i + 3, i + 9), 0, 0), hR=col(-.03 * a * bump(n, i, i + 2, i + 3, i + 10), 0, .006 * a * q)), body=pitch(-2.5 * a * bump(n, i, i + 2, i + 3, i + 10)), ax=pitch(3.5 * a * q))
def go_in(p, a, b, back, n, h=.07): return step(step(p, 'L', a, b, h), 'L', back, n - 3, .05)
@clip('attack')
def _():   # over the shoulder and forward, as if he threw the head off the shaft
    n = 44; s = G1(); w = P(**BM, hip=(-.10, 0, -.07), hp=-3, cp=-8, cr=6, head=(0, 2, 0), hR=(-.08, -.22, .16), eR=(-.4, -1, -.4), ax=((-.80, -.05, .30), (.35, 0, .94)), hL=(.42, .02, -.10), eL=(-.2, 1, -.5), sh=GF, **BK); m = P(hip=(.04, 0, -.09), hy=-18, hp=2, cy=-28, cp=3, cr=3, head=(0, 3, 0), hR=(.18, -.14, .26), eR=(-.2, -1, -.2), ax=((.05, .0, 1), (1, 0, -.05)), hL=(.20, .14, -.26), eL=(-1, .7, 0), sh=GF, **FW); e = P(hip=(.17, .0, -.17), hy=-2, hp=9, cy=6, cp=16, head=(0, 5, 0), nk=(3, 7, 0), hR=(.50, .06, -.02), eR=(-.2, -1, -.4), ax=((.93, .06, .36), (.36, 0, -.93)), **LB, **FW)
    p = seq(n, (0, s), (10, w), (13, w), (15, m), (18, e), (25, e), (n - 1, s), lead=.8); return stop(go_in(p, 12, 17, 31, n), 18), dict(hit=18 / (n - 1))
@clip('attack2')
def _():   # drives the hammer into the ground, the wave runs on along the floor
    n = 48; s = G1(); w = P(hip=(-.05, 0, .0), hy=-22, hp=-5, cy=-34, cp=-15, cr=5, head=(0, 4, 0), nk=(-16, -4, 0), hR=(.08, -.06, .44), eR=(-.1, -1, .0), ax=((-.55, .02, .83), (.83, 0, .55)), hL=(.36, .06, -.04), eL=(-.2, 1, -.4), sh=GF, **BK); m = P(hip=(.10, 0, -.14), hy=-10, hp=6, cy=-14, cp=10, cr=2, head=(0, 8, 0), hR=(.42, -.02, .18), eR=(-.1, -1, -.2), ax=((.66, .0, .75), (.75, 0, -.66)), hL=(.10, .22, -.34), eL=(-1, .6, 0), sh=GF, **FW); e = P(hip=(.20, .02, -.50), hy=6, hp=22, cy=14, cp=54, cr=-3, head=(2, 18, 0), nk=(6, 28, 0), hR=(.32, .02, -.49), eR=(-.6, -1, .3), ax=((.70, .02, -.71), (-.71, 0, -.70)), hL=(-.10, .30, -.30), eL=(-1, .5, .2), sh=((.45, -.05, -.85), (.85, .1, .45)), fL=(.54, .14, 0, 2, 0), fR=(-.28, -.19, 0, -30, 60))
    p = seq(n, (0, s), (10, w), (14, w), (17, m), (20, e), (30, e), (n - 1, s), lead=.8); p = go_in(p, 13, 19, 35, n, .10); return thud(p, 21, .022, .03), dict(hit=21 / (n - 1))
@clip('attack3')
def _():   # two steps, two sweeps: the first one gathers, the second one throws
    n = 54; s = G1(); w = P(**BM, hip=(-.05, -.02, -.10), hp=3, cp=5, cr=5, head=(-4, 4, 0), hR=(-.14, -.34, -.14), eR=(-.8, -.6, -.2), ax=((-.45, -.82, .32), (.86, -.50, 0)), hL=(.40, -.06, -.22), eL=(-.2, 1, -.6), sh=GF, **BK); a = P(hip=(.10, .02, -.15), hy=16, hp=5, cy=40, cp=10, cr=-4, head=(12, 4, 0), nk=(26, 5, 0), hR=(.26, .32, -.18), eR=(.1, -1, -.2), ax=((-.10, .95, .26), (-.98, -.12, 0)), hL=(-.10, .24, -.38), eL=(-1, .5, 0), sh=GF, fL=(.40, .14, 0, 14, 0), fR=(-.28, -.19, 0, -20, 40)); e = P(hip=(.20, -.02, -.16), hy=8, hp=6, cy=-22, cp=10, cr=3, head=(-3, 4, 0), nk=(-12, 5, 0), hR=(.50, -.16, -.06), eR=(-.2, -1, -.4), ax=((.90, -.34, .22), (-.38, -.92, 0)), hL=(-.06, .28, -.26), eL=(-1, .5, 0), sh=GF, fL=(.40, .14, 0, 14, 40), fR=(.50, -.16, 0, -4, 0))
    p = seq(n, (0, s), (8, w), (10, w), (17, a), (20, a), (27, e), (33, e), (n - 1, s), lead=.8); p = step(step(step(step(p, 'L', 9, 15, .07), 'R', 19, 26, .08), 'R', 37, 45, .06), 'L', 44, 52, .05); return stop(p, 27), dict(hit=27 / (n - 1))
@clip('attack4')
def _():   # from below: the hammer swings past his knee and up, the magic leaps
    n = 44; s = G2(); w = P(hip=(-.08, -.02, -.17), hy=-36, hp=6, cy=-52, cp=15, cr=8, head=(0, 2, 0), nk=(-22, 8, 0), hR=(-.30, -.20, -.34), eR=(-1, -.4, .3), ax=((-.80, -.20, -.40), (.42, 0, -.85)), hL=(.38, .0, -.24), eL=(-.2, 1, -.6), sh=GF, **BK); m = P(hip=(.06, 0, -.17), hy=-12, hp=6, cy=-18, cp=12, cr=2, head=(0, 3, 0), hR=(.16, -.10, -.52), eR=(-.8, -1, 0), ax=((.52, .0, -.85), (.85, 0, .52)), hL=(.10, .20, -.36), eL=(-1, .7, 0), sh=GF, **FW); e = P(hip=(.16, .0, -.08), hy=2, hp=0, cy=12, cp=-6, cr=-3, head=(0, -4, 0), nk=(6, -5, 0), hR=(.44, .06, .10), eR=(-.1, -1, -.5), ax=((.62, .06, .78), (-.78, 0, .62)), **LB, **FW)
    p = seq(n, (0, s), (10, w), (12, w), (15, m), (19, e), (25, e), (n - 1, s), lead=.7); return stop(go_in(p, 12, 17, 31, n), 19), dict(hit=19 / (n - 1))
@clip('attack5')
def _():   # short and straight: the head of the hammer is pushed forward like a bolt, hardly any windup
    n = 38; s = G1(); w = P(**BM, hip=(-.09, 0, -.12), hp=2, cp=5, cr=4, head=(0, 4, 0), hR=(-.06, -.18, -.16), eR=(-1, -.6, -.2), ax=((.92, .16, .34), (.34, 0, -.92)), hL=(.42, .0, -.16), eL=(-.2, 1, -.6), sh=GF, **BK); e = P(hip=(.18, .0, -.16), hy=0, hp=8, cy=8, cp=14, head=(0, 4, 0), nk=(4, 6, 0), hR=(.52, .08, -.04), eR=(-.2, -1, -.4), ax=((.995, .04, .08), (.08, 0, -.995)), **LB, **FW)
    p = seq(n, (0, s), (8, w), (10, w), (14, e), (21, e), (n - 1, s), lead=.8); return stop(go_in(p, 9, 14, 25, n), 14, 1.3), dict(hit=14 / (n - 1))
@clip('attack6')
def _():   # the full circle over his head, then forward
    n = 54; s = G1(); q = P(hip=(-.02, .0, -.05), hy=-14, hp=0, cy=-16, cp=-3, cr=0, head=(0, 3, 0), nk=(-8, 0, 0), hR=(.10, -.06, .42), eR=(-.1, -1, 0), ax=((.60, .60, .30), (0, 0, -1)), hL=(.40, .04, -.16), eL=(-.2, 1, -.6), sh=GF, **LU); e = P(hip=(.19, .02, -.18), hy=4, hp=9, cy=22, cp=16, cr=-4, head=(2, 5, 0), nk=(10, 7, 0), hR=(.44, .18, -.06), eR=(.0, -1, -.4), ax=((.93, .30, .12), (-.30, .93, 0)), **LB, **FW); w = P(hip=(-.05, -.02, -.07), hy=-34, hp=0, cy=-56, cp=0, cr=5, head=(-2, 3, 0), nk=(-26, 2, 0), hR=(-.04, -.30, .14), eR=(-.5, -1, -.3), ax=((-.55, -.80, .22), (.82, -.56, 0)), hL=(.40, .0, -.14), eL=(-.2, 1, -.6), sh=GF, **BK)
    p = seq(n, (0, s), (8, q), (17, q), (22, w), (23, w), (28, e), (35, e), (n - 1, s), lead=.7); c = ramp(n, 7, 20); d = bump(n, 6, 9, 18, 22); f = 2 * np.pi * c; p = shift(p, hR=col(.07 * d * np.cos(f), .07 * d * np.sin(f), 0)); p = turn(p, ax=yaw(360 * c), body=roll(-4 * d * np.sin(f)) * pitch(3 * d * np.cos(f))); return stop(go_in(p, 22, 27, 40, n), 28), dict(hit=28 / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 13, (-.032, .008, -.018), -7, -6, 3, -8, jaw=0), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.012, -.032, -.018), 7, 5, -6, 9, jaw=0), {}
@clip('hithard')
def _():
    n = 28; F = dict(fL=(.14, .14, 0, 6, 0), fR=(-.50, -.22, 0, -46, 10)); b = G1(hip=(-.18, .0, -.11), hy=-34, hp=-4, cy=-54, cp=-8, cr=8, head=(-12, -10, 8), nk=(-30, -8, 6), hR=(.06, -.28, -.14), ax=((-.20, -.45, .85), (.9, 0, .2)), hL=(.36, .16, -.06), **F); g = G1(hip=(-.14, .0, -.20), cp=18, head=(2, 10, -2), hR=(.16, -.16, -.36), **F)
    return step(step(step(seq(n, (0, G1()), (5, b), (8, b), (16, g), (19, g), (n - 1, G1()), lead=.4), 'R', 0, 5, .06), 'R', 19, 25, .05), 'L', 1, 7, .05), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.05, 0, -.14), hy=-10, cy=-10, cp=2, head=(0, 7, 0), nk=(-4, 5, 0), hR=(.36, .02, .02), eR=(-.1, -1, -.4), ax=((-.10, .88, .46), (.98, .1, 0)), hL=(.30, .02, -.12), eL=(-.1, 1, -.6)), 15, 10, -.04, -3, -4), {}      # hammer across before the visor
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.05, .02, -.12), hy=-30, cy=-50, cp=6, cr=3, head=(-2, 6, 0), nk=(-24, 5, 0), hL=(.34, -.10, .06), eL=(-.1, 1, -.7), sh=((.25, -.40, .88), (-.85, .3, .35)), hR=(.06, -.20, -.40), ax=((.80, -.25, .50), (.5, 0, -.85))), 15, 10, -.04, 6, -2), {}      # the strapped forearm catches it
# ------------------------------------------------ dying
FA = dict(eR=(0, -1, .3), ax=((.80, -.60, 0), (.6, .8, 0)))
@clip('death', land=34 / FPS)
def _():   # sinks on both knees, props himself on the hammer, falls forward without a sound
    n = 68; a = P(hip=(.0, .0, -.18), hy=-4, hp=4, cy=-4, cp=18, head=(0, 22, 4), nk=(0, 14, 0), hR=(.26, -.12, -.40), ax=((.35, -.1, -.93), (-.9, 0, -.35)), hL=(.14, -.06, -.38), eL=(-.6, 1, 0), sh=((.3, -.92, -.15), (.1, -.1, .98)), fL=(.14, .16, 0, 14, 0), fR=(-.14, -.18, 0, -18, 30)); b = P(hip=(.04, .0, -.53), hy=-4, cy=-4, cp=30, cr=4, head=(-4, 38, 8), nk=(0, 28, 4), hR=(.32, -.06, -.34), ax=((.30, -.1, -.94), (-.9, 0, -.3)), hL=(.20, -.04, -.40), eL=(-.5, 1, 0), sh=((.3, -.92, -.15), (.1, -.1, .98)), fL=(-.32, .14, .05, 8, 78), fR=(-.36, -.16, .05, -10, 78)); f = pose(hip=(.30, .03, -.93), hp=78, cp=80, cr=6, head=(40, 74, 24), nk=(18, 78, 10), cf=1, hR=(.24, -.28, .36), **FA, hL=(-.10, .30, -.20), eL=(0, 1, .2), sh=((0, .2, -1), (1, 0, 0)), fL=(-.56, .16, .06, 14, 80), fR=(-.60, -.17, .06, -16, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (8, a), (11, a), (19, b), (25, b), (34, {**g, 'hdR': f['hdR']}), (40, g), (n - 1, g), lead=.4); return p, {}
@clip('death2', land=23 / FPS)
def _():   # thrown on his back
    n = 62; a = P(hip=(-.16, 0, -.04), hy=-14, hp=-14, cy=-20, cp=-28, cr=5, head=(-4, -28, 6), nk=(-8, -26, 2), hR=(.16, -.30, .0), eR=(-.2, -1, -.2), ax=((.30, -.50, .80), (.9, 0, -.3)), hL=(.34, .26, .16), eL=(-.2, 1, -.4), sh=((.6, .35, .7), (-.5, -.2, .75)), fL=(.24, .16, .12, 10, 0), fR=(-.24, -.20, 0, -30, 20)); f = pose(hip=(-.62, .04, -.90), hy=4, hp=-84, cy=6, cp=-86, cr=-4, head=(26, -80, -20), nk=(12, -84, -10), cf=1, hR=(.10, -.40, .06), **FA, hL=(.24, .34, .10), eL=(0, 1, .3), sh=((0, 0, 1), (.8, .5, 0)), fL=(.27, .17, .05, 26, -30), fR=(.22, -.17, .05, -24, -40)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (6, a), (9, a), (23, {**g, 'hdR': f['hdR']}), (29, g), (n - 1, g), lead=.3); p = shift(p, hip=col(0, 0, .03 * bump(n, 23, 26, 26, 31))); p['sink'] = keys(n, (0, 0), (15, 0), (27, 36), (31, 31), (38, 33), (n - 1, 33)); return p, {}
@clip('death3', land=27 / FPS)
def _():   # turns away from the blow and drops on his left side
    n = 66; a = P(hip=(.0, .03, -.12), hy=-4, hp=4, cy=20, cp=14, cr=-12, head=(40, 8, -14), nk=(30, 8, -10), hR=(.30, .06, -.30), eR=(-.1, -1, -.3), ax=((.70, .60, -.20), (0, 0, 1)), hL=(-.04, .22, -.42), eL=(-1, .5, 0), sh=((.1, .1, -1), (1, .1, .1)), fL=(.18, .18, 0, 24, 0), fR=(-.14, -.18, .03, -10, 40)); f = pose(hip=(.04, .30, -.88), hy=40, hp=6, hr=-82, cy=36, cp=4, cr=-84, head=(52, 0, -90), nk=(44, 2, -86), cf=1, hR=(.40, .0, .10), eR=(-.2, -.3, .9), ax=((.90, .40, 0), (-.4, .9, 0)), hL=(.40, .10, .06), eL=(-.2, .2, -1), sh=((0, .1, 1), (.9, .3, 0)), fL=(.68, -.48, .05, 30, 60), fR=(.62, -.54, .20, 30, 60)); INCOAT[0] = 1.; g = settle(f, 'death3', .4, 200); INCOAT[0] = 0.
    p = seq(n, (0, G1()), (8, a), (12, a), (27, {**g, 'hdR': f['hdR']}), (33, g), (n - 1, g), lead=.5); p['coat'] = ramp(n, 9, 23); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # one slow, straight arm to the sky, and he keeps it there
    n = 121; r = N1(); u = P(hip=(.0, 0, .0), hp=-3, cy=-8, cp=-9, head=(4, -14, 0), nk=(0, -11, 0), hR=(.12, -.06, .54), eR=(-.1, -1, -.2), ax=((.06, .06, .99), (.99, 0, -.06)), hL=(.10, .16, -.46), eL=(-1, .8, 0), sh=((.15, -.15, -1), (1, -.25, .1)), fL=(.13, .18, 0, 14, 0), fR=(-.06, -.19, 0, -20, 0)); p = seq(n, (0, r), (8, r), (28, u), (92, u), (112, r), (120, r), lead=.7); k = bump(n, 30, 38, 80, 90); t = np.arange(n); return turn(shift(p, hR=col(0, 0, .02 * k * np.sin(t * .22))), body=pitch(-1.4 * k * np.sin(t * .22)), head=yaw(7 * k * np.sin(t * .11))), {}
@clip('victory2', True)
def _():   # goes down on one knee, hammer head on the ground, helmet bowed: the spell is broken
    n = 131; r = N1(); u = P(hip=(.06, 0, -.40), hy=-4, hp=6, cy=-4, cp=22, head=(0, 28, 0), nk=(0, 22, 0), hR=(.34, -.10, -.36), eR=(-.5, -1, 0), ax=((.24, .02, -.97), (-.97, 0, -.24)), hL=(.28, .0, -.36), eL=(-.4, 1, 0), sh=((.70, -.15, -.68), (.68, -.2, .70)), fL=(.34, .15, 0, 6, 0), fR=(-.30, -.16, .03, -8, 74)); p = seq(n, (0, r), (6, r), (30, u), (92, u), (120, r), (130, r), lead=.6); d = breath(r, n, 9, .8); return thud(step(step(shift(p, hip=d['hip'] - r['hip']), 'L', 8, 24, .05), 'L', 100, 116, .05), 30, .006), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = breath(N1(hip=(-.02, 0, -.01), hy=0, hr=0, cy=0, cr=0, cp=-9, head=(0, -18, 0), nk=(0, -13, 0)), n, 41, .7); return turn(shift(p, hip=col(-.03 * k, 0, -.02 * k), hL=col(.08 * k, 0, .14 * k), hR=col(-.03 * k, 0, .05 * k)), body=pitch(-3 * k)), {}
@clip('panic', True)
def _():
    m = 21; q, v, u = go(N1(hip=(.09, 0, -.04), hy=0, hr=0, hp=10, cy=0, cr=0, cp=16, head=(0, -2, 0), nk=(0, 7, 0), hR=(.10, -.20, -.36), eR=(-1, -.6, 0), ax=((.80, -.30, .20), (0, 0, -1)), hL=(.16, .14, -.24), eL=(-1, .5, .1), sh=((.85, -.25, -.10), (.1, .1, .98))), m, 5.3, .33, .24, .06, .10, (4, -5), strike=-4, off=60); q = tread(q, u, 2 * np.pi * .17, .02, .042, 12, 6, .20, .26); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 20, 38, 48); return turn(p, body=yaw(18 * k), head=yaw(42 * k)), dict(speed=v)
@clip('brace', True)
def _():   # kneels behind the planted hammer
    n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.02, 0, -.43), hp=10, cp=30, head=(0, 30, 0), nk=(0, 30, 0), hR=(.34, -.02, -.24), eR=(-.4, -1, 0), ax=((.24, .04, -.97), (-.97, 0, -.24)), hL=(.36, -.02, .06), eL=(-.1, 1, -.4), sh=((.25, -.60, .75), (-.7, .3, .55)), fL=(.30, .16, 0, 8, 0), fR=(-.38, -.16, .02, -8, 62)), n); return turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3))), body=pitch(t(1.2, 7)), head=roll(t(2, 8))), {}
LO = P(hip=(0, 0, .02), cp=-6, hR=(.10, -.42, .02), eR=(-.5, -1, -.2), ax=((.5, -.6, .6), (.8, 0, -.6)), hL=(.12, .42, .06), eL=(-.5, 1, -.2), sh=((.35, .92, .1), (.9, -.35, 0)), fL=(.10, .16, .30, 8, 30), fR=(-.10, -.18, .32, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
