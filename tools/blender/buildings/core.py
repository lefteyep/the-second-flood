"""Grundlage des Baukastens: Rauschen, Transformationen, Hochmodell (Soup), Spielmodell (Chart), Bauteil (Piece), Asset.
Koordinaten wie im Spiel: x rechts, y oben, z vorn (Tor). Meter."""
import numpy as np
from scipy.ndimage import map_coordinates, zoom

# ---------------------------------------------------------------- Materialnummern (paint.py malt sie)
STONE, ROCK, TILE, WOOD, IRON, GOLD, BONE, HIDE, CLOTH, ROPE, GLOW, STATUE, VOID, EARTH, PAINT = range(15)
CRYSTAL, LIVEWOOD, LEAF, ASH, SILVER = 15, 16, 17, 18, 19   # frei für weitere Völker

# ---------------------------------------------------------------- Rauschen (kachelbares Volumen, sehr schnell)
_N = 96
def _vol(seed, octs=((6, 1.), (12, .5), (24, .25), (48, .125))):
    r = np.random.default_rng(seed); out = np.zeros((_N,) * 3, np.float32)
    for n, a in octs:
        g = r.random((n,) * 3).astype(np.float32); s = _N // n
        t = np.arange(_N) / s; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % n
        def ax(v, k):
            sh = [1, 1, 1]; sh[k] = _N; w = f.reshape(sh).astype(np.float32)
            return np.take(v, i, k) * (1 - w) + np.take(v, j, k) * w
        out += a * ax(ax(ax(g, 0), 1), 2)
    out -= out.mean(); out /= out.std() * 2.2
    return np.clip(out, -1.4, 1.4)
_VOLS = {}
def fbm(p, scale=1., seed=0, detail=True):
    """~-1..1. scale = Grundwellenlänge in Metern (grob)."""
    k = (seed % 6, detail)
    if k not in _VOLS: _VOLS[k] = _vol(100 + k[0], ((6, 1.), (12, .5), (24, .25), (48, .125)) if detail else ((6, 1.),))
    q = np.asarray(p, np.float32) / scale * (_N / 6.) + (seed * 17.3)
    return map_coordinates(_VOLS[k], [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap')
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- Transformationen
def T(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def S(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def R(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); M = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]
    M[i, i] = c; M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
def mul(*m):
    o = np.eye(4)
    for a in m: o = o @ a
    return o
def ap(M, P): return P @ M[:3, :3].T + M[:3, 3]
def frame(a, b, up=(0, 1, 0)):
    """Matrix: lokale y-Achse von a nach b, Ursprung a."""
    a, b = np.array(a, float), np.array(b, float); y = b - a; y /= np.linalg.norm(y)
    u = np.array(up, float)
    if abs(u @ y) > .95: u = np.array([0, 0, 1.]) if abs(y[2]) < .9 else np.array([1., 0, 0])
    x = np.cross(y, u); x /= np.linalg.norm(x); z = np.cross(x, y)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, a; return M

def vnormals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): 
        for c in range(3): N[:, c] += np.bincount(F[:, k], n[:, c], len(V))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def q2t(Q): return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])

# ---------------------------------------------------------------- Hochmodell
class Soup:
    A = ('lc', 'mat', 'rnd', 'edge', 'mask', 'aux')
    def __init__(s, V, F, mat, lc=None, rnd=0., edge=0., mask=0., aux=0.):
        s.V = np.asarray(V, float); s.F = np.asarray(F, np.int64); n = len(s.V)
        s.lc = np.asarray(s.V if lc is None else lc, float).copy()
        for k, v in (('mat', mat), ('rnd', rnd), ('edge', edge), ('mask', mask), ('aux', aux)):
            setattr(s, k, np.broadcast_to(np.asarray(v, np.float32), (n,)).copy())
    @staticmethod
    def join(L):
        L = [l for l in L if l is not None]
        o = Soup.__new__(Soup); off = np.cumsum([0] + [len(l.V) for l in L[:-1]])
        o.V = np.concatenate([l.V for l in L]); o.F = np.concatenate([l.F + k for l, k in zip(L, off)])
        for a in Soup.A: setattr(o, a, np.concatenate([getattr(l, a) for l in L]))
        return o
    def map(s, f): s.V = f(s.V); return s
    def at(s, M): return s.map(lambda P: ap(M, P))
    def set(s, **k):
        for a, v in k.items(): getattr(s, a)[:] = v
        return s

