"""All movements of Selka, the hovering mourner of the Nightsworn.  FIG=selka python selka.py [name ...] -> out/selka.json + .bin
She has no steps. She hangs in the air like something under water: the trunk leans and the robe, train and veil come after it, the heavy bell pulls her arm down and swings on when she stops. She is slow, until she screams.
P(...) takes hands and directions in world directions (she looks along +X): bell = where the mouth of the bell hangs to, palm / fing = palm and fingers of the bone claw. The legs do not exist: thighs, shins and skirts are the robe (cloth())."""
import sys
import umotion, clips
from base import *
def P(bell=(0, 0, -1), be=(1, 0, 0), palm=(.28, -.90, .30), fing=(.02, .40, .91), **k):
    c = -k.get('cy', 0) if not k.get('cf') else 0; r = Ro.from_euler('Z', c, degrees=True); w = lambda v: tuple(r.apply(V(*v)))
    for a in ('hR', 'hL', 'eL', 'eR'):
        if a in k: k[a] = w(k[a])
    if not k.get('cf'): k['eL'] = w((-.12, .38, -1)) if k['hL'][2] > -.45 else k['eL']      # her sleeve hangs from the elbow: the elbow stays low, the forearm stands up
    o = lambda d, e: (lambda d, e: (d, nrm(e - d * (e @ d))))(nrm(V(*d)), V(*e)); d, e = o(bell, be); k['ax'] = (w(d), w(e)); f, m = o(fing, palm); k['sh'] = (w(m), w(f)); return pose(**k)
