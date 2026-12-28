"""Tools for the Dunefang animals: bodies from distance fields, fur clumps, draped cloth, straps, tusks. Sheet pixels in, metres out.
Kit space: X forward, Y left, Z up. A sheet point is (u, v, y): u to the right and v down in the side view (animal faces left), y = pixels to its left."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
nrm = lambda a: a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
class Sheet:
    def __init__(s, k, u0, v0): s.k, s.u0, s.v0 = k, u0, v0
    def __call__(s, p): p = np.asarray(p, float); return np.stack([(s.u0-p[..., 0])*s.k, p[..., 2]*s.k, (s.v0-p[..., 1])*s.k], -1)
    def px(s, P): return np.stack([s.u0-P[..., 0]/s.k, s.v0-P[..., 2]/s.k, P[..., 1]/s.k], -1)
class Part:
    """chain of balls: pts n x 3 metres, r radii, j joint names, flat = (sx, sy, sz) squeeze of the distance (1 = round), k = blend width, op '+' or '-'"""
    def __init__(s, pts, r, j=None, flat=(1, 1, 1), k=.02, op='+', mirror=True):
        s.p = np.atleast_2d(np.array(pts, float)); s.r = np.broadcast_to(np.array(r, float), (len(s.p),)).copy(); s.j = [j]*len(s.p) if isinstance(j, str) or j is None else list(j); s.f = np.array(flat, float); s.k = k; s.op = op; s.m = mirror
        if len(s.p) == 1: s.p = np.repeat(s.p, 2, 0)+[[0, 0, 0], [1e-5, 0, 0]]; s.r = np.repeat(s.r, 2); s.j = s.j*2
    def dist(s, X, seg=False):
        best = None; B = T = None
        for i in range(len(s.p)-1):
            a, b = s.p[i]/s.f, s.p[i+1]/s.f; q = X/s.f; ab = b-a; t = np.clip(((q-a)@ab)/max(ab@ab, 1e-12), 0, 1); d = np.linalg.norm(q-a-t[..., None]*ab, axis=-1)-(s.r[i]+(s.r[i+1]-s.r[i])*t)
            if best is None: best, B, T = d, np.zeros(d.shape, int), t
            else: c = d < best; best = np.where(c, d, best); B = np.where(c, i, B); T = np.where(c, t, T)
        return (best, B, T) if seg else best
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
class Field:
    """half-space grid (y >= 0 mirrored) with all parts"""
    def __init__(s, parts, h, pad=.04):
        s.parts = parts; add = [p for p in parts if p.op == '+']; lo = np.min([(p.p-p.r[:, None]*np.maximum(p.f, 1)).min(0) for p in add], 0)-pad; hi = np.max([(p.p+p.r[:, None]*np.maximum(p.f, 1)).max(0) for p in add], 0)+pad
        lo[1] = 0; s.h = h; s.lo = lo; n = np.ceil((hi-lo)/h).astype(int)+1; ax = [np.float32(lo[i]+h*np.arange(n[i])) for i in range(3)]; D = np.full(n, .3, np.float32)
        for p in parts:
            m = p.k+3*h+.02; a = np.clip(((p.p-p.r[:, None]*p.f).min(0)-m-lo)/h, 0, n-1).astype(int); b = np.clip(((p.p+p.r[:, None]*p.f).max(0)+m-lo)/h+2, 1, n).astype(int)
            if (b <= a).any(): continue
            sl = tuple(slice(x, y) for x, y in zip(a, b)); X = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1); d = p.dist(X).astype(np.float32)
            D[sl] = smin(D[sl], d, p.k) if p.op == '+' else -smin(-D[sl], d, p.k)
        s.D = D; s.n = n
    def __call__(s, P):
        P = np.asarray(P, float); q = np.stack([P[..., 0], np.abs(P[..., 1]), P[..., 2]], -1); g = (q-s.lo)/s.h; c = np.clip(g, 0, s.n-1); return map_coordinates(s.D, np.moveaxis(c, -1, 0), order=1, mode='nearest')+np.linalg.norm(g-c, axis=-1)*s.h
    def grad(s, P, e=None): e = e or s.h; return nrm(np.stack([s(P+d)-s(P-d) for d in np.eye(3)*e], -1))
    def mesh(s, disp=None):
        G = np.concatenate([s.D[:, 1:][:, ::-1], s.D], 1)   # mirrored
        v, f, _, _ = marching_cubes(G, 0.); v = v*s.h+s.lo-[0, (s.n[1]-1)*s.h, 0]; f = f[:, ::-1] if ((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0) else f
        return v, f
def weights(parts, names, P, tau=.02, chunk=400000):
    """three strongest joints per point; a part's joints blend along it, neighbouring parts blend over tau"""
    P = np.asarray(P, float); out = np.zeros((len(P), len(names)), np.float32); side = P[:, 1] < 0; Q = P.copy(); Q[:, 1] = np.abs(Q[:, 1]); IX = {n: i for i, n in enumerate(names)}
    ps = [p for p in parts if p.op == '+' and p.j[0]]; D = np.stack([p.dist(Q) for p in ps], 1); mn = D.min(1, keepdims=True); S = np.exp(-(D-mn)/tau)
    for i, p in enumerate(ps):
        _, B, T = p.dist(Q, True); J = np.array([IX[a] for a in p.j]); T = T*T*(3-2*T); np.add.at(out, (np.arange(len(P)), J[B]), S[:, i]*(1-T)); np.add.at(out, (np.arange(len(P)), J[np.minimum(B+1, len(J)-1)]), S[:, i]*T)
    out[side] = out[side][:, pairs(names)]
    return top3(out)
