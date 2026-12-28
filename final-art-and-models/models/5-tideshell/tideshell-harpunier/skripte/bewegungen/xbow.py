"""All movements of the crossbowman.  python xbow.py [name ...] -> out/xbow.json + .bin
One shot takes 1.70 s: shot at 0.45 s, then stirrup to the ground, foot in, string up, a bolt from the quiver, ready again."""
from xmotion import *
o1 = lambda y, x=0, z=0: yaw(np.array([y + 0.])) * pitch(np.array([x + 0.])) * roll(np.array([z + 0.]))
def st(low=.0, lean=3, cy=-40, hy=-30, head=(-4, 3, 0), roll_=0, L=(.24, .17, 6), R_=(-.24, -.19, -42), hip=(0, 0), lift=0):
    """stance. cy, hy: chest and pelvis turned (minus = to the right), L, R_: foot x, y, turn"""
    p = stance(low=low - .20, feet=(L, R_)); p = dict(p); p['hip'] = p['hip'] + V(hip[0], hip[1], 0); p['hipR'] = o1(hy, lean * .3); p['spR'] = o1((cy + hy) / 2, lean * .7, roll_ * .5); p['chR'] = o1(cy, lean, roll_); p['hdR'] = o1(*head); return p
AIM = st(low=.11, lean=5, cy=-58, hy=-42, head=(-3, 5, 13), L=(.33, .17, 4), R_=(-.33, -.20, -48), hip=(.03, 0)); LOW = st(low=.07, lean=5, cy=-46, hy=-26, head=(-2, 4, 2), L=(.29, .17, 6), R_=(-.29, -.20, -44)); E1 = st(low=.0, lean=1, cy=-16, hy=-10, head=(2, 4, 0), L=(.08, .17, 12), R_=(-.12, -.18, -28)); E2 = st(low=.01, lean=0, cy=-6, hy=-12, head=(8, 2, -4), L=(.14, .18, 18), R_=(-.08, -.16, -22)); E3 = st(low=.0, lean=5, cy=-20, hy=-8, head=(-8, 22, 4), L=(.05, .19, 14), R_=(-.06, -.18, -24))
SHOT = W('butt', (.045, .115, .035), 0, 1, 4, 0, eR=(-.55, -1, -.10)); REST_ = W('butt', (-.06, .13, -.17), 10, 16, 8, .3, eR=(-.6, -1, -.45)); CARRY = W('grip', (.27, .10, -.36), 58, 8, 10, .8, eR=(-1, -.8, -.3)); PORT = W('grip', (.27, .12, -.34), 58, -38, 0, .9, eR=(-.8, -1, -.5)); SHLD = W('grip', (.25, -.03, -.24), 24, -76, 0, .9, eR=(-.6, -.6, -1))
STK = (0, 'stock', .165); NEAR = (0, 'stock', .13); def_ = dict(string=None)
def air(p0, n, seed, br=2, s=1.): return breathe(p0, n, seed, br, s)
def wob(wp, n, a, seed, loop=True): L = lambda k, i: loopnoise(n, a * k, seed * 11 + i) if loop else 0 * np.arange(n); return Ro.from_euler('ZYX', np.stack([L(1., 1), L(.8, 2), L(.9, 3)], 1), degrees=True) * wp[0], wp[1] + np.stack([0 * L(1, 1), L(.0025, 4), L(.003, 5)], 1), wp[2]
@clip('idle', True)
def _(): n = 91; p = air(E1, n, 21, 2, 1.); return p, wob(track(p, (0, CARRY)), n, 1., 1), [NEAR], {}
@clip('idle2', True)
def _():   # crossbow on the shoulder, the free hand on the belt, looks round
    n = 121; p = air(E2, n, 22, 3, 1.); y = curve(n, (0, 0), (18, 0), (30, 34), (54, 36), (70, -20), (92, -22), (108, 0), (120, 0)); p = add(p, head=yaw(y), body=yaw(y * .2)); return p, wob(track(p, (0, SHLD)), n, 1., 2), [(0, 'chest', .16, -.06, -.44)], dict(eL=(-.5, 1, -.1))
