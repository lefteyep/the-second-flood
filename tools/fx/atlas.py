"""Baut die Effekt-Texturen (eigene Arbeit, nur numpy/PIL/scipy).
   particles.webp 2048x2560 (8x10 Zellen zu 256)  L = Hitze/Helligkeit, A = Deckung
   decals.webp 3072x1536 (4x2 Zellen zu 768), shapes.webp 1024x1024.   python atlas.py [particles|decals|shapes]"""
import sys, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, zoom, map_coordinates
H = __file__.rsplit('/', 1)[0]; C = H + '/cache/'; OUT = H + '/../../game/assets/fx/'; PREV = H + '/../../shots/vfx/'
rng = np.random.default_rng(7); F = np.float32
want = sys.argv[1:] or ['particles', 'decals', 'shapes']
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fbm(n, base, octv=4, seed=0):
    r = np.random.default_rng(seed); o = np.zeros((n, n), F); a = 1; t = 0
    for i in range(octv):
        k = base * 2 ** i
        if k > n: break
        g = r.random((k, k)); g = np.pad(g, 2, mode='wrap'); x = np.linspace(2, k + 2, n, endpoint=False)
        o += a * map_coordinates(g, np.meshgrid(x, x, indexing='ij'), order=2, mode='wrap'); t += a; a *= .5
    return o / t
def save(L, A, name, q=88):
    im = np.stack([L, L, L, A], -1); im = (np.clip(im, 0, 1) * 255 + .5).astype('u1')
    Image.fromarray(im, 'RGBA').save(OUT + name + '.webp', quality=q, alpha_quality=88, method=6, exact=True)
    bg = np.array([.17, .17, .18]); p = L[..., None] * A[..., None] + bg * (1 - A[..., None])
    Image.fromarray((np.clip(p, 0, 1) * 255).astype('u1')).save(PREV + name + '.png')
class Cv:
    """Zeichenfläche -1..1 mit Überabtastung"""
    def __init__(s, n, ss=4): s.n, s.ss, s.N = n, ss, n * ss; s.im = Image.new('L', (s.N, s.N), 0); s.d = ImageDraw.Draw(s.im)
    def p(s, pts): return [((x * .5 + .5) * s.N, (y * .5 + .5) * s.N) for x, y in pts]
    def poly(s, pts, f=255): s.d.polygon(s.p(pts), fill=f); return s
    def line(s, pts, w, f=255):
        P = s.p(pts); W = max(1, round(w * .5 * s.N)); s.d.line(P, fill=f, width=W, joint='curve')
        for x, y in (P[0], P[-1]): s.d.ellipse([x - W / 2, y - W / 2, x + W / 2, y + W / 2], fill=f)
        return s
    def ring(s, r, w, f=255, x=0, y=0, a0=0, a1=360):
        R = (r + w / 2) * .5 * s.N; q = s.p([(x, y)])[0]
        s.d.arc([q[0] - R, q[1] - R, q[0] + R, q[1] + R], a0, a1, fill=f, width=max(1, round(w * .5 * s.N))); return s
    def disc(s, r, f=255, x=0, y=0): q = s.p([(x, y)])[0]; R = r * .5 * s.N; s.d.ellipse([q[0] - R, q[1] - R, q[0] + R, q[1] + R], fill=f); return s
    def a(s): return np.asarray(s.im.resize((s.n, s.n), Image.LANCZOS), F) / 255