def pairs(names): IX = {n: i for i, n in enumerate(names)}; return np.array([IX[n[:-1]+'R'] if n[-1] == 'L' and n[:-1]+'R' in IX else IX[n[:-1]+'L'] if n[-1] == 'R' and n[:-1]+'L' in IX else i for i, n in enumerate(names)])
def top3(W): J = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, J, 1); w[w < .03] = 0; return J, w/np.maximum(w.sum(1, keepdims=True), 1e-9)
def vnorm(v, f): n = np.zeros_like(v); c = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); [np.add.at(n, f[:, i], c) for i in range(3)]; return nrm(n)
def noise3(P, s, seed=0):
    """smooth value noise, about -1..1"""
    r = np.random.default_rng(abs(int(seed))).uniform(-1, 1, (32, 32, 32)); return map_coordinates(r, np.moveaxis(P/s+seed*3.7, -1, 0), order=1, mode='grid-wrap')
def fbm(P, s, o=3, seed=0): return sum(noise3(P, s/2**i, seed+i)/2**i for i in range(o))/1.5
# ---------------------------------------------------------------- meshes with materials
class M:
    """one piece: points, faces, colour, roughness, metal, joints, weights, uv (only fur), kind"""
    def __init__(s, v, f, col, rough=.8, metal=0., J=None, W=None, uv=None, n=None, team=0., kind='prop', name=''):
        k = len(v); s.v = np.asarray(v, float); s.f = np.asarray(f, int); s.c = np.broadcast_to(np.asarray(col, float), (k, 3)).copy(); s.r = np.broadcast_to(np.asarray(rough, float), (k,)).copy(); s.m = np.broadcast_to(np.asarray(metal, float), (k,)).copy(); s.t = np.broadcast_to(np.asarray(team, float), (k,)).copy()
        s.J = J if J is not None else np.zeros((k, 3), int); s.W = W if W is not None else np.tile([1., 0, 0], (k, 1)); s.uv = uv if uv is not None else np.full((k, 2), -1.); s.n = n; s.kind = kind; s.name = name
    def rigid(s, i): s.J = np.tile([i, 0, 0], (len(s.v), 1)); s.W = np.tile([1., 0, 0], (len(s.v), 1)); return s
    def mirror(s, names):
        o = pairs(names); q = M(s.v*[1, -1, 1], s.f[:, ::-1], s.c, s.r, s.m, o[s.J], s.W.copy(), s.uv, None if s.n is None else s.n*[1, -1, 1], s.t, s.kind, s.name); return q