@clip('idle3', True)
def _():   # tilts the crossbow before his chest and checks string and bolt with the left hand
    n = 121; p = air(E3, n, 23, 3, .7); k = bump(n, 24, 40, 82, 98); T_ = W('grip', (.33, .20, -.36), 42, 4, -28, .7, eR=(-.8, -1, -.5)); w = track(p, (0, CARRY), (18, CARRY), (36, T_), (86, T_), (104, CARRY), (120, CARRY)); g = .055 + .03 * np.abs(np.sin(np.arange(n) * .35)) * k; return add(p, head=pitch(6 * k)), wob(w, n, .7, 3), [NEAR, (30, 'stock', .17), (44, 'groove', .055), (54, 'groove', .10), (62, 'groove', .05), (76, 'groove', .07), (96, 'stock', .17), (120, 'stock', .17)], {}
@clip('ready', True)
def _(): n = 81; p = air(AIM, n, 31, 2, .55); return p, wob(track(p, (0, SHOT)), n, .7, 4), [STK], {}
@clip('ready2', True)
def _(): n = 91; p = air(LOW, n, 32, 2, 1.); return p, wob(track(p, (0, REST_)), n, 1.2, 5), [STK], {}
@clip('ready3', True)
def _():   # follows a target along the sights: the whole upper body turns with the weapon
    n = 121; p = air(AIM, n, 33, 3, .5); y = curve(n, (0, 0), (22, 12), (44, 14), (70, -13), (90, -14), (110, 0), (120, 0)); p = add(p, body=yaw(y), hipturn=yaw(y * .35), head=yaw(y * .6)); w = wob(track(p, (0, SHOT)), n, .7, 6); return p, (yaw(y) * w[0], w[1], w[2]), [STK], {}
def go(src, n, seed, low, lean, reach, tw, wsp, amp=1., up=1., arm=.6):
    p = gait(src, n, seed, low, lean, reach, (.1, -.1, -.4), (.8, 0, -.5), (.4, 0, -.2), 0, 0, arm, tw, .3, .3, up); v = stride(p); w = track(p, (0, wsp)); a = np.arange(n) / (n - 1) * 2 * np.pi; h = p['hip'][:, 2] - p['hip'][:, 2].mean(); d = spring(-h, 3.2, .4, True); return p, (pitch(d * 90 * amp) * w[0], w[1] + np.stack([0 * d, .006 * np.sin(a), .5 * d], 1), w[2]), v
@clip('walk', True)
def _(): p, w, v = go(WL, 33, 1, .03, 4, 1.0, -12, CARRY); return p, w, [NEAR], dict(speed=v)
@clip('walk2', True)
def _(): p, w, v = go(WL, 35, 2, .06, 6, 1.0, -26, REST_, .6); return p, w, [STK], dict(speed=v)
@clip('run', True)
def _(): p, w, v = go(JG, 28, 3, .03, 6, .60, -10, W('grip', (.37, .06, -.30), 52, -34, 0, .9, eR=(-.8, -1, -.5)), .8, .6); return p, w, [STK], dict(speed=v)
@clip('run2', True)
def _():   # the crossbow in one hand, the other arm works
    T_ = W('grip', (.05, -.13, -.47), -12, 24, 0, .6, eR=(-1, -.8, 0)); p, w, v = go(SP, 26, 4, .03, 4, .62, -4, T_, .9, .5, .6); n = N(p); r = p['hL'] - p['hL'].mean(0); q = body(p); return p, w, [(0, 'chest', .20, .05, -.30)], dict(speed=v, armL=1.)
