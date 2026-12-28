"""All movements of the Rib Archer of the Nightsworn.  FIG=rib python rib.py [name ...] -> out/rib.json + .bin
A dead man on dry sinews with a crossbow of ribs: stands as if nailed, snaps into place, shoots without breathing. The left hand draws the next bone bolt over the right shoulder.
P(...): hands from the shoulders and all directions in world directions (he looks along +X). bore = where the crossbow points, top = its upper side. The bolt is joint 13 (itemL): BOLT = [(picture, 'groove' | 'gone' | 'hand')]."""
import sys
import umotion, clips
from base import *
_items = clips.items
def items(name, R, T, loop):      # the check that no weapon goes through the floor looks at the crossbow alone; a bolt in its groove stays there
    a, b = I('itemL'), I('itemR'); on = (np.abs(R[:, a] - R[:, b]).max((1, 2)) < 1e-6) & (np.abs(T[:, a] - T[:, b]).max(1) < 1e-6); r, t = R[:, a].copy(), T[:, a].copy(); c = I('head'); R[:, a], T[:, a] = R[:, c], T[:, c]; _items(name, R, T, loop); R[:, a], T[:, a] = np.where(on[:, None, None], R[:, b], r), np.where(on[:, None], T[:, b], t)
clips.items = items
def P(bore=(1, 0, 0), top=(0, 0, 1), fd=(1, 0, 0), fu=(0, 0, 1), **k):
    """fd, fu: free left hand: line through the fist, side its palm looks to"""
    r = Ro.from_euler('Z', -k.get('cy', 0), degrees=True) if not k.get('cf') else Ro.identity(); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    o = lambda d, e: (lambda d, e: (w(d), w(nrm(e - d * (e @ d)))))(nrm(V(*d)), V(*e)); k['ax'] = o(bore, top); k['sh'] = o(fd, fu); return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def two(p, on=1., s2=.09, o2=.066): return {**p, 'on2': on, 's2': s2, 'o2': o2}
def bolt_(R, T, p, loop, weight):
    n = len(R); iL, iR = I('itemL'), I('itemR'); g = T[:, iL].copy(); W = R[:, iL].copy(); ap = lambda M, v: np.einsum('nij,j->ni', M, v); Rg, Tg = R[:, iR].copy(), T[:, iR] + ap(R[:, iR], H('itemL') - H('itemR')); Th = g - ap(W, V(*FIG['bolt']) - H('itemL')); st = p.get('bolt', [(0, 'groove')]); RB, TB = Rg.copy(), Tg.copy()
    for (t, k), e in zip(st, [x[0] for x in st[1:]] + [n]):
        if k == 'hand': RB[t:e], TB[t:e] = W[t:e], Th[t:e]
        if k == 'gone': RB[t:e], TB[t:e] = np.eye(3), V(0, 0, -6.) + 0 * TB[t:e]
    for (t, k), (_, kb) in zip(st[1:], st):
        if k == 'groove' and kb == 'hand':
            for i, f in ((t - 3, .25), (t - 2, .5), (t - 1, .75)):
                a, b = Ro.from_matrix(RB[i]), Ro.from_matrix(Rg[i]); RB[i] = (Ro.from_rotvec((b * a.inv()).as_rotvec() * f) * a).as_matrix(); TB[i] = TB[i] * (1 - f) + Tg[i] * f
    R[:, iL], T[:, iL] = RB, TB