B = lambda **d: (lambda **q: P(**{**d, **q}))
HEM = np.array([[.36, 0, .05], [-.60, 0, .08], [-.45, .35, .06], [-.45, -.35, .06], [0, .52, .05], [0, -.52, .05]])
def cloth_(R, T, p, loop, weight):
    """robe, train and veil hang from her and come after her like cloth in water. A dead one lies in it"""
    n = len(R); h = I('hips'); dead = weight == 0; v = float(p.get('v', 0)); q = Ro.from_matrix(R[:, h]); yw = np.unwrap(np.arctan2(R[:, h, 1, 0], R[:, h, 0, 0])); y0 = Ro.from_rotvec(yw[:, None] * Z)
    def der(x, k):
        if n < 6: return x * 0
        y = np.concatenate([x[:-1], x[:-1], x]) if loop else np.concatenate([np.repeat(x[:1], 8, 0), x, np.repeat(x[-1:], 8, 0)])
        for _ in range(k): y = np.gradient(y, axis=0) * FPS
        return y[n - 1:2 * n - 1] if loop else y[8:-8]
    u = np.arange(n) / max(n - 1, 1) * 2 * np.pi; k_ = max(1, round(n / 60)); sp = lambda x, f, z=.32: spring(x, f, z, loop) if n > 4 else x
    vel = y0.inv().apply(der(T[:, h], 1)) + V(v, 0, 0); twist = np.degrees(der(yw[:, None], 1)[:, 0]) if n > 5 else np.zeros(n)
    if dead: th = np.zeros(n); ph = th.copy(); tw = th.copy(); base = q
    else:
        tilt = Ro.from_rotvec((y0.inv() * q).as_rotvec() * .30); base = y0 * tilt; th = np.clip(sp(9. * np.tanh(vel[:, 0] / 2.2) * 1.5, .9), -14, 20); ph = np.clip(sp(-9. * np.tanh(vel[:, 1] / 1.6), .9), -13, 13); tw = np.clip(sp(-.16 * twist, 1.1), -28, 28)      # behind her when she glides, turning after her
    fl = 1.5 * (0 if dead else 1); splay = 0 if dead else 1.6 * np.tanh(np.abs(vel[:, 2]) * 2)
    for s, d in (('L', 1), ('R', -1)):
        r = (base * yaw(tw) * pitch(th + fl * np.sin(k_ * u + d * 1.1)) * roll(ph + d * splay + fl * .7 * np.sin(k_ * u + 1 + d))).as_matrix()
        for a, b in (('thigh', 'hips'), ('shin', 'thigh'), ('foot', 'shin'), ('toes', 'foot')): a_ = I(a + s); b_ = I(b + s) if b != 'hips' else h; T[:, a_] = T[:, b_] + np.einsum('nij,j->ni', R[:, b_], HEAD[a_] - HEAD[b_]); R[:, a_] = r
    for b, w in (('skirtF', .9), ('skirtB', 1.25)): R[:, I(b)] = (base * yaw(tw * w) * pitch(th * w + 1.2 * fl * np.sin(k_ * u - .7)) * roll(ph * w)).as_matrix(); T[:, I(b)] = T[:, h] + np.einsum('nij,j->ni', R[:, h], H(b) - H('hips'))
    c = Ro.from_matrix(R[:, I('chest')]); cy_ = np.unwrap(np.arctan2(R[:, I('chest'), 1, 0], R[:, I('chest'), 0, 0])); y1 = Ro.from_rotvec(cy_[:, None] * Z); a = I('chest'); vb = y1.inv().apply(der(T[:, a], 1)) + V(v, 0, 0); tb = np.degrees(der(cy_[:, None], 1)[:, 0]) if n > 5 else np.zeros(n)
    if dead:      # the veil: it falls to the floor beside or over her
        up = R[:, a, 0, 2] * 0 + R[:, a, 2, 0]; A1 = c; B1 = c; over = ease(np.clip((-up - .2) / .6, 0, 1)); B1 = c * pitch(-22 * over) if n > 2 else c
        A1 = c * pitch(-6 * over) if n > 2 else c
    else:
        A_ = np.clip(sp(16 * np.tanh(vb[:, 0] / 2.6), 1.1, .3), -5, 24); B_ = np.clip(sp(30 * np.tanh(vb[:, 0] / 2.8), .8, .28), -8, 42); S_ = np.clip(sp(-12 * np.tanh(vb[:, 1] / 1.6) - .05 * tb, .9, .3), -16, 16); lean = Ro.from_rotvec((y1.inv() * c).as_rotvec() * .35); up_ = np.clip(sp(-10 * np.tanh(vb[:, 2] / .8), 1., .3), -10, 10); wv = lambda k: np.sin(k_ * u - k)
        A1 = y1 * lean * yaw(np.clip(sp(-.08 * tb, 1.), -14, 14)) * pitch(A_ + .3 * up_ + .8 * wv(1)) * roll(.6 * S_); B1 = y1 * Ro.from_rotvec((y1.inv() * c).as_rotvec() * .15) * yaw(np.clip(sp(-.12 * tb, .8), -22, 22)) * pitch(np.maximum(B_ + up_ + 2.2 * wv(1.9), -6)) * roll(S_ + 1.5 * wv(1.2))
    R[:, I('capeA')] = A1.as_matrix(); T[:, I('capeA')] = T[:, a] + np.einsum('nij,j->ni', R[:, a], H('capeA') - H('chest')); R[:, I('capeB')] = B1.as_matrix(); T[:, I('capeB')] = T[:, I('capeA')] + np.einsum('nij,j->ni', R[:, I('capeA')], H('capeB') - H('capeA'))
    for s, d in (('L', 1), ('R', -1)):      # the wide sleeves hang from the elbows and swing
        e = I('fore' + s); a_ = I('sleeve' + s); T[:, a_] = T[:, e]; ve = y1.inv().apply(der(T[:, e], 1)) + V(v, 0, 0); lo_ = Ro.from_matrix(R[:, I('arm' + s)])
        if dead:      # they hang as long as the arm is up and spread on the floor beside her when it comes down
            z_ = T[:, e, 2]; c_ = np.clip((z_ - .05) / .74, 0, 1) if not p.get('under') else np.ones(n); o_ = T[:, e] - T[:, I('chest')]; o_[:, 2] = 0; o_ += y1.apply(V(-.10, .25 * d, 0)); o_ /= np.linalg.norm(o_, axis=1, keepdims=True); s_ = np.sqrt(1 - c_ ** 2); g = o_ * s_[:, None] - Z * c_[:, None]; ax_ = np.cross(np.tile(-Z, (n, 1)), o_); R[:, a_] = (Ro.from_rotvec(ax_ * np.arccos(c_)[:, None]) * y1).as_matrix(); continue
        a1 = np.clip(sp(20 * np.tanh(ve[:, 0] / 2.4), 1.3, .28), -18, 30); a2 = np.clip(sp(-18 * np.tanh(ve[:, 1] / 2.), 1.3, .28), -18, 18); R[:, a_] = (y1 * yaw(np.clip(sp(-.08 * tb, 1.2), -16, 16)) * pitch(a1 + 1.5 * np.sin(k_ * u - d)) * roll(a2 + 1.2 * np.sin(k_ * u + d))).as_matrix()
    if not dead and 'sink' not in p and n > 6:      # the hem never cuts the floor: she rises out of its way
        from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
        z = np.min([np.einsum('nij,j->ni', R[:, I('thigh' + s)], x - H('thigh' + s))[:, 2] + T[:, I('thigh' + s), 2] for s in 'LR' for x in HEM], 0); z = np.minimum(z, np.einsum('nij,j->ni', R[:, I('capeB')], V(-.5, 0, .10) - H('capeB'))[:, 2] + T[:, I('capeB'), 2]); m = 'wrap' if loop else 'nearest'; up = gf(mf(np.maximum(.025 - z, 0), 9, mode=m), 3, mode=m)
        if loop: up[-1] = up[0]
        T[:, :, 2] += up[:, None]; LIFT[0] = up.max()
