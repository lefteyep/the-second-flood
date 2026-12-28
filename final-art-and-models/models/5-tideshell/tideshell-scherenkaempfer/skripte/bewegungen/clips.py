"""All movements of the Tideshell claw fighter, his own: crouched and wide like a crab, the great claw always in front, its finger opens and snaps.  python clips.py [name ...] -> out/kralle.json + .bin"""
import sys, json, os, numpy as np
from motion import *
UP = V(0, 0, 1)
def loopnoise(n, amp, seed, f=(1, 2, 3)): r = np.random.default_rng(seed); t = np.arange(n) / (n - 1) * 2 * np.pi; return amp * sum(r.normal() * np.sin(k * t + r.uniform(0, 6.28)) / k for k in f)
def one(p, f): return at(p, [f])
def hold(p, n): return at(p, np.zeros(n))
SI, SB, KO, D1, WL, JG, SP = [perf(x) for x in ('Sword_Idle', 'Idle_Shield_Break', 'Hit_Knockback', 'Death01', 'Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop')]
RE = V(-.55, -.85, .10); LE = V(-.6, .75, -.35)
def claw(p, s, h=None, d=None, e=(0, 0, 1), op=None, el=None, w=1.):
    """s: R great claw, L small one. h: wrist from the shoulder, in the chest; d: where the tips point, e: where the movable finger sits, both in the world; op: degrees open (-19 shut)"""
    n = N(p); b = lambda v: np.broadcast_to(np.asarray(v, float), (n, 3)); q = dict(p)
    if h is not None: q['h' + s] = b(h)
    if d is not None: q['w' + s] = p['chR'].inv() * Ro.from_matrix(frame(nrm(b(d)), b(e)))
    if op is not None: o = p['op'].copy(); o[:, 'RL'.index(s)] = op; q['op'] = o
    if el is not None: q['e' + s] = b(nrm(np.asarray(el, float)))
    return mix(p, q, w, ('h' + s, 'w' + s, 'e' + s, 'op')) if np.ndim(w) or w != 1 else q
def op(p, R=None, L=None):
    q = dict(p); o = p['op'].copy()
    if R is not None: o[:, 0] = R
    if L is not None: o[:, 1] = L
    q['op'] = o; return q
FW = ((.10, .40, 34), (-.10, -.40, -40)); FE = ((.05, .32, 26), (-.08, -.32, -32))
GR = dict(h=(.29, -.20, -.30), d=(.93, -.12, .02), e=(.10, -.86, .50), op=12, el=RE); GL = dict(h=(.27, .16, -.36), d=(.86, -.10, -.22), e=(.15, .80, .58), op=6, el=LE)
def st(low=.20, feet=FW, lean=11, tw=0, R=None, L=None, hd=0, hy=0, hip=(0, 0), side=0):
    """wide crouch of the sheet"""
    p = dict(one(SI, 0)); o = lambda y, x, z=0.: yaw(np.array([y + 0.])) * pitch(np.array([x + 0.])) * roll(np.array([z + 0.])); p['hip'] = V(hip[0], hip[1], -low)[None]; p['shL'] = p['shR'] = np.zeros((1, 3)); p['op'] = np.zeros((1, 3))
    p['hipR'] = o(tw * .4, lean * .4, side * .5); p['spR'] = o(tw * .7, lean * .75, side * .8); p['chR'] = o(tw, lean, side); p['hdR'] = o(tw * .25 + hy, lean * .15 + hd, side * .3)
    for s, (x, y, t) in zip('LR', feet): p['f' + s] = V(x, y, H('foot' + s)[2])[None]; p['t' + s] = yaw(np.array([t + 0.])); p['k' + s] = nrm(V(1, np.tan(np.radians(np.clip(t * 1.05, -60, 60))), 0))[None]
    return claw(claw(p, 'R', **{**GR, **(R or {})}), 'L', **{**GL, **(L or {})})
def upright(p, chest=16., head=10., rest=.35):
    """seen from 50 degrees a deep bow shows only hat and back"""
    def cap(v, w, lim): a = np.arccos(np.clip((v * w).sum(1), -1, 1)); L = np.radians(lim); x = np.maximum(a - L, 0); return Ro.from_rotvec(nrm(np.cross(v, w) + 1e-9) * (x * (1 - rest) * x / (x + .08))[:, None])
    p = add(p, body=cap(p['chR'].apply(UP), np.tile(UP, (N(p), 1)), chest)); f = p['hdR'].apply(V(1, 0, 0)); g = nrm(f * [1, 1, 0]); down = f[:, 2:3] < 0; return add(p, head=cap(np.where(down, f, g), g, head))
def breathe(p0, n, seed, br=2, sway=1.):
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, s, f=(1, 2, 3): loopnoise(n, a * sway, s * 13 + seed, f); p = hold(p0, n)
    p = add(p, hip=np.stack([L(.012, 1), L(.026, 2, (1, 2)), -.009 * b - np.abs(L(.008, 3))], 1), hipturn=yaw(L(2., 4)) * roll(L(1.3, 5)), body=pitch(-1.6 * b + L(1.2, 6)) * yaw(L(2.4, 7)), head=yaw(L(5., 8, (1, 2))) * pitch(L(1.8, 9)), hR=np.stack([L(.012, 10), L(.014, 11), .014 * b + L(.012, 12)], 1), hL=np.stack([L(.012, 13), L(.012, 14), .010 * b + L(.012, 15)], 1))
    q = dict(p); q['wR'] = p['wR'] * pitch(L(3., 16)) * yaw(L(3., 17)); q['wL'] = p['wL'] * yaw(L(4., 18)) * pitch(L(3., 19)); o = p['op'].copy(); o[:, 0] += L(2.5, 20) + 2 * b; o[:, 1] += L(3., 21); q['op'] = o; return q