umotion.EXTRA.append(bolt_)
FT = dict(fL=(.12, .22, 0, 6, 0), fR=(.06, -.26, 0, -20, 0)); FA = dict(fL=(.30, .19, 0, 4, 0), fR=(-.14, -.24, 0, -48, 0))
def dead(p0, n, seed, s=1., every=16):
    """instead of breathing: stands like nailed, sways as one stiff piece, now and then a joint snaps over"""
    L = lambda a, i: noise(n, a * s, seed * 31 + i, (1, 2)); K = lambda a, i, e=every: ticks(n, a * s, seed * 17 + i, e); p = hold(p0, n)
    p = shift(p, hip=col(L(.009, 1), L(.014, 2), -.5 * np.abs(L(.007, 3))), hR=col(K(.008, 4), K(.008, 5), K(.010, 6)), hL=col(K(.010, 7), K(.008, 8), K(.012, 9)), mis=col(np.abs(K(6, 10, 11)), 0, 0)); p = turn(p, hipR=roll(L(1.0, 11)), body=yaw(K(2., 12)) * pitch(L(1.2, 13)) * roll(L(1.3, 14) + K(1.0, 15)), head=yaw(K(7, 16)) * pitch(K(4, 17)) * roll(K(6, 18))); p['ax'] = (Ro.from_quat(p['ax']) * pitch(K(2., 19))).as_quat(); return p
def chatter(n, a, b, amp=11): return amp * (.5 + .5 * np.sin(np.arange(n) * 2.6)) * bump(n, a, a + 2, b - 2, b)
def rattle(p, i, a=1.): n = len(p['hip']); t = np.maximum(0, np.arange(n) - i); r = a * np.exp(-t / 2.6) * np.sin(t * 2.1) * (np.arange(n) >= i); return turn(shift(p, hip=col(-.012 * r, 0, .010 * r), hR=col(-.03 * r, 0, .02 * r), mis=col(16 * np.abs(r), 0, 0)), body=pitch(-3 * r) * yaw(3 * r), head=pitch(7 * r) * roll(6 * r))
R1 = B(hip=(0, 0, -.03), hy=-4, hp=2, hr=2, cy=-8, cp=12, cr=4, head=(6, 14, -10), nk=(2, 20, -2), jaw=9, hR=(.24, .06, -.36), eR=(-.7, -1, .1), bore=(.90, .38, -.20), hL=(.30, -.10, -.36), eL=(-.6, 1, .1), **FT)
R2 = B(hip=(0, -.03, -.02), hy=4, hr=4, cy=6, cp=8, cr=7, head=(-8, 10, 12), nk=(-2, 16, 6), jaw=12, hR=(.18, -.04, -.22), eR=(-.5, -1, -.3), bore=(-.28, .22, .93), top=(-.92, -.25, -.2), hL=(.08, .10, -.50), eL=(-.8, 1, 0), fd=(.2, 0, -1), fu=(0, -1, 0), fL=(.14, .22, 0, 10, 0), fR=(-.02, -.26, 0, -26, 0))
G1 = B(hip=(.02, 0, -.09), hy=-22, hp=4, cy=-30, cp=14, cr=3, head=(-3, 8, 9), nk=(-14, 18, 5), jaw=6, hR=(.27, .10, -.12), eR=(-.4, -1, -.35), bore=(1, .02, -.04), top=(0, -.06, 1), hL=(.36, -.16, -.12), eL=(-.2, .7, -1), **FA)
G2 = lambda **q: G1(**{**dict(hip=(.0, 0, -.06), cp=10, head=(4, 12, -4), hR=(.26, .06, -.30), bore=(.95, .10, -.30), eR=(-.7, -1, 0)), **q})
@clip('idle', True)
def _(): return two(dead(R1(), 91, 1)), {}
@clip('idle2', True)
def _(): n = 121; k = bump(n, 30, 52, 74, 80); p = dead(R2(), n, 2, .8); return turn(shift(p, hip=col(0, 0, -.03 * k), mis=col(14 * k + chatter(n, 80, 96), 0, 0)), body=pitch(10 * k), head=pitch(26 * k) * roll(12 * k)), {}      # crossbow against the shoulder; the skull sinks and jerks up again
@clip('idle3', True)
def _():   # the skull turns much too far round to the back, step by step, while the crossbow stays where it is
    n = 131; y = curve(n, (0, 0), (18, 0), (23, 40), (38, 41), (43, 85), (56, 86), (62, 128), (84, 129), (92, 40), (100, 38), (106, 0), (130, 0)); return two(turn(shift(dead(R1(), n, 3, .6), mis=col(chatter(n, 64, 84, 9), 0, 0)), head=yaw(y) * roll(-.08 * y), body=yaw(.12 * y))), {}
