"""All movements of the Executioner, Morrin Gruftkette.  FIG=henker python henker.py [name ...] -> out/henker.json + .bin
A beheaded giant with a gravestone axe. Everything starts slowly from the hips, the stone has to be set moving, then nothing stops it: the blow pulls him round and he has to wait until it hangs still. The hook chain is a real hanging chain."""
import sys
from base import *
if FIG.get('robe'):
    import umotion; from robes import robes; umotion.EXTRA.append(robes)
    def settle(*a, **k):
        h = umotion.EXTRA[:]; umotion.EXTRA.clear()
        try: return umotion.settle(*a, **k)
        finally: umotion.EXTRA.extend(h)
FI = ((0, 0, -1), (1, 0, 0)); fist = lambda d, u=(1, 0, 0): (d, u); SHO = ((-.33, .18, .93), (.93, .05, .33))     # axe on the shoulder
FT = dict(fL=(.30, .38, 0, 10, 0), fR=(-.10, -.42, 0, -20, 0))
R1 = but(pose, hip=(0, .01, -.03), hy=-4, hp=0, hr=2, cy=-6, cp=2, cr=4, head=(2, 6, -6), nk=(0, 4, -2), jaw=4, hR=(.44, -.10, -.02), eR=(-.1, -.5, -1), ax=SHO, hL=(.10, .16, -.82), eL=(-1, .6, 0), sh=FI, fL=(.20, .37, 0, 8, 0), fR=(.0, -.39, 0, -16, 0))
R2 = but(R1, hip=(.0, -.04, -.04), hr=-3, cr=-4, cy=4, head=(-4, 8, 8)); R3 = but(R1, hip=(.01, .03, -.03), cy=-10, cp=5, head=(6, 10, -8))
G1 = but(pose, hip=(.0, .02, -.12), hy=-14, hp=3, hr=1, cy=-26, cp=12, cr=5, head=(0, 6, -6), nk=(-8, 8, -2), jaw=12, hR=(.24, -.34, -.34), eR=(-.7, -1, .0), ax=((.30, -.42, .86), (.90, .25, -.20)), hL=(.42, .16, -.52), eL=(-.6, 1, .1), sh=fist((.5, 0, -.86), (.86, 0, .5)), **FT)
G2 = but(G1, hip=(.02, .05, -.15), cy=-32, cp=15, cr=2, head=(2, 8, 6), hR=(.18, -.38, -.26)); G3 = but(G1, hip=(.0, -.03, -.10), cy=-14, cp=9, cr=8, head=(-2, 4, -12))
def heavy(p0, n, seed, s=1.):
    """breathes like a bellows although he is dead: the whole huge trunk lifts and sinks, the head hangs and rolls on the cut neck"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 23 + i, f); b = np.sin(np.arange(n) / (n - 1) * 2 * np.pi * max(1, round(n / 45))); p = hold(p0, n); p = shift(p, hip=col(L(.010, 1), L(.020, 2), .010 * b * s), hR=col(L(.010, 3), 0, .018 * b * s), hL=col(L(.03, 4), L(.02, 5), .014 * b * s), mis=col(4 + 4 * b, 0, 0))
    return turn(p, hipR=roll(L(1.4, 6)), body=yaw(L(2, 7)) * pitch(L(1.2, 8) - 2.2 * b * s) * roll(L(1.6, 9)), head=yaw(L(5, 10)) * pitch(2.5 * b + L(2, 11)) * roll(L(5, 12) + ticks(n, 3 * s, seed, 14)))
@clip('idle', True)
def _(): return heavy(R1(), 101, 1), {}
@clip('idle2', True)
def _():   # sets the axe down on its head and looks along the edge, wipes nothing off
    n = 141; a = R2(); d = R2(hip=(.02, -.04, -.10), cp=14, cy=-14, hR=(.34, -.14, -.36), eR=(-.6, -1, 0), ax=((.24, -.10, -.96), (.95, 0, .24)), head=(-14, 20, 10), nk=(-8, 14, 4), jaw=10); p = seq(n, (0, a), (12, a), (34, d), (104, d), (126, a), (140, a), lead=.6); h = heavy(a, n, 2, .7); p = shift(p, hip=h['hip'] - a['hip']); k = bump(n, 38, 50, 90, 100); return thud(turn(p, head=yaw(16 * k * np.sin((np.arange(n) - 38) * .11)) * pitch(6 * k)), 33, .008), {}
@clip('idle3', True)
def _():   # swings the hook in lazy circles beside his knee
    n = 121; u = np.arange(n) / 24 * 2 * np.pi; k = bump(n, 14, 30, 90, 106); p = heavy(R3(), n, 3, .8); return turn(shift(p, hL=col(.10 * k * np.cos(u), .06 * k, .16 * k + .09 * k * np.sin(u))), body=roll(-2 * k * np.sin(u)), head=yaw(22 * k) * pitch(8 * k)), {}
@clip('ready', True)
def _(): return heavy(G1(), 71, 4, .9), {}
@clip('ready2', True)
def _():   # weighs the axe: lets it sink and hauls it up again
    n = 97; p = heavy(G2(), n, 5, .7); w = .5 - .5 * np.cos(np.arange(n) / (n - 1) * 4 * np.pi); p = turn(shift(p, hip=col(0, .03 * np.sin(np.arange(n) / (n - 1) * 4 * np.pi), -.03 * w), hR=col(.10 * w, 0, -.16 * w)), body=pitch(5 * w) * yaw(6 * w)); p['ax'] = (pitch(34 * w) * Ro.from_quat(p['ax'])).as_quat(); return p, {}
@clip('ready3', True)
def _():   # draws the blade slowly past his own cut throat: you are next
    n = 117; a = G1(); b = G1(hip=(.0, 0, -.06), cy=-6, cp=-4, cr=0, head=(10, -10, -12), nk=(4, -8, -6), jaw=20, hR=(.42, -.18, .02), eR=(-.2, -1, -.6), ax=((.10, .80, .60), (.75, -.4, .5)), hL=(.14, .22, -.76), sh=FI); c = over(b, hR=(.46, -.40, .06), hdR=E(-14, -6, 14)); p = seq(n, (0, a), (24, b), (40, b), (72, c), (80, c), (104, a), (116, a), lead=.4); h = heavy(a, n, 6, .5); return shift(p, hip=h['hip'] - a['hip']), {}
# ------------------------------------------------ going
def tread(p, u, a, sw, up, tw, rl, arm): q = np.cos(u - a); return turn(shift(p, hip=col(.015 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.) - .3 * up * np.exp(3 * (np.cos(2 * u - .3) - 1))), hR=col(-.10 * arm * np.cos(u), 0, .02 * np.cos(2 * u + .7)), hL=col(-.34 * arm * np.cos(u - .35), 0, .10 * arm * (1 + np.cos(u + 2.8))), mis=col(5 * np.cos(2 * u + 1), 0, 0)), hipR=yaw(-tw * np.cos(u)) * roll(-.6 * rl * q), body=yaw(1.1 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(2.5 * np.cos(2 * u + .7)), head=yaw(-.7 * tw * np.cos(u - .5)) * roll(1.6 * rl * np.cos(u - a - 1.)) * pitch(4 * np.cos(2 * u + 1.6)))
@clip('walk', True)
def _(): p, v, u = go(R1(hip=(.02, 0, -.07), hy=0, hr=0, cy=0, cp=8, cr=0, head=(0, 8, 0)), 37, 1.55, .62, .11, .02, .22, (12, -14), strike=-14, off=38); return tread(p, u, 2 * np.pi * .31, .075, .026, 9, 7, .7), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(G1(hip=(.02, 0, -.13), hy=0, hr=0, cy=-12, cr=0, head=(0, 8, 0)), 36, 1.5, .62, .10, .02, .25, (14, -16), strike=-12, off=34); return tread(p, u, 2 * np.pi * .31, .06, .022, 8, 6, .4), dict(speed=v)
@clip('run', True)
def _(): p, v, u = go(R1(hip=(.06, 0, -.15), hy=0, hr=0, hp=8, cy=0, cp=22, cr=0, head=(0, 6, 0), nk=(0, 12, 0), jaw=18, hR=(.42, -.14, -.08), hL=(.12, .24, -.62), eL=(-1, .7, 0), sh=fist((.2, .2, -.95))), 23, 4.7, .34, .24, .06, .18, (8, -10), strike=-10, off=54); return tread(p, u, 2 * np.pi * .17, .045, .050, 13, 8, .75), dict(speed=v)
@clip('run2', True)
def _(): p, v, u = go(G1(hip=(.06, 0, -.16), hy=0, hr=0, hp=8, cy=-10, cp=24, cr=0, head=(0, 6, 0), nk=(0, 12, 0), jaw=22, hR=(-.10, -.44, -.42), eR=(-1, -.8, .1), ax=((-.72, -.45, -.10), (.0, .3, .95)), hL=(.30, .24, -.46), sh=fist((.6, .1, -.8))), 23, 4.7, .34, .24, .06, .18, (8, -10), strike=-10, off=54); return tread(p, u, 2 * np.pi * .17, .045, .050, 13, 8, .6), dict(speed=v)
# ------------------------------------------------ blows
LF = dict(fL=(.62, .36, 0, 6, 0), fR=(-.24, -.42, 0, -26, 36)); ST = dict(fL=(.26, .40, 0, 10, 0), fR=(-.16, -.44, 0, -24, 0)); hang = dict(hL=(-.10, .34, -.62), eL=(-1, .7, 0), sh=fist((-.3, .3, -.9)))
def rest(**k): return G1(**{**dict(hip=(.14, .0, -.16), cy=0, cp=18, jaw=16, hR=(.34, -.24, -.46), ax=((.70, -.25, .30), (.3, 0, -.9)), fL=(.62, .36, 0, 6, 0), fR=(-.20, -.42, 0, -22, 18)), **k})
@clip('attack')
def _():   # the beheading: level with the neck, from far behind, the stone drags him right round
    n = 50; s = G1(); w = pose(hip=(-.08, -.06, -.13), hy=-38, hp=2, cy=-84, cp=4, cr=10, head=(-14, 6, -10), nk=(-50, 6, 0), jaw=12, hR=(.02, -.66, .02), eR=(-.4, -.4, -.8), ax=((-.55, -.82, .16), (.80, -.56, -.05)), hL=(.50, .06, -.28), sh=fist((.8, 0, -.6), (.6, 0, .8)), **ST); m = pose(hip=(.12, .0, -.17), hy=4, hp=6, cy=-2, cp=10, cr=0, head=(2, 6, 0), jaw=26, hR=(.74, -.28, -.06), eR=(-.2, -.6, -.8), ax=((.94, -.32, .05), (.32, .94, 0)), fL=(.44, .38, 0, 14, 0), fR=(-.18, -.43, 0, -14, 24), **hang)
    e = pose(hip=(.14, .07, -.17), hy=40, hp=6, cy=78, cp=14, cr=-12, head=(46, 10, 12), nk=(60, 12, 0), jaw=20, hR=(.56, .08, -.06), eR=(-.2, -.7, -.7), ax=((.42, .90, .05), (-.90, .42, 0)), fL=(.44, .38, 0, 24, 0), fR=(-.18, -.43, 0, 6, 50), hL=(-.34, .40, -.44), eL=(-1, .5, 0), sh=fist((-.6, .5, -.6))); r = rest(cy=30, hy=14, hR=(.34, -.10, -.44), ax=((.62, .50, -.20), (-.3, 0, -.9)), fL=(.44, .38, 0, 14, 0), fR=(-.18, -.43, 0, -10, 24))
    p = seq(n, (0, s), (11, w), (15, w), (19, m), (23, e), (29, e), (38, r), (49, s), lead=.8); return step(step(p, 'L', 13, 19, .10), 'L', 39, 48, .06), dict(hit=19 / (n - 1))
@clip('attack2')
def _():   # straight down on the block: heaves the axe over his head, lets it fall, has to wrench it out of the floor
    n = 54; s = G1(); w = pose(hip=(-.08, 0, -.02), hy=-10, hp=-6, cy=-18, cp=-20, cr=6, head=(-2, -4, -8), nk=(-6, -8, -4), jaw=26, hR=(.10, -.14, .62), eR=(-.1, -1, .1), ax=((-.72, .02, .62), (.62, 0, .72)), hL=(.46, .16, -.22), sh=fist((.9, .1, -.4), (.4, 0, .9)), **ST); h = pose(hip=(.22, .0, -.32), hy=12, hp=18, cy=18, cp=40, cr=-6, head=(4, 22, 4), nk=(8, 32, 0), jaw=14, hR=(.66, .02, -.44), eR=(-.4, -1, .2), ax=((.90, .02, -.38), (-.38, 0, -.90)), **LF, **hang); hh = over(h, hip=(.22, 0, -.35), hR=(.62, .02, -.52))
    p = seq(n, (0, s), (12, w), (17, w), (21, h), (24, hh), (31, hh), (35, over(hh, hip=(.17, .0, -.29), hR=(.60, .0, -.48))), (42, rest()), (53, s), lead=.9); p = step(step(p, 'L', 15, 21, .13), 'L', 43, 52, .06); return thud(thud(p, 21, .05), 35, .015), dict(hit=21 / (n - 1))
@clip('attack3')
def _():   # backhand: the same way back, from low left up across
    n = 50; s = G1(); w = pose(hip=(.02, .08, -.16), hy=30, hp=8, cy=66, cp=16, cr=-10, head=(30, 12, 10), nk=(46, 14, 0), jaw=12, hR=(.44, .14, -.30), eR=(-.1, -1, -.2), ax=((.05, .98, -.12), (.98, -.05, 0)), hL=(-.10, .40, -.56), eL=(-1, .5, 0), sh=fist((-.4, .5, -.8)), **ST); m = pose(hip=(.10, .0, -.13), hy=-2, hp=2, cy=2, cp=4, head=(0, 4, 0), jaw=26, hR=(.72, -.24, -.02), eR=(-.1, -.6, -.8), ax=((.96, .20, .12), (.20, -.98, 0)), hL=(.10, .44, -.44), sh=fist((.2, .6, -.7)), fL=(.40, .38, 0, 6, 0), fR=(-.18, -.43, 0, -26, 16)); e = pose(hip=(.04, -.08, -.10), hy=-34, hp=-2, cy=-70, cp=-6, cr=14, head=(-40, 0, -14), nk=(-54, -2, 0), jaw=22, hR=(.24, -.62, .20), eR=(-.4, -.4, -.8), ax=((-.20, -.90, .36), (-.95, .2, .0)), hL=(.44, .20, -.34), sh=fist((.8, .3, -.5), (.5, 0, .8)), fL=(.40, .38, 0, -6, 0), fR=(-.18, -.43, 0, -40, 0))
    p = seq(n, (0, s), (10, w), (15, w), (19, m), (23, e), (30, e), (39, rest(cy=-20, hR=(.16, -.44, -.20), ax=((.15, -.62, .76), (.55, .72, .35)), fL=(.40, .38, 0, -6, 0))), (49, s), lead=.8); return step(p, 'L', 13, 19, .09), dict(hit=19 / (n - 1))
@clip('attack4')
def _():   # the hook: whirls it once beside him and lashes it over his head down on the enemy
    n = 52; s = G1(); a = pose(hip=(-.04, .06, -.12), hy=18, cy=40, cp=4, cr=-8, head=(8, 6, 8), nk=(24, 6, 0), jaw=12, hR=(.30, -.28, -.36), ax=((.4, -.3, .85), (.9, 0, -.4)), hL=(-.30, .52, -.10), eL=(-.6, .6, -.6), sh=fist((-.5, .8, .1)), **ST); b = over(a, hL=(-.12, .30, .60), sh=shield((-.7, .1, .7), (.7, 0, .7)), eL=(-.1, 1, .1), hdR=E(4, -4, 6)); h = pose(hip=(.16, .0, -.20), hy=-14, hp=12, cy=-24, cp=26, cr=6, head=(-6, 12, -4), nk=(-14, 20, 0), jaw=26, hR=(-.10, -.44, -.44), eR=(-1, -.8, 0), ax=((-.3, -.5, .75), (.9, 0, .3)), hL=(.78, .06, -.08), eL=(-.2, 1, 0), sh=fist((.92, -.1, -.36), (.36, 0, .92)), **LF); f = over(h, hL=(.62, .10, -.40), sh=shield((.6, -.1, -.8), (.8, 0, .6)))
    p = seq(n, (0, s), (6, over(a, hL=(.20, .46, -.50))), (11, a), (16, b), (20, h), (24, f), (31, f), (40, rest(cy=-14, hR=(.10, -.36, -.40), ax=((.1, -.4, .85), (.9, .2, 0)))), (51, s), lead=.5); return step(step(p, 'L', 14, 20, .11), 'L', 41, 50, .06), dict(hit=21 / (n - 1))
@clip('attack5')
def _():   # from the floor upwards: the axe head scrapes past his foot and rips up
    n = 52; s = G1(); w = pose(hip=(-.04, -.07, -.26), hy=-30, hp=10, cy=-56, cp=24, cr=16, head=(-16, 6, -10), nk=(-32, 16, 0), jaw=12, hR=(-.10, -.50, -.56), eR=(-.8, -.9, .2), ax=((-.70, -.45, -.10), (.0, .2, .97)), hL=(.48, .08, -.40), sh=fist((.7, 0, -.7)), **ST); m = pose(hip=(.14, .0, -.20), hy=2, hp=6, cy=-4, cp=10, cr=2, head=(0, 6, 0), jaw=26, hR=(.66, -.22, -.40), eR=(-.4, -1, -.1), ax=((.96, -.15, -.10), (.1, 0, .99)), fL=(.48, .37, 0, 8, 0), fR=(-.20, -.43, 0, -20, 34), **hang); e = pose(hip=(.12, .05, -.05), hy=24, hp=-6, cy=44, cp=-18, cr=-10, head=(16, -12, 8), nk=(26, -14, 0), jaw=30, hR=(.46, .06, .54), eR=(.0, -1, -.3), ax=((-.12, .42, .90), (-.9, .1, -.2)), fL=(.48, .37, 0, 18, 0), fR=(-.20, -.43, 0, -4, 58), **hang)
    p = seq(n, (0, s), (11, w), (15, w), (19, m), (23, e), (30, e), (40, rest(fL=(.48, .37, 0, 8, 0))), (51, s), lead=.7); return step(step(p, 'L', 13, 19, .08), 'L', 41, 50, .06), dict(hit=19 / (n - 1))
@clip('attack6')
def _():   # execution: plants the hook hand forward as if holding a neck down, then the longest swing of all, down to one knee
    n = 60; s = G1(); g = pose(hip=(.04, .02, -.22), hy=-16, hp=8, cy=-34, cp=20, cr=4, head=(-4, 18, 0), nk=(-16, 18, 0), jaw=8, hR=(-.02, -.52, -.16), eR=(-.7, -.9, 0), ax=((-.35, -.55, .75), (.9, 0, .4)), hL=(.66, -.04, -.46), sh=fist((.5, 0, -.86)), **ST); w = pose(hip=(-.04, 0, .0), hy=-16, hp=-8, cy=-30, cp=-24, cr=8, head=(0, 2, -8), nk=(-12, -8, 0), jaw=34, hR=(.02, -.14, .68), eR=(0, -1, .1), ax=((-.90, .02, .30), (.30, 0, .95)), hL=(.60, .02, -.20), sh=fist((.8, 0, -.5)), **ST); KN = dict(fL=(.62, .36, 0, 6, 0), fR=(-.34, -.36, .02, -14, 76)); h = pose(hip=(.16, .0, -.58), hy=12, hp=20, cy=22, cp=46, cr=-6, head=(6, 28, 4), nk=(10, 38, 0), jaw=12, hR=(.66, .04, -.36), eR=(-.3, -1, .3), ax=((.96, .0, -.26), (-.26, 0, -.96)), **KN, **hang); u = pose(hip=(.14, .0, -.40), hy=4, hp=12, cy=6, cp=30, cr=2, head=(4, 20, -6), jaw=12, hR=(.44, -.14, -.46), ax=((.80, -.1, -.10), (0, 0, -1)), fL=(.62, .36, 0, 6, 0), fR=(-.28, -.40, 0, -20, 50), **hang)
    p = seq(n, (0, s), (8, g), (12, g), (20, w), (24, w), (28, h), (37, h), (46, u), (59, s), lead=.8); p = step(step(p, 'L', 22, 28, .16), 'L', 49, 58, .06); return thud(p, 28, .055), dict(hit=28 / (n - 1))
# ------------------------------------------------ his arts
@clip('cast')
def _():   # Q, throws the hook out along a line, it bites, he hauls it in with his whole weight
    n = 62; s = G1(); a = pose(hip=(-.08, .08, -.14), hy=30, cy=64, cp=2, cr=-10, head=(0, 4, 6), nk=(30, 4, 0), jaw=14, hR=(.34, -.24, -.40), ax=((.4, -.4, .8), (.9, 0, -.4)), hL=(-.38, .50, .10), eL=(-.6, .5, -.6), sh=fist((-.8, .5, .3), (.3, 0, .8)), **ST); t = pose(hip=(.20, -.02, -.18), hy=-26, hp=12, cy=-50, cp=20, cr=6, head=(-2, 6, 0), nk=(-24, 12, 0), jaw=36, hR=(-.22, -.44, -.40), eR=(-1, -.8, 0), ax=((-.4, -.5, .7), (.9, 0, .4)), hL=(.86, .08, .10), eL=(-.1, 1, 0), sh=fist((.98, 0, .1), (0, 0, 1)), **LF); y = pose(hip=(-.12, .06, -.24), hy=24, hp=-6, cy=50, cp=-14, cr=-8, head=(0, 0, 6), nk=(24, -6, 0), jaw=28, hR=(.40, -.30, -.30), ax=((.5, -.4, .7), (.8, 0, -.5)), hL=(.10, .42, -.30), eL=(-1, .7, 0), sh=fist((.95, 0, .1), (0, 0, 1)), fL=(.62, .36, 0, 6, -10), fR=(-.24, -.42, 0, -30, 0))
    p = seq(n, (0, s), (6, over(a, hL=(.10, .56, -.40))), (11, a), (15, a), (20, t), (30, t), (38, y), (45, y), (61, s), lead=.5); p = step(step(p, 'L', 14, 20, .12), 'L', 46, 56, .08); return turn(p, body=pitch(tremble(n, 1.6, 7) * bump(n, 30, 34, 42, 46))), dict(hit=20 / (n - 1))
@clip('castw')
def _():   # W, the shackle: drives the hook down into the floor and treads on the chain
    n = 50; s = G1(); w = pose(hip=(-.04, 0, .0), hy=8, hp=-4, cy=14, cp=-16, cr=-6, head=(0, -4, 4), jaw=24, hR=(.10, -.46, -.36), eR=(-1, -.8, 0), ax=((-.2, -.5, .8), (.9, 0, .2)), hL=(.10, .16, .66), eL=(-.1, 1, .1), sh=fist((-.4, 0, .9), (.9, 0, .4)), fL=(.40, .36, .26, 6, 6), fR=(-.10, -.42, 0, -20, 0)); h = pose(hip=(.14, .02, -.34), hy=-8, hp=16, cy=-14, cp=40, cr=4, head=(-2, 20, 0), nk=(-4, 32, 0), jaw=14, hR=(-.16, -.46, -.30), eR=(-1, -.8, 0), ax=((-.5, -.4, .7), (.8, 0, .5)), hL=(.56, .06, -.62), eL=(-.5, 1, 0), sh=fist((.3, 0, -.95)), fL=(.50, .36, 0, 6, 0), fR=(-.20, -.42, 0, -24, 30))
    p = seq(n, (0, s), (11, w), (15, w), (19, h), (32, h), (49, s), lead=.6); return thud(step(p, 'L', 38, 47, .06), 19, .04), dict(hit=19 / (n - 1))
@clip('ult')
def _():   # R, buried alive: rams the axe head into the ground with both fists' weight, leans on it, drags the grave open
    n = 76; s = G1(); w = pose(hip=(-.06, 0, .02), hp=-8, cy=0, cp=-26, head=(0, -10, 0), nk=(0, -14, 0), jaw=38, hR=(.28, -.12, .64), eR=(0, -1, 0), ax=((-.62, .10, .75), (.75, 0, .62)), hL=(.30, .22, .56), eL=(0, 1, 0), sh=fist((.2, -.4, .9), (.9, 0, -.2)), **ST); h = pose(hip=(.10, 0, -.42), hp=16, cp=42, head=(0, 26, 0), nk=(0, 36, 0), jaw=14, hR=(.62, -.06, -.40), eR=(-.4, -1, 0), ax=((.72, .06, -.68), (-.68, 0, -.72)), hL=(.54, .02, -.30), eL=(-.3, 1, 0), sh=fist((.3, -.5, -.8)), fL=(.40, .44, 0, 16, 0), fR=(-.30, -.46, 0, -26, 40)); d = pose(hip=(-.18, -.02, -.34), hy=-14, hp=8, cy=-34, cp=24, cr=8, head=(-10, 16, -8), nk=(-20, 20, 0), jaw=30, hR=(.40, -.30, -.52), eR=(-.8, -1, 0), ax=((.62, .10, -.74), (-.74, 0, -.62)), hL=(.62, -.04, -.40), eL=(-.3, 1, 0), sh=fist((.5, -.4, -.7)), fL=(.40, .44, 0, 16, -6), fR=(-.30, -.46, 0, -26, 0))
    p = seq(n, (0, s), (14, w), (20, w), (25, h), (40, h), (54, d), (59, d), (75, s), lead=.7); q = bump(n, 27, 30, 50, 56); return turn(shift(thud(p, 25, .055), hip=col(tremble(n, .008, 3) * q, tremble(n, .010, 4) * q, 0)), body=yaw(tremble(n, 2.5, 5) * q) * pitch(tremble(n, 2., 6) * q)), dict(hit=25 / (n - 1))
# ------------------------------------------------ being hit: a mountain, small answers
@clip('hit1')
def _(): return jolt(G1(), 13, (-.025, .01, -.015), -8, -5, 4, -16), {}
@clip('hit2')
def _(): return jolt(G1(), 13, (-.01, -.03, -.025), 8, 4, -6, 14), {}
@clip('hithard')
def _():
    n = 30; F = dict(fL=(.10, .40, 0, 10, -6), fR=(-.40, -.44, 0, -24, 0)); b = pose(hip=(-.20, -.02, -.12), hy=-12, hp=-8, cy=-30, cp=-18, cr=10, head=(-24, -16, 16), nk=(-26, -18, 8), jaw=30, hR=(.06, -.58, -.24), ax=((-.1, -.7, .7), (.9, 0, .1)), hL=(.36, .46, -.20), eL=(-.4, .8, -.4), sh=fist((.6, .6, -.4)), **F); p = seq(n, (0, G1()), (5, b), (11, b), (20, G1(hip=(-.10, 0, -.20), cp=20, head=(4, 16, -10), **F)), (29, G1()), lead=.5); return step(step(p, 'R', 0, 6, .06, 6), 'L', 20, 28, .06), {}
@clip('block1')
def _(): return guard(G1(), G1(hip=(-.02, 0, -.15), cy=-10, cp=10, cr=0, head=(0, 12, 0), hR=(.50, -.16, -.14), eR=(-.4, -1, 0), ax=((.12, .62, .78), (.95, 0, -.1)), hL=(.44, .10, -.30)), 15, 9, -.03, -3, -4), {}    # behind the gravestone
@clip('block2')
def _(): return guard(G1(), G1(hip=(-.02, .02, -.16), hy=-24, cy=-54, cp=14, cr=8, head=(-6, 16, -6), hL=(.42, .18, .02), eL=(-.3, 1, -.6), sh=fist((.2, -.3, .9), (.9, 0, -.2))), 15, 9, -.03, 7, -3), {}   # iron forearm
# ------------------------------------------------ dying
@clip('death', land=31 / FPS)
def _():   # sinks on both knees, holds himself on the axe once more, then the whole mountain falls forward
    n = 72; K = dict(fL=(-.40, .32, .02, 6, 82), fR=(-.46, -.34, .02, -10, 82)); a = pose(hip=(.02, .02, -.30), hp=6, cy=-8, cp=16, cr=6, head=(4, 18, -12), jaw=26, hR=(.40, -.20, -.40), ax=((.30, .05, -.95), (.95, 0, .3)), hL=(.24, .26, -.56), sh=fist((.3, .2, -.9)), fL=(.20, .38, 0, 10, 0), fR=(-.30, -.42, 0, -20, 40)); b = pose(hip=(.04, 0, -.62), hp=8, cy=-4, cp=22, cr=4, head=(6, 34, -8), nk=(2, 32, -2), jaw=22, hR=(.46, -.16, -.30), ax=((.26, .05, -.96), (.95, 0, .26)), hL=(.26, .28, -.50), sh=fist((.4, .2, -.9)), **K)
    f = pose(hip=(.40, .02, -.96), hp=78, cp=84, cr=4, head=(26, 78, 20), nk=(14, 82, 8), jaw=14, cf=1, hR=(.10, -.46, .46), eR=(-.3, -1, 0), ax=((.3, -.5, .8), (.4, .8, .3)), hL=(-.02, .50, .16), eL=(-.4, 1, 0), sh=fist((-.1, .5, .8)), fL=(-.60, .30, .04, 12, 100), fR=(-.66, -.32, .04, -16, 100)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, G1()), (8, a), (14, b), (23, b), (32, {**g, 'hdR': f['hdR']}), (38, g), (71, g), lead=.5); return shift(p, hip=col(0, 0, .03 * bump(n, 32, 34, 34, 39))), {}
@clip('death2', land=27 / FPS)
def _():   # one step back, the axe pulls him over: falls like a gate
    n = 66; F = dict(fL=(.06, .40, 0, 10, 0), fR=(-.42, -.44, 0, -24, 0)); a = pose(hip=(-.22, -.02, -.08), hy=-10, hp=-10, cy=-20, cp=-20, cr=8, head=(-8, -18, 10), nk=(-14, -18, 4), jaw=34, hR=(.0, -.44, .34), eR=(-.2, -1, -.2), ax=((-.75, -.4, .5), (.5, 0, .8)), hL=(.30, .48, .02), eL=(-.4, .7, -.5), sh=fist((.5, .7, .1)), **F); f = pose(hip=(-1.00, 0, -1.00), hy=-6, hp=-84, cy=-8, cp=-88, cr=4, head=(10, -84, 24), nk=(0, -86, 12), jaw=30, cf=1, hR=(-.06, -.56, .30), eR=(-.4, -.8, .4), ax=((-.1, -.9, .4), (.3, .4, .85)), hL=(-.10, .60, -.10), eL=(-.4, .9, .2), sh=fist((.1, .9, -.2)), fL=(-.12, .40, .10, 14, -76), fR=(-.20, -.42, .10, -34, -76)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, G1()), (8, a), (14, a), (27, {**g, 'hdR': f['hdR']}), (33, g), (65, g), lead=.3); p = step(p, 'R', 1, 8, .08, 4); k = bump(n, 27, 30, 30, 35); return turn(shift(p, hip=col(0, 0, .05 * k)), body=pitch(4 * k), head=pitch(10 * k)), {}
@clip('death3', land=30 / FPS)
def _():   # the head drops first, he feels for it, then the right knee gives way and he rolls onto his side
    n = 74; a = pose(hip=(.0, .02, -.12), hp=4, cy=-10, cp=14, cr=6, head=(4, 58, -30), nk=(0, 40, -16), jaw=10, hR=(.16, -.36, -.44), ax=((.2, -.3, .8), (.9, 0, -.2)), hL=(.44, -.20, .12), eL=(-.2, 1, -.4), sh=fist((-.2, -.5, .8)), **FT); c = pose(hip=(.02, -.14, -.52), hy=-10, hp=10, hr=14, cy=-20, cp=26, cr=30, head=(0, 50, 30), nk=(-8, 42, 26), jaw=20, hR=(.34, -.40, -.46), ax=((.6, -.6, -.3), (.2, -.2, -.9)), hL=(.36, .10, -.36), sh=fist((.6, -.2, -.7)), fL=(.34, .34, 0, 10, 0), fR=(-.40, -.34, .02, -10, 80))
    f = pose(hip=(.0, -.44, -.94), hy=-10, hp=6, hr=78, cy=-6, cp=6, cr=80, head=(-20, 20, 96), nk=(-10, 18, 92), jaw=24, cf=1, hR=(.62, -.06, .10), eR=(-.2, -.2, -1), ax=((.8, .1, .5), (-.4, .1, .8)), hL=(.46, -.10, -.30), eL=(-.3, .8, 0), sh=fist((.8, -.3, -.4)), fL=(.40, -.16, .10, 10, 60), fR=(.34, -.56, .04, -10, 70)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, G1()), (6, a), (14, a), (22, c), (25, c), (31, {**g, 'hdR': f['hdR']}), (37, g), (73, g), lead=.5); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # lifts the axe straight up, roars, the chain whirls over his head
    n = 121; r = R1(); u = pose(hip=(0, 0, -.02), hp=-2, cp=-16, cy=-4, head=(0, -20, 0), nk=(0, -16, 0), jaw=38, hR=(.18, -.24, .66), eR=(0, -1, -.1), ax=((.02, .05, 1), (1, 0, 0)), hL=(.20, .40, .50), eL=(0, 1, -.3), sh=fist((0, .2, 1), (1, 0, 0)), fL=(.20, .40, 0, 12, 0), fR=(.0, -.42, 0, -18, 0)); p = seq(n, (0, r), (8, r), (22, u), (92, u), (110, r), (120, r), lead=.7); t = np.arange(n); k = bump(n, 26, 36, 84, 94); w = (t - 26) / 19 * 2 * np.pi; return turn(shift(p, hL=col(.10 * k * np.cos(w), .10 * k * np.sin(w), .02 * k), hR=col(0, 0, .03 * k * np.sin(w)), mis=col(4 * k * np.sin(t * 1.3), 0, 0)), body=roll(3 * k * np.sin(w - .5)) * pitch(2 * k * np.cos(w)), head=yaw(10 * k * np.sin(t * .09))), {}
@clip('victory2', True)
def _():   # sets the axe on the floor, leans on it and bows his cut neck to the block
    n = 121; r = R1(); u = pose(hip=(-.02, 0, -.06), hp=4, cy=-4, cp=16, head=(0, 34, -8), nk=(0, 26, -4), jaw=8, hR=(.56, -.02, -.40), eR=(-.6, -1, 0), ax=((.04, .0, -1), (1, 0, .04)), hL=(.10, .20, -.80), sh=FI, fL=(.20, .40, 0, 12, 0), fR=(.0, -.42, 0, -18, 0)); up = over(u, hdR=E(0, -16, 0), nkR=E(0, -6, 0), chR=E(-4, 4, 0)); p = seq(n, (0, r), (18, u), (54, u), (68, up), (94, up), (114, r), (120, r), lead=.6); return shift(thud(p, 18, .01), mis=col(20 * bump(n, 66, 72, 88, 94), 0, 0)), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = heavy(over(R1(), chR=E(-6, -6, 4), hdR=E(2, -18, -6), nkR=E(0, -12, -2)), n, 41, .8); return turn(shift(p, hip=col(-.03 * k, 0, -.02 * k), hL=col(.10 * k, .06 * k, .16 * k), mis=col(16 * k, 0, 0)), body=pitch(-5 * k)), {}
@clip('panic', True)
def _():   # the axe is thrown behind his back while running, chain flying, looks over the shoulder once
    m = 21; q, v, u = go(G1(hip=(.07, 0, -.16), hy=0, hr=0, hp=10, cy=0, cp=24, cr=0, head=(0, 4, 0), nk=(0, 12, 0), jaw=34, hR=(.10, -.44, -.36), eR=(-1, -.8, .1), ax=((.1, -.7, .6), (.9, .2, 0)), hL=(.20, .36, -.36), eL=(-1, .8, 0), sh=fist((.4, .4, -.8))), m, 5.4, .32, .27, .06, .17, (8, -10), strike=-10, off=58); q = tread(q, u, 2 * np.pi * .16, .042, .055, 14, 9, .9); n = 3 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 3 + [x[:1]]) for a, x in q.items()}; k = bump(n, 12, 18, 36, 44); return turn(p, body=yaw(-24 * k), head=yaw(-50 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(G1(hip=(.04, 0, -.32), hy=0, hp=12, cy=0, cp=26, cr=0, head=(0, 26, 0), nk=(0, 28, 0), hR=(.54, -.12, -.24), eR=(-.4, -1, 0), ax=((.10, .10, -.98), (.98, 0, .1)), hL=(.50, .10, -.10), eL=(-.3, 1, 0), sh=fist((.3, -.4, -.8)), fL=(.42, .40, 0, 10, 0), fR=(-.40, -.44, 0, -28, 20)), n); return turn(shift(p, hip=col(t(.005, 1), t(.005, 2), t(.003, 3)), mis=col(8 + np.abs(t(5, 6)), 0, 0)), body=pitch(t(1.1, 7)), head=roll(t(2.5, 8))), {}
LO = pose(hip=(0, 0, -.10), cp=6, hR=(.10, -.56, .0), eR=(-.5, -1, -.2), ax=((.3, -.7, .5), (.8, 0, -.3)), hL=(.16, .56, .0), eL=(-.5, 1, -.2), sh=fist((.3, .8, -.2)), jaw=28, fL=(.12, .36, .34, 8, 36), fR=(-.14, -.40, .36, -16, 38))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
def finish():
    """in every blow of the axe the shaft rolls in the fist so that the cutting edge leads"""
    import json; f = D + '/out/' + os.environ['FIG']; J = json.load(open(f + '.json')); k = len(J['names']); Q = np.fromfile(f + '.bin', '<f4').reshape(-1, k, 3, 4); i = J['names'].index('itemR'); P_ = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); g = H('itemR'); b = nrm(V(*FIG['blade'])); e = V(*FIG['edge']); e = nrm(e - b * (e @ b))
    for c in J['clips']:
        if c['name'] not in ('attack', 'attack2', 'attack3', 'attack5', 'attack6', 'ult'): continue
        n = c['frames']; q = Q[c['start']:c['start'] + n, i]; R = P_.T @ q[:, :, :3].astype(float) @ P_; T = q[:, :, 3] @ P_ + np.einsum('nij,j->ni', R, g); d = R @ b; ed = R @ e; x = T + d * .62; v = np.gradient(x, axis=0); v = v - d * (v * d).sum(1)[:, None]; m = round(c['hit'] * (n - 1))
        a = np.arctan2((np.cross(ed, v) * d).sum(1), (ed * v).sum(1)); a[m - 2:m + 2] = np.unwrap(a[m - 2:m + 2]); a = np.where(np.arange(n) < m - 2, a[m - 2], np.where(np.arange(n) > m + 1, a[m + 1], a)); w = bump(n, max(m - 12, 0), m - 3, m + 3, m + 15); print(c['name'], 'edge turned', np.degrees(a[m - 2:m + 2]).round())
        R = Ro.from_rotvec(d * (a * w)[:, None]).as_matrix() @ R; q[:, :, :3] = P_ @ R @ P_.T; q[:, :, 3] = (T - np.einsum('nij,j->ni', R, g)) @ P_.T
    # the links of the chain keep their turn round their own length: no flipping when the hand passes over them
    from robes import minrot; from scipy.ndimage import gaussian_filter1d as gf; js = [J['names'].index('chain%d' % x) for x in (1, 2, 3)]
    for c in J['clips']:
        n = c['frames']; S = slice(c['start'], c['start'] + n); M = [P_.T @ Q[S, x, :, :3].astype(float) @ P_ for x in js]; O = [Q[S, x, :, 3] @ P_ + m @ H('chain%d' % (y + 1)) for y, (x, m) in enumerate(zip(js, M))]
        d = [m @ (-Z) for m in M]; N_ = M[0].copy()
        for t in range(1, n): N_[t] = minrot(d[0][t - 1:t], d[0][t:t + 1])[0] @ N_[t - 1]
        r = np.einsum('nji,njk->nik', M[0], N_); a = np.unwrap(np.arctan2(-(r[:, 1, 0] - r[:, 0, 1]), r[:, 0, 0] + r[:, 1, 1])); g_ = gf(a, 5., mode='nearest')
        if c['loop']: g_ = g_ + (a[-1] - g_[-1] - a[0] + g_[0]) * np.arange(n) / (n - 1) + a[0] - g_[0]
        k1 = N_ @ Ro.from_rotvec(-Z * (-g_[:, None])).as_matrix() if False else N_ @ Ro.from_rotvec(Z * g_[:, None]).as_matrix(); K_ = [k1]
        for y in (1, 2): K_.append(minrot(d[y - 1], d[y]) @ K_[-1])
        if c['loop'] and np.abs(K_[0][0] - K_[0][-1]).max() > .02: print('chain loop open', c['name'], np.abs(K_[0][0] - K_[0][-1]).max()); continue
        for y, x in enumerate(js): Q[S, x, :, :3] = P_ @ K_[y] @ P_.T; Q[S, x, :, 3] = (O[y] - K_[y] @ H('chain%d' % (y + 1))) @ P_.T
    Q.tofile(f + '.bin')
if __name__ == '__main__': write(sys.argv[1:]); finish()
