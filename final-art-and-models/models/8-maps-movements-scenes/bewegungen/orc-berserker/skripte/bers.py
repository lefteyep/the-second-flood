"""All movements of the orc berserker.  FIG=bers python bers.py [name ...] -> out/bers.json + .bin
A massive brute, bent over, arms down to his knuckles, a cleaver in the right fist and a sickle in the left. He is never still: the breath heaves the whole back, the weight swings from fist to fist, the head snaps about. Every blow comes from the whole trunk and carries him along; after it he does not recover, he already begins the next one.
P(...) takes hands, elbows, blades and edges in world directions (he looks along +X): ax / sh = (where the blade points, where its edge looks) of the right / left weapon."""
import sys
from base import *
from scipy.ndimage import gaussian_filter1d
import umotion
def P(**k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    if not k.get('cf'): k['cp'] = k.get('cp', 0) - 11      # stands a little more upright than the build pose, so that the face shows under the mane
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    for a in ('ax', 'sh'):
        if a in k: k[a] = (w(k[a][0]), w(k[a][1]))
    return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
def mir(**k):
    """the same pose seen in a mirror: left and right change places"""
    o = {}; m = lambda v: (v[0], -v[1], v[2]); sw = dict(hR='hL', hL='hR', eR='eL', eL='eR', ax='sh', sh='ax', fL='fR', fR='fL')
    for a, v in k.items():
        if a in ('hip', 'hR', 'hL', 'eR', 'eL'): o[sw.get(a, a)] = m(v)
        elif a in ('ax', 'sh'): o[sw[a]] = (m(v[0]), m(v[1]))
        elif a in ('fL', 'fR'): o[sw[a]] = (v[0], -v[1], v[2], -v[3], v[4])
        elif a in ('hy', 'hr', 'cy', 'cr'): o[a] = -v
        elif a in ('head', 'nk'): o[a] = (-v[0], v[1], -v[2])
        else: o[a] = v
    return o
def shut(R, T, p, loop, weight):
    """the sheet shows him roaring: jaw 0 here is the closed mouth, 24 the roar of the sheet"""
    R[:, I('jaw')] = R[:, I('jaw')] @ pitch(-22.).as_matrix()
def hem(R, T, p, loop, weight):
    """the long rag between the legs swings towards the knee in front, a little late, and never hangs quite still"""
    n = len(R); h = R[:, I('hips')]; d = np.einsum('nji,nj->ni', h, T[:, I('shinL')] - T[:, I('shinR')])[:, 0]; g = lambda x: gaussian_filter1d(x, 2., mode='wrap' if loop else 'nearest') if n > 8 else x; d = g(np.clip(d / .35, -1, 1)); d = np.roll(d[:-1], 3) if loop and n > 8 else d; d = np.r_[d, d[:1]] if len(d) < n else d
    up = np.clip((h[:, 2, 2] - .4) / .3, 0, 1); w = noise(n, 1., 77, (1, 2, 3)) if loop and n > 8 else np.zeros(n); w2 = noise(n, 1., 78, (1, 2)) if loop and n > 8 else np.zeros(n)
    for b, k in (('skirtF', 1.), ('skirtB', -.6)): R[:, I(b)] = h @ (roll(up * (11 * k * d + 3.5 * w)) * pitch(up * (-k * (4 + 4 * np.abs(d)) + 3 * w2))).as_matrix() @ np.swapaxes(h, 1, 2) @ R[:, I(b)]
def sink(R, T, p, loop, weight):
    """dead on his back or side: the front rag falls onto the thighs instead of standing in the air"""
    if weight: return
    i = I('skirtB'); e = V(*FIG['ends']['skirtB']) - H('skirtB'); L = np.linalg.norm(e); d = np.einsum('nij,j->ni', R[:, i], e / L); lo = np.clip((.07 - T[:, i, 2]) / L, -1, .9); h = nrm(d * V(1, 1, 0) + 1e-6); t = np.where(d[:, 2:3] < lo[:, None], h * np.sqrt(1 - lo ** 2)[:, None] + Z * lo[:, None], d); x = np.cross(d, t); l = np.linalg.norm(x, axis=1); a = np.arctan2(l, (d * t).sum(1)); R[:, i] = Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * a[:, None]).as_matrix() @ R[:, i]      # the back rag stays above the ground
    i = I('skirtF'); q = Ro.from_matrix(R[:, i]).as_quat(); q *= np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)])[:, None]; R[:, i] = Ro.from_quat(gaussian_filter1d(q, 2., axis=0, mode='nearest')).as_matrix()      # the front rag does not snap round
    if 'sink' not in p: return
    i = I('skirtF'); r = nrm(V(*FIG['ends']['skirtF']) - H('skirtF')); d = np.einsum('nij,j->ni', R[:, i], r); k = (T[:, I('shinL')] + T[:, I('shinR')]) / 2; f = R[:, I('hips')][:, :, 0]; t = nrm(k + f * .04 - T[:, i]); x = np.cross(d, t); l = np.linalg.norm(x, axis=1); a = np.arctan2(l, (d * t).sum(1)) * p['sink']; R[:, i] = Ro.from_rotvec(x / np.maximum(l, 1e-9)[:, None] * a[:, None]).as_matrix() @ R[:, i]
