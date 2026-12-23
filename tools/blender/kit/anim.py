"""kit.anim: procedural key-frame animation.  Controls (channels) per key, everything relative to the body size, so that one library fits all bodies.

Channels (defaults in DEF):  directions are (out, fwd, up): out = away from the body on that side, fwd = where the figure looks.
 hips (x left, fwd, up) offset in units of the leg length · hipr / spine / chest / neck / head / clavR / clavL = (pitch forward+, roll to its left+, yaw to its left+) in degrees
 footR, footL = ankle offset (out, fwd, up) from the bind pose in leg lengths · fpR, fpL = foot (pitch toe-down+, yaw out+) · toeR/toeL = toe bend
 kneeR, kneeL = knee direction (out, fwd)
 handR, handL = grip position relative to the shoulder, in arm lengths, chest space · wdR, wdL = direction the held thing points · elR, elL = where the elbow points
 prR, prL = extra roll of the hand around the handle (deg) · second = 0..1 the left hand holds the right hand's weapon at `grip2` arm lengths along it (negative = below)
 Extra bones: 'bone:<name>' = (pitch, roll, yaw) degrees."""
import numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from .core import *

DEF = dict(hips=(0, 0, 0), hipr=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), clavR=(0, 0, 0), clavL=(0, 0, 0), footR=(0, 0, 0), footL=(0, 0, 0), fpR=(0, 0), fpL=(0, 0), toeR=(0,), toeL=(0,), kneeR=(.15, 1), kneeL=(.15, 1),
           handR=(.35, .25, -.80), handL=(.35, .25, -.80), wdR=(0, 1, 0), wdL=(0, 1, 0), elR=(.6, -.6, -.6), elL=(.6, -.6, -.6), prR=(0,), prL=(0,), second=(0,), grip2=(-.6,), look=(1,))
class Clip:
    def __init__(s, Q, T, fps=30, speed=0., world=None): s.Q, s.T, s.fps, s.speed, s.world = Q, T, fps, speed, world

def q_from(R):
    "3x3 (n,3,3) -> xyzw"
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(R).as_quat()
def slerpdir(a, b, t): return unit(a * (1 - t) + b * t)

def track(keys, dur, fps=30, loop=False, lag=None, linear=()):
    """keys: {time: {channel: value}} (missing channels keep their last value) -> dict channel -> (frames, k).
    lag: {channel: seconds} shifts a channel later (overlapping action)."""
    ts = sorted(keys); n = int(round(dur * fps)) + 1; t = np.arange(n) / fps; out = {}; ch = set(DEF) | {c for k in keys.values() for c in k}
    for c in ch:
        T, V = [], []
        for x in ts:
            if c in keys[x]: T.append(x); V.append(np.atleast_1d(np.asarray(keys[x][c], float)))
        if not T: out[c] = np.tile(np.atleast_1d(np.asarray(DEF.get(c, (0, 0, 0)), float)), (n, 1)); continue
        V = np.array(V); T = np.array(T, float); q = t - (lag or {}).get(c, 0.)
        if len(T) == 1: out[c] = np.tile(V, (n, 1)); continue
        if loop:
            if T[-1] < dur - 1e-6: T = np.r_[T, T[0] + dur]; V = np.r_[V, V[:1]]
            T3 = np.r_[T[:-1] - dur, T[:-1], T[:-1] + dur, T[-1] + dur]; V3 = np.r_[V[:-1], V[:-1], V[:-1], V[-1:]]; o = np.argsort(T3); T3, ix = np.unique(T3[o], return_index=True); V3 = V3[o][ix]; f = PchipInterpolator(T3, V3) if c not in linear else CubicSpline(T3, V3); out[c] = f(np.mod(q, dur))
        else: out[c] = PchipInterpolator(T, V)(np.clip(q, T[0], T[-1]))
    return out

