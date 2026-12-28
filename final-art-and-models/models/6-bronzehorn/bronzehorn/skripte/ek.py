"""elfkit: high-poly modelling helpers (numpy). Metres, Z up, figure faces +X, left = +Y."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
from scipy.sparse import coo_matrix
from PIL import Image, ImageDraw
Q = 1.0            # detail factor (preview < 1)
F = np.float32
def A(*a): return np.array(a, dtype=float)
def nrm(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def lerp(a, b, t): return a+(b-a)*t
def sst(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def hexc(h):       # sRGB hex -> linear
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
# ---------- noise
_rng = np.random.default_rng(7); _N = 48
_lat = _rng.random((_N, _N, _N)).astype(F)
def noise(p, f=1., seed=0):
    q = np.asarray(p)*f+seed*7.31; i = np.floor(q); t = q-i; q = i+t*t*(3-2*t)
    return map_coordinates(_lat, np.moveaxis(q, -1, 0) % _N, order=1, mode='grid-wrap')*2-1
def fbm(p, f=1., o=4, seed=0, g=.5):
    s = 0; a = 1; n = 0
    for k in range(o): s = s+a*noise(p, f*2**k, seed+k*3); n += a; a *= g
    return s/n
def ridged(p, f=1., o=3, seed=0):
    s = 0; a = 1; n = 0
    for k in range(o): s = s+a*(1-np.abs(noise(p, f*2**k, seed+k*5))); n += a; a *= .5
    return s/n
# ---------- splines
def spline(pts, n):
    P = np.asarray(pts, float); m = len(P)
    if m == 2: return P[0]+(P[1]-P[0])*np.linspace(0, 1, n)[:, None]
    from scipy.interpolate import CubicSpline
    d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1), 1e-5)**.5)]
    return CubicSpline(d/d[-1], P, bc_type='natural')(np.linspace(0, 1, n))
def crv(x, xs, ys):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs, ys)(np.clip(x, xs[0], xs[-1]))
# ---------- parts
class Part:
    def __init__(s, v, f, col, rough=.6, metal=0., team=0., glow=0., bone='chest', name=''):
        s.v = np.asarray(v, float).reshape(-1, 3); s.f = np.asarray(f, int); n = len(s.v)
        ex = lambda a, k=None: np.broadcast_to(np.asarray(a, float), (n, k) if k else (n,)).copy()
        s.col = ex(col, 3); s.rough = ex(rough); s.metal = ex(metal); s.team = ex(team); s.glow = ex(glow)
        s.bone = bone; s.name = name
    def copy(s, v=None, flip=False):
        import copy; p = copy.deepcopy(s)
        if v is not None: p.v = v
        if flip: p.f = p.f[:, ::-1]
        return p
    def mirror(s, bone=None):
        p = s.copy(s.v*[1, -1, 1], flip=True)
        b = bone or s.bone
        if isinstance(b, str) and b[-1] in 'LR' and b[-2:] not in ('BR',): b = b[:-1]+('R' if b[-1] == 'L' else 'L')
        p.bone = b; return p
    def orient(s):
        f = s.f; a, b, c = s.v[f[:, 0]], s.v[f[:, 1]], s.v[f[:, 2]]; V = (a*np.cross(b, c)).sum()
        if f.shape[1] == 4: V += (a*np.cross(c, s.v[f[:, 3]])).sum()
        if V < 0: s.f = f[:, ::-1]
        return s
    def smooth(s, it=2):
        f = s.f; k = f.shape[1]; i = f.ravel(); j = np.roll(f, -1, 1).ravel(); n = len(s.v)
        M = coo_matrix((np.ones(2*len(i)), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr(); d = np.maximum(np.asarray(M.sum(1)).ravel(), 1)[:, None]
        for q in range(it):
            for w in (.5, -.52): s.v = s.v+w*(M@s.v/d-s.v)
        return s
    def normals(s):
        f = s.f; a = s.v[f[:, 0]]; n = np.cross(s.v[f[:, 1]]-a, s.v[f[:, 2]]-a)
        if f.shape[1] == 4: n = n+np.cross(s.v[f[:, 2]]-a, s.v[f[:, 3]]-a)
        N = np.zeros_like(s.v)
        for k in range(f.shape[1]):
            for c in range(3): N[:, c] += np.bincount(f[:, k], n[:, c], len(s.v))
        return nrm(N)
    def curv(s, it=2):
        f = s.f; k = f.shape[1]; i = np.concatenate([f[:, j] for j in range(k)]); j = np.concatenate([f[:, (q+1) % k] for q in range(k)])
        n = len(s.v); M = coo_matrix((np.ones(2*len(i)), (np.r_[i, j], np.r_[j, i])), (n, n)).tocsr()
        d = np.maximum(np.asarray(M.sum(1)).ravel(), 1); L = lambda x: (M@x)/(d if x.ndim == 1 else d[:, None])
        x = s.v
        for _ in range(it): x = L(x)
        c = ((s.v-x)*s.normals()).sum(1); e = np.linalg.norm(s.v[f[:, 0]]-s.v[f[:, 1]], axis=1).mean()
        return L(L(c))/e
    def wear(s, edge, amt=.6, gain=6., erough=None, cav=.55, nf=60):
        c = s.curv(3)*gain; n = noise(s.v, nf)*.5+.5
        e = np.clip(c*1.2-.25+.35*(n-.5), 0, 1)*amt; k = np.clip(-c, 0, 1)*cav
        s.col = lerp(s.col, np.asarray(edge), e[:, None])*(1-k)[:, None]
        s.rough = np.clip(lerp(s.rough, s.rough if erough is None else erough, e)+k*.25, .05, 1)
        s.team = s.team*(1-e); return s
    def mott(s, amt=.2, f=9, seed=0):
        s.col = np.clip(s.col*(1+amt*fbm(s.v, f, 5, seed))[:, None], 0, 1)
        s.rough = np.clip(s.rough*(1+amt*.7*fbm(s.v, f*2.3, 4, seed+5)), .05, 1); return s
    def dirt(s, z0, z1, col=hexc('#3a3128'), amt=.75):
        m = (1-sst(z0, z1, s.v[:, 2]+.05*fbm(s.v, 14, 4, 3)))*amt
        s.col = lerp(s.col, col, m[:, None]); s.rough = lerp(s.rough, .95, m); s.metal *= 1-m; s.team *= 1-m; return s
    def xf(s, R, t): s.v = s.v@np.asarray(R).T+t; return s
def grid_f(nu, nv, wu=False, wv=False, flip=False, o=0):
    i = np.arange(nu if wu else nu-1); j = np.arange(nv if wv else nv-1); I, J = np.meshgrid(i, j, indexing='ij')
    a = I*nv+J; b = ((I+1) % nu)*nv+J; c = ((I+1) % nu)*nv+(J+1) % nv; d = I*nv+(J+1) % nv
    f = np.stack([a, b, c, d], -1).reshape(-1, 4)+o; return f[:, ::-1] if flip else f
def gnormals(P, wu=False):
    if wu:
        du = np.roll(P, -1, 0)-np.roll(P, 1, 0)
    else: du = np.gradient(P, axis=0)
    dv = np.gradient(P, axis=1); return nrm(np.cross(du, dv))
def sheet(P, th=.004, disp=None, wu=False, flip=False, edge=None, col=(.5, .5, .5), rough=.6, metal=0., team=0., glow=0., bone='chest', icol=None, c=None, **k):
    """Surface P[nu,nv,3] with thickness; normal = du x dv (or flipped). disp = relief height. Edge is rounded."""
    P = np.asarray(P, float); nu, nv = P.shape[:2]; 
    if c is not None: flip = (gnormals(P, wu)*(P-np.asarray(c, float))).sum() < 0
    N = gnormals(P, wu)*(-1 if flip else 1)
    # distance to border in metres
    lu = np.r_[np.zeros((1, nv)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]; lv = np.c_[np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)]
    d = np.minimum(lv, lv[:, -1:]-lv)
    if not wu: d = np.minimum(d, np.minimum(lu, lu[-1:]-lu))
    r = edge or th*.6; b = np.sqrt(np.clip(1-(1-np.clip(d/r, 0, 1))**2, 0, 1))
    h = th/2*(.12+.88*b); D = 0 if disp is None else disp*b
    out = P+N*(h+D)[..., None]; inn = P-N*h[..., None]
    n = nu*nv; ex = lambda a, kk=None: np.broadcast_to(np.asarray(a, float), (nu, nv, kk) if kk else (nu, nv)).reshape(n, *([kk] if kk else []))
    C = ex(col, 3); ci = C*.55 if icol is None else ex(icol, 3)
    f = [grid_f(nu, nv, wu, False, flip), grid_f(nu, nv, wu, False, not flip, n)]
    def rim(ix, cl, fl):
        a = ix; b2 = np.roll(ix, -1) if cl else ix[1:]; a = a if cl else a[:-1]
        q = np.stack([a, a+n, b2+n, b2], -1); f.append(q[:, ::-1] if fl else q)
    I = np.arange(n).reshape(nu, nv); rim(I[:, 0], wu, flip); rim(I[:, -1], wu, not flip)
    if not wu: rim(I[0], False, not flip); rim(I[-1], False, flip)
    d2 = lambda a: np.r_[ex(a), ex(a)]
    return Part(np.r_[out.reshape(-1, 3), inn.reshape(-1, 3)], np.concatenate(f), np.r_[C, ci], d2(rough), d2(metal), np.r_[ex(team), ex(team)*(0 if icol is not None else 1)], d2(glow), bone, **k).orient()
def frames(C, up=(0, 0, 1)):
    T = nrm(np.gradient(C, axis=0)); u = np.asarray(up, float); X = np.zeros_like(C); x = np.cross(u, T[0])
    if np.linalg.norm(x) < 1e-3: x = np.cross([1, 0, 0.], T[0])
    x = x/np.linalg.norm(x)
    for i in range(len(C)): x = x-T[i]*(x@T[i]); x = x/np.linalg.norm(x); X[i] = x
    return T, X, np.cross(T, X)
def tube(pts, r, n=80, m=16, flat=1., up=(0, 0, 1), disp=None, raw=False, cap=True, **k):
    """Sweep along spline. r: scalar | list along length | f(t). flat: width/height ratio."""
    n = max(6, int(n*Q)); m = max(6, int(m*Q)); C = np.asarray(pts, float) if raw else spline(pts, n); n = len(C)
    t = np.linspace(0, 1, n); R = r(t) if callable(r) else (np.interp(t, np.linspace(0, 1, len(r)), r) if np.ndim(r) else np.full(n, r))
    R = np.broadcast_to(np.asarray(R, float), (n,)); T, X, Y = frames(C, up); a = np.linspace(0, 2*np.pi, m, endpoint=False)
    aa, tt = np.meshgrid(a, t); RR = R[:, None]*np.ones(m)
    if disp is not None: RR = RR+disp(tt, aa)
    V = C[:, None]+X[:, None]*(RR*np.cos(aa)*flat)[..., None]+Y[:, None]*(RR*np.sin(aa))[..., None]
    f = [grid_f(n, m, False, True, True)]; V = V.reshape(-1, 3)
    if cap:
        V = np.r_[V, [C[0]-T[0]*R[0]*.3, C[-1]+T[-1]*R[-1]*.3]]; i = np.arange(m); j = (i+1) % m; a0 = n*m
        f += [np.stack([np.full(m, a0), j, i, i], -1), np.stack([np.full(m, a0+1), i+(n-1)*m, j+(n-1)*m, j+(n-1)*m], -1)]
    p = Part(V, np.concatenate(f), k.pop('col', (.5,)*3), **k).orient(); p.rmax = float(np.max(R)); p.t = np.r_[np.repeat(t, m), 0, 1] if cap else np.repeat(t, m); p.a = np.r_[np.tile(a, n), 0, 0] if cap else np.tile(a, n)
    return p
# ---------- sdf
class G:
    """Point grid for SDF modelling."""
    def __init__(s, lo, hi, vox):
        s.vox = vox/Q; s.lo = np.asarray(lo, float); n = np.ceil((np.asarray(hi)-s.lo)/s.vox).astype(int)+1
        ax = [(s.lo[i]+np.arange(n[i])*s.vox).astype(F) for i in range(3)]; s.n = n
        s.X, s.Y, s.Z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]
        s.d = np.full(n, 1e3, F)
    def P(s): return np.stack(np.broadcast_arrays(s.X, s.Y, s.Z), -1)
    def ball(s, c): return np.sqrt((s.X-c[0])**2+(s.Y-c[1])**2+(s.Z-c[2])**2)
    def ell(s, c, r, R=None):
        x, y, z = s.X-c[0], s.Y-c[1], s.Z-c[2]
        if R is not None: R = np.asarray(R, F); x, y, z = [R[0, i]*x+R[1, i]*y+R[2, i]*z for i in range(3)]
        a = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)
        return (a*(a-1)/np.maximum(b, 1e-6)).astype(F)
    def cap(s, a, b, ra, rb=None, sq=None):
        a = np.asarray(a, float); b = np.asarray(b, float); rb = ra if rb is None else rb; u = b-a; L = u@u
        x, y, z = s.X-a[0], s.Y-a[1], s.Z-a[2]; t = np.clip((x*u[0]+y*u[1]+z*u[2])/L, 0, 1)
        return (np.sqrt((x-t*u[0])**2+(y-t*u[1])**2+(z-t*u[2])**2)-(ra+(rb-ra)*t)).astype(F)
    def add(s, d, k=.01): s.d = smin(s.d, d, k); return s
    def sub(s, d, k=.01): s.d = -smin(-s.d, d, k); return s
    def mesh(s, col=(.5,)*3, **k):
        from skimage.measure import marching_cubes
        d = np.pad(s.d, 1, constant_values=1.)
        v, f, _, _ = marching_cubes(d, 0., allow_degenerate=True); p = Part((v-1)*s.vox+s.lo, f, col, **k).orient(); return p.smooth(2)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); i = 'xyz'.index(ax); R = np.eye(3); j, k = (i+1) % 3, (i+2) % 3
    R[j, j] = c; R[k, k] = c; R[j, k] = -s; R[k, j] = s; return R
# ---------- 2D signs as signed distance (unit square 0..1, u right, v up)
def sign(polys, n=1024, holes=()):
    im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im)
    for p in polys: d.polygon([(x*n, (1-y)*n) for x, y in p], fill=255)
    for p in holes: d.polygon([(x*n, (1-y)*n) for x, y in p], fill=0)
    m = np.asarray(im) > 127; return ((distance_transform_edt(m)-distance_transform_edt(~m))/n).astype(F)
def samp(S, u, v):
    n = S.shape[0]; return map_coordinates(S, [(1-np.asarray(v))*n-.5, np.asarray(u)*n-.5], order=1, mode='nearest')
def cpoly(pts, n=24, closed=True):
    P = np.asarray(pts, float); P = np.r_[P, P[:1]] if closed else P
    from scipy.interpolate import CubicSpline
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return CubicSpline(d, P, bc_type='periodic' if closed else 'natural')(np.linspace(0, d[-1], n*len(P)))