LIFT = [0]
umotion.EXTRA.append(cloth_); clips.ground = lambda name, R, T, loop: (print(f'{name:9s} raised by {LIFT[0]:.2f}'), T)[1]
RL = dict(palm=(.28, -.90, .30), fing=(.02, .40, .91))
N1 = B(hip=(0, .0, .06), hr=1.5, cy=2, cp=-1, cr=-1.5, head=(2, -5, 4), nk=(1, 0, 1), jaw=8, hR=(.12, -.27, -.64), eR=(-.9, -1, -.1), hL=(.14, .27, -.10), eL=(-.5, .9, -1), **RL)
N2 = lambda **q: N1(**{**dict(hr=-1.5, cy=-3, cr=2, head=(-5, -3, -7), nk=(-3, 0, -2), hL=(.18, .24, -.04)), **q})
G1 = B(hip=(.02, 0, .08), hy=-6, hp=6, cy=-12, cp=13, cr=1, head=(2, 2, 5), nk=(-5, 9, 1), jaw=16, hR=(.10, -.32, -.56), eR=(-1, -.9, 0), bell=(-.28, -.10, -1), hL=(.40, .16, -.02), eL=(-.4, 1, -.7), palm=(.85, -.30, -.30), fing=(.35, .10, .92))
G2 = lambda **q: G1(**{**dict(hip=(.04, .0, .05), cp=19, cy=-4, head=(-2, 0, -8), hR=(.22, -.30, -.52), bell=(.05, -.1, -1), hL=(.36, .26, -.14), palm=(.7, -.5, -.5)), **q})
def drift(p0, n, seed, s=1.):
    """hangs in the air: rises and sinks, the trunk follows late, the head lolls, the finger bones feel their way, the bell swings on"""
    L = lambda a, i, f=(1, 2): noise(n, a * s, seed * 31 + i, f); K = lambda a, i, e=30: ticks(n, a * s, seed * 17 + i, e, 5); u = np.arange(n) / (n - 1) * 2 * np.pi; k = max(1, round(n / 70)); b = np.sin(k * u); b2 = np.sin(k * u - 1.); p = hold(p0, n)
    p = shift(p, hip=col(L(.030, 1), L(.040, 2), .030 * s * (1 + b)), hR=col(L(.012, 3), L(.010, 4), -.012 * b2), hL=col(L(.025, 5), L(.02, 6), .02 * b2 + L(.015, 7)), mis=col(3 + 3 * b2 + np.abs(L(3, 8)), 0, 0))
    return turn(p, hipR=roll(L(2, 9)) * pitch(L(1.5, 10)), body=yaw(L(3, 11)) * pitch(L(1.5, 12) - 1.8 * b2) * roll(L(2, 13)), head=yaw(L(5, 14)) * pitch(L(3, 15) - 2 * b2) * roll(K(5, 16) + L(3, 17)), ax=pitch(L(5, 18) + 4 * b2) * roll(L(5, 19)), sh=pitch(L(9, 20, (2, 3))) * roll(L(10, 21, (1, 2, 3))))
@clip('idle', True)
def _(): return drift(N1(), 141, 1), {}
@clip('idle2', True)
def _():   # hums her song: sways, the claw conducts it
    n = 151; u = np.arange(n) / (n - 1) * 2 * np.pi; s = np.sin(2 * u); k = ramp(n, 8, 34) * (1 - ramp(n, 118, 144)); p = blend(drift(N2(), n, 2, .7), hold(N2(head=(0, -16, 0), nk=(0, -10, 0), jaw=20, hL=(.30, .20, .10), palm=(.6, -.6, -.5), fing=(.5, .3, .8)), n), .8 * k); return turn(shift(p, hip=col(0, .05 * k * s, .02 * k * np.cos(4 * u)), hL=col(.05 * k * np.cos(2 * u), .12 * k * s, .08 * k * np.sin(4 * u)), mis=col(5 * k * np.sin(4 * u), 0, 0)), body=roll(-5 * k * s) * yaw(5 * k * s), head=roll(-9 * k * np.sin(2 * u - .5)), ax=roll(8 * k * np.sin(2 * u - .9)), sh=roll(16 * k * np.sin(2 * u - .5))), {}
@clip('idle3', True)
def _():   # lifts the bell before her face and lets it toll once, listens
    n = 151; r = N1(); a = N1(hip=(-.02, .0, .10), cy=8, cp=-3, head=(-10, 12, 8), nk=(-3, 7, 3), hR=(.40, -.04, -.12), eR=(-.4, -1, -.4), hL=(.30, .20, -.14), palm=(.2, -.9, .2), fing=(.5, .1, .8)); l = N1(hip=(-.03, 0, .12), cy=10, cp=-8, head=(26, -8, -14), nk=(14, -6, -5), jaw=20, hR=(.38, -.06, -.16), eR=(-.4, -1, -.4), hL=(.12, .34, .02), palm=(.4, -.4, .7), fing=(-.1, .5, .8))
    p = seq(n, (0, r), (12, r), (42, a), (58, a), (76, l), (108, l), (134, r), (150, r), lead=1.5); d = drift(r, n, 3, .8); t = np.arange(n); sw = 24 * np.exp(-np.maximum(0, t - 58) / 22.) * np.sin(np.maximum(0, t - 58) * .42) * (t > 58) * (1 - ramp(n, 118, 134)); return turn(shift(p, hip=d['hip'] - r['hip']), ax=pitch(sw)), {}