@clip('ready', True)
def _(): return two(dead(G1(), 71, 4, .8, 14)), {}
@clip('ready2', True)
def _(): return two(dead(G2(), 81, 5, 1., 12)), {}
@clip('ready3', True)
def _():   # follows a target along the weapon in three jerks
    n = 111; y = curve(n, (0, 0), (12, 0), (16, 13), (36, 14), (41, -14), (66, -15), (71, 6), (88, 6), (93, 0), (110, 0)); p = dead(G1(), n, 6, .6); p = turn(p, hipR=yaw(.35 * y), body=yaw(y), head=yaw(.7 * y), ax=yaw(y)); p['mis'] = p['mis'] + col(0, y, 0); return two(p), {}
# ------------------------------------------------ going
def go(base, n, v, duty, lift, x0, dy, yw, bob, sway, tw, **k):
    p, v = gait(base, n, v * duty * (n - 1) / FPS / 2, duty, lift, x0, dy=dy, yw=yw, **k); u = np.arange(n) / (n - 1) * 2 * np.pi; a = 2 * np.pi * duty / 2
    p = shift(p, hip=col(.01 * np.cos(2 * u), sway * np.cos(u - a), bob * np.cos(2 * (u - a) + .5) - .3 * bob * np.cos(u - a)), hR=col(0, 0, .5 * bob * np.cos(2 * u - .6)), hL=col(-.3 * bob * np.cos(u), 0, .5 * bob * np.cos(2 * u - .6)), mis=col(5 + 5 * np.cos(2 * u), 0, 0)); return turn(p, hipR=yaw(-tw * np.cos(u)) * roll(-4 * np.cos(u - a)), body=yaw(.7 * tw * np.cos(u - .2)) * roll(5 * np.cos(u - a)) * pitch(2.5 * np.cos(2 * u)), head=roll(-7 * np.cos(u - a - .5)) * pitch(4 * np.cos(2 * u - .8)) * yaw(ticks(n, 4, 8, 9))), dict(speed=v)
@clip('walk', True)
def _(): p, e = go(R1(hip=(.02, 0, -.06), cp=16), 35, 1.25, .62, .07, .0, .13, (4, -14), .016, .030, 6, strike=-10, off=34); return two(p), e
@clip('walk2', True)
def _(): p, e = go(G2(hip=(.02, 0, -.11), cp=18, hy=-14), 33, 1.25, .64, .06, .0, .15, (4, -20), .010, .026, 5, strike=-6, off=28); return two(p), e
@clip('run', True)
def _(): p, e = go(P(hip=(.05, 0, -.08), hp=12, cy=-14, cp=30, head=(0, 6, 4), nk=(-4, 26, 2), jaw=16, hR=(.22, .06, -.32), eR=(-.9, -1, .2), bore=(.80, .50, -.34), hL=(.28, -.10, -.32), eL=(-.7, 1, .1)), 21, 3.6, .38, .17, .02, .09, (2, -6), .034, .024, 11, strike=-8, off=55); return two(p), e
@clip('run2', True)
def _():   # crossbow in one fist, the other arm rows
    p, e = go(P(hip=(.05, 0, -.08), hp=12, cy=-4, cp=26, head=(0, -4, -6), nk=(0, 18, -3), jaw=26, hR=(-.02, -.18, -.44), eR=(-1, -.8, .2), bore=(.86, -.25, -.45), top=(.4, -.3, .86), hL=(.10, .14, -.36), eL=(-1, .8, 0), fd=(.6, -.2, .6), fu=(.2, -1, 0)), 22, 3.6, .38, .17, .02, .09, (2, -6), .034, .024, 13, strike=-8, off=55); n = len(p['hip']); u = np.arange(n) / (n - 1) * 2 * np.pi; return shift(p, hL=col(-.20 * np.cos(u), 0, .07 * np.cos(2 * u)), hR=col(.10 * np.cos(u), 0, .03 * np.cos(2 * u))), e
