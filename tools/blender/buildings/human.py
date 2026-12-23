"""Kasernen der Menschen: hell, gerade, gemauert. Stufe 1 Wachhaus, 2 Torburg, 3 Festung, Ruine."""
import numpy as np
from core import *
from parts import *

def falcon(rng, h=1.7, spread=0., faces=520, mat=STATUE):
    """Falkenstatue, Blick +z, Füße bei y=0. spread 0 = angelegt, 1 = erhobene Schwingen."""
    def f(P):
        X = P.copy(); X[:, 0] = np.abs(X[:, 0]); tilt = R('x', 14)
        d = ell(X, [0, .82, 0], [.33, .52, .31], tilt); d = smin(d, ell(X, [0, 1.02, .13], [.30, .34, .25], tilt), .12)
        y = P[:, 1]; d = d - .0045 * np.sin((y * 11 + .5 * np.sin(P[:, 0] * 38)) * 2 * np.pi) * sstep(.35, .5, y) * (1 - sstep(1.2, 1.35, y))    # Brustfedern
        d = smin(d, cap(X, (0, 1.2, .08), (0, 1.52, .14), .2, .17), .12)
        hd = ell(X, [0, 1.60, .17], [.185, .19, .25]); hd = smin(hd, ell(X, [.09, 1.68, .27], [.10, .045, .16], R('z', -22)), .03)      # Brauen
        hd = smax(hd, -ell(X, [.17, 1.615, .30], [.055, .045, .07]), .02)
        bk = smin(cap(X, (0, 1.60, .36), (0, 1.565, .52), .095, .07), cap(X, (0, 1.565, .52), (0, 1.43, .58), .07, .012), .03); hd = smin(hd, bk, .02); d = smin(d, hd, .05)
        d = smin(d, cap(X, (.17, .5, .05), (.19, .16, .10), .15, .075), .06)
        for a in (-.12, 0, .12): d = smin(d, cap(X, (.19, .09, .1), (.19 + a, .045, .34), .055, .03), .02)
        for a in (0, .1): d = smin(d, cap(X, (a, .55, -.22), (a * 1.3, -.02, -.5), .10, .05), .03)                                     # Schwanz
        # Schwinge aus einzelnen Federn, drei Lagen
        sh = np.array([.30, 1.22, -.02])
        for k in range(8):
            t = k / 7.; an = np.radians((-88 + 10 * t) * (1 - spread) + spread * (62 - 105 * t)); L = (1.05 - .25 * t) * (1 - spread) + spread * (1.25 - .55 * t)
            back = -.42 * (1 - spread) * (1 - .55 * t) - .28 * spread; dr = np.array([np.cos(an) * (.35 + .65 * spread), np.sin(an), back]); dr /= np.linalg.norm(dr)
            st = sh + np.array([.05 * spread * t, -.05 * t, .10 * t * (1 - spread) - .05 * t * spread]); mid = st + dr * L * .5; nrm = np.array([.9 * (1 - spread) + .15 * spread, .1, .25 + .75 * spread]); nrm -= (nrm @ dr) * dr; nrm /= np.linalg.norm(nrm); M = np.eye(4); M[:3, 1] = dr; M[:3, 2] = nrm; M[:3, 0] = np.cross(dr, nrm)
            d = np.minimum(d, ell(X, mid + nrm * (.012 * (k % 2)), [.12, L * .56, .045], M))
            L2 = L * .55; d = np.minimum(d, ell(X, st + dr * L2 * .5 + nrm * .045, [.11, L2 * .58, .045], M))
        d = smin(d, ell(X, sh + [.03, -.06, .02], [.15, .2, .17]), .05)
        return d
    k = h / 1.8; e = .6 + .95 * spread; return sculpt(f, (-e, -.06, -.85), (e, 2.55 if spread > .3 else 1.9, .75), .026, mat, faces, rng, ext=.05).at(S(k))

def pedestal(rng, w=1.0, h=.8, y=0.):
    out = [block(rng, (w * 1.18, h * .24, w * 1.18), M=T(0, y + h * .12, 0), skip='y-'), block(rng, (w * .92, h * .56, w * .92), M=T(0, y + h * .5, 0), skip='y- y+', chips=3), block(rng, (w * 1.12, h * .22, w * 1.12), M=T(0, y + h * .89, 0), chips=3, chip=.1)]
    return Piece.join(out)

