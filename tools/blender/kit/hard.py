"""kit.hard: armour, weapons, shields, belts, straps.  Every maker returns a Part (high poly + clean low poly) unless noted."""
import numpy as np
from scipy import ndimage
from scipy.spatial import Delaunay
from .core import *
from .sdf import Field
from .part import Part

# ================================================================ plates: thick shells over a parametric surface
def _grid(S, us, vs): U, V = np.meshgrid(us, vs, indexing='ij'); return np.asarray(S(U, V), float)
def _shell(P, rings, closed, sgn):
    "adds rings [(outward, depth)] around the open borders of the grid P (nu,nv,3)"
    nu, nv, _ = P.shape; k = len(rings)
    du = np.gradient(P, axis=0) if not closed else (np.roll(P, -1, 0) - np.roll(P, 1, 0)) / 2
    dv = np.gradient(P, axis=1); N = unit(np.cross(du, dv)) * sgn
    bad = np.linalg.norm(N, axis=-1) < .5
    if bad.any(): N[bad] = unit(np.nanmean(N[~bad], 0))
    iu = np.arange(nu) if closed else np.clip(np.arange(-k, nu + k), 0, nu - 1); iv = np.clip(np.arange(-k, nv + k), 0, nv - 1)
    ru = np.zeros(nu, int) if closed else np.maximum(np.maximum(-np.arange(-k, nu + k), np.arange(-k, nu + k) - nu + 1), 0); rv = np.maximum(np.maximum(-np.arange(-k, nv + k), np.arange(-k, nv + k) - nv + 1), 0)
    o = np.array([0] + [r[0] for r in rings]); d = np.array([0] + [r[1] for r in rings])
    Q = P[iu][:, iv]; NN = N[iu][:, iv]; tu = unit(du)[iu][:, iv]; tv = unit(dv)[iu][:, iv]
    su = np.zeros(len(iu)) if closed else np.where(np.arange(-k, nu + k) < 0, -1, 1) * (ru > 0); sv = np.where(np.arange(-k, nv + k) < 0, -1, 1) * (rv > 0)
    Q = Q + tu * (su * o[ru])[:, None, None] + tv * (sv * o[rv])[None, :, None] - NN * np.maximum(d[ru][:, None], d[rv][None])[..., None]
    return Q, su * o[ru], sv * o[rv], ru, rv
def _axis(n, L, b, c=1.):
    return np.linspace(0, 1, n)
