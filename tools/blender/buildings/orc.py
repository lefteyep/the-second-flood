"""Kasernen der Orcs: krumm, zackig, Holz, Eisen, Knochen, Fell. Stufe 1 Fellhütte, 2 Palisade mit Feuerturm, 3 Schädelfeste, Ruine."""
import numpy as np
from core import *
from parts import *
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t

def skull(rng, h=3.6, faces=1500, mat=IRON, eyes=False, crown=True):
    """Riesiger Eisenschädel, Blick +z, Oberkiefer endet bei y=0, Unterkieferäste hängen darunter. eyes: Glut in den Augenhöhlen. crown: Stachelkamm."""
    hor = [((0, 1.95, .42), (0, 2.42, .78), .13), ((0, 2.08, .0), (0, 2.66, .12), .15), ((0, 1.98, -.45), (0, 2.45, -.62), .14), ((.60, 1.72, .30), (.98, 2.22, .62), .13), ((.74, 1.62, -.20), (1.20, 2.02, -.22), .13)]
    def f(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); y = P[:, 1]
        d = ell(X, [0, 1.42, -.18], [.78, .66, .84]); d = smin(d, ell(X, [0, .98, .30], [.60, .52, .55]), .16)
        d = smin(d, bx(X, [0, 1.46, .62], [.50, .10, .10], .08), .10)                                            # Stirnplatte
        d = smin(d, cap(X, (.10, 1.22, .92), (.68, 1.50, .52), .17, .15), .11)                                    # Brauenwulst, böse nach innen gezogen
        d = smin(d, cap(X, (.80, .98, .06), (.50, .76, .70), .16, .17), .12); d = smin(d, ell(X, [0, .58, .62], [.46, .32, .40]), .10)       # Jochbein, Oberkiefer
        d = smax(d, -ell(X, [.355, 1.02, .95], [.25, .185, .46], R('z', 24)), .035)                               # Augen
        d = smax(d, -smin(cap(X, (.085, .74, 1.0), (.03, .97, .86), .10, .04), cap(X, (.085, .74, 1.2), (.085, .74, .7), .08), .03), .03)
        d = smax(d, -ell(X, [0, .1, .3], [.36, .30, .52]), .05)                                                   # Gaumen
        for q in (.46, .64): d = d + .03 * (1 - sstep(.0, .05, np.abs(X[:, 0] - q * .62))) * (y < .62) * (y > .40) * (P[:, 2] > .5)
        for i, (a, L, w) in enumerate(((.07, .22, .075), (.21, .26, .08), (.345, .66, .125), (.47, .26, .08), (.54, .2, .07))):
            zz = .96 - 1.15 * a ** 2.2; d = smin(d, cap(X, (a, .36, zz - .05), (a * 1.12, .34 - L, zz + (.14 if i == 2 else .0)), w, .012), .02)
        d = smin(d, cap(X, (.76, .95, -.05), (.76, .28, .05), .14, .13), .1); d = smin(d, cap(X, (.76, .28, .05), (.62, -.42, .48), .14, .12), .1); d = smin(d, cap(X, (.62, -.42, .48), (.40, -.62, .92), .13, .09), .08)
        for k in range(3): d = smin(d, cap(X, (.62 - .09 * k, -.38 - .09 * k, .5 + .17 * k), (.62 - .08 * k, -.02 - .12 * (k == 0), .55 + .19 * k), .08, .012), .03)
        if crown:
            for p, q, w in hor: d = np.minimum(d, cap(X, p, q, w, .012)); d = smin(d, ell(X, np.array(p) * [1, .985, 1], [w * 1.7, w * .9, w * 1.7]), .03)
        sh = ell(X, [0, 1.42, -.18], [.78, .66, .84]); band = np.minimum(np.abs(X[:, 0] - .0) - .15, np.abs(P[:, 2] + .18 - .25 * (y - 1.4)) - .11); d = np.minimum(d, smax(sh - .055, band, .015))      # aufgenietete Spangen
        d = d + .014 * fbm(P, .35, 1) + .02 * np.maximum(fbm(P, .8, 4) - .45, 0); return d
    gl = (lambda V: np.where((np.abs(np.abs(V[:, 0]) - .355) < .20) & (np.abs(V[:, 1] - 1.0) < .16) & (V[:, 2] > .28) & (V[:, 2] < .72), GLOW, mat)) if eyes else None
    p = sculpt(f, (-1.35, -.85, -1.3), (1.35, 2.75, 1.35), .028, mat, faces, rng, ext=.09, matfn=gl, aux=(lambda V: np.where((V[:, 2] > .28) & (V[:, 2] < .72), .85, 0.)) if eyes else None)
    if eyes: p.hp.aux[p.hp.mat != GLOW] = 0
    V = p.hp.V; N = vnormals(V, p.hp.F); pts = []; up = N[:, 1] > .1
    tg = [(s * .10, z) for s in (-1, 1) for z in np.linspace(-.75, .45, 7)] + [(x, -.18 + .05 * abs(x)) for x in np.linspace(-.66, .66, 9)] + [(x, .72) for x in (-.4, -.2, 0, .2, .4)]
    for x, z in tg:
        m = np.where(up & (V[:, 1] > 1.2))[0]; j = m[np.argmin((V[m, 0] - x) ** 2 + (V[m, 2] - z) ** 2)]; pts.append((V[j], N[j]))
    hp = p.hp; cv = hp.curv; p.hp = Soup.join([hp] + [x for c, n in pts for x in rivets(rng, [c], n, .038, mat)]); p.hp.curv = cv; p.keepmat = True
    return p.at(S(h / 2.))

