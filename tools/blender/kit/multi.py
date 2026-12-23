"""kit.multi: several figures or machines in ONE unit (gun crew, engine with crew, chariot).
 C = Character('HU_Cannon', None, height=1.9); C.rig.add('gun', None, pos) ... ; machine parts bound to these bones
 a = Character('a', Body(...)) ...parts as usual...; join(C, a, off=(.9, .8, 0), yaw=-60, prefix='a_')
 clips: base = machine(C, keys, dur, loop) ; sub = moves.make(view(C, a), 'crew', ...) ; merge(C, base, [sub_a['idle'], sub_b['idle']])
Call view() only after C.build(None) (kit_main calls clips(c) at the right time)."""
import numpy as np
from .core import *
from .anim import Clip, track, q_from, _chains, Solver
def join(C, c, off=(0, 0, 0), yaw=0., prefix='a_', group=None):
    "moves all parts, bones and materials of Character c into C.  Bones get the prefix; yaw turns the figure in the clips (not in the bind pose)"
    off = np.asarray(off, float); base = max(C.mats, default=0); r, R = c.rig, C.rig; n0 = len(C.subs); g = group if group is not None else n0 + 1
    for i, (fn, k) in c.mats.items(): k = dict(k); k.get('centers') is not None and k.update(centers=[np.asarray(q) + off for q in k['centers']]); C.mats[base + i] = (fn, k)
    ali = {a: base + b for a, b in c.alias.items()}
    for n in r.names: R.add(prefix + n, prefix + r.parent[n] if r.parent[n] else None, r.pos[n] + off, r.tail[n] + off, r.rad[n])
    for nm, q in r.chains.items(): R.chains[prefix + nm] = {**q, 'bones': [prefix + b for b in q['bones']], 'pts': [np.asarray(p) + off for p in q['pts']]}
    def mp(v): v = np.asarray(v); return np.where(v < 250, v + base, np.vectorize(lambda x: ali.get(int(x), int(x)))(v)) if v.size else v
    for p in c.parts:
        for m in (p.hi, p.lo):
            if m is not None: m.V = m.V + off
        if getattr(p, 'src', None) is not None and p.src is not p.hi: p.src.V = p.src.V + off
        if getattr(p, 'zones', None): p.zones = [(lambda q, f=f: f(q - off), d) for f, d in p.zones]
        if hasattr(p, 'weight'): w = p.weight; p.weight = lambda V, w=w: w(V - off)
        p.hi.at['mat'] = mp(p.hi.at['mat']); 
        for q in p.stamps:
            for k in ('P', 'c'):
                if k in q: q[k] = q[k] + off
            if q.get('mat') is not None: q['mat'] = q['mat'] + base
            if q['k'] == 'region': q['fn'] = lambda P, f=q['fn']: f(P - off)
        b = p.bind
        if isinstance(b, str) and b.startswith('skin'): p.prefix = prefix
        elif isinstance(b, str): p.bind = prefix + b
        elif callable(b): p.bind = lambda V, b=b: {prefix + k: v for k, v in b(V - off).items()}
        else: p.bind = {prefix + k: v for k, v in b.items()}
        p.body = _Shift(c.body, off); p.group = g; p.sub = n0; p.name = prefix + p.name; C.parts.append(p)
    C._tucks = getattr(C, '_tucks', []) + [([prefix + x for x in ([a] if isinstance(a, str) else a)], [prefix + x for x in ([o] if isinstance(o, str) else o)], gp, rc) for a, o, gp, rc in getattr(c, '_tucks', [])]
    C.prefixes.append(prefix); C.subs.append(dict(c=c, off=off, yaw=yaw, prefix=prefix)); return C
class _Shift:
    def __init__(s, b, o): s.b, s.o = b, o; s.J = {k: v + o for k, v in b.J.items()}; s.H, s.p, s.hs = b.H, b.p, b.hs
    def h(s, *a): return s.b.h(*a) + s.o
def view(C, c):
    "gives sub-character c its share of the built mesh, so that its clips can be solved (falls need the vertices)"
    i = next(k for k, q in enumerate(C.subs) if q['c'] is c); q = C.subs[i]; ids = [k for k, p in enumerate(C.parts) if getattr(p, 'sub', None) == i]; v = np.isin(C.part_v, ids); names = [q['prefix'] + n for n in c.rig.names]; back = np.zeros(len(C.rig.names), int); back[[C.rig.names.index(n) for n in names]] = np.arange(len(names))
    c.lo = Mesh(C.lo.V[v] - q['off'], np.zeros((0, 3), int)); c.WJ = back[C.WJ[v]]; c.WW = C.WW[v]; c.parts = [C.parts[k] for k in ids]; rm = {k: j for j, k in enumerate(ids)}; c.part_v = np.array([rm[k] for k in C.part_v[v]]); return c