def buttress(rng, h=2.2, w=.6, dp=.55):
    """Strebepfeiler an der Wand (Wand bei z=0)."""
    q = [block(rng, (w * (1.1 - .04 * i), h / 4 - .02, dp * (1.25 - .16 * i)), M=T(0, h / 4 * (i + .5), dp * (1.25 - .16 * i) / 2 - .05), skip='y- z-', chips=2) for i in range(4)]
    q.append(block(rng, (w * 1.08, .16, dp * .95), M=mul(T(0, h + .08, dp * .30), R('x', 28)), skip='y- z-')); return Piece.join(q)

def footing(rng, pts):
    """Dunkler Felssockel an den Ecken wie im Konzept. pts [(x,z,groesse)]"""
    return rock_pile(rng, pts, ROCK)

def steps(rng, w, z, n=3, rise=.17, run=.34):
    return Piece.join([block(rng, (w + (n - i) * .22, rise, run * (n - i) + .1), M=T(0, rise * (i + .5), z + run * (n - i) / 2), skip='y- z-', chips=3, chip=.1) for i in range(n)])

def weapon_rack(rng):
    out = [beam(rng, (-.7, 0, 0), (-.7, 1.15, 0), .1), beam(rng, (.7, 0, 0), (.7, 1.15, 0), .1), beam(rng, (-.8, .95, 0), (.8, .95, 0), .1, up=(0, 0, 1)), beam(rng, (-.8, .35, .05), (.8, .35, .05), .08, up=(0, 0, 1))]
    for x in (-.45, -.1, .3): out.append(Piece([sweep([(x, 0, .22), (x + .03, 1.9, -.06)], .028, WOOD, rng, na=8), rbox((.11, .38, .03), IRON, rng, r=.01, res=.05).map(lambda P: P * np.c_[1 - .85 * np.clip(P[:, 1] / .19, 0, 1), np.ones(len(P)), np.ones(len(P))]).at(mul(T(x + .03, 2.05, -.08), R('x', -8)))], lsweep([(x, 0, .22), (x + .03, 1.86, -.06)], .03, 3) + lsweep([(x + .03, 1.86, -.06), (x + .034, 2.25, -.1)], [.075, .01], 3), .05))
    return Piece.join(out)

def side_tower(rng, w, h, roof, batter=.3, mask=1.):
    """Eckiger Turm mit Holzgalerie und Zeltdach, Mitte im Ursprung."""
    out = stone_house(rng, w, h, w, batter=batter, quoin=(.6, .5), ch=.48)
    out += [block(rng, (w + .36, .26, w + .36), M=T(0, h + .08, 0), skip='y-', chips=4, chip=.12)]
    out.append(Piece.join([block(rng, (.24, .34, .3), M=mul(R('y', 90 * k), T(x, h - .2, w / 2 + .08)), skip='y+ z-', d=.6) for k in range(4) for x in (-w * .33, 0, w * .33)]))
    y = h + .21; e = w / 2 + .04
    for k in range(4): out.append(merlons_line(rng, *[(R('y', 90 * k) @ np.array([x, 0, e, 1]))[[0, 2]] for x in (-e, e)], y, size=(.5, .55, .32), gap=.32))
    ph = 1.35
    for x in (-1, 1):
        for z in (-1, 1): out.append(beam(rng, (x * w * .34, y - .05, z * w * .34), (x * w * .34, y + ph, z * w * .34), .22, ends=False))
    for k in range(4): out.append(beam(rng, *[(R('y', 90 * k) @ np.array([x, y + ph - .02, w * .36, 1]))[:3] for x in (-w * .5, w * .5)], .2, .24, up=(0, 0, 1)))
    out.append(Piece([rbox((w * .75, .1, w * .75), VOID, rng, res=.5, amp=0, chips=0).at(T(0, y + ph - .02, 0))], [c.map(lambda P: P + [0, y + ph - .05, 0]) for c in lbox((w * .75, .1, w * .75), 'x+ x- z+ z- y+', d=.4)]))
    out += pyramid_roof(rng, w, roof, y=y + ph + .05, over=.5, flare=.35); return out, y + ph + roof

def battlement_tower(rng, Rad, h, batter=.3, n=9, rocky=True, floor=True, sides=14):
    out = [round_tower(rng, Rad, h, batter=batter, sides=sides), corbels_ring(rng, Rad, h - .22, n=12), slab_ring(rng, Rad, .3, .26, h, n=12, sides=sides, inner=.5)]
    if floor: out.append(floor_disc(rng, Rad - .2, h + .22, n=10))
    out.append(merlons_ring(rng, Rad + .24, h + .28, n=n, size=(.62, .62, .36)))
    return out