def snap(n, *at_, a=10., shut=-19.):
    """opening of a claw that opens a little, bites and opens again; at_: pictures of the bite"""
    x = np.full(n, 0.)
    for k in at_: x = x + (a) * bump(n, k - 9, k - 4, k - 3, k) ; x = x * (1 - bump(n, k - 2.5, k, k + 3, k + 9)) + shut * bump(n, k - 2.5, k, k + 3, k + 9)
    return x
def mixop(p, i, t, w): o = p['op'].copy(); o[:, i] = o[:, i] * (1 - w) + t * w; q = dict(p); q['op'] = o; return q
C = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d
low_R = dict(h=(.20, -.24, -.40), d=(.74, -.24, -.46), e=(.35, -.80, .50), op=4); low_L = dict(h=(.17, .22, -.44), d=(.66, .12, -.62), e=(.50, .70, .50), op=2)
E1 = st(.115, FE, 6, 6, low_R, low_L); E2 = st(.10, ((.09, .30, 22), (-.06, -.33, -30)), 5, 12, {**low_R, 'h': (.26, -.16, -.34), 'd': (.86, .10, -.18)}, low_L); E3 = st(.13, FE, 9, -4, low_R, {**low_L, 'h': (.24, .16, -.36), 'd': (.80, -.10, -.30)})
G1 = st(); G2 = st(.23, ((.02, .42, 38), (.04, -.40, -34)), 13, 14, dict(h=(.33, -.10, -.24), d=(.95, .04, .14), op=18), dict(h=(.20, .24, -.32), d=(.80, .10, -.05))); G3 = st(.17, ((.14, .38, 30), (-.12, -.40, -42)), 8, -12, dict(h=(.22, -.28, -.22), d=(.86, -.24, .28), op=8), dict(h=(.32, .10, -.28), d=(.92, -.14, .02)))
# ---------------------------------------------------------------- standing
@clip('idle', True)
def _(): return breathe(E1, 91, 21, 2, 1.1), {}
@clip('idle2', True)
def _():   # lifts the great claw, looks at it, tries the finger
    n = 121; p = breathe(E2, n, 22, 3, 1.); k = bump(n, 18, 34, 78, 98); u = st(.10, ((.09, .30, 22), (-.06, -.33, -30)), 3, 10, dict(h=(.34, -.02, -.14), d=(.62, .26, .52), e=(-.30, -.75, .55), op=8), low_L, hd=8, hy=-14); p = mix(p, hold(u, n), k); x = snap(n, 50, 66, a=14); return mixop(p, 0, x + 6, k), {}
@clip('idle3', True)
def _():   # from one leg to the other like a crab, small claw clicks
    n = 121; p = breathe(E3, n, 23, 3, 1.); w = curve(n, (0, 0), (20, 1), (50, 1), (72, -1), (100, -1), (120, 0)); y = curve(n, (0, 0), (16, 0), (28, 26), (48, 28), (70, -24), (92, -24), (108, 0), (120, 0)); p = add(p, hip=np.stack([0 * w, .06 * w, -.018 * np.abs(w)], 1), hipturn=roll(-4 * w), body=roll(3 * w), head=yaw(y)); return mixop(p, 1, snap(n, 36, 44, 86), bump(n, 24, 30, 92, 100)), {}
@clip('ready', True)
def _(): p = breathe(G1, 61, 1, 2, 1.25); return p, {}
@clip('ready2', True)
def _():   # weight forward, two quick snaps as a threat
    n = 97; p = breathe(G2, n, 2, 4, 1.3); k = bump(n, 34, 46, 60, 76); p = add(p, hip=np.stack([.05 * k, .02 * k, -.03 * k], 1), hR=np.stack([.06 * k, 0 * k, .06 * k], 1)); return mixop(p, 0, snap(n, 46, 57, a=20) + 8, bump(n, 32, 38, 64, 76)), {}
@clip('ready3', True)
def _():   # steps the weight sideways, looks round over the claw
    n = 121; p = breathe(G3, n, 3, 3, 1.1); w = np.sin(np.arange(n) / (n - 1) * 4 * np.pi); y = curve(n, (0, 0), (14, 0), (26, 22), (44, 24), (58, -18), (74, -20), (88, 0), (120, 0)); p = add(p, head=yaw(y), body=yaw(y * .2), hip=np.stack([0 * w, .035 * w, -.012 * w * w], 1), hipturn=roll(-3 * w)); return mixop(p, 1, snap(n, 96, 104), bump(n, 84, 92, 108, 116)), {}
