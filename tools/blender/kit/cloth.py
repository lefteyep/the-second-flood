"""kit.cloth: tabards, skirts, capes, hoods, wraps.  Cloth is a thin closed shell (both sides share texture).  Folds are modelled, hems can be torn."""
import numpy as np
from .core import *
from .hard import plate, Wrap, edgecurve
from .part import Part

def folds(u, v, n=5, depth=.012, seed=0, start=.0, sharp=1.5):
    "vertical folds that deepen towards the hem; sharp > 1 gives narrow ridges and wide valleys"
    g = np.random.default_rng(seed); r = 0; 
    for i, k in enumerate((1., 1.83)):
        ph = g.uniform(0, 6.28); w = .10 * np.sin(v * (2.1 + i) + g.uniform(0, 6)) + .05 * np.sin(u * 9 + i); x = np.sin((u + w * .5) * n * k * 2 * np.pi + ph); r = r + (np.sign(x) * np.abs(x) ** (1 / sharp) if i == 0 else x) * (1 - .55 * i)
    amp = np.clip((v - start) / (1 - start + 1e-9), 0, 1) ** .8; return depth * r * (.18 + .82 * amp)
def torn(n=7, depth=.18, seed=1, notch=.5):
    "hem function u -> length factor 0..1 (jagged, irregular).  Returns (fn, corner us) - feed the us to the panel so that the low poly hits the points"
    g = np.random.default_rng(seed); us = np.sort(np.clip(np.linspace(0, 1, 2 * n + 1) + g.uniform(-.3, .3, 2 * n + 1) / (2 * n), 0, 1)); us[0], us[-1] = 0, 1; ln = np.where(np.arange(2 * n + 1) % 2 == 0, 1 - g.uniform(0, .35, 2 * n + 1) * depth, 1 - depth * g.uniform(notch, 1, 2 * n + 1))
    return (lambda u: np.interp(u, us, ln)), us
def panel(top, down, bind, L=.5, name='panel', nu=8, nv=6, n_folds=3, depth=.012, flare=.15, hem=None, us=None, seed=0, thick=.005, out=None, bulge=0., wave=0., mat=1, field=None, off=.010, point=0., start=0., collide=None, gather=0., **kw):
    """hanging cloth.  top = curve (points) at the belt, down = direction, L = length (m), flare = widening at the hem, hem = u->factor (cloth.torn) , point = extra length in the middle,
    out = outward direction(s) per top point.  field = body field: the cloth is pushed outside of it."""
    T = catmull(np.asarray(top, float), 65); c = T.mean(0); D = np.asarray(down, float); D = np.broadcast_to(D, (65, 3)) if D.ndim == 1 else catmull(D, 65); tan = unit(np.gradient(T, axis=0)); O = np.asarray(out, float) if out is not None else None; O = unit(np.cross(tan, D)) if O is None else np.broadcast_to(unit(O), T.shape) if O.ndim == 1 else unit(catmull(O, 65)); 
    if out is None and (O * (T - c * [1, 1, 1])).sum() < 0: O = -O
    x = np.linspace(0, 1, 65); G = lambda M, u: np.stack([np.interp(u, x, M[:, i]) for i in range(3)], -1)
    def S(u, v):
        ln = L * (1 + point * (1 - np.abs(2 * u - 1))) * (hem(u) if hem else 1.); d = v * ln; p = G(T, u) + G(D, u) * d[..., None]; p = p + G(tan, u) * ((u - .5) * 2 * flare * L * .5 * v)[..., None]; o = folds(u, v, n_folds, depth, seed, start) + bulge * np.sin(v * np.pi * .85) + wave * v * v * np.sin(u * 5 + seed) + gather * np.abs(np.sin(u * n_folds * 4 * np.pi)) * np.exp(-v * 9); p = p + G(O, u) * o[..., None]
        if field is not None:
            for _ in range(5):
                dd = field.at(p, .3); g = field.grad(p, .012); p = p + np.where((dd < off)[..., None], g * (off - dd)[..., None], 0)
        return p
    P = plate(S, bind, name, nu=nu, nv=nv, thick=thick, bevel=thick * .4, lip=.004, mat=mat, us=us, double=True, out=c * 0 + O.mean(0) if np.linalg.norm(O.mean(0)) > .3 else (lambda G_: G_ - c), step=.0065, **kw); P.S = S; return P