def paint_band(p, lo, hi, axis=1):
    """Kriegsbemalung in Teamfarbe zwischen zwei Höhen (Weltkoordinaten)."""
    v = p.hp.V[:, axis]; p.hp.mask[:] = np.maximum(p.hp.mask, sstep(lo - .04, lo + .04, v) * (1 - sstep(hi - .04, hi + .04, v)) * (p.hp.mat == WOOD)); return p

def palisade(rng, pts, h=(2.4, 3.2), r=(.17, .24), out=.0, gap=.92, band=.5, iron=.25, cen=(0, 0), paint=.0, d=1.):
    """Pfahlwand entlang pts [(x,z)..]. out = Neigung nach außen (m am oberen Ende)."""
    pts = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = 0; res = []
    while t < s[-1]:
        rr = rng.uniform(*r); x, z = [np.interp(t + rr, s, pts[:, k]) for k in (0, 1)]; hh = rng.uniform(*h); n = np.array([x - cen[0], z - cen[1]]); n /= max(np.linalg.norm(n), 1e-6); o = out * rng.uniform(.6, 1.3) + rng.normal(0, .05); j = rng.normal(0, .08, 2)
        q = Piece.join(stake(rng, (x, -.05, z), (x + n[0] * o + j[0], hh, z + n[1] * o + j[1]), rr, band=rng.random() < band, na=5, irontip=rng.random() < iron, d=d))
        if rng.random() < paint: paint_band(q, hh * .52, hh * .72)
        res.append(q); t += rr * 2 * gap
    return res

