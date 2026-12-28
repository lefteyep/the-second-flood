"""All movements of the Footman.  python clips.py [name ...]  -> out/tide.json + .bin (skin matrices, glTF axes)"""
import sys, json, os, numpy as np
from motion import *
UP = V(0, 0, 1)
def guard(p, w=1., h=(.40, -.03, -.36), face=6., tip=-4., arm=0., bend=(-.25, 1, -.75)):
    """shield arm: hand h in front of the shoulder, shield looking to `face` degrees (0 = ahead, + = left) in the world, tip: + leans its top forward. arm: share of the source arm swing that stays"""
    n = N(p); o = dict(p); h = np.broadcast_to(np.asarray(h, float), (n, 3)); fw = lambda x: np.broadcast_to(np.asarray(x, float), n); hh = h + arm * (p['hL'] - p['hL'].mean(0)); q = dict(p); q['hL'] = hh; q['eL'] = np.broadcast_to(nrm(V(*bend)), (n, 3)); q['wL'] = p['chR'].inv() * Ro.from_euler('zy', np.stack([fw(face), fw(tip)], 1), degrees=True)
    return mix(o, q, w, ('hL', 'eL', 'wL'))
def blade(p, d, e=None, w=1.):
    """blade direction in the world"""
    n = N(p); d = np.broadcast_to(np.asarray(d, float), (n, 3)); fa = p['chR'].apply(nrm(p['hR'] + .001)) if e is None else np.broadcast_to(np.asarray(e, float), (n, 3)); q = dict(p); q['wR'] = p['chR'].inv() * Ro.from_matrix(frame(nrm(d), fa)); return mix(p, q, w, ('wR',))
def loopnoise(n, amp, seed, f=(1, 2, 3)):
    """calm irregular sway that closes after n pictures"""
    r = np.random.default_rng(seed); t = np.arange(n) / (n - 1) * 2 * np.pi; return amp * sum(r.normal() * np.sin(k * t + r.uniform(0, 6.28)) / k for k in f)
def one(p, f): return at(p, [f])
def hold(p, n): return at(p, np.zeros(n))
SI, SA, RA, RAr, RB, RBr, HC, SB, SD, KO, D1, SH, WL, JG, SP, HB = [perf(x) for x in ('Sword_Idle', 'Sword_Attack', 'Sword_Regular_A', 'Sword_Regular_A_Rec', 'Sword_Regular_B', 'Sword_Regular_B_Rec', 'Sword_Heavy_Combo', 'Idle_Shield_Break', 'Shield_Dash', 'Hit_Knockback', 'Death01', 'Idle_Shield_Loop', 'Walk_Loop', 'Jog_Fwd_Loop', 'Sprint_Loop', 'Sword_Block')]
def stance(low=.05, wide=.05, lean=4., tw=0., hR=(-.02, -.10, -.36), bl=(.90, -.22, -.12), sh=(.44, -.02, -.17), face=8., tip=-16., long=0., feet=None):
    """fighting stance of the battle picture: shield foot in front, wide and low, chest behind the shield, sword ready beside it. tw: chest turned to the left (+)"""
    p = one(SI, 0); p = add(p, hip=(.02, 0, -low), fL=(wide * 1.2 + long * .45, wide * .5, 0), fR=(-wide * 1.6 - long * .55, -wide * .5, 0)); p = dict(p); o = lambda y, x: yaw(np.array([y + 0.])) * pitch(np.array([x + 0.]))
    p['hipR'] = o(-20 + tw * .4, lean * .35); p['spR'] = o(-16 + tw * .7, lean * .75); p['chR'] = o(-12 + tw, lean); p['hdR'] = o(tw * .2, 2 - lean * .55)
    if feet is not None:
        for s, (x, y, t) in zip('LR', feet): p['f' + s] = V(x, y, H('foot' + s)[2])[None]; p['t' + s] = yaw(np.array([t + 0.])); p['k' + s] = nrm(V(1, np.tan(np.radians(t)), 0))[None]
    p = guard(p, 1, sh, face, tip); p = dict(p); p['hR'] = V(*hR)[None]; p['eR'] = nrm(V(-.8, -.75, -.1))[None]; return blade(p, bl)
def upright(p, chest=12., head=9., rest=.30):
    """seen from 50 degrees a deep bow shows only helmet and back: lean beyond `chest` degrees is mostly taken out, the face stays on the enemy"""
    def cap(v, w, lim): a = np.arccos(np.clip((v * w).sum(1), -1, 1)); L = np.radians(lim); x = np.maximum(a - L, 0); return Ro.from_rotvec(nrm(np.cross(v, w) + 1e-9) * (x * (1 - rest) * x / (x + .08))[:, None])
    p = add(p, body=cap(p['chR'].apply(UP), np.tile(UP, (N(p), 1)), chest)); f = p['hdR'].apply(V(1, 0, 0)); g = nrm(f * [1, 1, 0]); down = f[:, 2:3] < 0; return add(p, head=cap(np.where(down, f, g), g, head))