def join(ms, kind=None, name=''):
    o = np.cumsum([0]+[len(m.v) for m in ms]); n = None if any(m.n is None for m in ms) else np.concatenate([m.n for m in ms]); c = lambda a: np.concatenate([getattr(m, a) for m in ms]); return M(c('v'), np.concatenate([m.f+o[i] for i, m in enumerate(ms)]), c('c'), c('r'), c('m'), c('J'), c('W'), c('uv'), n, c('t'), kind or ms[0].kind, name or ms[0].name)
def grid_faces(a, b, wrap=False):
    i, j = np.meshgrid(np.arange(a-1), np.arange(b if wrap else b-1), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j+1) % b; q = np.stack([i*b+j, i*b+k, (i+1)*b+k, (i+1)*b+j], 1); return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def frames(C):
    d = nrm(np.gradient(C, axis=0)); u = np.zeros_like(C); a = np.array([0, 0, 1.]) if abs(d[0, 2]) < .9 else np.array([1., 0, 0]); u[0] = nrm(a-d[0]*(a@d[0]))
    for i in range(1, len(C)): u[i] = nrm(u[i-1]-d[i]*(u[i-1]@d[i]))
    return d, u, np.cross(d, u)
def tube(C, r, seg=24, shape=None, up=None, twist=0.):
    """r: n or n x 2 radii; shape(angle, i) factor"""
    C = np.asarray(C, float); n = len(C); r = np.asarray(r, float); r = np.stack([r, r], 1) if r.ndim == 1 else r; d, u, w = frames(C)
    if up is not None: u = nrm(up-d*(up*d).sum(1, keepdims=True)); w = np.cross(d, u)
    a = np.linspace(0, 2*np.pi, seg, endpoint=False); A = a[None]+np.linspace(0, twist, n)[:, None]; k = shape(a[None], np.linspace(0, 1, n)[:, None]) if shape else 1.; v = C[:, None]+w[:, None]*(np.cos(A)*r[:, :1]*k)[..., None]+u[:, None]*(np.sin(A)*r[:, 1:]*k)[..., None]
    v = np.concatenate([v.reshape(-1, 3), C[[0, -1]]]); f = grid_faces(n, seg, True); e = n*seg; j = np.arange(seg); k_ = (j+1) % seg; f = np.concatenate([f, np.stack([np.full(seg, e), k_, j], 1), np.stack([np.full(seg, e+1), (n-1)*seg+j, (n-1)*seg+k_], 1)]); return orient(v, f)
def orient(v, f): return v, f if (np.einsum('ij,ij->i', v[f[:, 0]]-v.mean(0), np.cross(v[f[:, 1]]-v.mean(0), v[f[:, 2]]-v.mean(0)))).sum() > 0 else f[:, ::-1]
def curve(pts, n):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; c = CubicSpline(t, p)(np.linspace(0, t[-1], n)); return c
def ivory(pts, r0, n=90, seg=40, tip=.02, base=None, seed=1, col=((.56, .43, .29), (.80, .70, .54), (.24, .16, .095)), power=.7):
    """tusk along a curve with growth rings, cracks and a dark root"""
    C = curve(pts, n); t = np.linspace(0, 1, n); r = r0*np.maximum((1-t**1.9)**power, tip); v, f = tube(C, r, seg); k = np.r_[np.repeat(t, seg), 0, 1]; a = np.r_[np.tile(np.linspace(0, 1, seg, endpoint=False), n), 0, 0]; q = np.stack([np.cos(a*6.28)*1.2, np.sin(a*6.28)*1.2, k*1.8], 1)
    cr = np.abs(noise3(q*[1, 1, .35], .28, seed)); crack = np.clip(1-cr/.065, 0, 1)*(noise3(q, .7, seed+3) > -.1); rings = noise3(q*[.12, .12, 1], .035, seed+5); nn = vnorm(v, f); v = v-nn*(crack*.035+.010*rings*(1-k)+.02*fbm(q, .5, 3, seed+8)*(1-k))[:, None]*r0
    A, B, D = [np.array(x) for x in col]; m = np.clip(k*1.25+.25*fbm(q, .4, 3, seed+2), 0, 1)[:, None]; c = A*(1-m)+B*m; c = c*(1+.10*rings[:, None]); c = c*(1-.7*crack[:, None])+D*.7*crack[:, None]; dk = np.clip(1-k/.10, 0, 1)[:, None]*.6; c = c*(1-dk)+D*dk; return M(v, f, np.clip(c, 0, 1), .42+.25*crack, 0, kind='bone')