# ---------------------------------------------------------------- Spielmodell: ein Chart = eine UV-Insel = eine Glättungsgruppe
class Chart:
    def __init__(s, V, F, UV, d=1.): s.V = np.asarray(V, float); s.F = np.asarray(F, np.int64); s.UV = np.asarray(UV, float); s.d = d; s.N = None
    def map(s, f): s.V = f(s.V); return s

class Piece:
    """hp = Hochmodell, lp = Liste von Charts, ext = Strahlabstand beim Backen (größter Abstand hp zu lp)."""
    def __init__(s, hp, lp, ext=.07): s.hp = hp if isinstance(hp, Soup) else Soup.join(hp); s.lp = lp; s.ext = ext
    def map(s, f):
        s.hp.map(f)
        for c in s.lp: c.map(f)
        return s
    def at(s, *M): m = mul(*M); return s.map(lambda P: ap(m, P))
    @staticmethod
    def join(L):
        return Piece(Soup.join([p.hp for p in L]), [c for p in L for c in p.lp], max(p.ext for p in L))

class Asset:
    def __init__(s, name, seed=1): s.name = name; s.rng = np.random.default_rng(seed); s.pieces = []; s.nodes = []
    def add(s, *ps):
        for p in ps:
            if isinstance(p, (list, tuple)): s.add(*p)
            else: s.pieces.append(p)
        return ps[0]
    def node(s, name, pos, yaw=0, scale=1.): s.nodes.append((name, list(map(float, pos)), float(yaw), float(scale)))
    def warp(s, amp=.05, scale=4.):
        """Verzieht alles gemeinsam ein wenig: nichts steht wie am Lineal gezogen."""
        def f(P):
            k = np.clip(P[:, 1] / 1.5, 0, 1)[:, None]
            return P + amp * k * np.stack([fbm(P, scale, 1, False), .5 * fbm(P, scale, 2, False), fbm(P, scale, 3, False)], 1)
        for p in s.pieces: p.map(f)
        for i, (n, q, y, k) in enumerate(s.nodes): s.nodes[i] = (n, list(f(np.array([q]))[0]), y, k)

# ================================================================ Hochmodell-Formen
_topo = {}
def _boxtopo(n):
    if n in _topo: return _topo[n]
    P, Q = [], []; o = 0
    for ax in range(3):
        a, b = (ax + 1) % 3, (ax + 2) % 3
        for side in (0, 1):
            i, j = np.meshgrid(np.arange(n[a] + 1), np.arange(n[b] + 1), indexing='ij'); p = np.zeros((i.size, 3), int)
            p[:, a] = i.ravel(); p[:, b] = j.ravel(); p[:, ax] = side * n[ax]
            k = (np.arange(n[a])[:, None] * (n[b] + 1) + np.arange(n[b])[None]).ravel() + o; w = n[b] + 1
            q = np.stack([k, k + w, k + w + 1, k + 1], 1)
            P.append(p); Q.append(q if side else q[:, ::-1]); o += len(p)
    P = np.concatenate(P); Q = np.concatenate(Q); u, inv = np.unique(P, axis=0, return_inverse=True)
    _topo[n] = (u, q2t(inv.ravel()[Q])); return _topo[n]

