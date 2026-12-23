"""kit.rig: skeleton (all bones axis aligned with the world in the bind pose), automatic weights, secondary chains."""
import numpy as np
from .core import *
from scipy.spatial import cKDTree

class Rig:
    def __init__(s): s.names = []; s.parent = {}; s.pos = {}; s.tail = {}; s.chains = {}; s.rad = {}
    def add(s, n, parent, pos, tail=None, rad=.05): s.names.append(n); s.parent[n] = parent; s.pos[n] = np.asarray(pos, float); s.tail[n] = np.asarray(tail if tail is not None else s.pos[n] + A(0, 0, -.05), float); s.rad[n] = rad; return n
    def chain(s, name, parent, pts, stiff=.35, damp=.12, radius=.03, gravity=1., collide=True):
        """bones name1..nameN along points: driven by a small physics simulation in every clip (cloth, hair, tails).
        stiff 0 = rope, 1 = rigid; collide keeps it out of thighs/torso"""
        pts = [np.asarray(p, float) for p in pts]; ns = []
        for i in range(len(pts) - 1): ns.append(s.add(f'{name}{i+1}', parent if i == 0 else ns[-1], pts[i], pts[i + 1], radius))
        s.chains[name] = dict(bones=ns, pts=pts, stiff=stiff, damp=damp, radius=radius, gravity=gravity, collide=collide); return ns
    def chain_weights(s, V, name, root=None, root_len=.04):
        "weights along a chain by projection; the first root_len metres stay on the parent"
        c = s.chains[name]; P = np.array(c['pts']); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; best = np.full(len(V), 1e9); U = np.zeros(len(V))
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]; t = (V - P[i]) @ d / (d @ d); tc = np.clip(t, 0 if i else -9, 1 if i < len(P) - 2 else 9); dist = np.linalg.norm(V - P[i] - d * np.clip(tc, 0, 1)[:, None], axis=1); m = dist < best; best[m] = dist[m]; U[m] = (L[i] + tc * (L[i + 1] - L[i]))[m]
        n = len(c['bones']); mid = (L[:-1] + L[1:]) / 2; W = {}; par = s.parent[c['bones'][0]]; w0 = 1 - sstep(-root_len * .2, root_len, U); W[par] = w0; x = np.interp(U, mid, np.arange(n))
        for i, b in enumerate(c['bones']): W[b] = np.clip(1 - np.abs(x - i), 0, 1) * (1 - w0)
        return W
    # -------------------------------------------------------- automatic skin weights
    def sort(s):
        "parents first (needed after re-parenting)"
        out = []; todo = list(s.names)
        while todo:
            for n in list(todo):
                if s.parent[n] is None or s.parent[n] in out: out.append(n); todo.remove(n)
        s.names = out; return s
    def skin(s, m, blur=.045, bones=None):
        "nearest bone (distance / limb radius), then diffused along the surface over `blur` metres"
        use = bones or [b for b in s.names if s.rad[b] > 0 and not any(b in c['bones'] for c in s.chains.values())]; V = m.V; D = np.full((len(V), len(use)), 1e9)
        for j, b in enumerate(use):
            a, t = s.pos[b], s.tail[b]; d = t - a; u = np.clip((V - a) @ d / max(d @ d, 1e-9), 0, 1); D[:, j] = np.linalg.norm(V - a - u[:, None] * d, axis=1) / s.rad[b]
        W = np.zeros_like(D); W[np.arange(len(V)), D.argmin(1)] = 1
        # weld duplicates so that the diffusion crosses splits
        _, inv = np.unique(np.round(V / .0005).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1; F = inv[m.F]; w = np.zeros((n, len(use))); np.add.at(w, inv, W); w /= np.maximum(np.bincount(inv, minlength=n), 1)[:, None]
        e = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); el = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1); i, j = inv[e[:, 0]], inv[e[:, 1]]; from scipy import sparse
        k = np.exp(-(el / blur) ** 2 * .5) + .05; M = sparse.coo_matrix((np.r_[k, k], (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); dg = np.asarray(M.sum(1)).ravel(); M = sparse.diags(1 / np.maximum(dg, 1e-9)) @ M; it = int(np.clip((blur / np.median(el)) ** 2 * 3, 2, 60))
        for _ in range(it): w = .5 * w + .5 * (M @ w)
        w = w[inv]; return {b: w[:, j] for j, b in enumerate(use) if w[:, j].max() > .01}

def humanoid(b, props=('R', 'L')):
    "skeleton of a body.Body.  Bones: hips spine chest neck head, clav/arm/fore/hand/thigh/shin/foot/toe .L .R, prop.R, prop.L (grip centres)"
    r = Rig(); J = b.J; H = b.H; p = b.p; r.body = b; a, l = p['arm'], p['leg']
    r.add('hips', None, J['hips'], J['spine'], .075 * H * p['hip']); r.add('spine', 'hips', J['spine'], J['chest'], .070 * H * p['wa']); r.add('chest', 'spine', J['chest'], J['neck'], .085 * H * p['ch']**.5); r.add('neck', 'chest', J['neck'], J['head'], .038 * H * p['nk']); tw = getattr(b, 'twin', None)
    if tw: [r.add(n, 'neck', c, c + R @ (J['crown'] - J['head']) * k, .055 * H * p['hd']) for n, (sx, R, c, k) in zip(('head', 'head2'), tw)]
    else: r.add('head', 'neck', J['head'], J['crown'], .055 * H * p['hd'])
    for S in 'LR':
        r.add('clav.' + S, 'chest', J['clav.' + S] + (J['shoulder.' + S] - J['clav.' + S]) * .35, J['shoulder.' + S], .045 * H * a**.5); r.add('arm.' + S, 'clav.' + S, J['shoulder.' + S], J['elbow.' + S], .036 * H * a); r.add('fore.' + S, 'arm.' + S, J['elbow.' + S], J['wrist.' + S], .028 * H * a); r.add('hand.' + S, 'fore.' + S, J['wrist.' + S], J['fingers.' + S], .025 * H * p['hand'])
        r.add('thigh.' + S, 'hips', J['thigh.' + S], J['knee.' + S], .045 * H * l); r.add('shin.' + S, 'thigh.' + S, J['knee.' + S], J['ankle.' + S], .032 * H * l); r.add('foot.' + S, 'shin.' + S, J['ankle.' + S], J['ball.' + S], .025 * H * p['foot']); r.add('toe.' + S, 'foot.' + S, J['ball.' + S], J['toe.' + S], .02 * H * p['foot'])
    for S in props: c, d, q, g = b.hand_frame(S); r.add('prop.' + S, 'hand.' + S, c, c + g * .1, 0)
    return r
