"""3D-Rauch- und Feuersimulation (numpy, eigene Arbeit) -> Bildfolgen als .npy in tools/fx/cache
   python sim.py explosion|flame|puff [N]"""
import sys, numpy as np, time
from scipy.ndimage import map_coordinates, gaussian_filter
from concurrent.futures import ThreadPoolExecutor
kind = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 112
OUT = __file__.rsplit('/', 1)[0] + '/cache/'
rng = np.random.default_rng({'explosion': 5, 'flame': 11, 'puff': 23}[kind])
NX, NY, NZ = N, N, N
f = np.float32
gx, gy, gz = np.meshgrid(np.arange(NX, dtype=f), np.arange(NY, dtype=f), np.arange(NZ, dtype=f), indexing='ij')
cx = (NX - 1) / 2
kx = np.fft.fftfreq(NX)[:, None, None].astype(f); ky = np.fft.fftfreq(NY)[None, :, None].astype(f); kz = np.fft.rfftfreq(NZ)[None, None, :].astype(f)
k2 = kx * kx + ky * ky + kz * kz; k2[0, 0, 0] = 1
pool = ThreadPoolExecutor(2)
import scipy.fft as sf
def project(u, v, w):
    U, V, W = (sf.rfftn(a, workers=2) for a in (u, v, w))
    d = (kx * U + ky * V + kz * W) / k2
    return [sf.irfftn(a, s=(NX, NY, NZ), workers=2).astype(f) for a in (U - kx * d, V - ky * d, W - kz * d)]
def samp(a, p): return map_coordinates(a, p, order=1, mode='nearest', prefilter=False, output=f)
def adv(fields, u, v, w, dt, mac=()):
    p = np.stack([gx - dt * u, gy - dt * v, gz - dt * w])
    q = np.stack([gx + dt * u, gy + dt * v, gz + dt * w])
    def one(i):
        a = fields[i]; b = samp(a, p)
        if i not in mac: return b
        c = samp(b, q); r = b + 0.5 * (a - c)   # MacCormack: weniger Verwischen
        lo = np.minimum(b * .8, b - .06); hi = np.maximum(b * 1.2, b + .06)
        return np.clip(r, lo, hi)
    return list(pool.map(one, range(len(fields))))
def noise3(s, sc):
    a = rng.standard_normal((NX, NY, NZ)).astype(f); a = gaussian_filter(a, sc, mode='wrap'); return a / a.std()
def curl(u, v, w):
    g = lambda a, ax: (np.roll(a, -1, ax) - np.roll(a, 1, ax)) * .5
    return g(w, 1) - g(v, 2), g(u, 2) - g(w, 0), g(v, 0) - g(u, 1)
def confine(u, v, w, eps):
    a, b, c = curl(u, v, w); m = np.sqrt(a * a + b * b + c * c) + 1e-5
    g = lambda q, ax: (np.roll(q, -1, ax) - np.roll(q, 1, ax)) * .5
    nx, ny, nz = g(m, 0), g(m, 1), g(m, 2); l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-4; nx /= l; ny /= l; nz /= l
    return u + eps * (ny * c - nz * b), v + eps * (nz * a - nx * c), w + eps * (nx * b - ny * a)
def render(D, T, kd, light=True):
    """D Dichte, T Hitze; Blick entlang -z. Ergebnis: shade, heat, alpha (y nach unten)"""
    # Licht von oben links vorn: optische Tiefe scheibenweise von oben
    tau = np.zeros((NX, NZ), f); L = np.zeros_like(D)
    for y in range(NY - 1, -1, -1):
        L[:, y, :] = tau
        tau = .5 * (np.roll(tau, 1, 0) + tau); tau = .7 * tau + .3 * np.roll(tau, -1, 1)
        tau = (tau + D[:, y, :] * kd * .42)
    lit = np.exp(-L) * .8 + .2 * np.exp(-L * .25)
    d = D[:, :, ::-1] * kd; l = lit[:, :, ::-1]; t = T[:, :, ::-1]
    cum = np.cumsum(d, 2) - d; tr = np.exp(-cum); a = 1 - np.exp(-d)
    A = 1 - np.exp(-d.sum(2)); S = (tr * a * l).sum(2) / np.maximum(A, 1e-3)
    H = (np.exp(-cum * .5) * t).sum(2)
    return [np.flipud(x.T) for x in (S, H, A)]