def rbox(size, mat, rng, r=.04, res=.1, amp=.012, chips=2, chip=.07, grain=None, bow=0., nscale=.35, mask=0., cut=0, **kw):
    """Behauener Block: abgerundete Kanten, Beulen, abgeplatzte Ecken. Mitte im Ursprung.
    grain=Achse: Fasern längs dieser Achse (Holz)."""
    h = np.array(size, float) / 2; r = min(r, h.min() * .9); L = []
    for k in range(3):
        inner = 2 * (h[k] - 2.2 * r); m = int(np.clip(np.ceil(inner / res), 1, 60)) if inner > .2 * r else 0
        e = np.array([0, .35 * r, r]) - h[k]
        mid = np.linspace(-h[k] + 2.2 * r, h[k] - 2.2 * r, m + 1) if m else np.array([0.])
        L.append(np.concatenate([e, mid, -e[::-1]]))
    I, F = _boxtopo(tuple(len(l) - 1 for l in L))
    P = np.stack([L[k][I[:, k]] for k in range(3)], 1); P0 = P.copy()
    inn = np.clip(P, -(h - r), h - r); d = P - inn; dn = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); P = inn + dn * r
    e = np.sort(h - np.abs(P0), axis=1)[:, 1]; edge = np.exp(-e / (.035 + r * .5)); aux = np.zeros(len(P))
    off = rng.random(3) * 40; big = np.argsort(-h)
    for _ in range(rng.poisson(chips) if chips else 0):
        s = rng.choice([-1, 1], 3).astype(float); n = s * rng.uniform(.35, 1, 3)
        if rng.random() < .55: n[big[0]] *= .06              # Kante statt Ecke
        n /= np.linalg.norm(n); D = (np.abs(n) * (h - r)).sum() + r - chip * rng.uniform(.25, 1.)
        ex = P @ n + .012 * fbm(P + off, .15) - D; c = ex > 0
        P[c] -= ex[c, None] * n; edge[c] = np.maximum(edge[c], .75); aux[c] = np.maximum(aux[c], .5)
    if amp:
        Q = P + off
        if grain is not None:
            Q2 = Q.copy(); Q2[:, grain] *= .12; nz = .55 * fbm(Q2, .16, 1) + .45 * fbm(Q, .9, 2)
        else: nz = .6 * fbm(Q, nscale, 1) + .4 * fbm(Q, nscale * 3, 2, False)
        P = P + dn * (nz * amp)[:, None]
    if bow:
        k = big[0]; t = P[:, k] / h[k]; o = big[1 + rng.integers(2)]; P[:, o] += bow * (1 - t * t)
    lc = P0 + off
    if grain is not None: lc = lc[:, [grain, (grain + 1) % 3, (grain + 2) % 3]]   # lc.x = Faserrichtung
    return Soup(P, F, mat, lc=lc, rnd=rng.random(), edge=edge, aux=aux, mask=mask)

