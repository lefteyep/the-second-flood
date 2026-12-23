"""kit.splat: very fast numpy pictures (1-3 s, no Cycles): meshes are turned into points and z-buffered, with shadow map, sky AO-free light and a cheap metal reflection."""
import numpy as np
from PIL import Image
from scipy import ndimage
from .core import *

def points(m, step, cols=None, rough=None, metal=None):
    "samples a mesh evenly: returns dict P N C R M"
    a = m.V[m.F]; ar = m.area(); n = np.maximum(np.ceil(ar / step**2 * 1.6).astype(int), 1); i = np.repeat(np.arange(len(n)), n); g = np.random.default_rng(1); r = g.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    w = np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1)[..., None]; N = unit((m.N[m.F][i] * w).sum(1)); c = np.full((len(i), 3), .6) if cols is None else (cols[m.F][i] * w).sum(1)
    k = len(i); s = lambda x, d: np.full(k, d) if x is None else (x[m.F][i] * w[..., 0]).sum(1)
    return dict(P=(a[i] * w).sum(1), N=N, C=c, R=s(rough, .6), M=s(metal, 0.))
def cat(L): return {k: np.concatenate([q[k] for q in L]) for k in L[0]}
def move(p, R=None, t=0): q = dict(p); R = np.eye(3) if R is None else R; q['P'] = p['P'] @ R.T + t; q['N'] = p['N'] @ R.T; return q
def env(d, rough):
    "studio environment looked up along directions d"
    z = d[:, 2]; base = np.interp(z, [-1, -.25, -.02, .1, .45, 1], [.05, .07, .12, .42, .62, .95])[:, None] * A(.92, .97, 1.06); s = 60 / (1 + 14 * rough)
    for v, p, c in ((unit(A(-1, -1.1, 1.5)), 3.2, A(1.1, 1., .88)), (unit(A(1.4, -.7, .5)), .9, A(.75, .88, 1.1)), (unit(A(.7, 1.4, 1.2)), 1.5, A(.85, .95, 1.1))): base = base + (np.clip(d @ v, 0, 1) ** s)[:, None] * c * p * (1 - .6 * rough[:, None])
    return base