def plate(S, bind, name='plate', nu=8, nv=5, thick=.006, bevel=None, lip=.012, closed=False, mat=1, step=.0055, dens=1., rim=True, us=None, vs=None, hi_us=None, double=False, **kw):
    """S(u,v)->points for u,v in 0..1 is the OUTER surface.  nu x nv = low poly cells.  closed: u wraps around.
    lip = how far the underside reaches back in; double=True gives a full inner side (shields, capes, open helmets)."""
    b = bevel if bevel is not None else min(thick * .45, .004); us = np.linspace(0, 1, nu + 1) if us is None else np.asarray(us, float); vs = np.linspace(0, 1, nv + 1) if vs is None else np.asarray(vs, float)
    if closed: us = us[:-1]
    P0 = _grid(S, us, vs); c = P0.reshape(-1, 3).mean(0)
    # orientation: outward = away from the centre of curvature
    Lu = np.linalg.norm(np.diff(_grid(S, np.linspace(0, 1, 40), np.linspace(0, 1, 7)), axis=0), axis=-1).sum(0).max(); Lv = np.linalg.norm(np.diff(_grid(S, np.linspace(0, 1, 7), np.linspace(0, 1, 40)), axis=1), axis=-1).sum(1).max()
    hu = np.linspace(0, 1, int(np.clip(Lu / step, 8, 260)) + 1); hv = np.linspace(0, 1, int(np.clip(Lv / step, 8, 260)) + 1)
    if closed: hu = hu[:-1]
    PH = _grid(S, hu, hv); gu = np.gradient(PH, axis=0); gv = np.gradient(PH, axis=1); n = np.cross(gu, gv); w = kw.pop('out', None)
    if w is None: ref = PH - (PH.reshape(-1, 3).mean(0)); sg = np.sign((unit(n) * ref).sum()) or 1.
    else: sg = np.sign((unit(n) * (np.asarray(w, float) if np.ndim(w) == 1 and len(w) == 3 else w(PH))).sum()) or 1.
    def build(P, uu, vv, rings, full):
        Q, eu, ev, ru, rv = _shell(P, rings, closed, sg); a, bb, _ = Q.shape; F = grid_faces(a, bb, closed)
        pu = (np.r_[uu] if closed else np.r_[[0] * len(rings), uu, [1] * len(rings)]) * Lu + eu; pv = np.r_[[0] * len(rings), vv, [1] * len(rings)] * Lv + ev
        ring = np.maximum(ru[:, None], rv[None]); uv = np.stack(np.broadcast_arrays(pu[:, None], pv[None]), -1).reshape(-1, 2); e = np.minimum(1e9 if closed else np.minimum(pu, Lu - pu)[:, None], np.minimum(pv, Lv - pv)[None]); e = np.where(ring > 0, 0, np.maximum(e, 0)); e = np.broadcast_to(e, (a, bb))
        al = np.where(np.minimum(pv, Lv - pv)[None] <= (1e9 if closed else np.minimum(pu, Lu - pu)[:, None]), pu[:, None], pv[None])
        m = Mesh(Q.reshape(-1, 3), F, uv=uv, edge=e.ravel(), along=np.broadcast_to(al, (a, bb)).ravel(), t=np.broadcast_to(np.clip(pv / Lv, 0, 1)[None], (a, bb)).ravel(), under=(ring >= len(rings) - 1).astype(float).ravel())
        if sg < 0: m.F = m.F[:, ::-1].copy()
        return m, (a, bb, pu, pv, ring)
    r_hi = [(b * .55, b * .18), (b * .9, b * .55), (b, b * 1.1), (b * .8, thick - b * .3), (b * .2, thick), (-lip, thick)] if rim else [(0, thick), (-lip, thick)]
    r_lo = [(b * .8, b * .75), (-lip, thick)] if rim else [(-lip, thick)]
    hi, _ = build(PH, hu, hv, r_hi, False); lo, (a, bb, pu, pv, ring) = build(P0, us, vs, r_lo, False)
    # uv of the low poly, true to the average length of every row/column; the seam of closed plates gets its own corner uvs
    uv = lo.at['uv'][lo.F].copy(); uv[..., 0] += 0
    if closed: q = uv[..., 0]; wrap = (q.max(1) - q.min(1)) > Lu * .5; q[wrap] = np.where(q[wrap] < Lu * .5, q[wrap] + Lu, q[wrap])
    ends = ring == ring.max(); xt = lo.at['uv'].copy()   # spread the underside ring outwards so that islands do not fold over
    s_u = np.sign(pu - Lu / 2); s_v = np.sign(pv - Lv / 2); k = len(r_lo); ru_ = np.abs(np.arange(a) - (a - 1) / 2) > (a - 1) / 2 - .5; rv_ = np.abs(np.arange(bb) - (bb - 1) / 2) > (bb - 1) / 2 - .5
    du = np.where(ru_ & (not closed), s_u * (2 * lip + b), 0); dv = np.where(rv_, s_v * (2 * lip + b), 0); D = np.stack(np.broadcast_arrays(du[:, None], dv[None]), -1).reshape(-1, 2); uv += D[lo.F]
    if sg < 0: uv[..., 0] *= -1
    lo.UV = uv; lo.chart = np.zeros(len(lo.F), int)
    if double:
        for m, G, (uu, vv) in ((hi, PH, (hu, hv)), (lo, P0, (us, vs))):
            du_ = np.gradient(G, axis=0) if not closed else (np.roll(G, -1, 0) - np.roll(G, 1, 0)) / 2; NN = unit(np.cross(du_, np.gradient(G, axis=1))) * sg; I = (G - NN * thick).reshape(-1, 3); F = grid_faces(G.shape[0], G.shape[1], closed); F = F[:, ::-1].copy() if sg > 0 else F
            U2 = np.stack(np.meshgrid(uu * Lu, vv * Lv, indexing='ij'), -1).reshape(-1, 2); q = Mesh(I, F, uv=U2, edge=np.full(len(I), 1.), along=np.zeros(len(I)), t=U2[:, 1] / Lv, under=np.ones(len(I)))
            if m is lo:
                q.UV = U2[F].copy(); c_ = q.UV[..., 0]
                if closed: wr = (c_.max(1) - c_.min(1)) > Lu * .5; c_[wr] = np.where(c_[wr] < Lu * .5, c_[wr] + Lu, c_[wr])
                q.UV[..., 0] *= 1 if sg < 0 else -1; q.chart = np.zeros(len(F), int); lo = join([lo, q])
            else: hi = join([hi, q])
    hi.set(mat=mat); return Part(name, hi, bind, lo=lo, dens=dens, **kw)