class Solver:
    def __init__(s, c, hands=True): s.c = c; s.r = c.rig; s.b = c.body; s.idx = {n: i for i, n in enumerate(s.r.names)}
    def arm_axes(s, S): return np.stack([A(1 if S == 'L' else -1, 0, 0), FRONT, Z], 1)
    def pose(s, ch, f):
        "world rotation per bone + hips offset for frame f"
        r, b = s.r, s.b; J = b.J; W = {}; P = {}; E = lambda n: euler(ch[n][f][0], ch[n][f][1], ch[n][f][2]); leg = np.linalg.norm(J['thigh.L'] - J['knee.L']) + np.linalg.norm(J['knee.L'] - J['ankle.L']); hp = ch['hips'][f]
        W['hips'] = E('hipr'); off = A(hp[0], -hp[1], hp[2]) * leg; P['hips'] = r.pos['hips'] + off
        def put(n, R): W[n] = R; p = r.parent[n]; P[n] = P[p] + W[p] @ (r.pos[n] - r.pos[p])
        put('spine', W['hips'] @ E('spine')); put('chest', W['spine'] @ E('chest')); k = ch['look'][f][0]
        put('neck', _toward(W['chest'], k * .5) @ E('neck')); put('head', _toward(W['chest'], k) @ E('head'))
        for n in ('jaw',):
            if n in s.idx: put(n, W['head'] @ (E('bone:jaw') if 'bone:jaw' in ch else np.eye(3)))
        for S in 'LR':
            sx = 1 if S == 'L' else -1; e = ch['clav' + S][f]; put('clav.' + S, W['chest'] @ euler(e[0], e[1] * sx, e[2] * sx)); put('arm.' + S, W['clav.' + S])
            # legs
            an0 = r.pos['foot.' + S]; o = ch['foot' + S][f]; tgt = an0 + A(o[0] * sx, -o[1], o[2]) * leg; put('thigh.' + S, W['hips']); hipj = P['thigh.' + S]; fp = ch['fp' + S][f]; Rf = rot(Z, fp[1] * sx) @ rot(X, fp[0]); kd = ch['knee' + S][f]; pole = unit(A(kd[0] * sx, -kd[1], 0)); pole = W['hips'] @ rot(X, -np.degrees(np.arcsin(np.clip(W['hips'][2, 1], -1, 1))) * 0) @ pole
            Ra, Rb = _ik(r.pos['thigh.' + S], r.pos['shin.' + S], an0, hipj, tgt, pole, FRONT); W['thigh.' + S] = Ra; put('shin.' + S, Rb); put('foot.' + S, Rf); put('toe.' + S, Rf @ rot(X, -ch['toe' + S][f][0]))
        arm = np.linalg.norm(J['shoulder.L'] - J['elbow.L']) + np.linalg.norm(J['elbow.L'] - J['wrist.L']); grip = {}
        for S in 'RL':
            Ax = s.arm_axes(S); C = W['chest'] @ Ax; h = ch['hand' + S][f]; sh = P['arm.' + S]; g = P['chest'] + W['chest'] @ (r.pos['arm.' + S] - r.pos['chest']) + C @ h * arm; wd = C @ unit(ch['wd' + S][f]); sec = ch['second'][f][0] if S == 'L' else 0
            if sec > 0: g2 = grip['R'][0] + grip['R'][1] * ch['grip2'][f][0] * arm; g = g * (1 - sec) + g2 * sec; wd = unit(wd * (1 - sec) + grip['R'][1] * sec)
            c0, d0, p0, g0 = b.hand_frame(S); B = np.stack([d0, p0, g0], 1); wr0 = r.pos['hand.' + S]; el = C @ unit(ch['el' + S][f]); fd = unit(g - sh)
            for _ in range(4):
                d1 = unit(fd - wd * (fd @ wd)); 
                if ch['pr' + S][f][0]: d1 = rot(wd, ch['pr' + S][f][0]) @ d1
                Rh = np.stack([d1, np.cross(wd, d1) * np.sign(np.linalg.det(np.stack([d0, np.cross(g0, d0), g0], 1))) * (np.sign(p0 @ np.cross(g0, d0))), wd], 1) @ B.T; w = g - Rh @ (c0 - wr0); Ra, Rb = _ik(r.pos['arm.' + S], r.pos['fore.' + S], wr0, sh, w, el, None); e_ = sh + Ra @ (r.pos['fore.' + S] - r.pos['arm.' + S]); fd = unit(w - e_)
            W['arm.' + S] = Ra; put('fore.' + S, _twist(Rb, Rh, unit(wr0 - r.pos['fore.' + S]), .45)); put('hand.' + S, Rh); grip[S] = (g, wd)
        for n in r.names:
            if n in W or n.startswith('m_'): continue
            if any(n in q['bones'] for q in r.chains.values()): continue
            if r.parent[n] is None: W[n] = E('bone:' + n) if 'bone:' + n in ch else np.eye(3); P[n] = r.pos[n] + 0.; continue
            if n == 'head2': put(n, _toward(W['chest'], k) @ (E('head') if 'bone:head2' not in ch else E('bone:head2'))); continue
            put(n, W[r.parent[n]] @ (E('bone:' + n) if 'bone:' + n in ch else np.eye(3)))
        return W, P
    def solve(s, ch, fps=30, loop=False, speed=0., wind=0., ground=True, settle=False):
        r = s.r; n = len(next(iter(ch.values()))); fr = [s.pose(ch, f) for f in range(n)]
        if settle: _settle(s, fr)
        _chains(s, fr, fps, loop, wind); nb = len(r.names); Q = np.zeros((n, nb, 4)); 
        for i, b in enumerate(r.names): p = r.parent[b]; L = np.array([(W[p].T @ W[b]) if p else W[b] for W, _ in fr]); Q[:, i] = q_from(L)
        T = {'hips': np.array([P['hips'] - r.pos['hips'] for _, P in fr])}
        if loop: Q[-1] = Q[0] * np.sign((Q[-1] * Q[0]).sum(-1, keepdims=True) + 1e-12); T['hips'][-1] = T['hips'][0]
        w = (np.array([[W[b] for b in r.names] for W, _ in fr]), np.array([[P[b] for b in r.names] for _, P in fr])); return Clip(Q, T, fps, speed, w)