def rail(rng, pts, y, r=.1, off=.2, cen=(0, 0), n=2, wraps=True):
    """Querstange mit Seilbindungen vor einer Pfahlwand."""
    out = []; pts = np.array(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        def o(p): n_ = p - np.array(cen); n_ = n_ / np.linalg.norm(n_); return p + n_ * off
        A_, B_ = o(a), o(b); out.append(log(rng, (A_[0], y + rng.normal(0, .06), A_[1]), (B_[0], y + rng.normal(0, .06), B_[1]), r, na=5, bend=.02, base=True))
        if wraps:
            d = np.r_[B_[0] - A_[0], 0, B_[1] - A_[1]]; d /= np.linalg.norm(d)
            for t in np.linspace(.18, .82, n): c = A_ * (1 - t) + B_ * t; out.append(rope_wrap(rng, (c[0], y, c[1]), d, r * 1.05, .22, na=5))
    return out

def standard(A, rng, i, pos, h=3.6, lean=(0, 0), yaw=0, w=1.05, sc=1.):
    """Feldzeichen: krumme Stange, Querholz, Spitze; Knoten flag_hang_i."""
    x, y, z = pos; top = np.array([x + lean[0], y + h, z + lean[1]]); a = np.radians(yaw); u = np.array([np.cos(a), 0, -np.sin(a)]); f = np.array([np.sin(a), 0, np.cos(a)]); c = top - [0, .38, 0] + f * .07
    A.node('flag_hang_%d' % i, tuple(c + f * .07 - [0, .03, 0]), yaw, sc)
    p = [log(rng, pos, top, .07, .05, na=5, bend=.03, cap=True), log(rng, c - u * w * .62 * sc + [0, .05, 0], c + u * w * .62 * sc - [0, .02, 0], .045, .04, na=4, cap=True, base=True), rope_wrap(rng, c - f * .05, (0, 1, 0), .075, .2, na=5)]
    p.append(Piece(sweep([top - [0, .05, 0], top + [0, .42, 0]], [.075, .05], IRON, rng, na=12, tip=.36, tipn=4, amp=.006), lsweep([top - [0, .05, 0], top + [0, .42, 0]], [.08, .06], 4, tip=.36), .04)); return p

def tent_rows(rng, a0, a1, b0, b1, rows, mat=HIDE, mask=0., per=2, over=.35, sag=.18, off=.05, tear=.4, nu=6, W=None):
    """Bahnen zwischen Traufkante a0-a1 und First b0-b1, schindelartig übereinander. rows = Liste mask je Reihe von unten."""
    a0, a1, b0, b1 = [np.array(q, float) for q in (a0, a1, b0, b1)]; n = np.cross(a1 - a0, b0 - a0); n /= np.linalg.norm(n); n = n if n[1] > 0 else -n; W = np.linalg.norm(a1 - a0); H = np.linalg.norm((b0 + b1 - a0 - a1) / 2); R_ = len(rows); out = []
    for i, m in enumerate(rows):
        for k in range(per):
            v0, v1 = i / R_ - (.12 if i else .06), min(1.02, (i + 1) / R_ + .06); u0, u1 = k / per - .03, (k + 1) / per + .03; lift = off + .05 * i / R_ + .035 * (k % 2)
            def fn(u, v, o, v0=v0, v1=v1, u0=u0, u1=u1, lift=lift):
                U = (u0 + (u1 - u0) * u)[:, None]; Vv = (v0 + (v1 - v0) * v)[:, None]; P = (a0 * (1 - U) + a1 * U) * (1 - Vv) + (b0 * (1 - U) + b1 * U) * Vv
                sg = sag * (4 * np.clip(Vv, 0, 1) * (1 - np.clip(Vv, 0, 1))) * (.6 + .4 * np.cos(U * per * 2 * np.pi)); return P + n * (o[:, None] + lift + .07 * (1 - v)[:, None] - sg)
            out.append(rag(rng, fn, W / per, H / R_ * 1.2, nu=nu, nv=3, mat=CLOTH if m else mat, mask=1. if m else mask, tear=tear, fray=5, fold=.06))
    return out

def hide_hang(rng, a, b, h, mat=HIDE, mask=0., tear=.5, nu=5, nv=4, out=(0, 0, 1), fold=.1, bow=.15):
    """Hängende Bahn zwischen Punkten a und b, Länge h nach unten."""
    a, b = np.array(a, float), np.array(b, float); o = np.array(out, float)
    def fn(u, v, f): P = a * (1 - u[:, None]) + b * u[:, None]; P = P - np.array([0, 1., 0]) * (h * (1 - v) + .18 * h * 4 * u * (1 - u) * .5)[:, None]; return P + o * (f + bow * (1 - v) * v)[:, None]
    return rag(rng, fn, np.linalg.norm(b - a), h, nu, nv, mat, mask, tear, fold, d=.9)

def campfire(A, rng, pos, i, r=.55):
    x, y, z = pos; A.node('fire_%d' % i, (x, y + .28, z), 0, r * 1.7); p = [Piece.join([block(rng, (.34, .3, .26), ROCK, mul(T(x, y + .12, z), R('y', 360 / 8 * k + rng.normal(0, 6)), T(0, 0, r)), skip='y-', chips=3) for k in range(8)])]
    p += [log(rng, (x + np.sin(a) * r * .75, y + .08, z + np.cos(a) * r * .75), (x - np.sin(a) * .1, y + .45, z - np.cos(a) * .1), .07, na=4, cap=True) for a in (0.3, 1.8, 3.3, 5.)]
    q = [rbox((.24, .1, .16), GLOW, rng, r=.03, res=.1).set(aux=rng.uniform(.5, 1)).at(mul(T(x + rng.normal(0, .16), y + .1, z + rng.normal(0, .16)), R('y', rng.uniform(0, 180)))) for _ in range(9)]
    a = np.linspace(0, 2 * np.pi, 7)[:-1]; V = np.stack([x + np.sin(a) * r * .9, np.full(6, y + .1), z + np.cos(a) * r * .9], 1); p.append(Piece(q, [Chart(V, [[0, k, k + 1] for k in range(1, 5)], V[:, [0, 2]] * [1, -1])], .1)); return p

def tusk_gate(rng, s, x, z, h=4.2, r0=.52, stump=True, lean=.55, base=1.1):
    """Großer Hauer neben dem Tor, Seite s=-1/1, krümmt sich nach innen über das Tor."""
    out = []; p = np.array([[x, base - .5, z], [x + s * .42, base + h * .22, z + .32], [x + s * .30, base + h * .52, z + .48], [x - s * .28, base + h * .82, z + .30], [x - s * lean * 1.9, base + h, z - .1]]); out.append(tusk(rng, p, r0))
    if stump:
        out.append(log(rng, (x, -.1, z), (x, base, z + .02), r0 * 1.55, r0 * 1.22, na=9, bark=.06, amp=.06)); out.append(band_ring(rng, (x, base - .16, z), (0, 1, 0), r0 * 1.3, .34, na=9, riv=9, t=.05))
        for k in range(5): a = k * 1.257 + .4; out.append(log(rng, (x + np.sin(a) * r0 * 1.0, .5, z + np.cos(a) * r0 * 1.0), (x + np.sin(a) * r0 * 2.1, -.1, z + np.cos(a) * r0 * 2.1), .17, .09, na=5))
    d = p[1] - p[0]; out.append(band_ring(rng, p[0] + d * .62, d / np.linalg.norm(d), r0 * 1.0, .24, na=9, riv=8, t=.05)); return out

def spikes_cluster(rng, cx, cz, dirv, n=6, h=(1.2, 2.4), spread=1.3, r=(.1, .17)):
    """Schräge Abwehrpfähle, die nach dirv zeigen."""
    d = np.array(dirv, float); d /= np.linalg.norm(d); t = np.array([-d[1], d[0]]); out = []
    for i in range(n):
        q = (i / (n - 1) - .5) * 2 * spread + rng.normal(0, .08); hh = rng.uniform(*h); L = hh * rng.uniform(.45, .75); b = np.array([cx, cz]) + t * q + d * rng.normal(0, .15); e = b + d * L + t * (q * .3 + rng.normal(0, .15)); out += stake(rng, (b[0], -.1, b[1]), (e[0], hh, e[1]), rng.uniform(*r), band=rng.random() < .35, na=5, irontip=rng.random() < .3)
    return out

def build_1():
    A = Asset('Orc_1', 51); r = A.rng; w, dp, e, top = 2.25, 2.5, 1.75, 4.1       # halbe Breite, halbe Tiefe, Traufe, First
    fr = lambda z, tw=.0: [log(r, (-w - .75, e - .62, z), (.42 + tw, top + .5, z * 1.02), .17, .13, na=7, base=True, bend=.02), log(r, (w + .75, e - .62, z), (-.42 + tw, top + .5, z * .98), .17, .13, na=7, base=True, bend=.02), rope_wrap(r, (tw, top + .08, z), (.25, .97, 0), .26, .34, 5, na=7)]
    A.add(fr(dp + .15), fr(-dp - .1, .08)); A.add(log(r, (.05, top + .12, -dp - .75), (-.05, top + .22, dp + .85), .18, na=7, base=True))
    for x in (-w, w):
        for z in (-dp, dp): A.add(log(r, (x * 1.05, -.1, z), (x, e + .35, z), .21, .17, na=7, amp=.05), rope_wrap(r, (x, e - .02, z), (0, 1, 0), .19, .24, 4, na=6))
    for s in (-1, 1):
        A.add(log(r, (s * w, e + .12, -dp - .4), (s * w, e + .2, dp + .4), .14, na=6, base=True)); a0, a1 = (s * (w + .55), e - .35, -dp - .35), (s * (w + .55), e - .35, dp + .4); b0, b1 = (s * .06, top + .22, -dp - .25), (s * .06, top + .28, dp + .3)
        A.add(tent_rows(r, a0, a1, b0, b1, [0, 1, 0, 0] if s < 0 else [0, 0, 1, 0], per=3, sag=.2, tear=.55, off=.12))
        A.add(palisade(r, [(s * w * 1.0, -dp + .2), (s * w, dp - .2)], h=(1.5, 1.95), r=(.13, .18), band=0, iron=0))
        for z in (-.9, 1.1): A.add(log(r, (s * (w + .72), e - .42, z), (s * .3, top + .30, z + .1), .07, na=5, base=True))
    A.add(palisade(r, [(-w + .2, -dp), (w - .2, -dp)], h=(1.9, 3.0), r=(.14, .19), band=.1, iron=0))
    A.add(plank_panel(r, 1.3, 2.3, uneven=.25).at(T(-1.45, 0, dp - .1)), plank_panel(r, .9, 2.2, uneven=.25).at(T(1.65, 0, dp - .1))); A.add(log(r, (-w, 2.35, dp), (w, 2.42, dp), .13, na=6, base=True))
    A.add(Piece([rbox((2.6, 2.6, .1), VOID, r, res=1., amp=0, chips=0)], lbox((2.6, 2.6, .1), 'x- x+ y- y+ z-', d=.4)).at(T(0, 1.3, dp - .55)))
    A.add(hide_hang(r, (-.75, 2.5, dp + .2), (1.35, 2.45, dp + .2), 1.45, tear=.75), hide_hang(r, (.1, 3.55, dp + .28), (.85, 2.75, dp + .28), .8, CLOTH, 1., .4, 3, 3))
    # Schädeltrophäe am Giebel, gekreuzte Hauer
    for s in (-1, 1): A.add(tusk(r, [(s * -.55, 3.0, dp + .4), (s * -.1, 3.05, dp + .55), (s * .4, 3.35, dp + .6), (s * .75, 3.85, dp + .5), (s * .85, 4.45, dp + .35)], .15, na=6, nmid=5))
    A.add(skull(r, 1.05, 400, BONE, crown=False).at(T(0, 3.25, dp + .42)))
    A.add(spikes_cluster(r, -3.1, 1.6, (-.8, .5), 6), spikes_cluster(r, 3.1, 1.3, (.85, .4), 6, h=(1.3, 2.7)), spikes_cluster(r, -2.9, -2.1, (-.8, -.6), 5), spikes_cluster(r, 2.9, -2.3, (.8, -.6), 5), spikes_cluster(r, .2, -3.2, (0, -1), 4, h=(1., 1.7)))
    A.add(campfire(A, r, (1.65, 0, 4.0), 1)); A.add(standard(A, r, 1, (-2.75, -.1, 3.1), 4.9, (-.35, .1), 8, sc=1.25), standard(A, r, 2, (2.7, -.1, -2.9), 4.6, (.4, -.2), 160, sc=1.1))
    A.add(rock_pile(r, [(3.1, 3.0, .8), (3.7, 2.4, .55), (-3.7, 2.7, .7), (-3.6, -.2, .9), (3.9, -.6, .8), (-3.3, -3.4, .8), (3.6, -3.6, .7), (-1.1, 4.1, .45)]))
    A.add(barrel(r, .36, .85).at(T(-1.75, 0, 3.3)), log(r, (.2, .2, 4.9), (1.6, .22, 5.2), .2, na=7, base=True)); A.add(paving(r, 4.9, lambda x, z: z < 2.8 or abs(x - 1.65) < .9 and abs(z - 4) < .9, n=9, size=(.4, .8)))
    A.warp(.12, 3.); return A

def lattice_tower(A, rng, c, h=6.2, w=1.5, top=1.05, i=1):
    x, z = c; q = lambda k, y: np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]][k % 4]) * (w * (1 - y / h) + top * y / h) / 1. * .5; out = []
    P = lambda k, y: (x + q(k, y)[0], y, z + q(k, y)[1])
    for k in range(4):
        out.append(log(rng, P(k, 0), P(k, h * 1.02), .17, .14, na=6, amp=.04, tip=.0)); 
        for y0, y1 in ((2.4, 4.1), (4.1, h - .4)): a, b = (P(k, y0), P(k + 1, y1)) if (k + (y0 > 3)) % 2 else (P(k, y1), P(k + 1, y0)); out.append(log(rng, a, b, .085, na=5))
        for y in (2.4, 4.1, h - .35): out.append(log(rng, lerp(P(k, y), P(k + 1, y), -.15), lerp(P(k, y), P(k + 1, y), 1.15), .1, na=5, base=True))
        out.append(band_ring(rng, P(k, h - .3), (0, 1, 0), .16, .26, na=6)); out.append(rope_wrap(rng, P(k, 4.1), (0, 1, 0), .17, .24, na=6)); a, b = np.array(P(k, h - .1)), np.array(P(k, h + 1.15)); b[[0, 2]] += q(k, 0) * .55; out += stake(rng, a, b, .12, band=False, na=5)
    out.append(plank_panel(rng, top + .5, top + .5, t=.1).at(T(x, h - .15, z + (top + .5) / 2), R('x', -90))); out += [p.at(T(x, h - .08, z)) for p in fire_bowl(rng, .82, .62, spikes=8)]; A.node('fire_%d' % i, (x, h + .55, z), 0, 1.9); return out