def hall_windows(rng, x, y, zs, side, **k): return Piece.join([window(rng, **k).at(T(side * x, y, z), R('y', 90 * side)) for z in zs])

def build_1():
    A = Asset('Human_1', 11); r = A.rng; w, dp, h, rise = 4.9, 5.6, 3.1, 2.7
    A.add(stone_house(r, w, h, dp, batter=.22, gable=rise, ch=.5, bw=(.6, 1.15), quoin=(.72, .52)))
    A.add(gable_roof(r, w, dp, rise, over=.62, y=h, sag=.12, step=.44))
    A.add(arch_door(r, 1.35, 1.75, ring=.38, depth=.34, point=.42).at(T(0, .5, dp / 2 + .10)), steps(r, 1.9, dp / 2 + .1))
    # Rundfenster im Giebel
    A.add(Piece([Soup.join([rbox((.30, .26, .24), STONE, r, r=.04, res=.1).at(mul(R('z', 45 * i), T(0, .42, .1))) for i in range(8)]), rbox((.7, .7, .04), VOID, r, res=.5, chips=0)], lsweep([(0, 0, 0), (0, 0, .22)], .54, 8, cap=True), .24).at(T(0, h + 1.02, dp / 2 + .02)))
    A.add([buttress(r, 2.25).at(T(s * (w / 2 + .12), 0, z), R('y', 90 * s)) for s in (-1, 1) for z in (-1.75, 1.75)])
    A.add(hall_windows(r, w / 2 + .1, 1.35, (0.,), 1, h=.95), hall_windows(r, w / 2 + .1, 1.35, (0.,), -1, h=.95), window(r, h=.95).at(R('y', 180), T(0, 1.5, dp / 2 + .1)))
    top = h + rise; A.add(pedestal(r, .82, .55, top + .05).at(T(0, 0, dp / 2 - .1)), falcon(r, 2.1, 0.).at(T(0, top + .58, dp / 2 - .1)))
    # Anbau mit Pultdach (links), Vorräte, Waffenständer
    M = mul(T(-w / 2 - .95, 0, -.7), R('y', -90))
    for x in (-1.25, 1.25): A.add(beam(r, (x, 0, .75), (x, 1.75, .75), .2).at(M))
    A.add(beam(r, (-1.5, 1.8, .75), (1.5, 1.8, .75), .2, up=(0, 0, 1)).at(M)); L = 1.95
    A.add(roof_plane(r, 3.1, 3.1, L, .42, nu=1).at(M, T(0, 1.78, 1.1), R('x', 28 - 90)))
    A.add(crate(r, .8).at(M, T(-.7, 0, -.05), R('y', 8)), crate(r, .55).at(M, T(-.62, .8, -.05), R('y', 30)), barrel(r, .34, .9).at(M, T(.25, 0, .1)), barrel(r, .34, .9).at(M, T(.98, 0, -.1)))
    A.add(weapon_rack(r).at(T(w / 2 + 1.0, 0, .3), R('y', 80)))
    A.add(footing(r, [(-2.75, 2.95, 1.15), (-3.25, 2.35, .7), (2.8, 3.0, 1.0), (3.2, 2.35, .7), (-2.7, -3.0, 1.2), (2.75, -3.0, 1.15), (3.3, -2.3, .6), (.6, -3.35, .6)]))
    A.add(paving(r, 5.2, lambda x, z: abs(x) < w / 2 + .5 and abs(z) < dp / 2 + .5 or z < .5 and abs(x) > 4.6, n=46, size=(.55, 1.15)))
    # Banner und Fahne
    y = 2.95; A.add(beam(r, (1.05, y, dp / 2 + .32), (2.3, y, dp / 2 + .32), .08, mat=IRON, up=(0, 0, 1), chips=0)); A.node('flag_banner_1', (1.68, y - .02, dp / 2 + .36), 0, .92)
    A.add(Piece(sweep([(0, 0, 0), (0, 2.6, 0)], [.05, .035], WOOD, r, na=10), lsweep([(0, 0, 0), (0, 2.6, 0)], [.05, .035], 4, cap=True), .04).at(T(0, top + .05, -dp / 2 + .2))); A.node('flag_pennant_1', (0, top + 2.5, -dp / 2 + .2), 90, .8)
    A.warp(.045); return A