@clip('ready', True)
def _(): return drift(G1(), 101, 4), {}
@clip('ready2', True)
def _(): return drift(G2(), 111, 5, 1.2), {}
def glide(p0, n, v, seed, s=1.): p = drift(p0, n, seed, s); p['v'] = v; return p, dict(speed=v)
@clip('walk', True)
def _(): return glide(N1(hip=(.05, 0, .10), hp=7, cp=12, head=(0, -2, 3), nk=(0, 6, 0), hR=(.0, -.29, -.62), bell=(-.30, -.04, -1), hL=(.26, .24, -.10), palm=(.6, -.6, -.1), fing=(.2, .3, .9)), 91, 1.4, 6)
@clip('walk2', True)
def _(): return glide(G1(hip=(.05, 0, .08), hp=9, cp=16), 81, 1.4, 7)
RN = B(hip=(.14, 0, .12), hp=16, cy=-3, cp=30, head=(0, 4, 0), nk=(0, 18, 0), jaw=18, hR=(-.22, -.30, -.52), eR=(-1, -.7, .3), bell=(-.75, -.12, -.75), hL=(.44, .14, .0), eL=(-.3, 1, -.6), palm=(.6, -.3, -.7), fing=(.85, .05, .45))
@clip('run', True)
def _(): return glide(RN(), 61, 4.5, 8, .9)
@clip('run2', True)
def _(): return glide(RN(hL=(-.18, .36, -.44), eL=(-1, .7, 0), palm=(-.2, -.9, 0), fing=(-.75, .2, -.5), cp=34, jaw=26), 67, 4.5, 9, .9)
# ------------------------------------------------ blows: she never touches anyone, the sound does it
def strike(n, *kv, hit, swing=0., at=None, lead=1.6):
    p = seq(n, *kv, lead=lead); t = np.arange(n); a = hit if at is None else at; r = np.exp(-np.maximum(0, t - a) / 7.) * np.sin(np.maximum(0, t - a) * .8) * (t > a) * (1 - ramp(n, n - 9, n - 2)); return turn(shift(p, hip=col(-.04 * r, 0, .02 * r)), ax=pitch(-swing * r), head=pitch(3 * r))
OPEN = dict(palm=(.95, -.1, -.1), fing=(.1, .1, .98))
@clip('attack')
def _():   # heaves the bell from behind and lets it toll forward
    n = 46; s = G1(); w = P(hip=(-.12, -.02, .10), hy=-22, hp=0, cy=-46, cp=4, cr=6, head=(0, 4, 6), nk=(-22, 4, 0), jaw=10, hR=(-.42, -.30, -.40), eR=(-1, -.6, .5), bell=(-.80, -.20, -.55), hL=(.44, .10, .04), eL=(-.4, 1, -.6), **OPEN); m = P(hip=(.10, .0, .05), hy=0, hp=10, cy=2, cp=20, head=(0, 6, 0), nk=(0, 13, 0), jaw=24, hR=(.24, -.18, -.50), eR=(-.7, -1, -.2), bell=(.35, .0, -.94), hL=(.20, .32, -.14), eL=(-.7, 1, -.3), **RL); e = P(hip=(.20, .02, .12), hy=12, hp=8, cy=24, cp=8, cr=-4, head=(2, -6, 0), nk=(10, 0, 0), jaw=34, hR=(.56, -.02, .10), eR=(-.2, -1, -.5), bell=(.92, .10, .35), hL=(-.04, .42, -.10), eL=(-1, 1, 0), palm=(.2, -.5, .8), fing=(-.4, .7, .5))
    return strike(n, (0, s), (9, w), (12, w), (15, m), (18, e), (23, e), (n - 1, s), hit=17, swing=26), dict(hit=17 / (n - 1), release=17 / (n - 1))
@clip('attack2')
def _():   # backhand: the bell flies across from left to right
    n = 46; s = G2(); w = P(hip=(-.06, .05, .10), hy=18, hp=4, cy=46, cp=10, cr=-7, head=(-4, 4, -6), nk=(20, 6, 0), jaw=12, hR=(.26, .24, -.26), eR=(-.1, -1, .2), bell=(-.10, .85, -.50), hL=(-.10, .40, -.20), eL=(-1, .8, 0), **RL); m = P(hip=(.10, .0, .06), hy=0, hp=8, cy=0, cp=14, head=(0, 5, 0), nk=(0, 10, 0), jaw=26, hR=(.56, -.04, -.14), eR=(-.2, -1, 0), bell=(.95, .1, -.30), hL=(.12, .38, .02), eL=(-.7, 1, -.2), **RL); e = P(hip=(.08, -.05, .10), hy=-20, hp=4, cy=-38, cp=6, cr=7, head=(-2, 0, 4), nk=(-18, 2, 0), jaw=30, hR=(.22, -.52, .02), eR=(-.4, -.8, -.3), bell=(.25, -.95, .15), hL=(.34, .22, .02), eL=(-.4, 1, -.6), **OPEN)
    return strike(n, (0, s), (9, w), (12, w), (16, m), (20, e), (25, e), (n - 1, s), hit=16, swing=20, at=21), dict(hit=16 / (n - 1), release=16 / (n - 1))