# ------------------------------------------------ shots
GRAB, FREE = dict(head=(26, 2, -26), nk=(12, 4, -14), hL=(-.20, -.35, .17), eL=(.5, .5, 1), fd=(.1, .28, -.95), fu=(-1, .1, 0)), dict(head=(16, 8, -14), nk=(6, 10, -8), hL=(.24, -.12, .06), eL=(.1, 1, .1), fd=(.8, -.1, -.6), fu=(-.6, 0, -.8))
NS, HS = 60, 14
def shot(kv, hit=HS, n=NS, up=6., load=(28, 33, 36, 46, 49, 54), a=1., lead=.6):
    """load: leaves the stock .. at the quiver .. out of it, at the groove .. lets go, back under the stock"""
    p = seq(n, *kv, lead=lead); t = np.arange(n); a_, b, c, d, e, f = load; k = np.maximum(0, t - hit); r = a * np.exp(-k / 2.6) * np.cos(k * .6) * (t >= hit); on = 1 - ramp(n, a_ - 5, a_) + ramp(n, d - 5, d); top = ramp(n, d - 5, d - 4) * (1 - ramp(n, e, f)); hop = bump(n, e, (e + f) / 2, (e + f) / 2, f)
    p = turn(shift(p, hip=col(-.022 * r, 0, -.004 * r), hR=col(-.055 * r, 0, .02 * r)), ax=pitch(-up * r), body=pitch(-4 * r) * yaw(-4 * r), head=pitch(5 * r)); p = rattle(p, hit + 2, .35 * a); p = {**p, 'bolt': [(0, 'groove'), (hit, 'gone'), (b, 'hand'), (e, 'groove')]}; return two(p, on, .09 + .035 * top, .066 + .067 * top + .0 * hop), dict(hit=hit / (n - 1), release=hit / (n - 1), draw=b / (n - 1))
LOAD = lambda **q: G1(**{**dict(hip=(-.02, 0, -.05), cy=-16, cp=6, cr=-3, head=(10, 6, -8), nk=(2, 8, -4), hR=(.26, .10, -.34), bore=(.95, .12, -.10), eR=(-.7, -1, 0), jaw=10), **q})
@clip('attack')
def _():   # steps into the aim, dead still, shot; the next bolt comes over the shoulder
    s = G1(); a = G1(hip=(.05, 0, -.11), cp=16, head=(-3, 9, 13), hR=(.28, .10, -.03), jaw=2); return shot([(0, s), (6, a), (15, a), (22, G1(cp=8, hip=(-.02, 0, -.08))), (29, LOAD()), (33, LOAD(**GRAB)), (36, LOAD(**GRAB)), (41, LOAD(**FREE)), (49, LOAD(head=(6, 24, 6), nk=(0, 24, 4))), (54, G2()), (NS - 1, s)])
@clip('attack2')
def _():   # from the hip: jerks the weapon round and lets fly
    s = G2(); a = G2(hip=(.06, .02, -.10), hy=-8, cy=-6, cp=16, cr=-4, head=(0, 6, -10), jaw=24, hR=(.32, .04, -.34), bore=(1, .0, .04)); w = G2(hip=(-.04, -.03, -.07), hy=-30, cy=-46, cp=4, head=(0, 6, 0), hR=(.12, -.10, -.32), bore=(.80, -.55, -.10)); return shot([(0, s), (7, w), (9, w), (13, a), (18, a), (29, LOAD()), (33, LOAD(**GRAB)), (36, LOAD(**GRAB)), (41, LOAD(**FREE)), (49, LOAD(head=(6, 24, 6), nk=(0, 24, 4))), (NS - 1, s)], up=11., a=1.25)