# ------------------------------------------------ shots
NS, HS = 52, 14
def kick(n, i, a=1.): t = np.maximum(0, np.arange(n) - i); return a * (np.exp(-t / 2.4) * np.cos(t * .55)) * (np.arange(n) >= i) * 1.
def twang(n, i, load): t = np.maximum(0, np.arange(n) - i); s = (np.arange(n) >= i) * (1 + .16 * np.exp(-t / 2.2) * np.cos(t * 2.4)); a, b = load; return s * (1 - ramp(n, a, b))
def recoiled(p, w, i, up=5.): k = kick(N(p), i); p = add(p, hip=np.stack([-.028 * k, 0 * k, -.006 * k], 1), body=pitch(-5 * k) * yaw(-4 * k), head=pitch(1.5 * k)); return p, (pitch(-up * k) * w[0], w[1] + np.stack([-.045 * k, 0 * k, .012 * k], 1), w[2])
@clip('attack', hit=HS / (NS - 1))
def _():   # the full way: stirrup to the ground, foot in, string up to the nut, bolt from the quiver
    n = NS; dn = st(low=.43, lean=72, cy=-26, hy=-20, head=(-8, 30, 0), L=(.33, .10, 2), R_=(-.33, -.20, -48), hip=(.02, .02)); up = st(low=.35, lean=62, cy=-26, hy=-20, head=(-8, 26, 0), L=(.33, .10, 2), R_=(-.33, -.20, -48), hip=(-.05, .0)); bo = st(low=.08, lean=9, cy=-28, hy=-26, head=(-10, 20, 4), L=(.33, .17, 4), R_=(-.33, -.20, -48))
    p = poses(n, (0, AIM), (15, AIM), (23, dn), (26, dn), (32, up), (38, bo), (44, bo), (51, AIM)); f = p['fL'].copy(); f[:, 2] += .10 * bump(n, 16, 20, 21, 24) + .07 * bump(n, 31, 34, 35, 39); p['fL'] = f
    FL_ = W('stirrup', (.40, .02, .03), 0, 74, 0, 0, True, eR=(-.5, -1, .1)); LD = W('grip', (.34, .20, -.34), 28, -14, -10, .4, eR=(-.8, -1, -.5)); w = track(p, (0, SHOT), (16, SHOT), (23, FL_), (32, FL_), (39, LD), (44, LD), (51, SHOT)); p, w = recoiled(p, w, HS)
    return p, w, [STK, (17, 'stock', .165), (24, 'string'), (32, 'string'), (37, 'quiver', .06), (38, 'quiver', .06), (43, 'groove', .035), (45, 'groove', .035), (50, 'stock', .165), (51, 'stock', .165)], dict(string=twang(n, HS, (25, 32)), bolt=[(0, 'groove'), (HS, 'quiver'), (38, 'hand'), (44, 'groove')], hit=HS / (n - 1))
@clip('attack2')
def _():   # stays high: butt against the hip, draws by hand with the whole back
    n = NS; hp_ = st(low=.12, lean=12, cy=-34, hy=-34, head=(-8, 18, 4), L=(.35, .17, 4), R_=(-.35, -.20, -48), hip=(.05, 0)); bk = st(low=.11, lean=-3, cy=-22, hy=-32, head=(-8, 16, 6), L=(.35, .17, 4), R_=(-.35, -.20, -48), hip=(-.05, 0)); p = poses(n, (0, AIM), (15, AIM), (22, hp_), (24, hp_), (31, bk), (38, hp_), (43, hp_), (51, AIM))
    HP = W('butt', (.10, .10, -.50), 12, -12, 0, 0, eR=(-1, -.8, -.2)); w = track(p, (0, SHOT), (16, SHOT), (22, HP), (44, HP), (51, SHOT)); p, w = recoiled(p, w, HS, 7.)
    return p, w, [STK, (16, 'stock', .165), (23, 'string'), (31, 'string'), (36, 'quiver', .06), (37, 'quiver', .06), (43, 'groove', .035), (45, 'groove', .035), (50, 'stock', .165), (51, 'stock', .165)], dict(string=twang(n, HS, (24, 31)), bolt=[(0, 'groove'), (HS, 'quiver'), (37, 'hand'), (44, 'groove')], hit=HS / (n - 1))
