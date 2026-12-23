"""Der Baukasten: jedes Teil liefert ein Piece (Hochmodell + Spielmodell in gleicher Lage).
rng ist immer das erste Argument. Alles in Metern; Ausrichtung steht am Teil."""
import numpy as np
from core import *

def block(rng, size, mat=STONE, M=None, skip='', mask=0., d=1., taper=(1, 1), **kw):
    """Einzelner Quader (Mitte im Ursprung)."""
    size = np.array(size, float); kw.setdefault('r', min(.05, size.min() * .22)); hp = rbox(size, mat, rng, mask=mask, **kw)
    if taper != (1, 1):
        def f(P): t = (P[:, 1:2] / size[1] + .5); return P * np.concatenate([1 + (taper[0] - 1) * t, np.ones_like(t), 1 + (taper[1] - 1) * t], 1)
        hp.map(f)
    p = Piece(hp, lbox(size, skip, taper, d), .05); return p.at(M) if M is not None else p

def beam(rng, a, b, w=.25, h=None, mat=WOOD, up=(0, 1, 0), mask=0., ends=True, d=1., **kw):
    """Vierkantbalken von a nach b."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); M = frame(a, b, up) @ T(0, L / 2, 0); h = h or w
    kw = {**dict(r=.025, res=.09, amp=.02, chips=2, chip=.05, grain=1, bow=rng.uniform(-.02, .02) * min(L, 3)), **kw}
    return Piece(rbox((w, L, h), mat, rng, mask=mask, **kw), lbox((w, L, h), '' if ends else 'y+ y-', d=d), .05).at(M)

def plank_panel(rng, W, H, t=.09, pw=.28, mat=WOOD, mask=0., uneven=0., vertical=True, d=1.):
    """Bretterfläche, Vorderseite +z, x mittig, y von 0 bis H."""
    if not vertical: return plank_panel(rng, H, W, t, pw, mat, mask, uneven, True, d).at(R('z', -90), T(-0, -W / 2, 0)).at(T(0, H / 2, 0))
    n = max(1, round(W / pw)); e = np.linspace(-W / 2, W / 2, n + 1); hp = []; e[1:-1] += rng.uniform(-.03, .03, n - 1)
    for i in range(n):
        w = e[i + 1] - e[i] - .012; hh = H + (rng.uniform(-uneven, uneven) if uneven else 0)
        hp.append(rbox((w, hh, t), mat, rng, r=.018, res=.09, amp=.016, chips=2, chip=.06, grain=1, mask=mask).at(mul(T((e[i] + e[i + 1]) / 2, hh / 2, rng.uniform(-.012, .012)), R('z', rng.uniform(-.5, .5)))))
    hp.append(rbox((W - .04, H - .1, t * .5), VOID, rng, res=.5, amp=0, chips=0).at(T(0, H / 2, -.02)))
    return Piece(hp, [c.map(lambda P: P + [0, H / 2, 0]) for c in lbox((W, H, t), 'z-', d=d)], .06)

def rivets(rng, pts, nrm=(0, 0, 1), r=.035, mat=IRON):
    """Nieten, nur Hochmodell (Soup). pts (n,3)."""
    V, F = ico(2); out = []
    M = frame((0, 0, 0), nrm)
    for p in pts:
        k = r * rng.uniform(.85, 1.15); P = V * [k, k * .75, k]; out.append(Soup(ap(M, P) + p, F, mat, lc=P + rng.random(3) * 30, rnd=rng.random(), edge=np.clip(V[:, 1], 0, 1) * .7))
    return out

def plate(rng, W, H, t=.05, mat=IRON, riv=None, M=None, mask=0., d=1., skip='z-', chips=2, r=.02):
    """Eisenblech/Band mit Nieten, Vorderseite +z, Mitte im Ursprung."""
    hp = [rbox((W, H, t), mat, rng, r=min(r, t * .45), res=.07, amp=.01, nscale=.2, chips=chips, chip=.045, mask=mask)]
    if riv:
        nx, ny = riv; x = np.linspace(-W / 2 + .07, W / 2 - .07, nx) if nx > 1 else np.array([0.]); y = np.linspace(-H / 2 + .06, H / 2 - .06, ny) if ny > 1 else np.array([0.])
        hp += rivets(rng, [(a, b, t / 2) for a in x for b in y], r=min(.035, max(.018, min(W, H) * .16)), mat=mat)
    p = Piece(hp, lbox((W, H, t), skip, d=d), .05); return p.at(M) if M is not None else p

# ---------------------------------------------------------------- Mauerwerk
def courses(rng, W, H, ch=.45, bw=(.55, 1.1), depth=.3, holes=(), mat=STONE, r=.045, amp=.014, wrap=False, chips=1.2, miss=0., gap=.022, bond=None):
    """Steinlagen in der Ebene x 0..W, y 0..H, Außenseite bei z=0. holes = [(x0,x1,y0,y1)]"""
    out = []; n = max(1, round(H / ch)); hs = rng.uniform(.82, 1.18, n); hs = np.r_[0, np.cumsum(hs / hs.sum() * H)]
    for i in range(n):
        y0, y1 = hs[i], hs[i + 1]; xs = [0.]
        x = rng.uniform(.3, 1) * bw[0]
        while x < W - bw[0] * .6: xs.append(x); x += rng.uniform(*bw)
        xs.append(W)
        for a, b in zip(xs[:-1], xs[1:]):
            iv = [(a, b)]
            for h0, h1, k0, k1 in holes:
                if (y0 + y1) / 2 < k0 or (y0 + y1) / 2 > k1: continue
                iv = [q for s, e in iv for q in ((s, min(e, h0)), (max(s, h1), e)) if q[1] - q[0] > .08]
            for s, e in iv:
                if rng.random() < miss: continue
                w, h = e - s - gap, y1 - y0 - gap; o = rng.normal(0, .012)
                out.append(rbox((w, h, depth), mat, rng, r=r * rng.uniform(.7, 1.3), res=.11, amp=amp, chips=chips, chip=.08).at(mul(T((s + e) / 2, (y0 + y1) / 2, -depth / 2 + o), R('x', rng.normal(0, .8)), R('y', rng.normal(0, .8)))))
    return out

def wall(rng, W, H, map=None, nu=2, nv=2, top=False, d=1., back=.09, mortar=STONE, lpw=None, **kw):
    """Mauerfläche: x mittig, y 0..H, Außenseite z=0. map(P)->P biegt Hoch- und Spielmodell gemeinsam."""
    hp = courses(rng, W, H, **kw)
    V, F, u, v = grid(lambda u, v: np.stack([u * W, v * H, np.full_like(u, -back)], 1), max(2, int(W / .25)), max(2, int(H / .25)))
    hp.append(Soup(V, F, mortar, rnd=.35, edge=0, aux=-1.))                       # Mörtel: aux=-1
    p = Piece(hp, lsurf(lambda u, v: np.stack([u * W, v * H, np.zeros_like(u)], 1), nu, nv, W, H, d=d), .08).at(T(-W / 2, 0, 0))
    return p.map(map) if map else p

def stone_house(rng, w, h, dp, batter=.12, quoin=(.55, .42), y0=0., sides='zxZX', d=1., gable=None, qmat=STONE, qstep=1, holes={}, **kw):
    """Vier Mauern um den Ursprung (Breite w in x, Tiefe dp in z), nach unten breiter, Ecksteine einzeln. gable=Höhe: Giebel vorn/hinten."""
    out = []
    def bat(P): k = 1 + batter * (1 - np.clip(P[:, 1] / h, 0, 1.3)) ; Q = P.copy(); Q[:, 0] *= 1 + (k - 1) / (w / 2); Q[:, 2] *= 1 + (k - 1) / (dp / 2); return Q
    for s, W, D, a in (('z', w, dp, 0), ('x', dp, w, 90), ('Z', w, dp, 180), ('X', dp, w, 270)):
        if s not in sides: continue
        M = mul(R('y', a), T(0, 0, D / 2)); H = h + (gable or 0) if s in 'zZ' and gable else h
        p = wall(rng, W, H, nu=2, nv=4 if H > h else 2, d=d, holes=holes.get(s, ()), **kw)
        if H > h:                                                               # Giebel zuschneiden
            def g(P):
                Q = P.copy(); t = np.clip((P[:, 1] - h) / gable, 0, 1); lim = (W / 2) * (1 - t); Q[:, 0] = np.clip(P[:, 0], -lim - .02, lim + .02); return Q
            p.map(g)
        out.append(p.at(M))
    if quoin:                                                                   # Ecksteine
        qs = []; n = max(1, round(h / quoin[1])); q = h / n
        for i in range(0, n, qstep):
            for cx in (-1, 1):
                for cz in (-1, 1):
                    L, B = quoin[0] * rng.uniform(.85, 1.15), quoin[0] * .62; 
                    if (i + (cx * cz > 0)) % 2: L, B = B, L
                    e = .05; qs.append(block(rng, (L, q - .03, B), qmat, T(cx * (w / 2 + e - L / 2), q * (i + .5), cz * (dp / 2 + e - B / 2)), r=.06, chips=2, chip=.1, skip='y-', d=d))
        out.append(Piece.join(qs))
    for p in out: p.map(bat); p.at(T(0, y0, 0))
    return out

def ring_map(Rad, H, batter=0., belly=0.):
    """Wickelt eine Fläche der Breite 2*pi*Rad um die y-Achse; x=0 zeigt nach +z."""
    def f(P):
        t = np.clip(P[:, 1] / H, 0, 1); r = Rad + batter * (1 - t) ** 2 + belly * np.sin(t * np.pi) + P[:, 2]; a = P[:, 0] / Rad
        return np.stack([np.sin(a) * r, P[:, 1], np.cos(a) * r], 1)
    return f

def round_tower(rng, Rad, H, batter=.25, sides=14, nv=3, y0=0., d=1., **kw):
    W = 2 * np.pi * Rad; kw = {**dict(ch=.45, bw=(.5, .9)), **kw}
    p = wall(rng, W, H, map=ring_map(Rad, H, batter), nu=sides, nv=nv, d=d, **kw); p.lp[0].wrap = True
    k = 1.0 / np.cos(np.pi / sides) ** .5                                        # Vieleck mittig um den Kreis
    for c in p.lp: c.V[:, [0, 2]] *= k
    return p.at(T(0, y0, 0))

def slab_ring(rng, Rad, h, over, y0, n=12, mat=STONE, sides=14, inner=.45, d=1.):
    """Gesims: Ring aus Bogensteinen, steht um over vor."""
    r1 = Rad + over; hp = []; W = 2 * np.pi * r1
    for i in range(n): hp.append(rbox((W / n - .025, h, inner + over), mat, rng, r=.05, res=.12, chips=2, chip=.1).at(T(W * (i + .5) / n - W / 2, h / 2, -(inner + over) / 2)).map(ring_map(r1, h)))
    a = np.linspace(0, 2 * np.pi, sides + 1); k = 1 / np.cos(np.pi / sides) ** .5
    def side(u, v): return np.stack([np.sin(u * 2 * np.pi) * r1 * k, v * h, np.cos(u * 2 * np.pi) * r1 * k], 1)
    lp = lsurf(side, sides, 1, W, h, d=d); lp[0].wrap = True
    for y, f in ((h, 1), (0, -1)):
        ri = Rad - inner if f > 0 else Rad * .97
        V = np.concatenate([np.stack([np.sin(a) * q, np.full_like(a, y), np.cos(a) * q], 1) for q in (r1 * k, ri)]); m = sides + 1; i = np.arange(sides)
        F = q2t(np.stack([i, i + 1, i + 1 + m, i + m], 1)); lp.append(Chart(V, F if f > 0 else F[:, ::-1], V[:, [0, 2]] * [1, -1], d * (1 if f > 0 else .4)))
    return Piece(hp, lp, .07).at(T(0, y0, 0))

def floor_disc(rng, Rad, y, mat=STONE, n=10, cell=.55, gap=.02, d=1.):
    """Steinplattenboden im Kreis."""
    hp = []; m = int(np.ceil(Rad / cell)) + 1
    for i in range(-m, m + 1):
        for j in range(-m, m + 1):
            x, z = (i + .5 * (j % 2)) * cell * 1.3, j * cell
            if np.hypot(x, z) < Rad + cell * .5: hp.append(rbox((cell * 1.3 - gap, .12, cell - gap), mat, rng, r=.03, res=.14, chips=1).at(mul(T(x, y - .06 + rng.normal(0, .008), z), R('y', rng.normal(0, 1)))))
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([np.sin(a) * Rad, np.full(n, y), np.cos(a) * Rad], 1)
    return Piece(hp, [Chart(V, [[0, i, i + 1] for i in range(1, n - 1)], V[:, [0, 2]] * [1, -1], d)], .06)

def flags_floor(rng, w, dp, y, mat=STONE, cell=(.8, .6), d=1.):
    hp = []; nz = max(1, round(dp / cell[1])); cz = dp / nz
    for j in range(nz):
        x = -w / 2; 
        while x < w / 2 - .05:
            L = min(rng.uniform(.7, 1.3) * cell[0], w / 2 - x); L = w / 2 - x if w / 2 - x - L < .25 else L
            hp.append(rbox((L - .02, .12, cz - .02), mat, rng, r=.03, res=.14, chips=1).at(mul(T(x + L / 2, y - .06 + rng.normal(0, .01), -dp / 2 + (j + .5) * cz), R('x', rng.normal(0, .7))))); x += L
    return Piece(hp, [c for c in [lbox((w, .1, dp), 'x+ x- z+ z- y-', d=d)[0].map(lambda P: P + [0, y - .05, 0])]], .06)

def merlons_line(rng, a, b, y, size=(.55, .6, .38), gap=.45, mat=STONE, cap=True, d=1.):
    """Zinnen von a(x,z) nach b(x,z)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, int((L + gap) / (size[0] + gap))); step = L / n; dr = (b - a) / L; yaw = np.degrees(np.arctan2(-dr[1], dr[0])); out = []
    for i in range(n):
        p = a + dr * step * (i + .5); out.append(merlon(rng, size, mat, d=d).at(T(p[0], y, p[1]), R('y', yaw + rng.normal(0, 1.5))))
    return Piece.join(out)