# ---------------------------------------------------------------- fur
class Guides:
    """rows (u, v, y, du, dv, dy, length px, lift, r, g, b); values between them by distance"""
    def __init__(s, sheet, rows, p=3.): s.s = sheet; s.a = np.array(rows, float); s.p = p
    def __call__(s, P):
        q = s.s.px(P); q[..., 2] = np.abs(q[..., 2]); d = np.linalg.norm(q[:, None]*[1, 1, .9]-s.a[None, :, :3]*[1, 1, .9], axis=2)+4; w = d**-s.p; w /= w.sum(1, keepdims=True); o = w@s.a[:, 3:]; sg = np.sign(P[:, 1]); return np.stack([-o[:, 0], o[:, 2]*np.where(sg == 0, 1, sg), -o[:, 1]], 1), o[:, 3]*s.s.k, o[:, 4], o[:, 5:8]
def scatter(v, f, dens, n, rng):
    """n points on the surface, dens per vertex; blue-ish through a coarse grid rejection"""
    A = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1)/2; w = A*dens[f].mean(1); w = w/w.sum(); i = rng.choice(len(f), n, p=w); a = np.sqrt(rng.random(n)); b = rng.random(n); B = np.stack([1-a, a*(1-b), a*b], 1); return i, B, (v[f[i]]*B[..., None]).sum(1)
def clumps(P, N, D, L, lift, wid, col, rng, seg=4, grav=.25, jit=.28, curl=.3, curveback=.9, dark=.5, sun=1.2, vary=.17):
    """one curved keel-shaped blade per root: 3 rows of points; the ridge catches light. Returns v, f, colour, uv, n, root index"""
    n = len(P); D = nrm(D-N*(D*N).sum(1, keepdims=True)); S = np.cross(N, D); sc = np.median(L)*1.6; wv = noise3(P, sc, 51); gr = noise3(P, sc*.45, 52); g = rng.normal(0, jit*.6, n)+.75*wv+.45*gr; L = L*(1+.45*noise3(P, sc*.6, 53)); lift = lift*(1+.7*noise3(P, sc*.6, 54)); col = col*(1+.30*noise3(P, sc*.5, 55)+.22*wv)[:, None]; D = nrm(D*np.cos(g)[:, None]+S*np.sin(g)[:, None]); S = np.cross(N, D); L = L*rng.uniform(.72, 1.28, n); wid = wid*rng.uniform(.75, 1.3, n); lf = lift*rng.uniform(.6, 1.4, n); cu = rng.normal(0, curl, n)
    t = np.linspace(0, 1, seg+1); pos = P[:, None]-N[:, None]*(wid*.35)[:, None, None]+L[:, None, None]*(D[:, None]*(t-.10*t**3)[None, :, None]+N[:, None]*(lf[:, None]*(t-curveback*.5*t*t))[..., None]+S[:, None]*(cu[:, None]*t*t*.5)[..., None]); pos[..., 2] -= L[:, None]*grav*t**2*.5
    T = nrm(np.gradient(pos, axis=1)); side = nrm(np.cross(N[:, None], T)); up = np.cross(T, side); w = wid[:, None]*np.interp(t, [0, .22, .6, .85, 1], [.62, 1., .74, .38, .02]); a = pos-side*w[..., None]*.5; b = pos+up*(w*.16)[..., None]; c = pos+side*w[..., None]*.5
    V = np.stack([a, b, c], 2).reshape(-1, 3); k = 3; m = (seg+1)*3; F = []
    for i in range(seg):
        for j in range(2):
            o = i*k+j; q = [(o, o+1, o+k+1), (o, o+k+1, o+k)] if i < seg-1 else [(o, o+1, o+k+j*0+1)]; F += q
    F = np.array(F)[:, ::-1]; F = (F[None]+np.arange(n)[:, None, None]*m).reshape(-1, 3); nn = nrm(np.stack([N[:, None]-side*.28, N[:, None]+0*side, N[:, None]+side*.28], 2)+.22*up[:, :, None]).reshape(-1, 3)
    br = rng.normal(1, vary, n)[:, None, None, None]; sh = np.interp(t, [0, .35, .8, 1], [dark, .86, 1.06, sun])[None, :, None, None]*np.array([1.0, 1.0, .97])[None, None, :, None]; C = (col[:, None, None]*sh*br).reshape(-1, 3); C = np.clip(C/np.maximum(C.max(1, keepdims=True), 1), 0, 1); off = rng.random(n); uv = np.stack([np.broadcast_to(np.array([0, .5, 1])[None, None], (n, seg+1, 3)), np.broadcast_to(t[None, :, None], (n, seg+1, 3))], -1).reshape(-1, 2).copy(); uv[:, 0] = uv[:, 0]*.98+.01+np.repeat((off*16).astype(int), m); return V, F, C, uv, nn, np.repeat(np.arange(n), m)