@clip('attack3')
def _():   # drops onto the right knee for the shot and loads down there
    n = NS
    def kn(lean, cy, head, x=0.): p = st(low=.0, lean=lean, cy=cy, hy=-24, head=head, L=(.33, .16, 2), R_=(-.33, -.20, -20)); p = dict(p); p['hip'] = V(-.04 + x, -.01, -.44)[None]; p['fR'] = V(-.52, -.20, .16)[None]; p['tR'] = o1(-12, 62); p['kR'] = nrm(V(1, -.25, -.4))[None]; p['kL'] = nrm(V(1, .15, .2))[None]; return p
    a, b, c_ = kn(6, -44, (-3, 5, 13)), kn(76, -12, (-8, 38, 0), .10), kn(12, -26, (-10, 20, 4)); p = poses(n, (0, AIM), (8, a), (16, a), (23, b), (26, b), (32, kn(66, -12, (-8, 34, 0), .07)), (37, c_), (42, c_), (51, AIM)); f = p['fR'].copy(); f[:, 2] += .05 * bump(n, 1, 4, 4, 8) + .05 * bump(n, 43, 47, 47, 51); p['fR'] = f
    FL_ = W('stirrup', (.42, -.13, .03), 6, 54, 0, 0, True, eR=(-.6, -1, .1)); LD = W('grip', (.34, .18, -.36), 26, -8, -8, .4, eR=(-.8, -1, -.5)); w = track(p, (0, SHOT), (16, SHOT), (23, FL_), (32, FL_), (38, LD), (43, LD), (51, SHOT)); p, w = recoiled(p, w, HS, 4.)
    return p, w, [STK, (16, 'stock', .165), (24, 'string'), (32, 'string'), (37, 'quiver', .06), (38, 'quiver', .06), (43, 'groove', .035), (45, 'groove', .035), (50, 'stock', .165), (51, 'stock', .165)], dict(string=twang(n, HS, (25, 32)), bolt=[(0, 'groove'), (HS, 'quiver'), (38, 'hand'), (44, 'groove')], hit=HS / (n - 1))
# ------------------------------------------------ hits
def rec(n, *a): return K.recoil(n, *a)
@clip('hit1')
def _(): n = 12; r = rec(n, 1.35); p = add(hold(AIM, n), hip=np.stack([-.035 * r, .01 * r, -.015 * np.abs(r)], 1), body=pitch(-7 * r) * yaw(-9 * r), head=pitch(6 * r) * yaw(-7 * r)); w = track(p, (0, SHOT)); return p, (pitch(-9 * r) * yaw(-7 * r) * w[0], w[1], w[2]), [STK], {}
@clip('hit2')
def _(): n = 12; r = rec(n, 1.35); p = add(hold(AIM, n), hip=np.stack([-.02 * r, -.02 * r, -.03 * np.abs(r)], 1), body=pitch(8 * r) * yaw(10 * r) * roll(5 * r), head=pitch(7 * r) * roll(6 * r)); w = track(p, (0, SHOT)); return p, (pitch(12 * r) * yaw(9 * r) * w[0], w[1], w[2]), [STK], {}
@clip('hithard')
def _():   # thrown back a step, the weapon is torn off the target
    n = 24; k = bump(n, 0, 4, 9, 21); p = add(hold(AIM, n), hip=np.stack([-.15 * k, 0 * k, -.06 * k], 1), body=pitch(-15 * k) * yaw(-12 * k), head=pitch(12 * bump(n, 2, 6, 10, 18))); f = p['fR'].copy(); f[:, 0] -= .18 * bump(n, 1, 6, 13, 21); f[:, 2] += .07 * bump(n, 1, 3.5, 3.5, 6) + .06 * bump(n, 13, 17, 17, 21); p['fR'] = f; w = track(p, (0, SHOT)); return p, (pitch(-26 * k) * yaw(16 * k) * w[0], w[1] + np.stack([.0 * k, 0 * k, .05 * k], 1), w[2]), [STK], {}