def ring_skirt(b, bind, z0, z1, off=(.02, .05), name='skirt', nu=16, nv=5, n_folds=9, depth=.010, th=(-180, 180), hem=None, us=None, mat=1, seed=0, center=None, squash=1., thick=.005, legs=1., flare_pow=1., **kw):
    "closed or partial skirt around the hips following the pelvis and opening towards the hem.  z0, z1 in units of H"
    H = b.H; c = b.J['hips'] if center is None else np.asarray(center, float); a = A(c[0], c[1], z0 * H); e = A(c[0], c[1] + .002, z1 * H); full = abs(th[1] - th[0]) >= 359.5
    W = Wrap(b.f, a, e, th=th, off=0., relax=5, n=(96, 30), first=False, rmax=.33 * H / 1.8 * b.p['hip']); k = max(3, 1) ; rr = W.r.copy(); from scipy import ndimage
    rr = ndimage.gaussian_filter(np.maximum.accumulate(rr, axis=1), (6, 3), mode=('wrap' if full else 'nearest', 'nearest')); W.r = rr
    W.off = lambda u, v: off[0] + (off[1] - off[0]) * v ** flare_pow + folds(u if not full else (np.abs(u * 2 - 1)), v, n_folds * (.5 if full else 1), depth, seed)
    S = edgecurve(W, hi=hem) if hem else W; return plate(S, bind, name, nu=nu, nv=nv, thick=thick, bevel=thick * .4, lip=.004, closed=full, mat=mat, us=us, double=True, step=.0065, **kw)
def cape(b, bind, width=.20, L=.60, z=.815, name='cape', nu=10, nv=9, n_folds=4, depth=.022, hem=None, us=None, mat=1, seed=2, y=.055, lean=.16, flare=.35, wrap=.5, **kw):
    "cape from the shoulders; width/L/z in units of H.  Hangs away from the back so that it never cuts the legs"
    H = b.H; T = b.T; top = [T(x * width, (y - wrap * .09 * (abs(x) ** 2.2)) * 1., z + .012 * (1 - abs(x))) for x in np.linspace(-1, 1, 9)]; return panel(top, unit(A(0, lean, -1)), bind, L=L * H, name=name, nu=nu, nv=nv, n_folds=n_folds, depth=depth, flare=flare, hem=hem, us=us, seed=seed, out=Y, mat=mat, field=b.f, off=.02, thick=.007, start=-.1, **kw)