# ---------------------------------------------------------------- surfaces fitted to the body
class Wrap:
    """Rays from an axis a->b outwards to the body field: S(u,v) with u = angle (th0..th1 degrees, 0 = front, + = the figure's left) and v = along a->b.
    off = distance to the skin (number or fn(u,v)); extra shape by `add(u,v)` (metres outward); first=False takes the outermost surface (skirts over two legs); relax smooths hollows so that plates look forged, not vacuum formed."""
    def __init__(s, field, a, b, th=(-180, 180), front=FRONT, off=.012, add=None, relax=2., convex=True, n=(72, 40), rmax=.45, first=True):
        a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); f = np.asarray(front, float); f = unit(f - d * (f @ d)); l = np.cross(f, d); l = l * (1 if l[0] > 0 or abs(l[0]) < .3 else -1); s.a, s.b, s.f, s.l, s.th = a, b, f, l, np.radians(th); s.off, s.add = off, add
        full = abs(abs(th[1] - th[0]) - 360) < 1; s.full = full; U, V = np.meshgrid(np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1), indexing='ij'); t = s.th[0] + (s.th[1] - s.th[0]) * U; D = np.cos(t)[..., None] * f + np.sin(t)[..., None] * l
        r = field.rays(a + (b - a) * V[..., None], D, 0., rmax, first=first); r[r <= 0] = np.median(r[r > 0]) if (r > 0).any() else .05
        md = ('wrap' if full else 'nearest', 'nearest'); r = ndimage.median_filter(r, 5, mode='nearest')
        if convex: r = np.maximum(r, ndimage.gaussian_filter(ndimage.maximum_filter(r, (7, 5), mode=md), 2., mode=md) * .5 + r * .5)
        s.r = ndimage.gaussian_filter(r, relax, mode=md)
    def radius(s, u, v): return ndimage.map_coordinates(s.r, [np.ravel(u) * (s.r.shape[0] - 1), np.ravel(np.clip(v, 0, 1)) * (s.r.shape[1] - 1)], order=2, mode='nearest').reshape(np.shape(u))
    def __call__(s, u, v, extra=0.):
        t = s.th[0] + (s.th[1] - s.th[0]) * u; r = s.radius(u, v) + (s.off(u, v) if callable(s.off) else s.off) + extra
        if s.add is not None: r = r + s.add(u, v)
        return s.a + (s.b - s.a) * np.asarray(v)[..., None] + (np.cos(t)[..., None] * s.f + np.sin(t)[..., None] * s.l) * r[..., None]