def build_2():
    A = Asset('Orc_2', 62); r = A.rng; X, zf, zb = 3.9, 2.6, -3.6
    sides = [[(X, zf - .3), (X + .1, zb + .3)], [(X - .3, zb), (-X + .3, zb)], [(-X, zb + .3), (-X, zf - .3)]]
    for s in sides: A.add(palisade(r, s, h=(2.6, 3.5), r=(.19, .26), out=.22, band=.45, iron=.35, cen=(0, -.5), paint=.3)); A.add(rail(r, s, 1.9, .12, .3, (0, -.5), 3)); A.add(rail(r, s, .75, .12, .24, (0, -.5), 2))
    for s in (-1, 1): L = [(s * 1.75, zf), (s * (X - .3), zf)]; A.add(palisade(r, L, h=(2.7, 3.4), r=(.19, .26), out=.18, band=.6, iron=.4, cen=(0, -.5), paint=.4)); A.add(rail(r, L, 1.85, .12, .28, (0, -9), 2))
    for x, z, h in ((-X, zf, 4.0), (X, zf, 3.8), (-X, zb, 4.3), (X, zb, 3.9)):                          # Eckpfosten mit Eisenschuhen
        A.add(beam(r, (x, -.1, z), (x + r.normal(0, .1), h, z + r.normal(0, .1)), .68, .68, chips=6, chip=.16, amp=.04, r=.07))
        for y in (.35, h * .55, h - .3): A.add(Piece.join([plate(r, .78, .42, .07, riv=(3, 2)).at(R('y', 90 * k), T(0, 0, .37)) for k in range(4)]).at(T(x, y, z), R('y', r.normal(0, 2))))
        A.add(stake(r, (x, h - .1, z), (x + np.sign(x) * .25, h + 1.35, z + np.sign(z) * .2), .2, irontip=True, na=6))
    # Tor
    for x in (-1.55, 1.55): A.add(beam(r, (x, -.1, zf + .05), (x, 4.0, zf + .05), .52, chips=6, chip=.14, amp=.04), Piece.join([plate(r, .6, .36, .07, riv=(2, 2)).at(T(x, y, zf + .34)) for y in (1.1, 2.4, 3.6)]))
    A.add(beam(r, (-2.2, 3.55, zf + .1), (2.25, 3.7, zf + .1), .5, .5, up=(0, 0, 1), chips=6, chip=.14, amp=.04), Piece.join([plate(r, .4, .58, .07, riv=(2, 3)).at(T(x, 3.62, zf + .37)) for x in (-1.0, 0, 1.)]))
    A.add([p for x in np.linspace(-1.05, 1.05, 6) for p in stake(r, (x, .05, zf + .05), (x + r.normal(0, .03), r.uniform(2.55, 3.0), zf + .05), .185, band=False, na=6, irontip=True)])
    A.add(plate(r, 2.5, .26, .08, riv=(9, 1)).at(T(0, .8, zf + .27)), plate(r, 2.5, .26, .08, riv=(9, 1)).at(T(0, 1.75, zf + .27)))
    A.add([Piece(sweep([(x, 3.4, zf + .42), (x + r.normal(0, .03), 2.75 + r.normal(0, .06), zf + .6)], [.08, .05], IRON, r, na=10, tip=.5, tipn=4, amp=.004), lsweep([(x, 3.4, zf + .42), (x, 2.75, zf + .6)], [.08, .06], 4, tip=.5), .04) for x in np.linspace(-1.2, 1.2, 7)])
    for s in (-1, 1): A.add(tusk_gate(r, s, s * 2.35, zf + 1.05, 4.1, .46, lean=.62))
    # Feuerturm, Hof mit Zeltbahnen
    A.add(lattice_tower(A, r, (.2, -1.0), 6.6, 2.1, 1.2)); A.add(plank_panel(r, 7.2, 5.8, t=.12, pw=.5).at(T(0, .12, 2.4), R('x', -90)))
    for s in (-1, 1):
        x0, x1 = s * (X + .1), s * 1.15; A.add(tent_rows(r, (x0, 2.75, zb + .1), (x0, 2.75, zf - 1.0), (x1, 3.85, zb + .2), (x1, 3.85, zf - 1.0), [1, 0] if s > 0 else [0, 1], per=3, sag=.25, tear=.5))
        for z in (zb + .3, zf - 1.1): A.add(log(r, (x1, 0, z), (x1, 4.35, z), .14, na=6)); A.add(log(r, (x1, 3.8, z), (x0, 2.75, z), .09, na=5))
        A.add(log(r, (x1, 3.82, zb), (x1, 3.82, zf - .8), .1, na=5, base=True))
    A.add(tent_rows(r, (-2.2, 3.0, zb - .1), (2.2, 3.0, zb - .1), (-1.0, 4.0, zb + 1.35), (1.4, 4.0, zb + 1.35), [0, 1], per=2, sag=.2, tear=.5))
    A.add(standard(A, r, 1, (-3.1, 0, zf - .35), 6.0, (-.3, .1), 5, sc=1.35), standard(A, r, 2, (3.2, 0, zf - .5), 5.6, (.35, .1), -8, sc=1.25), standard(A, r, 3, (3.0, 0, zb + .4), 6.2, (.3, -.2), 170, sc=1.3), standard(A, r, 4, (-3.1, 0, zb + .4), 5.8, (-.3, -.2), 190, sc=1.2))
    A.add(chain(r, [(-X + .5, 2.7, zf + .45), (-2.9, 1.9, zf + .62), (-2.3, 2.5, zf + .7)]), chain(r, [(X - .4, 2.6, zf + .45), (2.95, 1.85, zf + .62), (2.3, 2.45, zf + .7)]))
    A.add(spikes_cluster(r, -4.35, 1.2, (-1, .25), 5, h=(1., 2.)), spikes_cluster(r, 4.35, .8, (1, .2), 5, h=(1., 2.)), spikes_cluster(r, -4.3, -2.3, (-1, -.2), 4, h=(1., 1.9)), spikes_cluster(r, 1.3, -4.1, (.1, -1), 5, h=(1., 1.9)))
    A.add(rock_pile(r, [(3.7, 3.4, 1.0), (4.5, 3.0, .75), (-3.6, 3.5, .8), (-4.6, 2.9, 1.0), (-4.6, -3.7, 1.2), (4.7, -3.9, 1.2), (4.9, -1.2, .7), (-1.4, -4.4, .9), (-4.9, -.6, .7)])); A.add(paving(r, 5.6, lambda x, z: z < 3.4 or 1.5 < abs(x) < 3.2, n=9, size=(.45, .9)))
    A.warp(.12, 3.2); return A