@clip('attack3')
def _():   # the claw: gathers at the breast, shoots out, the fingers spread
    n = 43; s = G1(); w = P(hip=(-.10, .03, .08), hy=10, hp=2, cy=30, cp=8, cr=-4, head=(2, 6, -6), nk=(14, 6, 0), jaw=8, hR=(.10, -.32, -.54), eR=(-1, -.9, 0), bell=(.1, -.2, -1), hL=(.06, .06, -.10), eL=(-.8, 1, .1), palm=(-.4, -.6, .6), fing=(.5, -.5, .6)); e = P(hip=(.20, -.02, .08), hy=-14, hp=12, cy=-34, cp=20, cr=4, head=(0, 2, 4), nk=(-15, 10, 0), jaw=34, hR=(-.24, -.36, -.46), eR=(-1, -.7, .3), bell=(-.60, -.25, -.75), hL=(.62, -.02, .10), eL=(-.1, 1, -.5), palm=(.9, 0, -.45), fing=(.62, .05, .78))
    return strike(n, (0, s), (8, w), (11, w), (15, e), (23, e), (n - 1, s), hit=15, swing=14), dict(hit=15 / (n - 1), release=15 / (n - 1), left=1)
@clip('attack4')
def _():   # raises the bell over the crown and lets it fall: one deep toll
    n = 50; s = G1(); w = P(hip=(-.08, 0, .24), hy=-10, hp=-4, cy=-16, cp=-14, cr=4, head=(0, -12, 0), nk=(-6, -10, 0), jaw=14, hR=(.08, -.14, .52), eR=(-.1, -1, -.2), bell=(-.62, -.10, .30), hL=(.30, .30, -.02), eL=(-.5, 1, -.5), **OPEN); m = P(hip=(.10, 0, .12), hy=0, hp=8, cy=0, cp=14, head=(0, 6, 0), nk=(0, 12, 0), jaw=28, hR=(.52, -.08, .16), eR=(-.2, -1, -.2), bell=(.80, .0, .55), hL=(.10, .36, -.10), eL=(-.7, 1, -.3), **RL); e = P(hip=(.18, 0, .0), hy=6, hp=14, cy=8, cp=36, head=(0, 12, 0), nk=(4, 26, 0), jaw=36, hR=(.42, -.06, -.40), eR=(-.5, -1, .1), bell=(.45, .05, -.90), hL=(-.12, .40, -.20), eL=(-1, .8, .1), **RL)
    p = strike(n, (0, s), (11, w), (15, w), (18, m), (21, e), (27, e), (n - 1, s), hit=21, swing=22); p['sink'] = 1; return shift(p, hip=col(0, 0, .03 * bump(n, 17, 21, 27, 34))), dict(hit=21 / (n - 1), release=21 / (n - 1))
@clip('attack5')
def _():   # a short shriek straight into the face of the enemy
    n = 44; s = G2(); w = P(hip=(-.14, 0, .12), hp=-4, cp=-10, head=(0, 14, 0), nk=(0, 4, 0), jaw=2, hR=(.12, -.24, -.50), eR=(-.9, -1, 0), bell=(.1, .1, -1), hL=(.16, .16, -.20), eL=(-.6, 1, -.2), palm=(-.6, -.6, .3), fing=(.3, -.3, .9)); e = P(hip=(.22, 0, .06), hp=14, cp=30, head=(0, -6, 0), nk=(0, 14, 0), jaw=40, hR=(-.10, -.48, -.40), eR=(-.8, -.9, .2), bell=(-.40, -.50, -.75), hL=(-.08, .52, -.10), eL=(-.8, 1, -.1), palm=(.6, -.3, .6), fing=(-.2, .9, .3))
    p = strike(n, (0, s), (9, w), (13, w), (17, e), (26, e), (n - 1, s), hit=17, swing=10); t = np.arange(n); k = bump(n, 16, 18, 25, 29); return turn(p, head=yaw(3 * k * np.sin(t * 2.3)) * roll(4 * k * np.sin(t * 2.9))), dict(hit=17 / (n - 1), release=17 / (n - 1))
# ------------------------------------------------ spells
@clip('cast')
def _():   # Q, the lament: curls up around her breath, then throws the head back and screams with her whole body
    n = 66; H_ = 22; s = G1(); w = P(hip=(-.06, 0, .0), hp=14, cp=40, head=(0, 34, 0), nk=(0, 34, 0), jaw=0, hR=(.26, -.10, -.42), eR=(-.6, -1, .1), bell=(.1, .1, -1), hL=(.24, .06, -.20), eL=(-.5, 1, .1), palm=(-.7, -.5, .2), fing=(.2, -.5, .8)); e = P(hip=(.04, 0, .26), hp=-8, cp=-24, head=(0, -34, 0), nk=(0, -28, 0), jaw=40, hR=(-.06, -.60, -.06), eR=(-.4, -.8, -.6), bell=(-.20, -.65, -.72), hL=(-.02, .60, .12), eL=(-.4, .9, -.6), palm=(.5, .1, .8), fing=(-.2, .85, .5)); f = {**e, 'chR': E(0, -17, 0)}
    p = strike(n, (0, s), (11, w), (17, w), (H_ + 1, e), (44, e), (50, f), (n - 1, s), hit=H_, swing=16, at=H_ + 2); t = np.arange(n); k = bump(n, H_ - 1, H_ + 2, 44, 52); p = turn(shift(p, hip=col(0, .008 * k * np.sin(t * 2.6), .02 * k * np.sin(t * .5))), body=roll(1.6 * k * np.sin(t * 2.2)) * pitch(1.2 * k * np.sin(t * 2.9)), head=yaw(4 * k * np.sin(t * 2.4)) * roll(3 * k * np.sin(t * 1.9)), sh=roll(8 * k * np.sin(t * 1.7))); return p, dict(hit=H_ / (n - 1), release=H_ / (n - 1))
