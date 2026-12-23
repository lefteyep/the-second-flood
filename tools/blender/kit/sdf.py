"""kit.sdf: sculpting with signed distance fields on a sparse-evaluated grid. Prims are blended with a smooth union (k in metres):
small k (4-8 mm) leaves a crease between muscles, big k (25-50 mm) melts them together."""
import numpy as np
from scipy import ndimage
from skimage import measure
from .core import *

BIG = 9.
class Field:
    def __init__(s, lo, hi, h=.007):
        s.lo = np.asarray(lo, float); s.h = h; s.n = np.ceil((np.asarray(hi, float) - s.lo) / h).astype(int) + 1
        s.D = np.full(s.n, BIG, np.float32); s.M = np.zeros(s.n, np.uint8); s.mir = False; s.pad = .03; s.ops = []
    # -- evaluation inside a bounding box only
    def _box(s, a, b, pad):
        i0 = np.maximum(np.floor((np.minimum(a, b) - pad - s.lo) / s.h).astype(int), 0); i1 = np.minimum(np.ceil((np.maximum(a, b) + pad - s.lo) / s.h).astype(int) + 1, s.n)
        if (i1 <= i0).any(): return None, None
        ax = [np.arange(i0[k], i1[k], dtype=np.float32) * s.h + np.float32(s.lo[k]) for k in range(3)]
        return tuple(slice(i0[k], i1[k]) for k in range(3)), np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    def op(s, fn, a, b, k=.01, mode='add', mat=None, mir=None):
        """fn(P)->distance, a..b bounding box of the shape, k blend radius, mode add|sub|int, mat = material id painted where the shape wins"""
        a = np.asarray(a, float); b = np.asarray(b, float); m = s.mir if mir is None else mir
        if m:
            fx = np.array([-1, 1, 1.], np.float32); s.op(fn, a, b, k, mode, mat, False)
            return s.op(lambda P: fn(P * fx), a * [-1, 1, 1], b * [-1, 1, 1], k, mode, mat, False)
        s.ops.append((fn, a, b, k, mode, mat))
        sl, P = s._box(np.minimum(a, b), np.maximum(a, b), k + s.pad)
        if sl is None: return s
        d = fn(P).astype(np.float32); o = s.D[sl]
        if mode == 'add':
            h = np.maximum(k - np.abs(o - d), 0) / max(k, 1e-6); r = np.minimum(o, d) - h * h * k * .25
            if mat is not None: s.M[sl] = np.where(d < o, mat, s.M[sl])
        else:
            d2 = -d if mode == 'sub' else d
            h = np.maximum(k - np.abs(o - d2), 0) / max(k, 1e-6); r = np.maximum(o, d2) + h * h * k * .25
            if mat is not None: s.M[sl] = np.where((d2 > o - s.h) & (r < s.h*2), mat, s.M[sl])
        s.D[sl] = r; return s
    # -- primitives
    def ball(s, c, r, **k): c = np.asarray(c, float); return s.op(lambda P: np.linalg.norm(P - c.astype(np.float32), axis=-1) - r, c - r, c + r, **k)
    def ell(s, c, r, R=None, **k):
        "ellipsoid: centre, 3 radii, optional 3x3 rotation (columns = its axes)"
        c = np.asarray(c, float); r = np.asarray(r, float); R = np.eye(3) if R is None else R; e = np.sqrt(((R * r) ** 2).sum(1)); rf = r.astype(np.float32); c32 = c.astype(np.float32); R32 = R.astype(np.float32)
        def f(P):
            q = (P - c32) @ R32 / rf; k0 = np.sqrt(np.einsum('...i,...i', q, q)); q /= rf; k1 = np.sqrt(np.einsum('...i,...i', q, q)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        return s.op(f, c - e, c + e, **k)
    def cone(s, a, b, ra, rb=None, flat=None, up=None, **k):
        "capsule with two radii; flat<1 squeezes it along `up`"
        rb = ra if rb is None else rb; a = np.asarray(a, float); b = np.asarray(b, float); d = b - a; L2 = max(d @ d, 1e-12); m = max(ra, rb); a3, d3 = a.astype(np.float32), d.astype(np.float32)
        u = None if flat is None else unit(np.asarray(up, float) - d * (np.asarray(up, float) @ d) / L2).astype(np.float32)
        def f(P):
            q = P - a3; t = np.clip(q @ d3 / np.float32(L2), 0, 1); w = q - t[..., None] * d3
            if u is not None: h = w @ u; w = w + (h * np.float32(1 / flat - 1))[..., None] * u
            v = np.linalg.norm(w, axis=-1) - (ra + (rb - ra) * t)
            return v * np.float32(1 if u is None else max(flat, .5))
        return s.op(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **k)
    def muscle(s, pts, radii, flat=1., up=FRONT, n=12, **k):
        "spindle along a smooth curve; radii table along it; flat squeezes thickness along `up`"
        C = catmull(pts, n).astype(np.float32); T = np.linspace(0, 1, 65); r = (curve1(np.linspace(0, 1, len(radii)), radii, T) if len(radii) > 2 else np.linspace(radii[0], radii[-1], 65)).astype(np.float32)
        up = np.asarray(up, float); R = max(radii)
        def f(P):
            best = None; U = None                                   # nearest point of the centre line first, radius afterwards: no scallops
            for i in range(n - 1):
                a, d = C[i], C[i + 1] - C[i]; L2 = max(float(d @ d), 1e-12); q = P - a; t = np.clip(q @ d / np.float32(L2), 0, 1); w = q - t[..., None] * d
                if flat != 1:
                    u = up - d * (up @ d) / L2; u = (u / max(np.linalg.norm(u), 1e-9)).astype(np.float32); w = w + ((w @ u) * np.float32(1 / flat - 1))[..., None] * u
                v = np.einsum('...i,...i', w, w); x = i + t
                if best is None: best, U = v, x
                else: q = v < best; best = np.where(q, v, best); U = np.where(q, x, U)
            U = U * np.float32(64 / (n - 1)); j = np.minimum(U.astype(np.int32), 63); best = np.sqrt(best) - (r[j] + (r[j + 1] - r[j]) * (U - j))
            return best * np.float32(max(min(flat, 1), .5))
        return s.op(f, C.min(0) - R, C.max(0) + R, **k)
    def box(s, c, half, R=None, r=.004, **k):
        "rounded box"
        c = np.asarray(c, float); half = np.asarray(half, float); R = np.eye(3) if R is None else R; e = np.abs(R) @ half
        def f(P):
            q = np.abs((P - c.astype(np.float32)) @ R.astype(np.float32)) - (half - r).astype(np.float32); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
        return s.op(f, c - e, c + e, **k)
    def cyl(s, a, b, ra, rb=None, r=.003, **k):
        "cylinder / cone frustum with flat ends and rounded rims"
        rb = ra if rb is None else rb; a = np.asarray(a, float); b = np.asarray(b, float); L = np.linalg.norm(b - a); d = ((b - a) / L); m = max(ra, rb)
        def f(P):
            q = P - a.astype(np.float32); t = q @ d.astype(np.float32); rad = np.linalg.norm(q - t[..., None] * d.astype(np.float32), axis=-1); R = ra + (rb - ra) * np.clip(t / L, 0, 1)
            x = rad - R + r; y = np.abs(t - L / 2) - L / 2 + r; return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r
        return s.op(f, np.minimum(a, b) - m, np.maximum(a, b) + m, **k)
    def torus(s, c, axis, R, r, **k):
        c = np.asarray(c, float); a = unit(axis)
        def f(P): q = P - c.astype(np.float32); h = q @ a.astype(np.float32); rad = np.linalg.norm(q - h[..., None] * a.astype(np.float32), axis=-1); return np.hypot(rad - R, h) - r
        return s.op(f, c - R - r, c + R + r, **k)
    def cut(s, p, n, k=.003, mat=None):
        "keep the side of the plane (point p) that lies against the normal n"
        p = np.asarray(p, np.float32); n = unit(n).astype(np.float32); hi = s.lo + (s.n - 1) * s.h
        return s.op(lambda P: (P - p) @ n, s.lo, hi, k=k, mode='int', mat=mat, mir=False)
    def fn(s, f, a, b, **k): return s.op(f, a, b, **k)
    def displace(s, f, a=None, b=None):
        "D -= f(P) near the surface (f = outward height in metres)"
        hi = s.lo + (s.n - 1) * s.h; sl, P = s._box(s.lo if a is None else a, hi if b is None else b, 0); m = np.abs(s.D[sl]) < .05
        d = s.D[sl]; d[m] -= f(P[m]).astype(np.float32); s.D[sl] = d; s.ops.append(('disp', f, a, b)); return s
    def refine(s, lo, hi, h):
        "the same sculpture replayed on a finer grid inside a box (face, hands)"
        g = Field(lo, hi, h); far = 5.
        for o in s.ops:
            if o[0] == 'disp': g.displace(o[1], o[2], o[3])
            elif o[4] == 'int' and np.all(np.abs(o[2] - s.lo) < 1e-6): g.op(o[0], g.lo - .1, g.lo + g.n * h + .1, *o[3:], mir=False)
            else: g.op(o[0], o[1], o[2], *o[3:], mir=False)
        return g
    def multires(s, boxes):
        "mesh of the whole field with finer patches: boxes = [(lo, hi, h)].  High poly only (patches are not stitched)"
        m = s.mesh(); keep = np.ones(len(m.F), bool); c = m.V[m.F].mean(1); out = []
        for lo, hi, h in boxes:
            lo = np.asarray(lo, float); hi = np.asarray(hi, float); keep &= ~((c > lo) & (c < hi)).all(1); f = s.refine(lo - .012, hi + .012, h).mesh(); q = f.V[f.F].mean(1); f.F = f.F[((q > lo) & (q < hi)).all(1)]; out.append(f)
        m.F = m.F[keep]; return join([m] + out)
    def like(s): "empty field on the same grid"; g = Field(s.lo, s.lo + 1, s.h); g.n = s.n.copy(); g.D = np.full(s.n, BIG, np.float32); g.M = np.zeros(s.n, np.uint8); g.mir = s.mir; return g
    def merge(s, o): "hard union with a field on the same grid (keeps its materials)"; s.M = np.where(o.D < s.D, o.M, s.M); s.D = np.minimum(s.D, o.D); return s
    # -- queries
    def at(s, P, fill=BIG):
        q = ((np.asarray(P) - s.lo) / s.h).reshape(-1, 3).T; return ndimage.map_coordinates(s.D, q, order=1, mode='constant', cval=fill).reshape(np.shape(P)[:-1])
    def grad(s, P, e=None):
        e = e or s.h; P = np.asarray(P, float); return unit(np.stack([s.at(P + v * e) - s.at(P - v * e) for v in np.eye(3)], -1))
    def solid(s, off=0.):
        "fills in true distances far from the surface (needed for big offsets and for ray queries)"
        i = s.D < off; d = (ndimage.distance_transform_edt(~i) - ndimage.distance_transform_edt(i)) * s.h; m = np.abs(s.D) > 2 * s.h; r = s.D.copy(); r[m] = d[m] + off; g = Field.__new__(Field); g.__dict__ = dict(s.__dict__); g.D = r.astype(np.float32); return g
    def rays(s, O, dirs, off=0., rmax=.6, n=90, first=False):
        "outermost crossing radius along rays O + dir*r (first=True: the first exit from inside, for limbs)"
        if first:
            O = np.asarray(O, float); dirs = np.asarray(dirs, float); r = np.linspace(0, rmax, n); v = s.at(O[..., None, :] + dirs[..., None, :] * r[:, None]) - off; o = v > 0; k = np.maximum(np.where(o.any(-1), o.argmax(-1), n - 1), 1); a = np.take_along_axis(v, (k - 1)[..., None], -1)[..., 0]; b = np.take_along_axis(v, k[..., None], -1)[..., 0]; return r[k - 1] + (r[1] - r[0]) * np.clip(np.where((a < 0) & (b > 0), -a / np.maximum(b - a, 1e-9), 0), 0, 1)
        O = np.asarray(O, float); dirs = np.asarray(dirs, float); r = np.linspace(rmax, 0, n); v = s.at(O[..., None, :] + dirs[..., None, :] * r[:, None]) - off
        ins = v < 0; k = np.where(ins.any(-1), ins.argmax(-1), n - 1); k = np.maximum(k, 1); a = np.take_along_axis(v, (k - 1)[..., None], -1)[..., 0]; b = np.take_along_axis(v, k[..., None], -1)[..., 0]
        t = np.where((a > 0) & (b < 0), a / np.maximum(a - b, 1e-9), 1.); return np.where(ins.any(-1), r[k - 1] + (r[1] - r[0]) * t, 0.)
    def copy(s): g = Field.__new__(Field); g.__dict__ = dict(s.__dict__); g.D = s.D.copy(); g.M = s.M.copy(); g.ops = list(s.ops); return g
    def shell(s, thick):
        "hollow it: keeps the outside, wall `thick`"
        s.D = np.maximum(s.D, -(s.D + thick)); return s
    # -- meshing
    def mesh(s, level=0., it=4, mats=True):
        D = np.pad(s.D, 1, constant_values=BIG); V, F, N, _ = measure.marching_cubes(np.clip(D, -3 * s.h + level, 3 * s.h + level), level)
        V = V * s.h + s.lo - s.h; m = Mesh(V, F[:, ::-1])
        g = s.grad(m.V, s.h)
        if (m.N * g).sum() < 0: m.flip()
        m = smooth(m, it) if it else m
        if mats:
            q = np.clip(np.round((m.V - m.N * s.h * .6 - s.lo) / s.h).astype(int), 0, s.n - 1); m.set(mat=s.M[tuple(q.T)].astype(np.int64))
        return m