def rot(pts, a, ox=0, oy=0, s=1): c, n = math.cos(a), math.sin(a); return [(ox + s * (x * c - y * n), oy + s * (x * n + y * c)) for x, y in pts]
def bez(p0, p1, p2, n=20): t = np.linspace(0, 1, n)[:, None]; p0, p1, p2 = map(np.array, (p0, p1, p2)); return [tuple(q) for q in (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2]
def lens(x0, y0, x1, y1, w, bend=0, n=18):
    """spitz zulaufende Klinge/Blatt von p0 nach p1"""
    d = np.array([x1 - x0, y1 - y0]); l = np.hypot(*d); d /= l; nrm = np.array([-d[1], d[0]]); t = np.linspace(0, 1, n)
    mid = np.array([x0, y0]) + d * (t * l)[:, None] + nrm * (np.sin(t * np.pi) * bend)[:, None]; hw = (np.sin(np.pi * t ** .8) * w * .5)[:, None]
    return [tuple(p) for p in np.vstack([mid + nrm * hw, (mid - nrm * hw)[::-1]])]
def tusk(x0, y0, x1, y1, w, bend, n=22):
    d = np.array([x1 - x0, y1 - y0]); l = np.hypot(*d); d /= l; nrm = np.array([-d[1], d[0]]); t = np.linspace(0, 1, n)
    mid = np.array([x0, y0]) + d * (t * l)[:, None] + nrm * (np.sin(t * np.pi * .9) * bend)[:, None]; hw = ((1 - t) ** .75 * w * .5)[:, None]
    return [tuple(p) for p in np.vstack([mid + nrm * hw, (mid - nrm * hw)[::-1]])]
def glyph(seed, kind):
    r = np.random.default_rng(seed); out = []
    if kind == 'storm':
        out.append([(0, -1), (0, 1)]) if r.random() < .6 else out.append(bez((-.5, .9), (-.9, -1.1), (.5, -.8)))
        for _ in range(r.integers(2, 4)):
            y = r.choice([-1, -.5, 0, .5]); sx = r.choice([-1, 1]); out.append([(0, y), (sx * .6, y + r.choice([-.45, .45]))] + ([(sx * .6, y + .9)] if r.random() < .3 else []))
    elif kind == 'orc':
        for _ in range(r.integers(3, 5)):
            a = r.uniform(-.7, .7); b = r.uniform(-.7, .7); out.append([(a, -1 + r.random() * .4), (b, r.uniform(-.2, .4)), (r.uniform(-.7, .7), 1)] if r.random() < .4 else [(a, -1), (b, 1)])
    elif kind == 'moon':
        out.append(bez((-.6, -.9), (.9, 0), (-.6, .9))); out.append(bez((-.6, .9), (.1, 0), (-.6, -.9))) if r.random() < .5 else out.append([(0, -.6), (.6, 0), (0, .6)]); 
        if r.random() < .6: out.append(bez((.1, .9), (.8, .5), (.7, -.7)))
    else:
        out.append([(0, -1), (0, 1)])
        for y in (-.5, 0, .5):
            if r.random() < .7: out.append([(-.55, y - .3), (0, y), (.55, y - .3)])
    return out
def glow(core, n, r1=.012, r2=.045, g=.55):
    d = edt(core < .5) / (n / 2); return np.maximum(core, g * np.exp(-(d / r1)) + .30 * np.exp(-(d / r2)))
# ------------------------------------------------------------------ Partikel
def mask3d(kind, n=512):
    """kleine Strahlenmarsch-Skulptur: 'orc' = Ahnenmaske mit Hauern, 'skull' = Eisschädel"""
    y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j].astype(F); x = x * 1.12; y = y * 1.12
    ln = lambda *a: np.sqrt(sum(q * q for q in a))
    def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
    def cap(px, py, pz, a, b, r0, r1):
        a, b = np.array(a, F), np.array(b, F); ba = b - a; h = np.clip(((px - a[0]) * ba[0] + (py - a[1]) * ba[1] + (pz - a[2]) * ba[2]) / (ba @ ba), 0, 1)
        return ln(px - a[0] - ba[0] * h, py - a[1] - ba[1] * h, pz - a[2] - ba[2] * h) - (r0 + (r1 - r0) * h)
    def sd(px, py, pz):
        ax = np.abs(px)
        if kind == 'orc':
            d = (ln(ax / .56, (py - .05) / .66, pz / .42) - 1) * .42
            d = smin(d, cap(ax, py, pz, (0, -.42, .16), (.24, -.5, .14), .24, .2), .12)      # Kiefer
            d = smin(d, cap(ax, py, pz, (.06, .22, .38), (.46, .40, .20), .085, .07), .06)    # Brauenwulst
            d = smin(d, cap(ax, py, pz, (0, .15, .40), (0, -.13, .50), .06, .13), .07)        # Nase
            d = smin(d, cap(ax, py, pz, (.36, .02, .28), (.46, -.12, .2), .10, .09), .08)     # Wange
            d = np.maximum(d, -(ln((ax - .235) / 1.35, (py - .09) + (ax - .235) * -.35, pz - .43) - .115))  # Augen
            d = np.maximum(d, -(cap(ax, py, pz, (0, -.40, .44), (.2, -.36, .40), .05, .035)))
            for s in range(3): d = np.maximum(d, -(cap(ax, py, pz, (.05 + s * .1, .48 + s * .02, .44 - s * .04), (.07 + s * .13, .66, .3 - s * .05), .018, .012)))
            t = np.minimum(cap(ax, py, pz, (.20, -.44, .40), (.27, -.18, .52), .062, .045), cap(ax, py, pz, (.27, -.18, .52), (.24, -.02, .53), .045, .008))
            h = np.minimum(cap(ax, py, pz, (.36, .50, .05), (.56, .70, .06), .12, .085), cap(ax, py, pz, (.56, .70, .06), (.50, 1.02, .12), .085, .008))
            return np.minimum(d, np.minimum(t, h)), np.where(np.minimum(t, h) < d, 1, 0)
        d = (ln(ax / .60, (py - .22) / .60, pz / .55) - 1) * .5
        d = smin(d, cap(ax, py, pz, (.0, -.42, .22), (.17, -.46, .2), .17, .13), .1)
        d = smin(d, cap(ax, py, pz, (.05, .16, .46), (.44, .22, .3), .06, .06), .06); d = smin(d, cap(ax, py, pz, (.3, -.08, .34), (.46, .0, .15), .08, .07), .05)
        d = np.maximum(d, -(ln((ax - .235), (py - .04) * 1.1, pz - .46) - .165)); d = np.maximum(d, -cap(ax, py, pz, (.02, -.10, .56), (.06, -.2, .5), .03, .05))
        for s in range(4): d = np.maximum(d, -cap(ax, py, pz, (.0 + s * .085, -.36, .46 - s * .03), (.0 + s * .085, -.54, .46 - s * .03), .016, .013))
        h = np.minimum(cap(ax, py, pz, (.4, .58, .1), (.5, .95, .1), .09, .01), cap(ax, py, pz, (.15, .74, .1), (.18, 1.08, .1), .08, .01))
        return np.minimum(d, h), np.where(h < d, 1, 0)
    pz = np.full_like(x, 1.2); hit = np.zeros_like(x, bool)
    for _ in range(70): d, m = sd(x, y, pz); pz = pz - np.where(hit, 0, d * .8); hit |= d < .003
    hit &= pz > -.6; e = .006; g = lambda dx, dy, dz: sd(x + dx, y + dy, pz + dz)[0]
    nx, ny, nz = g(e, 0, 0) - g(-e, 0, 0), g(0, e, 0) - g(0, -e, 0), g(0, 0, e) - g(0, 0, -e); l = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2) + 1e-6; nx, ny, nz = nx / l, ny / l, nz / l
    ao = np.clip(.35 + g(nx * .12, ny * .12, nz * .12) / .12 * .65, 0, 1)
    dif = np.clip(-.45 * nx + .75 * ny + .5 * nz, 0, 1); spec = np.clip(-.3 * nx + .55 * ny + .78 * nz, 0, 1) ** 22
    dent = fbm(n, 10, 4, 3); S = (.10 + .55 * dif * (.7 + .6 * dent) + .5 * spec + .25 * np.clip(ny, 0, 1) * (1 - nz)) * ao; S = np.where(m > 0, S * 1.5 + .06, S)
    ex, ey = np.abs(x) - (.245 if kind == 'orc' else .235), y - (.09 if kind == 'orc' else .03); ed = np.sqrt(ex * ex + (ey * (1.7 if kind == 'orc' else 1.2) - ex * .5 * (kind == 'orc')) ** 2)
    eye = np.exp(-(ed / .075) ** 2) * 1.2 + .35 * np.exp(-(ed / .16) ** 2)
    L = np.clip(S * .38, 0, .37) + eye * hit; A = np.maximum(hit.astype(F), np.clip(eye - .15, 0, 1) * .8)
    f = lambda q: np.asarray(Image.fromarray(q.astype(F)).resize((256, 256), Image.LANCZOS))
    return np.clip(f(L), 0, 1), np.clip(f(A), 0, 1)