def tufts(P, N, D, L, lift, wid, col, rng, kids=10, seg=4, grav=.35, clump=.85, spread=.17, wave=.06, dark=.4, sun=1.2, vary=.17, jit=.3, **_):
    """pointed tufts: every root is one guide strand, its kids start around it and run together towards the tip. Same layout as clumps (5 rows x 3 points per strand); strand 0 of a tuft is the guide"""
    n = len(P); D = nrm(D-N*(D*N).sum(1, keepdims=True)); S = np.cross(N, D); sc = np.median(L)*1.8; g = rng.normal(0, jit*.5, n)+.7*noise3(P, sc, 61)+.3*noise3(P, sc*.4, 62); L = L*(1+.35*noise3(P, sc*.7, 63))*rng.uniform(.75, 1.25, n); lift = lift*(1+.6*noise3(P, sc*.6, 64))*rng.uniform(.6, 1.4, n); D = nrm(D*np.cos(g)[:, None]+S*np.sin(g)[:, None]); S = np.cross(N, D)
    t = np.linspace(0, 1, seg+1); R = np.clip(spread*L, 0, .05); a = rng.uniform(0, 2*np.pi, (n, kids)); q = np.sqrt(rng.random((n, kids))); q[:, 0] = 0; o = (np.cos(a)*q)[..., None]*D[:, None]*1.3+(np.sin(a)*q)[..., None]*S[:, None]; le = rng.uniform(.68, 1.05, (n, kids)); le[:, 0] = 1; T_ = t[None, None]*le[..., None]; ph = rng.uniform(0, 6.28, (n, 1, 1)); am = rng.uniform(.4, 1.5, (n, 1, 1))*wave
    x = lambda v: v[:, None, None]; pos = P[:, None, None]+(x(L)*(T_-.10*T_**3))[..., None]*D[:, None, None]+(x(L*lift)*(T_-.5*T_*T_))[..., None]*N[:, None, None]+(x(L)*am*np.sin(T_*5+ph)*T_)[..., None]*S[:, None, None]; pos[..., 2] -= x(L)*grav*T_**2*.5
    pos = pos+(o*R[:, None, None])[:, :, None]*(1-clump*T_**.8)[..., None]+(rng.normal(0, .02, (n, kids, 1, 3))*x(L)[..., None])*(T_*T_)[..., None]-N[:, None, None]*(wid*.4)[:, None, None, None]*(1-T_)[..., None]
    k = n*kids; pos = pos.reshape(k, seg+1, 3); Nk = np.repeat(N, kids, 0); w0 = np.repeat(wid, kids)*rng.uniform(.7, 1.3, k); T = nrm(np.gradient(pos, axis=1)); side = nrm(np.cross(Nk[:, None], T)); up = np.cross(T, side); w = w0[:, None]*np.interp(t, [0, .22, .6, .85, 1], [.7, 1., .72, .36, .02]); V = np.stack([pos-side*w[..., None]*.5, pos+up*(w*.18)[..., None], pos+side*w[..., None]*.5], 2)
    m = (seg+1)*3; F = []
    for i in range(seg):
        for j in range(2): z = i*3+j; F += [(z, z+1, z+4), (z, z+4, z+3)] if i < seg-1 else [(z, z+1, z+3)]
    F = (np.array(F)[:, ::-1][None]+np.arange(k)[:, None, None]*m).reshape(-1, 3); rad = o.reshape(k, 3); b = nrm(Nk+.55*rad); nn = nrm(np.stack([b[:, None]-side*.25, b[:, None]+0*side, b[:, None]+side*.25], 2)+.2*up[:, :, None]).reshape(-1, 3)
    tc = (1+.24*noise3(P, sc*.5, 65)+rng.normal(0, vary, n)); br = np.repeat(tc, kids)*rng.normal(1, vary*.6, k)*np.interp(q.ravel(), [0, 1], [1.10, .86]); sh = np.interp(t, [0, .35, .8, 1], [dark, .82, 1.06, sun])[None, :, None, None]; C = (np.repeat(col, kids, 0)[:, None, None]*sh*br[:, None, None, None]*np.ones((1, 1, 3, 1))).reshape(-1, 3); C = np.clip(C/np.maximum(C.max(1, keepdims=True), 1), 0, 1); off = rng.random(k); uv = np.stack([np.broadcast_to(np.array([0, .5, 1])[None, None], (k, seg+1, 3)), np.broadcast_to(t[None, :, None], (k, seg+1, 3))], -1).reshape(-1, 2).copy(); uv[:, 0] = uv[:, 0]*.98+.01+np.repeat((off*16).astype(int), m)
    return V.reshape(-1, 3), F, C, uv, nn, np.repeat(np.repeat(np.arange(n), kids), m)