def machine(C, keys, dur, loop=False, speed=0., n=None):
    "clip of bones without a body.  keys = {time: {'gun': (pitch, roll, yaw), 'gun@': (x, y, z) metres, ...}}; n = frame count to match a crew clip"
    r = C.rig; names = [b for b in r.names if not any(b.startswith(p) for p in C.prefixes)]; keys = {t: dict(v) for t, v in keys.items()}; allk = {k for v in keys.values() for k in v}; z = {k: (0, 0, 0) for k in allk}; keys[0] = {**z, **keys.get(0, {})}; ch = track(keys, dur, loop=loop); n0 = len(ch['hips']); n = n or n0; x = np.linspace(0, n0 - 1, n); ch = {k: np.stack([np.interp(x, np.arange(n0), ch[k][:, j]) for j in range(3)], 1) for k in allk}; fr = []
    for f in range(n):
        W, P = {}, {}
        for b in names:
            pa = r.parent[b]
            if any(b in q['bones'] for q in r.chains.values()): continue
            Rl = euler(*ch[b][f]) if b in ch else np.eye(3); o = ch[b + '@'][f] * A(1, -1, 1) if b + '@' in ch else 0
            if pa is None: W[b] = Rl; P[b] = r.pos[b] + o
            else: W[b] = W[pa] @ Rl; P[b] = P[pa] + W[pa] @ (r.pos[b] - r.pos[pa] + o)
        fr.append((W, P))
    S = Solver.__new__(Solver); S.c, S.r, S.b = C, _Sub(r, names), None; _chains(S, fr, 30, loop, speed * .35)
    return dict(fr=fr, n=n, speed=speed, names=names, moved=[k[:-1] for k in allk if k.endswith('@')])
class _Sub:
    def __init__(s, r, names): s.names, s.parent, s.pos, s.tail, s.rad = names, r.parent, r.pos, r.tail, r.rad; s.chains = {k: q for k, q in r.chains.items() if q['bones'][0] in names}
def merge(C, base, subs, loop=False):
    "machine clip + one clip per crew member (same order as join) -> Clip of the whole unit.  Shorter clips hold their last frame"
    r = C.rig; n = max([base['n']] + [len(s.Q) for s in subs]); nb = len(r.names); ix = {b: i for i, b in enumerate(r.names)}; Q = np.zeros((n, nb, 4)); Q[..., 3] = 1; T = {}; WR = np.tile(np.eye(3), (n, nb, 1, 1)); WP = np.tile(np.array([r.pos[b] for b in r.names]), (n, 1, 1)); at = lambda m, f: min(f, m - 1)
    for b in base['names']:
        pa = r.parent[b]; W = [base['fr'][at(base['n'], f)] for f in range(n)]; Q[:, ix[b]] = q_from(np.array([(w[pa].T @ w[b]) if pa else w[b] for w, _ in W])); WR[:, ix[b]] = [w[b] for w, _ in W]; WP[:, ix[b]] = [p[b] for _, p in W]
        if b in base['moved']: T[b] = np.array([(w[pa].T @ (p[b] - p[pa]) - (r.pos[b] - r.pos[pa])) if pa else p[b] - r.pos[b] for w, p in W])
    for q, s in zip(C.subs, subs):
        Ry = rot(Z, q['yaw']); m = len(s.Q); f = np.minimum(np.arange(n), m - 1); names = q['c'].rig.names
        for i, b in enumerate(names):
            j = ix[q['prefix'] + b]; root = q['c'].rig.parent[b] is None; Q[:, j] = q_from(Ry @ s.world[0][f, i]) if root else s.Q[f, i]; WR[:, j] = Ry @ s.world[0][f, i]; WP[:, j] = s.world[1][f, i] @ Ry.T + q['off']
        for b, t in s.T.items(): T[q['prefix'] + b] = WP[:, ix[q['prefix'] + b]] - r.pos[q['prefix'] + b]
    return Clip(Q, T, 30, base['speed'], (WR, WP))