G1 = stance(low=.13, long=.46, wide=.09, lean=7, tw=-16, hR=(.12, -.16, -.40), bl=(.98, .10, .02), sh=(.45, .02, -.24), face=0, tip=-15); G2 = stance(low=.11, long=.40, wide=.09, lean=7, tw=-24, hR=(.08, -.32, -.04), bl=(.98, .10, -.06), sh=(.45, .0, -.22), face=-4, tip=-15); G3 = stance(low=.085, long=.34, wide=.09, lean=5, tw=-4, hR=(.20, -.18, -.36), bl=(.78, -.04, .55), sh=(.40, .07, -.32), face=8, tip=-13)
FE = ((.10, .17, 14), (-.12, -.17, -24))
E0 = lambda **k: stance(**{**dict(low=-.185, lean=1, tw=4, hR=(.24, -.17, -.32), bl=(.20, -.05, .97), sh=(.30, .10, -.40), face=20, tip=-11, feet=FE), **k})
E1 = E0(); E2 = E0(low=-.17, tw=10, lean=2, hR=(.26, -.14, -.30), bl=(.06, .06, 1.), sh=(.28, .14, -.42), face=30, feet=((.15, .18, 20), (-.10, -.15, -18))); E3 = E0(low=-.18, lean=-1, tw=6, hR=(.22, -.20, -.34), bl=(.36, -.10, .92), sh=(.32, .05, -.36), face=12, feet=((.03, .20, 16), (-.04, -.20, -20)))
def breathe(p0, n, seed, br=2, sway=1.):
    """standing is never still: breath, weight moving from foot to foot, sword and shield correcting"""
    t = np.arange(n) / (n - 1) * 2 * np.pi; b = np.sin(br * t); L = lambda a, s, f=(1, 2, 3): loopnoise(n, a * sway, s * 13 + seed, f); p = hold(p0, n)
    p = add(p, hip=np.stack([L(.013, 1), L(.020, 2, (1, 2)), -.007 * b - np.abs(L(.008, 3))], 1), hipturn=yaw(L(1.8, 4)) * roll(L(1.0, 5)), body=pitch(-1.3 * b + L(1.2, 6)) * yaw(L(2.2, 7)), head=yaw(L(5., 8, (1, 2))) * pitch(L(1.8, 9)), hR=np.stack([L(.012, 10), L(.010, 11), .008 * b + L(.010, 12)], 1), hL=np.stack([L(.007, 13), L(.006, 14), .009 * b + L(.006, 15)], 1)); p['shL'] = p['shL'] + np.stack([0 * b, 0 * b, .008 * b], 1); p['shR'] = p['shR'] + np.stack([0 * b, 0 * b, .008 * b], 1)
    q = dict(p); q['wR'] = p['wR'] * pitch(L(3.5, 16)) * yaw(L(3., 17)); q['wL'] = p['wL'] * yaw(L(2.5, 18)) * pitch(L(1.5, 19)); return q
C = {}; META = {}
def clip(name, loop=False, **meta):
    def d(fn): C[name] = (fn, loop, meta); return fn
    return d

# ---------------------------------------------------------------- standing
@clip('idle', True)
def _(): return breathe(E1, 91, 21, 2, 1.1), {}
@clip('idle2', True)
def _():   # weighs the sword in the hand, looks round
    n = 121; p = breathe(E2, n, 22, 3, 1.1); y = curve(n, (0, 0), (18, 0), (30, 32), (52, 34), (68, -14), (90, -16), (106, 0), (120, 0)); k = bump(n, 60, 70, 74, 88); p = add(p, head=yaw(y), body=yaw(y * .25), hR=np.stack([.05 * k, 0 * k, .06 * k], 1)); p['wR'] = p['wR'] * pitch(14 * k); return p, {}
@clip('idle3', True)
def _():   # shifts from one leg to the other, rolls the shoulders, settles the shield
    n = 121; p = breathe(E3, n, 23, 3, 1.); w = curve(n, (0, 0), (20, 1), (50, 1), (72, -1), (100, -1), (120, 0)); k = bump(n, 24, 34, 38, 50); return add(p, hip=np.stack([0 * w, .045 * w, -.010 * np.abs(w)], 1), hipturn=roll(-3.5 * w), body=roll(2.5 * w) * pitch(-5 * k), hL=np.stack([0 * k, .02 * k, .09 * k], 1), head=roll(5 * k)), {}
@clip('ready', True)
def _(): return breathe(G1, 61, 1, 2, 1.25), {}
@clip('ready2', True)
def _():   # spear raised, shifts the weight, rolls the sword once in the fist
    p = breathe(G2, 97, 2, 4, 1.4); n = 97; k = bump(n, 38, 50, 56, 70); p = add(p, hip=np.stack([.03 * k, .03 * k, -.02 * k], 1)); p['wR'] = p['wR'] * pitch(-9 * np.sin(np.clip((np.arange(n) - 40) / 26, 0, 1) * np.pi)) ; return p, {}