# ---------------------------------------------------------------- going
def stride(p):
    n = N(p); v = []; pts = {}
    for s in 'LR':
        for j, o in enumerate((V(.15, 0, -.09), V(-.06, 0, -.09))): pts[s, j] = p['f' + s] + p['t' + s].apply(o)
    lo = min(q[:, 2].min() for q in pts.values())
    for q in pts.values(): d = -np.gradient(q[:, 0])[1:-1] * FPS; v += list(d[(q[1:-1, 2] < lo + .035) & (d > .3)])
    return float(np.median(v))
def gait(src, n, low, lean, reach, wide, R, L, tw=0, swing=.35, up=1., rollb=4.5, toes=22):
    """legs of a real walk, spread and bent; the trunk rocks from leg to leg, the heavy claw is carried in front"""
    m = N(src); p = dict(at(src, np.linspace(0, m - 1, n)))
    for s, y in (('L', 1), ('R', -1)):
        f = p['f' + s].copy(); f[:, 0] = f[:, 0] * reach + H('foot' + s)[0] * (1 - reach); f[:, 1] = f[:, 1] * .5 + y * wide; p['f' + s] = f; p['t' + s] = yaw(np.full(n, y * toes)) * p['t' + s]; p['k' + s] = nrm(p['k' + s] * [1, .3, 1] + V(0, y * np.tan(np.radians(toes * 1.1)), 0))
    hz = p['hip'].copy(); hz[:, 2] = hz[:, 2].mean() + (hz[:, 2] - hz[:, 2].mean()) * up; p['hip'] = hz; p = add(p, hip=(0, 0, -low), body=pitch(lean) * yaw(tw), head=pitch(-lean * .8) * yaw(-tw * .8)); r = {s: p['h' + s] - p['h' + s].mean(0) for s in 'LR'}; p['shL'] = p['shL'] * .4; p['shR'] = p['shR'] * .4
    a = np.arange(n) / (n - 1) * 2 * np.pi; ph = np.arctan2((p['fL'][:, 0] * np.sin(a)).sum(), (p['fL'][:, 0] * np.cos(a)).sum()); s_ = np.sin(a - ph); p = add(p, body=roll(rollb * s_), hip=np.stack([0 * s_, .030 * s_, 0 * s_], 1))
    q = claw(claw(p, 'R', **{**GR, **R}), 'L', **{**GL, **L}); b = np.sin(2 * (a - ph)); q['hR'] = q['hR'] + swing * r['R'] * .6 + np.stack([0 * b, 0 * b, .018 * b], 1); q['hL'] = q['hL'] + swing * 1.6 * r['L']; q['op'] = q['op'] + np.stack([2.5 * b, 4 * s_, 0 * b], 1); return q
@clip('walk', True)
def _(): p = gait(WL, 35, .12, 7, .95, .17, low_R, low_L, 0); return p, dict(speed=stride(p))
@clip('walk2', True)
def _(): p = gait(WL, 35, .15, 9, 1.0, .19, dict(op=16), dict(op=8), 6, .22); return p, dict(speed=stride(p))
@clip('run', True)
def _(): p = gait(JG, 27, .09, 3, .62, .13, dict(h=(.30, -.20, -.26), d=(.95, -.08, .10), op=14), dict(h=(.16, .24, -.34), d=(.84, .10, -.10)), 4, .45, .9, 4., 16); return p, dict(speed=stride(p))
@clip('run2', True)
def _(): p = gait(SP, 25, .08, 0, .64, .13, dict(h=(.24, -.28, -.16), d=(.92, -.16, .30), op=22), dict(h=(.22, .20, -.30), d=(.88, .04, .05)), -10, .45, .9, 4., 16); return p, dict(speed=stride(p))
# ---------------------------------------------------------------- blows. All start and end in the stance; the hit is at 40 %
LEN = 40; HIT = 16
def step(p, n, k=0, h=.09): f = p['fL'].copy(); f[:, 2] += h * bump(n, 11 + k, 13.5 + k, 14 + k, 16 + k) + .05 * bump(n, 24 + k, 28 + k, 28 + k, 33 + k); p = dict(p); p['fL'] = f; return p
def lunge(a, b, n=LEN, hit=HIT, h=.09, hold_=5, back=None):
    c = add(b, hip=(-.03, 0, -.01), hR=(-.05, 0, -.01)); k = hit - HIT; d = back or add(st(.21, tw=-6), hip=(.05, 0, 0), fL=(.08, 0, 0)); return step(poses(n, (0, G1), (10 + k, a), (12 + k, add(a, hip=(.01, 0, -.01))), (hit, b), (hit + hold_, c), (hit + 14, d), (n - 1, G1)), n, k, h)
FA = ((.34, .38, 24), (-.18, -.40, -44))
def bite(n, hit, wide=26., until=9, shut=-19.):
    """opening of the great claw during a blow"""
    return curve(n, (0, 12), (8, wide), (hit - 2, wide + 2), (hit, shut), (hit + until, shut), (hit + until + 7, 14), (n - 1, 12))