def fend(cy, yw, pt, pos, rl, at_='grip'): 
    n = 14; b = st(low=.14, lean=4, cy=cy, hy=-24, head=(-3, 8, 0), L=(.33, .17, 4), R_=(-.33, -.20, -48), hip=(-.03, 0)); r = rec(n, 1., 3.2); k = ramp(n, 0, 2.5) * (1 - ramp(n, 7, 13)); p = mix(hold(AIM, n), hold(b, n), k); p = add(p, hip=np.stack([-.05 * r, 0 * r, -.03 * np.abs(r)], 1), body=pitch(-5 * r)); Q = W(at_, pos, yw, pt, rl, 0, eR=(-.55, -1, -.1)); a, b_ = track(p, (0, SHOT)), track(p, (0, Q)); R0 = a[0] * Ro.from_rotvec((a[0].inv() * b_[0]).as_rotvec() * k[:, None]); return p, (R0, a[1] * (1 - k)[:, None] + b_[1] * k[:, None] + np.stack([-.07 * r, 0 * r, -.02 * r], 1), a[2]), [STK], {}
@clip('block1')
def _(): return fend(-30, 38, -14, (.07, .10, .08), 4, 'butt')      # throws the stock across, high before the face
@clip('block2')
def _(): return fend(-36, 30, 26, (.07, .08, -.16), 6, 'butt')       # low, pushes the blow aside
# ------------------------------------------------ dying: he loses the crossbow
def drop(p, t0, t1, end, yw, spin=(0, 0, 0), start=SHOT):
    """in the hands until t0, falls, lies flat at end (x, y) with its bow level, direction yw"""
    n = N(p); R, G, e = track(p, (0, start)); G = G.copy(); u = np.clip((np.arange(n) - t0) / (t1 - t0), 0, 1); w = ease(np.clip(u * 1.15, 0, 1)); z1 = .075; g0 = G[int(t0)].copy(); q0 = R[int(t0)]; q1 = Ro.from_euler('ZYX', [yw, 2, 0], degrees=True); f = np.arange(n) >= t0; G[f] = (g0 + (V(*end, z1) - g0) * u[:, None])[f]; G[f, 2] = (g0[2] + (z1 - g0[2]) * u ** 2)[f]; t = np.maximum(0, np.arange(n) - t1); G[:, 2] += .05 * np.abs(np.sin(np.pi * t / 6)) * np.exp(-t / 4) * (t > 0) * (t < 13)
    A = q0 * Ro.from_rotvec((q0.inv() * q1).as_rotvec() * w[:, None]); R = Ro.from_quat(np.where(f[:, None], A.as_quat(), R.as_quat())); return R, G, e, f * 1.
def dying(name, t0, t1, end, yw, land, handL, seed=0):
    fn = FOOT[name][0]
    def g(): p, m = fn(); n = N(p); p = mix(hold(AIM, n), p, ramp(n, 0, 7)); return p, drop(p, t0, t1, end, yw), [STK, (t0 - 3, 'stock', .165), *handL], dict(land=land, loose=t0)
    C[name] = (g, False, {})
dying('death', 9, 19, (.42, -.30), 70, 23 / FPS, [(18, 'chest', .10, .34, -.10), (44, 'chest', .02, .40, -.12)])
dying('death2', 12, 22, (.85, .42), 35, 27 / FPS, [(19, 'chest', .16, .10, -.38), (26, 'chest', .02, .30, .02), (47, 'chest', .0, .30, .02)])
dying('death3', 7, 18, (.55, -.35), -40, 30 / FPS, [(16, 'chest', .15, .28, -.10), (30, 'chest', .02, .36, -.16), (55, 'chest', .0, .36, -.16)])
# ------------------------------------------------ winning
@clip('victory', True)
def _():   # crossbow thrust to the sky three times, left fist with it
    n = 97; u = st(low=.0, lean=-10, cy=-8, hy=-6, head=(0, -16, 0), L=(.10, .19, 12), R_=(-.12, -.19, -26)); d = st(low=.08, lean=8, cy=-22, hy=-10, head=(0, 4, 0), L=(.10, .19, 12), R_=(-.12, -.19, -26)); r = st(low=.02, lean=0, cy=-14, hy=-8, head=(0, 0, 0), L=(.10, .19, 12), R_=(-.12, -.19, -26)); ks = [(0, 'r'), (8, 'd'), (14, 'u'), (22, 'u'), (30, 'd'), (36, 'u'), (44, 'u'), (52, 'd'), (58, 'u'), (76, 'u'), (88, 'r'), (96, 'r')]; q = dict(r=r, d=d, u=u); w = dict(r=PORT, d=W('grip', (.26, -.02, -.22), 26, -72, 0, .3, eR=(-.6, -.8, -1)), u=W('grip', (.14, -.04, .47), 40, -76, 0, .3, eR=(.1, -1, -.1)))
    p = poses(n, *[(t, q[k]) for t, k in ks]); L = dict(r=(.20, .02, -.30), d=(.22, .06, -.02), u=(.12, .14, .46)); b = air(r, n, 9, 4, .8); return add(p, hip=b['hip'] - r['hip']), track(p, *[(t, w[k]) for t, k in ks]), [(t, 'chest', *L[k]) for t, k in ks], dict(eL=(.2, 1, -.4))