def edgecurve(S, lo=None, hi=None):
    "S with curved borders: v runs from lo(u) to hi(u) instead of 0..1 (pointed plates, arched hems)"
    return lambda u, v: S(u, (0 if lo is None else lo(u)) + ((1 if hi is None else hi(u)) - (0 if lo is None else lo(u))) * v)

def dome(c, R, r, span=((-90, 90), (0, 80)), shape=None):
    """piece of an ellipsoid: centre c, frame R (columns: x' side, y' other side, z' pole), radii r.  u = azimuth range, v = polar angle range (deg).
    shape(u,v)-> metres outward. For pauldrons, knee cops, bosses."""
    (a0, a1), (b0, b1) = np.radians(span); c = np.asarray(c, float); r = np.asarray(r, float)
    def S(u, v):
        a = a0 + (a1 - a0) * u; b = b0 + (b1 - b0) * v; d = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)], -1); p = d * r
        if shape is not None: p = p + d * shape(u, v)[..., None]
        return c + p @ np.asarray(R).T
    return S

# ================================================================ flat shapes with bevelled edges (blades, bone masks, wings, boards)
def _resample(P, step, closed=True, sharp=32):
    P = np.asarray(P, float); n = len(P); out = []
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; k = max(int(np.ceil(np.linalg.norm(b - a) / step)), 1); out += [a + (b - a) * j / k for j in range(k)]
    return np.array(out)
def smooth_poly(P, n=6, sharp=()):
    "rounds a polygon with Catmull-Rom except at the corner indices in `sharp`"
    P = [np.asarray(p, float) for p in P]; N = len(P); sharp = set(i % N for i in sharp); out = []
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]
        if i in sharp: a = b * 2 - c if True else a
        if (i + 1) % N in sharp: d = c * 2 - b
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def _polysd(P, Q):
    "signed distance (+ inside) of points Q to polygon P"
    a = P; b = np.roll(P, -1, 0); e = b - a; w = Q[:, None] - a[None]; t = np.clip((w * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1); d = np.linalg.norm(w - e * t[..., None], axis=-1).min(1)
    c = ((a[None, :, 1] > Q[:, None, 1]) != (b[None, :, 1] > Q[:, None, 1])); x = (b[:, 0] - a[:, 0])[None] * (Q[:, 1:2] - a[None, :, 1]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1])[None] + a[None, :, 0]; ins = (c & (Q[:, :1] < x)).sum(1) % 2 == 1
    return np.where(ins, d, -d)
def _tri(P, step, rows, inner):
    B = _resample(P, step); pts = [B]
    for r in rows:
        nrm = np.roll(B, -1, 0) - np.roll(B, 1, 0); nrm = unit(np.c_[-nrm[:, 1], nrm[:, 0]]); q = B + nrm * r; 
        if (_polysd(P, B[:50] + nrm[:50] * 1e-4) > 0).mean() < .5: q = B - nrm * r
        pts.append(q[np.abs(_polysd(P, q) - r) < r * .12])
    lo, hi = P.min(0), P.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], inner), np.arange(lo[1], hi[1], inner * .87), indexing='ij'), -1); g[:, 1::2, 0] += inner / 2; g = g.reshape(-1, 2); sd = _polysd(P, g); m = (sd > max(rows, default=0) + inner * .45) if rows else sd > inner * .45; pts.append(g[m]); Q = np.concatenate(pts)
    _, ix = np.unique(np.round(Q / (step * .15)).astype(int), axis=0, return_index=True); Q = Q[np.sort(ix)]; T = Delaunay(Q + np.random.default_rng(0).normal(size=Q.shape) * step * 1e-4).simplices; c = Q[T].mean(1); T = T[_polysd(P, c) > step * .02]; a = Q[T]; ar = (lambda p, q: p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0])(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); T = np.where((ar > 0)[:, None], T, T[:, ::-1]); T = T[np.abs(ar) > 1e-9]; return Q, T