@clip('attack', hit=HIT / (LEN - 1))
def _():   # lunges and bites
    a = st(.19, ((.02, .40, 32), (-.12, -.40, -42)), 2, -30, dict(h=(.06, -.36, -.24), d=(.97, -.02, .10), op=24), dict(h=(.32, .10, -.26), d=(.94, .0, .05)), hip=(-.09, -.03)); b = st(.24, FA, 15, 28, dict(h=(.50, .06, -.10), d=(.97, .06, -.14), op=20), dict(h=(.04, .30, -.34), d=(.70, .30, -.30)), hip=(.20, .02)); return op(lunge(a, b), R=bite(LEN, HIT)), {}
@clip('attack2', hit=HIT / (LEN - 1))
def _():   # sweeps the shut claw across like a club
    a = st(.20, ((.04, .40, 32), (-.10, -.40, -42)), 6, -52, dict(h=(-.02, -.50, -.10), d=(.10, -.98, .16), e=(-.9, -.1, .45), op=-10), dict(h=(.34, .06, -.24), d=(.92, .06, .05)), hip=(-.05, -.05)); m = st(.23, FA, 12, 12, dict(h=(.44, -.20, -.12), d=(.98, -.10, -.06), op=-14), dict(h=(.10, .32, -.30), d=(.6, .55, -.2)), hip=(.12, .0)); b = st(.23, FA, 12, 48, dict(h=(.44, .10, -.16), d=(.56, .80, -.10), op=-14), dict(h=(-.04, .36, -.34), d=(.3, .8, -.4)), hip=(.12, .04)); c = add(b, body=yaw(np.array([7.])), hip=(-.02, .01, 0))
    p = poses(LEN, (0, G1), (10, a), (12, add(a, body=yaw(np.array([-4.])))), (HIT, m), (19, b), (23, c), (31, st(.21, tw=14)), (LEN - 1, G1)); return op(step(p, LEN), R=curve(LEN, (0, 12), (9, -14), (25, -14), (39, 12))), {}
@clip('attack3', hit=(HIT + 2) / (LEN + 5))
def _():   # rears up and hammers the claw down
    n = LEN + 6; a = st(.06, ((.02, .36, 28), (-.10, -.38, -38)), -10, -22, dict(h=(.10, -.26, .36), d=(-.10, -.10, .98), e=(.75, .5, .1), op=2, el=(.2, -1, .1)), dict(h=(.34, .12, -.18), d=(.90, .0, .25)), hip=(-.08, 0), hd=-8); b = st(.31, FA, 26, 16, dict(h=(.48, .02, -.30), d=(.90, .04, -.42), e=(.2, -.80, .5), op=-14), dict(h=(-.02, .34, -.30), d=(.4, .6, -.4)), hip=(.20, 0), hd=-8); return op(lunge(a, b, n, HIT + 2, .10, 7), R=curve(n, (0, 12), (9, -16), (30, -16), (45, 12))), {}
@clip('attack4', hit=HIT / (LEN - 1))
def _():   # small claw darts out from behind the great one and pinches
    a = st(.22, lean=9, tw=20, R=dict(h=(.34, -.06, -.26), d=(.92, .20, .10), op=6), L=dict(h=(.02, .30, -.26), d=(.94, .0, .06), op=24), hip=(-.04, 0)); b = st(.23, ((.12, .40, 32), (.02, -.40, -36)), 13, -34, dict(h=(.10, -.32, -.28), d=(.80, -.36, -.05), op=10), dict(h=(.48, .0, -.06), d=(.98, -.10, -.04), op=20), hip=(.12, 0)); c = add(b, hip=(-.02, 0, 0), hL=(-.06, 0, 0))
    p = poses(LEN, (0, G1), (9, a), (12, a), (HIT, b), (20, c), (29, st(.21, tw=-8)), (LEN - 1, G1)); return op(p, L=curve(LEN, (0, 6), (8, 24), (14, 26), (16, -19), (23, -19), (30, 10), (39, 6))), {}
@clip('attack5', hit=HIT / (LEN - 1))
def _():   # rams with the thorny shoulder
    a = st(.24, ((-.02, .40, 32), (-.10, -.40, -42)), 8, 26, dict(h=(.16, -.26, -.36), d=(.75, -.40, -.36), op=-6), dict(h=(.24, .20, -.30), d=(.8, .2, 0)), hip=(-.12, 0)); b = st(.20, ((.04, .38, 40), (.24, -.36, -20)), 20, 62, dict(h=(.04, -.32, -.36), d=(.62, -.62, -.42), op=-12), dict(h=(.10, .34, -.30), d=(-.1, .95, .1)), hip=(.26, 0), hy=-28, side=-6); c = add(b, hip=(-.05, 0, -.02)); p = poses(LEN, (0, G1), (10, a), (12, a), (HIT, b), (21, c), (30, add(st(.21, tw=12), hip=(.05, 0, 0))), (LEN - 1, G1)); f = p['fR'].copy(); f[:, 2] += .10 * bump(LEN, 11, 13.5, 14, 16) + .05 * bump(LEN, 23, 27, 27, 32); p['fR'] = f; return p, {}