@clip('castw')
def _():   # W, grave mist: bows low, the bell sways like a censer, the claw draws the mist up out of the ground
    n = 62; H_ = 20; s = G1(); w = P(hip=(.02, .02, .02), hy=8, hp=18, cy=18, cp=48, cr=-4, head=(0, 22, -4), nk=(10, 34, 0), jaw=8, hR=(.14, -.34, -.46), eR=(-.9, -1, .1), bell=(-.4, -.3, -.9), hL=(.30, .14, -.58), eL=(-.6, 1, .1), palm=(.2, -.2, -.95), fing=(.85, .1, -.5)); e = P(hip=(.08, -.02, .14), hy=-10, hp=2, cy=-20, cp=2, cr=4, head=(0, -6, 5), nk=(-10, -2, 0), jaw=26, hR=(.22, -.42, -.42), eR=(-.8, -1, 0), bell=(.55, -.2, -.8), hL=(.46, .16, .28), eL=(-.2, 1, -.5), palm=(-.1, -.1, .95), fing=(.95, .1, .15))
    p = strike(n, (0, s), (10, w), (14, w), (H_ + 2, e), (40, e), (n - 1, s), hit=H_, swing=0); t = np.arange(n); k = bump(n, 14, 20, 40, 52); p['sink'] = 1; return turn(shift(p, hip=col(0, .05 * k * np.sin(t * .28), .05), hL=col(0, .05 * k * np.sin(t * .3), .04 * k * np.sin(t * .22))), ax=pitch(26 * k * np.sin((t - H_) * .36)) * roll(10 * k * np.sin(t * .36))), dict(hit=H_ / (n - 1), release=H_ / (n - 1))
@clip('ult')
def _():   # R, the call of the crypt: rises, holds the bell high, three tolls, the claw calls them in
    n = 112; H_ = 28; s = G1(); w = P(hip=(-.04, 0, .06), hy=-8, hp=8, cy=-20, cp=22, head=(0, 16, 0), nk=(-8, 18, 0), jaw=2, hR=(.06, -.30, -.52), eR=(-1, -.9, .1), bell=(-.4, -.1, -.9), hL=(.24, .10, -.26), eL=(-.6, 1, 0), palm=(-.3, -.8, .2), fing=(.4, -.3, .8)); U = B(hip=(.0, 0, .42), hy=-4, hp=-4, cy=-10, cp=-12, cr=4, head=(0, -4, 0), nk=(-4, -6, 0), jaw=36, hR=(.16, -.22, .52), eR=(-.1, -1, -.3), bell=(.30, .0, -.95), hL=(.60, .10, .02), eL=(-.2, 1, -.6), palm=(.0, -.1, .98), fing=(.98, .05, .10)); u = U(); g = U(hip=(-.05, 0, .40), cp=-4, cy=4, head=(0, 6, 0), nk=(2, 2, 0), hL=(.26, .10, -.10), eL=(-.6, 1, -.2), palm=(-.5, -.2, .8), fing=(.3, .0, .95), jaw=26)
    p = strike(n, (0, s), (12, w), (17, w), (H_, u), (38, u), (48, g), (54, U(cy=-14)), (62, u), (72, g), (78, U(cy=-14)), (86, u), (92, g), (n - 1, s), hit=H_, swing=0, lead=1.2); t = np.arange(n); k = bump(n, H_ - 6, H_, 84, 96); toll = 36 * np.sin((t - H_) * 2 * np.pi / 24.) * k; return turn(p, ax=pitch(-toll), head=roll(-4 * k * np.sin((t - H_) * 2 * np.pi / 24.)), body=pitch(2.5 * k * np.sin((t - H_) * 2 * np.pi / 24. + .6))), dict(hit=H_ / (n - 1), release=H_ / (n - 1))
