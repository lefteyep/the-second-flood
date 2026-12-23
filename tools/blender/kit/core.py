"""kit.core: numpy mesh container, vector maths, noise, mesh helpers.
Axes (Blender): X = the figure's LEFT, -Y = front, Z = up.  Metres."""
import numpy as np
from scipy import ndimage, sparse
from scipy.spatial import cKDTree

A = lambda *a: np.array(a, dtype=np.float64)
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
FRONT = -Y

def unit(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return np.minimum(np.maximum(x, a), b)
def sstep(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def bump(x, c, w):
    "smooth hill of half width w around c, height 1"
    t = clamp(1 - np.abs(x - c) / w); return t * t * (3 - 2 * t)
def rot(axis, deg):
    a = unit(axis); t = np.radians(deg); c, s = np.cos(t), np.sin(t); x, y, z = a
    return np.array([[c+x*x*(1-c), x*y*(1-c)-z*s, x*z*(1-c)+y*s], [y*x*(1-c)+z*s, c+y*y*(1-c), y*z*(1-c)-x*s], [z*x*(1-c)-y*s, z*y*(1-c)+x*s, c+z*z*(1-c)]])
def euler(rx=0, ry=0, rz=0): return rot(Z, rz) @ rot(Y, ry) @ rot(X, rx)
def frame(z, x):
    "3x3 with columns x', y', z':  z' along z, x' as close to x as possible"
    z = unit(z); x = np.asarray(x, float); x = unit(x - z * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
def catmull(P, n):
    "smooth curve through points P (k,d), n samples"
    P = np.asarray(P, float)
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    from scipy.interpolate import PchipInterpolator, CubicSpline
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5 + 1e-9)]
    return CubicSpline(d / d[-1], P)(np.linspace(0, 1, n))
def curve1(xs, ys, x):
    "monotone smooth interpolation of a table"
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs, ys, extrapolate=False)(np.clip(x, xs[0], xs[-1]))

# ---------------------------------------------------------------- noise (seamless in 3D)
class _Noise:
    def __init__(s, seed=7, n=64):
        g = np.random.default_rng(seed); s.n = n
        s.t = ndimage.gaussian_filter(g.random((n, n, n)), .85, mode='wrap').astype(np.float32); s.t = (s.t - s.t.mean()) / s.t.std()
    def __call__(s, P, scale, off=0):
        q = (np.asarray(P, np.float32) / scale + off).T % s.n
        return ndimage.map_coordinates(s.t, q, order=1, mode='grid-wrap')
_N = None
def noise(P, scale, off=0):
    "value noise, mean 0, std about 1, feature size = scale (m)"
    global _N
    if _N is None: _N = _Noise()
    return _N(P, scale, off)
def fbm(P, scale, octaves=4, gain=.5, off=0):
    s = 0; a = 1; t = 0
    for i in range(octaves): s = s + a * noise(P, scale / 2**i, off + 13.7 * i); t += a * a; a *= gain
    return s / t ** .5

# ---------------------------------------------------------------- mesh
class Mesh:
    """V (n,3), F (m,3) triangles, at: per vertex attributes (n,) or (n,k), N normals.
    Attributes the materials know: 'uv' (metres along the surface), 'edge' (metres to the open border), 'mat' (id), 't' (0..1 along the part)."""
    def __init__(s, V, F, **at):
        s.V = np.asarray(V, np.float64).reshape(-1, 3); s.F = np.asarray(F, np.int64).reshape(-1, 3); s.at = {k: np.asarray(v) for k, v in at.items()}; s._N = None
        s.UV = None; s.chart = None     # low poly only: (m,3,2) uv in metres and (m,) chart id
    def copy(s):
        m = Mesh(s.V.copy(), s.F.copy(), **{k: v.copy() for k, v in s.at.items()})
        if s.UV is not None: m.UV = s.UV.copy(); m.chart = s.chart.copy()
        return m
    @property
    def N(s):
        if s._N is None: s._N = vnormals(s.V, s.F)
        return s._N
    def xf(s, R=None, t=None, scale=None):
        m = s.copy()
        if scale is not None: m.V = m.V * np.asarray(scale)
        if R is not None: m.V = m.V @ np.asarray(R).T
        if t is not None: m.V = m.V + np.asarray(t)
        d = (np.prod(np.asarray(scale) * np.ones(3)) if scale is not None else 1) * (np.linalg.det(R) if R is not None else 1)
        if d < 0: m.flip()
        return m
    def flip(s):
        s.F = s.F[:, ::-1].copy(); s._N = None
        if s.UV is not None: s.UV = s.UV[:, ::-1].copy()
        return s
    def mirror(s): return s.xf(scale=(-1, 1, 1))
    def warp(s, fn):
        m = s.copy(); m.V = np.asarray(fn(m.V), float); return m
    def set(s, **at):
        for k, v in at.items():
            v = np.asarray(v); s.at[k] = np.broadcast_to(v, (len(s.V),) + v.shape[1:] if v.ndim else (len(s.V),)).copy()
        return s
    def area(s): 
        a = s.V[s.F]; return .5 * np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)