@clip('ready3', True)
def _():   # lower guard, looks to both sides, lifts the shield again
    n = 121; p = breathe(G3, n, 3, 3, 1.1); k = bump(n, 78, 88, 92, 106); y = curve(n, (0, 0), (14, 0), (26, 24), (44, 26), (58, -20), (74, -22), (88, 0), (120, 0)); return add(p, head=yaw(y), body=yaw(y * .22), hL=np.stack([.03 * k, 0 * k, .10 * k], 1), hip=np.stack([0 * k, .012 * np.sin(y * D2 * 3), -.015 * k], 1)), {}

# ---------------------------------------------------------------- going
def stride(p, *feet): 
    """ground speed: how fast the foot that stands moves back"""
    n = N(p); v = []; pts = {}
    for s in 'LR':
        for j, o in enumerate((V(.15, 0, -.09), V(-.06, 0, -.09))): pts[s, j] = p['f' + s] + p['t' + s].apply(o)
    lo = min(q[:, 2].min() for q in pts.values())
    for q in pts.values(): d = -np.gradient(q[:, 0])[1:-1] * FPS; v += list(d[(q[1:-1, 2] < lo + .035) & (d > .3)])
    return float(np.median(v))
def gait(src, n, seed, low, lean, reach, hR, bl, sh, face, tip, arm, tw=0, swingR=.55, bladeswing=.4, up=1.):
    m = N(src); p = at(src, np.linspace(0, m - 1, n)); p = dict(p)
    for s in 'LR': f = p['f' + s].copy(); f[:, 0] = f[:, 0] * reach + H('foot' + s)[0] * (1 - reach); p['f' + s] = f
    hz = p['hip'].copy(); hz[:, 2] = hz[:, 2].mean() + (hz[:, 2] - hz[:, 2].mean()) * up; p['hip'] = hz; p = add(p, hip=(0, 0, -low), body=pitch(lean) * yaw(tw), head=pitch(-lean * .85) * yaw(-tw * .8)); r = p['hR'] - p['hR'].mean(0); wm = p['chR'] * p['wR']; w0 = wm.as_rotvec().mean(0); sw = pitch(bladeswing * 60 * (-r[:, 0]))
    p['hR'] = V(*hR) + swingR * r; p['eR'] = np.broadcast_to(nrm(V(-.8, -.7, -.1)), (n, 3)); p = guard(p, 1, sh, face, tip, arm); p = blade(p, bl); p['wR'] = p['chR'].inv() * sw * p['chR'] * p['wR']
    # the body rolls over the standing leg: armour is heavy
    a = np.arange(n) / (n - 1) * 2 * np.pi; ph = np.arctan2((p['fL'][:, 0] * np.sin(a)).sum(), (p['fL'][:, 0] * np.cos(a)).sum()); p = add(p, body=roll(2.2 * np.sin(a - ph))); return p
@clip('walk', True)
def _(): p = gait(WL, 33, 1, .05, 6, 1.0, (.22, -.17, -.34), (.34, -.04, .94), (.37, .05, -.34), 12, -13, .22, 0, .30, .15); return p, dict(speed=stride(p))
@clip('walk2', True)
def _(): p = gait(WL, 35, 2, .075, 7, 1.05, (.10, -.17, -.38), (.96, .10, .16), (.44, .0, -.24), 2, -14, .18, -8, .30, .15); return p, dict(speed=stride(p))
@clip('run', True)
def _(): p = gait(JG, 28, 3, .03, -4, .60, (.10, -.18, -.36), (.86, .0, .50), (.41, .02, -.28), 6, -13, .28, -4, .40, .25); return p, dict(speed=stride(p))
@clip('run2', True)
def _(): p = gait(SP, 26, 4, .03, -9, .62, (.06, -.20, -.36), (.95, .08, .22), (.43, .0, -.24), 4, -13, .22, -10, .35, .2); return p, dict(speed=stride(p))

# ---------------------------------------------------------------- blows. All start and end in the stance; the hit is at 40 %
LEN = 40; HIT = 16
def ends(p, a=G1, b=G1, i=5, o=9): n = N(p); p = mix(p, hold(a, n), 1 - ramp(n, 0, i)); return mix(p, hold(b, n), ramp(n, n - 1 - o, n - 1))
def shield_out(p, w, face=6, **k): return guard(p, w, **k, face=face)
def lunge(a, b, n=LEN, hit=HIT, step=.09, back=None, hold_=5, g0=G1):
    """draw back (a), the whole body goes behind the point (b), the point stays a moment, back into the stance"""
    c = add(b, hip=(-.03, 0, .01), hR=(-.07, 0, -.02)); d = back or add(stance(low=.09, lean=7, tw=-8, hR=(-.02, -.16, -.36), bl=(.97, .1, .10)), hip=(.05, 0, 0), fL=(.08, 0, 0)); k = hit - HIT
    p = poses(n, (0, g0), (10 + k, a), (12 + k, add(a, hip=(.01, 0, -.01))), (hit, b), (hit + hold_, c), (hit + 14, d), (n - 1, G1)); f = p['fL'].copy(); f[:, 2] += step * bump(n, 11 + k, 13.5 + k, 14 + k, 16 + k) + .05 * bump(n, 24 + k, 28 + k, 28 + k, 33 + k); p['fL'] = f; return p