def sweep(path, rad, mat, rng, na=20, nl=None, amp=.02, bark=0., tip=0., tipn=5, caps=True, flat=(1, 1), rings=0., twist=0., mask=0., up=(0, 0, 1)):
    """Rohr entlang eines Pfades (Stamm, Pfahl, Hauer, Seil). tip>0: angespitzt mit tipn Schnittflächen auf tip Meter."""
    path = np.array(path, float); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; Ltot = seg[-1]
    nl = nl or max(3, int(Ltot / .07)); t = np.linspace(0, Ltot, nl + 1)
    if tip: t = np.unique(np.r_[t, Ltot - tip, Ltot - tip * .97, Ltot - .03])
    if len(path) > 2:
        from scipy.interpolate import PchipInterpolator; C = PchipInterpolator(seg, path)(t); rr = PchipInterpolator(seg, np.broadcast_to(rad, (len(path),)))(t)
    else: C = np.stack([np.interp(t, seg, path[:, k]) for k in range(3)], 1); rr = np.interp(t, seg, np.broadcast_to(rad, (len(path),)))
    Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); u = np.array(up, float)
    if abs(u @ Tn[0]) > .9: u = np.array([1., 0, 0])
    X = []; x = np.cross(u, Tn[0]); x /= np.linalg.norm(x)
    for i in range(len(t)): x = x - (x @ Tn[i]) * Tn[i]; x /= np.linalg.norm(x); X.append(x)
    X = np.array(X); Y = np.cross(Tn, X)
    a = np.linspace(0, 2 * np.pi, na, endpoint=False); A, TT = np.meshgrid(a, t); A2 = A + twist * TT; off = rng.random(3) * 40
    r0 = np.broadcast_to(rr[:, None], A.shape).copy()
    lc = np.stack([TT, r0 * np.cos(A), r0 * np.sin(A)], -1) + off; edge = np.zeros_like(A); aux = np.zeros_like(A)
    q = lc * [.13, 1, 1]
    r = r0 * (1 + 0.) + amp * fbm(lc, .5, 2) * np.minimum(1, r0 / .1)
    if bark: b = np.abs(fbm(q * [1, 1.6, 1.6], .22, 1)); r -= bark * (1 - sstep(0, .25, b)); edge += .35 * sstep(.2, .6, b)
    if rings: r += rings * np.sin(TT / .11 + 2 * fbm(lc, .8, 3)) * r0
    if tip:
        rest = np.maximum(Ltot - TT, 0) / tip; w = 2 * np.pi / tipn; ph = rng.random() * w; da = (A + ph) % w - w / 2
        lim = r0[0, 0] * np.maximum(rest, .02) * 1.02 / np.cos(da) * np.cos(w / 2) * 1.12; c = r > lim
        r = np.where(c, lim + .006 * fbm(q, .1, 1), r); aux[c] = 1; edge[c] = np.maximum(.25, 1 - np.abs(np.abs(da[c]) - w / 2) / (w * .13))
    P = C[:, None] + (X[:, None] * (np.cos(A2) * r * flat[0])[..., None] + Y[:, None] * (np.sin(A2) * r * flat[1])[..., None])
    m = len(t); k = (np.arange(m - 1)[:, None] * na + np.arange(na)[None]); k2 = np.arange(m - 1)[:, None] * na + (np.arange(na)[None] + 1) % na
    F = q2t(np.stack([k.ravel(), k2.ravel(), (k2 + na).ravel(), (k + na).ravel()], 1)); P = P.reshape(-1, 3)
    lc = lc.reshape(-1, 3); edge = edge.ravel(); aux = aux.ravel()
    if caps:
        for e, idx in ((0, np.arange(na)), (1, np.arange(na) + (m - 1) * na)):
            n0 = len(P); ring2 = C[-e] + (P[idx] - C[-e]) * .93 + (Tn[-e] * (.012 if e else -.012)); ctr = C[-e][None] + Tn[-e] * (.012 if e else -.012)
            P = np.concatenate([P, ring2, ctr]); lc = np.concatenate([lc, lc[idx], lc[idx].mean(0)[None]]); edge = np.r_[edge, np.ones(na) * .6, .1]; aux = np.r_[aux, np.ones(na + 1)]
            j = np.roll(np.arange(na), -1); i = np.arange(na)
            f = np.concatenate([q2t(np.stack([idx, idx[j], n0 + j, n0 + i], 1)), np.stack([n0 + i, n0 + j, np.full(na, n0 + na)], 1)])
            F = np.concatenate([F, f if e else f[:, ::-1]])
    return Soup(P, F, mat, lc=lc, rnd=rng.random(), edge=edge, aux=aux, mask=mask)

_ico = {}
def ico(n):
    if n in _ico: return _ico[n]
    if n == 0:
        p = (1 + 5 ** .5) / 2; V = np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float)
        F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    else:
        V, F = ico(n - 1); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); Es = np.sort(E, 1); u, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.ravel()
        M = (V[u[:, 0]] + V[u[:, 1]]) / 2; m = len(F); a, b, c = [inv[i * m:(i + 1) * m] + len(V) for i in range(3)]
        V = np.concatenate([V, M]); F = np.concatenate([np.stack(x, 1) for x in ((F[:, 0], a, c), (F[:, 1], b, a), (F[:, 2], c, b), (a, b, c))])
    V = V / np.linalg.norm(V, axis=1, keepdims=True); _ico[n] = (V, F); return V, F

def grid(fn, nu, nv):
    """fn(u,v)->(n,3); u,v in 0..1. Gibt V, F(Dreiecke), u, v."""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); u = u.ravel(); v = v.ravel(); V = fn(u, v)
    k = (np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)[None]).ravel(); w = nv + 1
    return V, q2t(np.stack([k, k + w, k + w + 1, k + 1], 1)), u, v