# ------------------------------------------------ being hit
@clip('hit1')
def _(): return jolt(G1(), 15, (-.07, .01, .02), -10, -9, 4, -14, f=2.0, jaw=14), {}
@clip('hit2')
def _(): return jolt(G1(), 15, (-.03, -.06, .02), 11, 6, -8, 16, f=2.0, jaw=14), {}
@clip('hithard')
def _(): n = 32; b = G1(hip=(-.34, 0, .16), hy=-14, hp=-8, cy=-24, cp=-20, cr=8, head=(-12, -26, 16), nk=(-16, -20, 6), jaw=36, hR=(.22, -.44, -.30), bell=(.6, -.3, -.7), hL=(.42, .34, .16), palm=(.3, -.3, .9), fing=(.6, .5, .6)); return seq(n, (0, G1()), (6, b), (11, b), (22, G1(hip=(-.10, 0, .06), cp=22, head=(4, 14, -4))), (n - 1, G1()), lead=1.), {}
@clip('block1')
def _(): return guard(G1(), P(hip=(-.10, 0, .10), hy=8, cy=22, cp=6, head=(-6, 10, -8), nk=(6, 8, 0), jaw=4, hR=(.36, .06, -.12), eR=(-.3, -1, -.2), bell=(.2, .3, -.93), hL=(.24, .10, .16), eL=(-.3, 1, -.3), palm=(.9, .2, .1), fing=(-.1, -.4, .9)), 16, 10, -.06, -4, -5), {}      # the bell before the breast like a shield
@clip('block2')
def _(): return guard(G1(), P(hip=(-.08, .05, .08), hy=-14, cy=-30, cp=10, cr=6, head=(4, 6, 10), nk=(-12, 8, 0), jaw=6, hR=(-.10, -.36, -.48), eR=(-1, -.8, .2), bell=(-.4, -.2, -.9), hL=(.44, .04, .22), eL=(-.1, 1, -.3), palm=(.9, .1, -.3), fing=(.2, -.5, .84)), 16, 10, -.06, 5, -3), {}
# ------------------------------------------------ the end
@clip('death', land=36 / FPS)
def _():   # one last scream, then whatever carried her lets go: she tips back into her own robe
    n = 74; a = P(hip=(-.06, 0, .26), hp=-10, cp=-26, head=(0, -36, 6), nk=(0, -28, 0), jaw=40, hR=(.10, -.50, -.20), eR=(-.5, -1, -.4), bell=(.2, -.5, -.8), hL=(.14, .46, .40), eL=(-.3, 1, -.4), palm=(.3, -.4, .8), fing=(.0, .3, .95)); m = P(hip=(-.14, .02, -.18), hy=4, hp=-34, cy=8, cp=-40, cr=3, head=(6, -30, 10), nk=(6, -34, 4), jaw=32, hR=(.34, -.40, -.06), eR=(-.4, -1, -.3), bell=(.5, -.5, -.6), hL=(.46, .30, .30), eL=(-.2, 1, -.4), palm=(-.2, -.2, .9), fing=(.8, .3, .5)); e = pose(hip=(-.16, .03, -1.14), hy=8, hp=-84, cy=12, cp=-90, cr=4, head=(24, -84, 22), nk=(18, -88, 10), jaw=30, cf=1, hR=(-.22, -.57, -.10), eR=(0, -1, .2), ax=((.3, -.95, .0), (0, 0, 1)), hL=(.12, .50, .28), eL=(.2, .9, .2), sh=((.1, .1, 1), (-.6, .8, .1)))
    p = seq(n, (0, G1()), (8, a), (16, a), (25, m), (36, e), (n - 1, e), lead=1.); return shift(p, hip=col(0, 0, .05 * bump(n, 36, 40, 40, 46)), hL=col(0, 0, 0)), {}
@clip('death2', land=44 / FPS)
def _():   # the grave takes her back: pulled down through the floor to the shoulders, claw and bell stay lying at the rim
    n = 84; t = np.arange(n); a = P(hip=(0, 0, .02), hp=4, cp=14, head=(0, 24, 8), nk=(0, 20, 0), jaw=14, hR=(.12, -.36, -.40), eR=(-1, -.9, 0), bell=(.0, -.2, -1), hL=(.36, .24, -.06), eL=(-.5, 1, -.3), palm=(.4, -.2, -.9), fing=(.8, .2, .3)); b = P(hip=(.0, 0, -.70), hp=-4, cp=-12, head=(-10, -30, 8), nk=(-4, -22, 0), jaw=40, hR=(.40, -.42, .26), eR=(-.2, -1, 0), bell=(.7, -.4, -.5), hL=(.36, .30, .50), eL=(.0, 1, -.2), palm=(.6, -.3, -.5), fing=(.4, .1, .9)); c_ = P(hip=(.05, 0, -1.55), hp=0, cp=8, cr=-10, head=(-20, 8, 22), nk=(-8, 10, 10), jaw=26, hR=(.50, -.42, -.10), eR=(-.2, -1, .4), bell=(.9, -.4, -.03), hL=(.50, .26, -.06), eL=(-.3, 1, .4), palm=(.2, .0, -.95), fing=(.95, .1, .15))
    p = seq(n, (0, G1()), (8, a), (13, a), (28, b), (33, b), (46, c_), (n - 1, c_), lead=1.); p['under'] = 1; k = bump(n, 10, 14, 30, 46); return turn(shift(p, hip=col(.02 * k * np.sin(t * 1.1), .02 * k * np.sin(t * .9), .05 * bump(n, 15, 19, 19, 24))), body=roll(5 * k * np.sin(t * .8)), head=yaw(10 * k * np.sin(t * .7))), {}