@clip('attack6', hit=HIT / (LEN + 3))
def _():   # digs the open claw in from below, bites and tears upwards
    n = LEN + 4; a = st(.34, ((.04, .42, 36), (-.10, -.42, -42)), 20, -30, dict(h=(-.02, -.34, -.38), d=(.90, -.16, -.34), e=(.2, -.80, .55), op=24), dict(h=(.34, .12, -.22), d=(.9, 0, .1)), hip=(-.08, -.02), hd=-10); b = st(.20, FA, 10, 20, dict(h=(.48, .02, -.16), d=(.93, .06, .32), op=20), dict(h=(.02, .32, -.34), d=(.6, .4, -.4)), hip=(.18, .01)); c = st(.08, FA, -8, 30, dict(h=(.40, .02, .12), d=(.68, .10, .72), e=(-.5, -.8, .3), op=-19), dict(h=(-.04, .36, -.30), d=(.4, .7, -.4)), hip=(.10, .02))
    return op(step(poses(n, (0, G1), (10, a), (12, a), (HIT, b), (18, b), (24, c), (28, c), (36, st(.20, tw=4)), (n - 1, G1)), n), R=bite(n, HIT, 28., 13)), {}
# ---------------------------------------------------------------- being hit
def recoil(n, peak, f=2.6, z=.35): t = (np.arange(n)) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 12; r = recoil(n, 1.35); return add(hold(G1, n), hip=np.stack([-.035 * r, .01 * r, -.015 * np.abs(r)], 1), body=pitch(-7 * r) * yaw(-9 * r), head=pitch(6 * r) * yaw(-7 * r), hR=np.stack([-.04 * r, -.03 * r, .05 * r], 1), hL=np.stack([-.05 * r, .03 * r, -.02 * r], 1)), {}
@clip('hit2')
def _(): n = 12; r = recoil(n, 1.35); return add(hold(G1, n), hip=np.stack([-.02 * r, -.02 * r, -.03 * np.abs(r)], 1), body=pitch(8 * r) * yaw(11 * r) * roll(5 * r), head=pitch(7 * r) * roll(8 * r), hR=np.stack([.02 * r, -.05 * r, -.04 * r], 1), hL=np.stack([-.04 * r, .05 * r, .03 * r], 1)), {}
@clip('hithard')
def _():   # thrown back, one long step behind, claw swings out as a counterweight
    n = 24; k = bump(n, 0, 4, 9, 21); b = st(.22, ((.10, .40, 32), (-.30, -.42, -46)), -12, -14, dict(h=(.26, -.40, -.04), d=(.70, -.60, .36), op=24), dict(h=(.16, .42, -.12), d=(.4, .8, .2), op=20), hip=(-.17, 0), hd=6); p = mix(hold(G1, n), hold(b, n), k); f = p['fR'].copy(); f[:, 2] += .07 * bump(n, 0, 2, 2, 5) + .06 * bump(n, 12, 15, 15, 19); p['fR'] = f; return p, {}
@clip('block1')
def _():   # great claw upright like a shield, broad side to the blow
    n = 14; b = st(.25, lean=8, tw=16, R=dict(h=(.42, .10, -.30), d=(.12, .16, .98), e=(.15, .95, -.1), op=-19, el=(-.2, -1, -.2)), L=dict(h=(.20, .22, -.34), d=(.8, .1, .0)), hip=(-.03, 0)); r = recoil(n, 1., 3.2); k = ramp(n, 0, 2) * (1 - ramp(n, 7, 13)); return add(mix(hold(G1, n), hold(b, n), k), hip=np.stack([-.05 * r, 0 * r, -.03 * np.abs(r)], 1), body=pitch(-5 * r), hR=np.stack([-.08 * r, 0 * r, -.02 * r], 1)), {}
@clip('block2')
def _():   # catches the blow between the fingers and turns it aside
    n = 14; b = st(.21, lean=10, tw=0, R=dict(h=(.44, -.02, -.12), d=(.86, .16, .42), op=22), L=dict(h=(.16, .26, -.34)), hip=(-.02, 0)); r = recoil(n, 1., 3.2); k = ramp(n, 0, 2) * (1 - ramp(n, 8, 13)); p = add(mix(hold(G1, n), hold(b, n), k), hip=np.stack([-.04 * r, .02 * r, 0 * r], 1), hR=np.stack([-.06 * r, -.10 * bump(n, 4, 8, 9, 13), 0 * r], 1), body=yaw(-14 * bump(n, 3, 7, 9, 13))); return op(p, R=curve(n, (0, 12), (2, 22), (4, -8), (8, -8), (13, 12))), {}
# ---------------------------------------------------------------- dying
@clip('death', land=23 / FPS)
def _():   # hit in the chest, falls on his back, the great claw drops beside him and opens
    n = 45; p = warp(KO, n, (0, .0), (3, 1.2), (12, 7.5), (16, 9.6), (22, 12.5), (30, 17), (38, 22), (44, 25)); d = curve(n, (0, 0), (6, -.05), (16, -.30), (44, -.42)); p = dict(p)
    for k in ('hip', 'fL', 'fR'): q = p[k].copy(); q[:, 0] += d; p[k] = q
    p = claw(p, 'R', (.10, -.46, -.02), (.45, -.89, .0), (.8, .4, .25), 10, (-.2, -.5, -1)); p = claw(p, 'L', (.02, .42, -.18), (.25, .95, .0), (.8, -.2, .3), 8, (-.2, .6, -1)); p = op(p, R=curve(n, (0, 12), (8, 26), (24, 2), (34, 14), (44, 9))); return mix(p, hold(G1, n), 1 - ramp(n, 0, 7)), {}