R = lambda x, y, z, r: np.sqrt((gx - x) ** 2 + (gy - y) ** 2 + (gz - z) ** 2) / r
s = N / 112
u = np.zeros((NX, NY, NZ), f); v = u.copy(); w = u.copy(); D = u.copy(); T = u.copy()
frames = []; t0 = time.time()
if kind == 'explosion':
    base = noise3(0, 3.4 * s) * .20 + noise3(0, 1.7 * s) * .10
    rr = R(cx, N * .42, cx, 13 * s) + base
    src = np.clip(1.3 - rr, 0, 1); D = np.clip(src * 3, 0, 1.); T = np.clip(src * 4, 0, 1.6)
    dx, dy, dz = gx - cx, gy - N * .40, gz - cx; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1
    lob = np.clip(1 + .42 * noise3(0, 4.2 * s), .2, 2); im = 6.2 * s * np.exp(-(l / (24 * s)) ** 2) * lob
    u = im * dx / l; v = im * dy / l + 1.2 * s * np.exp(-(l / (18 * s)) ** 2); w = im * dz / l; div = 1.0
    steps, fr = 66, 16
    for i in range(steps):
        # Ausdehnung: am Anfang nicht divergenzfrei, damit die Kugel wirklich aufgeht
        if i > 7: u, v, w = project(u, v, w)
        else:
            a, b, c = project(u, v, w); q = .55 * (1 - i / 8); u, v, w = a + (u - a) * q * 1.6, b + (v - b) * q * 1.6, c + (w - c) * q * 1.6
        u, v, w = confine(u, v, w, .42)
        v += (T * .085 - D * .006) * s
        D, T, u, v, w = adv([D, T, u, v, w], u, v, w, 1., (0, 1))
        u *= .945; v *= .955; w *= .945
        T = np.maximum(T * .945 - .008, 0); D = np.clip(D * .992 - .0015, 0, 4)
        frames.append(render(D, T, 1 / (5.0 * s)))
        if i % 10 == 0: print(kind, i, round(time.time() - t0), flush=True)
elif kind == 'puff':
    base = noise3(0, 3.2 * s) * .22 + noise3(0, 1.6 * s) * .10
    e = np.sqrt((gx - cx) ** 2 + ((gy - N * .42) * 1.25) ** 2 + (gz - cx) ** 2) / (17 * s) + base
    D = np.clip((1.25 - e) * 3, 0, 1.)
    dx, dy, dz = gx - cx, (gy - N * .40), gz - cx; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1
    im = 5.0 * s * np.exp(-(l / (25 * s)) ** 2) * np.clip(1 + .42 * noise3(0, 4 * s), .2, 2)
    u = im * dx / l; v = im * dy / l; w = im * dz / l
    for i in range(60):
        if i > 5: u, v, w = project(u, v, w)
        u, v, w = confine(u, v, w, .42); v += D * .012 * s
        D, u, v, w = adv([D, u, v, w], u, v, w, 1., (0,))
        u *= .93; v *= .94; w *= .93; D = np.clip(D * .985 - .003, 0, 4)
        frames.append(render(D, D * 0, 1 / (6.0 * s)))
        if i % 10 == 0: print(kind, i, round(time.time() - t0), flush=True)
else:
    for i in range(110):
        n = gaussian_filter(rng.standard_normal((NX, NZ)).astype(f), 3 * s); n /= n.std()
        r = np.sqrt((gx[:, 0] - cx) ** 2 + (gz[:, 0] - cx) ** 2) / (12.5 * s) + n * .28 + .18 * np.sin(i * .55)
        src = np.clip((1.1 - r) * 2, 0, 1)
        for y in range(int(9 * s), int(15 * s)):
            T[:, y] = np.maximum(T[:, y], src * 1.25); D[:, y] = np.maximum(D[:, y], src * .8); v[:, y] = np.maximum(v[:, y], src * 1.5 * s)
        u += noise3(0, 5 * s) * .07 * s * (T > .05); w += noise3(0, 5 * s) * .07 * s * (T > .05)
        u, v, w = confine(u, v, w, .30); v += T * .17 * s
        # leichter Sog nach innen, damit Zungen spitz werden
        g = np.exp(-((gy - N * .3) / (N * .3)) ** 2) * .012; u -= g * (gx - cx) * (T > .02); w -= g * (gz - cx) * (T > .02)
        u, v, w = project(u, v, w)
        D, T, u, v, w = adv([D, T, u, v, w], u, v, w, 1., (0, 1))
        u *= .975; v *= .975; w *= .975; h = gy / N
        T = np.maximum(T * .968 - .010 - .012 * h, 0); D = np.clip(D * .965 - .004, 0, 2)
        if i >= 50: frames.append(render(D, T, 1 / (9.0 * s)))
        if i % 10 == 0: print(kind, i, round(time.time() - t0), flush=True)
np.save(OUT + kind + '.npy', np.array(frames, f)); print('ok', kind, len(frames), round(time.time() - t0))
