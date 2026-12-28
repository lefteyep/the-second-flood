"""All movements of Rauk, the black wolf (Dunefang hero).  FIG=rauk python rauk.py [name ...] -> out/rauk.json + .bin
Calm, huge, sure of himself. The hammer hangs from the left fist and weighs as much as a man: nothing about it is quick until it falls. For the great blows the right hand takes hold of the shaft and slides down it."""
import sys
from base import *
HM = lambda d, m=(0, 0, 1): (d, m); CL = lambda f, up=(0, 0, 1): (np.cross(up, f), f)      # hammer: shaft towards the head, way of the blow; open right claw: where the fingers point, which way the back of the hand looks
ST = dict(fL=(.30, .52, 0, 14, 0), fR=(-.24, -.58, 0, -26, 8)); FT = dict(fL=(.42, .52, 0, 14, 0), fR=(-.16, -.58, 0, -24, 6)); LF = dict(fL=(.74, .50, 0, 8, 0), fR=(-.36, -.58, 0, -26, 36))
LOW = HM((.60, -.64, -.48), (.27, -.30, .80))
R1 = but(pose, hip=(.02, .02, -.05), hy=-6, hp=2, hr=2, cy=-8, cp=6, cr=3, head=(6, 2, -3), nk=(0, 6, 0), jaw=6, hR=(.34, -.26, -.60), eR=(-.7, -1, .1), ax=CL((.6, .1, -.8), (.8, -.1, .6)), hL=(.12, .16, -.80), eL=(-1, .7, 0), sh=LOW, fL=(.26, .54, 0, 14, 0), fR=(.0, -.56, 0, -18, 0))
R2 = but(R1, hip=(.0, -.04, -.07), hy=2, hr=-3, cy=4, cp=9, cr=-4, head=(-8, 4, 4)); R3 = but(R1, hip=(.0, .03, -.04), cy=-12, cp=3, head=(10, -2, -5))
G1 = but(pose, hip=(.04, .0, -.17), hy=-10, hp=6, hr=0, cy=-16, cp=20, cr=2, head=(4, 6, -4), nk=(-4, 14, 0), jaw=18, hR=(.50, -.24, -.36), eR=(-.6, -1, -.1), ax=CL((.85, .2, -.3), (.35, -.1, .9)), hL=(.20, .10, -.70), eL=(-1, .8, 0), sh=HM((.74, -.52, -.36), (.3, -.2, .85)), **FT)
G2 = but(G1, hip=(.08, .03, -.23), cy=-8, cp=28, head=(-4, -2, 5), jaw=26); G3 = but(G1, hip=(-.03, -.04, -.13), cy=-26, cp=12, head=(10, 8, -8), jaw=10)
def wolf(p0, n, seed, s=1.):
    """deep slow breath in a barrel chest, weight rolls from leg to leg, the head turns seldom and then for good"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 41 + i, f); K = lambda a, i: ticks(n, a * s, seed * 23 + i, 30, 7); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 42))); p = hold(p0, n)
    p = shift(p, hip=col(L(.012, 1), L(.030, 2), .010 * b), hR=col(L(.02, 3), L(.02, 4), .014 * b), hL=col(0, .006 * b, .010 * b), mis=col(3 + 3 * b, 0, 0)); return turn(p, hipR=roll(L(1.6, 5)), body=yaw(L(2., 6)) * pitch(L(1., 7) - 2.6 * b) * roll(L(1.4, 8)), head=yaw(K(7, 9)) * pitch(L(2, 10) + 1.5 * b) * roll(L(3, 11)))
def both(p, on, s, loop=False, speed=0., its=4):
    """the right hand holds the shaft s metres in front of the left one where on is 1 (s may slide); thumb to the head or to the butt, whichever spares the wrist"""
    n = len(p['hip']); on = np.broadcast_to(np.asarray(on, float), n)[:, None]; s = np.broadcast_to(np.asarray(s, float), n)[:, None]; f = V(*FIG['face']); c = nrm(H('handR') - H('foreR'))
    def go_(q, sg, its):
        for _ in range(its):
            M = solve(q, loop, speed); g = lambda b: np.einsum('nij,j->ni', M[:, I(b), :, :3], H(b)) + M[:, I(b), :, 3]; F = Ro.from_euler('Z', q['mis'][:, 1:2], degrees=True).inv(); d = np.einsum('nij,j->ni', M[:, I('itemL'), :, :3], f); q = shift(q, hR=F.apply(g('itemL') + d * s - g('itemR')) * on); fd = nrm(g('handR') - g('foreR')); e = nrm(fd - (fd * d).sum(1, keepdims=True) * d + 1e-6); a = np.stack([axe(x, y) for x, y in zip(F.apply(sg * d), F.apply(e))]); w = on[:, 0]
            a = Ro.from_quat(a); b0 = Ro.from_quat(p['ax']); q['ax'] = (Ro.from_rotvec((a * b0.inv()).as_rotvec() * w[:, None]) * b0).as_quat()
        rel = Ro.from_matrix(np.swapaxes(M[:, I('foreR'), :, :3], 1, 2) @ M[:, I('handR'), :, :3]).as_quat(); t = np.degrees(2 * np.arctan2(rel[:, :3] @ c, rel[:, 3])); t = np.abs((t + 180) % 360 - 180); return q, float((t * w).sum() / w.sum() + .5 * (t * w).max())
    r = [go_(p, sg, 2) + (sg,) for sg in (1, -1)]; q, _, sg = min(r, key=lambda x: x[1]); return go_(q, sg, its)[0]
@clip('idle', True)
def _(): return wolf(R1(), 127, 1), {}
@clip('idle2', True)
def _():   # sets the hammer down on its head, leans on it, looks over the field
    n = 151; a = R2(); b = R2(hip=(.05, .06, -.12), hy=-4, hr=5, cy=-10, cp=16, cr=7, head=(-4, 4, -4), nk=(-6, 10, 0), hL=(.42, -.04, -.56), sh=HM((.25, -.10, -.96), (.9, -.3, .25))); p = seq(n, (0, a), (12, a), (32, b), (116, b), (138, a), (150, a), lead=.6); d = wolf(a, n, 2, .6); y = curve(n, (0, 0), (46, 0), (60, 34), (78, 30), (94, -30), (108, -24), (122, 0), (150, 0)); return turn(shift(thud(p, 33, .012), hip=d['hip'] - a['hip']), body=yaw(.25 * y), head=yaw(y)), {}
@clip('idle3', True)
def _():   # catches a scent: nose up, ears, a low growl
    n = 131; k = bump(n, 18, 34, 84, 100); t = np.arange(n); sn = 4 * k * np.abs(np.sin(t * .55)); g = bump(n, 88, 94, 106, 116); return turn(shift(wolf(R3(), n, 3, .8), hip=col(.03 * k, 0, .02 * k), mis=col(16 * g, 0, 0)), body=pitch(-5 * k + 6 * g), head=pitch(-22 * k - sn + 10 * g) * yaw(18 * k * np.sin((t - 34) * .07)) * roll(tremble(n, 2, 5) * g)), {}
@clip('ready', True)
def _(): return wolf(G1(), 91, 4, .9), {}
@clip('ready2', True)
def _():   # weighs the hammer in both fists
    n = 101; p = wolf(G1(hip=(.02, 0, -.20), cy=6, cp=16, hL=(.30, -.02, -.56), sh=HM((.56, -.70, .44), (.3, -.2, .9)), head=(-2, 6, 0)), n, 5, .7); u = np.arange(n) / (n - 1) * 4 * np.pi; return both(turn(shift(p, hL=col(0, 0, .035 * np.sin(u)), hip=col(0, .02 * np.sin(u / 2), .008 * np.cos(u))), body=roll(2 * np.sin(u / 2)), sh=pitch(-6 * np.sin(u - .5))), 1., .42, True), {}
@clip('ready3', True)
def _():   # shoulders roll, a silent snarl to both sides
    n = 101; u = np.arange(n) / (n - 1) * 2 * np.pi; return turn(shift(wolf(G2(), n, 6, .6), hip=col(0, .05 * np.sin(u), -.02 * np.cos(2 * u)), hR=col(.04 * np.cos(u), .04 * np.sin(u), .04 * np.sin(2 * u)), mis=col(8 * np.sin(u) ** 2, 0, 0)), hipR=roll(-3 * np.sin(u)), body=roll(5 * np.sin(u - .5)) * yaw(6 * np.sin(u - .3)), head=yaw(12 * np.sin(u - .8)) * roll(-7 * np.sin(u - .8))), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, arm): q = np.cos(u - a); return turn(shift(p, hip=col(.015 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-.24 * arm * np.cos(u + np.pi), 0, .06 * arm * (1 + np.cos(u + .4))), hL=col(-.07 * arm * np.cos(u - .5), 0, .02 * np.cos(2 * u + .7)), mis=col(4 * np.cos(2 * u + 1), 0, 0)), hipR=yaw(-tw * np.cos(u)) * roll(-.6 * rl * q), body=yaw(1.0 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(3 * np.cos(2 * u + .7)), head=yaw(-.8 * tw * np.cos(u - .5)) * roll(1.3 * rl * np.cos(u - a - 1.)) * pitch(3 * np.cos(2 * u + 1.8)), sh=pitch(5 * np.cos(2 * u + .2)) * yaw(4 * np.cos(u - .7)))
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.04, 0, -.13), hy=0, hp=6, hr=0, cy=0, cp=16, cr=0, head=(0, 2, 0), nk=(0, 10, 0), jaw=10, hL=(.10, .14, -.78), sh=HM((.80, -.36, -.48), (.4, -.1, .85))), 37, 1.7, .62, .13, .06, .34, (8, -10), strike=-6, off=36); return tread(p, u, 2 * np.pi * .31, .055, .022, 8, 5, 1), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.04, 0, -.24), hy=0, hp=8, hr=0, cy=-8, cr=0, cp=26, head=(0, 0, 0)), 36, 1.5, .64, .11, .04, .40, (10, -12), strike=-4, off=32); return tread(p, u, 2 * np.pi * .32, .05, .018, 6, 4, .6), dict(speed=v)
RUN = but(G1, hip=(.09, 0, -.24), hy=0, hp=14, hr=0, cy=0, cp=40, cr=0, head=(0, 4, 0), nk=(0, 24, 0), jaw=26, hR=(.36, -.24, -.50))
@clip('run', True)
def _(): p, v, u = go(RUN(hL=(-.10, .24, -.66), eL=(-1, .4, .2), sh=HM((-.66, .30, -.52), (-.5, 0, .85))), 23, 4.8, .38, .26, .10, .28, (5, -7), strike=-4, off=50); return tread(p, u, 2 * np.pi * .19, .04, .055, 12, 5, 1.2), dict(speed=v)      # drags the hammer behind him
@clip('run2', True)
def _():   # over the shoulder with both hands, ready to fall
    p, v, u = go(RUN(cy=8, hL=(.42, -.12, -.10), eL=(-.4, 1, -.2), sh=HM((-.62, .42, .66), (.7, 0, .7)), jaw=36), 23, 4.8, .38, .26, .10, .28, (5, -7), strike=-4, off=50); return both(tread(p, u, 2 * np.pi * .19, .04, .055, 9, 5, .3), 1., .22, True, v), dict(speed=v)
# ------------------------------------------------ blows: the pelvis starts, the hammer hangs behind, then nothing can stop it
REST = lambda **k: G1(**{**dict(hip=(.16, .02, -.30), cy=4, cp=36, head=(0, 6, 0), jaw=22, hL=(.36, .02, -.62), sh=HM((.74, -.16, -.64), (.6, 0, .75))), **LF, **k})
def grip(n, a, b, c, d, s0=.62, s1=.24, hit=22): return bump(n, a, b, c, d), s0 + (s1 - s0) * ramp(n, hit - 7, hit)
@clip('attack')
def _():   # both fists over the left shoulder, straight down
    n = 58; s = G1(); w = pose(hip=(-.08, .03, -.08), hy=14, hp=-4, cy=30, cp=-12, cr=-8, head=(-6, 4, 6), nk=(10, 0, 2), jaw=14, hR=(.30, -.06, .36), eR=(-.2, -1, -.2), ax=CL((-.2, .5, .8), (-.8, 0, .2)), hL=(.02, .24, .40), eL=(-.2, 1, .1), sh=HM((-.74, .10, .60), (.6, 0, .75)), **ST); m = pose(hip=(.16, .01, -.16), hy=-2, hp=8, cy=2, cp=14, head=(0, 6, 0), nk=(0, 12, 0), jaw=38, hR=(.60, .0, .20), eR=(-.2, -1, -.2), ax=CL((.5, .6, .4)), hL=(.50, -.14, .16), eL=(-.2, 1, -.2), sh=HM((.52, -.04, .85), (.85, 0, -.52)), **LF); h = pose(hip=(.26, .0, -.40), hy=-10, hp=16, cy=-12, cp=46, cr=4, head=(2, 16, -2), nk=(-4, 34, 0), jaw=30, hR=(.60, .06, -.34), eR=(-.4, -1, .1), ax=CL((.5, .6, -.6)), hL=(.48, -.18, -.50), eL=(-.6, 1, 0), sh=HM((.82, .02, -.56), (-.56, 0, -.82)), **LF)
    p = seq(n, (0, s), (12, w), (18, w), (22, m), (25, h), (34, h), (45, REST()), (57, s), lead=.9); p = step(step(p, 'L', 16, 22, .13), 'L', 46, 56, .07); return both(thud(p, 26, .045), *grip(n, 4, 11, 32, 44, hit=25)), dict(hit=26 / (n - 1))
@clip('attack2')
def _():   # flat, from the left, through everything
    n = 58; s = G1(); w = pose(hip=(-.06, .07, -.20), hy=34, hp=4, cy=70, cp=12, cr=-8, head=(10, 6, 6), nk=(38, 10, 0), jaw=14, hR=(.36, .10, -.20), eR=(-.1, -1, -.2), ax=CL((.2, .9, 0)), hL=(-.08, .46, -.24), eL=(-.6, .8, -.3), sh=HM((-.52, .84, .10), (.84, .52, 0)), **ST); m = pose(hip=(.12, .0, -.26), hy=0, hp=8, cy=4, cp=20, head=(0, 6, 0), nk=(0, 14, 0), jaw=38, hR=(.62, .02, -.26), eR=(-.2, -1, -.2), ax=CL((.6, .7, 0)), hL=(.56, -.02, -.26), eL=(-.4, 1, -.1), sh=HM((.94, .34, -.05), (.34, -.94, 0)), fL=(.56, .52, 0, 8, 0), fR=(-.26, -.58, 0, -16, 26)); e = pose(hip=(.10, -.08, -.24), hy=-34, hp=8, cy=-66, cp=20, cr=10, head=(-34, 8, -8), nk=(-50, 14, 0), jaw=28, hR=(.44, -.10, -.18), eR=(-.4, -1, 0), ax=CL((.4, -.2, 0)), hL=(.60, -.12, -.24), eL=(-.2, 1, 0), sh=HM((.30, -.95, .05), (-.95, -.3, 0)), fL=(.56, .52, 0, -14, 0), fR=(-.26, -.58, 0, -36, 0))
    p = seq(n, (0, s), (12, w), (18, w), (23, m), (28, e), (35, e), (46, REST(cy=-18, hL=(.32, .02, -.62), fL=(.56, .52, 0, 8, 0))), (57, s), lead=.9); p = step(step(p, 'L', 16, 22, .10), 'L', 47, 56, .06); return both(p, *grip(n, 4, 11, 33, 45, .52, .26, 23)), dict(hit=23 / (n - 1))
@clip('attack3')
def _():   # backhand rising from the right hip
    n = 58; s = G1(); w = pose(hip=(-.02, -.07, -.28), hy=-30, hp=8, cy=-64, cp=26, cr=10, head=(-20, 6, -6), nk=(-42, 18, 0), jaw=14, hR=(.26, -.26, -.44), eR=(-.7, -1, 0), ax=CL((.3, -.4, -.5)), hL=(.44, -.24, -.52), eL=(-.4, 1, 0), sh=HM((-.10, -.80, -.58), (.9, -.2, 0)), **ST); m = pose(hip=(.12, .0, -.20), hy=0, hp=4, cy=0, cp=12, head=(0, 6, 0), jaw=38, hR=(.62, .04, -.12), eR=(-.2, -1, -.1), ax=CL((.6, .6, 0)), hL=(.60, .0, -.18), eL=(-.4, 1, -.1), sh=HM((.95, -.24, .15), (.2, .9, .4)), fL=(.56, .52, 0, 12, 0), fR=(-.26, -.58, 0, -20, 26)); e = pose(hip=(.06, .08, -.12), hy=32, hp=0, cy=64, cp=-2, cr=-10, head=(34, 0, 10), nk=(48, 0, 0), jaw=28, hR=(.42, -.38, -.10), eR=(-.3, -1, -.2), ax=CL((.8, -.3, .3), (-.2, 0, .9)), hL=(.26, .34, .22), eL=(-.4, .8, -.4), sh=HM((-.10, .84, .52), (-.8, 0, .4)), fL=(.56, .52, 0, 26, 0), fR=(-.26, -.58, 0, -2, 40))
    p = seq(n, (0, s), (12, w), (18, w), (23, m), (28, e), (36, e), (57, s), lead=.9); p = step(step(p, 'L', 16, 22, .09), 'L', 45, 55, .06); return both(p, *grip(n, 4, 11, 24, 32, .48, .24, 23)), dict(hit=24 / (n - 1))
def leap(n, i0, i1, i2, pre=None, hold_=8, back=True):
    s = G1(); c = pose(hip=(-.06, .02, -.46), hy=10, hp=14, cy=22, cp=34, cr=-4, head=(-2, 0, 4), nk=(8, 18, 0), jaw=10, hR=(.36, -.08, -.30), eR=(-.4, -1, 0), ax=CL((.2, .6, .2)), hL=(.10, .20, -.40), eL=(-.8, .8, 0), sh=HM((-.74, .40, -.10), (.2, 0, .9)), **ST); a = pose(hip=(.12, 0, .34), hy=4, hp=-6, cy=8, cp=-20, cr=-2, head=(0, 4, 0), nk=(4, -4, 0), jaw=40, hR=(.26, .0, .60), eR=(0, -1, .1), ax=CL((-.2, .5, .8), (-.8, 0, .2)), hL=(.10, .10, .62), eL=(0, 1, .2), sh=HM((-.70, .04, .70), (.7, 0, .7)), fL=(.50, .44, .56, 6, 30), fR=(-.16, -.48, .52, -20, 46)); h = pose(hip=(.26, .0, -.56), hy=-8, hp=20, cy=-8, cp=54, cr=3, head=(2, 18, -2), nk=(-2, 38, 0), jaw=30, hR=(.60, .08, -.30), eR=(-.4, -1, .1), ax=CL((.5, .6, -.6)), hL=(.50, -.16, -.44), eL=(-.6, 1, 0), sh=HM((.88, .0, -.48), (-.48, 0, -.88)), fL=(.74, .54, 0, 8, 0), fR=(-.20, -.62, 0, -26, 30)); return s, c, a, h
@clip('attack4')
def _():
    n = 66; s, c, a, h = leap(n, 0, 0, 0); p = seq(n, (0, s), (12, c), (16, c), (24, a), (31, h), (41, h), (52, REST(fL=(.74, .54, 0, 8, 0), fR=(-.20, -.62, 0, -26, 20))), (65, s), lead=.7); return both(thud(step(p, 'L', 54, 64, .07), 33, .07), *grip(n, 4, 10, 39, 51, hit=31)), dict(hit=33 / (n - 1))
@clip('attack5')
def _():   # drags the head along the ground and rips it up under the shield
    n = 58; s = G1(); w = pose(hip=(-.06, .06, -.28), hy=24, hp=10, cy=48, cp=30, cr=-12, head=(8, 0, 6), nk=(26, 16, 0), jaw=14, hR=(.30, .06, -.44), eR=(-.4, -1, 0), ax=CL((.1, .7, -.5)), hL=(-.16, .32, -.40), eL=(-1, .5, .1), sh=HM((-.90, .30, -.26), (.2, 0, -.95)), **ST); m = pose(hip=(.14, .0, -.17), hy=0, hp=6, cy=6, cp=16, cr=-2, head=(0, 4, 0), jaw=38, hR=(.50, .06, -.24), eR=(-.5, -1, 0), ax=CL((.5, .6, -.4)), hL=(.44, .06, -.20), eL=(-.8, 1, 0), sh=HM((.92, .10, -.34), (.48, 0, .86)), fL=(.60, .52, 0, 8, 0), fR=(-.28, -.58, 0, -20, 30)); e = pose(hip=(.10, -.03, -.02), hy=-14, hp=-6, cy=-28, cp=-18, cr=6, head=(-10, -8, -6), nk=(-18, -10, 0), jaw=40, hR=(.42, .02, .40), eR=(-.1, -1, -.2), ax=CL((.2, .6, .6)), hL=(.38, -.10, .42), eL=(0, 1, -.2), sh=HM((-.10, -.10, .99), (-.99, 0, -.1)), fL=(.60, .52, 0, 14, 0), fR=(-.28, -.58, 0, -10, 50))
    p = seq(n, (0, s), (13, w), (18, w), (23, m), (28, e), (36, e), (47, REST(fL=(.60, .52, 0, 8, 0))), (57, s), lead=.8); p = step(step(p, 'L', 16, 22, .09), 'L', 48, 56, .06); return both(p, *grip(n, 4, 11, 34, 45, .44, .24, 23)), dict(hit=26 / (n - 1))
@clip('attack6')
def _():   # the free claw tears, then the jaws close
    n = 54; s = G1(); w = pose(hip=(-.05, -.05, -.18), hy=-20, hp=4, cy=-50, cp=8, cr=10, head=(10, -2, -8), nk=(-14, 2, 0), jaw=22, hR=(-.02, -.56, .30), eR=(-.7, -.7, -.4), ax=CL((-.1, -.5, .85), (-.9, 0, -.1)), hL=(.26, .06, -.66), eL=(-1, .8, 0), sh=HM((.70, -.40, -.58), (.4, 0, .8)), **ST); h = pose(hip=(.16, .02, -.28), hy=20, hp=10, cy=46, cp=30, cr=-8, head=(8, 2, 8), nk=(24, 16, 0), jaw=36, hR=(.66, .20, -.26), eR=(-.2, -1, 0), ax=CL((.7, .6, -.4), (.2, .3, .9)), hL=(-.16, .26, -.66), eL=(-1, .5, 0), sh=HM((.44, .30, -.84), (.8, 0, .5)), **LF); b0 = over(h, hdR=E(-4, -14, -10), nkR=E(8, 6, -4), mis=V(44, 46, 0)); b = pose(hip=(.30, .0, -.30), hy=10, hp=14, cy=22, cp=42, cr=-4, head=(-8, 18, -24), nk=(2, 32, -10), jaw=0, hR=(.46, -.06, -.36), eR=(-.4, -1, 0), ax=CL((.7, .2, -.6), (.6, 0, .8)), hL=(-.10, .22, -.70), eL=(-1, .5, 0), sh=HM((.50, .10, -.86), (.8, 0, .5)), **LF)
    p = seq(n, (0, s), (10, w), (14, w), (19, h), (23, b0), (28, b), (36, b), (53, s), lead=.5); p = step(step(p, 'L', 13, 19, .11), 'L', 40, 51, .06); k = bump(n, 28, 30, 35, 38); t = np.arange(n); return turn(p, head=yaw(14 * k * np.sin((t - 28) * .95)) * roll(10 * k * np.sin((t - 28) * .95 + .6)), body=yaw(4 * k * np.sin((t - 28) * .95 - .5))), dict(hit=19 / (n - 1))
# ------------------------------------------------ magic
@clip('cast')
def _():   # Q, the call to the pack: hammer set on the ground, head back, a long howl
    n = 67; s = G1(); a = pose(hip=(.06, .02, -.22), hy=-6, hp=8, cy=-12, cp=30, cr=4, head=(0, 20, 0), nk=(-4, 26, 0), jaw=4, hR=(.36, -.20, -.50), eR=(-.7, -1, 0), ax=CL((.7, .2, -.6), (.6, 0, .8)), hL=(.40, .02, -.50), eL=(-.8, 1, 0), sh=HM((.22, -.10, -.97), (.9, -.3, .2)), **FT); h = pose(hip=(-.02, .02, -.08), hy=-4, hp=-6, cy=-10, cp=-14, cr=3, head=(0, -56, 0), nk=(-4, -38, 0), jaw=38, hR=(.10, -.60, -.24), eR=(-.8, -.6, -.2), ax=CL((.3, -.8, .2), (.3, .2, .9)), hL=(.40, .04, -.60), eL=(-.7, 1, 0), sh=HM((.22, -.10, -.97), (.9, -.3, .2)), **FT); p = seq(n, (0, s), (8, a), (11, a), (19, h), (47, h), (66, s), lead=.4); k = bump(n, 19, 23, 43, 49); return turn(shift(thud(p, 9, .02), hR=col(tremble(n, .008, 3) * k, 0, tremble(n, .010, 4) * k), mis=col(-14 * k * (.5 + .5 * np.sin(np.arange(n) * .22)), 0, 0)), body=pitch(tremble(n, .8, 5) * k), head=pitch(-5 * k) * yaw(5 * k * np.sin(np.arange(n) * .12))), dict(hit=19 / (n - 1))
@clip('castw')
def _():   # W, breaks through: drops the shoulder and rams
    n = 52; s = G1(); w = pose(hip=(-.12, .02, -.34), hy=-20, hp=12, cy=-34, cp=30, cr=6, head=(16, 0, -4), nk=(-8, 16, 0), jaw=12, hR=(.30, -.30, -.50), eR=(-.8, -1, 0), ax=CL((.7, 0, -.6), (.6, 0, .8)), hL=(.34, -.02, -.56), eL=(-.6, 1, 0), sh=HM((.34, -.62, .70), (.3, -.7, -.6)), **ST); h = pose(hip=(.34, .02, -.26), hy=-44, hp=14, cy=-78, cp=30, cr=2, head=(20, 6, -12), nk=(-30, 20, 0), jaw=34, hR=(.08, -.40, -.50), eR=(-1, -.8, 0), ax=CL((.6, 0, -.7), (.7, 0, .6)), hL=(.46, -.20, -.36), eL=(.2, 1, -.1), sh=HM((.26, -.48, .84), (.3, -.8, -.5)), fL=(.86, .30, 0, -20, 0), fR=(-.30, -.52, 0, -50, 44)); p = seq(n, (0, s), (6, w), (8, w), (13, h), (28, h), (51, s), lead=.5); p = step(step(p, 'L', 7, 13, .12), 'L', 36, 48, .08); r = recoil(n, 1., 2.6, .35)[np.clip(np.arange(n) - 13, 0, n - 1)] * (np.arange(n) >= 13) * (1 - ramp(n, 42, 51)); return turn(shift(p, hip=col(-.05 * r, 0, 0)), body=pitch(-7 * r), head=pitch(-6 * r)), dict(hit=13 / (n - 1))
@clip('ult')
def _():   # R, splits the ground: rises with a howl, leaps off at `hit` (the game carries him), lands at `land`, the hammer goes in up to the iron, he tears it out
    n = 87; s, c, a, h = leap(n, 0, 0, 0); u = pose(hip=(-.04, 0, .02), hy=4, hp=-8, cy=8, cp=-22, head=(0, -34, 0), nk=(0, -26, 0), jaw=40, hR=(.26, -.02, .58), eR=(0, -1, 0), ax=CL((-.2, .5, .8), (-.8, 0, .2)), hL=(.14, .12, .62), eL=(0, 1, .1), sh=HM((-.36, .04, .93), (.93, 0, .36)), **ST); q = over(h, hip=V(.26, 0, -.60), hdR=E(0, -14, 0), nkR=E(0, 18, 0), mis=V(40, -8, 0)); t = pose(hip=(-.02, .0, -.24), hy=-4, hp=2, cy=-6, cp=16, head=(0, 6, 0), jaw=20, hR=(.52, .04, -.34), eR=(-.4, -1, 0), ax=CL((.5, .6, -.5)), hL=(.36, -.06, -.52), eL=(-.7, 1, 0), sh=HM((.80, .0, -.60), (-.6, 0, -.8)), fL=(.60, .54, 0, 8, 0), fR=(-.24, -.62, 0, -26, 14)); p = seq(n, (0, s), (8, u), (11, u), (16, c), (25, a), (30, a), (39, h), (45, h), (49, q), (59, q), (71, t), (86, s), lead=.6); k = bump(n, 7, 8, 10, 13) + bump(n, 48, 51, 57, 61); p = turn(shift(p, hip=col(tremble(n, .006, 6) * k, 0, 0)), head=yaw(tremble(n, 2, 7) * k)); return both(thud(step(p, 'L', 73, 84, .08), 40, .09), *grip(n, 3, 8, 63, 77, .56, .24, 39)), dict(hit=19 / (n - 1), land=39 / 30)
# ------------------------------------------------ being hit: takes it
@clip('hit1')
def _(): return jolt(G1(), 14, (-.03, .01, -.02), -9, -6, 4, -16, jaw=20), {}
@clip('hit2')
def _(): return jolt(G1(), 14, (-.015, -.035, -.03), 9, 5, -7, 15, jaw=20), {}
@clip('hithard')
def _():
    n = 30; F = dict(fL=(.16, .54, 0, 12, 0), fR=(-.56, -.60, 0, -26, 10)); b = pose(hip=(-.24, .02, -.26), hy=10, hp=2, cy=24, cp=14, cr=-12, head=(24, -8, -14), nk=(20, 4, -6), jaw=38, hR=(.46, -.34, .0), eR=(-.4, -1, -.2), ax=CL((.6, -.2, .6), (-.6, 0, .6)), hL=(.10, .22, -.72), eL=(-1, .7, 0), sh=HM((.50, .10, -.86), (.8, 0, .5)), **F); p = seq(n, (0, G1()), (5, b), (11, b), (20, G1(hip=(-.12, 0, -.28), cp=28, jaw=34, **F)), (29, G1()), lead=.5); return step(step(p, 'R', 0, 6, .09, 6), 'L', 20, 28, .08), {}
@clip('block1')
def _(): n = 16; p, e = guard(G1(), G1(hip=(-.05, 0, -.26), cy=6, cp=16, head=(4, 14, 0), hL=(.46, .10, -.26), eL=(-.3, 1, -.1), sh=HM((.05, -.96, .28), (.3, 0, .95))), 16, 10, -.05, -5, -5), {}; return both(p, bump(n, 0, 3, 10, 15), .60), e      # the shaft across, both hands
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.06, -.03, -.30), hy=-26, cy=-54, cp=26, cr=8, head=(34, 16, -6), nk=(-10, 16, 0), hL=(.30, .0, -.60)), 16, 10, -.04, 6, -4), {}      # turns the iron shoulder to the blow
# ------------------------------------------------ dying
@clip('death', land=32 / FPS)
def _():   # sinks to one knee, holds on to the hammer, looks up once more, falls forward
    n = 80; k_ = dict(fL=(.40, .52, 0, 14, 0), fR=(-.52, -.46, 0, -14, 60)); a = pose(hip=(-.04, -.04, -.62), hp=8, cy=-10, cp=26, cr=6, head=(4, 30, -8), nk=(-2, 28, 0), jaw=20, hR=(.30, .06, -.40), eR=(-.5, -1, 0), ax=CL((.2, .8, -.5), (.8, 0, .2)), hL=(.50, -.02, -.22), eL=(-.6, 1, 0), sh=HM((.20, -.10, -.97), (.9, -.3, .2)), **k_); b = over(a, hdR=E(4, -14, -6), nkR=E(0, 2, 0), chR=E(-8, 16, 4), mis=V(34, -8, 0)); f = pose(hip=(.36, .06, -1.02), hp=78, cp=78, cr=-8, head=(-26, 72, -24), nk=(-12, 76, -10), jaw=18, cf=1, hR=(-.06, -.52, .20), eR=(-.4, -1, 0), ax=CL((.0, -.3, .95), (-1, 0, 0)), hL=(.02, .46, .46), eL=(-.3, 1, 0), sh=HM((.10, .30, .94), (.0, .9, -.3)), fL=(-.66, .44, .08, 16, 76), fR=(-.72, -.42, .08, -18, 76)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (12, a), (17, a), (22, b), (25, b), (34, {**g, 'hdR': f['hdR']}), (41, g), (79, g), lead=.4); return shift(p, hip=col(0, 0, .03 * bump(n, 34, 36, 36, 42))), {}
@clip('death2', land=26 / FPS)
def _():   # thrown on his back like a tree
    n = 68; a = pose(hip=(-.22, 0, -.04), hy=6, hp=-14, cy=12, cp=-26, cr=-5, head=(6, -28, -8), nk=(6, -24, -4), jaw=42, hR=(.36, -.42, .36), eR=(-.2, -1, -.4), ax=CL((.4, -.3, .85), (-.8, 0, .4)), hL=(.22, .46, -.30), eL=(-.4, 1, -.2), sh=HM((.30, .62, -.72), (.8, 0, .5)), fL=(.34, .54, .18, 12, 0), fR=(-.32, -.58, 0, -24, 20)); f = pose(hip=(-1.02, 0, -1.02), hy=5, hp=-80, cy=8, cp=-82, cr=-5, head=(-18, -74, -30), nk=(-6, -80, -14), jaw=34, cf=1, hR=(.10, -.58, .20), eR=(-.3, -1, .2), ax=CL((.4, -.5, .7), (0, 0, 1)), hL=(.04, .52, -.50), eL=(-.4, 1, .2), sh=HM((.05, .55, -.83), (.0, .83, .55)), fL=(.06, .56, .12, 26, -40), fR=(.0, -.56, .08, -36, -34)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (7, a), (12, a), (26, {**g, 'hdR': f['hdR']}), (33, g), (67, g), lead=.3); k = bump(n, 26, 29, 29, 35); return turn(shift(p, hip=col(0, 0, .045 * k)), body=pitch(5 * k), head=pitch(12 * k)), {}
@clip('death3', land=30 / FPS)
def _():   # swings once more at nothing, the weight of the hammer turns him and lays him on his right side
    n = 74; a = pose(hip=(.04, -.05, -.24), hy=-26, hp=8, cy=-56, cp=22, cr=12, head=(-40, 6, 14), nk=(-46, 12, 8), jaw=38, hR=(.10, -.50, -.30), eR=(-.9, -.6, 0), ax=CL((.4, -.6, -.4), (.5, 0, .8)), hL=(.60, -.18, -.40), eL=(-.2, 1, 0), sh=HM((.40, -.84, -.36), (-.8, -.4, 0)), fL=(.34, .50, 0, -14, 10), fR=(-.16, -.58, 0, -40, 20)); f = pose(hip=(.04, -.52, -1.02), hy=-40, hp=8, hr=78, cy=-34, cp=12, cr=80, head=(-54, 10, 92), nk=(-44, 12, 87), jaw=26, cf=1, hR=(.48, .10, .08), eR=(-.2, .2, -1), ax=CL((.9, .1, .1), (0, .9, .2)), hL=(.44, .06, -.40), eL=(-.2, .6, .6), sh=HM((.80, -.30, -.50), (.4, .0, .9)), fL=(.80, .10, .16, -30, 46), fR=(.92, -.24, .08, -40, 40)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (9, a), (14, a), (30, {**g, 'hdR': f['hdR']}), (37, g), (73, g), lead=.5); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # hammer up in both fists, howl
    n = 131; r = R1(); u = pose(hip=(-.02, 0, .0), hp=-6, cp=-18, cy=0, head=(0, -46, 0), nk=(0, -32, 0), jaw=36, hR=(.20, .02, .62), eR=(0, -1, .1), ax=CL((0, .4, .9), (-.9, 0, 0)), hL=(.18, -.06, .60), eL=(0, 1, .1), sh=HM((.06, -.80, .60), (.9, 0, 0)), fL=(.26, .54, 0, 14, 0), fR=(.0, -.56, 0, -18, 0)); p = seq(n, (0, r), (8, r), (30, u), (94, u), (116, r), (130, r), lead=.6); k = bump(n, 32, 38, 86, 94); t = np.arange(n); return both(turn(shift(p, hip=col(0, 0, tremble(n, .005, 3) * k), mis=col(-12 * k * (.5 + .5 * np.sin(t * .2)), 0, 0)), body=pitch(-3 * k * np.sin(t * .1) ** 2), head=yaw(8 * k * np.sin(t * .1))), bump(n, 12, 26, 98, 112), .55, True), {}
@clip('victory2', True)
def _():   # sets the hammer down and beats his chest with the free fist
    n = 121; r = R1(); u = R1(hip=(.0, .03, -.04), hp=-2, cp=-6, cy=0, head=(0, -14, 0), nk=(0, -8, 0), jaw=32, hL=(.36, .02, -.62), sh=HM((.25, -.10, -.96), (.9, -.3, .25))); o = {**dict(hR=V(.42, -.24, -.10), eR=nrm(V(-.2, -1, .1)), ax=axe(*CL((.2, .7, .6), (.7, 0, -.2))))}; i = {**dict(hR=V(.27, .22, -.14), eR=nrm(V(-.1, -1, .1)), ax=axe(*CL((-.1, .98, .1), (.9, 0, .1))))}; A, B = {**u, **o}, {**u, **i}; p = seq(n, (0, r), (6, r), (22, A), (27, B), (34, A), (39, B), (46, A), (51, B), (58, A), (63, B), (72, B), (100, r), (120, r), lead=.3); t = np.arange(n); z = sum((t >= j) * np.exp(-np.maximum(0, t - j) / 2.6) * np.sin(np.maximum(0, t - j) * 1.5) for j in (27, 39, 51, 63)); return turn(shift(p, hip=col(-.012 * z, 0, 0)), body=pitch(-3.5 * z), head=pitch(4 * z)), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; k = bump(n, 28, 40, 78, 94); p = wolf(over(R3(), chR=E(-6, -6, 2), hdR=E(2, -28, -4), nkR=E(0, -16, 0)), n, 41, .7); return turn(shift(p, hip=col(-.05 * k, 0, -.04 * k), hR=col(.08 * k, -.06 * k, .16 * k), mis=col(14 * k, 0, 0)), body=pitch(-5 * k)), {}
@clip('panic', True)
def _():   # runs, but still drags his hammer; looks back once
    m = 21; q, v, u = go(RUN(hip=(.10, 0, -.26), hp=18, cp=48, jaw=36, hL=(-.10, .24, -.64), eL=(-1, .4, .2), sh=HM((-.70, .26, -.48), (-.5, 0, .85))), m, 5.4, .35, .30, .10, .28, (5, -7), strike=-4, off=54); q = tread(q, u, 2 * np.pi * .18, .04, .06, 14, 6, 1.4); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 16, 24, 46, 56); return turn(p, body=yaw(-20 * k), head=yaw(-46 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(.06, 0, -.50), hy=0, hp=16, cy=0, cp=40, cr=0, head=(0, 34, 0), nk=(0, 38, 0), jaw=12, hL=(.50, -.14, -.34), eL=(-.6, 1, 0), sh=HM((.30, .10, -.95), (.9, 0, .3)), fL=(.56, .56, 0, 14, 0), fR=(-.38, -.62, 0, -26, 24)), n); return both(turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3)), mis=col(np.abs(t(5, 6)), 0, 0)), body=pitch(t(1.3, 7)), head=roll(t(3, 8))), 1., .16, True), {}
LO = pose(hip=(0, 0, -.08), cp=8, hR=(.18, -.58, .04), eR=(-.5, -1, -.2), ax=CL((.3, -.8, .3)), hL=(.16, .56, -.10), eL=(-.5, 1, -.2), sh=HM((.5, .6, -.5)), jaw=34, fL=(.18, .46, .38, 8, 30), fR=(-.16, -.48, .40, -16, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