@clip('death3', land=33 / FPS)
def _():   # breaks forward over the bell, the veil comes down over all of her
    n = 72; a = P(hip=(.02, 0, .10), hy=-6, hp=16, cy=-8, cp=40, head=(0, 20, 10), nk=(0, 32, 4), jaw=30, hR=(.24, -.24, -.50), eR=(-.8, -1, 0), bell=(.1, 0, -1), hL=(.20, .10, -.24), eL=(-.5, 1, .1), palm=(-.7, -.5, .1), fing=(.1, -.6, .7)); e = pose(hip=(.10, .0, -1.16), hy=-10, hp=80, cy=-14, cp=86, cr=-5, head=(-34, 70, -26), nk=(-24, 80, -12), jaw=22, cf=1, hR=(-.06, -.44, .33), eR=(0, -1, .2), ax=((.75, -.65, 0), (0, 0, 1)), hL=(-.10, .30, .46), eL=(0, 1, .3), sh=((0, 0, -1), (.95, .3, 0)))
    return shift(seq(n, (0, G1()), (9, a), (17, a), (33, e), (n - 1, e), lead=1.), hip=col(0, 0, .05 * bump(n, 33, 37, 37, 43))), {}
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # tolls the bell over the dead
    n = 121; r = N1(); u_ = N1(hip=(0, 0, .30), hp=-3, cy=-6, cp=-12, head=(0, -22, 0), nk=(0, -16, 0), jaw=34, hR=(.18, -.22, .46), eR=(-.1, -1, -.3), bell=(.15, 0, -1), hL=(.02, .52, .10), eL=(-.4, 1, -.5), palm=(.3, .0, .9), fing=(-.1, .85, .45)); p = seq(n, (0, r), (8, r), (28, u_), (92, u_), (112, r), (120, r), lead=1.4); t = np.arange(n); k = bump(n, 24, 32, 88, 104); return turn(shift(p, hip=col(0, 0, .03 * k * np.sin(t * .2))), ax=pitch(34 * k * np.sin((t - 28) * 2 * np.pi / 22.)), body=pitch(-2 * k * np.sin((t - 30) * 2 * np.pi / 22.)), head=roll(5 * k * np.sin(t * .15))), {}
@clip('victory2', True)
def _():   # turns slowly in the air like a figure on a music box, arms open
    n = 151; w = ramp(n, 8, 30) * (1 - ramp(n, 120, 144)); a = N1(hip=(0, 0, .22), cp=-10, cr=8, head=(16, -16, 14), nk=(8, -12, 6), jaw=22, hR=(.10, -.52, -.26), eR=(-.5, -1, -.2), bell=(.0, -.55, -.80), hL=(.10, .54, .16), eL=(-.4, 1, -.4), palm=(.2, -.2, .9), fing=(.1, .9, .4)); p = blend(drift(N1(), n, 11, .7), hold(a, n), w); p['spin'] = 360 * ease(np.clip((np.arange(n) - 10) / 126., 0, 1)); return p, {}
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): n = 111; return drift(N1(hip=(-.05, 0, .10), cp=-14, head=(0, -26, 6), nk=(0, -20, 0), jaw=26, hL=(.32, .24, .14), palm=(.8, -.2, .3), fing=(.0, .2, .98), hR=(.10, -.32, -.60)), n, 12, .8), {}
@clip('panic', True)
def _(): n = 61; p, e = glide(RN(cp=38, hip=(.18, 0, .14), jaw=36, hR=(-.10, -.44, -.46), hL=(.34, .34, .12), palm=(.4, -.2, .8), fing=(.7, .4, .6)), n, 5.4, 13, 1.); t = np.arange(n); k = bump(n, 12, 22, 40, 52); return turn(p, body=yaw(20 * k), head=yaw(52 * k)), e
@clip('brace', True)
def _(): n = 61; t = lambda x, i: tremble(n, x, i); p = hold(P(hip=(-.04, 0, -.42), hp=16, cp=44, head=(0, 40, 0), nk=(0, 42, 0), jaw=4, hR=(.36, .02, -.16), eR=(-.4, -1, .1), bell=(.3, .2, -.9), hL=(.30, .0, .14), eL=(-.2, 1, .1), palm=(-.7, -.3, -.5), fing=(-.4, -.6, .6)), n); p['sink'] = 1; return turn(shift(p, hip=col(t(.006, 1), t(.006, 2), t(.004, 3))), body=pitch(t(1.2, 7)), head=roll(t(2, 8))), {}      # sinks into her robe and folds herself over the bell
LO = P(hip=(0, 0, .02), cp=-8, head=(0, -20, 0), jaw=34, hR=(.10, -.46, .06), eR=(-.5, -1, -.2), bell=(.3, -.8, .3), hL=(.12, .46, .16), eL=(-.5, 1, -.2), palm=(.3, -.2, .9), fing=(.1, .8, .5))
@clip('swept', True)
def _(): return loose(LO, 61, 2), {}
@clip('swept2', True)
def _(): return loose(LO, 71, 6), {}
if __name__ == '__main__': write(sys.argv[1:])
