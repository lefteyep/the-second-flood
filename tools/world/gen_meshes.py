# Baut alle Netze der Arena -> game/assets/world/world.bin  und Platzierung -> layout.json, Bodenmischung -> ctl1/ctl2.webp
import numpy as np, json, sys
import bpy
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from PIL import Image
from meshlib import *; import meshlib as ml
from layout import *; import texlib as tx
OUT = '/root/fw/game/assets/world/'; r = np.random.default_rng(11); MESH = {}; PLACE = {}
pi = np.pi
def ty(*c): return tint(*c)
STONE = ty('#837d72', DRESSED); STONE_L = ty('#8d877b', DRESSED); STONE_D = ty('#625e57', DRESSED); STONE_R = ty('#73645a', DRESSED); IRON = ty('#3d3b3b', METAL); BRASS = ty('#9a7436', METAL); WOODC = ty('#6b533c', WOOD); WOODD = ty('#4a3829', WOOD)
def put(name, x, y, z, ry=0, s=1, c=(1, 1, 1), sy=None, tilt=0): PLACE.setdefault(name, []).append([round(float(v), 3) for v in (x, y, z, ry, s, s if sy is None else sy, tilt, *c)])
# ------------------------------------------------------------- Felswaende
def cellfield(S, Y, seed, cs, cy, per, amp, tilt):
    """Facetten in (Bogen, Hoehe). per = Umfang fuer Periodizitaet"""
    g = np.random.default_rng(seed); ns = max(3, int(round(per / cs))); ny = int(np.ceil(40 / cy)); cs = per / ns
    a, b = np.meshgrid(np.arange(ns), np.arange(ny), indexing='ij'); P = np.c_[((a + g.random(a.shape) * .9) * cs).ravel(), ((b + g.random(a.shape) * .9 + .5 * (a % 2)) * cy - 6).ravel()]; n = len(P); sc = cs / cy
    Q = np.vstack([P, P + [per, 0], P - [per, 0]]); t = cKDTree(Q * [1, sc]); d, i = t.query(np.c_[S.ravel(), Y.ravel() * sc], k=2, workers=4); j = i[:, 0] % n; dl = np.c_[S.ravel(), Y.ravel()] - Q[i[:, 0]]
    off = g.random(n) * amp; tl = g.normal(size=(n, 2)) * tilt; h = off[j] + tl[j, 0] * dl[:, 0] + np.clip(tl[j, 1] - .10, -.5, .5) * dl[:, 1]; e = d[:, 1] - d[:, 0]; return h.reshape(S.shape), e.reshape(S.shape), g.random(n)[j].reshape(S.shape)
def cliff(S, D, per, seed, big=1.0):
    """S Bogen, D Tiefe (positiv nach unten): Vorsprung nach vorn in m, Rillen, Farbe"""
    w = .5 * np.sin(S * .9 + D * .7) + .3 * np.sin(D * 1.9 + S * .33)
    a, ea, ca = cellfield(S + w, D, seed, 6.5, 17, per, 2.3 * big, .16); b, eb, cb = cellfield(S + w * .6, D, seed + 1, 2.5, 5.5, per, 1.0 * big, .22); c, ec, cc = cellfield(S, D, seed + 2, .95, 1.5, per, .30, .22)
    h = a + b + c; cr = np.clip(1 - ea / .7, 0, 1) * .8 + np.clip(1 - eb / .35, 0, 1) * .35; return h - cr * .55, cr, ca * .5 + cb * .3 + cc * .2
def smoothn(P, nu, nv, wrap, flip):
    n = fnormals(P.reshape(-1, 3), grid_faces(nu, nv, False, flip)).reshape(nu, nv, 3)
    if wrap: a = n[0] + n[-1]; a /= np.linalg.norm(a, axis=-1, keepdims=True); n[0] = n[-1] = a
    return n
def rockcol(h, cr, cc, N, D, S, seed, mossy=1.0):
    k = h - ndi.gaussian_filter(h, 3, mode='nearest'); k2 = h - ndi.gaussian_filter(h, 9, mode='nearest'); lum = .82 + .35 * cc + np.clip(k * 1.1, -.35, .5) + np.clip(k2 * .3, -.25, .25); lum *= 1 - .45 * np.clip(cr, 0, 1)
    ao = np.clip(1 + np.clip(k2 * .55, -.6, 0) + np.clip(k * .8, -.35, 0), .2, 1); return np.dstack([lum] * 3), ao
def wrapcat(A): return np.concatenate([A, A[:1]], 0)
# Schlucht: Naht bei Winkel 0
K = 840; dep = np.r_[0, .2, .5, .9, 1.4, 1.95, np.arange(2.55, 14, .62), np.arange(14, 27, .95)]; th = np.arange(K) / K * 2 * pi; per = 2 * pi * 45; S, D = np.meshgrid(th * 45, dep, indexing='ij'); h, cr, cc = cliff(S, D, per, 31); h = h - h.mean()
lip = tx.s01(D, 0, 1.6); jag = np.clip(h, -.6, 1.4) * (1 - lip); prof = 44.7 - D * .30 - 1.3 * tx.s01(D, 4, 12); rad = prof - (h + .8) * lip - jag * .75 * (D > .05); yy = -.17 - D - (1 - lip) * .12 * np.clip(jag, 0, 1); rad[:, 0] = 46.6; rad[:, 1] = np.minimum(rad[:, 1], 45.2)
def cyl(rad, y, th): return np.dstack([rad * np.cos(th)[:, None], y, rad * np.sin(th)[:, None]])
def rockmesh(P, h, cr, cc, D, S, seed, flip, parts, name, wrap=True, base=1.0):
    P, h, cr, cc, D, S = map(wrapcat, (P, h, cr, cc, D, S)); nu, nv = P.shape[:2]; N = smoothn(P, nu, nv, wrap, False); flip = bool((N[..., 0] * P[..., 0] + N[..., 2] * P[..., 2]).mean() * (-1 if name == 'cliff' else 1) < 0); N = -N if flip else N; C, ao = rockcol(h, cr, cc, N, D, S, seed); C = C * base; e = np.linspace(0, nu - 1, parts + 1).astype(int)
    for q in range(parts):
        s = slice(e[q], e[q + 1] + 1); p = P[s]; MESH[f'{name}_{q}'] = mesh(p.reshape(-1, 3), N[s].reshape(-1, 3), np.zeros((p.shape[0] * nv, 2)), np.c_[C[s].reshape(-1, 3), ao[s].reshape(-1)], grid_faces(p.shape[0], nv, False, flip))
rockmesh(cyl(rad, yy, th), h, cr, cc, D, S, 1, False, 8, 'cliff')
# Mittelpfeiler (steht fest unter der Scheibe)
K = 260; dep = np.r_[0, .4, .9, np.arange(1.5, 24, .85)]; th = np.arange(K) / K * 2 * pi; S, D = np.meshgrid(th * 14, dep, indexing='ij'); h, cr, cc = cliff(S, D, 2 * pi * 14, 51, .8); h -= h.mean(); rad = 13.6 + D * .16 + h * .9 * tx.s01(D, 0, 1.5) + 1.2 * np.sin(th * 3 + 1)[:, None] * tx.s01(D, 0, 6); rad[:, 0] = 8; rockmesh(cyl(rad, -3.7 - D, th), h, cr, cc, D, S, 2, True, 1, 'pillar')
# Aussenkante
K = 960; p = np.arange(K) / K; ex, ez = edge(p); dx, dz = np.roll(ex, -1) - np.roll(ex, 1), np.roll(ez, -1) - np.roll(ez, 1); L = np.hypot(dx, dz); nx, nz = dz / L * -1, dx / L; sg = np.sign(nx * ex + nz * ez); nx, nz = nx * sg, nz * sg; per = 660.
dep = np.r_[0, .2, .5, .9, 1.4, 2.0, np.arange(2.7, 26, 1.0)]; S, D = np.meshgrid(p * per, dep, indexing='ij'); h, cr, cc = cliff(S, D, per, 71, 1.15); h -= h.mean(); lip = tx.s01(D, 0, 1.8); o = D * .10 - .5 * tx.s01(D, 3, 20) * D * .25 + h * lip + np.clip(h, -.5, 1.2) * (1 - lip) * .8 * (D > .1) + .15; o[:, 0] = -1.6; top = heightAt(ex, ez)[:, None] - .35
P = np.dstack([ex[:, None] + nx[:, None] * o, top - D, ez[:, None] + nz[:, None] * o]); rockmesh(P, h, cr, cc, D, S, 3, True, 8, 'outer')
# ------------------------------------------------------------- Gelaende
K = 640; pe = np.arange(K) / K; ex, ez = edge(pe); an = np.arctan2(ez, ex); t = np.r_[0, .012, .03, np.linspace(.055, .93, 40), .955, .975, .99, 1.0]; ca, sa = np.cos(an), np.sin(an); Re = np.hypot(ex, ez); rr = 44.95 + (Re[:, None] - 44.95) * t[None]
X, Z = rr * ca[:, None], rr * sa[:, None]
def edgein(x, z, tree=cKDTree(np.c_[edge(np.linspace(0, 1, 6000))])): return tree.query(np.c_[np.ravel(x), np.ravel(z)], workers=4)[0].reshape(np.shape(x))
def ground(x, z):
    y = heightAt(x, z); R = np.hypot(x, z); y = y - .13 * (1 - tx.s01(R, 45.9, 46.7)) - .05 * (1 - tx.s01(R, 44.9, 45.4)); d = edgein(x, z); m = np.maximum(np.abs(x), np.abs(z)); bump = (np.sin(x * .71 + z * .33) + np.sin(z * .93 - x * .41) + np.sin((x + z) * 1.7)) * .09 + .10
    return y + tx.s01(m, 78.2, 80) * np.maximum(bump, -.05) - .35 * (1 - tx.s01(d, 0, 1.6))