@clip('attack', hit=HIT / (LEN - 1))
def _():   # over the rim of the shield, point falls onto the enemy
    a = add(stance(low=.09, lean=-2, tw=-40, hR=(-.06, -.36, .04), bl=(.97, .07, .14), sh=(.42, .0, -.26), face=-6), hip=(-.09, -.02, 0)); b = add(stance(low=.15, lean=15, tw=26, hR=(.46, .04, .10), bl=(.95, .05, -.30), sh=(.24, .16, -.36), face=26), hip=(.20, .03, 0), hipturn=yaw(np.array([16.])), fL=(.20, 0, 0)); return lunge(a, b), {}
@clip('attack2', hit=HIT / (LEN - 1))
def _():   # from below, point rises under the shield of the enemy
    a = add(stance(low=.20, lean=8, tw=-32, hR=(-.24, -.16, -.40), bl=(.97, .12, .06), sh=(.40, .0, -.26), face=-6), hip=(-.10, -.02, 0)); b = add(stance(low=.12, lean=3, tw=26, hR=(.44, .04, -.20), bl=(.92, .05, .38), sh=(.24, .16, -.38), face=28), hip=(.20, .03, 0), hipturn=yaw(np.array([16.])), fL=(.18, 0, 0)); return lunge(a, b), {}
@clip('attack4', hit=HIT / (LEN - 1))
def _():   # short quick stab from behind the shield, the shield hardly moves
    a = stance(low=.13, long=.40, wide=.09, lean=6, tw=-34, hR=(-.16, -.16, -.32), bl=(.97, .16, .04), sh=(.45, .0, -.22), face=-4, tip=-15); b = add(stance(low=.14, long=.50, wide=.09, lean=11, tw=8, hR=(.44, -.02, -.22), bl=(.98, .10, .02), sh=(.36, .10, -.28), face=12, tip=-13), hip=(.10, .01, 0)); c = add(b, hR=(-.05, 0, 0))
    return poses(LEN, (0, G1), (10, a), (12, a), (HIT, b), (19, c), (27, stance(low=.13, long=.46, wide=.09, lean=7, tw=-22, hR=(.0, -.17, -.38), bl=(.97, .12, .03), sh=(.45, .0, -.23), face=-2, tip=-15)), (39, G1)), {}
@clip('attack3', hit=HIT / (LEN - 1))
def _():   # the long lunge, everything behind the point
    a = add(stance(low=.12, lean=0, tw=-36, hR=(-.26, -.12, -.24), bl=(.98, .12, .04), sh=(.42, -.0, -.28), face=-4), hip=(-.12, -.02, 0)); b = add(stance(low=.19, lean=13, tw=34, hR=(.48, .06, -.14), bl=(.99, .06, -.04), sh=(.22, .18, -.38), face=34), hip=(.28, .03, 0), hipturn=yaw(np.array([18.])), fL=(.28, 0, 0)); return lunge(a, b), {}
@clip('attack5', hit=HIT / (LEN - 1))
def _():   # shield bash: the shoulder behind the shield, the sword stays back
    a = add(stance(low=.12, long=.10, lean=6, tw=34, hR=(.0, -.20, -.34), bl=(.70, -.20, .60), sh=(.24, .02, -.24), face=14, tip=-6), hip=(-.12, 0, 0), fL=(-.10, 0, 0)); b = add(stance(low=.10, long=.30, lean=16, tw=-34, hR=(-.06, -.22, -.34), bl=(.60, -.30, .74), sh=(.54, .02, -.04), face=-4, tip=-10), hip=(.24, .02, 0), fL=(.20, 0, 0)); c = add(b, hip=(-.04, 0, -.02), hL=(-.07, 0, -.03), shield=pitch(np.array([-10.]))); d = add(stance(low=.08, long=.24, lean=9, tw=-6, hR=(.10, -.16, -.38), bl=(.94, .06, .2)), hip=(.05, 0, 0), fL=(.06, 0, 0))
    p = poses(LEN, (0, G1), (10, a), (12, add(a, hip=(.01, 0, -.01))), (HIT, b), (19, c), (22, c), (30, d), (39, G1)); f = p['fL'].copy(); f[:, 2] += .10 * bump(LEN, 11, 13.5, 14, 16) + .05 * bump(LEN, 24, 28, 28, 33); p['fL'] = f; return p, {}