def build_3():
    A = Asset('Orc_3', 73); r = A.rng; cz = -.8; ring = lambda R0, a0, a1, n=12, sq=1.: [(np.sin(a) * R0, cz + np.cos(a) * R0 * sq) for a in np.radians(np.linspace(a0, a1, n))]
    # äußere Pfahlreihe, innere hohe Reihe
    for a0, a1 in ((38, 180), (180, 322)): L = ring(4.55, a0, a1); A.add(palisade(r, L, h=(3.0, 4.6), r=(.24, .34), out=.75, gap=1.02, band=.75, iron=.55, cen=(0, cz), paint=.35)); A.add(rail(r, ring(4.55, a0, a1, 6), 2.1, .14, .42, (0, cz), 2))
    A.add(palisade(r, ring(3.3, 55, 305, 16), h=(5.0, 6.7), r=(.25, .33), out=.35, gap=1.12, band=.7, iron=.4, cen=(0, cz), paint=.35))
    for a, h, R0 in ((40, 8.2, 3.2), (-40, 8.4, 3.2), (75, 7.4, 3.6), (-78, 7.6, 3.6), (148, 7.8, 3.5), (-146, 8.0, 3.5)):               # Riesenpfähle
        s_, c_ = np.sin(np.radians(a)), np.cos(np.radians(a)); b = (s_ * R0, 0, cz + c_ * R0); e = (s_ * (R0 + 1.5), h, cz + c_ * (R0 + .7)); q = Piece.join(stake(r, b, e, .42, band=True, na=8, irontip=True, tip=1.7)); paint_band(q, h * .45, h * .58); A.add(q); d = np.array(e) - b; d /= np.linalg.norm(d); A.add(band_ring(r, np.array(b) + d * h * .42, d, .42, .34, na=8, riv=7, t=.05), band_ring(r, np.array(b) + d * h * .62, d, .41, .3, na=8, riv=7, t=.05))
    # Zelt in der Mitte, Knochenrippen
    ap_ = np.array([0, 7.1, cz - .4]); n = 8
    for k in range(n):
        a0, a1 = np.radians(360 / n * k + 22.5), np.radians(360 / n * (k + 1) + 22.5); q = lambda a, R0, y: (np.sin(a) * R0, y, cz - .4 + np.cos(a) * R0); m = k % 2
        A.add(tent_rows(r, q(a0, 3.5, 4.25), q(a1, 3.5, 4.25), q(a0, .28, 7.1), q(a1, .28, 7.1), [m, 1 - m if k % 4 == 1 else 0, 0], per=1, sag=.3, tear=.45, off=.06, nu=7))
        A.add(tusk(r, [q(a0, 3.75, 3.7), q(a0, 2.9, 5.1), q(a0, 1.7, 6.35), q(a0, .6, 7.15), q(a0, -.1, 7.9)], .15, na=5, nmid=5, prof=(1, .95, .8, .6, .4)))
    A.add(rope_wrap(r, ap_ + [0, .12, 0], (0, 1, 0), .42, .4, 6, na=8))
    # Schädel über dem Tor
    zs = 2.75; A.add(skull(r, 4.5, 2000, eyes=True).at(T(0, 2.75, zs - .25), R('x', -16)))
    for s in (-1, 1):
        A.add(tusk_gate(r, s, s * 2.45, zs + 1.55, 5.2, .62, stump=False, lean=.6, base=1.55)); A.add([p.at(T(s * 2.5, 0, zs + 1.5)) for p in [rock(r, (1.9, 2.1, 1.8), cuts=18, lod=2)]]); A.add(band_ring(r, (s * 2.45, 1.45, zs + 1.55), (0, 1, 0), .70, .34, na=10, riv=10, t=.06))
        A.add(beam(r, (s * 1.55, -.1, zs + .5), (s * 1.6, 3.4, zs + .35), .62, chips=6, chip=.16, amp=.05)); A.add(Piece.join([plate(r, .72, .42, .08, riv=(2, 2)).at(T(s * 1.57, y, zs + .82)) for y in (.8, 1.9, 2.8)]))
    A.add(Piece([rbox((2.9, 3.6, .1), VOID, r, res=1., amp=0, chips=0)], lbox((2.9, 3.6, .1), 'x- x+ y- y+ z-', d=.4)).at(T(0, 1.7, zs - .2)))
    for a, b, sg in (((-1.35, 2.7, zs + .75), (1.3, .55, zs + 1.0), .55), ((1.35, 2.7, zs + .75), (-1.3, .5, zs + 1.0), .55), ((-1.9, 1.9, zs + 1.6), (1.9, 1.85, zs + 1.6), .95)): a, b = np.array(a), np.array(b); A.add(chain(r, [a, lerp(a, b, .25) - [0, sg * .75, 0], lerp(a, b, .5) - [0, sg, 0], lerp(a, b, .75) - [0, sg * .75, 0], b], link=.34, r=.045))
    # hängende Feuerschalen an hohen Masten
    for s, i in ((-1, 1), (1, 2)):
        b = (s * 3.55, 0, 1.3); e = (s * 4.15, 9.6, 1.7); A.add(log(r, b, e, .27, .2, na=7, bend=.03)); c = np.array([s * 4.15, 9.35, 1.7]); A.add(band_ring(r, c, (0, 1, 0), .22, .4, na=7, riv=5, t=.05)); A.add([p.at(T(*(c + [0, .22, 0]))) for p in fire_bowl(r, .85, .7, spikes=9)]); A.node('fire_%d' % i, tuple(c + [0, .85, 0]), 0, 1.9)
        for k in range(3): a = k * 2.1 + .5; A.add(chain(r, [c + [np.sin(a) * .85, .75, np.cos(a) * .85], c + [np.sin(a) * .62, -.2, np.cos(a) * .62], c + [np.sin(a) * .3, -.85, np.cos(a) * .3]], link=.3, r=.035))
    A.add(standard(A, r, 1, (0, 6.6, cz - .4), 4.6, (.1, 0), 0, sc=1.6), standard(A, r, 2, (-4.3, 0, .4), 7.6, (-.7, .3), 12, sc=1.5), standard(A, r, 3, (4.3, 0, .4), 7.4, (.7, .3), -12, sc=1.5), standard(A, r, 4, (-2.9, 0, -4.6), 8.0, (-.5, -.5), 200, sc=1.45), standard(A, r, 5, (2.9, 0, -4.6), 7.8, (.5, -.5), 160, sc=1.45))
    A.add(rock_pile(r, [(-3.6, 3.7, 1.7), (-4.5, 2.6, 1.8), (3.6, 3.7, 1.7), (4.6, 2.6, 1.7), (-5.2, 1.0, 1.5), (5.3, .9, 1.6), (-5.4, -1.2, 1.3), (5.4, -1.5, 1.5), (-4.7, -3.7, 1.9), (4.7, -3.8, 1.8), (-2.3, -5.6, 1.6), (.3, -5.8, 1.8), (2.6, -5.5, 1.5), (-1.6, 5.4, .7), (3.2, 5.0, .8), (-3.6, 4.9, .8)], lod=2))
    for k, (s) in enumerate((-1, 1)): A.add(skull(r, .95, 240, BONE, crown=False).at(T(s * 3.3, 1.75, 4.0), R('y', s * 18)))
    A.add(paving(r, 6.2, lambda x, z: z < 4.2 or abs(x) > 1.9, n=9, size=(.6, 1.0))); A.warp(.13, 3.5); return A