def build_2():
    A = Asset('Human_2', 22); r = A.rng
    # Halle hinten Mitte
    w, dp, h, rise = 4.6, 4.8, 3.9, 2.8; H = mul(T(.35, 0, -1.7)); q = stone_house(r, w, h, dp, batter=.2, gable=rise, ch=.52, bw=(.65, 1.2), quoin=(.7, .56), qstep=1) + gable_roof(r, w, dp, rise, over=.6, y=h, sag=.12, step=.46)
    q.append(window(r, w=.6, h=1.1, lit=True).at(T(0, h + .35, dp / 2 + .02))); q.append(window(r, w=.55, h=1.0).at(R('y', 180), T(0, h - 1.4, dp / 2 + .1))); q.append(hall_windows(r, w / 2 + .08, 2.0, (-1.2, .6), 1, h=.95))
    A.add([p.at(H) for p in q])
    A.add([buttress(r, 2.6).at(H, T(s * (w / 2 + .1), 0, z), R('y', 90 * s)) for s in (1,) for z in (-1.7,)] + [buttress(r, 2.6).at(H, R('y', 180), T(x, 0, dp / 2 + .1)) for x in (-1.5, 1.5)])
    # hoher Turm links
    t, ty = side_tower(r, 2.35, 5.0, 2.5); A.add([p.at(T(-3.05, 0, -1.2), R('y', 0)) for p in t]); A.add(Piece.join([window(r, h=.85).at(T(-3.05, y, -1.2), R('y', a), T(0, 0, 1.2)) for y, a in ((3.4, 0), (1.7, -90), (3.4, -90), (3.4, 180))]))
    A.add(Piece(sweep([(0, 0, 0), (0, 1.7, 0)], [.05, .03], WOOD, r, na=10), lsweep([(0, 0, 0), (0, 1.7, 0)], [.05, .03], 4, cap=True), .04).at(T(-3.05, ty + .3, -1.2))); A.node('flag_pennant_1', (-3.05, ty + 1.95, -1.2), 90, 1.)
    # Torbau vorn: zwei Pfeiler, Falltor
    z0 = 2.75
    A.add(arch_door(r, 1.9, 2.15, ring=.34, depth=.3, point=.12, fill='portcullis').at(T(0, .05, z0 + .1)))
    A.add([p.at(T(0, 0, z0 - .6)) for p in stone_house(r, 3.2, 3.6, 1.3, batter=0, quoin=None, ch=.5)])
    A.add(block(r, (3.5, .28, 1.6), M=T(0, 3.72, z0 - .6), chips=4, skip='y-'), merlons_line(r, (-1.1, z0 + .02), (1.1, z0 + .02), 3.86, size=(.5, .55, .34), gap=.4), merlons_line(r, (1.3, z0 - 1.2), (-1.3, z0 - 1.2), 3.86, size=(.5, .55, .34), gap=.5))
    for s in (-1, 1):
        c = T(s * 1.75, 0, z0 + .05); A.add([p.at(c) for p in stone_house(r, 1.0, 3.35, 1.15, batter=.16, quoin=(.5, .56), sides='zxZX', ch=.56, bw=(.5, .8))]); A.add(block(r, (1.4, .3, 1.5), M=c @ T(0, 3.5, 0), chips=4, chip=.12), block(r, (1.4, .42, 1.5), M=c @ T(0, .2, .05), chips=3, chip=.12, skip='y-'))
        A.add(falcon(r, 2.15, .3).at(c, T(0, 3.66, .05))); A.add(beam(r, (s * 1.75 - .52, 3.1, z0 + .8), (s * 1.75 + .52, 3.1, z0 + .8), .08, mat=IRON, up=(0, 0, 1), chips=0)); A.node('flag_banner_%d' % (1 if s < 0 else 2), (s * 1.75, 3.08, z0 + .84), 0, .95)
    # runde Ecktürme vorn, Mauern
    A.add([p.at(T(-3.75, 0, 2.0)) for p in battlement_tower(r, 1.05, 2.9, n=8, sides=12)]); A.add([p.at(T(3.95, 0, 1.75)) for p in battlement_tower(r, 1.05, 3.3, n=8, sides=12)])
    for a, b, hh in (((2.2, z0 - .6), (3.6, 2.0), 2.7), ((-3.4, 2.1), (-1.9, z0 - .6), 2.5), ((3.95, 1.2), (3.55, -3.4), 2.4), ((-3.75, 1.4), (-3.6, -.2), 2.4)): A.add(curtain(r, a, b, hh))
    # rechter hinterer Rundturm mit Dach
    A.add([p.at(T(3.35, 0, -3.35)) for p in [round_tower(r, 1.05, 4.3, sides=12), corbels_ring(r, 1.05, 4.1), slab_ring(r, 1.05, .24, .24, 4.3, sides=12, inner=.3)] + pyramid_roof(r, 2.35, 2.1, y=4.5, over=.32, sides=8, flare=.3)]); A.add(Piece.join([window(r, h=.8).at(T(3.35, 2.7, -3.35), R('y', a), T(0, 0, 1.08)) for a in (90, 200)]))
    A.add(flags_floor(r, 6.6, 4.4, .06, cell=(.9, .7)).at(T(0, 0, .8)))
    A.add(crate(r, .7).at(T(2.9, .06, .3), R('y', 20)), barrel(r).at(T(2.7, .06, 1.2)), barrel(r).at(T(-2.4, .06, .75)), fires(A, r, (-2.55, 0, 4.0), 1), fires(A, r, (2.65, 0, 3.9), 2))
    A.add(footing(r, [(-4.6, 2.6, 1.25), (-3.6, 3.3, 1.0), (-4.75, 1.6, .8), (4.7, 2.4, 1.2), (3.9, 2.95, .85), (5.0, 1.5, .7), (-4.3, -2.4, 1.3), (-3.3, -2.8, .9), (-4.5, -.6, .7), (4.3, -4.1, 1.2), (3.2, -4.6, .9), (4.7, -3.0, .7), (-1.9, -4.2, .9), (.9, -4.5, .6)]))
    A.add(paving(r, 5.6, lambda x, z: z < 3.6 and np.hypot(x, z) < 4.9 or abs(z) < 0, n=34, size=(.55, 1.1))); A.warp(.05); return A