@clip('attack3')
def _():   # drops onto the right knee, shoots, loads down there and jerks up again
    s = G1(); K = dict(fL=(.32, .19, 0, 4, 0), fR=(-.36, -.22, .0, -14, 62)); a = G1(hip=(-.02, 0, -.46), hp=2, hy=-12, cp=12, cr=2, head=(-3, 6, 12), jaw=3, **K); l = lambda **q: LOAD(**{**dict(hip=(-.04, 0, -.46), hy=-10), **K, **q}); p, e = shot([(0, s), (8, a), (17, a), (28, l()), (33, l(**GRAB)), (36, l(**GRAB)), (41, l(**FREE)), (48, l(head=(6, 24, 6), nk=(0, 24, 4))), (NS - 1, s)]); return step(step(p, 'R', 1, 7, .05), 'R', 50, 58, .06), e
@clip('attack4')
def _():   # leans far back and shoots high over the heads of the front row
    s = G1(); a = G1(hip=(-.05, 0, -.08), hp=-8, cp=-16, cy=-34, head=(-4, -24, 14), nk=(-14, -14, 6), jaw=20, hR=(.24, .10, .06), bore=(.80, .0, .60), top=(-.6, -.06, .8)); return shot([(0, s), (8, a), (18, a), (29, LOAD()), (33, LOAD(**GRAB)), (36, LOAD(**GRAB)), (41, LOAD(**FREE)), (49, LOAD(head=(6, 24, 6), nk=(0, 24, 4))), (NS - 1, s)], up=5.)