if 'particles' in want:
    W = 256; AL = np.zeros((10 * W, 8 * W), F); AA = AL.copy()
    y, x = np.mgrid[-1:1:W * 1j, -1:1:W * 1j].astype(F); r = np.sqrt(x * x + y * y); th = np.arctan2(y, x)
    edge = sm(1, .86, np.maximum(np.abs(x), np.abs(y)))
    def put(i, L, A): v, u = divmod(i, 8); AL[v * W:v * W + W, u * W:u * W + W] = L; AA[v * W:v * W + W, u * W:u * W + W] = A * edge
    def up(a, z, cy=.5): # Ausschnitt der Simulation vergrößern
        n = a.shape[0]; h = n / z / 2; c = n / 2; q = np.linspace(-1, 1, W); return np.clip(map_coordinates(a, np.meshgrid(cy * n + q * h, c + q * h, indexing='ij'), order=3, mode='constant'), 0, None)
    det = fbm(W, 12, 4, 9) - .5
    e = np.load(C + 'explosion.npy'); idx = np.round(1 + 64 * (np.arange(16) / 15) ** 1.35).astype(int)
    for i, k in enumerate(idx):
        S, Hh, A = (up(q, 1.12, .52) for q in e[k]); h = np.clip(Hh / (9.5 * (1 - .75 * i / 15)), 0, 1) ** .8; h = np.clip(h * (.62 + .55 * S) + det * .22 * (h > .1), 0, 1); al = np.clip(A * 1.15 + h * .7 + det * .25 * (A > .03), 0, 1); al = sm(.06, .85, al)
        s = np.clip(S * 1.25 + det * .16, 0, 1); put(i, np.clip(np.maximum(s * .36, .36 * s + h * .95), 0, 1), al)
    f = np.load(C + 'flame.npy'); n = 16; st = 2.5
    for i in range(n):
        def fr(k): a = int(k) % len(f); return f[a]
        k = i * st; w = i / n; A0 = fr(k + 0); B0 = fr(k + n * st) if k + n * st < len(f) else f[-1]
        mix = [B0[c] * (1 - w) + A0[c] * w for c in range(3)] if False else A0
        S, Hh, A = (up(q, 1.35, .60) for q in mix); yb = np.linspace(0, 1, W)[:, None]; base = sm(.02, .30, yb + .12 * np.sin(x * 9 + i)) * sm(1.02, .80, yb + .55 * np.abs(x) ** 2 * 1.4); h = np.clip(Hh / 17, 0, 1) ** .85 * (.6 + .5 * S); h = np.clip(h + det * .16 * (h > .05), 0, 1) * base
        put(16 + i, np.clip(.34 + h * .72, 0, 1), sm(.03, .24, h))
    p = np.load(C + 'puff.npy'); idx = np.round(1 + 58 * (np.arange(16) / 15) ** 1.2).astype(int)
    for i, k in enumerate(idx):
        S, Hh, A = (up(q, 1.15, .56) for q in p[k]); put(32 + i, np.clip(S * 1.2 + det * .15, 0, 1), sm(.05, .9, np.clip(A * 1.2 + det * .22 * (A > .03), 0, 1)))
    put(48, np.clip(1.15 * np.exp(-(r / .22) ** 2), 0, 1), np.clip(np.exp(-(r / .38) ** 2) * .8 + .2 * np.exp(-r * 4), 0, 1) * sm(1, .6, r))
    fl = np.exp(-np.abs(y) * 30 / (1.02 - np.minimum(np.abs(x), 1))) * sm(1, .1, np.abs(x)) + np.exp(-np.abs(x) * 30 / (1.02 - np.minimum(np.abs(y), 1))) * sm(1, .1, np.abs(y))
    xd, yd = (x + y) * .7071, (x - y) * .7071; fl += .6 * (np.exp(-np.abs(yd) * 40) * sm(.6, .0, np.abs(xd)) + np.exp(-np.abs(xd) * 40) * sm(.6, .0, np.abs(yd))) + np.exp(-(r / .16) ** 2)
    put(49, np.clip(fl, 0, 1), np.clip(fl * 1.1, 0, 1))
    t = (x + 1) / 2; wd = .16 * t ** .8 * np.sqrt(np.clip(1 - ((t - .82) / .18).clip(0) ** 2, 0, 1)) + 1e-3; q = np.exp(-(y / wd) ** 2) * sm(0, .2, t); put(50, np.clip(q * t * 1.3, 0, 1), np.clip(q * 1.1, 0, 1) * sm(0, .5, t))  # Funke, Kopf rechts
    eb = sm(.55, .35, r + .18 * np.sin(th * 3 + 1) + .1 * np.sin(th * 5)); put(51, np.clip(eb * (1.1 - r), 0, 1), np.clip(eb + .3 * np.exp(-(r / .4) ** 2), 0, 1))
    def cell(i, body, edge_=None, inner=.45, gl=.25): # Fläche mit heller Kante
        b = body.a() if isinstance(body, Cv) else body; d = edt(b > .5) / (W / 2); L = np.clip(inner + (1 - inner) * np.exp(-d / .035), 0, 1)
        if edge_ is not None: L = np.maximum(L, edge_.a())
        d2 = edt(b < .5) / (W / 2); put(i, L, np.clip(np.maximum(b, gl * np.exp(-d2 / .07)), 0, 1))
    c = Cv(W).poly([(-.12, .9), (-.30, .1), (-.05, -.92), (.26, -.1), (.16, .85)]); e2 = Cv(W).line([(-.05, -.9), (.02, .1), (.0, .85)], .03).line([(.02, .1), (.26, -.1)], .02).line([(.02, .1), (-.3, .1)], .02); cell(52, c, e2, .3)
    c = Cv(W).poly(lens(0, .9, 0, -.92, .85, .12)); e2 = Cv(W).line(bez((0, .95), (.18, 0), (0, -.9)), .035); [e2.line([(.09, yy + .2), (sx * .3 + .09, yy)], .02) for yy in (-.4, -.1, .2, .5) for sx in (-1, 1)]; cell(53, c, e2, .35)
    c = Cv(W).poly(lens(0, .75, 0, -.95, .5, .1)); e2 = Cv(W).line(bez((-.05, .98), (.16, .1), (0, -.92)), .03); [c.poly([(sx * .5, yy - .02), (.08, yy + .22), (.08, yy + .28)], 0) for yy, sx in ((-.2, 1), (.25, -1), (.4, 1))]; cell(54, c, e2, .4)
    cell(55, Cv(W).poly([(0, -.7), (.75, .1), (.75, .5), (0, -.25), (-.75, .5), (-.75, .1)]).poly([(0, .1), (.5, .62), (.5, .85), (0, .38), (-.5, .85), (-.5, .62)]), None, .5)
    put(56, *mask3d('orc')); put(59, *mask3d('skull'))
    cn = Cv(W).disc(.72); e2 = Cv(W).ring(.68, .06).ring(.5, .03).poly(lens(-.34, -.1, .34, .16, .24, .1)).poly(lens(.34, -.1, -.34, .16, .24, -.1)); cell(57, cn, e2, .45, .15)
    mo = np.clip(Cv(W).disc(.78).a() - Cv(W).disc(.66, x=.30, y=-.14).a(), 0, 1); cell(58, mo, None, .55, .4)
    sn = Cv(W); [sn.line(rot([(0, 0), (0, -.88)], a), .06) and [sn.line(rot([(0, -k), (sx * .22 * (1.2 - k), -k - .2)], a), .045) for k in (.3, .55) for sx in (-1, 1)] for a in np.arange(6) * math.pi / 3]; cell(60, sn, None, .8, .3)
    sh = [(0, -.8), (.62, -.62), (.6, .05), (.36, .52), (0, .88), (-.36, .52), (-.6, .05), (-.62, -.62)]; e2 = Cv(W).line([(k[0] * .74, k[1] * .74) for k in sh + sh[:1]], .035).poly(lens(-.02, .05, -.42, -.32, .2, -.1)).poly(lens(.02, .05, .42, -.32, .2, .1)).poly(lens(0, .4, 0, -.2, .16)); cell(61, Cv(W).poly(sh), e2, .3)
    rk = Cv(W).poly([(-.55, .2), (-.35, -.5), (.1, -.7), (.6, -.25), (.5, .4), (0, .62)]); v = np.clip(.5 - .4 * x * .6 - .5 * y, 0, 1) * (.8 + .5 * det); facet = np.where(y > .5 * x + .05, .45, 1) * np.where(x > .15 - y * .3, .7, 1); put(62, np.clip(v * facet, 0, 1), rk.a())
    st5 = [( (.85 if k % 2 == 0 else .3) * math.sin(k * math.pi / 4), -(.85 if k % 2 == 0 else .3) * math.cos(k * math.pi / 4)) for k in range(8)]; cell(63, Cv(W).poly(st5), Cv(W).line([(-.5, 0), (.5, 0)], .05).line([(0, -.5), (0, .5)], .05), .6, .4)
    # Rauchfahne: S-Kurve mit Strähnen
    yy = (1 - y) / 2; cx = .30 * np.sin(yy * 6.2 + .4) * (.4 + yy); wv = .30 * np.clip(np.sin(yy * math.pi), 0, 1) ** .7 + 1e-3; q = (x - cx) / wv; st_ = .5 + .5 * np.sin(q * 7 + yy * 9 + 5 * fbm(W, 4, 3, 4)); a = sm(1.05, .55, np.abs(q) + .5 * (fbm(W, 6, 4, 12) - .5)); put(64, np.clip(st_ ** 2 * .9, 0, 1), a * (.55 + .45 * st_))
    cl = Cv(W); [cl.poly(tusk(-.55 + k * .42, -.8 + abs(k - 1) * .12, -.32 + k * .32, .85 - abs(k - 1) * .2, .26, .16)) for k in range(3)]; cell(65, cl, None, .5, .35)
    cell(66, Cv(W).poly([(-.13, -.9), (.13, -.9), (.13, -.2), (.02, -.02), (-.06, -.18), (-.13, -.05)]).poly([(-.13, .16), (-.03, .02), (.05, .2), (.13, .1), (.13, .42), (-.13, .42)]).poly([(-.45, .4), (.45, .4), (.45, .54), (-.45, .54)]).poly([(-.09, .5), (.09, .5), (.09, .9), (-.09, .9)]), None, .5, .3)
    ln_ = np.exp(-(y / (.10 * (1 - x * x).clip(0) ** 1.5 + 1e-3)) ** 2); put(67, np.clip(ln_ * 1.1, 0, 1), ln_)
    tk = Cv(W).poly(tusk(-.55, .72, .5, -.8, .36, -.34)).poly(tusk(.55, .72, -.5, -.8, .36, .34)); e2 = Cv(W).line([(-.72, .5), (-.4, .78)], .06).line([(.72, .5), (.4, .78)], .06); cell(68, tk, e2, .45, .3)
    fa = Cv(W).poly(lens(0, .55, 0, -.55, .26)).poly([(-.10, .4), (.10, .4), (.24, .85), (0, .72), (-.24, .85)])
    for sx in (-1, 1): [fa.poly(lens(sx * .05, -.05 + k * .05, sx * (.95 - k * .09), -.62 + k * .22, .17, sx * .10)) for k in range(6)]
    cell(69, fa, None, .5, .3)
    bL = np.exp(-(r / .13) ** 2) * 1.1; rr = np.random.default_rng(31)  # Aufblitzen: viele dünne, ungleich lange Strahlen
    for k in range(26):
        a0 = k * 2 * math.pi / 26 + rr.uniform(-.11, .11); l0 = rr.choice([rr.uniform(.25, .5), rr.uniform(.6, .97)]); w0 = rr.uniform(.012, .030); u_ = x * math.cos(a0) + y * math.sin(a0); v_ = -x * math.sin(a0) + y * math.cos(a0); q = np.clip(u_ / l0, 0, 1)
        bL = np.maximum(bL, np.exp(-(v_ / (w0 * (1 - q) ** .7 * (.4 + 1.6 * q ** .5) + 2e-3)) ** 2) * (u_ > 0) * (u_ < l0) * (1 - q) ** .55)
    put(70, np.clip(bL, 0, 1), np.clip(bL * 1.1 + .25 * np.exp(-(r / .3) ** 2), 0, 1))
    ri = np.exp(-((r - .8) / .035) ** 2); put(71, ri, np.clip(ri + .35 * np.exp(-((r - .8).clip(None, 0) / .16) ** 2) * (r < .8), 0, 1))
    for k in range(8):
        g = Cv(W); [g.line([(px * .55, py * .75) for px, py in s_], .085) for s_ in glyph(40 + k * 7, 'storm' if k < 3 else 'orc' if k < 6 else 'moon')]; cell(72 + k, g, None, .85, .45)
    save(AL, AA, 'particles', 86)