def merlon(rng, size=(.55, .6, .38), mat=STONE, d=1.):
    s = (size[0] * rng.uniform(.93, 1.07), size[1] * rng.uniform(.9, 1.08), size[2])
    return block(rng, s, mat, T(0, s[1] / 2, 0), skip='y-', r=.055, chips=3, chip=.13, taper=(.92, .9), d=d)

def merlons_ring(rng, Rad, y, n=8, size=(.55, .55, .36), mat=STONE, d=1., skip=()):
    return Piece.join([merlon(rng, size, mat, d=d).at(R('y', 360 / n * (i + .5)), T(0, y, Rad - size[2] / 2)) for i in range(n) if i not in skip])

def corbels_ring(rng, Rad, y, n=12, size=(.2, .34, .3), mat=STONE):
    return Piece.join([block(rng, size, mat, mul(R('y', 360 / n * (i + .5)), T(0, y, Rad + size[2] / 2 - .06)), skip='y+ z-', r=.04, taper=(1, 1.0), d=.6) for i in range(n)])

def arch_soup(rng, w, h, ring=.36, depth=.3, n=9, point=0., mat=STONE):
    """Bogensteine über einer Öffnung (Breite w, Kämpferhöhe h). point>0 = Spitzbogen."""
    out = []
    for i in range(n):
        a0, a1 = np.pi * i / n, np.pi * (i + 1) / n; am = (a0 + a1) / 2; rm = w / 2 + ring / 2; L = (a1 - a0) * (w / 2 + ring) * .98
        key = i == n // 2; rr = ring * (1.25 if key else 1)
        b = rbox((L - .02, rr, depth + (.05 if key else 0)), mat, rng, r=.035, res=.1, chips=2, chip=.07)
        def tp(P): k = (w / 2 + (P[:, 1] + rr / 2)) / (w / 2 + ring); Q = P.copy(); Q[:, 0] *= k; return Q
        b.map(tp).at(mul(R('z', np.degrees(am) - 90), T(0, w / 2 + rr / 2, 0)))
        out.append(b)
    s = Soup.join(out)
    if point: s.map(lambda P: P * [1, 1, 1] + np.stack([0 * P[:, 0], np.maximum(P[:, 1], 0) * point * (1 - np.abs(P[:, 0]) / (w / 2 + ring)), 0 * P[:, 0]], 1))
    return s.at(T(0, h, 0))