@clip('attack5')
def _():   # sinks low over the stock like a spider, the skull lies on its side along the weapon
    s = G2(); F = dict(fL=(.40, .22, 0, 6, 0), fR=(-.24, -.28, 0, -50, 8)); a = G1(hip=(.06, .02, -.26), hp=14, cp=34, cy=-26, head=(-4, 16, 34), nk=(-14, 26, 16), jaw=14, hR=(.32, .10, -.02), bore=(1, .02, -.02), **F); p, e = shot([(0, s), (8, a), (18, a), (29, LOAD(hip=(.0, 0, -.14), **F)), (33, LOAD(hip=(.0, 0, -.12), **F, **GRAB)), (36, LOAD(hip=(.0, 0, -.12), **F, **GRAB)), (41, LOAD(hip=(.0, 0, -.10), **F, **FREE)), (49, LOAD(head=(6, 24, 6), nk=(0, 24, 4))), (NS - 1, s)]); return step(step(p, 'L', 1, 7, .06), 'L', 43, 50, .05), e
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return two(jolt(G1(), 13, (-.05, .01, -.01), -9, -10, 5, -20, f=2.8, jaw=20)), {}
@clip('hit2')
def _(): return two(jolt(G1(), 13, (-.02, -.05, -.02), 9, 10, -8, 24, f=2.8, jaw=20)), {}
@clip('hithard')
def _(): n = 28; b = G1(hip=(-.20, -.02, -.10), hy=-30, hp=-10, cy=-50, cp=-16, cr=10, head=(-24, -26, -24), nk=(-30, -18, -8), jaw=34, hR=(.24, -.06, .02), bore=(.70, -.35, .60), fL=(.30, .19, 0, 4, 0), fR=(-.38, -.26, 0, -50, 0)); p = step(seq(n, (0, G1()), (5, b), (10, b), (18, G1(hip=(-.06, 0, -.12), cp=20, head=(4, 20, 14), fR=(-.38, -.26, 0, -50, 0))), (n - 1, G1()), lead=1.), 'R', 0, 5, .06); return two(rattle(step(p, 'R', 17, 25, .05), 5, .8)), {}
@clip('block1')
def _(): return two(rattle(guard(G1(), G1(hip=(-.05, 0, -.10), cy=-24, cp=4, head=(-2, 14, -8), hR=(.28, .10, .06), bore=(.45, .60, .65), top=(-.65, -.3, .7), jaw=2), 15, 10, -.05, -4, -5), 5, .7)), {}
@clip('block2')
def _(): return two(rattle(guard(G1(), G1(hip=(-.04, .03, -.16), cy=-36, cp=20, head=(2, 10, 14), hR=(.32, .06, -.30), bore=(.72, .60, -.35), top=(.3, .1, .95), jaw=2), 15, 10, -.05, 5, -3), 5, .7)), {}
# ------------------------------------------------ the end
@clip('death', land=18 / FPS)
def _():   # the strings are cut: he drops straight down into himself and tips over as a heap
    n = 48; a = P(hip=(.0, 0, -.38), hp=6, cp=22, cr=6, head=(4, 40, -14), jaw=26, hR=(.18, -.06, -.40), eR=(-.6, -1, 0), bore=(.8, .5, -.35), hL=(.16, .10, -.40), eL=(-.6, 1, 0), fL=(.24, .24, 0, 14, 30), fR=(-.12, -.26, 0, -44, 60)); b = P(hip=(-.06, 0, -.76), hp=-8, cp=34, cr=8, head=(6, 62, -16), jaw=30, hR=(.26, -.20, -.34), bore=(.75, -.6, -.1), hL=(.20, .26, -.30), eL=(-.4, 1, .1), fd=(1, .3, 0), fu=(0, 0, -1), fL=(.42, .28, 0, 26, 10), fR=(.10, -.36, 0, -56, 30))
    f = pose(hip=(-.04, -.06, -.84), hy=-10, hp=20, hr=62, cy=-14, cp=40, cr=74, head=(-20, 60, 70), nk=(-16, 52, 72), jaw=26, cf=1, hR=(.36, .14, -.14), eR=(-.2, -.8, .4), ax=((.9, -.2, .35), (0, .95, .3)), hL=(.34, .08, -.14), eL=(-.4, 1, .2), sh=((.2, .5, .85), (.9, -.3, 0)), fL=(.40, .06, .05, 0, 40), fR=(.24, -.40, .02, -60, 40)); g = settle(f, 'death', .5, 200)
    p = seq(n, (0, G1()), (4, G1(hip=(-.02, 0, -.06), head=(2, -14, 12), jaw=30)), (11, a), (18, b), (22, b), (30, {**g, 'hdR': f['hdR']}), (34, g), (n - 1, g), lead=.5); return two(shift(p, hip=col(0, 0, .025 * bump(n, 18, 20, 20, 23))), 1 - ramp(n, 5, 10)), {}
@clip('death2', land=25 / FPS)
def _():   # stands still, the shot goes off into the air, then he falls backwards stiff as a plank
    n = 52; a = P(hip=(-.03, 0, -.04), hp=-4, cp=-8, cy=-10, head=(0, -20, 10), jaw=34, hR=(.26, .0, -.04), eR=(-.4, -1, 0), bore=(.72, .0, .70), top=(-.7, 0, .7), hL=(.16, .10, -.40), eL=(-.5, 1, 0), **FT); L = dict(cf=1, eR=(-.2, -1, 0), eL=(-.4, 1, 0), hL=(-.02, .36, -.34), hR=(.0, -.40, .06), ax=((.0, -.6, .8), (1, 0, 0)), sh=((.0, .3, -.95), (1, 0, 0)))
    f = pose(hip=(-1.0, 0, -.86), hp=-88, cp=-88, head=(8, -86, 10), nk=(4, -88, 6), jaw=30, fL=(.02, .22, .05, 10, -78), fR=(.0, -.24, .05, -30, -74), **L); g = settle(f, 'death2', 2.5, 160); m = pose(hip=(-.52, 0, -.17), hp=-36, cp=-38, head=(2, -44, 8), nk=(2, -40, 5), jaw=32, fL=(.12, .22, 0, 6, -34), fR=(.06, -.26, 0, -20, -34), **{**L, 'hR': (.22, -.20, .02), 'ax': ((.9, -.2, .4), (-.4, 0, .9))})
    p = seq(n, (0, G1()), (5, a), (11, a), (20, m), (25, f), (28, {**g, 'hdR': f['hdR']}), (33, g), (n - 1, g), lead=0.); k = bump(n, 25, 28, 28, 32); q = two(turn(shift(p, hip=col(0, 0, .05 * k)), body=pitch(5 * k), head=pitch(12 * k)), 1 - ramp(n, 2, 6)); q['bolt'] = [(0, 'groove'), (9, 'gone')]; q = step(step(q, 'L', 0, 5, .04), 'R', 1, 6, .04); return q, {}