Yt = ground(X, Z); Yt[:, -1] -= .12; P = np.dstack([X, Yt, Z]); P = wrapcat(P); N = smoothn(P, K + 1, len(t), True, False); f = grid_faces(K + 1, len(t))
if fnormals(P.reshape(-1, 3), f)[:, 1].mean() < 0: f = f[:, ::-1]; N = -N
TER = mesh(P.reshape(-1, 3), N.reshape(-1, 3), np.zeros((P.size // 3, 2)), (1, 1, 1), f)
q = np.linspace(0, K, 5).astype(int); nv = len(t)
for a in range(4):
    b = f[(f.min(1) >= q[a] * nv) & (f.max(1) < (q[a + 1] + 1) * nv)] - q[a] * nv; s = slice(q[a] * nv, (q[a + 1] + 1) * nv); MESH[f'terrain_{a}'] = {k: (b if k == 'idx' else v[s]) for k, v in TER.items()}
# ------------------------------------------------------------- Bruecke
def place(m, x, y, z, ry=0, **k): return xf(m, (x, y, z), ry, **k)
def post(h=1.15, w=.95, cap=True, col=STONE, lantern=False, jew=False):
    ms = [block(w * 1.22, .24, w * 1.22, .05, .008, col * .92), place(block(w, h - .24, w, .05, .010, col), 0, .24, 0), place(block(w * 1.25, .17, w * 1.25, .05, .008, STONE_L if col is STONE else col * 1.15), 0, h, 0)]
    if cap: ms.append(place(block(w * 1.02, .20, w * 1.02, .05, .006, col * 1.05, taper=.38), 0, h + .17, 0))
    if lantern:
        y = h + .37; ms += [place(block(.46, .07, .46, .02, 0, IRON, METAL, metal=200), 0, y, 0), place(block(.28, .34, .28, .02, 0, (3.2, 1.5, .45), CLOTH, glow=235), 0, y + .07, 0), place(block(.56, .22, .56, .03, 0, IRON, METAL, taper=.7, metal=200), 0, y + .40, 0)] + [place(block(.05, .36, .05, .01, 0, IRON, METAL, metal=200), a * .18, y + .06, b * .18) for a in (-1, 1) for b in (-1, 1)]
    if jew: ms.append(place(lathe([(.16, 0), (.12, .08), (.22, .16), (.38, .30), (.40, .36), (.33, .34), (.02, .24)], 12, BRASS * .9, METAL, metal=220), 0, h + .30, 0))
    return join(ms)
def wallrun(x0, x1, z, h=.62, side=1, col=STONE, th=.46, gaps=()):
    """Bruestung entlang x: Sockelsteine + Decksteine"""
    ms = []; x = x0
    while x < x1 - .05:
        L = min(r.uniform(.95, 1.5), x1 - x); L = x1 - x if x1 - x - L < .5 else L; c = col * r.uniform(.86, 1.12) * (1 + r.normal(size=3) * .025); ms.append(place(block(L - .02, h, th, .035, .012, c), x + L / 2, 0, z)); x += L
    x = x0 - .0
    while x < x1 - .05:
        L = min(r.uniform(1.1, 1.8), x1 - x); L = x1 - x if x1 - x - L < .6 else L; c = STONE_L * r.uniform(.88, 1.12); ms.append(place(block(L - .025, .19, th + .2, .05, .014, c), x + L / 2, h + r.uniform(0, .012), z, r.normal() * .008)); x += L
    return ms
def under(x):   # Unterkante des Kragbogens
    t = np.clip((x - 16.4) / 26, 0, 1); return -5.6 + 4.75 * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
def arm():
    ms = []; n = 25; z = np.linspace(-6.12, 6.12, n); xs = np.linspace(0, 1, 13); x0 = np.sqrt(16.25 ** 2 - z ** 2); P = np.stack([x0[:, None] * (1 - xs) + 46 * xs, np.full((n, 13), .015), np.repeat(z[:, None], 13, 1)], -1); uv = np.stack([(P[..., 2] + 6.12) / 12.24, P[..., 0] / 15], -1).reshape(-1, 2)
    f = grid_faces(n, 13); m = mesh(P.reshape(-1, 3), np.tile([0, 1, 0.], (n * 13, 1)), uv, (1, 1, 1), f, ARM); a, b, c = P.reshape(-1, 3)[f[0]]; m['idx'] = f if np.cross(b - a, c - a)[1] > 0 else f[:, ::-1]; ms.append(m)
    for s in (-1, 1):
        px = [17.6, 24.6, 31.6, 38.6, 45.35]
        for k, x in enumerate(px): ms.append(place(post(1.05 if k not in (0, 4) else 1.3, .92 if k not in (0, 4) else 1.12, True, STONE, k in (1, 3), k in (0, 4)), x, 0, s * 6.62, r.normal() * .02))
        for a, b in zip(px[:-1], px[1:]): ms += wallrun(a + .5, b - .5, s * 6.6)
        x = 16.6                                              # Gesims und Konsolen
        while x < 45.9:
            L = min(r.uniform(1.2, 2.0), 46 - x); ms.append(place(block(L - .02, .42, 1.15, .06, .012, STONE_D * r.uniform(.95, 1.25), base=True), x + L / 2, -.44, s * 6.55)); x += L
        for x in np.arange(18.4, 41, 1.75): ml.CHEAP = True; ms.append(place(block(.42, .55, .62, .06, .01, STONE * .9, base=True), x, -.98, s * 6.62)); ml.CHEAP = False
        xx = np.linspace(16.4, 45.6, 40); yb = under(xx); W = np.stack([np.stack([xx, np.full(40, -.4), np.full(40, s * 6.35)], -1), np.stack([xx, (yb - .4) / 2, np.full(40, s * 6.35)], -1), np.stack([xx, yb, np.full(40, s * 6.35)], -1)], 1); f = grid_faces(40, 3, flip=s > 0); ms.append(mesh(W.reshape(-1, 3), np.tile([0, 0, s], (120, 1)), W.reshape(-1, 3)[:, :2] * [1, -1] / 4, (.95, .93, .9), f, MASONRY)); a, b, c = W.reshape(-1, 3)[f[0]]; assert np.cross(b - a, c - a)[2] * s > 0
        sl = np.r_[0, np.cumsum(np.hypot(np.diff(xx), np.diff(yb)))]; u = 0                      # Bogensteine
        while u < sl[-1] - .3:
            v = u + .72; xa, xb = np.interp([u, v], sl, xx); ya, yb_ = np.interp([u, v], sl, yb); g = np.arctan2(yb_ - ya, xb - xa); ms.append(place(block(.70, .62, .5, .05, .01, STONE_L * r.uniform(.8, 1.05), base=True), (xa + xb) / 2 + .1 * np.sin(g), (ya + yb_) / 2 - .1, s * 6.42, rz=g)); u = v
    xx = np.linspace(16.4, 46, 40); B = np.stack([np.stack([xx, np.where(xx > 45, -.45, under(xx)), np.full(40, zz)], -1) for zz in (-6.4, 6.4)], 0); f = grid_faces(2, 40); f = f if True else f; a, b, c = B.reshape(-1, 3)[f[0]]; f = f if np.cross(b - a, c - a)[1] < 0 else f[:, ::-1]; ms.append(mesh(B.reshape(-1, 3), fnormals(B.reshape(-1, 3), f), B.reshape(-1, 3)[:, [0, 2]] / 4, (.6, .6, .6), f, MASONRY))
    for k in range(8): ms.append(place(block(.62, .5, 1.5, .05, .008, STONE_L * r.uniform(.85, 1.05), base=True), 45.95, -.485, -5.3 + k * 1.515))           # Stirn
    ms.append(place(block(.16, .10, 12.2, .02, 0, BRASS, METAL, metal=230), 45.75, -.06, 0))
    return ms
def cheap(f):
    def w(*a, **k):
        ml.CHEAP = True; o = f(*a, **k); ml.CHEAP = False; return o
    return w
@cheap
def gear(R0=2.6, nt=20, th=.42, col=BRASS):
    ms = []; prof = [(R0 * .80, -th / 2), (R0, -th / 2), (R0, th / 2), (R0 * .80, th / 2), (R0 * .80, -th / 2)]; ms.append(lathe(prof, 40, IRON * 1.25, METAL, metal=190)); prof = [(R0 * .69, -th * .4), (R0 * .81, -th * .4), (R0 * .81, th * .62), (R0 * .69, th * .62), (R0 * .69, -th * .4)]; ms.append(lathe(prof, 40, col, METAL, metal=230))
    for k in range(nt): a = k / nt * 2 * pi; ms.append(xf(block(.36, th * .92, R0 * .19, .04, 0, IRON * 1.35, METAL, metal=190, taper=0, base=True), (np.sin(a) * R0 * 1.07, -th * .46, np.cos(a) * R0 * 1.07), a))
    for k in range(6): a = k / 6 * 2 * pi; ms.append(xf(block(.30, th * .8, R0 * .60, .05, 0, col * .9, METAL, metal=230, base=True), (np.sin(a) * R0 * .44, -th * .4, np.cos(a) * R0 * .44), a))
    ms.append(lathe([(R0 * .26, -th * .6), (R0 * .26, th * .7), (R0 * .2, th * .85), (R0 * .10, th * .85), (R0 * .10, th * 1.2), (0.02, th * 1.3)], 20, col * 1.1, METAL, metal=230)); ms.append(lathe([(R0 * .60, 0.0), (R0 * .68, 0.0)], 40, (.10, .8, 1.6), CLOTH, glow=140))
    return join(ms)
def awning(c1, c2, w=3.6, d=2.5):
    n = 9; ms = []
    for k in range(n):
        a = -w / 2 + k * w / n; b = a + w / n; m = 7; t = np.linspace(0, 1, m); prof = np.stack([-d / 2 + d * t, 2.45 - .75 * t - .22 * np.sin(t * pi)], -1); prof = np.vstack([prof, [d / 2 + .03, 1.42]]); P = []
        for z, sag in ((a, 0), ((a + b) / 2, -.03), (b, 0)): P.append(np.c_[prof[:, 0], prof[:, 1] + sag, np.full(m + 1, z)])
        P[1][-1, 1] -= .13; c = c1 if k % 2 == 0 else c2; q = sheet(np.array(P), 3, m + 1, np.asarray(c) * r.uniform(.92, 1.06), CLOTH, wind=60); f = q['idx']
        if q['nor'][:, 1].mean() < 0: q['nor'] = -q['nor']; q['idx'] = f[:, ::-1]
        ms.append(q); lo = {**q, 'pos': q['pos'] - q['nor'] * .03, 'nor': -q['nor'], 'idx': q['idx'][:, ::-1], 'col': q['col'] * [.55, .55, .55, 1]}; ms.append(lo)
    return ms
def pot(s, c): return xf(lathe([(.10, 0), (.2, .08), (.27, .24), (.24, .4), (.12, .5), (.11, .56), (.17, .6), (.13, .61), (.09, .5)], 12, c, DRESSED, hard=70), s=s)
def cheap(f):
    def w(*a, **k):
        ml.CHEAP = True; o = f(*a, **k); ml.CHEAP = False; return o
    return w
@cheap
def crate(s=.7):
    ms = [xf(block(s * .94, s * .94, s * .94, .02, .0, WOODC * r.uniform(.9, 1.15), WOOD), (0, .02, 0))]
    for a in (-1, 1):
        for b in (-1, 1): ms += [place(block(.1, s, .1, .015, .003, WOODD * 1.3, WOOD, grain='v'), a * s * .47, 0, b * s * .47)]
        ms += [place(block(s, .10, .09, .015, .003, WOODD * 1.35, WOOD), 0, s * .92, a * s * .47), place(block(.09, .10, s, .015, .003, WOODD * 1.35, WOOD), a * s * .47, s * .92, 0), place(block(s, .10, .07, .015, .003, WOODD * 1.3, WOOD), 0, .02, a * s * .48), place(block(.07, .10, s, .015, .003, WOODD * 1.3, WOOD), a * s * .48, .02, 0)]
    return join(ms)
def barrel(s=1): return xf(join([lathe([(.30, 0), (.36, .2), (.39, .45), (.36, .7), (.30, .9), (.27, .9), (.26, .84), (.02, .84)], 14, WOODC, WOOD), *[lathe([(q - .005, y), (q + .015, y + .01), (q + .015, y + .07), (q - .005, y + .08)], 14, IRON, METAL, metal=200) for q, y in ((.355, .15), (.355, .66))]]), s=s)
def sack(s=1): return xf(lathe([(.02, 0), (.3, .02), (.36, .18), (.3, .38), (.14, .5), (.08, .56), (.15, .64), (.06, .63)], 11, ty('#8d7a5b', CLOTH), CLOTH, hard=80, wob=.05), s=s)
def stall(c1, c2):
    ms = awning(c1, c2)
    for a in (-1, 1):
        for x, h in ((-1.15, 2.42), (1.15, 1.72)): ms.append(place(block(.12, h, .12, .02, .006, WOODD * 1.2, WOOD, grain='v'), x, 0, a * 1.7))
    ms += [place(block(.10, .10, 3.5, .02, 0, WOODD * 1.2, WOOD), -1.15, 2.33, 0), place(block(.10, .10, 3.5, .02, 0, WOODD * 1.2, WOOD), 1.15, 1.62, 0), place(block(.75, .10, 3.1, .02, .006, WOODC * 1.15, WOOD), -.55, .82, 0), place(block(.62, .8, 2.95, .03, .006, WOODC * .8, WOOD), -.55, 0, 0)]
    cols = ['#5f6f78', '#7e5a3c', '#6d7350', '#8a6a4a', '#565a6e', '#74493a']
    for k in range(9): ms.append(place(pot(r.uniform(.55, .95), ty(cols[r.integers(6)], DRESSED)), -.55 + r.uniform(-.2, .2), .92, -1.3 + k * .325))
    ms += [place(crate(.62), .55, 0, -1.2, .2), place(crate(.5), .6, .64, -1.15, .6), place(barrel(.85), .5, 0, 1.2), place(sack(1.1), .55, 0, .35, 1), place(pot(1.3, ty('#5f6f78', DRESSED)), -1.45, 0, 1.75), place(pot(1.0, ty('#7e5a3c', DRESSED)), -1.5, 0, -1.85), place(sack(.9), -1.35, 0, -2.0)]
    return ms
def disc():
    ms = []; n = 192; R = np.array([3.2, 4.1, 5.7, 7.4, 9.2, 11.05, 12.85, 13.95, 15.1, 16.4]); a = np.linspace(0, 2 * pi, n + 1); P = np.stack([np.outer(np.cos(a), R), np.full((n + 1, 10), .02), np.outer(np.sin(a), R)], -1); uv = np.stack([np.repeat((a / (pi / 4) + .5)[:, None], 10, 1), np.repeat(((R - 3.2) / 13.2)[None] * .998 + .001, n + 1, 0)], -1)
    f = grid_faces(n + 1, 10); b = P.reshape(-1, 3)[f[0]]; f = f if np.cross(b[1] - b[0], b[2] - b[0])[1] > 0 else f[:, ::-1]; ms.append(mesh(P.reshape(-1, 3), np.tile([0, 1, 0.], (P.size // 3, 1)), uv.reshape(-1, 2), (1, 1, 1), f, DISC))
    for q in range(4):                                       # Bruestung zwischen den Armen, Luecke am Stand
        for a0, a1 in ((24.6, 35.6), (54.4, 65.4)):
            k = 3; da = (a1 - a0) / k
            for j in range(k):
                g = np.radians(q * 90 + a0 + (j + .5) * da); L = 16.72 * np.radians(da); ms.append(xf(block(L, .60, .46, .035, .012, STONE * r.uniform(.86, 1.12)), (np.cos(g) * 16.72, 0, np.sin(g) * 16.72), pi / 2 - g)); ms.append(xf(block(L + .02, .19, .68, .05, .012, STONE_L * r.uniform(.88, 1.1)), (np.cos(g) * 16.72, .6, np.sin(g) * 16.72), pi / 2 - g))
            g = np.radians(q * 90 + (a1 if a0 < 45 else a0) + (.6 if a0 < 45 else -.6)); ms.append(xf(post(1.0, .8, True, STONE, False), (np.cos(g) * 16.75, 0, np.sin(g) * 16.75), pi / 2 - g))
    k = 60; ml.CHEAP = True
    for j in range(k): g = j / k * 2 * pi; ms.append(xf(block(17.1 * 2 * pi / k - .02, .44, .9, .06, .012, STONE_D * r.uniform(1, 1.3), base=True), (np.cos(g) * 16.8, -.45, np.sin(g) * 16.8), pi / 2 - g)); g += pi / k; ms.append(xf(block(.5, .6, .5, .06, .01, STONE * .85, base=True), (np.cos(g) * 16.85, -1.0, np.sin(g) * 16.85), pi / 2 - g))
    ms.append(lathe([(15.4, -3.3), (16.7, -3.1), (16.7, -.4)], 96, (.85, .84, .82), MASONRY)); ms.append(lathe([(15.0, -4.0), (16.3, -4.0), (16.3, -3.3), (15.0, -3.3)], 96, BRASS * .8, METAL, metal=220))
    for j in range(96): g = j / 96 * 2 * pi; ms.append(xf(block(.5, .6, .5, .05, 0, BRASS, METAL, metal=230, base=True), (np.cos(g) * 16.5, -3.95, np.sin(g) * 16.5), pi / 2 - g))
    ms.append(lathe([(13.9, -5.4), (15.1, -5.0), (15.1, -4.0)], 64, (.6, .6, .58), MASONRY))
    ml.CHEAP = False
    pal = [('#74382f', '#968a72'), ('#394d68', '#968a72'), ('#8a6430', '#968a72'), ('#4d5d40', '#968a72')]
    for q in range(4):                                       # Balkon + Stand
        G = np.radians(45 + 90 * q); loc = []; 
        for i in range(3):
            for j in range(4): loc.append(place(block(1.32, .26, 1.33, .04, .010, STONE * r.uniform(.8, 1.05), base=True), 17.0 + i * 1.34, -.245, -2.02 + j * 1.35))
        for zz in (-2.55, 2.55): loc += wallrun(17.2, 20.4, zz, .42)
        loc += [place(place(join(wallrun(-2.8, 2.8, 0, .42)), 0, 0, 0, pi / 2), 20.55, 0, 0)]
        for zz in (-1.9, 0, 1.9): loc += [xf(block(3.9, .34, .34, .04, .008, WOODD * 1.1, WOOD, base=True), (18.6, -2.0, zz), rz=.42), place(block(3.8, .3, .36, .04, .008, WOODD * 1.2, WOOD, base=True), 18.6, -.55, zz)]
        loc.append(place(join(stall(ty(pal[q][0], CLOTH), ty(pal[q][1], CLOTH))), 18.6, .02, 0, 0)); loc.append(place(post(1.0, .62, True, STONE, True), 20.4, 0, -2.6)); loc.append(place(post(1.0, .62, True, STONE, True), 20.4, 0, 2.6))
        ms.append(xf(join(loc), ry=-G))
    # Brunnen
    n = 18
    for j in range(n):
        g = j / n * 2 * pi; ms.append(xf(block(3.12 * 2 * pi / n - .015, .52, .56, .04, .012, STONE * r.uniform(.85, 1.1)), (np.cos(g) * 3.0, 0, np.sin(g) * 3.0), pi / 2 - g)); g += pi / n; ms.append(xf(block(3.2 * 2 * pi / n - .02, .18, .78, .05, .010, STONE_L * r.uniform(.9, 1.12)), (np.cos(g) * 3.02, .52, np.sin(g) * 3.02), pi / 2 - g))
    ms.append(lathe([(3.5, 0), (3.5, .10), (3.42, .16), (3.1, .16)], 64, STONE_D * 1.2, DRESSED)); ms.append(lathe([(0.1, .12), (2.74, .12), (2.78, .6)], 48, (.25, .5, .6), DRESSED))
    for j in range(6): g = j / 6 * 2 * pi + .2; ms.append(xf(block(.62, 1.15, .42, .10, .05, STONE_D * r.uniform(1, 1.3), taper=.55), (np.cos(g) * .78, .15, np.sin(g) * .78), pi / 2 - g, rx=.42))
    for j in range(5): g = j / 5 * 2 * pi; ms.append(xf(block(.95, .5, .9, .10, .05, STONE_D * r.uniform(.9, 1.2), taper=.3), (np.cos(g) * .8, .1, np.sin(g) * .8), g))
    return ms
A = join(arm()); BR = disc() + [xf(A, ry=-k * pi / 2) for k in range(4)]; bv = bvh(BR); print('Bruecke gebaut', flush=True)
MESH['disc'] = with_ao(join(BR[:-4]), bv); MESH['arm'] = with_ao(A, bv); MESH['gear'] = gear(); MESH['gear'] = with_ao(MESH['gear'], bvh([MESH['gear']]), .8)
def crystal():
    ms = []; g = np.random.default_rng(4)
    def cr(h, w, t, ry, tilt):
        n = 6; a = np.arange(n + 1) / n * 2 * pi; rad = w * (1 + g.normal(size=n) * .10); rad = np.r_[rad, rad[0]]; P = []; I = []
        rings = [(.55, 0), (1.0, .42), (.92, .62), (0.02, 1.0)]
        for k in range(3):
            for j in range(n):
                q = [np.array([np.cos(a[jj]) * rad[jj] * rings[kk][0], rings[kk][1] * h, np.sin(a[jj]) * rad[jj] * rings[kk][0]]) for jj, kk in ((j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1))]; o = len(P); P += q; I += [[o, o + 2, o + 1], [o, o + 3, o + 2]]
        P = np.array(P); return xf(mesh(P, fnormals(P, np.array(I)), P[:, :2], (1, 1, 1), I), t, ry, rx=tilt)
    ms.append(cr(3.3, .66, (0, .30, 0), .3, 0))
    for k in range(6): a = k / 6 * 2 * pi + .4; ms.append(cr(g.uniform(1.2, 2.0), g.uniform(.26, .38), (np.sin(a) * .5, .35, np.cos(a) * .5), a, g.uniform(.35, .62)))
    return join(ms)
MESH['crystal'] = crystal()
# ------------------------------------------------------------- feste Bauten: Docks, Wege, Hoefe
ST = []
def G(x, z): return float(ground(np.array([x]), np.array([z]))[0])
def dock(k):
    ms = []; A = k * pi / 4
    for i in range(2):
        for j in range(8): ms.append(place(block(1.45, .3, 1.68, .04, .004, STONE * r.uniform(.72, .98)), 47.15 + i * 1.47, -.262, -5.95 + j * 1.70))
    for j in range(9): ms.append(place(block(.62, .4, 1.62, .06, .02, STONE_L * r.uniform(.72, .95)), 46.1 - .02, -.55, -6.6 + j * 1.65))
    for s in (-1, 1):
        ms.append(place(post(1.55, 1.25, True, STONE, False, True), 47.6, -.05, s * 7.45)); ms += [place(m, 0, -.03, 0) for m in wallrun(48.3, 52.2, s * 7.35, .6)]; ms.append(place(post(1.0, .85, True, STONE, True), 52.6, 0, s * 7.35))
    ml.CHEAP = True
    for j in range(5):                                         # Widerlager in der Wand
        y = -1.1 - j * .82; w = 15.2 - j * .15; z = -w / 2
        while z < w / 2 - .1: L = min(r.uniform(1.2, 2.0), w / 2 - z); ms.append(place(block(1.5, .80, L - .02, .06, .02, STONE_D * r.uniform(.8, 1.25), base=True), 44.65 - .06 * j, y, z + L / 2)); z += L
    ml.CHEAP = False; W = []
    for s in (-1, 1): W.append(xf(mesh(np.array([[44, -.8, 0], [47, -.8, 0], [47, -5, 0], [44, -5, 0]]) + [0, 0, s * 7.55], np.tile([0, 0, s], (4, 1)), [[0, 0], [.7, 0], [.7, 1], [0, 1]], (.8, .8, .8), [[0, 1, 2], [0, 2, 3]] if s < 0 else [[0, 2, 1], [0, 3, 2]], MASONRY)))
    return xf(join(ms + W), ry=-A)
DOCKS = [dock(k) for k in range(8)]
def cheap(f):
    def w(*a, **k):
        ml.CHEAP = True; o = f(*a, **k); ml.CHEAP = False; return o
    return w
@cheap
def kerb(x0, z0, x1, z1, skip=.10, col=STONE):
    L = np.hypot(x1 - x0, z1 - z0); n = int(L / 1.12); a = np.arctan2(-(z1 - z0), x1 - x0); ms = []
    for k in range(n):
        if r.random() < skip: continue
        t = (k + .5) / n; x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t; east = tx.s01(np.array(x), -4, 14); ms.append(xf(block(1.06 * r.uniform(.86, 1), .30, .34, .05, .018, lerp3(col * .82, STONE_R * .8, float(east)) * r.uniform(.8, 1.1)), (x, G(x, z) - .17 + r.normal() * .02, z), a + r.normal() * .05, rz=r.normal() * .025))
    return ms
def lerp3(a, b, t): return a * (1 - t) + b * t
for s in (-1, 1):
    for o in (-5.25, 5.25):
        for a, b in ((-41, -7), (7, 41)): ST += kerb(a, s * 72 + o * .985, b, s * 72 + o * .985); ST += kerb(s * 72 + o * .985, a, s * 72 + o * .985, b)
        for q in range(4): c, d = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; e = 7.3 * s; ST += kerb(c * 53.4 - d * e, d * 53.4 + c * e, c * 66.2 - d * e, d * 66.2 + c * e, .12) if o > 0 else []
# Hofmauer je Ecke: folgt der Inselkante
def wall_corner(sx, sz):
    ms = []; pp = np.linspace(0, 1, 9000); x, z = edge(pp); k = (np.sign(x) == sx) & (np.sign(z) == sz); x, z = x[k], z[k]; o = np.argsort(np.unwrap(np.arctan2(z * sz, x * sx))); x, z = x[o], z[o]; d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; tx_, tz_ = np.gradient(x), np.gradient(z); l = np.hypot(tx_, tz_); nx_, nz_ = tz_ / l, -tx_ / l; sg = np.sign(nx_ * x + nz_ * z); nx_, nz_ = nx_ * sg, nz_ * sg; from scipy.ndimage import gaussian_filter1d as g1; nx_, nz_ = g1(nx_, 25), g1(nz_, 25); x, z = g1(x - nx_ * 1.55, 12), g1(z - nz_ * 1.55, 12)
    a0, a1 = np.interp([0], [0], [0])[0], d[-1]; east = sx > 0; col = STONE_R if east else STONE; u = d[np.argmax(np.minimum(np.abs(x), np.abs(z)) > 41)]; end = d[len(d) - 1 - np.argmax(np.minimum(np.abs(x), np.abs(z))[::-1] > 41)]; mid = (u + end) / 2; first = True
    while u < end:
        L = r.uniform(1.35, 1.9); X0, Z0 = np.interp([u + L / 2] * 2, d, x)[0], np.interp(u + L / 2, d, z); aa = np.interp(u, d, x), np.interp(u, d, z); bb = np.interp(u + L, d, x), np.interp(u + L, d, z); ang = np.arctan2(-(bb[1] - aa[1]), bb[0] - aa[0]); south = sz > 0 and abs(Z0) > abs(X0); fade = min(1, min(u - d[0], end - u) / 9 + .2)
        H = (1.0 if south else 1.5 if sz > 0 else 1.9) * (.55 + .45 * min(1, min(u - mid + (end - mid), end - u) / 6)); y = G(X0, Z0) - .25; c = col * r.uniform(.84, 1.1)
        if abs(u + L / 2 - mid) > 2.6:
            nrow = max(1, int(round(H / .55)))
            ml.CHEAP = True
            for q in range(nrow): ms.append(xf(block(L - .02, H / nrow + .0, 1.0 - .04 * q, .045, .02, c * r.uniform(.88, 1.1)), (X0, y + .25 * 0 + q * H / nrow, Z0), ang))
            ml.CHEAP = False
            if not east: ms.append(xf(block(L * .56, .42, .9, .05, .012, STONE_L * r.uniform(.9, 1.1)), (X0, y + H, Z0), ang))
            else:
                for q in range(2):
                    w = u + L * (q + .5) / 2; X1, Z1 = np.interp(w, d, x), np.interp(w, d, z); hh = r.uniform(.9, 1.5) * (.8 if south else 1.25); out = np.array([np.interp(w, d, nx_), np.interp(w, d, nz_)]); pa = np.array([[X1 + out[0] * .3, y + H - .5, Z1 + out[1] * .3], [X1 + out[0] * .45, y + H + hh * .55, Z1 + out[1] * .45], [X1 + out[0] * .62, y + H + hh, Z1 + out[1] * .62]]); ms.append(tube(pa, np.array([.17, .15, .02]) * r.uniform(.8, 1.25), 7, WOODC * r.uniform(.6, .95), WOOD))
        if int(u / 13.0) != int((u + L) / 13.0) and abs(u - mid) > 6:                 # Pfeiler mit Feuerschale
            ms.append(xf(post(H + .5, 1.25, False, col), (X0, y, Z0), ang)); put('brazier', X0, y + H + .67, Z0, 0, .85)
        u += L
    X0, Z0 = np.interp(mid, d, x), np.interp(mid, d, z); y = G(X0, Z0) - .3; H = 2.2 if sz > 0 else 4.6                                                 # Eckbastion
    n = 14; rows = int(H / .62)
    for q in range(rows):
        for j in range(n): g = (j + .5 * (q % 2)) / n * 2 * pi; ms.append(xf(block(2.3 * 2 * pi / n - .02, H / rows, .6, .05, .02, col * r.uniform(.8, 1.12)), (X0 + np.cos(g) * 2.1, y + q * H / rows, Z0 + np.sin(g) * 2.1), pi / 2 - g))
    ms.append(xf(lathe([(2.0, H - .1), (2.75, H + .05), (2.75, H + .35), (0.05, H + .35)], 28, col * .95, DRESSED), (X0, y, Z0)))
    for j in range(9): g = j / 9 * 2 * pi; ms.append(xf(block(.95, .55, .45, .05, .015, (STONE_L if not east else STONE_R * 1.1) * r.uniform(.9, 1.1)), (X0 + np.cos(g) * 2.48, y + H + .35, Z0 + np.sin(g) * 2.48), pi / 2 - g))
    put('brazier', X0, y + H + .35, Z0, 0, 1.5); team = {(-1, -1): 0, (1, -1): 1, (1, 1): 2, (-1, 1): 3}[(sx, sz)]
    for off in ((9, 20, 31) if sz < 0 else (10, 26)):
        for s in (-1, 1): X1, Z1 = np.interp(mid + s * off, d, x), np.interp(mid + s * off, d, z); nn = np.interp(mid + s * off, d, nx_), np.interp(mid + s * off, d, nz_); (sz > 0 and abs(Z1) > abs(X1)) or put('banner', X1 - nn[0] * .8, G(X1, Z1), Z1 - nn[1] * .8, r.normal() * .15, 1.0, (team, 0, 0))
    return ms
for sx in (-1, 1):
    for sz in (-1, 1): ST += wall_corner(sx, sz)
for sx in (-1, 1):                                               # Rundpflaster im Hof
    for sz in (-1, 1):
        n = 96; R = np.array([1.15, 2.2, 3.4, 4.6, 5.5]); a = np.linspace(0, 2 * pi, n + 1); X, Z = 59.5 * sx + np.outer(np.cos(a), R), 59.5 * sz + np.outer(np.sin(a), R); P = np.stack([X, heightAt(X, Z) + .025, Z], -1).reshape(-1, 3); uv = np.stack([np.repeat((a / (pi / 4) + .5)[:, None], 5, 1), np.repeat(((R * 1.0 + .6) / 13.2 * 1.62)[None], n + 1, 0)], -1).reshape(-1, 2); f = grid_faces(n + 1, 5); b = P[f[0]]; f = f if np.cross(b[1] - b[0], b[2] - b[0])[1] > 0 else f[:, ::-1]; ST.append(mesh(P, np.tile([0, 1, 0.], (len(P), 1)), uv, (1.05, 1.05, 1.05), f, DISC))
        y0 = float(heightAt(np.array(59.5 * sx), np.array(59.5 * sz))); ST.append(xf(lathe([(1.2, 0), (1.2, .05), (1.05, .06), (.95, .045), (.02, .045)], 40, STONE_D * 1.2, DRESSED), (59.5 * sx, y0, 59.5 * sz))); ST.append(xf(lathe([(.62, .045), (.62, .07), (.52, .07), (.52, .045)], 32, BRASS * .8, METAL, metal=220), (59.5 * sx, y0, 59.5 * sz)))
        for j in range(30): q = j / 30 * 2 * pi; w = np.array([59.5 * sx + np.cos(q) * 5.68, 59.5 * sz + np.sin(q) * 5.68]); ST.append(xf(block(1.16, .16, .42, .03, .006, STONE_L * r.uniform(.72, .95)), (w[0], float(heightAt(w[0], w[1])) - .115, w[1]), pi / 2 - q))
for s in (-1, 1):                                                # Feuerschalen am Wegkreuz, ausserhalb der Laufflaeche
    for e in (-1, 1): 
        for (x, z) in ((e * 6.4, s * 79.4), (s * 79.4, e * 6.4)): ST.append(place(post(1.15, 1.0, False), x, G(x, z) - .1, z)); put('brazier', x, G(x, z) + 1.2, z, 0, .9)
@cheap
def debris(x, z, east):
    ms = []
    for k in range(r.integers(4, 9)):
        w = r.uniform(.2, .65); a, b = x + r.normal() * .9, z + r.normal() * .9; ms.append(xf(block(w * r.uniform(1, 1.7), w * .7, w, w * .14, w * .06, (STONE_R if east else STONE) * r.uniform(.75, 1.05)), (a, G(a, b) - w * .12, b), r.random() * 6, rx=r.normal() * .25, rz=r.normal() * .25))
    return ms
def camp(x, z, ry, kind):
    if kind == 0: m = [place(crate(.8), 0, 0, 0), place(crate(.65), .85, 0, .15, .4), place(crate(.6), .1, .82, 0, .3), place(barrel(1), -.85, 0, .2), place(sack(1), .5, 0, .9)]
    elif kind == 1: m = [place(barrel(1), 0, 0, 0), place(barrel(1), .8, 0, .1), place(sack(1.1), -.7, 0, .3), place(sack(1), -.4, 0, .85, 2)]
    else: m = [xf(tube([[-1.4, .18, 0], [1.5, .2, .1]], [.19, .16], 8, WOODC * .9, BARK, cap=True)), xf(tube([[-1.3, .17, .4], [1.3, .18, .38]], [.17, .15], 8, WOODC, BARK, cap=True)), xf(tube([[-1.2, .46, .2], [1.35, .45, .22]], [.16, .15], 8, WOODC * .85, BARK, cap=True))]
    return [xf(join(m), (x, G(x, z), z), ry)]
for x, z, k in ((-79.5, -30, 0), (-79.6, 26, 2), (79.4, -27, 1), (79.5, 31, 0), (-29, -79.7, 1), (31, -79.6, 2), (-31, 79.6, 0), (27, 79.5, 2), (-80, -12, 2), (12, -80, 0)): ST += camp(x, z, r.random() * 6, k)
for x, z in ((-79.8, 40), (79.8, 14), (36, -79.8), (-18, -80), (18, 80), (79.9, -14), (-80, 15)): ST += debris(x, z, x > 5)
low = (TER['pos'], TER['idx']); STT = join(ST + DOCKS); bv = bvh([STT, TER]); STT = with_ao(STT, bv); print('Bauten', len(STT['idx']), flush=True)
cen = STT['pos'][STT['idx']].mean(1)                              # in vier Viertel teilen, damit Unsichtbares wegfaellt
for q in range(4):
    k = ((cen[:, 0] > 0) == (q in (1, 2))) & ((cen[:, 2] > 0) == (q in (2, 3))); ix = STT['idx'][k]; us, inv = np.unique(ix, return_inverse=True); MESH[f'build_{q}'] = {kk: (inv.reshape(-1, 3) if kk == 'idx' else v[us]) for kk, v in STT.items()}
def peak(cx, cz, H, W, seed):
    n = 32; a = np.linspace(-1, 1, n); A, B = np.meshgrid(a, a, indexing='ij'); g = np.random.default_rng(seed); c = g.uniform(-.9, .9, (26, 2)); q = np.c_[A.ravel(), B.ravel()]; d, i = cKDTree(c).query(q, k=2); rd = (d[:, 1] - d[:, 0]).reshape(n, n); R = np.hypot(A, B); an = np.arctan2(B, A); rid = 1 - np.abs(np.sin(an * 2.5 + seed + R * 2.2)); h = np.clip(1 - R, 0, 1) ** 1.25 * (.75 + .45 * rid) + .16 * np.clip(rd, 0, .5) * np.clip(1 - R, 0, 1) ** .5 + g.random(26)[i[:, 0]].reshape(n, n) * .06 * (R < .95)
    P = np.stack([cx + A * W, -25 + h * H, cz + B * W], -1).reshape(-1, 3); f = grid_faces(n, n); N = fnormals(P, f)
    if N[:, 1].mean() < 0: f = f[:, ::-1]; N = -N
    k = (h - ndi.gaussian_filter(h, 2)).ravel(); return mesh(P, N, np.zeros((len(P), 2)), np.c_[np.repeat((.9 + np.clip(k * 9, -.4, .6))[:, None], 3, 1), np.clip(1 + k * 8, .4, 1)], f)
MESH['peaks'] = join([peak(*a) for a in ((-46, -124, 27, 27, 1), (-14, -138, 34, 30, 2), (22, -120, 22, 22, 3), (58, -132, 30, 28, 4), (-92, -112, 24, 24, 5), (98, -110, 26, 25, 6), (-122, -60, 24, 25, 7), (126, -48, 26, 26, 8), (-126, 8, 20, 24, 9), (124, 22, 21, 24, 10))])
# ------------------------------------------------------------- Einzelteile
def brazier():
    ms = [lathe([(.16, 0), (.12, .12), (.09, .3), (.30, .42), (.52, .62), (.58, .78), (.62, .80), (.60, .85), (.50, .80), (.3, .66), (.02, .62)], 14, IRON * 1.1, METAL, metal=190)]
    for j in range(5): g = j / 5 * 2 * pi; ms.append(xf(block(.07, .28, .12, .02, 0, IRON, METAL, taper=.6, metal=190), (np.cos(g) * .57, .74, np.sin(g) * .57), pi / 2 - g, rx=.25))
    for j in range(7): g = j * 2.4; q = .09 * np.sqrt(j) * 1.5; ms.append(xf(block(.24, .16, .2, .04, .02, (2.6, .7, .18), DRESSED, glow=120), (np.cos(g) * q, .66, np.sin(g) * q), g, rx=.3))
    return join(ms)
MESH['brazier'] = brazier(); MESH['brazier'] = with_ao(MESH['brazier'], bvh([MESH['brazier']]), .5)
def banner():
    H = 3.7; ms = [tube([[0, 0, 0], [0, H, 0]], [.075, .055], 8, WOODD * 1.2, WOOD), xf(lathe([(.02, .0), (.10, .04), (.05, .12), (.10, .18), (.015, .5)], 8, BRASS, METAL, metal=220), (0, H, 0)), xf(tube([[-.72, 0, 0], [.72, 0, 0]], [.045, .045], 7, WOODD * 1.2, WOOD), (0, H - .25, .1)), place(block(.5, .28, .5, .06, .02, STONE_D * 1.1), 0, 0, 0)]
    return join(ms)
MESH['bannerpole'] = banner()
nu, nv = 9, 13; a, b = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = np.stack([(a - .5) * 1.25 * (1 - .06 * b), 3.45 - b * 2.35, .14 + np.sin(a * 9) * .035 * (.3 + b) + .06 * b], -1); m = sheet(P, nu, nv, (1, 1, 1), wind=0, uv=np.stack([a, b], -1).reshape(-1, 2)); m['mat'][:, 3] = (b ** 1.3 * 255).ravel(); MESH['bannercloth'] = m
if m['nor'][:, 2].mean() < 0: m['nor'] = -m['nor']; m['idx'] = m['idx'][:, ::-1]
def wreck(k):
    if k == 0: return join([xf(lathe([(.02, .10), (.20, .09), (.44, .03), (.47, .0)], 18, WOODC * .8, WOOD, hard=60), (0, .03, 0), rx=.10), xf(lathe([(.45, .02), (.49, .035), (.49, -.01)], 18, IRON * 1.4, METAL, metal=200), (0, .03, 0), rx=.10), xf(lathe([(.13, .09), (.10, .15), (.01, .18)], 10, IRON * 1.7, METAL, metal=220), (0, .03, 0), rx=.10)])
    if k == 1: return join([tube([[-.9, .04, 0], [.75, .06, .05]], [.03, .028], 6, WOODC, WOOD), xf(block(.30, .02, .11, .008, 0, IRON * 2, METAL, metal=230, taper=0), (.92, .06, .055), .05), tube([[-.5, .05, .5], [.2, .05, -.35]], [.028, .03], 6, WOODC * .8, WOOD)])
    return join([xf(lathe([(.02, 0), (.15, .03), (.17, .13), (.13, .23), (.02, .27)], 9, ty('#a39a84', DRESSED), DRESSED, hard=80), (0, -.02, 0)), xf(block(.13, .10, .12, .03, .01, ty('#978d77', DRESSED)), (0, -.01, .15)), *[tube([[a, .03, b], [a + .35, .05, b + .12], [a + .5, .02, b + .3]], [.028, .02, .012], 5, ty('#a39a84', DRESSED), DRESSED) for a, b in ((-.6, .2), (-.5, .35), (.2, -.4))]])
for k in range(3): MESH[f'wreck_{k}'] = wreck(k)
# Felsen: verschnittene Ebenen + Facetten
def boulder(seed, sq=(1, 1, 1), planes=22, sub=4):
    import bpy, bmesh
    g = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co[:] for v in bm.verts]); I = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    n = g.normal(size=(planes, 3)); n[:, 1] = np.abs(n[:, 1]) * .8 - .1; n /= np.linalg.norm(n, axis=1, keepdims=True); hh = g.uniform(.62, 1.0, planes); q = V @ n.T; rad = np.where(q > .05, hh / np.maximum(q, .05), 9); s = np.sort(rad, 1); R0 = np.minimum(s[:, 0], 1.05); sm = -np.log(np.exp(-rad * 26).sum(1)) / 26; R0 = np.minimum(R0 * .85 + sm * .15, 1.05)
    c = g.normal(size=(90, 3)); c /= np.linalg.norm(c, axis=1, keepdims=True); d, i = cKDTree(c).query(V, k=2); t = g.normal(size=(90, 3)) * .07; dd = (t[i[:, 0]] * (V - c[i[:, 0]])).sum(1) + g.random(90)[i[:, 0]] * .05 - np.clip(1 - (d[:, 1] - d[:, 0]) / .07, 0, 1) * .025
    R1 = R0 + dd; nb = [[] for _ in V]
    for f in I:
        for a in range(3): nb[f[a]].append(f[(a + 1) % 3])
    cur = R1 - np.array([R1[k].mean() for k in nb]); cur2 = R1 - np.array([np.mean([R1[nb[j]].mean() for j in k]) for k in nb]); P = V * R1[:, None] * np.array(sq); P[:, 1] = np.maximum(P[:, 1], -.35); lum = .92 + np.clip(cur * 16, -.4, .6) + np.clip(cur2 * 5, -.3, .35) + (g.random(90)[i[:, 0]] - .5) * .16; ao = .42 + .58 * tx.s01(P[:, 1], -.25, .45); ao *= np.clip(1 + np.clip(cur2 * 9, -.5, 0), .4, 1)
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); ar = np.linalg.norm(fn, axis=1, keepdims=True); un = fn / np.maximum(ar, 1e-12); at = [[] for _ in P]
    for k, f in enumerate(I):
        for v in f: at[v].append(k)
    cn = np.zeros((len(I), 3, 3))
    for k, f in enumerate(I):
        for a, v in enumerate(f): j = np.array(at[v]); w = j[un[j] @ un[k] > np.cos(np.radians(27))]; q = fn[w].sum(0); cn[k, a] = q / (np.linalg.norm(q) + 1e-12)
    cp, cc = P[I].reshape(-1, 3), np.c_[np.repeat(lum[:, None], 3, 1), ao][I].reshape(-1, 4); cn = cn.reshape(-1, 3); _, fi, iv = np.unique(np.round(np.c_[cp * 1000, cn * 20]).astype(int), axis=0, return_index=True, return_inverse=True)
    return mesh(cp[fi], cn[fi], np.zeros((len(fi), 2)), cc[fi], iv.reshape(-1, 3))
MESH['rock_0'] = boulder(1, (1.05, .95, .9)); MESH['rock_1'] = boulder(2, (.85, 1.25, .8)); MESH['rock_2'] = boulder(6, (1.25, .7, 1.0)); 
for k, a in enumerate(((21, (1.05, .95, .9)), (22, (.85, 1.2, .8)), (26, (1.25, .75, 1.0)))): MESH[f'stone_{k}'] = boulder(*a, 18, 3)
MESH['pebble_0'] = boulder(9, (1, .7, .85), 14, 2); MESH['pebble_1'] = boulder(12, (.9, .8, 1.1), 12, 2)
# Baeume
def card(c, n, up, w, h, uv, nr, ao, wind, bend=0):
    n = n / np.linalg.norm(n); u = np.cross(up, n); u /= np.linalg.norm(u) + 1e-9; v = np.cross(n, u); P, U = [], []; k = 3 if bend else 2
    for j in range(k): t = j / (k - 1); P += [c - u * w / 2 + v * h * t - n * bend * t * t * h, c + u * w / 2 + v * h * t - n * bend * t * t * h]; U += [(uv[0], uv[3] + (uv[1] - uv[3]) * t), (uv[2], uv[3] + (uv[1] - uv[3]) * t)]
    I = [[a + 2 * j for a in t] for j in range(k - 1) for t in ([0, 1, 3], [0, 3, 2])]; P = np.array(P); m = mesh(P, np.array([nr(p) for p in P]), U, (1, 1, 1), I); m['col'][:, 3] = [ao(p) for p in P]; m['mat'][:, 3] = [wind(p) for p in P]; return m
UV = {'laub': (.004, .004, .496, .496), 'fir': (.504, .004, .996, .496), 'bush': (.004, .504, .496, .996), 'tuft': (.504, .504, .996, .994)}
def leaftree(seed, H=4.6, spread=1.55, blobs=11, cards=27, sz=.80):
    g = np.random.default_rng(seed); tr = []; path = np.array([[0, -.2, 0], [.05, .5, .03], [g.normal() * .15, H * .28, g.normal() * .15], [g.normal() * .25, H * .55, g.normal() * .25]]); tr.append(tube(path, [.30, .20, .165, .09], 8, ty('#5f5344', BARK)))
    for k in range(5): a = k / 5 * 2 * pi + g.random(); tr.append(tube([[np.cos(a) * .5, -.12, np.sin(a) * .5], [np.cos(a) * .2, .12, np.sin(a) * .2], [0, .6, 0]], [.05, .11, .12], 5, ty('#5f5344', BARK)))
    B = [np.array([0, H * .80, 0, 1.05])]
    for k in range(blobs - 1): a = k / (blobs - 1) * 2 * pi * 1.62 + g.random() * .5; y = H * (.44 + .30 * ((k * .37) % 1)); q = spread * g.uniform(.6, 1.05) * (1.1 - .35 * (y / H - .44) / .3); B.append(np.array([np.cos(a) * q, y, np.sin(a) * q, g.uniform(.72, 1.0)]))
    lv = []; C0 = np.array([0, H * .58, 0])
    for b in B:
        c, R = b[:3], b[3]; tr.append(tube([path[2], (path[2] + c) / 2 + [0, .12, 0], c], [.09, .06, .025], 5, ty('#5f5344', BARK)))
        for k in range(cards):
            y = 1 - 2 * (k + .5) / cards; q = np.sqrt(1 - y * y); a = k * 2.39996 + g.random(); d = np.array([np.cos(a) * q, y, np.sin(a) * q]); p = c + d * R * np.array([1, .8, 1]) * .72; n = d + g.normal(size=3) * .35; n[1] += .35
            def nr(x, c=c, d=d): v = (x - c) / .9 * .55 + (x - C0) / np.linalg.norm(x - C0) * .6 + d * .3; return v / np.linalg.norm(v)
            def ao(x, c=c, R=R): return np.clip(.30 + .42 * tx.s01((x - c)[1], -R, R * .8) + .30 * tx.s01(np.linalg.norm((x - C0) * [1, 1.15, 1]), .7, 2.3), .15, 1)
            s = sz * g.uniform(.85, 1.2); up = g.normal(size=3); lv.append(card(p - np.cross(n, np.cross(up, n)) * 0, n, up, s, s, UV['laub'], nr, ao, lambda x: 60 + 120 * min(1, max(0, x[1] / H)))); lv[-1]['pos'] -= lv[-1]['pos'].mean(0) - p
    return join(tr), join(lv)
def firtree(seed, H=5.6, W=1.55):
    g = np.random.default_rng(seed); tr = [tube([[0, -.2, 0], [0, .4, 0], [.04, H * .6, 0], [0, H * .97, 0]], [.24, .17, .10, .02], 7, ty('#5a4a3b', BARK))]; lv = []; T = 17
    for k in range(T):
        t = k / (T - 1); y = H * (.13 + .80 * t); R = W * (1 - t) ** .85 + .22; n = int(13 - 6 * t)
        for j in range(n):
            a = (j + g.random() * .5 + .5 * (k % 2)) / n * 2 * pi; d = np.array([np.cos(a), 0, np.sin(a)]); dr = .38 + .15 * g.random() - t * .25; out = d * np.cos(dr) + np.array([0, -np.sin(dr), 0]); nm = d * np.sin(dr) + np.array([0, np.cos(dr), 0]); nm = nm + np.cross(d, [0, 1, 0]) * g.normal() * .25; L = R * g.uniform(.85, 1.2)
            def nr(x, d=d): v = np.array([x[0], .0, x[2]]) / (np.hypot(x[0], x[2]) + .15) * .75 + np.array([0, .65, 0]); return v / np.linalg.norm(v)
            def ao(x, R=R, y=y): return np.clip(.28 + .72 * tx.s01(np.hypot(x[0], x[2]) / R, .05, .95), .2, 1) * (.75 + .25 * t)
            lv.append(card(np.array([0, y, 0]) + d * .04, nm, out, L * .60, L, UV['fir'], nr, ao, lambda x: 25 + 110 * min(1, np.hypot(x[0], x[2]) / W), bend=.16))
    return join(tr), join(lv)
def bush(seed, R=.75):
    g = np.random.default_rng(seed); lv = []
    for k in range(22):
        y = (k + .5) / 22; q = np.sqrt(1 - y * y); a = k * 2.4 + g.random(); d = np.array([np.cos(a) * q, y, np.sin(a) * q]); p = d * R * np.array([1, .75, 1]) * g.uniform(.6, .85) * (1 + .3 * np.sin(a * 2)); n = d + g.normal(size=3) * .3; m = card(p, n, g.normal(size=3), .85, .85, UV['bush'], lambda x, d=d: (d * .8 + [0, .5, 0]) / np.linalg.norm(d * .8 + [0, .5, 0]), lambda x: np.clip(.25 + .75 * tx.s01(x[1], -.1, R * .75), 0, 1), lambda x: 40 + 60 * max(0, x[1])); m['pos'] -= m['pos'].mean(0) - p; lv.append(m)
    return join(lv)
def tuft():
    lv = []
    for k in range(5):                                            # nach aussen geneigte Halme: von oben ein Bueschel, kein Stern
        a = k / 5 * 2 * pi + .2; lean = (.95, .55, .80, .45, .70)[k]; d = np.array([np.cos(a), 0, np.sin(a)]); up = d * np.sin(lean) + np.array([0, np.cos(lean), 0]); nm = np.array([0, np.sin(lean), 0]) - d * np.cos(lean)
        lv.append(card(d * -.09 + np.array([0, -.05, 0]), nm, up, .62, .50, UV['tuft'], lambda x: np.array([0, 1., 0]), lambda x: np.clip(.50 + x[1] * 1.5, 0, 1), lambda x: 200 * max(0, x[1])))
    return join(lv)
def deadtree(seed, H=3.6):
    g = np.random.default_rng(seed); ms = []; c = ty('#5b4c42', BARK)
    def br(p, d, L, w, lv):
        n = 6; pts = [p]; q = d.copy()
        for k in range(n): q = q + g.normal(size=3) * .30 + np.array([0, .05 if lv else .12, 0]); q /= np.linalg.norm(q); pts.append(pts[-1] + q * L / n)
        pts = np.array(pts); rad = w * (1 - .8 * np.linspace(0, 1, n + 1)); ms.append(tube(pts, rad, 7 if lv == 0 else 5 if lv == 1 else 4, c * g.uniform(.85, 1.2)))
        for k in range(1, n + 1):                      # Dornen
            for _ in range(2 if lv < 2 else 1): t = g.normal(size=3); t /= np.linalg.norm(t); s = .16 + .16 * g.random(); ms.append(tube([pts[k], pts[k] + t * s], [.028, .003], 3, c * 1.3))
        if lv < 2:
            for k in range(3 if lv == 0 else 2): j = 2 + k + (lv == 0); j = min(j, n); s = g.normal(size=3); s[1] = abs(s[1]) * .35 + .12; s /= np.linalg.norm(s); br(pts[j], s, L * g.uniform(.6, .85), rad[j] * .85, lv + 1)
    br(np.array([0, -.2, 0]), np.array([g.normal() * .3, 1, g.normal() * .3]), H * .6, .24, 0)
    for k in range(5): a = k / 5 * 6.28 + g.random(); ms.append(tube([[np.cos(a) * .75, -.1, np.sin(a) * .75], [np.cos(a) * .3, .12, np.sin(a) * .3], [0, .5, 0]], [.02, .09, .10], 5, c))
    m = join(ms); m['col'][:, 3] *= .5 + .5 * tx.s01(m['pos'][:, 1], 0, 1.4); return m
for k, a in enumerate(((3, 4.5, 1.5), (8, 5.0, 1.35))): MESH[f'oak{k}_trunk'], MESH[f'oak{k}_leaf'] = leaftree(*a)
for k, a in enumerate(((5, 6.0, 1.75), (9, 5.2, 1.5))): MESH[f'fir{k}_trunk'], MESH[f'fir{k}_leaf'] = firtree(*a)
MESH['dead_0'] = deadtree(4); MESH['dead_1'] = deadtree(17, 3.1); MESH['bush'] = bush(2); MESH['tuft'] = tuft()
# ------------------------------------------------------------- Platzierung
def easty(x, z): return float(x + 5 * np.sin(z * .11) + 3 * np.sin(z * .31 + 2))       # > 0 = rote Seite
def gcol(e): k = r.uniform(.78, 1.05); return (k * r.uniform(.78, 1.02), k, k * r.uniform(.72, .95))
GREY = (.80, .79, .77); RED = (1.0, .60, .46)
def rockc(x, z): t = float(tx.s01(np.array(easty(x, z)), -9, 9)); k = r.uniform(.85, 1.12); return tuple(k * (a * (1 - t) + b * t) for a, b in zip(GREY, RED))
shade = []
for o in OBST:
    x, z, R0 = o['x'], o['z'], o['r']; e = easty(x, z)
    if o['kind'] == 1:
        k = r.integers(3); put(f'rock_{k}', x, -.12, z, r.random() * 6, R0 * (.98 if k != 1 else 1.02), rockc(x, z), R0 * r.uniform(.8, 1.0) * (1.35 if e > 0 else 1)); shade.append((x, z, R0 * 1.25, .75))
        for j in range(4): a = r.random() * 6.28; s = r.uniform(.3, .62); q = R0 * r.uniform(.85, 1.15); put(f'stone_{r.integers(3)}', x + np.cos(a) * q, -.08, z + np.sin(a) * q, a * 3, s, rockc(x, z)); shade.append((x + np.cos(a) * q, z + np.sin(a) * q, s * 1.4, .5))
    elif e > 3:
        n = 1 if R0 < 1.7 else 2
        for j in range(n): a = j * pi + r.random() * 2; q = 0 if n == 1 else R0 * .5; put(f'dead_{r.integers(2)}', x + np.cos(a) * q, 0, z + np.sin(a) * q, r.random() * 6, r.uniform(1.15, 1.5), (1, 1, 1))
        for j in range(3): a = r.random() * 6.28; q = R0 * r.uniform(.5, .95); s = r.uniform(.35, .7); put(f'stone_{r.integers(3)}', x + np.cos(a) * q, -.1, z + np.sin(a) * q, a * 3, s, rockc(x, z)); shade.append((x + np.cos(a) * q, z + np.sin(a) * q, s * 1.4, .5))
        shade.append((x, z, R0 * 1.4, .35))
    else:
        n = 2 if R0 < 1.8 else 3; a0 = r.random() * 6
        for j in range(n): a = a0 + j / n * 2 * pi; q = R0 * .55; fir = r.random() < .5; put(f"{'fir' if fir else 'oak'}{r.integers(2)}", x + np.cos(a) * q, 0, z + np.sin(a) * q, r.random() * 6, r.uniform(.84, 1.12), gcol(e))
        for j in range(3): a = r.random() * 6.28; q = R0 * .95; put('bush', x + np.cos(a) * q, 0, z + np.sin(a) * q, a, r.uniform(.6, 1.0), gcol(e))
        shade.append((x, z, R0 * 1.75, .72))
def free(x, z, m=1.0):
    if any((x - o['x']) ** 2 + (z - o['z']) ** 2 < (o['r'] + m) ** 2 for o in OBST): return False
    return True
# Rand ausserhalb der Laufflaeche
pp = np.linspace(0, 1, 3000); ex, ez = edge(pp); last = np.array([999., 999.])
for x, z in zip(ex, ez):
    if np.hypot(*(np.array([x, z]) - last)) < 2.1 or min(abs(x), abs(z)) > 41: continue
    m = max(abs(x), abs(z)); k = 80.3 / m; jj = 1 + r.uniform(-.009, .014); X1, Z1 = (x * k * jj if abs(x) > abs(z) else x + r.normal() * .5, z * k * jj if abs(z) > abs(x) else z + r.normal() * .5); last = np.array([x, z])
    if min(abs(X1), abs(Z1)) < 8.2: continue
    e = easty(X1, Z1); south = Z1 > 79; y = G(X1, Z1); u = r.random()
    if u < .36: s = r.uniform(.45, 1.0) * (.75 if south else 1.15); put(f'stone_{r.integers(3)}', X1 + r.normal() * .4, y - .15, Z1 + r.normal() * .4, r.random() * 6, s, rockc(X1, Z1)); shade.append((X1, Z1, s * 1.4, .6))
    elif u < .72:
        if e < 2 and not south and r.random() < .55: put(f"{'fir' if r.random() < .6 else 'oak'}{r.integers(2)}", X1, y - .05, Z1, r.random() * 6, r.uniform(.7, 1.0), gcol(e)); shade.append((X1, Z1, 1.8, .6))
        elif e < 4: put('bush', X1, y, Z1, r.random() * 6, r.uniform(.7, 1.15), gcol(e)); shade.append((X1, Z1, 1.1, .6))
        elif not south: put(f'dead_{r.integers(2)}', X1, y, Z1, r.random() * 6, r.uniform(.7, 1.0), (1, 1, 1))
# Felsblock und Buschwerk am Schluchtrand, unter Laufhoehe
for k in range(170):
    a = k / 170 * 2 * pi + r.normal() * .01; dd = np.abs((np.degrees(a) + 22.5) % 45 - 22.5)
    if dd < 11.5: continue
    x, z = np.cos(a), np.sin(a); q = r.uniform(42.6, 44.2)
    if r.random() < .45: s = r.uniform(.6, 1.5); put(f'stone_{r.integers(3)}', x * q, -.45 - s * .75 - (45 - q) * .3, z * q, r.random() * 6, s, rockc(x * q, z * q))
    elif easty(x * 45, z * 45) < 6: put('bush', x * (q + .9), -.55, z * (q + .9), r.random() * 6, r.uniform(.45, .8), gcol(0))
for k in range(26):                                             # Kraut und Brocken am Sockel der Scheibe
    a = r.random() * 2 * pi; put(f'stone_{r.integers(3)}', np.cos(a) * 14.6, -5.6 - r.random() * 2, np.sin(a) * 14.6, r.random() * 6, r.uniform(.9, 2.0), GREY)
def onroad(x, z):
    ax, az = abs(x), abs(z); R = np.hypot(x, z); return (abs(ax - 72) < 5.6 or abs(az - 72) < 5.6) or (R > 45 and (min(ax, az) < 7.5 or abs(ax - az) / 1.414 < 7.2)) or (ax > 40 and az > 40 and np.hypot(min(ax - 62, 0), min(az - 62, 0)) < 24)
for k in range(12000):                                           # Grasbueschel und Kiesel
    x, z = r.uniform(-81, 81, 2); R = np.hypot(x, z)
    if R < 45.3 or not free(x, z, -.4): continue
    e = easty(x, z); rd = onroad(x, z)
    if e < -3 and not rd and r.random() < .010: put('bush', x, G(x, z) - .05, z, r.random() * 6, r.uniform(.35, .62), gcol(e)); continue
    if not rd and r.random() < .006: put(f'wreck_{r.integers(3)}', x, G(x, z), z, r.random() * 6, 1.0); continue
    if e < 5 + r.normal() * 4 and not rd and r.random() < (.62 if np.sin(x * .3) + np.sin(z * .27 + x * .1) > -.2 else .15): t = r.uniform(.6, .95); put('tuft', x, G(x, z), z, r.random() * 6, r.uniform(.6, 1.35), (t * .95, t, t * .85) if e < -6 or r.random() < .5 else (t * 1.2, t * 1.0, t * .7))
    elif r.random() < (.04 if e < 0 else .10) and not (rd and r.random() < .75): put(f'pebble_{r.integers(2)}', x, G(x, z) - .02, z, r.random() * 6, .08 + .22 * r.random() ** 3, rockc(x, z))
# Grasbueschel am Kerbstein und am Scheibenrand; Unterwuchs um Baeume und Felsen; Kraut an den Hofmauern (eigener Zufall, damit alles davor gleich bleibt)
r = np.random.default_rng(909)
for o in OBST:
    x, z, R0 = o['x'], o['z'], o['r']; e = easty(x, z)
    for k in range(13 if e < 3 else 7):
        a = r.random() * 6.28; q = R0 * r.uniform(.75, 1.45); X1, Z1 = x + np.cos(a) * q, z + np.sin(a) * q; t = r.uniform(.6, .95); put('tuft', X1, G(X1, Z1), Z1, r.random() * 6, r.uniform(.8, 1.7), (t * .95, t, t * .85) if e < 0 else (t * 1.25, t, t * .62))
    if o['kind'] == 1 and e < 2:
        for k in range(3): a = r.random() * 6.28; put('bush', x + np.cos(a) * R0 * .9, 0, z + np.sin(a) * R0 * .9, a, r.uniform(.45, .8), gcol(e))
for k in range(1500):
    p_ = r.random(); ex_, ez_ = edge(np.array([p_])); X1, Z1 = float(ex_[0]), float(ez_[0]); m = max(abs(X1), abs(Z1)); k_ = r.uniform(77.0, 78.9) / m; X1, Z1 = X1 * k_, Z1 * k_
    if min(abs(X1), abs(Z1)) < 9: continue
    e = easty(X1, Z1); t = r.uniform(.6, .95)
    if r.random() < .22: put('tuft', X1, G(X1, Z1), Z1, r.random() * 6, r.uniform(.6, 1.3), (t * .95, t, t * .85) if e < 0 else (t * 1.25, t, t * .62))
    elif r.random() < .035 and e < 4: put('bush', X1, G(X1, Z1) - .05, Z1, r.random() * 6, r.uniform(.4, .75), gcol(e))
    elif r.random() < .05: put(f'stone_{r.integers(3)}', X1, G(X1, Z1) - .08, Z1, r.random() * 6, r.uniform(.2, .42), rockc(X1, Z1)); shade.append((X1, Z1, .6, .5))
for sx in (-1, 1):                                               # Buschreihen aussen an den Brueckenkoepfen
    for k in range(8):
        a = k * pi / 4; c_, s_ = np.cos(a), np.sin(a)
        for q in range(3): u = 48.2 + q * 1.5 + r.normal() * .3; w = sx * (7.9 + r.random() * .5); X1, Z1 = c_ * u - s_ * w, s_ * u + c_ * w; e = easty(X1, Z1); t = r.uniform(.65, .95); put('bush' if e < 2 and r.random() < .5 else 'tuft', X1, G(X1, Z1) - .04, Z1, r.random() * 6, r.uniform(.45, .8) if e < 2 else 1.1, gcol(e) if e < 2 else (t * 1.25, t, t * .62))
json.dump(dict(place=PLACE, gears=[[45 + 90 * q + s * 15.5, 19.0, s] for q in range(4) for s in (-1, 1)]), open(OUT + 'layout.json', 'w'), separators=(',', ':'))
save(OUT + 'world.bin', MESH, {}); print({k: len(v) for k, v in PLACE.items()})
# ------------------------------------------------------------- Bodenmischung (2048 px auf 170 m)
n = 2048; W = 170.; g = (np.arange(n) + .5) / n * W - W / 2; X, Z = np.meshgrid(g, g); n1 = tx.fnoise(301, 6, 60, 1.1, n); n2 = tx.fnoise(302, 20, 260, .9, n); n3 = tx.fnoise(303, 3, 14, 1.2, n); s01 = tx.s01; R = np.hypot(X, Z); ax, az = np.abs(X), np.abs(Z)
E = X + 5 * np.sin(Z * .11) + 3 * np.sin(Z * .31 + 2) + n1 * 7 + n3 * 5; wob = n1 * .55 + n2 * .35
u, v = np.minimum(ax, az), np.maximum(ax, az); diag = (v - u) / 1.41421; court = np.hypot(np.minimum(ax - 62, 0), np.minimum(az - 62, 0)); road_s = np.minimum(np.abs(ax - 72), np.abs(az - 72)); axis = np.where(R > 45, u, 99); dg = np.where(R > 45, diag, 99)
flagm = s01(23.0 - court + wob * 2.2 + n1 * .8, -1, 1); cob = np.maximum(s01(7.2 - dg + wob * 1.5, -.8, .8), s01(7.2 - axis + wob * 1.5, -.8, .8) * (v < 72)); side = s01(5.3 - road_s + wob * .5, -.6, .6)
sq = s01(8.2 - np.hypot(u, v - 72) + wob * 1.2, -.7, .7); flagm = np.maximum(flagm, sq); worn = s01(n1 + n3 * .5, .2, 1.3); cob = np.minimum(cob, 1 - .85 * s01(n1 * .9 + n2 * .5 + n3 * .4 - .35 * s01(6.6 - np.minimum(dg, axis), 0, 5), .25, 1.0)); cobc = np.maximum(cob * (1 - .45 * worn), side * (.55 - .55 * s01(n3 + n1 * .6, -.5, .6))); band = np.maximum(s01(.75 - np.abs(court - 14.2) + wob * .2, -.12, .12), s01(.75 - np.abs(court - 21.6) + wob * .2, -.12, .12)); flagm = flagm * (1 - band * (court < 23)); cobc = np.maximum(cobc, band * (court < 23) * .95); cobc *= 1 - flagm
flagm = flagm * (1 - .80 * s01(n3 * .8 + n1 * .8 + n2 * .25, .35, 1.3)); dirt = np.maximum(side, cob * .8); dirt = np.maximum(dirt, .95 * s01(3.2 - (np.minimum(road_s, np.minimum(dg - 1.8, axis - 1.8)) - 5.3) + wob * 2.2, 0, 3.4)); dirt = np.maximum(dirt, s01(26.5 - court + wob * 2, 0, 4)); dirt = np.maximum(dirt, s01(48.8 - R + n1 * 2.0 + n3, 0, 3) * .7); dirt = np.maximum(dirt, s01(n3 + n1 * .5, .45, 1.25) * .85); dirt = np.maximum(dirt, .95 * s01(E, -13, -2) * s01(17 - E, 0, 12))
scorch = s01(E, 1, 13) * (1 - .55 * s01(n3 * .8 - n1 * .5, .4, 1.2)); scorch = scorch * (1 - .35 * side); gravel = s01(46.7 - R + wob * 1.3 + n3 * 1.0, -.4, 1.4) * .95; ed = edgein(X[::4, ::4], Z[::4, ::4]); ed = ndi.zoom(ed, 4, order=1); out = np.maximum(ax, az) > 78; gravel = np.maximum(gravel, s01(1.9 - ed + wob, 0, 1.6) * .9 * out)
ao = np.ones((n, n))
for x, z, q, k in shade:
    i0, i1 = [int((c - 2 * q + W / 2) / W * n) for c in (x, z)]; j0, j1 = [int((c + 2 * q + W / 2) / W * n) + 1 for c in (x, z)]; i0, i1 = max(i0, 0), max(i1, 0); s = (slice(i1, j1), slice(i0, j0)); d = np.hypot(X[s] - x, Z[s] - z) / q; ao[s] *= 1 - k * (1 - s01(d, .35, 1.25)); gravel[s] = np.maximum(gravel[s], .55 * s01(1.05 - d + n2[s] * .2, 0, .5) * (k == .75))
cen = STT['pos']; k = (cen[:, 1] < G(0, 60) + 3.6) & (np.hypot(np.abs(cen[:, 0]) - 59.5, np.abs(cen[:, 2]) - 59.5) > 6.5); H, _, _ = np.histogram2d(cen[k, 2], cen[k, 0], bins=n, range=[[-W / 2, W / 2]] * 2); H = ndi.gaussian_filter((ndi.maximum_filter(H, 5) > 0).astype(float), 5); ao *= 1 - .55 * np.clip(H * 1.4, 0, 1)
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
Image.fromarray(np.dstack([u8(flagm), u8(cobc), u8(dirt)])).save(OUT + 'ctl1.webp', quality=88, method=6); Image.fromarray(np.dstack([u8(scorch), u8(gravel), u8(ao)])).save(OUT + 'ctl2.webp', quality=88, method=6)