@clip('attack6', hit=HIT / (LEN + 5))
def _():   # heavy thrust from above: rears up, knee first, drives the spear down
    n = LEN + 6; a = add(stance(low=.0, lean=-9, tw=-44, hR=(.0, -.38, .12), bl=(.96, .08, .02), sh=(.40, .08, -.18), face=0, tip=-20), hip=(-.10, 0, .02), fL=(-.04, 0, .16)); b = add(stance(low=.20, lean=20, tw=30, hR=(.45, .06, .02), bl=(.86, .04, -.50), sh=(.22, .20, -.36), face=34), hip=(.26, .03, 0), hipturn=yaw(np.array([16.])), fL=(.26, 0, 0)); return lunge(a, b, n, HIT + 2, .04, hold_=7), dict(hit=(HIT + 2) / (n - 1))

# ---------------------------------------------------------------- being hit
def recoil(n, peak, f=2.6, z=.35): t = (np.arange(n)) / FPS; w = 2 * np.pi * f; x = np.exp(-z * w * t) * np.sin(w * np.sqrt(1 - z * z) * t); x *= 1 - ramp(n, n - 5, n - 1); return peak * x / np.abs(x).max()
@clip('hit1')
def _(): n = 12; r = recoil(n, 1.35); return add(hold(G1, n), hip=np.stack([-.035 * r, .01 * r, -.015 * np.abs(r)], 1), body=pitch(-7 * r) * yaw(-9 * r), head=pitch(6 * r) * yaw(-7 * r), hR=np.stack([-.03 * r, -.03 * r, .05 * r], 1), hL=np.stack([-.05 * r, .03 * r, -.02 * r], 1)), {}
@clip('hit2')
def _(): n = 12; r = recoil(n, 1.35); return add(hold(G1, n), hip=np.stack([-.02 * r, -.02 * r, -.03 * np.abs(r)], 1), body=pitch(8 * r) * yaw(11 * r) * roll(5 * r), head=pitch(7 * r) * roll(8 * r), hR=np.stack([.02 * r, -.05 * r, -.02 * r], 1), hL=np.stack([-.04 * r, .05 * r, .03 * r], 1)), {}
@clip('hithard')
def _():   # thrown back, steps out behind, finds the stance again
    n = 24; p = warp(SB, n, (0, 0), (4, 5), (9, 9), (23, 31)); k = bump(n, 0, 4, 9, 21); p = add(p, hip=np.stack([-.16 * k, 0 * k, -.07 * k], 1), body=pitch(-12 * k) * yaw(-10 * k), head=pitch(10 * bump(n, 2, 6, 10, 18))); f = p['fR'].copy(); f[:, 0] -= .20 * bump(n, 1, 6, 13, 21); f[:, 2] += .07 * bump(n, 1, 3.5, 3.5, 6) + .06 * bump(n, 13, 17, 17, 21); p['fR'] = f; p = guard(p, 1 - .7 * k, (.36, 0, -.34)); p = blade(add(p, hR=np.stack([.02 * k, -.16 * k, -.12 * k], 1)), nrm(V(.93, -.25, .27)), w=k); return ends(p, i=3, o=8), {}
@clip('block1')
def _():   # catches the blow high with the shield, knees give
    n = 14; b = stance(low=.13, lean=10, tw=10, hR=(.06, -.18, -.36), bl=(.94, .06, .30), sh=(.40, -.08, -.10), face=0, tip=-14); r = recoil(n, 1., 3.2); k = np.maximum(ramp(n, 0, 2), 0) * (1 - ramp(n, 7, 13)); p = mix(hold(G1, n), hold(b, n), k); return add(p, hip=np.stack([-.05 * r, 0 * r, -.03 * np.abs(r)], 1), body=pitch(-5 * r), hL=np.stack([-.10 * r, 0 * r, -.03 * r], 1), shield=pitch(-9 * r)), {}
@clip('block2')
def _():   # low blow, turns the shield side in and shoves it off
    n = 14; b = stance(low=.11, lean=14, tw=-16, hR=(.04, -.18, -.36), bl=(.94, .10, .28), sh=(.40, -.02, -.46), face=-14, tip=6); r = recoil(n, 1., 3.2); k = ramp(n, 0, 2) * (1 - ramp(n, 8, 13)); p = mix(hold(G1, n), hold(b, n), k); return add(p, hip=np.stack([-.04 * r + .03 * bump(n, 5, 8, 9, 13), .02 * r, 0 * r], 1), hL=np.stack([-.08 * r + .06 * bump(n, 4, 7, 8, 12), 0 * r, 0 * r], 1), shield=yaw(12 * r) * roll(5 * r)), {}