# ---------------------------------------------------------------- cloth and straps on the body
def cast(F, O, Dn, far, off, steps=60):
    """from far outside along -Dn to the surface F = off"""
    t = np.full(O.shape[:-1], far)
    for _ in range(steps): t = t-np.clip(F(O+Dn*t[..., None])-off, -.05, .05)*.8
    return t
def ring(F, S, top, bot, hw, off, n=240, m=13, y=0., bulge=0., folds=None, far=.75, arc=(0, 2*np.pi), slide=None):
    """band around the body in the plane through two sheet points (top, bottom); angle 0 = top, runs over the left side. off, hw in px (number or function of angle)"""
    T, B = S([[*top, y], [*bot, y]]); C = (T+B)/2; up = nrm(T-B); Y = np.array([0, 1., 0]); N = np.cross(up, Y); a = np.linspace(*arc, n); s = np.linspace(-1, 1, m); fn = lambda q: np.broadcast_to(q(a) if callable(q) else q, (n,))[:, None]
    d = np.cos(a)[:, None]*up+np.sin(a)[:, None]*Y; D = np.repeat(d[:, None], m, 1); O = C+N*(s[None]*fn(hw)*S.k)[..., None]+(N*(slide(a)*S.k)[:, None])[:, None] if slide else C+N*(s[None]*fn(hw)*S.k)[..., None]
    o = off(a)[:, None] if callable(off) else off; t = cast(F, O, D, far, o*S.k*np.ones((n, m))); t = gaussian_filter(t, (4, 1.6), mode=('wrap', 'nearest') if abs(arc[1]-arc[0]-2*np.pi) < 1e-6 else 'nearest'); t = t+S.k*(bulge*(1-s**2)[None]+(folds(a[:, None], s[None]) if folds else 0)); return O+D*t[..., None], a, s