def join(ms):
    ms = [m for m in ms if m is not None and len(m.F)]
    keys = set().union(*[m.at.keys() for m in ms]); V = []; F = []; at = {k: [] for k in keys}; n = 0; uv = []; ch = []; c0 = 0
    for m in ms:
        V.append(m.V); F.append(m.F + n); n += len(m.V)
        for k in keys:
            ref = next(q.at[k] for q in ms if k in q.at)
            at[k].append(m.at[k] if k in m.at else np.full((len(m.V),) + ref.shape[1:], 1. if k == 'edge' else 0, dtype=ref.dtype))
        if m.UV is not None: uv.append(m.UV); ch.append(m.chart + c0); c0 += m.chart.max() + 1
    r = Mesh(np.concatenate(V), np.concatenate(F), **{k: np.concatenate(v) for k, v in at.items()})
    if uv and len(uv) == len(ms): r.UV = np.concatenate(uv); r.chart = np.concatenate(ch)
    return r

def vnormals(V, F):
    a = V[F]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); N = np.zeros_like(V)
    e = [unit(a[:, (i + 1) % 3] - a[:, i]) for i in range(3)]
    fn = unit(n)
    for i in range(3):
        ang = np.arccos(np.clip(-(e[i] * e[(i + 2) % 3]).sum(1), -1, 1))
        for k in range(3): N[:, k] += np.bincount(F[:, i], fn[:, k] * ang, len(V))
    return unit(N)

def adj(F, n):
    i = np.concatenate([F[:, 0], F[:, 1], F[:, 2], F[:, 1], F[:, 2], F[:, 0]]); j = np.concatenate([F[:, 1], F[:, 2], F[:, 0], F[:, 0], F[:, 1], F[:, 2]])
    a = sparse.coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); a.data[:] = 1
    d = np.asarray(a.sum(1)).ravel(); return sparse.diags(1 / np.maximum(d, 1)) @ a

def smooth(m, it=3, lam=.5, mu=-.52, mask=None):
    "Taubin smoothing (keeps the volume)"
    L = adj(m.F, len(m.V)); V = m.V.copy(); w = 1 if mask is None else mask[:, None]
    for _ in range(it):
        V = V + lam * w * (L @ V - V)
        if mu: V = V + mu * w * (L @ V - V)
    r = m.copy(); r.V = V; return r

def curvature(m, scale=.012):
    "signed mean curvature-like value per vertex, blurred over about `scale` metres; + = convex edge, - = groove. Unit about 1/m"
    L = adj(m.F, len(m.V)); N = m.N; e = np.linalg.norm(m.V[m.F[:, 0]] - m.V[m.F[:, 1]], axis=1).mean()
    d = m.V - L @ m.V; c = (d * N).sum(1) * 4 / max(e, 1e-5) ** 2
    for _ in range(int(clamp((scale / e) ** 2, 1, 40))): c = L @ c * .6 + c * .4
    return c

# ---------------------------------------------------------------- param grids
def grid_faces(nu, nv, closed_u=False):
    i = np.arange(nu - (0 if closed_u else 1)); j = np.arange(nv - 1); I, J = np.meshgrid(i, j, indexing='ij'); I2 = (I + 1) % nu
    a, b, c, d = I * nv + J, I2 * nv + J, I2 * nv + J + 1, I * nv + J + 1
    return np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])

def tube(P, r, n=12, flat=1., up=Z, cap=True, twist=0., mat=None, squash=None):
    """Swept round/oval bar through points P (k,3) with radii r (k,). flat = width/thickness ratio; `up` fixes the thin direction."""
    P = np.asarray(P, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), (k,)); fl = np.broadcast_to(np.asarray(flat, float), (k,))
    T = unit(np.gradient(P, axis=0)); up = np.asarray(up, float); S = []
    x = unit(np.cross(up, T[0]) if abs(unit(up) @ T[0]) < .97 else np.cross(X + .01, T[0]))
    for i in range(k): x = unit(x - T[i] * (x @ T[i])); S.append(x)
    S = np.array(S); B = np.cross(T, S); a = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None] + (np.linspace(0, twist, k))[None]
    c, s = np.cos(a)[..., None], np.sin(a)[..., None]
    if squash: c = np.sign(c) * np.abs(c) ** squash; s = np.sign(s) * np.abs(s) ** squash
    V = P[None] + (r * fl)[None, :, None] * c * S[None] + r[None, :, None] * s * B[None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays((a % (2*np.pi)) * r.mean() * (1 + fl.mean()) / 2, L[None]), -1)
    F = grid_faces(n, k, True); V = V.reshape(-1, 3); uv = uv.reshape(-1, 2); t = np.tile(L / max(L[-1], 1e-9), n)
    if cap:
        o = len(V); V = np.concatenate([V, P[:1] - T[:1] * r[0] * .35, P[-1:] + T[-1:] * r[-1] * .35]); uv = np.concatenate([uv, uv[:1], uv[k-1:k]]); t = np.r_[t, 0, 1]
        i = np.arange(n); j = (i + 1) % n
        F = np.concatenate([F, np.stack([np.full(n, o), j * k, i * k], 1), np.stack([np.full(n, o + 1), i * k + k - 1, j * k + k - 1], 1)])
    m = Mesh(V, F, uv=uv, t=t)
    # orientation check
    if (m.N[:n*k] * (V[:n*k] - np.tile(P, (n, 1)))).sum() < 0: m.flip()
    if mat is not None: m.set(mat=mat)
    return m