# ---------------------------------------------------------------- dying
def lay(p, f, face=0, tip=-80, w=None): return p
@clip('death', land=23 / FPS)
def _():   # hit in the chest, flies back, bounces, lies with open arms
    n = 45; p = warp(KO, n, (0, .0), (3, 1.2), (12, 7.5), (16, 9.6), (22, 12.5), (30, 17), (38, 22), (44, 25)); x = p['hip'].copy(); d = curve(n, (0, 0), (6, -.05), (16, -.30), (44, -.42)); s = p['hip'][:, 0] - p['hip'][0, 0]; 
    for k in ('hip', 'fL', 'fR'): q = p[k].copy(); q[:, 0] += d - s * 0; p[k] = q
    w = ramp(n, 15, 25); q = dict(p); q['hR'] = np.broadcast_to(V(-.06, -.44, -.16), (n, 3)); q['eR'] = np.broadcast_to(nrm(V(-.2, -.5, -1)), (n, 3)); q['hL'] = np.broadcast_to(V(-.02, .40, -.22), (n, 3)); q['eL'] = np.broadcast_to(nrm(V(-.2, .6, -1)), (n, 3)); q['wL'] = yaw(np.full(n, 14.)); p = mix(p, q, w, ('hR', 'eR', 'hL', 'eL', 'wL')); p = blade(p, (.35, -.93, .0), (.0, 0, -1.), w)
    return mix(p, hold(G1, n), 1 - ramp(n, 0, 5)), {}
@clip('death2', land=27 / FPS)
def _():   # knees give way, falls on the face
    n = 48; hz = H('hips')[2]; a = add(stance(low=.12, lean=16, tw=8, hR=(.02, -.14, -.40), bl=(.6, -.3, -.6), sh=(.24, .06, -.44), face=30), hip=(-.04, 0, 0), head=pitch(np.array([18.])))
    def kneel(x, low, lean, hip=0., hd=0.): p = stance(low=0, lean=0, hR=(.06, -.16, -.44), bl=(.55, -.55, -.62), sh=(.16, .16, -.46), face=50, tip=10); p = dict(p); p['hip'] = V(x, 0, low - hz)[None]; p['hipR'] = pitch(np.array([hip + 0.])); p['spR'] = pitch(np.array([lean * .6 + hip * .4])); p['chR'] = pitch(np.array([lean])) * yaw(np.array([6.])); p['hdR'] = pitch(np.array([lean + hd])); p = guard(p, 1, (.16, .16, -.46), 50, 10); p = blade(p, (.6, -.5, -.6)); return p
    def foot(p, L, R_, tl, tr): p = dict(p); p['fL'] = V(*L)[None]; p['fR'] = V(*R_)[None]; p['tL'] = pitch(np.array([tl])); p['tR'] = pitch(np.array([tr])); p['kL'] = p['kR'] = V(1., 0, -.25)[None]; return p
    k1 = foot(kneel(.04, .60, 14, 4, 16), (-.33, .24, .20), (-.40, -.24, .20), 62., 62.); k2 = foot(kneel(.10, .56, 34, 22, 20), (-.35, .24, .20), (-.42, -.24, .20), 66., 66.)
    def flat(x, low, lean, hd, up): p = foot(kneel(x, low, lean, lean - 4, hd), (x - .86, .26, .13), (x - .90, -.22, .13), 146., 140.); p = dict(p); p['hR'] = V(-.12, -.34, .22)[None]; p['eR'] = nrm(V(.1, -1, .1))[None]; p['hL'] = V(.02 - up, .30, .02)[None]; p['eL'] = nrm(V(-.1, 1., .1))[None]; p['kL'] = p['kR'] = V(.3, 0, -1.)[None]; p['wL'] = p['chR'].inv() * Ro.from_euler('zy', [[70., 74.]], degrees=True); return blade(p, (.72, -.68, -.03), (0, 0, -1.))
    f1 = flat(.30, .34, 76, 6, 0); f2 = flat(.36, .27, 96, -22, 0); f3 = flat(.36, .30, 91, -12, .02); f4 = flat(.36, .26, 97, -20, 0)
    return poses(n, (0, G1), (5, a), (14, k1), (19, k2), (24, f1), (27, f2), (30, f3), (34, f4), (47, f4)), dict(ragdoll=1)
@clip('death3', land=30 / FPS)
def _():   # struck, turns half round, drops to the knee and over backwards
    n = 56; p = warp(D1, n, (0, 0), (8, 7), (16, 20), (22, 26.5), (30, 36), (36, 42), (55, 60)); t = curve(n, (0, 0), (5, -14), (20, -72), (30, -80), (55, -80)); Y = yaw(t); q = dict(p)
    for k in ('hipR', 'spR', 'chR', 'hdR', 'tL', 'tR'): q[k] = Y * p[k]
    d = V(.0, 0, 0)
    for k in ('hip', 'fL', 'fR'): b = V(H('hips')[0], 0, 0) if k == 'hip' else V(0, 0, 0); q[k] = Y.apply(p[k] + b) - b
    for k in ('kL', 'kR'): q[k] = Y.apply(p[k])
    s = q['hip'][-1].copy(); s[2] = 0; w = ramp(n, 8, 32)[:, None] * s * .45
    for k in ('hip', 'fL', 'fR'): q[k] = q[k] - w
    q = add(q, hR=np.stack([0 * t, -.10 * bump(n, 2, 8, 14, 24), .12 * bump(n, 2, 8, 14, 24)], 1)); return mix(q, hold(G1, n), 1 - ramp(n, 0, 5)), {}