def drape(F, S, us, phis, vaxis, off, folds=None, far=.9, sm=(2.5, 2.5)):
    """cloth over the back: us along the body (px), phis angle from the top (+ = left), vaxis(u) height of the axis it hangs around"""
    U, H = np.meshgrid(us, phis, indexing='ij'); O = S(np.stack([U, vaxis(U), 0*U], -1)); D = np.stack([0*U, np.sin(H), np.cos(H)], -1); t = cast(F, O, D, far, np.broadcast_to(off(U, H) if callable(off) else off, U.shape)*S.k); t = gaussian_filter(t, sm, mode='nearest')
    if folds: t = t+S.k*folds(U, H)
    return O+D*t[..., None], U, H
def ridge(x): return 1-np.abs(np.sin(x))
def zigzag(x, y, w, period, line=.16):
    """1 inside the dark band: y from -w to w across, x along"""
    z = np.abs(((x/period) % 1)*2-1)*2-1; return ((np.abs(y/w-z*.62) < line*1.6) | (np.abs(np.abs(y/w)-1) < line)).astype(float)
def sheet_mesh(P, keep, thick, col, team=1.):
    """grid of points n x m x 3 -> cloth with thickness; keep = mask of points"""
    n, m = P.shape[:2]; f = grid_faces(n, m); k = keep.ravel(); f = f[k[f].all(1)]; v = P.reshape(-1, 3); nn = vnorm(v, f); a = v+nn*thick*.5; b = v-nn*thick*.5; o = len(v); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = np.sort(e, 1); u, ix, ct = np.unique(key[:, 0]*o+key[:, 1], return_index=True, return_counts=True); e = e[ix[ct == 1]]; F = np.concatenate([f, f[:, ::-1]+o, np.stack([e[:, 1], e[:, 0], e[:, 0]+o], 1), np.stack([e[:, 1], e[:, 0]+o, e[:, 1]+o], 1)]); V = np.concatenate([a, b]); used = np.unique(F); mp = np.full(len(V), -1); mp[used] = np.arange(len(used)); C = np.concatenate([col.reshape(-1, 3), col.reshape(-1, 3)*.7]); return V[used], mp[F], C[used], used % o, used >= o

def project(F, P, off, n=25):
    P = np.array(P, float)
    for _ in range(n): P = P-F.grad(P, .004)*np.clip(F(P)-off, -.03, .03)[..., None]*.8
    return P
def strip(F, pts, hw, off, thick, n=120, m=15, side=None, prof=None, sm=4):
    """flat bar lying on the surface along points (metres): returns grid and normals"""
    C = project(F, curve(pts, n), off); C = gaussian_filter(C, (sm, 0), mode='nearest'); N = F.grad(C, .01); N = nrm(gaussian_filter(N, (sm*1.5, 0), mode='nearest')); T = nrm(np.gradient(C, axis=0)); X = nrm(np.cross(N, T)); s = np.linspace(-1, 1, m); hw = np.broadcast_to(hw, (n,)); P = C[:, None]+X[:, None]*(s[None]*hw[:, None])[..., None]; q = project(F, P, off, 12); d = ((q-P)*N[:, None]).sum(-1); d = gaussian_filter(d, (sm, 2), mode='nearest'); P = P+N[:, None]*d[..., None]
    if prof is not None: P = P+N[:, None]*(prof(s)[None, :, None]*1.)
    return P, N, T, X
def zigsoft(x, y, w, period, line=.16, soft=.10):
    """like zigzag, with soft edges so that points on a grid do not make steps"""
    z = np.abs(((x/period) % 1)*2-1)*2-1; f = lambda d: np.clip(.5+(line-d)/soft, 0, 1); y = y/w
    return np.maximum(f(np.abs(y-z*.60)/1.7), f(np.abs(np.abs(y)-1)))