def slab(poly, bind, name='slab', thick=.012, bevel=.01, edge=0., prof=None, warp=None, mat=1, step=.005, lo_step=.03, lo_inner=.06, simp=.0015, back=None, dens=1., share=True, **kw):
    """2D outline (x,y in metres) -> two-sided body.  Thickness runs from `edge` (half thickness at the rim, 0 = razor) to thick/2 over `bevel` metres (or prof(dist)->half thickness).
    warp(P)->P bends it (local: x,y in the plane, z = front).  back = material of the back face; share: back uses the same texture area."""
    P = np.asarray(poly, float); area = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if area > 0 else P[::-1]
    h = prof or (lambda d: edge + (thick / 2 - edge) * np.clip(d / bevel, 0, 1)); warp = warp or (lambda q: q)
    def make(P, st, rows, inner, low):
        Q, T = _tri(P, st, rows, inner); sd = np.maximum(_polysd(P, Q), 0); z = h(sd); n = len(Q); bd = sd < st * .02; V = np.r_[np.c_[Q, z], np.c_[Q, -z]]; F = np.r_[T, T[:, ::-1] + n]; s_ = np.r_[np.zeros(n), np.ones(n)]
        if edge > 1e-5 or prof is not None and h(np.zeros(1))[0] > 1e-5:       # rim wall
            E = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; key = {}; 
            for a, b in E: key[(a, b)] = 1
            R = np.array([(a, b) for a, b in key if (b, a) not in key]); F = np.r_[F, np.c_[R[:, 1], R[:, 0], R[:, 0] + n], np.c_[R[:, 1], R[:, 0] + n, R[:, 1] + n]]
        else: idx = np.arange(2 * n); bi = np.flatnonzero(bd); idx[bi + n] = bi; F = idx[F]
        m = Mesh(V, F, uv=np.r_[Q, Q * [-1, 1]], edge=np.r_[sd, sd], side=s_)
        if low:
            uv = np.r_[Q, Q][F]; fr = np.r_[np.zeros(len(T)), np.ones(len(T)), np.full(len(F) - 2 * len(T), 2)]; ch = np.zeros(len(F), int)
            if not share: uv[fr == 1, :, 0] = P[:, 0].min() + P[:, 0].max() - uv[fr == 1, :, 0]; ch[fr == 1] = 1
            if len(F) > 2 * len(T):      # wall: short strip pushed outwards from the rim
                w = F[fr == 2]; pp = np.r_[Q, Q]; q = pp[w]; c = P.mean(0); top = (w >= n)[..., None]; o = unit(q - c) * edge * 2; uv[fr == 2] = q + top * o
            m.UV = uv; m.chart = ch
        m.V = np.asarray(warp(m.V), float); return m
    rows = [bevel * .5, bevel] if bevel > step * 1.5 else [bevel] if bevel > step * .5 else []; hi = make(P, step, rows, step * 1.6, False); from skimage.measure import approximate_polygon
    Pl = approximate_polygon(np.r_[P, P[:1]], simp)[:-1]; lo = make(Pl, lo_step, [bevel] if bevel > lo_step * .25 else [], lo_inner, True); hi.set(mat=mat)
    if back is not None: hi.at['mat'] = np.where(hi.at['side'] > .5, back, mat)
    return Part(name, hi, bind, lo=lo, dens=dens, **kw)