def _toward(R, k):
    "head keeps looking forward: removes the share k of the chest rotation"
    if k == 0: return R
    from scipy.spatial.transform import Rotation; v = Rotation.from_matrix(R).as_rotvec(); return Rotation.from_rotvec(v * (1 - k * .85)).as_matrix()
def _arc(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b
    if c < -.9999: return rot(np.cross(a, X) if abs(a[0]) < .9 else np.cross(a, Y), 180)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def _basis(d, p): d = unit(d); p = p - d * (p @ d); p = unit(p); return np.stack([d, p, np.cross(d, p)], 1)
def _ik(a0, b0, c0, a, c, pole, bindpole):
    "two bone IK: bind joints a0 b0 c0, now root a, goal c, bending toward pole -> world rotations"
    l1, l2 = np.linalg.norm(b0 - a0), np.linalg.norm(c0 - b0); d = c - a; L = np.linalg.norm(d); u = d / max(L, 1e-9); L = np.clip(L, abs(l1 - l2) + .01, (l1 + l2) * .9985); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = pole - u * (pole @ u); p = unit(p) if np.linalg.norm(p) > 1e-5 else unit(np.cross(u, X)); e = a + u * x + p * h; c1 = a + u * L
    d0 = unit(c0 - a0); bp = (b0 - a0) - d0 * ((b0 - a0) @ d0); bp = bp if np.linalg.norm(bp) > .012 or bindpole is None else np.asarray(bindpole, float); return _basis(e - a, p) @ _basis(b0 - a0, bp).T, _basis(c1 - e, p) @ _basis(c0 - b0, bp).T
def _twist(Rf, Rh, ax0, k):
    "share of the hand's twist goes into the forearm"
    R = Rf.T @ Rh; from scipy.spatial.transform import Rotation; q = Rotation.from_matrix(R).as_quat(); t = np.r_[ax0 * (q[:3] @ ax0), q[3]]; n = np.linalg.norm(t)
    if n < 1e-6: return Rf
    v = Rotation.from_quat(t / n).as_rotvec(); a = np.linalg.norm(v); return Rf @ Rotation.from_rotvec(v * k * min(1, 1.6 / max(a, 1e-6))).as_matrix()
def _settle(s, fr):
    "no body vertex below the floor (deaths): lifts the hips"
    c = s.c; body = np.array([not p.held for p in c.parts])[c.part_v]; V = c.lo.V[body][::3]; J, WW = c.WJ[body][::3], c.WW[body][::3]; low = []
    for W, P in fr: low.append(_skin(s.r, W, P, V, J, WW)[:, 2].min())
    low = np.minimum(np.array(low), 0); low = np.minimum(low, __import__('scipy.ndimage', fromlist=['x']).gaussian_filter1d(low, 1.5))
    for (W, P), l in zip(fr, low):
        for k in P: P[k] = P[k] + A(0, 0, -l)
def _skin(r, W, P, V, J, WW):
    ch = {b for q in r.chains.values() for b in q['bones']}; R = np.zeros((len(r.names), 3, 3)); T = np.zeros((len(r.names), 3))
    for i, b in enumerate(r.names):
        k = b
        while k not in W: k = r.parent[k]
        R[i] = W[k]; T[i] = P[k] - W[k] @ r.pos[k]
    return np.einsum('ij,ijkl,il->ik', WW, R[J], V) + np.einsum('ij,ijk->ik', WW, T[J])
def skin(c, clip, f):
    "posed LOD0 vertices of frame f"
    R, P = clip.world[0][f], clip.world[1][f]; pos = np.array([c.rig.pos[n] for n in c.rig.names]); T = P - np.einsum('ijk,ik->ij', R, pos); return np.einsum('ij,ijkl,il->ik', c.WW, R[c.WJ], c.lo.V) + np.einsum('ij,ijk->ik', c.WW, T[c.WJ])
def _chains(s, fr, fps, loop, wind):
    "Verlet simulation of the secondary chains with capsule collision"
    r = s.r; n = len(fr); sub = 6; dt = 1 / fps / sub; caps = []
    if s.b is not None: H = s.b.H; l = s.b.p['leg']; caps = [(f'thigh.{S}', r.pos[f'thigh.{S}'], r.pos[f'shin.{S}'], .043 * H * l, .032 * H * l) for S in 'LR'] + [(f'shin.{S}', r.pos[f'shin.{S}'], r.pos[f'foot.{S}'], .034 * H * l, .025 * H * l) for S in 'LR'] + [('hips', r.pos['hips'] + A(0, 0, -.02), r.pos['spine'], .068 * H * s.b.p['hip'], .062 * H * s.b.p['hip']), ('spine', r.pos['spine'], r.pos['chest'], .066 * H, .070 * H), ('chest', r.pos['chest'], r.pos['neck'] - A(0, 0, .04), .075 * H, .06 * H)]
    def at(f, b, p):
        i = int(np.floor(f)); a = f - i; i0, i1 = (i % (n - 1), (i + 1) % (n - 1)) if loop else (min(max(i, 0), n - 1), min(max(i + 1, 0), n - 1)); q = lambda k: fr[k][1][b] + fr[k][0][b] @ (p - r.pos[b]); return q(i0) * (1 - a) + q(i1) * a
    for nm, q in r.chains.items():
        B = q['bones']; P0 = np.array(q['pts']); par = r.parent[B[0]]; L = np.linalg.norm(np.diff(P0, axis=0), axis=1); k = len(P0); laps = 3 if loop else 1; warm = 25; start = -warm if not loop else 0; x = np.array([at(0, par, p) for p in P0]); v = np.zeros_like(x); rec = {}; tot = (laps * (n - 1) + 1) if loop else n + warm
        for g in range(tot):
            f = g if loop else g - warm
            for u in range(sub):
                ff = f - 1 + (u + 1) / sub if (loop or f > 0) else 0; rest = np.array([at(ff, par, p) for p in P0]); 
                a = A(0, 0, -9.81 * q['gravity']) + A(0, wind * 6, 0) + (-v) * 1.2; v = (v + a * dt) * (1 - q['damp'] * .25); y = x + v * dt; y[0] = rest[0]; st = q['stiff'] ** 2
                # shape: follow the rest direction of the previous segment
                for i in range(1, k): 
                    y[i] += (rest[i] - y[i]) * (1 - (1 - st) ** (30 * dt * 4)) * (1. if i == 1 else .7)
                for _ in range(3):
                    if q['collide']:
                        for bn, c0, c1, r0, r1 in caps:
                            a_, b_ = at(ff, bn, c0), at(ff, bn, c1); d = b_ - a_; t = np.clip((y[1:] - a_) @ d / (d @ d), 0, 1); w = y[1:] - a_ - t[:, None] * d; R_ = r0 + (r1 - r0) * t + q['radius']; m = np.linalg.norm(w, axis=1); h = m < R_
                            if h.any():
                                sd = unit(rest[1:] - rest[:1].mean(0) * [1, 1, 0] * 0 - A(0, 0, 1) * rest[1:, 2:3]) if False else None; side_ = np.sign((P0[1] + P0[-1])[1]) or 1.; dirn = w.copy(); dirn[:, 1] = np.where(np.sign(dirn[:, 1]) != side_, side_ * .5 * np.abs(dirn[:, 1]) + side_ * .02, dirn[:, 1]); y[1:][h] = (a_ + t[:, None] * d + unit(dirn) * R_[:, None])[h]
                    for i in range(1, k): d = y[i] - y[i - 1]; y[i] = y[i - 1] + d * (L[i - 1] / max(np.linalg.norm(d), 1e-9))
                    y[1:, 2] = np.maximum(y[1:, 2], (s.c.quad.at[2] if getattr(s.c, 'quad', None) is not None else 0.) + q['radius'] * .4)      # floor under the hooves, not at the rider's bind pose feet
                v = (y - x) / dt; vm = np.linalg.norm(v, axis=1, keepdims=True); v = v * np.minimum(1, 9 / np.maximum(vm, 1e-9)); x = y
            if f >= 0: rec[f] = x.copy()
        for f in range(n):
            X_ = rec[f + (laps - 1) * (n - 1)] if loop else rec[f]
            if loop: e = f / (n - 1); X_ = X_ * 1. if f < n - 1 else rec[(laps - 1) * (n - 1)]
            W, P = fr[f]; R = W[par]
            for i, b in enumerate(B): R = _arc(R @ (P0[i + 1] - P0[i]), X_[i + 1] - X_[i]) @ R; W[b] = R; P[b] = X_[i]