def cowl(b, bind, r=(.052, .115), z=(.875, .790), name='cowl', nu=16, nv=6, mat=1, seed=4, rolls=3, depth=.010, off=.012, field=None, **kw):
    "gathered cloth around the neck and shoulders (mantle, scarf).  r, z in units of H.  field = the sculpted body (what b.sculpt returned), so that no muscle pokes through"
    fl = field or b.f; H = b.H; c0 = b.T(0, .004, z[0]); c1 = b.T(0, .004, z[1]); O = b.T(0, .004, min(z[1] - .02, .775))
    def base(u, q):
        t = u * 2 * np.pi; R = (r[0] + (r[1] - r[0]) * q ** 1.5) * H; z_ = c0 * (1 - q[..., None] ** .8) + c1 * q[..., None] ** .8; dz = -.020 * H * q ** 2 * np.abs(np.sin(t)) ** 2 - .030 * H * q ** 2 * np.clip(np.cos(t), 0, 1) ** 2
        return z_ + np.stack([np.sin(t) * R * (1 + .42 * q), -np.cos(t) * R * (1 + .02 * q), dz], -1)
    # how far each point must move out along the ray from the middle of the chest to clear the body: one smooth, single valued shell
    U, Q = np.meshgrid(np.linspace(0, 1, 97)[:-1], np.linspace(0, 1, 33), indexing='ij'); p0 = base(U, Q) - O; r0 = np.linalg.norm(p0, axis=-1); need = np.maximum(fl.rays(np.broadcast_to(O, (p0.size // 3, 3)), (p0 / r0[..., None]).reshape(-1, 3), 0, .42, 160, first=True).reshape(r0.shape) + off, r0); need = np.minimum(need, r0 + .040 * H); g = need      # the limit: rays never follow an arm
    for _ in range(6): g = np.maximum(ndimage.gaussian_filter(g, (2.5, 1.5), mode=('wrap', 'nearest')), need)
    ex = ndimage.gaussian_filter(g, (1.2, .8), mode=('wrap', 'nearest')) - r0; ex = np.r_[ex, ex[:1]]
    def S(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); t = u * 2 * np.pi; f = depth * np.sin(v * rolls * 2 * np.pi + 1.1 * np.sin(2 * t + seed) + .5 * np.sin(5 * t)) * np.sin(np.pi * np.clip(v * 1.1, 0, 1)) ** .5
        p = base(u, v); d = unit(p - O); return p + d * (ndimage.map_coordinates(ex, [(u % 1.0000001) * 96, v * 32], order=1, mode='nearest') + f * .8)[..., None]
    return plate(S, bind, name, nu=nu, nv=nv, closed=True, thick=.006, bevel=.0025, lip=.012, mat=mat, step=.0055, out=lambda G: G - O, **kw)

def wraps(b, a, e, bind, turns=6, name='wraps', nu=10, nv=None, mat=1, off=.006, amp=.004, tilt=.35, seed=0, v0=0., v1=1., **kw):
    "bandages / leather strips wound around a limb from joint a to joint e"
    A_, E = b.J[a], b.J[e]; p0, p1 = A_ + (E - A_) * v0, A_ + (E - A_) * v1; g = np.random.default_rng(seed); j = g.uniform(-.25, .25, 40)
    def add(u, v): x = v * turns + tilt * np.sin(u * 2 * np.pi + seed); i = np.floor(x).astype(int); f = x - i; return amp * (f ** .7) * sstep(1.02, .93, f) + .0015 * j[(i + 5) % 40]
    W = Wrap(b.f, p0, p1, off=off, add=add, relax=1.5, n=(48, 60)); S = lambda u, v: W(u, v); return plate(S, bind, name, nu=nu, nv=nv or max(3, turns), closed=True, thick=.004, bevel=.0015, lip=.004, mat=mat, step=.0035, **kw)

def robe_weights(b, r, front='robF', back='robB', follow=.8):
    """weights for floor-length skirts: the middle of the front and back hangs on two simulated chains, the rest follows the legs (thigh, below the knee partly the shin), so that knees do not come through"""
    H = b.H; J = b.J
    def w(V):
        k = sstep(-.05, .05, V[:, 1]); a, c = r.chain_weights(V, front, .06), r.chain_weights(V, back, .06); hem = sstep(.55 * H, .42 * H, V[:, 2]); low = sstep(.36 * H, .16 * H, V[:, 2]); s = hem * follow * (.45 + .55 * sstep(.02, .10, np.abs(V[:, 0]))); L = sstep(-.05, .05, V[:, 0]); d = {}
        for q, m in ((a, 1 - k), (c, k)):
            for n, v in q.items(): d[n] = d.get(n, 0) + v * m * (1 - s)
        sh = low * (.40 + .20 * k)
        for S, m in (('L', L), ('R', 1 - L)): d['thigh.' + S] = s * m * (1 - sh); d['shin.' + S] = s * m * sh
        return d
    return w