# ================================================================ sweeps: bars, handles, straps, blades with an axis
def bar(P, r, bind, name='bar', n=8, k=None, hi_n=28, flat=1., up=Z, mat=1, dens=1., twist=0, squash=None, cap=True, **kw):
    "round bar along points with radii (handles, horns, tusks, spikes, hair locks). n sides and k rings in the low poly"
    P = np.asarray(P, float); K = max(24, len(P) * 6); C = catmull(P, K) if len(P) > 2 else P[0] + (P[1] - P[0]) * np.linspace(0, 1, K)[:, None]; r = np.atleast_1d(r); R = np.interp(np.linspace(0, 1, K), np.linspace(0, 1, len(r)), r) if len(r) > 1 else np.full(K, r[0]); fl = np.interp(np.linspace(0, 1, K), np.linspace(0, 1, np.size(flat)), np.atleast_1d(flat)) if np.size(flat) > 1 else flat
    if len(r) > 2: R = curve1(np.linspace(0, 1, len(r)), r, np.linspace(0, 1, K))
    hi = tube(C, R, hi_n, fl, up, cap, twist, mat, squash); k = k or max(2, len(P)); i = np.linspace(0, K - 1, k + 1).round().astype(int); lo = tube(C[i], R[i], n, fl[i] if np.size(fl) > 1 else fl, up, cap, twist, squash=squash); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); w = 2 * np.pi * R.max() * (1 + np.mean(fl)) / 2
    lo.UV = _tube_uv(n, k + 1, w, L, len(lo.F), cap, lo); lo.chart = np.zeros(len(lo.F), int); return Part(name, hi, bind, lo=lo, dens=dens, **kw)
def _tube_uv(n, k, w, L, nf, cap, m):
    a = np.repeat(np.arange(n), k) / n * w; b = np.tile(np.linspace(0, L, k), n); uv = np.stack([a, b], 1); uv = np.r_[uv, [[w / 2, -w * .12], [w / 2, L + w * .12]]] if cap else uv; q = uv[m.F].copy(); main = m.F < n * k; x = q[..., 0]; wr = (np.where(main, x, np.nan)); wr = (np.nanmax(wr, 1) - np.nanmin(wr, 1)) > w * .5; x[wr] = np.where((x[wr] < w * .5) & main[wr], x[wr] + w, x[wr]); return q
def blade(L, prof, bind, name='blade', thick=.010, fuller=.35, mat=1, tip=.12, ridge=True, n=10, curve=0., dens=1.3, **kw):
    "straight or curved sword blade along +Z from the origin, edges at +-X. prof = half width table from guard to tip; fuller = groove width (fraction)"
    def outline(m):
        t = np.linspace(0, 1, m); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); tp = np.clip((1 - t) * L / (tip), 0, 1); w = w * np.sqrt(tp) if curve == 0 else w * tp ** .7; return t, w
    t, w = outline(40); c = curve * (t ** 2) * L; W = np.max(prof); P = np.r_[np.c_[c + w, t * L], np.c_[c - w, t * L][::-1][1:]]
    p = slab(P, bind, name, thick=thick, bevel=W * .55, edge=.0005, mat=mat, lo_step=L / n, lo_inner=1., step=.0045, dens=dens, simp=.0012, warp=lambda q: np.c_[q[:, 0], q[:, 2], q[:, 1]] * [1, -1, 1], **kw)
    if fuller: p.line(np.c_[c[2:30], np.zeros(28), (t * L)[2:30]], w=W * fuller, h=-thick * .16, soft=.9)
    return p