@clip('death2', land=27 / FPS)
def _():   # knees give way, props himself on the claw, falls on the face
    n = 48; hz = H('hips')[2]; a = st(.26, lean=18, tw=6, R=dict(h=(.28, -.16, -.44), d=(.6, -.1, -.7), op=2), L=dict(h=(.20, .10, -.40), d=(.6, -.3, -.5)), hd=14)
    def kneel(x, low, lean, hip=0., hd=0.): p = dict(st(0, lean=0)); p['hip'] = V(x, 0, low - hz)[None]; p['hipR'] = pitch(np.array([hip + 0.])); p['spR'] = pitch(np.array([lean * .6 + hip * .4])); p['chR'] = pitch(np.array([lean])) * yaw(np.array([6.])); p['hdR'] = pitch(np.array([lean + hd])); p = claw(p, 'R', (.28, -.22, -.42), (.86, -.30, -.22), (.2, .5, .8), 4, RE); return claw(p, 'L', (.22, .12, -.44), (.5, -.2, -.75), (.8, -.2, .3), 2, LE)
    def foot(p, L, R_, tl, tr): p = dict(p); p['fL'] = V(*L)[None]; p['fR'] = V(*R_)[None]; p['tL'] = pitch(np.array([tl])); p['tR'] = pitch(np.array([tr])); p['kL'] = nrm(V(1., .25, -.25))[None]; p['kR'] = nrm(V(1., -.25, -.25))[None]; return p
    k1 = foot(kneel(.04, .60, 14, 4, 16), (-.33, .30, .20), (-.40, -.30, .20), 62., 62.); k2 = foot(kneel(.10, .56, 34, 22, 20), (-.35, .30, .20), (-.42, -.30, .20), 66., 66.)
    def flat(x, low, lean, hd, o): p = foot(kneel(x, low, lean, lean - 4, hd), (x - .86, .28, .13), (x - .90, -.26, .13), 146., 140.); p['kL'] = p['kR'] = V(.3, 0, -1.)[None]; p = claw(p, 'R', (-.06, -.40, .28), (.80, -.60, .0), (.3, .5, .55), o, (.1, -1, .1)); return claw(p, 'L', (-.02, .36, .10), (.72, .68, .0), (.5, -.5, .4), 6, (-.1, 1., .1))
    f1 = flat(.30, .36, 76, 6, 16); f2 = flat(.36, .30, 95, -22, -4); f3 = flat(.36, .33, 91, -12, 10); f4 = flat(.36, .30, 95, -20, 6); return poses(n, (0, G1), (5, a), (14, k1), (19, k2), (24, f1), (27, f2), (30, f3), (34, f4), (47, f4)), dict(ragdoll=1)
@clip('death3', land=30 / FPS)
def _():   # struck, turns half round, the heavy claw drags him down over it
    n = 56; p = warp(D1, n, (0, 0), (8, 7), (16, 20), (22, 26.5), (30, 36), (36, 42), (55, 60)); t = curve(n, (0, 0), (5, -14), (20, -72), (30, -80), (55, -80)); Y = yaw(t); q = dict(p)
    for k in ('hipR', 'spR', 'chR', 'hdR', 'tL', 'tR'): q[k] = Y * p[k]
    for k in ('hip', 'fL', 'fR'): b = V(H('hips')[0], 0, 0) if k == 'hip' else V(0, 0, 0); q[k] = Y.apply(p[k] + b) - b
    for k in ('kL', 'kR'): q[k] = Y.apply(p[k])
    s = q['hip'][-1].copy(); s[2] = 0; w = ramp(n, 8, 32)[:, None] * s * .45
    for k in ('hip', 'fL', 'fR'): q[k] = q[k] - w
    r = lambda v: Y.apply(np.tile(nrm(V(*v)), (n, 1))); q = claw(q, 'R', (.14, -.42, -.10), r((.35, -.93, 0)), r((.8, .3, .3)), 8, (-.2, -.6, -.8)); q = claw(q, 'L', (.06, .40, -.20), r((.35, .92, 0)), r((.8, -.3, .3)), 6, (-.2, .6, -.8)); q = op(q, R=curve(n, (0, 12), (8, 26), (30, 0), (40, 12), (55, 8))); return mix(q, hold(G1, n), 1 - ramp(n, 0, 8)), {}
# ---------------------------------------------------------------- winning
@clip('victory', True)
def _():   # both claws thrown up, snapping
    n = 97; hi = dict(h=(.16, -.34, .32), d=(.22, -.22, .95), e=(.35, .90, 0), op=20, el=(.0, -1, -.1)); u = st(.05, FE, -12, 6, hi, dict(h=(.16, .32, .26), d=(.2, .3, .93), e=(.3, -.9, 0), op=20, el=(0, 1, -.1)), hd=-12); d = st(.20, FE, 10, -4, dict(h=(.26, -.26, -.20), d=(.7, -.3, .5), op=6), dict(h=(.24, .24, -.24), d=(.7, .2, .5))); r = st(.12, FE, 4, 0, low_R, low_L); p = poses(n, (0, r), (8, d), (14, u), (24, u), (31, d), (37, u), (62, u), (70, d), (86, r), (96, r)); b = breathe(r, n, 9, 4, .8); p = add(p, hip=b['hip'] - r['hip'], hR=b['hR'] - r['hR'], hL=b['hL'] - r['hL']); w = bump(n, 10, 14, 62, 68); return mixop(mixop(p, 0, snap(n, 19, 42, 51, 60, a=14) + 8, w), 1, snap(n, 21, 46, 55, a=14) + 8, w), {}