# ---------------------------------------------------------------- winning
@clip('victory', True)
def _():   # sword thrown up three times, shield wide, shouting
    n = 97; u = add(stance(low=-.205, feet=FE, lean=-12, tw=8, hR=(.14, -.10, .30), bl=(.10, .04, 1), sh=(.30, .30, -.02), face=34, tip=-24), head=pitch(np.array([-14.]))); d = stance(low=-.10, feet=FE, lean=8, tw=-4, hR=(.22, -.16, -.16), bl=(.05, .05, 1), sh=(.26, .16, -.32), face=34); r = stance(low=-.18, feet=FE, lean=0, hR=(.22, -.16, -.24), bl=(.1, .04, 1), sh=(.28, .12, -.36), face=28)
    p = poses(n, (0, r), (8, d), (14, u), (22, u), (30, d), (36, u), (44, u), (52, d), (58, u), (76, u), (88, r), (96, r)); b = breathe(r, n, 9, 4, .8); return add(p, hip=b['hip'] - r['hip'], hR=b['hR'] - r['hR'], hL=b['hL'] - r['hL']), {}
@clip('victory2', True)
def _():   # beats the sword against the shield
    n = 81; a = stance(low=-.17, feet=FE, lean=2, tw=6, hR=(.34, .02, -.20), bl=(.25, .30, .92), sh=(.36, -.08, -.22), face=-12, tip=-8); h = add(stance(low=-.12, feet=FE, lean=10, tw=16, hR=(.36, .10, -.22), bl=(.35, .62, .70), sh=(.36, -.10, -.22), face=-16, tip=-4), hL=(.0, 0, 0)); k = [(0, a)]
    for i in range(4): k += [(i * 20 + 5, add(a, hR=(-.05, -.08, .08), hip=(-.02, 0, .02))), (i * 20 + 9, h), (i * 20 + 13, add(h, hR=(-.02, -.04, .05))), (i * 20 + 20, a)]
    return add(poses(n, *k), head=pitch(-8 * bump(n, 0, 6, 74, 80))), {}

# ---------------------------------------------------------------- the great flood
def strides(p, k): n = N(p); return cat(*[cut(p, 0, n - 1)] * k, cut(p, 0, 1))
@clip('awe', True)
def _():   # forgets the fight: sword and shield sink, he stares up at the wall of water, breath goes fast, weight drifts back
    n = 91; a = add(stance(low=-.175, lean=-10, tw=10, hR=(.22, -.20, -.36), bl=(.42, -.16, .90), sh=(.22, .20, -.44), face=34, tip=-8, feet=((.13, .15, 12), (-.16, -.17, -26))), head=pitch(np.array([-30.]))); p = breathe(a, n, 41, 4, .8); b = np.sin(np.arange(n) / (n - 1) * 8 * np.pi); k = bump(n, 30, 48, 58, 80); return add(p, hip=np.stack([-.045 * k, 0 * k, .008 * b], 1), body=pitch(-2.2 * b - 4 * k), head=pitch(-5 * k) * yaw(6 * k), hR=np.stack([.02 * k, 0 * k, .012 * b], 1)), {}
@clip('panic', True)
def _():   # runs for his life, no guard left, arms flung about; every third stride he looks back over the shoulder
    p = gait(SP, 22, 5, .02, 11, .80, (.10, -.24, -.30), (.70, -.20, .66), (.28, .20, -.26), 38, -8, .9, 0, 1.25, .8, 1.); v = stride(p); p = strides(p, 3); n = N(p); k = bump(n, 17, 27, 36, 48); u = np.arange(n) / (n - 1) * 6 * np.pi
    p = add(p, body=yaw(-24 * k) * roll(4 * np.sin(u)), head=yaw(-46 * k) * pitch(-10 * k), hL=np.stack([.05 * np.sin(u), 0 * u, .10 * np.sin(u + 1)], 1), hR=np.stack([0 * u, -.05 * np.sin(u), .12 * np.sin(u + 4)], 1)); return p, dict(speed=v)
@clip('brace', True)
def _():   # makes himself small behind the shield, digs in, trembles, one glance over the rim
    n = 61; a = add(stance(low=.30, long=.62, wide=.09, lean=17, tw=-8, hR=(.04, -.22, -.40), bl=(.95, .0, .22), sh=(.34, -.17, .13), face=-3, tip=12), head=pitch(np.array([16.]))); p = breathe(a, n, 43, 3, .5); k = bump(n, 26, 32, 38, 46); t = lambda x, i: tremble(n, x, i); return add(p, hip=np.stack([t(.004, 1), t(.004, 2), .015 * k], 1), body=pitch(t(.6, 3)), head=pitch(-14 * k), hL=np.stack([0 * k, t(.005, 4), t(.006, 5) - .03 * k], 1), hR=np.stack([t(.005, 6), 0 * k, t(.005, 7)], 1)), {}