# ------------------------------------------------------------------ Bodenzeichen
if 'decals' in want:
    W = 768; DL = np.zeros((2 * W, 4 * W), F); DA = DL.copy(); y, x = np.mgrid[-1:1:W * 1j, -1:1:W * 1j].astype(F); r = np.sqrt(x * x + y * y); th = np.arctan2(y, x)
    def put(i, L, A): v, u = divmod(i, 4); DL[v * W:v * W + W, u * W:u * W + W] = L; DA[v * W:v * W + W, u * W:u * W + W] = A * sm(1, .985, np.maximum(np.abs(x), np.abs(y)))
    def circle(i, c):
        a = c.a(); dd = edt(a > .5) / (W / 2); inner = sm(.010, .020, dd); a2 = a * (1 - .72 * inner)  # große Flächen: helle Kante, ruhige Füllung
        put(i, sm(.35, 1, a) * (1 - .75 * inner), np.where(a > .5, a2, glow(a, W)))
    def glyphs(c, kind, n, R, s, w, off=0):
        for k in range(n):
            a = (k + off) * 2 * math.pi / n
            for st in glyph(100 + k * 3 + n, kind): c.line(rot([(px * s * .62, py * s) for px, py in st], a, R * math.sin(a), -R * math.cos(a)), w)
    ngon = lambda n, R, off=0: [(R * math.sin((k + off) * 2 * math.pi / n), -R * math.cos((k + off) * 2 * math.pi / n)) for k in range(n + 1)]
    # Bänder: innen <0.5, Mitte 0.5-0.785, außen >0.785 -> drehen im Shader verschieden schnell
    c = Cv(W).ring(.965, .016).ring(.93, .007).ring(.80, .012); glyphs(c, 'storm', 16, .865, .042, .011) # Sturm
    c.ring(.77, .006).line(ngon(6, .755), .009).line(ngon(6, .755, .5), .009).ring(.53, .008)
    for k in range(12): a = k * math.pi / 6; c.line([(.53 * math.sin(a), -.53 * math.cos(a)), (.64 * math.sin(a), -.64 * math.cos(a))], .007)
    c.ring(.47, .012).line(ngon(4, .45), .008).line(ngon(4, .45, .5), .008).ring(.27, .012).ring(.23, .006)
    for k in range(3): c.poly(rot(tusk(0, -.02, .02, -.2, .07, .07), k * 2 * math.pi / 3))
    circle(0, c)
    c = Cv(W).ring(.965, .020).ring(.80, .010)  # Licht: Federkranz, Strahlen, Falke
    for k in range(24): a = k * math.pi / 12; c.line(rot(bez((0, .07), (.075, .0), (.01, -.065)), a, .88 * math.sin(a), -.88 * math.cos(a)), .010); c.line(rot(bez((.0, .07), (-.05, .02), (.01, -.065)), a, .88 * math.sin(a), -.88 * math.cos(a)), .007)
    for k in range(16): a = k * math.pi / 8; q = .765 if k % 2 == 0 else .66; c.poly([(.56 * math.sin(a - .045), -.56 * math.cos(a - .045)), (q * math.sin(a), -q * math.cos(a)), (.56 * math.sin(a + .045), -.56 * math.cos(a + .045))])
    c.ring(.53, .010).ring(.47, .016).poly(lens(0, .24, 0, -.26, .11)).poly([(-.04, .18), (.04, .18), (.12, .38), (0, .32), (-.12, .38)])
    for sx in (-1, 1): [c.poly(lens(sx * .03, -.04 + k * .025, sx * (.41 - k * .045), -.2 + k * .1, .055, sx * .05)) for k in range(6)]
    circle(1, c)
    c = Cv(W)  # Orcs: Zahnkranz, grobe Ritzzeichen, gekreuzte Hauer
    jr = lambda R, w, n=64, j=.008, s=1: c.line([((R + np.random.default_rng(s * 100 + k % n).uniform(-j, j)) * math.sin(k * 2 * math.pi / n), -(R + np.random.default_rng(s * 100 + k % n).uniform(-j, j)) * math.cos(k * 2 * math.pi / n)) for k in range(n + 1)], w)
    jr(.955, .024, 60, .008, 1); jr(.80, .012, 40, .007, 2)
    for k in range(10): a = (k + .5) * 2 * math.pi / 10; c.poly(rot(tusk(-.07, -.05, .10, .10, .075, .04), a, .895 * math.sin(a), -.895 * math.cos(a)))
    glyphs(c, 'orc', 10, .875, .046, .018)
    for k in range(5): a = k * 2 * math.pi / 5; c.poly(rot(tusk(-.16, 0, .26, .10, .10, -.12), a, .66 * math.sin(a), -.66 * math.cos(a)))
    jr(.53, .012, 36, .009, 3); jr(.46, .020, 30, .009, 4); c.poly(tusk(-.24, .27, .20, -.32, .13, -.14)).poly(tusk(.24, .27, -.20, -.32, .13, .14)); circle(2, c)
    c = Cv(W).ring(.965, .012).ring(.80, .008)  # Natur: Ranken, Blätter, Mondphasen
    pts = lambda ph: [((.882 + .055 * math.sin(k / 240 * 2 * math.pi * 12 + ph)) * math.sin(k / 240 * 2 * math.pi), -(.882 + .055 * math.sin(k / 240 * 2 * math.pi * 12 + ph)) * math.cos(k / 240 * 2 * math.pi)) for k in range(241)]
    c.line(pts(0), .010).line(pts(math.pi), .010)
    for k in range(8):
        a = k * math.pi / 4; c.poly(rot(lens(0, .12, 0, -.12, .10, .015), a, .66 * math.sin(a), -.66 * math.cos(a))); a += math.pi / 8; c.poly(rot(lens(-.07, .0, .07, .0, .05, .03), a, .60 * math.sin(a), -.60 * math.cos(a)))
        c.disc(.014, 255, .72 * math.sin(a), -.72 * math.cos(a))
    c.ring(.53, .007).ring(.47, .010); c.disc(.34); c.disc(.30, 0, .11, -.05); [c.poly(rot(lens(0, 0, 0, -.13, .045), k * math.pi / 4, .13, -.05)) for k in range(8)]; circle(3, c)
    c = Cv(W).line(ngon(12, .965), .016).line(ngon(12, .81, .5), .010); glyphs(c, 'bone', 12, .872, .040, .012)  # Frost und Gebein
    for k in range(6):
        a = k * math.pi / 3; P = lambda q: rot(q, a); c.line(P([(0, -.5), (0, -.77)]), .014); [c.line(P([(0, -q), (s * .08, -q - .07)]), .010) for q in (.56, .64) for s in (-1, 1)]; a += math.pi / 6; c.poly(rot(lens(0, .08, 0, -.12, .05), a, .63 * math.sin(a), -.63 * math.cos(a)))
        a = k * math.pi / 3; c.line(rot([(0, 0), (0, -.43)], a), .016); [c.line(rot([(0, -q), (s * .1, -q - .09)], a), .012) for q in (.14, .27) for s in (-1, 1)]
    c.line(ngon(6, .47, .5), .012).line(ngon(6, .53), .007); circle(4, c)
    def cracks(paths):
        """paths: [(pts Nx2, w0, w1, t0, t1)] -> L = Ankunftszeit, A = Riss + Schein"""
        S = W * 3; im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); tm = Image.new('F', (S, S), 1.); dt = ImageDraw.Draw(tm); m = lambda p: ((p[0] * .5 + .5) * S, (p[1] * .5 + .5) * S)
        for P, w0, w1, t0, t1 in paths:
            n = len(P) - 1
            for k in range(n):
                f0 = k / n; w = (w0 + (w1 - w0) * f0) * .5 * S; a, b = m(P[k]), m(P[k + 1]); q = [a, b]; dt.line(q, fill=t0 + (t1 - t0) * f0, width=max(3, int(w + 3))); d.line(q, fill=255, width=max(2, int(w))); d.ellipse([a[0] - w / 2, a[1] - w / 2, a[0] + w / 2, a[1] + w / 2], fill=255); dt.ellipse([a[0] - w / 2, a[1] - w / 2, a[0] + w / 2, a[1] + w / 2], fill=t0 + (t1 - t0) * f0)
        m_ = np.asarray(im.resize((W, W), Image.LANCZOS), F) / 255; T = np.asarray(tm.resize((W, W), Image.NEAREST)); dd, ix = edt(m_ < .5, return_indices=True); dd /= W / 2; T = gf(T[ix[0], ix[1]], 1.5)
        inn = edt(m_ > .5) / (W / 2); A = np.where(m_ > .5, np.clip(.62 + inn * 30, 0, 1), np.maximum(m_ * .62, .5 * np.exp(-dd / .028))); return np.clip(T, 0, 1), A
    def walk(p, a, l, step, wob, r):
        P = [p]
        while l > 0: a += r.normal() * wob; s = step * r.uniform(.6, 1.4); p = (p[0] + s * math.cos(a), p[1] + s * math.sin(a)); P.append(p); l -= s
        return P, a
    r_ = np.random.default_rng(3); ps = []
    for k in range(9):
        a = k * 2 * math.pi / 9 + r_.uniform(-.25, .25); l = r_.uniform(.62, .92); P, _ = walk((0, 0), a, l, .055, .17 if k % 2 else .10, r_); ps.append((P, .046, .006, 0, l))
        for _ in range(3):
            j = r_.integers(3, len(P) - 2); f0 = j / len(P); dx, dy = P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]; Q, _ = walk(P[j], math.atan2(dy, dx) + r_.choice([-1, 1]) * r_.uniform(.5, 1), .24 * (1.2 - f0), .035, .35, r_); ps.append((Q, .020, .004, f0 * l, f0 * l + .25))
    T, A = cracks(ps); put(5, T, A * sm(1, .9, r))
    r_ = np.random.default_rng(8); ps = []; P = [(-.97, 0)]  # Riss entlang +x; Breite des Bilds = Länge
    while P[-1][0] < .93: P.append((P[-1][0] + r_.uniform(.03, .07), float(np.clip(P[-1][1] * .7 + r_.normal() * .075, -.2, .2))))
    ps.append((P, .075, .02, 0, .95))
    for k in range(26):
        j = r_.integers(1, len(P) - 3); s = r_.choice([-1, 1]); f0 = j / len(P); Q, a = walk(P[j], s * r_.uniform(.5, 1.25), r_.uniform(.25, .75), .07, .32, r_); ps.append((Q, .036, .006, f0 * .95, f0 * .95 + .16))
        if len(Q) > 4: ps.append((walk(Q[len(Q) // 2], a + r_.choice([-1, 1]) * .9, .25, .05, .3, r_)[0], .025, .006, f0 + .08, f0 + .2))
    T, A = cracks(ps); put(6, T, A)
    n1 = fbm(W, 6, 6, 21); sp = .62 + .3 * (np.interp((th + math.pi) / (2 * math.pi) * 40, np.arange(41), (lambda q: np.r_[q, q[:1]])(rng.random(40))) - .5) + .35 * (n1 - .5); a = sm(1.12, .35, r / sp) ; put(7, np.clip(n1 * 1.3 - .2 + .5 * sm(.35, .0, r), 0, 1), np.clip(a * (.75 + .5 * (n1 - .3)), 0, 1))
    save(DL, DA, 'decals', 86)
# ------------------------------------------------------------------ Lichtformen: Falke, Schutzwall, Strahlen
if 'shapes' in want:
    S = 4; w, h = 1024, 512; L = Image.new('F', (w * 2, h * 2), 0); A = Image.new('F', (w * 2, h * 2), 0); dl, da = ImageDraw.Draw(L), ImageDraw.Draw(A)
    P = lambda pts: [(w + px * w * .98, h + py * h * .95) for px, py in pts]  # x -1..1 Spannweite, y -1 (Schnabel) .. 1 (Schwanz); py doppelt gestreckt
    def feather(x0, y0, x1, y1, wd, bend, l0, al):
        # Seitenverhältnis 2:1 berücksichtigen
        q = [(a, b * 2) for a, b in lens(x0, y0 / 2, x1, y1 / 2, wd, bend, 26)]; dl.polygon(P(q), fill=l0); da.polygon(P(q), fill=al); dl.line(P(q[:26]), fill=1., width=5); dl.line(P(q[26:]), fill=.75, width=3); ax = [((q[k][0] + q[51 - k][0]) / 2, (q[k][1] + q[51 - k][1]) / 2) for k in range(3, 24)]; dl.line(P(ax), fill=min(1, l0 + .3), width=3)
    for k in range(7): u = (k - 3) / 3; feather(0, .25, u * .16, .97 - abs(u) * .10, .055, 0, .30, .75)
    arm = lambda t: (.06 + .50 * t, -.28 - .42 * math.sin(t * 2.2))
    for sx in (-1, 1):
        for k in range(11):                    # Handschwingen, außen zuerst
            t = k / 10; a = arm(1 - t * .45); ang = -.35 + t * 1.45; l = .47 - .10 * t; feather(sx * a[0], a[1], sx * (a[0] + l * math.cos(ang)), a[1] + 2 * l * math.sin(ang), .062, sx * -.03, .26 + .02 * k, .72)
        for k in range(9): a = arm(.55 - k * .06); feather(sx * a[0], a[1], sx * (a[0] + .10 - k * .012), a[1] + .72 - k * .015, .066, sx * -.02, .34, .78)
        for row, (ln2, n, l0) in enumerate(((.42, 13, .42), (.25, 12, .52), (.13, 11, .64))):
            for k in range(n): t = 1 - k / n; a = arm(t); feather(sx * a[0], a[1] - .02, sx * (a[0] + .05 + .11 * t * ln2 * 2), a[1] + ln2, .05, sx * -.015, l0, .88)
        dl.line(P([(sx * arm(t)[0], arm(t)[1]) for t in np.linspace(0, 1, 30)]), fill=1., width=16); da.line(P([(sx * arm(t)[0], arm(t)[1]) for t in np.linspace(0, 1, 30)]), fill=1., width=16)
    feather(0, .62, 0, -.80, .13, 0, .5, .95); [feather(q * .028, -.62 + j * .13, q * .034, -.36 + j * .13, .036, 0, .40 + .02 * j, .95) for j in range(6, -1, -1) for q in (-1, 1, 0)]; 
    for q, l0 in (([(0, -.99), (.035, -.86), (.05, -.70), (0, -.55), (-.05, -.70), (-.035, -.86)], .85), ([(0, -1.02), (.018, -.90), (-.018, -.90)], 1.)): dl.polygon(P(q), fill=l0); da.polygon(P(q), fill=1.)
    Lf = np.asarray(L.resize((w, h), Image.LANCZOS)); Af = np.asarray(A.resize((w, h), Image.LANCZOS)); d = edt(Af < .4) / h; Lf = np.clip(Lf, 0, 1); Af = np.maximum(np.clip(Af, 0, 1) * (.35 + .65 * Lf), .30 * np.exp(-d / .02)) * (d < .2)
    # Schutzwall 1024x256, waagrecht kachelbar: 4 Bögen, Spitzen oben
    ww, hh, ss = 1024, 256, 4; im = Image.new('L', (ww * ss, hh * ss), 0); d = ImageDraw.Draw(im); fill = Image.new('L', (ww * ss, hh * ss), 0); df = ImageDraw.Draw(fill)
    def ln2(pts, wd, f=255):
        for o in (-1, 0, 1): d.line([((px + o) * ww * ss, py * hh * ss) for px, py in pts], fill=f, width=int(wd * ss), joint='curve')
    def pg(pts, f, dd=d):
        for o in (-1, 0, 1): dd.polygon([((px + o) * ww * ss, py * hh * ss) for px, py in pts], fill=f)
    ln2([(-.1, .965), (1.1, .965)], 9); ln2([(-.1, .89), (1.1, .89)], 3)
    for k in range(4):
        x0 = k / 4; X = lambda q: x0 + q / 4; top = bez((X(0), .10), (X(.10), .62), (X(.36), .52), 24) + bez((X(.36), .52), (X(.42), .48), (X(.43), .30), 10); mir = [(2 * X(.5) - a, b) for a, b in top]
        pg(top + [(X(.5), .2), (X(.5), .96), (X(0), .96)], 255, df); pg(mir + [(X(.5), .2), (X(.5), .96), (X(1), .96)], 255, df)
        for q in (top, mir): ln2(q, 7)
        for sx in (1, -1):
            m = (lambda q: X(.5) + (X(q) - X(.5)) * sx); ln2(bez((m(.02), .30), (m(.12), .72), (m(.38), .64)), 3); ln2(bez((m(.04), .88), (m(.05), .55), (m(.22), .66)), 5); ln2(bez((m(.22), .66), (m(.33), .74), (m(.30), .88)), 4); ln2(bez((m(.43), .30), (m(.34), .62), (m(.5), .88)), 6); ln2(bez((m(.02), .30), (m(.0), .6), (m(.0), .9)), 4)
            pg([(a, b) for a, b in [(X(.5), .30), (m(.455), .50), (X(.5), .72)]], 255); pg([(a, b) for a, b in tusk(X(.5) * 4, .80 / 1, (X(.5) + sx * .018) * 4, .46, .05, sx * .03)] and [(X(.5), .82), (m(.40), .52), (m(.47), .66)], 220)
    Lw = np.asarray(im.resize((ww, hh), Image.LANCZOS), F) / 255; fl = np.asarray(fill.resize((ww, hh), Image.LANCZOS), F) / 255; dd = edt(np.hstack([Lw] * 3) < .5)[:, ww:2 * ww] / hh; yy = np.linspace(0, 1, hh)[:, None]
    Aw = np.clip(np.maximum(Lw, .42 * np.exp(-dd / .02) + .22 * np.exp(-dd / .09)) + fl * .13 * (.3 + yy), 0, 1); Lw = np.clip(Lw + .25 * np.exp(-dd / .03), 0, 1)
    # Strahlen: senkrechte Bahnen, kachelbar
    q = np.zeros(ww); r_ = np.random.default_rng(2)
    for _ in range(46): c0, s0, a0 = r_.random() * ww, r_.uniform(1.5, 26), r_.uniform(.15, .8); dx = np.abs((np.arange(ww) - c0 + ww / 2) % ww - ww / 2); q += a0 * np.exp(-(dx / s0) ** 2) * (1 if s0 < 12 else .5)
    q = np.clip(q / 1.25, 0, 1); Lb = np.repeat(q[None], hh, 0) * (.8 + .2 * fbm(1024, 8, 3, 5)[:hh]); Ab = np.clip(.12 + .88 * Lb, 0, 1)
    save(np.vstack([Lf, Lw, Lb]).astype(F), np.vstack([Af, Aw, Ab]).astype(F), 'shapes', 88)