def strap(pts, bind, field=None, w=.035, thick=.006, off=.009, name='strap', mat=1, n=None, normal=None, closed=False, stitch=True, dens=1., smooth_=3., **kw):
    "leather belt along points; with a body field it is pressed onto the surface. w may be a table"
    P = np.asarray(pts, float); K = 64; C = catmull(np.r_[P, P[:1]] if closed else P, K + (1 if closed else 0))
    if field is not None:
        md = 'wrap' if closed else 'nearest'; O = C.mean(0)
        if field.at(O[None], .05)[0] < -.04:      # around the trunk: along rays from its middle, so nothing jumps over a ridge such as the trapezius or slips off the shoulder
            C = catmull(np.r_[P, P[:1]] if closed else P, 321); C = C[:-1] if closed else C; D = C - O; r0 = np.linalg.norm(D, axis=1); need = field.rays(np.broadcast_to(O, D.shape), D / r0[:, None], 0, .5, 200, first=True) + off; q = need
            for _ in range(5): q = np.maximum(ndimage.gaussian_filter1d(q, 5, mode=md), need)
            C = O + D / r0[:, None] * ndimage.gaussian_filter1d(q, 2, mode=md)[:, None]; C = np.r_[C, C[:1]] if closed else C
            l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; x = np.linspace(0, l[-1], K + (1 if closed else 0)); C = np.stack([np.interp(x, l, C[:, k]) for k in range(3)], 1)
        else:
            for _ in range(12):
                g = field.grad(C, .01); d = field.at(C, .05); C = C - g * np.clip(d - off, -.03, .03)[:, None]
                C = ndimage.gaussian_filter1d(C, smooth_ * .5, axis=0, mode='nearest') if not closed else C
        Nn = field.grad(C, .02); Nn = unit(ndimage.gaussian_filter1d(Nn, smooth_, axis=0, mode='nearest'))
    else: Nn = np.broadcast_to(unit(np.asarray(normal, float)), C.shape) if normal is not None else unit(C - C.mean(0))
    T = unit(np.gradient(C, axis=0)); Nn = unit(Nn - T * (Nn * T).sum(1, keepdims=True)); B = np.cross(T, Nn); wt = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, np.size(w)), np.atleast_1d(w)) / 2; f = [np.stack([C[:, i] for i in range(3)], 1), Nn, B]
    def S(u, v): g = lambda M: np.stack([np.interp(u, np.linspace(0, 1, len(C)), M[:, i]) for i in range(3)], -1); return g(C) + g(Nn) * (thick + .002 * (1 - (2 * v - 1) ** 2))[..., None] + g(B) * ((2 * v - 1) * np.interp(u, np.linspace(0, 1, len(C)), wt))[..., None]
    L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); p = plate(S, bind, name, nu=n or max(4, int(L / .07)), nv=1, thick=thick, lip=.004, mat=mat, dens=dens, out=lambda G: np.broadcast_to(np.stack([np.interp(np.linspace(0, 1, G.shape[0]), np.linspace(0, 1, len(C)), Nn[:, i]) for i in range(3)], -1)[:, None], G.shape), **kw)
    if stitch: p.trim(w=.0022, h=-.0010, at=.0045, line=False)
    p.curve = C; p.normals = Nn; return p
def buckle(c, x, n, bind, w=.05, h=.055, r=.0045, mat=1, name='buckle', tongue=True, tris=90, **kw):
    "rectangular frame buckle at c; x = direction of the strap, n = outward normal"
    x = unit(x); n = unit(n); y = np.cross(n, x); f = Field([-w, -h, -.02], [w, h, .02], .0022); R = np.stack([x, y, n], 1)
    f.box((0, 0, 0), (w / 2, h / 2, r * .9), r=r * .7, k=0); f.box((0, 0, 0), (w / 2 - r * 1.9, h / 2 - r * 1.9, .02), r=.004, k=.002, mode='sub')
    if tongue: f.cone((-w / 2 + r, 0, 0), (w / 2 - r, 0, r * .8), r * .75, r * .6, k=.001)
    m = f.mesh(mats=False).xf(R=R, t=np.asarray(c, float)); return Part(name, m, bind, tris=tris, mat=mat, **kw)

def rivet_ring(c, axis, r, n, start=0.):
    a = unit(axis); F = frame(a, X if abs(a[0]) < .9 else Y); t = np.arange(n) / n * 2 * np.pi + start; return np.asarray(c) + r * (np.cos(t)[:, None] * F[:, 0] + np.sin(t)[:, None] * F[:, 1])
def spike(base, d, L, r, bind, name='spike', mat=1, bend=0., n=6, k=2, up=Z, **kw):
    "conical spike or horn with a small collar"
    d = unit(d); b = np.asarray(base, float); s_ = np.asarray(up, float) * bend; return bar([b - d * r * .6, b + d * L * .1, b + d * L * .55 + s_ * L * .3, b + d * L + s_ * L], [r * 1.12, r, r * .55, r * .06], bind, name, n=n, k=k, mat=mat, **kw)