def curtain(rng, a, b, h, t=.9, merl=True):
    """Wehrmauer von a(x,z) nach b, begehbar, Zinnen auf der Außenseite (links von a->b gesehen aussen = +z lokal)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = np.degrees(np.arctan2(-d[1], d[0])); M = mul(T((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), R('y', yaw)); out = stone_house(rng, L, h, t, batter=.16, quoin=None, sides='zZ', ch=.48)
    out.append(block(rng, (L, .2, t + .24), M=T(0, h + .08, 0), skip='y- x+ x-', chips=5, chip=.12))
    if merl: out.append(merlons_line(rng, (-L / 2, t / 2 - .02), (L / 2, t / 2 - .02), h + .18, size=(.55, .55, .32), gap=.4))
    return [p.at(M) for p in out]

def fires(A, rng, pos, i, h=1.15, r=.42):
    """Feuerkorb auf Steinsockel + Knoten fire_i."""
    x, y, z = pos; A.node('fire_%d' % i, (x, y + h + .42, z), 0, r * 1.5)
    return [block(rng, (.7, .3, .7), M=T(x, y + .15, z), skip='y-'), block(rng, (.46, h - .3, .46), M=T(x, y + .3 + (h - .3) / 2, z), skip='y- y+', taper=(.85, .85))] + [p.at(T(x, y + h - .05, z)) for p in fire_bowl(rng, r, .42, spikes=0)]

def build_3():
    A = Asset('Human_3', 33); r = A.rng; z0 = 3.7
    # Bergfried mit großem Walmdach
    kx, kz = 0., -2.2; K = T(kx, 0, kz); w, dp, h = 4.7, 4.2, 5.9
    A.add([p.at(K) for p in stone_house(r, w, h, dp, batter=.25, ch=.55, bw=(.7, 1.3), quoin=(.8, .62))]); A.add(block(r, (w + .5, .3, dp + .5), M=K @ T(0, h + .1, 0), chips=6, chip=.14, skip='y-', d=.7))
    for k, L in ((0, w), (1, dp), (2, w), (3, dp)):
        D = (dp if k % 2 == 0 else w) / 2 + .06; ends = [(K @ R('y', 90 * k) @ np.array([x, 0, D, 1]))[[0, 2]] for x in (-L / 2 - .1, L / 2 + .1)]; A.add(merlons_line(r, *ends, h + .25, size=(.58, .62, .34), gap=.42))
        A.add(Piece.join([block(r, (.24, .36, .3), M=mul(K, R('y', 90 * k), T(x, h - .2, D - .02)), skip='y+ z-', d=.6) for x in np.linspace(-L / 2 + .4, L / 2 - .4, 5)]))
    # Hauptturm auf dem Bergfried
    A.add([p.at(K, T(0, h + .1, -.1)) for p in stone_house(r, 2.7, 2.0, 2.6, batter=.1, ch=.5, quoin=(.55, .5))]); A.add(block(r, (3.05, .24, 2.95), M=K @ T(0, h + 2.2, -.1), skip='y-', chips=4))
    A.add([p.at(K, T(0, h + 2.28, -.1)) for p in pyramid_roof(r, 2.75, 3.2, over=.5, flare=.38, step=.44)]); top = h + 2.28 + 3.2
    A.add(Piece.join([window(r, w=.42, h=.85, lit=k in (0, 1)).at(K, T(x if k in (0, 2) else 0, h + .75, -.1), R('y', 90 * k), T(0 if k in (0, 2) else 0, 0, 1.36)) for k in range(4) for x in ((-.55, .55) if k in (0, 2) else (0,))]))
    A.add(Piece.join([window(r, h=1.0).at(K, R('y', a), T(x, y, D)) for a, x, y, D in ((90, 0, 3.6, w / 2 + .08), (-90, 0, 3.6, w / 2 + .08), (180, -1, 3.4, dp / 2 + .08), (180, 1, 3.4, dp / 2 + .08), (0, -1.2, 4.2, dp / 2 + .06), (0, 1.2, 4.2, dp / 2 + .06))]))
    # schlanke Seitentürme mit Spitzdach
    for s, hh, i in ((1, 7.0, 2), (-1, 5.9, 3)):
        c = T(kx + s * 3.15, 0, kz + (.6 if s > 0 else -.9)); A.add([p.at(c) for p in [round_tower(r, .98, hh, sides=12, nv=3), corbels_ring(r, .98, hh - .2, n=10), slab_ring(r, .98, .24, .24, hh, sides=12, inner=.3)] + pyramid_roof(r, 2.2, 2.3, y=hh + .2, over=.32, sides=8, flare=.35)])
        A.add(Piece.join([window(r, h=.8).at(c, R('y', a), T(0, y, 1.0)) for a, y in ((s * 60, hh - 1.6), (s * 140, hh - 2.6), (0, hh - 1.5))])); A.add(pole(r, 1.7).at(c, T(0, hh + 2.55, 0))); A.node('flag_pennant_%d' % i, tuple((c @ np.array([0, hh + 4.15, 0, 1]))[:3]), 90, 1.)
    A.add(pole(r, 2.0).at(K, T(0, top + .3, -.1))); A.node('flag_pennant_1', (kx, top + 2.2, kz - .1), 90, 1.25)
    # Torhaus
    gw, gh = 4.1, 4.7; G = T(0, 0, z0 - .95); A.add([p.at(G) for p in stone_house(r, gw, gh, 1.9, batter=.12, ch=.55, bw=(.7, 1.2), quoin=(.7, .6))]); A.add(arch_door(r, 2.15, 2.35, ring=.46, depth=.42, point=.0, fill='iron', n=11).at(T(0, .05, z0 + .08)))
    A.add(block(r, (gw + .5, .5, 2.4), M=G @ T(0, gh + .1, 0), chips=6, chip=.16, skip='y-')); A.add(merlons_line(r, (-gw / 2 - .1, z0 + .02), (gw / 2 + .1, z0 + .02), gh + .35, size=(.62, .68, .38), gap=.42), merlons_line(r, (gw / 2 + .1, z0 - 1.9), (-gw / 2 - .1, z0 - 1.9), gh + .35, size=(.62, .6, .34), gap=.5))
    A.add(falcon(r, 2.7, 1., faces=800, mat=SILVER).at(T(0, gh + .3, z0 - .75)), pedestal(r, .9, .45, gh + .3).at(T(0, 0, z0 - .8))); A.pieces[-2].at(T(0, .42, 0))
    # Falken auf Sockeln
    for s in (-1, 1):
        c = T(s * 2.75, 0, z0 + .45); A.add([p.at(c) for p in stone_house(r, 1.25, 1.75, 1.3, batter=.12, quoin=None, ch=.55, bw=(.5, .8))], block(r, (1.65, .3, 1.7), M=c @ T(0, 1.88, 0), chips=4, chip=.12), falcon(r, 2.8, .12, faces=640).at(c, T(0, 2.02, .05)))
    # vordere Rundtürme mit Kanonen
    for s in (-1, 1):
        c = T(s * 4.75, 0, 1.75); hh = 3.7; A.add([p.at(c) for p in battlement_tower(r, 1.38, hh, n=10, sides=14)]); A.add(Piece.join([window(r, w=.3, h=.9).at(c, R('y', s * a), T(0, 1.9, 1.42)) for a in (15, 75, 140)]))
        cn = mul(c, T(0, hh + .75, .1), R('y', s * 25), R('x', 72)); A.add(cannon(r, 2.1, .3).at(cn, T(0, -.7, 0)), Piece.join([block(r, (.18, .5, 1.2), WOOD, mul(c, T(0, hh + .5, 0), R('y', s * 25), T(x, 0, 0)), grain=2) for x in (-.36, .36)])); A.node('muzzle_%d' % (1 if s < 0 else 2), tuple((cn @ np.array([0, 1.45, 0, 1]))[:3]), s * 25)
    # Mauern ringsum
    for a, b, hh in (((2.0, z0 - .9), (4.2, 2.3), 3.3), ((-4.2, 2.3), (-2.0, z0 - .9), 3.3), ((5.1, 1.0), (4.2, -4.0), 3.1), ((-4.4, -4.0), (-5.1, 1.0), 3.1), ((3.9, -4.5), (-3.9, -4.5), 3.0)): A.add(curtain(r, a, b, hh))
    for s in (-1, 1): A.add([p.at(T(s * 4.25, 0, -4.35)) for p in battlement_tower(r, 1.0, 3.8, n=8, sides=12)])
    A.add(flags_floor(r, 8.6, 6.8, .06, cell=(1., .8), d=.6).at(T(0, 0, -.6)))
    # Banner, Feuer
    A.add(beam(r, (-1.75, 4.45, z0 + .2), (-1.0, 4.45, z0 + .2), .08, mat=IRON, up=(0, 0, 1), chips=0), beam(r, (1.0, 4.45, z0 + .2), (1.75, 4.45, z0 + .2), .08, mat=IRON, up=(0, 0, 1), chips=0))
    for i, s in ((1, -1), (2, 1)): A.node('flag_banner_%d' % i, (s * 1.62, 4.35, z0 + .24), 0, 1.02)
    for i, (y, p, sc) in enumerate(((180, (kx, 5.6, kz - dp / 2 - .16), 1.3), (90, (5.05, 2.95, -1.5), 1.1), (-90, (-5.15, 2.95, -1.5), 1.1), (0, (kx, 5.75, kz + dp / 2 + .16), 1.05))): A.node('flag_banner_%d' % (i + 3), p, y, sc)
    A.add(fires(A, r, (-1.75, 0, z0 + 1.55), 1), fires(A, r, (1.75, 0, z0 + 1.55), 2))
    A.add(footing(r, [(-5.9, 2.5, 1.5), (-4.9, 3.3, 1.35), (-6.1, 1.3, 1.0), (-3.6, 4.5, 1.3), (-2.9, 5.0, .8), (5.9, 2.5, 1.5), (4.9, 3.3, 1.25), (6.1, 1.2, 1.1), (3.6, 4.4, 1.35), (2.9, 5.0, .75), (-5.1, -4.9, 1.5), (-4.0, -5.5, 1.1), (5.1, -4.9, 1.5), (4.0, -5.5, 1.1), (5.6, -3.8, 1.), (-5.6, -3.8, 1.), (0, -5.2, 1.1), (1.6, -5.2, .7), (-2., -5.2, .8)]))
    A.add(paving(r, 6.3, lambda x, z: z < z0 + .4 or abs(x) > 2.6, n=16, size=(.6, 1.1))); A.warp(.05); return A

def pole(rng, h): return Piece([sweep([(0, 0, 0), (0, h, 0)], [.055, .035], WOOD, rng, na=10), Soup(ico(2)[0] * .09 + [0, h, 0], ico(2)[1], GOLD, edge=.3)], lsweep([(0, 0, 0), (0, h + .08, 0)], [.055, .04], 4, cap=True), .06)

def broken_wall(rng, W, prof, t=.6, **kw):
    """Mauerrest: Oberkante folgt prof(u) (treppig). Lokal x, Dicke z."""
    H = max(prof(u) for u in np.linspace(0, 1, 30)); kw = {**dict(ch=.46, bw=(.55, 1.0)), **kw}; out = []; n = max(2, round(H / kw['ch'])); q = H / n
    for i in range(n):
        x = -W / 2; o = -.3 * (i % 2)
        x += o
        while x < W / 2:
            L = rng.uniform(*kw['bw']); a, b = max(x, -W / 2), min(x + L, W / 2); x += L
            if b - a < .2 or q * (i + .7) > prof((a + b) / 2 / W + .5): continue
            out.append(block(rng, (b - a - .02, q - .015, t * rng.uniform(.95, 1.1)), M=mul(T((a + b) / 2, q * (i + .5), rng.normal(0, .015)), R('y', rng.normal(0, 1.2))), chips=2.2, chip=.13, r=.05, skip='y-'))
    return Piece.join(out)

def rubble(rng, n, R0, size=(.25, .7), mat=STONE, cen=(0, 0), heap=0., d=.9):
    out = []
    for _ in range(n):
        a = rng.random() * 6.28; q = R0 * rng.random() ** .7; s = rng.uniform(*size); y = heap * max(0, 1 - q / R0) * rng.uniform(.5, 1.); out.append(block(rng, (s * rng.uniform(1, 1.6), s * .75, s * rng.uniform(.8, 1.1)), mat, mul(T(cen[0] + np.sin(a) * q, y + s * .22, cen[1] + np.cos(a) * q), R('y', rng.uniform(0, 360)), R('x', rng.normal(0, 22)), R('z', rng.normal(0, 22))), chips=3.5, chip=.14, r=.05, d=d))
    return [Piece.join(out[i::6]) for i in range(6) if out[i::6]]

def build_ruin():
    A = Asset('Human_ruin', 44); r = A.rng; st = lambda *k: (lambda u: np.interp(u, np.linspace(0, 1, len(k)), k))
    for W, a, p, pr in ((4.6, 0, (0, 0, -2.6), (2.4, 3.4, 2.2, 1.3, .6)), (4.4, 90, (2.4, 0, -.6), (.5, .8, 1.5, 1.7, 2.3)), (4.0, -90, (-2.5, 0, -.8), (3.0, 2.0, 1.1, .8, .4)), (1.7, 0, (-1.75, 0, 1.6), (.8, 1.7, 1.5)), (1.3, 0, (1.8, 0, 1.7), (1.1, .9, .4))): A.add(broken_wall(r, W, st(*pr)).at(T(*p), R('y', a)))
    # Turmstümpfe aus einzelnen Steinen: Mauer mit echter Dicke, ringförmig gebogen
    for x, z, Rad, pr, n in ((3.6, 2.3, 1.3, (1.0, 2.3, 2.6, 1.9, .9, .5, .7, 1.0), 12), (-3.5, -3.0, 1.2, (1.5, 1.2, .6, .4, .5, 1.1, 1.7, 1.5), 10)):
        A.add(broken_wall(r, 2 * np.pi * Rad, st(*pr), t=.42).map(ring_map(Rad, 3.)).at(T(x, 0, z))); A.add([p.at(T(x, .1, z)) for p in rubble(r, n, Rad * .7, (.35, .6), heap=.8)])
    # eingestürztes Dach, verkohlte Balken
    A.add(roof_plane(r, 3.2, 2.7, 2.2, .44, miss=.16, lift=3.).at(T(-.6, .55, .5), R('y', 28), R('x', 24 - 90), R('z', 7))); A.add(roof_plane(r, 1.8, 1.2, 1.3, .44, miss=.12, lift=3.).at(T(1.4, .4, -1.7), R('y', -120), R('x', 38 - 90)))
    for a, b in (((-2.2, .3, -2.2), (-.3, 2.9, -.3)), ((1.9, .2, -2.0), (.2, 2.3, -2.7)), ((-1.8, .15, 1.0), (1.2, .7, 2.4)), ((.6, .1, .8), (2.7, 1.9, -.4)), ((-3.4, .1, 1.8), (-2.2, .35, 3.6))): A.add(beam(r, a, b, .24, chips=5, chip=.12))
    A.add(rubble(r, 40, 2.6, (.35, .85), cen=(0, -.5), heap=1.7), rubble(r, 24, 1.6, (.3, .7), cen=(-2.6, 2.4), heap=.9), rubble(r, 22, 1.7, (.3, .7), cen=(1.6, 3.2), heap=.6), rubble(r, 46, 5.4, (.18, .5)))
    A.add(falcon(r, 2.3, .1, faces=460).at(T(-1.2, .42, 4.0), R('y', 35), R('z', 82), T(0, -.8, 0)))
    A.add(footing(r, [(-3.2, -3.2, 1.2), (3.2, -3.3, 1.2), (4.7, 2.8, 1.0), (-3.6, 1.6, .9), (4.3, 1.2, .7)])); A.add(paving(r, 5., lambda x, z: np.hypot(x, z) < 2.6, n=18))
    for i, p in enumerate(((-.6, 1.0, -.6), (1.6, .7, .3), (3.5, 1.4, 2.2))): A.node('fire_%d' % (i + 1), p, 0, .7)
    A.warp(.06); return A
BUILD = {'1': build_1, '2': build_2, '3': build_3, 'ruin': build_ruin}