@clip('victory2', True)
def _():   # hammers the great claw on the ground
    n = 81; a = st(.12, FE, 0, -6, dict(h=(.30, -.22, .14), d=(.62, -.10, .76), e=(-.4, -.8, .4), op=-10), dict(h=(.18, .28, -.30), d=(.6, .3, -.1))); h = st(.30, FW, 22, 8, dict(h=(.42, -.10, -.42), d=(.78, -.06, -.62), e=(.4, -.8, .4), op=-16), dict(h=(.10, .34, -.26), d=(.4, .7, .0)), hd=-10); k = [(0, a)]
    for i in range(4): k += [(i * 20 + 5, add(a, hR=(-.03, 0, .10), hip=(-.02, 0, .03))), (i * 20 + 9, h), (i * 20 + 12, add(h, hR=(0, 0, .02))), (i * 20 + 20, a)]
    return poses(n, *k), {}
# ---------------------------------------------------------------- the great flood
@clip('awe', True)
def _():   # claws sink, he stares up at the wall of water
    n = 91; a = st(.13, ((.10, .30, 22), (-.16, -.32, -32)), -8, 8, low_R, low_L, hd=-26); p = breathe(a, n, 41, 4, .8); b = np.sin(np.arange(n) / (n - 1) * 8 * np.pi); k = bump(n, 30, 48, 58, 80); return add(p, hip=np.stack([-.045 * k, 0 * k, .008 * b], 1), body=pitch(-2.2 * b - 4 * k), head=pitch(-4 * k)), {}
@clip('panic', True)
def _():   # runs for his life, claws flung about
    p = gait(SP, 22, .08, 9, .82, .12, dict(h=(.16, -.34, -.18), d=(.70, -.45, .40), op=14), dict(h=(.20, .32, -.14), d=(.6, .5, .5), op=12), 0, 1., 1., 5., 14); v = stride(p); n = N(p); p = cat(*[cut(p, 0, n - 1)] * 3, cut(p, 0, 1)); n = N(p); k = bump(n, 17, 27, 36, 48); u = np.arange(n) / (n - 1) * 6 * np.pi
    p = add(p, body=yaw(-20 * k), head=yaw(-46 * k) * pitch(-10 * k), hL=np.stack([.05 * np.sin(u), 0 * u, .10 * np.sin(u + 1)], 1), hR=np.stack([0 * u, -.05 * np.sin(u), .12 * np.sin(u + 4)], 1)); return p, dict(speed=v)
@clip('brace', True)
def _():   # small behind the great claw, digs in, trembles
    n = 61; a = st(.34, ((.26, .40, 28), (-.34, -.42, -46)), 20, 18, dict(h=(.40, .12, -.14), d=(.18, .22, .95), e=(.2, .95, -.1), op=-19, el=(-.2, -1, -.2)), dict(h=(.34, .02, -.30), d=(.6, -.5, .5), op=-10), hd=4); p = breathe(a, n, 43, 3, .5); t = lambda x, i: tremble(n, x, i); return add(p, hip=np.stack([t(.004, 1), t(.004, 2), 0 * t(1, 3)], 1), body=pitch(t(.6, 3)), hR=np.stack([0 * t(1, 1), t(.005, 4), t(.005, 5)], 1)), {}
def loose(n, seed):
    p = dict(hold(st(.05, FE, 8), n)); u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); c = lambda *a: np.stack([np.broadcast_to(np.asarray(x, float), n) for x in a], 1)
    p['hL'] = c(.14 + w(.20, 0), .34 + w(.12, 1), .02 + w(.34, 2)); p['eL'] = nrm(c(-.5, .8, w(.5, 1) - .2)); p['hR'] = c(.14 + w(.20, 3.4), -.40 + w(.08, 4), -.04 + w(.28, 5)); p['eR'] = nrm(c(-.5, -.8, w(.5, 4) - .2)); p['wR'] = p['wR'] * pitch(w(28, 2)) * yaw(w(25, 3)); p['wL'] = p['wL'] * yaw(w(30, 1)) * pitch(w(25, 2)); p['op'] = c(8 + w(14, 1, 2), 8 + w(14, 3, 2), 0.)
    p['fL'] = c(.12 + w(.30, 1), .26 + w(.06, 2), .28 + w(.14, 3)); p['fR'] = c(-.10 + w(.30, 4.2), -.26 + w(.06, 0), .32 + w(.14, 6)); p['kL'] = nrm(c(1, .3, .1)); p['kR'] = nrm(c(1, -.3, .1)); p['tL'] = pitch(35 + w(20, 1)); p['tR'] = pitch(35 + w(20, 4)); return add(p, body=pitch(w(20, 0)) * yaw(w(16, 2)) * roll(w(10, 3)), head=pitch(w(24, 5)) * roll(w(18, 1)))