@clip('death3', land=35 / FPS)
def _():   # to his knees in two breaks, sits there with hanging skull over the crossbow, then falls onto his face
    n = 64; K = dict(fL=(-.32, .19, .02, 6, 82), fR=(-.36, -.22, .02, -10, 82)); a = P(hip=(.0, 0, -.22), hp=4, cp=16, cr=10, head=(6, 20, -20), jaw=20, hR=(.24, .02, -.36), eR=(-.6, -1, 0), bore=(.8, .3, -.5), hL=(.24, .02, -.36), eL=(-.5, 1, 0), fL=(.18, .21, 0, 6, 10), fR=(-.20, -.24, 0, -30, 40)); b = P(hip=(.06, 0, -.47), hp=4, cp=22, cr=6, head=(4, 56, -12), nk=(2, 40, -4), jaw=28, hR=(.26, .02, -.40), eR=(-.6, -1, 0), bore=(.7, .3, -.65), hL=(.14, .14, -.42), eL=(-.5, 1, 0), **K)
    f = pose(hip=(.36, .02, -.79), hp=74, cp=84, cr=5, head=(22, 74, 18), nk=(12, 80, 8), jaw=20, cf=1, hR=(-.05, -.42, .22), eR=(-1, -.8, 0), ax=((.05, -.5, .85), (-1, 0, 0)), hL=(-.04, .40, .22), eL=(-1, .7, 0), sh=((.0, .1, 1), (-1, 0, 0)), fL=(-.44, .21, .03, 12, 100), fR=(-.48, -.24, .03, -16, 100)); g = settle(f, 'death3', 1.5, 200)
    p = seq(n, (0, G1()), (6, a), (10, a), (15, b), (26, b), (35, {**g, 'hdR': f['hdR'], 'hL': f['hL']}), (40, g), (n - 1, g), lead=.4); return two(shift(p, hip=col(0, 0, .03 * bump(n, 35, 37, 37, 41))), 1 - ramp(n, 12, 18)), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # thrusts the crossbow into the sky three times, the jaw clatters
    n = 97; r = R1(); u = P(hip=(0, 0, -.01), cp=-8, cr=2, head=(0, -20, -6), nk=(0, -10, -2), jaw=14, hR=(.10, -.10, .48), eR=(-.1, -1, .1), bore=(.40, .15, .90), top=(-.9, 0, .4), hL=(.16, .20, .20), eL=(-.2, 1, -.4), fd=(.2, .1, 1), fu=(.3, -1, 0), **FT); d = P(hip=(0, 0, -.08), cp=12, head=(0, 8, -4), jaw=8, hR=(.22, -.06, .02), eR=(-.4, -1, 0), bore=(.7, .15, .7), top=(-.7, 0, .7), hL=(.22, .10, -.10), eL=(-.4, 1, -.2), fd=(.4, .1, 1), fu=(.3, -1, 0), **FT); p = seq(n, (0, r), (8, d), (12, u), (22, u), (28, d), (32, u), (42, u), (48, d), (52, u), (72, u), (84, r), (n - 1, r), lead=.5)
    for i in (12, 32, 52): p = rattle(p, i, .6)
    return two(shift(p, mis=col(chatter(n, 54, 74, 18), 0, 0)), 1 - ramp(n, 0, 6) + ramp(n, 78, 86)), {}