def arch_door(rng, w, h, ring=.36, depth=.3, point=.35, fill='wood', studs=True, n=9, d=1.):
    """Tor mit Bogen. Rückwand bei z=0, Rahmen steht um depth vor. fill: wood | iron | portcullis | dark"""
    hp = [arch_soup(rng, w, h, ring, depth, n, point).at(T(0, 0, depth / 2))]; ph = max(1, round(h / .5))
    for s in (-1, 1):
        for i in range(ph):
            ww = ring * (1.2 if i % 2 else 1.0); hp.append(rbox((ww, h / ph - .02, depth), STONE, rng, r=.04, res=.1, chips=2, chip=.08).at(T(s * (w / 2 + ww / 2), h / ph * (i + .5), depth / 2)))
    top = lambda x: h + np.sqrt(np.maximum((w / 2) ** 2 - x ** 2, 0)) * (1 + point * (1 - np.abs(x) / (w / 2 + ring)))
    hh = h + w / 2 * (1 + point); z = .06
    if fill == 'wood':
        k = plank_panel(rng, w, hh, .08, .25).hp.at(T(0, 0, z)); hp.append(k)
        for y in (h * .28, h * .95): hp.append(plate(rng, w * .98, .17, .04, riv=(6, 1)).hp.at(T(0, y, z + .06)))
        hp.append(ring_soup(rng, .13, .024).at(T(w * .22, h * .62, z + .1)))
    elif fill == 'iron':
        for sx in (-1, 1):
            for j in range(4): hp.append(plate(rng, w / 2 - .03, hh / 4 - .02, .07, riv=(3, 2), chips=1).hp.at(T(sx * w / 4, hh / 4 * (j + .5), z)))
        for y in (h * .3, h): hp.append(plate(rng, w * .99, .2, .05, riv=(8, 1)).hp.at(T(0, y, z + .06)))
    elif fill == 'portcullis':
        hp.append(rbox((w, hh, .05), VOID, rng, res=.5, amp=0, chips=0).at(T(0, hh / 2, .01)))
        m = max(3, round(w / .3))
        for i in range(m): hp.append(rbox((.1, hh, .08), IRON, rng, r=.02, res=.12, amp=.012, chips=1).at(T(-w / 2 + w * (i + .5) / m, hh / 2, z + .04)))
        for j in range(int(hh / .32)): hp.append(rbox((w, .09, .06), IRON, rng, r=.02, res=.12, amp=.01, chips=1).at(T(0, .25 + j * .32, z + .1)))
    else: hp.append(rbox((w, hh, .05), VOID, rng, res=.5, amp=0, chips=0).at(T(0, hh / 2, .02)))
    # Spielmodell: Rahmen als gebogenes Band mit Innenlaibung + Füllung
    na = 8; ang = np.linspace(0, np.pi, na + 1); r1 = w / 2 + ring
    def pt(r, x_only=False): x = np.cos(ang) * r; y = np.sin(ang) * r; y = y * (1 + 0) + np.maximum(y, 0) * point * (1 - np.abs(x) / (w / 2 + ring)); return np.stack([x, y + h], 1)
    O = np.concatenate([[[r1, 0]], pt(r1), [[-r1, 0]]]); I = np.concatenate([[[w / 2, 0]], pt(w / 2), [[-w / 2, 0]]]); m = len(O); i = np.arange(m - 1)
    fr = np.concatenate([np.c_[O, np.full(m, depth)], np.c_[I, np.full(m, depth)]]); Ff = q2t(np.stack([i, i + 1, i + 1 + m, i + m], 1))
    lp = [Chart(fr, Ff, fr[:, :2], d)]
    for C, f in ((O, 1), (I, -1)):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; V = np.concatenate([np.c_[C, np.zeros(m)], np.c_[C, np.full(m, depth)]]); F = q2t(np.stack([i, i + 1, i + 1 + m, i + m], 1))
        lp.append(Chart(V, F if f > 0 else F[:, ::-1], np.stack([np.r_[l, l], V[:, 2]], 1), d * .8))
    V = np.c_[I, np.full(m, z + .05)]; c = np.array([[0, h * .5, z + .05]]); V = np.concatenate([V, c]); F = np.array([[k, k + 1, m] for k in range(m - 1)] + [[m - 1, 0, m]])
    lp.append(Chart(V, F, V[:, :2], d)); return Piece(hp, lp, .09)