umotion.EXTRA += [shut, hem, sink]
ST = dict(fL=(.22, .34, 0, 16, 0), fR=(-.14, -.38, 0, -28, 0)); LF = dict(fL=(.46, .34, 0, 8, 0), fR=(-.26, -.38, 0, -30, 42)); RF = dict(fL=(-.26, .38, 0, 30, 42), fR=(.46, -.34, 0, -8, 0)); SQ = dict(fL=(.12, .40, 0, 18, 0), fR=(.08, -.40, 0, -18, 0))
RB, LB = ((.30, -.74, .60), (.92, .38, .0)), ((.30, .74, .60), (.92, -.38, .0))      # blades raised beside him, broad side to the sky
# at rest: rocks on his feet, both blades up in front of the shoulders
n1 = dict(hip=(.0, .02, -.03), hy=5, hp=2, hr=2, cy=8, cp=0, cr=3, head=(0, -2, -2), nk=(2, -2, 0), jaw=12, hR=(.36, -.40, -.30), eR=(-.6, -1, -.2), ax=RB, hL=(.34, .38, -.36), eL=(-.6, 1, -.2), sh=LB, **SQ); N1 = B(**n1)
N2 = B(**{**n1, **dict(hip=(.02, -.03, -.05), hy=-5, hr=-2, cy=-8, cr=-3, cp=4, head=(2, 0, 3), nk=(-2, 0, 0), hR=(.32, -.40, -.38), hL=(.40, .38, -.28))}); N3 = B(**{**n1, **dict(hip=(-.02, .0, -.01), hy=0, cy=0, cr=0, hr=0, cp=-6, head=(0, -4, 0))})
# in the fight: low, wide, the cleaver drawn back high, the sickle reaching out for him
w1 = dict(hip=(.03, .0, -.12), hy=-12, hp=6, cy=-22, cp=6, cr=2, head=(0, 0, -4), nk=(-10, 2, 0), jaw=22, hR=(.12, -.44, -.04), eR=(-.5, -1, -.4), ax=((.05, -.62, .78), (.95, .25, .1)), hL=(.62, .30, -.14), eL=(-.4, 1, -.3), sh=((.52, .60, .60), (.8, -.6, .0)), **ST); W1 = B(**w1)
W2 = B(**{**w1, **dict(hip=(.05, .03, -.17), cy=-10, cp=12, head=(-4, 2, 6), jaw=28, hR=(.26, -.48, -.16), hL=(.54, .34, -.12))}); W3 = B(**{**w1, **dict(hip=(.0, -.03, -.08), cy=-30, cp=-2, head=(6, -4, -8), jaw=16)})
def rage(p0, n, seed, s=1.):
    """the breath of a bull heaves back and arms, the weight swings from side to side, the head snaps round, the fists clench and shake the blades"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 41 + i, f); K = lambda a, i, e=15: ticks(n, a * s, seed * 23 + i, e); u = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(u * max(1, round(n / 26))); m = max(1, round(n / 52)); w = np.sin(u * m + seed); wl = np.sin(u * m + seed - .5); p = hold(p0, n)
    p = shift(p, hip=col(L(.014, 1), .045 * s * w, -.022 * s * np.abs(w) + .016 * b), hR=col(L(.03, 4) + .02 * b, L(.02, 5), .022 * b + L(.02, 6) - .03 * s * wl), hL=col(L(.03, 7) + .02 * b, L(.02, 8), .022 * b + L(.02, 9) + .03 * s * wl), mis=col(5 * b + 3, 0, 0))
    p = turn(p, hipR=roll(-3 * s * w) * yaw(L(3, 11)), body=roll(-5 * s * wl) * yaw(L(4, 12) + 4 * s * wl) * pitch(-4 * b), head=yaw(K(13, 15)) * pitch(L(3, 16) + 2.5 * b) * roll(K(7, 17, 21) + 4 * s * wl))
    for a, i in (('ax', 20), ('sh', 24)): p[a] = (Ro.from_rotvec(np.radians(col(L(6, i), L(8, i + 1) + 4 * b, L(6, i + 2)))) * Ro.from_quat(p[a])).as_quat()
    return p
@clip('idle', True)
def _(): return rage(N1(), 105, 1), {}
@clip('idle2', True)
def _():   # strikes the blades together in front of his face, twice, and roars over them
    n = 121; a = N2(); o = P(**{**n1, **SQ, **dict(hip=(.0, 0, -.05), hy=0, hr=0, cy=0, cr=0, cp=-4, jaw=14, hR=(.40, -.40, -.10), ax=((.35, -.45, .82), (.3, .9, .3)), hL=(.40, .40, -.10), sh=((.35, .45, .82), (.3, -.9, .3)))}); x = P(**{**n1, **SQ, **dict(hip=(.03, 0, -.09), hy=0, hr=0, cy=0, cr=0, cp=6, jaw=20, hR=(.52, -.06, -.10), ax=((.35, .45, .82), (.3, .9, -.3)), hL=(.52, .06, -.10), sh=((.35, -.45, .82), (.3, -.9, -.3)))}); y = P(**{**n1, **SQ, **dict(hip=(-.03, 0, .04), hy=0, hr=0, cy=0, cr=0, cp=-22, head=(0, -16, 0), nk=(0, -16, 0), jaw=32, hR=(.22, -.58, -.10), hL=(.22, .58, -.10))})
    q = rage(a, n, 2, .9); p = seq(n, (0, a), (12, a), (20, o), (24, x), (32, o), (36, x), (40, x), (52, y), (76, y), (96, a), (n - 1, a), lead=.4); k = bump(n, 12, 20, 80, 98); p = blend(q, p, k); s = bump(n, 48, 54, 70, 80) * np.sin(np.arange(n) * 1.5); return thud(turn(p, head=roll(5 * s) * yaw(3 * s), body=roll(1.5 * s)), 36, .02), {}
@clip('idle3', True)
def _():   # leans on his fists like an ape, sniffs left and right, shakes the mane
    n = 131; a = N3(); g = P(**{**n1, **SQ, **dict(hip=(-.02, 0, -.16), hy=0, hr=0, hp=10, cy=0, cr=0, cp=14, head=(0, -4, 0), nk=(0, 4, 0), jaw=4, hR=(.42, -.24, -.86), eR=(-.7, -1, 0), ax=((.62, -.74, .22), (.7, .6, -.1)), hL=(.42, .24, -.86), eL=(-.7, 1, 0), sh=((.62, .74, .22), (.7, -.6, -.1)))})
    k = bump(n, 10, 26, 96, 114); p = blend(rage(a, n, 3, .9), rage(g, n, 3, .55), k); y = curve(n, (0, 0), (28, 0), (36, 30), (50, 34), (60, -30), (74, -32), (82, 0), (n - 1, 0)); s = bump(n, 82, 86, 94, 100) * np.sin(np.arange(n) * 1.7); return turn(shift(p, mis=col(10 * np.abs(s), 0, 0)), body=yaw(.25 * y) * roll(2 * s), head=yaw(.8 * y + 6 * s) * roll(12 * s)), {}
@clip('ready', True)
def _(): return rage(W1(), 79, 4), {}
@clip('ready2', True)
def _():   # stamps from foot to foot, the blades circle, he can hardly hold himself back
    n = 73; u = np.arange(n) / (n - 1) * 2 * np.pi * 2; p = rage(W2(), n, 5, .5); a = np.sin(u); p = shift(p, hip=col(.02 * np.cos(2 * u), .07 * a, .03 * np.abs(np.cos(u))), hR=col(.10 * np.cos(u), 0, .10 * np.sin(u)), hL=col(-.10 * np.cos(u), 0, -.10 * np.sin(u)))
    for s, g in (('fL', np.maximum(0, -a)), ('fR', np.maximum(0, a))): f = p[s].copy(); f[:, 2] += .10 * g ** 2; f[:, 4] += 14 * g; p[s] = f
    return turn(p, hipR=roll(-5 * a), body=roll(-8 * a) * yaw(6 * np.cos(u)), head=roll(8 * a)), {}
@clip('ready3', True)
def _():   # throws both arms wide and screams at them
    n = 97; k = bump(n, 12, 22, 58, 76); b = P(**{**w1, **dict(hip=(.05, 0, -.10), hy=-4, cy=-4, cp=-20, head=(0, -4, 0), nk=(0, -10, 0), jaw=32, hR=(.20, -.66, .04), eR=(-.5, -.8, -.6), ax=((.30, -.60, .74), (.9, .3, -.1)), hL=(.24, .66, .04), eL=(-.5, .8, -.6), sh=((.30, .60, .74), (.9, -.3, -.1)))}); p = blend(rage(W3(), n, 6, .8), rage(b, n, 6, .4), k); s = k * np.sin(np.arange(n) * 1.45); return turn(p, body=roll(1.6 * s), head=roll(5 * s) * yaw(4 * s)), {}
# ------------------------------------------------ going: heavy, rolling from side to side, the long arms swing along
def tread(p, u, a, sw, up, tw, rl, arm):
    q = np.cos(u - a); p = turn(shift(p, hip=col(.014 * np.cos(2 * u), sw * q, up * np.cos(2 * u + 1.)), hR=col(-.20 * arm * np.cos(u), 0, .06 * arm * np.cos(u + .6)), hL=col(.20 * arm * np.cos(u - .1), 0, -.06 * arm * np.cos(u + .6))), hipR=yaw(-tw * np.cos(u)) * roll(-.5 * rl * q), body=yaw(1.1 * tw * np.cos(u - .3)) * roll(-rl * np.cos(u - a - .4)) * pitch(3.5 * np.cos(2 * u + .7)), head=yaw(-.8 * tw * np.cos(u - .5)) * roll(1.1 * rl * np.cos(u - a - 1.)) * pitch(4 * np.cos(2 * u + 1.8)))
    p['ax'] = (pitch(-10 * arm * np.cos(u - .5)) * Ro.from_quat(p['ax'])).as_quat(); p['sh'] = (pitch(10 * arm * np.cos(u - .5)) * Ro.from_quat(p['sh'])).as_quat(); return p
@clip('walk', True)
def _(): p, v, u = go(N3(hip=(.05, 0, -.05), hp=6, cp=6, head=(0, -2, 0), nk=(0, 2, 0), jaw=14, hR=(.32, -.40, -.32), hL=(.32, .40, -.32)), 32, 1.4, .62, .12, .04, .28, (8, -8), strike=-8, off=38); return tread(p, u, 2 * np.pi * .31, .055, .022, 9, 8, 1), dict(speed=v)
@clip('walk2', True)
def _(): p, v, u = go(W1(hip=(.06, 0, -.10), hy=-4, cy=-12, cp=10, jaw=24), 28, 1.45, .62, .11, .05, .29, (10, -12), strike=-6, off=36); return tread(p, u, 2 * np.pi * .31, .045, .02, 8, 7, .5), dict(speed=v)
r0 = dict(hip=(.10, 0, -.05), hp=10, cp=5, head=(0, 0, 0), nk=(0, 6, 0), jaw=26, hR=(.22, -.50, -.14), eR=(-.7, -1, -.1), ax=((.20, -.70, .68), (.9, .4, .1)), hL=(.22, .50, -.14), eL=(-.7, 1, -.1), sh=((.20, .70, .68), (.9, -.4, .1))); RUN = B(**r0)
@clip('run', True)
def _(): p, v, u = go(RUN(), 19, 4.7, .34, .24, .08, .20, (5, -5), strike=-6, off=56); return tread(p, u, 2 * np.pi * .17, .035, .06, 15, 8, 1.5), dict(speed=v)
@clip('run2', True)
def _():   # on all fours: the fists pound the ground, first the right, then the left, the legs push after
    n = 20; p, v, u = go(RUN(hip=(.06, 0, -.10), hp=22, cp=26, head=(0, 2, 0), nk=(0, 12, 0), jaw=28), n, 4.7, .34, .22, .04, .19, (4, -4), ph=(0, .32), strike=-6, off=56); c = lambda a: np.cos(u - a); s = lambda a: np.sin(u - a)
    hR = np.stack([.30 + .42 * c(4.3), -.22 - .06 * s(4.3), -.72 + .22 * np.maximum(0, -s(4.3)) - .06 * np.maximum(0, s(4.3))], 1); hL = np.stack([.30 + .42 * c(3.4), .22 + .06 * s(3.4), -.72 + .22 * np.maximum(0, -s(3.4)) - .06 * np.maximum(0, s(3.4))], 1); p['hR'] = hR; p['hL'] = hL
    q = hold(P(**{**r0, 'ax': ((.55, -.80, .22), (.75, .55, -.1)), 'sh': ((.55, .80, .22), (.75, -.55, -.1))}), n); p['ax'], p['sh'] = q['ax'], q['sh']
    return turn(shift(p, hip=col(.03 * c(1.), 0, .06 * c(1.9))), hipR=pitch(9 * c(.9)), body=pitch(-10 * c(1.5)) * yaw(5 * c(3.9)) * roll(4 * c(3.9)), head=pitch(8 * c(2.)) * roll(-3 * c(3.9))), dict(speed=v)
# ------------------------------------------------ blows: the whole trunk throws the arm, one blade opens, the other follows
up_ = dict(hip=(-.08, -.03, .02), hy=-34, hp=-4, cy=-62, cp=-18, cr=10, head=(-2, 0, -6), nk=(-28, -6, 0), jaw=16, hR=(-.18, -.42, .46), eR=(-.4, -1, -.1), ax=((-.55, -.30, .78), (.55, .15, .82)), hL=(.62, .22, -.20), eL=(-.3, 1, -.4), sh=((.62, .40, .66), (.6, -.75, -.1)), fL=(.30, .34, .10, 14, 14), fR=(-.24, -.38, 0, -46, 0))
dn_ = dict(hip=(.22, .04, -.22), hy=24, hp=16, cy=42, cp=32, cr=-8, head=(0, 4, 4), nk=(16, 14, 0), jaw=30, hR=(.56, .14, -.56), eR=(-.4, -1, .1), ax=((.80, .22, -.55), (-.5, .1, -.85)), hL=(-.20, .46, -.20), eL=(-.8, .7, -.2), sh=((-.30, .62, .72), (.85, .3, .1)), **{**LF, 'fL': (.52, .34, 0, 8, 0)})
@clip('attack')
def _():   # cleaver from above, with the whole weight behind it
    n = 42; s = W1(); m = P(**{**up_, **LF, **dict(hip=(.12, 0, -.02), hy=2, cy=-10, cp=-6, cr=6, nk=(-4, -2, 0), jaw=32, hR=(.18, -.30, .54), eR=(-.1, -1, .1), ax=((.10, -.10, .98), (.98, 0, -.1)), hL=(.36, .44, -.24))}); h = P(**{**dn_, **dict(hip=(.20, .02, -.14), cy=24, cp=22, hR=(.66, .0, -.18), ax=((.92, .06, .30), (.3, 0, -.95)))})
    p = seq(n, (0, s), (8, P(**up_)), (11, P(**up_)), (14, m), (16, h), (19, P(**dn_)), (23, P(**dn_)), (n - 1, s), lead=.8); return thud(step(step(p, 'L', 9, 14, .06), 'L', 29, 38, .06), 17, .022, .03), dict(hit=16 / (n - 1))
@clip('attack2')
def _():   # the sickle hooks round from the left, flat, and rips back
    n = 42; s = W1(); w = P(hip=(-.04, .05, -.08), hy=30, hp=4, cy=58, cp=4, cr=-10, head=(6, 2, 6), nk=(30, 2, 0), jaw=16, hR=(.44, -.10, -.36), eR=(-.4, -1, -.1), ax=((.60, -.45, .66), (.7, .6, -.1)), hL=(-.14, .72, -.02), eL=(-.5, .6, -.6), sh=((-.45, .85, .28), (.85, .5, 0)), fL=(-.12, .40, 0, 44, 0), fR=(.30, -.36, .08, -10, 12)); h = P(hip=(.18, .0, -.16), hy=-6, hp=10, cy=-6, cp=18, cr=4, head=(0, 4, -2), nk=(-2, 8, 0), jaw=32, hR=(.10, -.50, -.30), eR=(-.7, -.9, 0), ax=RB, hL=(.74, .20, -.20), eL=(-.1, 1, -.3), sh=((.86, .42, .24), (.42, -.90, 0)), **RF); f = P(hip=(.20, -.04, -.18), hy=-28, hp=12, cy=-54, cp=22, cr=10, head=(-4, 4, -6), nk=(-24, 8, 0), jaw=28, hR=(-.24, -.50, -.10), eR=(-.7, -.8, -.2), ax=((-.25, -.66, .70), (.85, -.3, .1)), hL=(.50, -.36, -.26), eL=(.1, 1, -.2), sh=((.28, -.88, .30), (-.88, -.35, 0)), **RF)
    p = seq(n, (0, s), (8, w), (11, w), (16, h), (19, f), (23, f), (n - 1, s), lead=.8); return step(step(step(p, 'R', 10, 15, .06), 'R', 26, 34, .08), 'L', 32, 39, .06), dict(hit=16 / (n - 1))
bo = dict(hip=(-.06, 0, .06), hy=0, hp=-8, cy=0, cp=-30, head=(0, -4, 0), nk=(0, -16, 0), jaw=32, hR=(-.02, -.28, .60), eR=(-.1, -1, .1), ax=((-.60, -.25, .75), (.7, .1, .7)), hL=(-.02, .28, .60), eL=(-.1, 1, .1), sh=((-.60, .25, .75), (.7, -.1, .7)), **SQ)
bd = dict(hip=(.16, 0, -.30), hy=0, hp=22, cy=0, cp=44, head=(0, 10, 0), nk=(0, 24, 0), jaw=30, hR=(.52, -.14, -.62), eR=(-.4, -1, .1), ax=((.84, -.10, -.50), (-.5, 0, -.86)), hL=(.52, .14, -.62), eL=(-.4, 1, .1), sh=((.84, .10, -.50), (-.5, 0, -.86)), fL=(.26, .42, 0, 16, 0), fR=(.20, -.42, 0, -16, 0))
@clip('attack3')
def _():   # both blades high over the mane, then down together
    n = 48; s = W1(); h = P(**{**bd, **dict(hip=(.14, 0, -.16), hp=10, cp=20, nk=(0, 10, 0), hR=(.70, -.18, -.12), ax=((.90, -.06, .40), (.4, 0, -.9)), hL=(.70, .18, -.12), sh=((.90, .06, .40), (.4, 0, -.9)))})
    p = seq(n, (0, s), (10, P(**bo)), (15, P(**bo)), (19, h), (21, P(**bd)), (28, P(**bd)), (n - 1, s), lead=.6); return thud(step(step(step(p, 'R', 4, 10, .06), 'L', 14, 19, .05), 'R', 34, 43, .06), 21, .035, .03), dict(hit=20 / (n - 1))
@clip('attack4')
def _():   # leaps with his whole mass and lands on them, both blades first
    n = 56; s = W1(); c = P(**{**w1, **ST, **dict(hip=(-.06, 0, -.28), hy=0, hp=18, cy=0, cp=26, head=(0, -4, 0), nk=(0, 8, 0), jaw=10, hR=(-.10, -.46, -.62), eR=(-.9, -.8, 0), ax=((-.2, -.8, .5), (.9, -.2, -.1)), hL=(-.10, .46, -.62), eL=(-.9, .8, 0), sh=((-.2, .8, .5), (.9, .2, -.1)))}); a = P(**{**bo, **dict(hip=(.12, 0, .36), hp=-6, cp=-26, fL=(-.02, .32, .26, 12, 60), fR=(-.10, -.32, .32, -12, 70))}); h = P(**{**bd, **dict(hip=(.22, 0, .18), hp=16, cp=26, nk=(0, 14, 0), hR=(.66, -.20, .10), ax=((.80, -.06, .60), (.6, 0, -.8)), hL=(.66, .20, .10), sh=((.80, .06, .60), (.6, 0, -.8)), fL=(.36, .36, .14, 10, -8), fR=(.30, -.36, .16, -10, -8))}); l = P(**{**bd, **dict(hip=(.24, 0, -.38), fL=(.36, .44, 0, 16, 0), fR=(.30, -.44, 0, -16, 0))})
    p = seq(n, (0, s), (9, c), (13, c), (19, a), (22, a), (25, h), (28, l), (35, l), (n - 1, s), lead=.5); return thud(step(step(p, 'R', 40, 47, .06), 'L', 46, 53, .06), 28, .045, .03), dict(hit=28 / (n - 1), air=1)
@clip('attack5')
def _():   # frenzy: right, left, right without a breath; the last one cuts deepest
    n = 56; s = W1(); lh = lambda **q: P(**mir(**{**up_, **LF, **q})); ld = P(**{**mir(**dn_), **dict(hip=(.16, 0, -.18), hL=(.54, -.10, -.42), fL=(-.10, .38, 0, 24, 20), fR=(.36, -.36, 0, -8, 0))}); lu = P(**{**mir(**up_), **dict(hip=(.08, .02, -.06), cp=-6, fL=(-.16, .38, 0, 30, 10), fR=(.34, -.36, .05, -8, 0))}); ru = P(**{**up_, **dict(hip=(.08, 0, -.04), cp=-12, fL=(.40, .34, .06, 8, 0), fR=(-.10, -.38, 0, -30, 20))}); rd = P(**{**dn_, **dict(hip=(.14, .02, -.14), cp=20, hR=(.58, .10, -.38), fL=(.30, .34, 0, 8, 0), fR=(-.16, -.38, 0, -30, 20))})
    p = seq(n, (0, s), (6, P(**up_)), (11, rd), (14, lu), (19, ld), (23, ru), (25, ru), (30, P(**dn_)), (36, P(**dn_)), (n - 1, s), lead=.5); return thud(step(step(step(p, 'R', 12, 18, .06), 'L', 22, 28, .06), 'R', 42, 50, .06), 30, .03, .03), dict(hit=30 / (n - 1))
@clip('attack6')
def _():   # whirls round himself with both blades out
    n = 52; s = W1(); w = P(**{**w1, **dict(hip=(-.02, -.03, -.18), hy=-34, hp=6, cy=-62, cp=10, cr=6, head=(-10, 2, -6), nk=(-34, 4, 0), jaw=14, hR=(-.24, -.66, -.10), ax=((-.65, -.72, .20), (-.7, .7, 0)), hL=(.44, -.10, -.30), sh=((.55, -.70, .40), (-.7, -.6, 0)))}); o = P(hip=(.04, 0, -.14), hy=0, hp=8, cy=6, cp=12, head=(10, 0, 0), nk=(8, 4, 0), jaw=32, hR=(.30, -.80, -.06), eR=(-.4, -.4, -.8), ax=((.40, -.90, .14), (.9, .4, 0)), hL=(-.10, .80, .02), eL=(-.4, .4, -.8), sh=((-.15, .98, .14), (-.98, -.15, 0)), **SQ)
    p = seq(n, (0, s), (9, w), (12, w), (17, o), (28, o), (34, W2()), (n - 1, s), lead=.5); a = curve(n, (0, 0), (10, -14), (12, -14), (30, 366), (34, 360), (n - 1, 360)); p['spin'] = a; t = bump(n, 13, 16, 27, 31)
    for f_, ph in (('fL', 0), ('fR', np.pi)): f = p[f_].copy(); f[:, 2] += t * .09 * np.maximum(0, np.sin(np.radians(a) * 2 + ph)); f[:, 4] += 24 * t * np.maximum(0, np.sin(np.radians(a) * 2 + ph)); p[f_] = f
    return step(p, 'R', 36, 45, .05), dict(hit=21 / (n - 1))
# ------------------------------------------------ being hit: it only makes him angrier
@clip('hit1')
def _(): return jolt(W1(), 12, (-.05, .01, -.02), -11, -9, 6, -18, f=2.8, z=.30, jaw=10), {}
@clip('hit2')
def _(): return jolt(W1(), 12, (-.02, -.05, -.03), 12, 7, -9, 18, f=2.8, z=.30, jaw=10), {}
@clip('hithard')
def _():   # stumbles back, drops on the left fist, and rips the head up again
    n = 32; F = dict(fL=(.06, .36, 0, 14, 0), fR=(-.42, -.40, 0, -28, 8)); b = P(**{**w1, **F, **dict(hip=(-.20, .02, -.10), hy=10, hp=0, cy=22, cp=-4, cr=-12, head=(24, -8, -16), nk=(20, -4, -8), jaw=30, hR=(.26, -.56, .02), hL=(.40, .40, -.24))}); g = P(**{**w1, **F, **dict(hip=(-.12, .02, -.30), hy=-6, hp=16, cy=-14, cp=28, cr=-6, head=(-4, 14, 6), nk=(-8, 20, 0), jaw=12, hR=(-.04, -.56, -.10), hL=(.44, .26, -.84), sh=((.62, .74, .22), (.7, -.6, -.1)))}); r = P(**{**w1, **F, **dict(hip=(-.04, 0, -.16), cp=-10, head=(0, -10, 4), nk=(-8, -8, 0), jaw=32)})
    p = seq(n, (0, W1()), (5, b), (7, b), (14, g), (17, g), (23, r), (n - 1, W1()), lead=.6); return step(step(p, 'R', 0, 5, .08), 'R', 22, 29, .06), {}
@clip('block1')
def _(): return guard(W1(), P(**{**w1, **dict(hip=(-.04, 0, -.16), hy=-4, cy=-4, cp=12, head=(4, 8, 4), nk=(0, 10, 0), hR=(.52, -.10, .06), eR=(-.3, -1, 0), ax=((.15, .72, .66), (.95, -.1, -.2)), hL=(.52, .10, -.02), eL=(-.3, 1, 0), sh=((.15, -.72, .66), (.95, .1, -.2)))}), 15, 9, -.05, -5, -4), {}      # both blades crossed
@clip('block2')
def _(): return guard(W1(), P(**{**w1, **dict(hip=(-.06, .04, -.18), hy=14, cy=30, cp=10, cr=-10, head=(20, 6, -6), nk=(24, 8, 0), hR=(.48, .02, -.02), eR=(-.2, -1, -.1), ax=((.10, .50, .84), (.9, -.4, 0)), hL=(-.06, .56, -.24))}), 15, 9, -.05, 7, -3), {}      # beats it aside with the cleaver
# ------------------------------------------------ dying
@clip('death', land=30 / FPS)
def _():   # will not fall: props himself on both fists, tries to rise, then the arms give way
    n = 74; a = P(**{**w1, **ST, **dict(hip=(.0, 0, -.30), hy=0, hp=20, cy=0, cp=26, head=(4, 6, -6), nk=(0, 14, 0), jaw=30, hR=(.46, -.26, -.80), eR=(-.6, -1, 0), ax=((.5, -.84, .15), (.8, .5, 0)), hL=(.42, .28, -.80), eL=(-.6, 1, 0), sh=((.5, .84, .15), (.8, -.5, 0)), fL=(-.02, .34, 0, 16, 30), fR=(-.28, -.38, 0, -22, 50))}); r = P(**{**w1, **dict(hip=(.03, .02, -.22), hy=0, hp=16, cy=4, cp=12, head=(-4, -14, 8), nk=(0, -6, 0), jaw=34, hR=(.46, -.28, -.78), eR=(-.6, -1, 0), ax=((.5, -.84, .15), (.8, .5, 0)), hL=(.42, .28, -.84), eL=(-.6, 1, 0), sh=((.5, .84, .15), (.8, -.5, 0)), fL=(-.02, .34, 0, 16, 30), fR=(-.28, -.38, 0, -22, 50))}); f = P(hip=(.24, .02, -.70), hp=66, cp=52, cr=6, head=(26, 44, 20), nk=(12, 48, 8), jaw=18, cf=1, hR=(.44, -.44, .10), eR=(-.3, -1, 0), ax=((.75, -.66, .05), (.6, .7, 0)), hL=(.20, .56, .10), eL=(-.4, 1, 0), sh=((.60, .80, .05), (.8, -.6, 0)), fL=(-.58, .36, .06, 24, 76), fR=(-.66, -.36, .06, -24, 80)); g = settle(f, 'death', .5, 160)
    p = seq(n, (0, W1()), (8, a), (13, a), (20, r), (23, r), (30, {**g, 'hdR': f['hdR']}), (36, g), (n - 1, g), lead=.4); return shift(p, hip=col(0, 0, .03 * bump(n, 30, 32, 32, 37))), {}
@clip('death2', land=25 / FPS)
def _():   # thrown on the great back, rolls half over on the spines, the arms fall wide
    n = 66; a = P(**{**w1, **dict(hip=(-.18, 0, .0), hy=-6, hp=-14, cy=-10, cp=-30, cr=6, head=(-6, -26, 10), nk=(-8, -24, 4), jaw=34, hR=(.20, -.60, .30), eR=(-.2, -1, -.2), ax=((.0, -.60, .80), (.9, 0, .1)), hL=(.46, .52, .26), eL=(-.2, 1, -.4), sh=((.3, .60, .74), (.9, -.3, -.1)), fL=(.24, .34, .14, 14, 0), fR=(-.26, -.40, 0, -26, 20))}); f = P(hip=(-.62, .08, -.66), hy=6, hp=-72, hr=-16, cy=8, cp=-88, cr=-18, head=(20, -66, -26), nk=(10, -78, -22), jaw=28, cf=1, hR=(.10, -.72, -.06), eR=(-.2, -.8, .4), ax=((.3, -.92, .1), (.9, .3, 0)), hL=(.30, .66, -.06), eL=(-.2, 1, .2), sh=((.4, .8, .1), (.8, -.5, 0)), fL=(.06, .44, .08, 44, -20), fR=(.06, -.14, .06, 14, -20)); g = settle(f, 'death2', .5, 160)
    p = seq(n, (0, W1()), (6, a), (10, a), (25, {**g, 'hdR': f['hdR']}), (31, g), (n - 1, g), lead=.3); p = shift(p, hip=col(0, 0, .04 * bump(n, 25, 28, 28, 33))); p['sink'] = ramp(n, 12, 30); return p, {}
@clip('death3', land=29 / FPS)
def _():   # spins round the blow, still strikes once at nothing, drops on his side
    n = 70; a = P(**{**w1, **dict(hip=(.02, .05, -.14), hy=26, hp=6, cy=54, cp=10, cr=-14, head=(46, 0, -18), nk=(46, 6, -10), jaw=34, hR=(.60, .30, -.10), eR=(-.1, -1, -.2), ax=((.45, .85, .25), (-.8, .5, 0)), hL=(-.24, .54, -.30), eL=(-1, .5, 0), sh=((-.5, .75, .4), (.8, .5, 0)), fL=(.24, .34, 0, 34, 0), fR=(-.06, -.38, .04, 8, 46))}); f = P(hip=(.04, .34, -.66), hy=36, hp=12, hr=-72, cy=30, cp=8, cr=-76, head=(50, 0, -84), nk=(40, 4, -80), jaw=22, cf=1, hR=(.62, .06, .10), eR=(-.2, -.4, .9), ax=((.90, .40, 0), (.4, -.9, 0)), hL=(.60, .10, .16), eL=(-.2, .2, -1), sh=((.8, .6, 0), (.6, -.8, 0)), fL=(.50, -.14, .06, 24, 40), fR=(.30, -.34, .12, 10, 50)); g = settle(f, 'death3', .4, 200)
    p = seq(n, (0, W1()), (9, a), (13, a), (29, {**g, 'hdR': f['hdR']}), (35, g), (n - 1, g), lead=.5); p['sink'] = ramp(n, 14, 33); return p, {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # drums with both fists on the ground, then throws the arms up and howls
    n = 121; r = N1(); d0 = P(**{**n1, **SQ, **dict(hip=(.0, 0, -.18), hy=0, hr=0, hp=10, cy=0, cr=0, cp=20, head=(0, 0, 0), nk=(0, 10, 0), jaw=24, hR=(.48, -.24, -.70), ax=((.60, -.70, .38), (.75, .6, 0)), hL=(.48, .24, -.70), sh=((.60, .70, .38), (.75, -.6, 0)))}); u = P(**{**n1, **SQ, **dict(hip=(-.02, 0, .06), hy=0, hr=0, hp=-6, cy=0, cr=0, cp=-32, head=(0, -28, 0), nk=(0, -28, 0), jaw=34, hR=(.12, -.56, .56), eR=(-.2, -1, -.1), ax=((.10, -.45, .88), (.98, .1, 0)), hL=(.12, .56, .56), eL=(-.2, 1, -.1), sh=((.10, .45, .88), (.98, -.1, 0)))})
    p = seq(n, (0, r), (4, r), (12, d0), (42, d0), (52, u), (96, u), (112, r), (n - 1, r), lead=.5); t = np.arange(n); k = bump(n, 10, 14, 38, 43); q = np.sin((t - 12) * 2 * np.pi / 10); a, b = k * np.maximum(0, q), k * np.maximum(0, -q); p = shift(p, hR=col(-.10 * a, 0, .34 * a), hL=col(-.10 * b, 0, .34 * b)); j = bump(n, 54, 58, 86, 94); s = j * np.sin(t * 1.35); return turn(shift(p, hip=col(0, 0, .02 * j * np.sin(t * .55))), body=roll(7 * (a - b) + 1.6 * s) * pitch(-5 * (a + b)), head=roll(4 * s) * yaw(9 * j * np.sin(t * .16)) * pitch(5 * (a + b))), {}
@clip('victory2', True)
def _():   # beats the flat of both blades on his chest and laughs
    n = 101; g = N3(hip=(-.02, 0, -.02), cp=-12, head=(0, -10, 0), nk=(0, -10, 0), jaw=26, hR=(.40, -.24, -.30), ax=((.30, -.40, .86), (.9, .3, -.1)), hL=(.40, .24, -.30), sh=((.30, .40, .86), (.9, -.3, -.1))); t = np.arange(n); u = t * 2 * np.pi / (n - 1); p = rage(g, n, 8, .7); a = np.maximum(0, np.sin(u * 5)) ** 1.5; b = np.maximum(0, -np.sin(u * 5)) ** 1.5; l = np.sin(u * 12) * (.5 + .5 * np.sin(u))
    p = shift(p, hR=col(-.10 * a + .14 * b, .10 * a - .10 * b, .06 * a), hL=col(-.10 * b + .14 * a, -.10 * b + .10 * a, .06 * b), hip=col(-.02 * (a + b), 0, .010 * l), mis=col(6 * l, 0, 0)); return turn(p, body=yaw(7 * (a - b)) * pitch(2.5 * l), head=pitch(3 * l) * roll(7 * np.sin(u * 2))), {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 101; k = bump(n, 26, 36, 70, 84); p = rage(N3(hip=(-.04, 0, .02), hp=-4, cp=-24, head=(0, -22, 0), nk=(0, -20, 0), jaw=16, hR=(.16, -.34, -.70), ax=((.65, -.60, .30), (.7, .6, -.3)), hL=(.16, .34, -.70), sh=((.65, .60, .30), (.7, -.6, -.3))), n, 41, .45); return turn(shift(p, hip=col(-.06 * k, 0, -.05 * k), hL=col(.16 * k, .06 * k, .34 * k), mis=col(12 * k, 0, 0)), body=pitch(-4 * k)), {}
@clip('panic', True)
def _():
    m = 17; q, v, u = go(RUN(hp=12, cp=8, hip=(.12, 0, -.05), head=(0, -4, 0), jaw=34, hR=(.24, -.50, -.10), hL=(.24, .50, -.10)), m, 5.4, .32, .28, .10, .20, (6, -6), strike=-6, off=58); q = tread(q, u, 2 * np.pi * .16, .04, .06, 17, 9, 1.7); n = 4 * (m - 1) + 1; p = {a: np.concatenate([x[:-1]] * 4 + [x[:1]]) for a, x in q.items()}; k = bump(n, 14, 20, 38, 46); return turn(p, body=yaw(-20 * k), head=yaw(-42 * k)), dict(speed=v)
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.02, 0, -.30), hp=18, cp=26, head=(0, 22, 0), nk=(0, 26, 0), jaw=6, hR=(.52, -.24, -.80), eR=(-.5, -1, 0), ax=((.60, -.74, .28), (.75, .6, 0)), hL=(.50, .10, .02), eL=(-.2, 1, .1), sh=((.10, -.66, .74), (.95, .1, -.1)), fL=(.30, .40, 0, 16, 0), fR=(-.30, -.42, 0, -28, 16)), n); return turn(shift(p, hip=col(t(.007, 1), t(.007, 2), t(.004, 3)), mis=col(np.abs(t(8, 6)), 0, 0)), body=pitch(t(1.6, 7)), head=roll(t(4, 8))), {}
LO = P(hip=(0, 0, .0), cp=-6, hR=(.14, -.74, .02), eR=(-.5, -1, -.2), ax=((.4, -.7, .5), (.9, .3, 0)), hL=(.18, .74, .06), eL=(-.5, 1, -.2), sh=((.4, .7, .5), (.9, -.3, 0)), jaw=30, fL=(.14, .34, .26, 10, 30), fR=(-.12, -.36, .28, -18, 32))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