@clip('victory2', True)
def _():   # crossbow on the shoulder, waves the others on and laughs
    n = 81; p = air(st(low=.0, lean=-3, cy=4, hy=-6, head=(6, -4, -3), L=(.12, .19, 14), R_=(-.10, -.18, -26)), n, 12, 4, 1.); u = np.arange(n) / (n - 1) * 8 * np.pi; k = bump(n, 6, 16, 62, 74); lf = [(0, 'chest', .16, -.02, -.44), (6, 'chest', .16, -.02, -.44), (16, 'chest', .16, .20, .40)] + [(16 + 6 * i, 'chest', .16 + (.16 if i % 2 else 0), .20, .40 - (.10 if i % 2 else 0)) for i in range(1, 8)] + [(74, 'chest', .16, -.02, -.44), (80, 'chest', .16, -.02, -.44)]
    return add(p, body=pitch(-1.6 * np.sin(u)) * roll(-3 * k), head=pitch(2.5 * np.sin(u) - 5 * k)), wob(track(p, (0, SHLD)), n, 1., 8), lf, dict(eL=(-.2, 1, -.5))
# ------------------------------------------------ the great flood
@clip('awe', True)
def _(): p = FOOT['awe'][0]()[0]; n = N(p); return p, wob(track(p, (0, W('grip', (.12, .0, -.50), 20, 50, 0, .7, eR=(-1, -.8, 0)))), n, 1., 9), [(0, 'chest', .14, .12, -.46)], dict(eL=(-.6, 1, -.2))
@clip('panic', True)
def _(): p, m = FOOT['panic'][0](); n = N(p); u = np.arange(n) / (n - 1) * 6 * np.pi; T_ = W('grip', (.10, -.16, -.40), -14, 8, 0, .8, eR=(-1, -.8, 0)); w = track(p, (0, T_)); return p, (pitch(14 * np.sin(u + 1)) * w[0], w[1] + np.stack([.05 * np.sin(u), 0 * u, .05 * np.sin(u + .6)], 1), w[2]), [(0, 'chest', .2, .1, -.2)], dict(speed=m['speed'], armL=1., stiff=1.)
@clip('brace', True)
def _(): p = FOOT['brace'][0]()[0]; n = N(p); return p, track(p, (0, W('grip', (.30, .10, -.22), 44, -48, 0, .5, eR=(-.6, -1, -.6)))), [(0, 'stock', .20)], {}
for nm in ('swept', 'swept2'):
    def _f(nm=nm): p = FOOT[nm][0]()[0]; n = N(p); w = track(p, (0, W('grip', (.10, -.30, -.10), -30, 10, 0, .8, eR=(-.4, -1, 0)))); return p, (w[0], w[1] + ein(body(p)['C'], p['hR'] - p['hR'].mean(0)) * .7, w[2]), [(0, 'chest', .14, .30, .02)], dict(armL=1., eL=(-.4, .8, -.3), stiff=1.)
    C[nm] = (_f, True, {})
if __name__ == '__main__': write(sys.argv[1:])
