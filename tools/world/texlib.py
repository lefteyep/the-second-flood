# Kachelbare Rausch- und Zellfunktionen (numpy). Alles periodisch auf [0,1)^2.
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
N = 1024
def rng(s): return np.random.default_rng(s)
def grid(n=N):
    a = (np.arange(n) + .5) / n
    return np.meshgrid(a, a)
def fnoise(seed, lo, hi, beta=1.0, n=N, ax=1.0, ay=1.0):
    """Gefiltertes Rauschen: Frequenzen lo..hi Zyklen je Kachel, Spektrum f^-beta, Ausgabe etwa -1..1"""
    r = rng(seed).standard_normal((n, n)); F = np.fft.fft2(r)
    f = np.fft.fftfreq(n) * n; fx, fy = np.meshgrid(f, f); q = np.sqrt((fx * ax) ** 2 + (fy * ay) ** 2)
    m = np.where(q > 0, np.maximum(q, 1e-6) ** -beta, 0) * np.exp(-(q / hi) ** 4) * (1 - np.exp(-(q / lo) ** 4))
    o = np.real(np.fft.ifft2(F * m)); o -= o.mean(); return np.clip(o / (o.std() * 2.2), -1.6, 1.6)
def s01(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def relax(p, it=2, n=256):
    X, Y = grid(n); q = np.c_[X.ravel(), Y.ravel()]
    for _ in range(it):
        t = cKDTree(p, boxsize=1); _, i = t.query(q)
        d = q - p[i]; d -= np.round(d)
        w = np.bincount(i, minlength=len(p)); w[w == 0] = 1
        p = (p + np.c_[np.bincount(i, d[:, 0], len(p)), np.bincount(i, d[:, 1], len(p))] / w[:, None]) % 1.0
    return p
def cells(p, X, Y, sx=1.0, sy=1.0):
    """Voronoi: (id, Abstand zur Zellkante, lokale dx, dy). """
    q = np.c_[(X % 1.0).ravel(), (Y % 1.0).ravel()]; q = np.minimum(q, 1 - 1e-9)
    t = cKDTree(p % 1.0, boxsize=1); _, i = t.query(q, k=6, workers=4)
    d0 = q - p[i[:, 0]]; d0 -= np.round(d0); e = np.full(len(q), 9.)
    for k in range(1, 6):
        dk = q - p[i[:, k]]; dk -= np.round(dk); v = d0 - dk  # p_k - p_0
        L = np.sqrt((v ** 2).sum(1)) + 1e-9
        # Abstand zur Mittelsenkrechten
        e = np.minimum(e, ((dk ** 2).sum(1) - (d0 ** 2).sum(1)) / (2 * L))
    s = X.shape; return i[:, 0].reshape(s), e.reshape(s), d0[:, 0].reshape(s), d0[:, 1].reshape(s)
def blur(a, s): return ndi.gaussian_filter(a, s, mode='wrap')
def cavity(h, s=6): return h - blur(h, s)
def kuwahara(img, r=3):
    out = np.zeros_like(img); best = np.full(img.shape[:2], 1e9); lum = img.mean(2)
    k = r + 1
    m = [ndi.uniform_filter(img[..., c], k, mode='wrap') for c in range(3)]; ml = ndi.uniform_filter(lum, k, mode='wrap'); v = ndi.uniform_filter(lum ** 2, k, mode='wrap') - ml ** 2
    o = k // 2
    for dx in (-o, o):
        for dy in (-o, o):
            vv = np.roll(v, (dy, dx), (0, 1)); b = vv < best; best = np.where(b, vv, best)
            for c in range(3): out[..., c] = np.where(b, np.roll(m[c], (dy, dx), (0, 1)), out[..., c])
    return out
def normal(h, strength):
    """h in Metern, strength = Pixel je Meter * Verstaerkung"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * strength; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * strength
    l = 1 / np.sqrt(gx * gx + gy * gy + 1); return -gx * l, -gy * l   # Zeile 0 = v 0, v waechst nach unten im Bild
def hexc(s): s = s.lstrip('#'); return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def mix(a, b, t): return a + (b - a) * t[..., None]