def shot(pts, target, yaw=0, pitch=-5, height=2.1, res=(420, 700), ss=2, bg=.21, light=(-.55, -.65, .85), ground=True, shadow=True):
    "orthographic picture; returns float image (h,w,3) in 0..1 (display)"
    W, Hh = res[0] * ss, res[1] * ss; px = height / Hh; y, p = np.radians(yaw), np.radians(pitch); f = A(-np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)); r = unit(np.cross(f, Z)) if abs(f[2]) < .999 else X; u = np.cross(r, f); T = np.asarray(target, float)
    P, N = pts['P'], pts['N']; keep = (N @ f) < .08; P = P[keep]; N = N[keep]; q = P - T; sx = ((q @ r) / px + W / 2).astype(int); sy = (Hh / 2 - (q @ u) / px).astype(int); d = q @ f; ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < Hh); id_ = np.flatnonzero(ok); id_ = id_[np.argsort(-d[id_], kind='stable')]
    buf = np.full(W * Hh, -1); buf[sy[id_] * W + sx[id_]] = id_; 
    zb = np.full(W * Hh, 1e9); zb[sy[id_] * W + sx[id_]] = d[id_]; zb = zb.reshape(Hh, W); buf = buf.reshape(Hh, W)
    # fill pin holes: a pixel that lies behind most of its neighbours takes the nearest one
    nb = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
    for th, need in ((.0025, 5), (.0025, 5), (.03, 3)):
        Zs = np.stack([np.roll(zb, o, (0, 1)) for o in nb]); hole = (Zs < zb - th).sum(0) >= need; j = Zs.argmin(0); Bs = np.stack([np.roll(buf, o, (0, 1)) for o in nb]); buf = np.where(hole, np.take_along_axis(Bs, j[None], 0)[0], buf); zb = np.where(hole, Zs.min(0), zb)
    L = unit(light); lk = buf >= 0; i = buf[lk]; PP, NN = P[i], N[i]; C = pts['C'][keep][i]; Ro = pts['R'][keep][i]; Me = pts['M'][keep][i]
    lin = np.where(C < .04045, C / 12.92, ((np.maximum(C, 0) + .055) / 1.055) ** 2.4); sh = np.ones(len(i))
    if shadow:
        a = unit(np.cross(L, Z)); b = np.cross(a, L); s = .0045; Q = pts['P']; k = lambda V: (((V @ a) / s).round().astype(int) + 1500, ((V @ b) / s).round().astype(int) + 1500); gx, gy = k(Q); g = np.full((3000, 3000), -1e9); np.maximum.at(g, (np.clip(gx, 0, 2999), np.clip(gy, 0, 2999)), Q @ L); g = ndimage.maximum_filter(g, 3)
        def lit(V):
            x, yv = k(V); z = V @ L; o = 0
            for ox, oy in ((0, 0), (2, 1), (-1, 2), (-2, -1), (1, -2)): o = o + (g[np.clip(x + ox, 0, 2999), np.clip(yv + oy, 0, 2999)] < z + .035)
            return o / 5
        sh = lit(PP)
    nl = np.clip(NN @ L, 0, 1) * sh; v = -f; hN = unit(L + v); spec = np.clip(NN @ hN, 0, 1) ** (4 + 120 * (1 - Ro) ** 2) * (1 - Ro) * sh
    sky = .30 + .26 * NN[:, 2]; fill = np.clip(NN @ unit(A(1.2, -.6, .4)), 0, 1) * .25; rim = np.clip(NN @ unit(A(.6, 1., .8)), 0, 1) * .5
    dif = nl[:, None] * A(1.75, 1.64, 1.47) + sky[:, None] * A(.9, .98, 1.1) + fill[:, None] * A(.8, .9, 1.1) + rim[:, None] * A(.9, .95, 1.1)
    rf = f - 2 * (NN @ f)[:, None] * NN; fr = (.04 + .5 * np.clip(1 + NN @ f, 0, 1) ** 5)[:, None]; E = env(rf, Ro) * (.45 + .55 * sh[:, None])
    c = lin * dif * (1 - .92 * Me[:, None]) + E * lin * Me[:, None] * 1.15 + spec[:, None] * (.35 * (1 - Me[:, None]) + lin * Me[:, None] * 1.5) + E * fr * (1 - Ro[:, None]) * (1 - Me[:, None])
    img = np.full((Hh, W, 3), bg * bg * 1.0); 
    if ground and f[2] < -.02:
        yy, xx = np.mgrid[0:Hh, 0:W]; o = T + ((xx - W / 2) * px)[..., None] * r + ((Hh / 2 - yy) * px)[..., None] * u - f * 20; t = -o[..., 2] / f[2]; G = o + t[..., None] * f
        if shadow: s_ = lit(G.reshape(-1, 3) + A(0, 0, .02)).reshape(Hh, W); img *= (.45 + .55 * ndimage.gaussian_filter(s_, 2))[..., None]
        img *= 1.25
    img[lk] = c; img = img * .95; img = (img * (2.51 * img + .03)) / (img * (2.43 * img + .59) + .14); img = np.clip(img, 0, 1); img = np.where(img < .0031308, img * 12.92, 1.055 * img ** (1 / 2.4) - .055)
    return img.reshape(Hh // ss, ss, W // ss, ss, 3).mean((1, 3))
def save(img, path): Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(path, quality=93)
PAL = np.array([[.62, .5, .42], [.62, .5, .42], [.45, .30, .20], [.25, .35, .6], [.85, .8, .65], [.6, .45, .15], [.12, .1, .1], [.7, .2, .15], [.46, .56, .24], [.6, .62, .65]])
def clay(m, path, yaws=(0, 40, 90, 180), target=(0, 0, .97), height=2.12, res=(440, 760), pitch=-5, pal=PAL):
    m = m if isinstance(m, Mesh) else join(m); mt = m.at.get('mat', np.ones(len(m.V), int)); p = points(m, height / res[1] / 2, pal[np.clip(mt, 0, len(pal) - 1)])
    save(np.concatenate([shot(p, target, y, pitch, height, res) for y in yaws], 1), path)