@clip('swept', True)
def _(): return loose(61, 1), {}
@clip('swept2', True)
def _(): return loose(71, 2), {}

_m = np.array(json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/mesh.json'))['v']); _V, _J, _W = _m[:, :3], _m[:, 3:7].astype(int), _m[:, 7:]; _dom = _J[np.arange(len(_J)), _W.argmax(1)]
def lowest(R, T, sel):
    v, j, w = _V[sel], _J[sel], _W[sel]; return np.array([sum(w[:, k] * (np.einsum('vj,vj->v', R[f][j[:, k], 1], v) + T[f][j[:, k], 1]) for k in range(4)).min() for f in range(len(R))])
def ground(name, R, T, loop):
    """nobody floats, nobody sinks: the lowest point of the body stays on the floor (running may leave it a little)"""
    from scipy.ndimage import gaussian_filter1d as gf
    z = lowest(R, T, ~np.isin(_dom, (I('itemL'), I('itemR'), I('handL'), I('handR'), I('skirtF'), I('skirtB')) + ((I('thighL'), I('thighR'), I('shinL'), I('shinR')) if name == 'death2' else ()))); top = .05 if name[:3] == 'run' else .012; want = np.clip(z, .004, top); d = want - z
    if not name.startswith('run'): d = gf(d, .7, mode='wrap' if loop else 'nearest')
    if loop: d[-1] = d[0]
    T = T.copy(); T[..., 1] += d[:, None]; its = [lowest(R, T, _dom == I(k)).min() for k in ('itemL', 'itemR')]; print(f'{name:9s} body {z.min():+.3f}..{z.max():+.3f}  moved {d.min():+.3f}..{d.max():+.3f}  small {its[0]:+.2f} great {its[1]:+.2f}'); return T
def items(name, R, T, loop):
    """the claws touch the floor instead of cutting it: turned up around the fist, with both hand joints"""
    from scipy.ndimage import gaussian_filter1d as gf
    for s in 'LR':
        sel = np.isin(_dom, (I('item' + s), I('hand' + s))); v, j, w = _V[sel], _J[sel], _W[sel]; h = np.array(H('hand' + s))[[1, 2, 0]]; js = [I('hand' + s), I('item' + s)]; worst = 9; rv = np.zeros((len(R), 3))
        def turn(f, q):
            for b in js: P = R[f, js[0]] @ h + T[f, js[0]]; T[f, b] = q @ (T[f, b] - P) + P if b != js[0] else T[f, b]
            P = R[f, js[0]] @ h + T[f, js[0]]; R[f, js[0]] = q @ R[f, js[0]]; T[f, js[0]] = P - R[f, js[0]] @ h; R[f, js[1]] = q @ R[f, js[1]]
        pos = lambda f: sum(w[:, k, None] * (np.einsum('vab,vb->va', R[f][j[:, k]], v) + T[f][j[:, k]]) for k in range(4))
        R0, T0 = R.copy(), T.copy()
        for f in range(len(R)):
            tot = Ro.identity()
            for it in range(14):
                x = pos(f); i = x[:, 1].argmin(); lo = x[i, 1]
                if lo > .006: break
                P = R[f, js[0]] @ h + T[f, js[0]]; d = x[i] - P; ho = np.hypot(d[0], d[2]); ax = np.array([-d[2], 0, d[0]]) / max(ho, 1e-6); a = np.clip((.010 - lo) / max(ho, .12), 0, .35); q = Ro.from_rotvec(ax * a); tot = q * tot; turn(f, q.as_matrix())
            rv[f] = tot.as_rotvec()
        if np.abs(rv).max() > 0:
            rs = gf(rv, 1.0, axis=0, mode='nearest'); R[:], T[:] = R0, T0
            for f in range(len(R)): turn(f, Ro.from_rotvec(rs[f]).as_matrix())
            print(f'   {name}: {"small claw" if s == "L" else "great claw"} turned up to {np.degrees(np.linalg.norm(rs, axis=1).max()):.0f} deg, now lowest {lowest(R, T, sel).min():+.3f}')
if __name__ == '__main__':
    want = sys.argv[1:] or list(C); G2K = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(out, exist_ok=True); js = dict(fps=FPS, joints=len(NAMES), names=NAMES, clips=[]); data = []; at_ = 0
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, m = fn(); m = {**meta, **m}; p = upright(p) if name.startswith(('attack', 'walk2', 'run')) else p; M = solve(p, loop, m.get('speed', 0) if name[:3] in ('run', 'pan') else m.get('speed', 0) * .6, 0. if name.startswith('death') else 1., not name.startswith('death') or True); assert np.isfinite(M).all(), name
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .18))
        R = G2K @ M[..., :3] @ G2K.T; T = M[..., 3] @ G2K.T; T = T if name.startswith('swept') else ground('run' if name == 'panic' else name, R, T, loop); name.startswith('swept') or items(name, R, T, loop); data.append(np.concatenate([R, T[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at_, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in m.items()})); at_ += len(M)
    np.concatenate(data).tofile(f'{out}/kralle.bin'); json.dump(js, open(f'{out}/kralle.json', 'w'), indent=1); print(at_, 'pictures', at_ / FPS, 's'); print([(c['name'], c['frames'], c.get('speed'), c.get('hit')) for c in js['clips']])