@clip('victory2', True)
def _():   # knocks with the bony fist on his own ribs, like on an empty box, listens, laughs without a voice
    n = 111; r = R2(hr=2, cr=3, head=(0, 10, 4)); o = R2(hr=2, cr=3, head=(4, 18, 10), hL=(.24, -.06, -.16), eL=(-.3, 1, -.2), fd=(0, .5, .8), fu=(-1, 0, 0)); h = R2(hr=2, cr=3, head=(4, 20, 12), hL=(.13, -.12, -.17), eL=(-.4, 1, -.2), fd=(0, .5, .8), fu=(-1, 0, 0)); kv = [(0, r), (12, o)]
    for i in range(3): kv += [(16 + 12 * i, h), (22 + 12 * i, o)]
    kv += [(56, o), (62, R2(hr=2, cr=3, cp=-6, head=(-4, -18, 10), jaw=20)), (92, R2(hr=2, cr=3, cp=-6, head=(-4, -18, 10), jaw=20)), (102, r), (n - 1, r)]; p = seq(n, *kv, lead=.4); q = p
    for i in range(3): q = rattle(q, 16 + 12 * i, .4)
    k = bump(n, 62, 66, 88, 94); t = np.arange(n); return turn(shift(q, mis=col(chatter(n, 62, 92, 22), 0, 0)), body=pitch(2 * k * np.sin(t * 1.3)), head=pitch(4 * k * np.sin(t * 1.3 + .5))), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 91; k = bump(n, 34, 38, 60, 64); return two(turn(dead(R1(cp=-4, head=(4, -24, -10), nk=(3, -16, -4), jaw=22, hR=(.22, .04, -.38)), n, 41, .8), head=roll(20 * k) * yaw(6 * k))), {}
@clip('panic', True)
def _():
    m = 19; q, e = go(P(hip=(.05, 0, -.08), hp=12, cp=24, head=(0, 0, 0), jaw=26, hR=(.04, -.26, -.30), eR=(-.9, -1, .1), bore=(.7, -.5, .3), top=(-.3, 0, .9), hL=(.12, .28, -.22), eL=(-.8, 1, .1), fd=(.5, 0, .8), fu=(.2, -1, 0)), m, 4.6, .34, .20, .02, .09, (2, -6), .038, .024, 13, strike=-8, off=60); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; u = np.arange(n) / (m - 1) * 2 * np.pi; k = bump(n, 12, 17, 34, 40); return turn(shift(p, hR=col(.16 * np.cos(u), 0, .10 * np.sin(u + 4)), hL=col(-.22 * np.cos(u), 0, .14 * np.sin(u + 1))), body=yaw(14 * k), head=yaw(80 * k)), e
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = dead(G1(hip=(.0, 0, -.44), hp=10, cp=34, head=(0, 34, 8), nk=(-6, 36, 4), hR=(.26, .06, -.22), bore=(.55, .30, -.78), top=(.7, 0, .7), fL=(.30, .19, 0, 4, 0), fR=(-.36, -.22, 0, -14, 62)), n, 43, .4); return two(turn(shift(p, hip=col(t(.004, 1), t(.004, 2), 0), mis=col(6 + t(5, 6), 0, 0)), body=pitch(t(.8, 3)), head=roll(t(2, 7)))), {}
LO = P(hip=(0, 0, -.08), cp=8, hR=(.12, -.36, .0), eR=(-.5, -1, -.2), bore=(.6, -.5, .5), top=(-.4, 0, .9), hL=(.14, .38, .0), eL=(-.5, 1, -.2), fd=(.3, .8, .4), fu=(.8, -.3, 0), jaw=26, fL=(.10, .20, .26, 6, 36), fR=(-.12, -.24, .28, -14, 38))
@clip('swept', True)
def _(): return loose(LO, 61, 1), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 2), {}
if __name__ == '__main__': write(sys.argv[1:])