def window(rng, w=.45, h=.7, ring=.17, depth=.14, d=1., lit=False):
    """Kleines Rundbogenfenster, Rückwand bei z=0, Unterkante y=0."""
    hp = [arch_soup(rng, w, h - w / 2, ring, depth, 5).at(T(0, 0, depth / 2))]
    for s in (-1, 1): hp.append(rbox((ring, h - w / 2, depth), STONE, rng, r=.03, res=.1, chips=1).at(T(s * (w + ring) / 2, (h - w / 2) / 2, depth / 2)))
    hp.append(rbox((w + ring * 2.6, .13, depth + .1), STONE, rng, r=.03, res=.1, chips=2).at(T(0, -.05, depth / 2 + .03)))
    hp.append(rbox((w, h, .02), GLOW if lit else VOID, rng, res=.5, amp=0, chips=0).set(aux=.35).at(T(0, h / 2, .02)))
    for x in (-w * .17, w * .17): hp.append(rbox((.035, h, .035), IRON, rng, r=.01, res=.3, chips=0).at(T(x, h / 2, .06)))
    W = w + 2 * ring; H = h + ring + .1; lp = []
    a = np.linspace(0, np.pi, 5); C = np.concatenate([[[W / 2, -.1]], np.stack([np.cos(a) * W / 2, np.sin(a) * W / 2 + h - w / 2], 1), [[-W / 2, -.1]]]); m = len(C); i = np.arange(m - 1)
    V = np.concatenate([np.c_[C, np.zeros(m)], np.c_[C, np.full(m, depth)]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    lp.append(Chart(V, q2t(np.stack([i, i + 1, i + 1 + m, i + m], 1)), np.stack([np.r_[l, l], V[:, 2]], 1), d * .7))
    V = np.c_[C, np.full(m, depth)]; lp.append(Chart(V, [[0, k, k + 1] for k in range(1, m - 1)], C, d)); return Piece(hp, lp, .16)

# ---------------------------------------------------------------- Dach
def tile_rows(rng, xl, xr, L, tw=.42, tl=.62, step=.4, th=.06, mat=TILE, mask=1., miss=.008, sag=0., lift=1.):
    """Ziegelreihen in der Ebene (x, y = hangaufwärts 0..L, z = außen). xl(t), xr(t): Ränder bei t=0..1."""
    hp = []; n = max(2, round(L / step)); st = L / n
    for i in range(n):
        y = i * st; a, b = xl((y + st * .5) / L), xr((y + st * .5) / L); W = b - a
        if W < .12: continue
        m = max(1, round(W / tw)); e = np.linspace(a, b, m + 1); jit = rng.uniform(-.05, .05, m + 1) * tw; jit[[0, -1]] = 0; e = e + jit
        if i % 2 and m > 1: e = np.r_[a, (e[:-1] + e[1:]) / 2, b]
        for x0, x1 in zip(e[:-1], e[1:]):
            if rng.random() < miss: continue
            l = tl * st / step * rng.uniform(.95, 1.1); t = rbox((x1 - x0 - .014, l, th), mat, rng, r=.02, res=.12, amp=.012, nscale=.25, chips=1.6, chip=.09, mask=mask)
            t.map(lambda P: P * [1, 1, 1] + np.stack([0 * P[:, 0], 0 * P[:, 0], .02 * np.cos(P[:, 0] / (x1 - x0) * np.pi)], 1))
            tilt = np.degrees(np.arctan2(th * 1.15, st)) * .8
            hp.append(t.at(mul(T((x0 + x1) / 2, y - .05 + l / 2 + rng.uniform(-.03, .03), th * .9), R('x', -tilt - rng.exponential(1.0) * lift), R('z', rng.normal(0, 1.3)))))
    return hp

def ltile_rows(xl, xr, L, n, th=.1, nu=1, d=1., wrapfn=None):
    """Spielmodell des Daches: Stufen je Ziegelreihe (gibt dem Rand die Zacken)."""
    ys = np.linspace(0, L, n + 1); V, UV, F = [], [], []
    for i in range(n):
        for k, (y, z) in enumerate(((ys[i] - (.05 if i == 0 else .03), 0. if i else -.06), (ys[i] - (.05 if i == 0 else .03), th), (ys[i + 1] - .03, .045))):
            a, b = xl(max(y, 0) / L), xr(max(y, 0) / L); x = np.linspace(a, b, nu + 1); V.append(np.c_[x, np.full(nu + 1, y), np.full(nu + 1, z)]); UV.append(np.c_[x, np.full(nu + 1, ys[i] + i * th + (0 if k == 0 else th if k == 1 else th + ys[i + 1] - ys[i]))])
        o = i * 3 * (nu + 1)
        for r in (0, 1):
            for j in range(nu): k = o + r * (nu + 1) + j; F += [[k, k + 1, k + nu + 2], [k, k + nu + 2, k + nu + 1]]
    c = Chart(np.concatenate(V), np.array(F), np.concatenate(UV), d); c.steps = True; return c

def roof_plane(rng, W0, W1, L, step=.42, lrows=None, nu=1, d=1., mask=1., shear=0., miss=.008, mat=TILE, **kw):
    """Dachfläche: Traufe bei y=0 (Breite W0), oben y=L (Breite W1), außen +z."""
    xl = lambda t: -(W0 + (W1 - W0) * t) / 2 + shear * t; xr = lambda t: (W0 + (W1 - W0) * t) / 2 + shear * t
    hp = tile_rows(rng, xl, xr, L, step=step, mask=mask, miss=miss, mat=mat, **kw); n = lrows or max(2, round(L / step))
    V, F, u, v = grid(lambda u, v: np.stack([(xl(v) + (xr(v) - xl(v)) * u), v * L, np.full_like(u, .0)], 1), 8, 8); hp.append(Soup(V, F, WOOD, rnd=.1, aux=-.5))
    return Piece(hp, [ltile_rows(xl, xr, L, n, nu=nu, d=d)], .1)

def gable_roof(rng, w, dp, rise, over=.45, y=0., sag=.07, step=.42, lrows=None, ridge=True, d=1., mask=1., barge=True, miss=.008):
    """Satteldach, First entlang z, Mitte (0,y,0) = Wandkrone. w = Hausbreite."""
    sl = np.arctan2(rise, w / 2); L = (w / 2) / np.cos(sl) + over; D = dp + over * 1.6; out = []
    ey = y - np.sin(sl) * over; ex = w / 2 + np.cos(sl) * over
    def sagf(P): Q = P.copy(); Q[:, 1] -= sag * (1 - (P[:, 2] / (D / 2)) ** 2) * np.clip((P[:, 1] - ey) / rise, 0, 1); return Q
    for s in (1, -1):
        M = mul(T(s * ex, ey, 0), R('y', 90 * s), R('x', np.degrees(sl) - 90))
        out.append(roof_plane(rng, D, D, L, step, lrows, nu=2, d=d, mask=mask, miss=miss).at(M))
    if ridge:
        n = max(3, round(D / .55)); q = [];
        for i in range(n):
            z = -D / 2 + D * (i + .5) / n; q.append(rbox((.42, .16, D / n + .06), STONE, rng, r=.05, res=.12, chips=2, chip=.09).at(mul(T(0, y + rise + .13 + rng.normal(0, .012), z), R('x', 2))))
        out.append(Piece(q, [c for c in lbox((.42, .2, D + .04), 'y-', taper=(.75, 1), d=d)], .08)); 
        for c in out[-1].lp: c.V[:, 1] += y + rise + .13
        # Mittelstück fürs Durchhängen
    if barge:
        for z in (D / 2 - .02, -D / 2 + .02):
            for s in (1, -1): out.append(beam(rng, (s * (ex - .02), ey - .1, z), (s * .02, y + rise - .1, z), .14, .26, up=(0, 0, 1), d=.8))
    for p in out: p.map(sagf)
    return out

def pyramid_roof(rng, w, rise, y=0., over=.35, flare=.25, step=.4, sides=4, lrows=None, d=1., mask=1., cap=True, miss=.006, th=.1, yaw=None):
    """Zeltdach mit sides Seiten (4 = Turm eckig, 8 = rund), leicht geschweift."""
    r = w / 2 + over; ha = np.pi / sides; W0 = 2 * r * np.tan(ha); L = np.hypot(r, rise); out = []
    def curve(P):                                                               # P: x, y=Hang 0..L, z=außen -> geschweift
        t = np.clip(P[:, 1] / L, -.1, 1); rr = r * (1 - t) ; yy = rise * (t - flare * t * (1 - t) * (1 if flare else 0)); dn = P[:, 2]
        n = np.array([rise, r]); n = n / np.linalg.norm(n); return np.stack([P[:, 0], yy + dn * n[1], rr + dn * n[0]], 1)
    for i in range(sides):
        p = roof_plane(rng, W0, .06, L, step, lrows, nu=1, d=d, mask=mask, miss=miss).map(curve).at(R('y', 360 / sides * i)); out.append(p)
    # Gratleisten
    g = []; hr = r / np.cos(ha)
    for i in range(sides):
        t = np.linspace(0, 1, 6); path = np.stack([0 * t, rise * (t - flare * t * (1 - t)) + .07, hr * (1 - t) + .05], 1)
        g.append(Piece(sweep(path, np.linspace(.085, .06, 6), IRON, rng, na=8, amp=.012, nl=24), lsweep(path[[0, 2, 5]] if sides < 6 else path[[0, 3, 5]], [.085, .07, .06], 4, d=.7), .07).at(R('y', 360 / sides * (i + .5))))
    out.append(Piece.join(g))
    if cap: out.append(Piece([rbox((.34, .3, .34), IRON, rng, r=.08, chips=0).at(T(0, rise + .05, 0)), rbox((.16, .4, .16), GOLD, rng, r=.06, chips=0).at(T(0, rise + .3, 0))], [c.map(lambda P: P + [0, rise + .18, 0]) for c in lbox((.32, .6, .32), 'y-', taper=(.4, .4))], .09))
    for p in out: p.at(T(0, y, 0))
    if yaw:
        for p in out: p.at(R('y', yaw))
    return out

# ---------------------------------------------------------------- Holz, Pfähle, Seil, Kette
def log(rng, a, b, r=.16, r2=None, mat=WOOD, na=6, bend=.0, tip=0., cap=True, base=False, bark=.022, d=1., tipn=5, mask=0., nmid=2, amp=.03):
    """Rundstamm von a nach b, optional angespitzt."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); r2 = r2 or r * .85; m = (a + b) / 2 + rng.normal(0, 1, 3) * bend * L * .5
    path = [a, m, b]; rad = [r, (r + r2) / 2, r2]
    return Piece(sweep(path, rad, mat, rng, na=18, bark=bark, amp=amp, tip=tip, tipn=tipn, mask=mask), lsweep(path, rad, na, tip=tip, cap=cap and not tip, base=base, d=d), .06)

def stake(rng, a, b, r=.17, band=True, na=6, irontip=False, d=1., bend=.03, tip=None):
    """Angespitzter Pfahl mit Eisenband."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); tip = tip or min(L * .3, r * 4.2); out = [log(rng, a, b, r, r * .92, na=na, tip=tip, d=d, bend=bend)]
    dr = (b - a) / L
    if band:
        c = a + dr * (L - tip - rng.uniform(.18, .32)); out.append(band_ring(rng, c, dr, r * 1.05, rng.uniform(.16, .26)))
    if irontip:
        c = a + dr * (L - tip * 1.02); out.append(Piece(sweep([c, c + dr * tip * 1.12], [r * 1.05, r * .4], IRON, rng, na=16, bark=0, amp=.008, tip=tip * .98, tipn=4), lsweep([c, c + dr * tip * 1.12], [r * 1.05, r], 5, tip=tip * .98), .05))
    return out

def band_ring(rng, c, axis, r, w=.2, mat=IRON, na=7, riv=5, t=.035):
    c, ax = np.array(c, float), np.array(axis, float); M = frame(c - ax * w / 2, c + ax * w / 2); n = 28; hp = []
    W = 2 * np.pi * (r + t); b = rbox((W, w, t * 1.6), mat, rng, r=.012, res=.06, amp=.012, nscale=.2, chips=2, chip=.04).at(T(0, w / 2, 0)); b.map(ring_map(r + t, w)); hp.append(b)
    hp += [q.at(R('y', 360 / riv * i)) for i in range(riv) for q in rivets(rng, [(0, w / 2, r + t * 1.8)], r=.032, mat=mat)]
    p = Piece(hp, lsweep([(0, 0, 0), (0, w, 0)], r + t * 1.5, na, d=1.), .06)
    return p.at(M)

def rope_wrap(rng, c, axis, r, w=.2, turns=4, na=6, t=.03, d=.8):
    c, ax = np.array(c, float), np.array(axis, float); M = frame(c - ax * w / 2, c + ax * w / 2); hp = []
    for i in range(turns):
        a = np.linspace(0, 2 * np.pi, 17); y = w * (i + .5) / turns + rng.normal(0, .006); k = r + t * rng.uniform(.6, 1.1); tl = rng.normal(0, .1)
        hp.append(sweep(np.stack([np.cos(a) * k, y + np.sin(a + i) * tl * w, np.sin(a) * k], 1), w / turns * .58, ROPE, rng, na=8, nl=48, amp=.004, caps=False))
    return Piece(hp, lsweep([(0, 0, 0), (0, w, 0)], r + t * 1.3, na, d=d), .06).at(M)

def ring_soup(rng, R0=.14, r=.028, mat=IRON):
    a = np.linspace(0, 2 * np.pi, 25); return sweep(np.stack([np.sin(a) * R0, np.cos(a) * R0, 0 * a], 1), r, mat, rng, na=8, nl=32, amp=.004, caps=False)

def chain(rng, pts, link=.26, r=.035, mat=IRON, lp_every=1, d=.7):
    """Kette durch die Punkte (geglättet)."""
    from scipy.interpolate import PchipInterpolator
    pts = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; n = max(2, int(s[-1] / (link * .74))); t = (np.arange(n) + .5) / n * s[-1]; f = PchipInterpolator(s, pts); C = f(t); D = f(np.minimum(t + .02, s[-1])) - f(np.maximum(t - .02, 0)); hp, lp = [], []
    a = np.linspace(0, 2 * np.pi, 19); al = np.linspace(0, 2 * np.pi, 7)
    for i in range(n):
        M = frame(C[i], C[i] + D[i]) @ R('y', 90 * (i % 2) + rng.normal(0, 8)); g = lambda q: np.stack([np.cos(q) * link * .3, np.sin(q) * link * .5, 0 * q], 1)
        hp.append(sweep(g(a), r, mat, rng, na=8, nl=26, amp=.005, caps=False, up=(0, 0, 1)).at(M))
        c = lsweep(g(al), r * 1.1, 3, d=d, up=(0, 0, 1)); lp += [x.map(lambda P: ap(M, P)) for x in c]
    return Piece(hp, lp, .05)

def tusk(rng, path, r0=.5, na=9, nmid=9, mat=BONE, d=1., rings=.012, tipr=.03, prof=(1, .97, .85, .62, .3)):
    """Hauer/Stoßzahn entlang path (5 Punkte)."""
    path = np.array(path, float); rad = np.r_[np.interp(np.linspace(0, 1, len(path) - 1), np.linspace(0, 1, len(prof)), prof) * r0, tipr]
    return Piece(sweep(path, rad, mat, rng, na=36, nl=90, amp=.022, bark=.02, rings=rings), lsweep(path, rad, na, nmid=nmid, cap=False, d=d), .09)

# ---------------------------------------------------------------- Tuch, Fell
def rag(rng, fn, W, H, nu=6, nv=6, mat=HIDE, mask=0., tear=.35, fold=.05, fray=7, d=1., hu=48, hv=48, thick=.03, two=True, sides=False):
    """Fell/Tuch auf fn(u,v,off)->(n,3) (off = Abstand nach außen). Unterkante (v=0) zerrissen um tear Meter."""
    ph = rng.random(6) * 20; k_ = np.arange(nu + 1) / nu; k_[1:-1] += rng.uniform(-.38, .38, nu - 1) / nu                      # unregelmäßige Risse: Stützstellen gelten für beide Modelle
    tv = rng.uniform(.0, .55, nu + 1) + .5 * (np.arange(nu + 1) % 2) * rng.uniform(.4, 1.1, nu + 1); fine = rng.uniform(0, 1, 97)
    warp_u = lambda u: np.interp(u, np.linspace(0, 1, nu + 1), k_)
    def low(u, hi=False): return tear / H * (np.interp(u, k_, tv) + (.09 * np.interp(u, np.linspace(0, 1, 97), fine) if hi else .02))
    def side(v, k): return (fbm(np.stack([v * H + ph[2 + k], 0 * v, 0 * v], 1), .6, 5, False) * .5 + .5) * tear / W * .5 * (1 if sides else 0)
    def uv(u, v, hi=False): u = warp_u(u); l = low(u, hi); v2 = l + (1 - l) * v; return side(v, 0) + u * (1 - side(v, 0) - side(v, 1)), v2
    def folds(u, v): q = np.stack([u * W + ph[3], v * H * .25, 0 * u + ph[4]], 1); return fold * fbm(q, .75, 1, False) * (.4 + 1.1 * (1 - v))
    def H_(u, v):
        a, b = uv(u, v, True); f = folds(a, b); q = np.stack([a * W + ph[3], b * H, 0 * a + ph[4]], 1)
        return fn(a, b, f + .012 * fbm(q, .3, 2) * (3 if mat == HIDE else 1))
    def L_(u, v): a, b = uv(u, v); return fn(a, b, folds(a, b))
    V, F, u, v = grid(H_, max(1, hu // nu) * nu, hv); a, b = uv(u, v, True); lc = np.stack([a * W, b * H, 0 * a], 1) + rng.random(3) * 40
    e = np.maximum(np.exp(-(1 - v) * H / .06), np.exp(-v * H / .1)); e = np.maximum(e, np.exp(-np.minimum(u, 1 - u) * W / .07))
    f0 = folds(a, b) / max(fold, 1e-6)
    s1 = Soup(V, F, mat, lc=lc, rnd=rng.random(), edge=e * .7, aux=f0 * .5, mask=mask); hp = [s1]
    V, F, u, v = grid(L_, nu, nv); a, b = uv(u, v); c = Chart(V, F, np.stack([a * W, b * H], 1), d); lp = [c]
    o_ = (fn(np.array([.5]), np.array([.5]), np.array([.1])) - fn(np.array([.5]), np.array([.5]), np.array([0.])))[0]        # Vorderseite zeigt immer nach außen
    for m_ in (s1, c):
        t_ = m_.V[m_.F]
        if np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]).sum(0) @ o_ < 0: m_.F = m_.F[:, ::-1].copy()
    F = c.F
    if two: c2 = Chart(V.copy(), F[:, ::-1].copy(), c.UV.copy(), d); c2.share = c; lp.append(c2)
    return Piece(hp, lp, .08)

# ---------------------------------------------------------------- Fels
def rock(rng, size, mat=ROCK, cuts=16, lod=1, d=1., rough=.03, flat=True, cutb=True, sub=5):
    """Kantiger Felsbrocken, Unterseite bei y=0 (teilweise im Boden)."""
    N = rng.normal(0, 1, (cuts, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); D = rng.uniform(.58, .95, cuts); off = rng.random(3) * 40; size = np.array(size, float)
    def shape(n, hi):
        V, F = ico(n); k = 1. / np.maximum((V @ N.T) / D[None], 1e-3); k2 = np.sort(np.where(V @ N.T > 0, k, 9), 1); rr = np.minimum(k2[:, 0], 1.05); e = np.exp(-(np.minimum(k2[:, 1], 1.05) - rr) / .03)
        P = V * rr[:, None]
        if hi: P = P * (1 + (rough * fbm(P * size + off, .5, 1) + rough * .6 * fbm(P * size + off, 1.3, 2, False)) - .02 * e)[:, None]
        P = P * size / 2; return P, F, e
    P, F, e = shape(sub, True); hp = Soup(P, F, mat, lc=P + off, rnd=rng.random(), edge=e)
    V, F, _ = shape(lod, False); c = lauto(V, F, None, d=d); keep = V[F][:, :, 1].max(1) > -size[1] * .28; c.F = F[keep]
    return Piece(hp, [c], max(.08, size.max() * .09)).at(T(0, size[1] * .22, 0))

def rock_pile(rng, pts, mat=ROCK, lod=1, d=1.):
    """pts = [(x,z,größe)]"""
    out = []
    for x, z, s in pts:
        out.append(rock(rng, (s * rng.uniform(.85, 1.3), s * rng.uniform(.7, 1.05), s * rng.uniform(.8, 1.2)), mat, lod=lod if s > .8 else min(lod, 1), d=d, sub=5 if s > .8 else 4).at(T(x, 0, z), R('y', rng.uniform(0, 360)), R('x', rng.normal(0, 8))))
    return out

def paving(rng, R0, inner=None, mat=ROCK, n=60, size=(.5, 1.0), y=.05, th=.2, gate=None, d=.8, sect=None):
    """Lose Trittsteine rund ums Haus: einzelne unregelmäßige Platten. inner(x,z)->True wo keine liegen sollen."""
    P = []; out = []; k = 0
    while len(P) < n and k < n * 60:
        k += 1; a = rng.random() * 2 * np.pi; r = R0 * np.sqrt(rng.random()); x, z = np.sin(a) * r, np.cos(a) * r; s = rng.uniform(*size)
        if inner and inner(x, z): continue
        if sect and not sect(x, z): continue
        if any((x - q[0]) ** 2 + (z - q[1]) ** 2 < ((s + q[2]) * .47) ** 2 for q in P): continue
        P.append((x, z, s))
    for x, z, s in P:
        q = rock(rng, (s * 1.08, th, s * .95), mat, cuts=9, lod=1, d=d, rough=.015, sub=4)
        q.lp = lowdisc(q, s, th); q.ext = .09; out.append(q.at(T(x, y - th * .22 - th * .25, z), R('y', rng.uniform(0, 360)), R('x', rng.normal(0, 2))))
    return out
def lowdisc(q, s, th):
    """Platte als flaches Siebeneck aus der Silhouette des Hochmodells."""
    V = q.hp.V; n = 7; a = np.linspace(0, 2 * np.pi, n, endpoint=False); top = np.quantile(V[:, 1], .93); D = np.stack([np.sin(a), np.cos(a)], 1); r = (V[:, [0, 2]] @ D.T).max(0) * .97
    T_ = np.c_[D[:, 0] * r * .9, np.full(n, top), D[:, 1] * r * .9]; B = np.c_[D[:, 0] * r, np.full(n, top - th * .55), D[:, 1] * r]; i = np.arange(n); j = (i + 1) % n
    Vv = np.concatenate([T_, B]); F = np.concatenate([np.array([[0, k, k + 1] for k in range(1, n - 1)]), q2t(np.stack([n + i, n + j, j, i], 1))])
    uv = Vv[:, [0, 2]] * [1, -1]; uv[n:] *= 1 + th * .5 / s
    return [Chart(Vv, F, uv, .8)]

# ---------------------------------------------------------------- Gedrehtes (Kanone, Feuerschale)
def lathe(rng, prof, mat, na=28, nl=8, d=1., amp=.008, edge=None, ln=None, M=None, rnd=None):
    """Drehkörper um y. prof = [(r,y)...] von unten nach oben, Außenseite."""
    prof = np.array(prof, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; t = np.unique(np.r_[np.linspace(0, s[-1], 70), s, s + .015, s - .015].clip(0, s[-1]))
    r = np.interp(t, s, prof[:, 0]); y = np.interp(t, s, prof[:, 1]); a = np.linspace(0, 2 * np.pi, na, endpoint=False); A, I = np.meshgrid(a, np.arange(len(t))); P = np.stack([np.sin(A) * r[I], y[I], np.cos(A) * r[I]], -1).reshape(-1, 3)
    off = rng.random(3) * 40; nn = P * [1, 0, 1]; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-6); P += nn * (amp * fbm(P + off, .25, 1))[:, None]
    k = np.arange(len(t) - 1)[:, None] * na + np.arange(na)[None]; k2 = np.arange(len(t) - 1)[:, None] * na + (np.arange(na)[None] + 1) % na; F = q2t(np.stack([k.ravel(), k2.ravel(), (k2 + na).ravel(), (k + na).ravel()], 1))
    dk = np.abs(np.gradient(np.arctan2(np.gradient(y, t), np.gradient(r, t)))); e = np.clip(dk * 2, 0, 1)[I].ravel()
    hp = Soup(P, F, mat, lc=P + off, rnd=rng.random() if rnd is None else rnd, edge=e)
    al = np.linspace(0, 2 * np.pi, nl + 1); m = len(prof); V = np.concatenate([np.stack([np.sin(al) * q[0] * 1.03, np.full(nl + 1, q[1]), np.cos(al) * q[0] * 1.03], 1) for q in prof]); rm = prof[:, 0].max(); w = nl + 1
    UV = np.concatenate([np.stack([(al - np.pi) * (.35 * rm + .65 * q[0]), np.full(w, si)], 1) for q, si in zip(prof, s)]); k = (np.arange(m - 1)[:, None] * w + np.arange(nl)[None]).ravel(); F = q2t(np.stack([k, k + 1, k + w + 1, k + w], 1))
    p = Piece(hp, [Chart(V, F, UV, d)], .07); return p.at(M) if M is not None else p

def cannon(rng, L=2.0, r=.3, mat=IRON):
    """Kanonenrohr entlang +y, Bodenstück im Ursprung."""
    return lathe(rng, [(.02, -.12), (r * .5, -.1), (r * 1.05, .02), (r * 1.1, .25), (r * .98, .3), (r * .92, L * .5), (r * 1.02, L * .52), (r * 1.02, L * .58), (r * .85, L * .6), (r * .74, L * .9), (r * 1.0, L * .92), (r * 1.0, L), (r * .62, L), (r * .55, L - .25), (.01, L - .3)], mat, nl=9)

def fire_bowl(rng, r=.6, h=.5, mat=IRON, spikes=7):
    """Feuerschale mit Zacken und Glut, Unterkante y=0."""
    out = [lathe(rng, [(.08, 0), (r * .35, .04), (r * .8, h * .5), (r, h), (r * 1.06, h), (r * 1.06, h + .1), (r * .9, h + .1), (r * .85, h - .08), (.01, h - .05)], mat, nl=9)]
    g = [];
    for i in range(16): a = rng.random() * 6.28; q = r * .7 * np.sqrt(rng.random()); g.append(rbox((rng.uniform(.15, .3), .1, .12), GLOW, rng, r=.03, res=.1, chips=2).set(aux=rng.uniform(.5, 1)).at(mul(T(np.sin(a) * q, h - .02 + rng.uniform(0, .06), np.cos(a) * q), R('y', rng.uniform(0, 180)), R('z', rng.normal(0, 18)))))
    a = np.linspace(0, 2 * np.pi, 9)[:-1]; V = np.stack([np.sin(a) * r * .88, np.full(8, h + .04), np.cos(a) * r * .88], 1); out.append(Piece(g, [Chart(V, [[0, i, i + 1] for i in range(1, 7)], V[:, [0, 2]] * [1, -1])], .12))
    if spikes: out.append(Piece.join([Piece(sweep([(0, 0, 0), (0, .3, .05)], .07, mat, rng, na=10, tip=.28, tipn=4, amp=.006), lsweep([(0, 0, 0), (0, .3, .05)], .07, 3, tip=.29), .04).at(R('y', 360 / spikes * i), T(0, h + .06, r * .98)) for i in range(spikes)]))
    return out

# ---------------------------------------------------------------- Kleinkram
def crate(rng, s=.7):
    b = Piece([rbox((s * .94, s * .94, s * .94), WOOD, rng, res=.3, chips=0, grain=1)] + [rbox((s, .1, .1), WOOD, rng, r=.015, grain=0, res=.2).at(mul(R(ax, k * 90), T(0, a * s * .45, c * s * .45))) for ax in 'yz' for k in (0, 1) for a in (-1, 1) for c in (-1, 1)], lbox((s, s, s), 'y-', d=.8), .06); return b.at(T(0, s / 2, 0))
def barrel(rng, r=.3, h=.8):
    p = lathe(rng, [(r * .82, 0), (r * .97, h * .25), (r, h * .5), (r * .97, h * .75), (r * .82, h), (r * .74, h), (r * .74, h - .04), (.01, h - .04)], WOOD, nl=8, d=.8); P = p.hp.lc; p.hp.lc[:] = P[:, [1, 0, 2]]
    return Piece.join([p] + [Piece(band_ring(rng, (0, h * k, 0), (0, 1, 0), r * q, .07, t=.012, riv=2).hp, []) for k, q in ((.18, .96), (.82, .96))])

# ================================================================ Skulpturen aus Abstandsfeldern
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(P, c, r, M=None):
    q = P - c
    if M is not None: q = q @ M[:3, :3]
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / np.square(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(P, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; d = b - a; h = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def bx(P, c, h, r=.05, M=None):
    q = P - c
    if M is not None: q = q @ M[:3, :3]
    q = np.abs(q) - (np.array(h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def sculpt(f, lo, hi, step, mat, faces, rng, ext=.06, aux=None, d=1., mirror=False, matfn=None, rnd=None):
    """Abstandsfeld -> Hochmodell (Marching Cubes) und vereinfachtes Spielmodell mit faces Dreiecken."""
    from skimage.measure import marching_cubes
    lo, hi = np.array(lo, float), np.array(hi, float); ax = [np.arange(lo[k], hi[k], step) for k in range(3)]; D = np.empty([len(a) for a in ax], np.float32)
    G = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1)
    for i, x in enumerate(ax[0]): P = np.concatenate([np.full(G.shape[:-1] + (1,), x), G], -1); D[i] = f(P.reshape(-1, 3)).reshape(G.shape[:-1])
    V, F, _, _ = marching_cubes(D, 0); V = V * step + lo; F = F[:, ::-1] if ((V[F].mean(1) - V.mean(0)) * np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])).sum() < 0 else F
    hp = Soup(V, F, mat, lc=V + rng.random(3) * 40, rnd=rng.random() if rnd is None else rnd, aux=0 if aux is None else aux(V)); hp.curv = True
    if matfn: hp.mat[:] = matfn(V)
    return Piece(hp, [lauto(V.copy(), F.copy(), faces, d=d)], ext)