def loose(n, seed):
    """limp body in the water: arms and legs drift behind the turning trunk"""
    p = dict(hold(stance(low=-.10, lean=10, feet=FE), n)); u = np.arange(n) / (n - 1) * 2 * np.pi; w = lambda a, i, k=1: a * np.sin(k * u + seed * 1.7 + i); c = lambda *a: np.stack([np.broadcast_to(np.asarray(x, float), n) for x in a], 1)
    p['hL'] = c(.14 + w(.20, 0), .34 + w(.12, 1), .02 + w(.34, 2)); p['eL'] = nrm(c(-.5, .8, w(.5, 1) - .2)); p['hR'] = c(.10 + w(.22, 3.4), -.36 + w(.10, 4), .06 + w(.32, 5)); p['eR'] = nrm(c(-.5, -.8, w(.5, 4) - .2)); p['wR'] = p['wR'] * pitch(w(35, 2)) * yaw(w(25, 3)); p['wL'] = p['wL'] * yaw(40 + w(20, 1)) * pitch(w(25, 2))
    p['fL'] = c(.12 + w(.30, 1), .20 + w(.06, 2), .28 + w(.14, 3)); p['fR'] = c(-.10 + w(.30, 4.2), -.20 + w(.06, 0), .32 + w(.14, 6)); p['kL'] = nrm(c(1, .25, .1)); p['kR'] = nrm(c(1, -.25, .1)); p['tL'] = pitch(35 + w(20, 1)); p['tR'] = pitch(35 + w(20, 4)); return add(p, body=pitch(w(20, 0)) * yaw(w(16, 2)) * roll(w(10, 3)), head=pitch(w(24, 5)) * roll(w(18, 1)))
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
    z = lowest(R, T, ~np.isin(_dom, (I('itemL'), I('itemR'), I('skirtF'), I('skirtB')) + ((I('thighL'), I('thighR'), I('shinL'), I('shinR')) if name == 'death2' else ()))); top = .05 if name[:3] == 'run' else .012; want = np.clip(z, .004, top); d = want - z
    if not name.startswith('run'): d = gf(d, .7, mode='wrap' if loop else 'nearest')
    if loop: d[-1] = d[0]
    T = T.copy(); T[..., 1] += d[:, None]; its = [lowest(R, T, _dom == I(k)).min() for k in ('itemL', 'itemR')]; print(f'{name:9s} body {z.min():+.3f}..{z.max():+.3f}  moved {d.min():+.3f}..{d.max():+.3f}  shield {its[0]:+.2f} sword {its[1]:+.2f}'); return T
def items(name, R, T, loop):
    """shield and sword touch the floor instead of cutting it: turned up around the fist, with both hand joints"""
    from scipy.ndimage import gaussian_filter1d as gf
    for s in 'LR':
        sel = _dom == I('item' + s); v, j, w = _V[sel], _J[sel], _W[sel]; h = np.array(H('hand' + s))[[1, 2, 0]]; js = [I('hand' + s), I('item' + s)]; worst = 9; rv = np.zeros((len(R), 3))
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
            print(f'   {name}: {"shield" if s == "L" else "sword"} turned up to {np.degrees(np.linalg.norm(rs, axis=1).max()):.0f} deg, now lowest {lowest(R, T, sel).min():+.3f}')
if __name__ == '__main__':
    want = sys.argv[1:] or list(C); G2K = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(out, exist_ok=True); js = dict(fps=FPS, joints=len(NAMES), names=NAMES, clips=[]); data = []; at_ = 0
    for name in C:
        if name not in want: continue
        fn, loop, meta = C[name]; p, m = fn(); m = {**meta, **m}; p = upright(p) if name.startswith(('attack', 'walk2', 'run')) else p; M = solve(p, loop, m.get('speed', 0) if name[:3] in ('run', 'pan') else m.get('speed', 0) * .6, 0. if name.startswith('death') else 1., not name.startswith('death') or True); assert np.isfinite(M).all(), name
        if name.startswith('swept'): M = tumble(M, name, 1., I('hips'), H('hips') + V(0, 0, .18))
        R = G2K @ M[..., :3] @ G2K.T; T = M[..., 3] @ G2K.T; T = T if name.startswith('swept') else ground('run' if name == 'panic' else name, R, T, loop); name.startswith('swept') or items(name, R, T, loop); data.append(np.concatenate([R, T[..., None]], -1).astype('<f4')); js['clips'].append(dict(name=name, start=at_, frames=len(M), loop=loop, **{k: round(float(v), 4) for k, v in m.items()})); at_ += len(M)
    np.concatenate(data).tofile(f'{out}/tide.bin'); json.dump(js, open(f'{out}/tide.json', 'w'), indent=1); print(at_, 'pictures', at_ / FPS, 's'); print([(c['name'], c['frames'], c.get('speed'), c.get('hit')) for c in js['clips']])