# ================================================================ Spielmodell-Formen
def lbox(size, skip='', taper=(1, 1), d=1., shift=(0, 0)):
    """Quader mit Mitte im Ursprung. skip aus 'x-','x+','y-','y+','z-','z+' (Leerzeichen-getrennt). taper = Verjüngung oben (x,z)."""
    h = np.array(size, float) / 2; skip = skip.split(); out = []
    def v(sx, sy, sz):
        k = taper if sy > 0 else (1, 1); return [sx * h[0] * k[0] + (shift[0] if sy > 0 else 0), sy * h[1], sz * h[2] * k[1] + (shift[1] if sy > 0 else 0)]
    FC = {'x+': [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], 'x-': [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], 'y+': [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)],
          'y-': [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], 'z+': [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], 'z-': [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]}
    for k, c in FC.items():
        if k in skip: continue
        V = np.array([v(*q) for q in c]); a = np.linalg.norm(V[1] - V[0]); b = np.linalg.norm(V[3] - V[0])
        ex = (V[1] - V[0]) / max(a, 1e-9); n = np.cross(ex, V[3] - V[0]); ey = np.cross(n, ex); ey /= max(np.linalg.norm(ey), 1e-9)
        out.append(Chart(V, [[0, 1, 2], [0, 2, 3]], np.stack([(V - V[0]) @ ex, (V - V[0]) @ ey], 1), d * (.5 if k == 'y-' else 1)))
    return out

def lsurf(fn, nu, nv, W, H, back=False, d=1.):
    """Fläche fn(u,v) als eine UV-Insel W x H Meter; back=True: Rückseite mit derselben UV."""
    V, F, u, v = grid(fn, nu, nv); UV = np.stack([u * W, v * H], 1)
    c = [Chart(V, F, UV, d)]
    if back: c.append(Chart(V.copy(), F[:, ::-1].copy(), UV.copy(), d)); c[1].share = c[0]
    return c

def lsweep(path, rad, na=6, tip=0., cap=False, d=1., up=(0, 0, 1), nmid=None, base=False, flat=(1, 1)):
    """Spielmodell zu sweep(): gleiche Lage der Achsen."""
    path = np.array(path, float); rad = np.broadcast_to(rad, (len(path),)).astype(float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; L = seg[-1]
    if nmid and len(path) > 2:
        from scipy.interpolate import PchipInterpolator; t = np.linspace(0, L, nmid + 1); path, rad = PchipInterpolator(seg, path)(t), PchipInterpolator(seg, rad)(t); seg = t
    if tip:
        k = L - tip; c = np.array([np.interp(k, seg, path[:, i]) for i in range(3)]); rk = np.interp(k, seg, rad); m = seg < k - .02
        path = np.concatenate([path[m], c[None], path[-1:]]); rad = np.r_[rad[m], rk, .015]; seg = np.r_[seg[m], k, L]
    Tn = np.gradient(path, axis=0) if len(path) > 2 else np.repeat(path[1:] - path[:1], 2, 0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True); u = np.array(up, float)
    if abs(u @ Tn[0]) > .9: u = np.array([1., 0, 0])
    x = np.cross(u, Tn[0]); x /= np.linalg.norm(x); a = np.linspace(0, 2 * np.pi, na + 1); V = []; UV = []; rm = rad.max()
    for i in range(len(path)):
        x = x - (x @ Tn[i]) * Tn[i]; x /= np.linalg.norm(x); y = np.cross(Tn[i], x); r = rad[i] * (1.04 if na > 6 else 1.07)
        V.append(path[i] + np.cos(a)[:, None] * x * r * flat[0] + np.sin(a)[:, None] * y * r * flat[1]); UV.append(np.stack([a * max(rad[i], rm * .35) + (rm - max(rad[i], rm * .35)) * np.pi, np.full(na + 1, seg[i])], 1))
    m = len(path); k = (np.arange(m - 1)[:, None] * (na + 1) + np.arange(na)[None]).ravel(); w = na + 1
    F = q2t(np.stack([k, k + 1, k + w + 1, k + w], 1)); out = [Chart(np.concatenate(V), F, np.concatenate(UV), d)]; out[0].wrap = True
    for e, on in ((-1, cap), (0, base)):
        if on:
            P = V[e][:-1]; f = np.array([[0, i, i + 1] for i in range(1, na - 1)]); uv = np.stack([np.cos(a[:-1]), np.sin(a[:-1])], 1) * rad[e]
            out.append(Chart(P, f if e else f[:, ::-1], uv, d))
    return out

def lauto(V, F, faces, ang=1.1, d=1.):
    """Vereinfacht ein Hochmodell in Blender; UV kommt beim Backen (smart project)."""
    c = Chart(V, F, np.zeros((len(V), 2)), d); c.auto = faces; return c