def build_ruin():
    from human import rubble
    A = Asset('Orc_ruin', 84); r = A.rng
    for a in np.linspace(0, 360, 37)[:-1]:
        if a > 335 or a < 25: continue
        s_, c_ = np.sin(np.radians(a)), np.cos(np.radians(a)); R0 = 4.0 + r.normal(0, .15); hh = r.uniform(.5, 1.5) if r.random() < .68 else r.uniform(2.2, 3.4); o = r.normal(.35, .35); q = log(r, (s_ * R0, -.1, c_ * R0), (s_ * (R0 + o), hh, c_ * (R0 + o)), r.uniform(.22, .34), na=5, tip=.45, tipn=3, bend=.03); q.hp.aux *= .25; A.add(q)
    for a, b, k in (((-3.4, .2, 2.6), (-.4, .6, .6), .24), ((2.9, .2, 3.0), (.9, .9, -.4), .28), ((-1.9, .1, -2.4), (.6, 1.9, -.2), .22), ((2.7, .1, -1.9), (.2, 1.5, .4), .22), ((-.6, .15, 4.4), (2.2, .2, 3.7), .24), ((-4.6, .1, .3), (-2.7, .5, 1.7), .22)): A.add(stake(r, a, b, k, band=True, na=6, irontip=r.random() < .5))
    for a in range(4): t = np.radians(a * 90 + 30); A.add(log(r, (np.sin(t) * .9, 0, np.cos(t) * .9 - .7), (np.sin(t + .2) * .6, r.uniform(1.2, 3.1), np.cos(t + .2) * .6 - .7), .2, na=6, tip=.35, tipn=3))
    A.add(tusk(r, [(-2.8, .1, 2.6), (-3.5, 1.3, 2.9), (-3.4, 2.5, 3.0), (-2.7, 3.5, 2.9), (-1.7, 4.1, 2.5)], .5), tusk(r, [(1.0, .35, 2.4), (1.9, .5, 3.3), (3.1, .45, 3.7), (4.2, .35, 3.3), (4.9, .2, 2.4)], .48))
    A.add(skull(r, 2.9, 760).at(T(.4, .55, .9), R('y', 24), R('x', -38), R('z', 16)))
    A.add(tent_rows(r, (-2.5, .25, -2.7), (-.2, .3, -3.2), (-1.6, 1.5, -.6), (.3, 1.7, -.9), [1, 0], per=2, sag=.35, tear=.7), hide_hang(r, (1.2, 1.4, -1.7), (2.6, 1.0, -1.4), 1.2, CLOTH, 1., .7))
    A.add(rubble(r, 44, 3.6, (.25, .7), ASH, heap=.8), rock_pile(r, [(-3.9, -1.9, 1.1), (3.9, -2.2, 1.2), (4.2, .8, .8), (-4.3, 1.9, .8), (.2, -4.2, 1.)])); A.add([log(r, (x, .12, z), (x + np.cos(a) * L, .14, z + np.sin(a) * L), .11, na=5, base=True) for x, z, a, L in [(r.uniform(-3, 3), r.uniform(-3, 4), r.uniform(0, 6), r.uniform(.8, 1.6)) for _ in range(20)]]); A.add(standard(A, r, 1, (-3.0, 0, -2.4), 3.6, (-1.1, .3), 10, sc=1.2), tent_rows(r, (1.0, .3, -2.9), (3.0, .3, -2.0), (.6, 1.5, -1.2), (2.0, 1.4, -.5), [0, 1], per=2, sag=.35, tear=.7))
    for i, p in enumerate(((-.2, .5, -.5), (2.0, .5, .8), (-2.3, .4, .9))): A.node('fire_%d' % (i + 1), p, 0, .8)
    A.warp(.12, 3.); return A
BUILD = {'1': build_1, '2': build_2, '3': build_3, 'ruin': build_ruin}
