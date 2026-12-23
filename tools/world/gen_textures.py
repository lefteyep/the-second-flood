# Erzeugt alle kachelbaren Oberflaechen. Aufruf: python gen_textures.py  -> game/assets/world/*.webp
import numpy as np, sys, os
from PIL import Image, ImageDraw
from texlib import *
OUT = '/root/fw/game/assets/world/'; os.makedirs(OUT, exist_ok=True)
X, Y = grid()
def col(c): return np.broadcast_to(hexc(c), (N, N, 3)).copy()
def finish(c, h, m, ns=1.0, paint=3, cav=.55):
    """Farbe mit gemalten Kanten: Mulden dunkel, Grate hell."""
    c = lerp(c, kuwahara(c, paint), .75)
    hn = (h - h.min()) / (np.ptp(h) + 1e-9)
    k = np.clip(cavity(hn, 5) * 2.2, -.5, .35) + np.clip(cavity(hn, 22) * 1.1, -.35, .2)
    c = np.clip(c * (1 + cav * k)[..., None], 0, 1)
    nx, ny = normal(h, N / m * ns); return c, nx, ny, hn
def flag():
    m = 10.0; p = rng(3).random((330, 2)); d_ = cKDTree(p, boxsize=1).query(p, k=2)[0][:, 1]; p = p[(d_ > .018) | (rng(4).random(len(p)) < .5)]
    wx, wy = fnoise(1, 3, 30, 1.2) * .0050, fnoise(2, 3, 30, 1.2) * .0050
    i, e, dx, dy = cells(p, X + wx, Y + wy); e = e * m; r = rng(5); n = len(p)
    chip = fnoise(6, 10, 90, .8) * .022; e2 = e + chip
    slab = s01(e2, -.004, .028)
    tilt = (r.random((n, 2)) - .5) * .04; ho = r.random(n) * .018
    h = slab * (.026 + ho[i] + (tilt[i, 0] * dx + tilt[i, 1] * dy) * m)
    big = fnoise(8, 2, 14, 1.2); fine = fnoise(9, 20, 180, .7); pits = s01(fnoise(10, 40, 160, .3), .55, 1.1)
    h += slab * (fine * .0035 + big * .006 - pits * .006)
    # Risse in einzelnen Platten
    pc = rng(12).random((300, 2)); _, ec, _, _ = cells(pc, X + fnoise(13, 4, 60, 1) * .012, Y + fnoise(14, 4, 60, 1) * .012)
    crack = (1 - s01(ec * m, .002, .014)) * (r.random(n) < .10)[i] * slab; h -= crack * .010
    tone = r.random(n)[i]; warm = r.random(n)[i]
    c = mix(col('#625f58'), col('#77736a'), s01(tone + big * .35, -.1, 1.1)); c = mix(c, col('#75685a'), (warm > .7) * .35); c = mix(c, col('#5b6065'), (warm < .3) * .35); c = mix(c, col('#6b6250'), s01(big, .2, 1.3) * .5)
    c *= (1 + fine * .05 + fnoise(15, 6, 50, 1) * .09)[..., None]
    gap = 1 - slab; c = mix(c, mix(col('#4f483b'), col('#655b46'), s01(fnoise(7, 3, 24, 1.1), -.2, .9)), gap * .62)
    moss = s01(fnoise(16, 2, 18, 1.2) + gap * 1.0 - .35, .15, .9) * (gap * .85 + .22 * s01(.35 - e, 0, .35)); c = mix(c, col('#4a5230') * (1 + fnoise(17, 60, 300, .2) * .25)[..., None], moss * .85)
    c = mix(c, c * .62, crack * .7); h += gap * s01(fnoise(18, 30, 200, .4), -.2, 1) * .012
    return finish(c, h, m, .95, cav=.26) + (m,)
def courses(xw, yw, m, rows, kmin, kmax, r, var=.7, rc=.05):
    """Reihen aus Steinen unterschiedlicher Breite: (Kantenabstand m, Zufall a, Zufall b, lokale x, y in m)"""
    rh = .75 + r.random(rows) * .5; rh = np.cumsum(rh / rh.sum()); ro = np.minimum(np.searchsorted(rh, yw.ravel() % 1).reshape(yw.shape), rows - 1); lo = np.r_[0, rh[:-1]]
    y0, y1 = lo[ro], rh[ro]; yy = yw % 1; A, B, C, D, LX = (np.zeros(yw.shape) for _ in range(5)); ey = np.minimum(yy - y0, y1 - yy) * m; ex = np.zeros(yw.shape)
    for a in range(rows):
        k = r.integers(kmin, kmax + 1); w = 1 - var / 2 + r.random(k) * var; w = np.cumsum(w / w.sum()); off = r.random(); q = ro == a; u = (xw[q] + off) % 1
        j = np.minimum(np.searchsorted(w, u), k - 1); l, h = np.r_[0, w[:-1]][j], w[j]; ex[q] = np.minimum(u - l, h - u) * m; A[q] = r.random(k)[j]; B[q] = r.random(k)[j]; C[q] = r.random(k)[j]; LX[q] = (u - (l + h) / 2) * m
    R = rc; qx, qy = np.maximum(R - ex, 0), np.maximum(R - ey, 0); e = np.where((qx > 0) & (qy > 0), R - np.sqrt(qx ** 2 + qy ** 2), np.minimum(ex, ey))
    return e, A, B, C, LX, (yy - (y0 + y1) / 2) * m
def cobble():
    m = 5.0; r = rng(21); e, tone, w, t3, lx, ly = courses(X + fnoise(22, 2, 9, 1.4) * .009, Y + fnoise(23, 2, 9, 1.4) * .010, m, 17, 10, 15, r, .9, .085)
    e = e + fnoise(24, 16, 90, .8) * .009; dome = 1 - (1 - np.clip(e / .10, 0, 1)) ** 2.4; big = fnoise(26, 2, 9, 1.2)
    h = dome * (.05 + w * .02 + (t3 - .5) * lx * .12 + (tone - .5) * ly * .12) + fnoise(25, 20, 120, .8) * .003 * dome
    c = mix(col('#504c45'), col('#77716666'[:7]), np.clip(tone + big * .3, 0, 1)); c = mix(c, col('#74654f'), (w > .7) * .4); c = mix(c, col('#575b60'), (w < .25) * .4); c *= (1 + fnoise(27, 10, 100, .9) * .10)[..., None]
    gap = 1 - s01(e, .002, .035); sand = s01(big + fnoise(28, 6, 30, 1) * .5, .0, 1.0); c = mix(c, mix(col('#443c31'), col('#66553f'), sand * .8), gap * .80)
    fill = sand * .045 + fnoise(29, 20, 120, .6) * .004; bur = s01(fill - h, -.012, .006); h = np.maximum(h, fill); c = mix(c, col('#6b573f') * (1 + fnoise(30, 20, 120, .6) * .12)[..., None], bur * .85)
    ms = s01(fnoise(31, 2, 16, 1.2), .0, .9) * gap; c = mix(c, col('#4b5330'), ms * .85)
    return finish(c, h, m, 1.0, cav=.36) + (m,)
def pebbles(seed, cnt, thr, rmax, m, sq=.5):
    p = rng(seed).random((cnt, 2)); i, e, dx, dy = cells(p, X, Y); r = rng(seed + 1); n = len(p)
    rad = np.where(r.random(n) < thr, (.35 + .65 * r.random(n)) * rmax, 0) / m; an = r.random(n) * 6.28; ca, sa = np.cos(an)[i], np.sin(an)[i]
    u, v = dx * ca + dy * sa, (-dx * sa + dy * ca) * (1.2 + .5 * r.random(n))[i]; d = np.sqrt(u * u + v * v) + (np.abs(u) + np.abs(v)) * .15 + fnoise(seed + 2, 20, 90, .7) * .0012; d = np.maximum(d, 0); d = np.maximum(d, 0)
    R = rad[i]; k = np.where(R > 0, np.clip(1 - (d / np.maximum(R, 1e-6)) ** 2.2, 0, 1), 0) ** sq; return k * (R > 0), R * m, r.random(n)[i]
def dirt():
    m = 9.0; big = fnoise(41, 2, 9, 1.5); mid = fnoise(42, 6, 60, 1.35); fine = fnoise(43, 40, 200, .8); sc = fnoise(44, 4, 70, 1.2, ax=.7, ay=2.4); gr = fnoise(39, 12, 120, 1.2)
    h = big * .035 + mid * .014 + sc * .010 + gr * .006 + fine * .0012
    pr = rng(37).random((210, 2)); i, _, dx, dy = cells(pr, X, Y); an = rng(38).random(210) * 6.28; u, v = dx * np.cos(an)[i] + dy * np.sin(an)[i], -dx * np.sin(an)[i] + dy * np.cos(an)[i]; ft = np.sqrt((u / .017) ** 2 + (v / .0075) ** 2) + mid * .25; foot = 1 - s01(ft, .55, 1.0); rim = s01(ft, .9, 1.1) * (1 - s01(ft, 1.1, 1.6)); h += rim * .003 - foot * .007   # Tritte
    c = mix(col('#51463a'), col('#6d6150'), s01(big * .45 + mid * .35 + sc * .3, -1, 1)); c = mix(c, col('#7d705c'), s01(sc + gr * .4, .5, 1.5) * .45); c = mix(c, col('#443a30'), s01(-big - mid * .3, .6, 1.5) * .45); c *= (1 + gr * .05 - foot * .07)[..., None]
    for sd, cn, th, rm in ((45, 1500, .30, .045), (48, 260, .30, .10)):
        k, R, t_ = pebbles(sd, cn, th, rm, m); h += k * R * .55; pc = mix(col('#4f4a44'), col('#77705f'), t_); c = mix(c, pc, s01(k, .05, .45)); sh = np.roll(k, (3, -2), (0, 1)); c *= (1 - .4 * s01(sh, .1, .6) * (1 - s01(k, .05, .4)))[..., None]
    return finish(c, h, m, 1.4) + (m,)
def grass():
    m = 7.0; S = 2; W = N * S; im = Image.new('RGB', (W, W), (44, 46, 25)); hm = Image.new('L', (W, W), 40); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm); r = rng(61)
    clump = fnoise(62, 3, 14, 1.0); hue = fnoise(63, 2, 9, 1.2); flow = fnoise(64, 2, 10, 1.3) * 2.2
    cols = [hexc(c) for c in ('#383c20', '#434928', '#4f5530', '#5f623b', '#64593c')]
    for k in range(80000):
        x, y = r.random(2) * W; q = k / 80000; a = int(y / S) % N, int(x / S) % N; cl = clump[a]
        L = (13 + 19 * r.random()) * (1 + .35 * cl); an = flow[a] + r.normal() * .75; ex, ey = np.cos(an) * L, np.sin(an) * L
        t = np.clip(q * 1.5 + cl * .5 + r.normal() * .35, 0, 2.6); c0 = cols[int(t)] * (1 - t % 1) + cols[min(int(t) + 1, 3)] * (t % 1)
        if hue[a] + r.normal() * .5 > 1.0: c0 = lerp(c0, cols[4], .7)
        c0 = tuple(int(255 * v) for v in np.clip(c0 * (.86 + .20 * q), 0, 1)); w = 1.8 + 2.0 * r.random(); hh = int(60 + 150 * q + 30 * cl)
        nx, ny = -np.sin(an) * w, np.cos(an) * w
        for ox in ((0, -W) if x > W - 70 else (0, W) if x < 70 else (0,)):
            for oy in ((0, -W) if y > W - 70 else (0, W) if y < 70 else (0,)):
                pl = [(x + ox - nx, y + oy - ny), (x + ox + nx, y + oy + ny), (x + ox + ex * .6 + nx * .7, y + oy + ey * .6 + ny * .7), (x + ox + ex, y + oy + ey), (x + ox + ex * .6 - nx * .7, y + oy + ey * .6 - ny * .7)]
                d.polygon(pl, fill=c0); dh.polygon(pl, fill=max(0, min(255, hh)))
    c = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.; h = blur(np.asarray(hm.resize((N, N), Image.LANCZOS)) / 255., .8) * .05 + clump * .02 + fnoise(65, 2, 8, 1) * .012
    bare = s01(fnoise(66, 3, 24, 1.1), .75, 1.35); c = mix(c, col('#4d412c'), bare * .55)
    return finish(c, h, m, .75, paint=2, cav=.34) + (m,)
def scorch():
    m = 11.0; p = relax(rng(71).random((150, 2)), 1); i, e, dx, dy = cells(p, X + fnoise(72, 4, 60, 1) * .010, Y + fnoise(73, 4, 60, 1) * .010); e = e * m; r = rng(74); n = len(p)
    p2 = rng(75).random((900, 2)); i2, e2, _, _ = cells(p2, X + fnoise(76, 6, 60, 1) * .006, Y + fnoise(77, 6, 60, 1) * .006); e2 = e2 * m
    big = fnoise(78, 2, 10, 1.3); mid = fnoise(79, 8, 60, 1); fine = fnoise(80, 50, 300, .4)
    vis = s01(big + mid * .3, .15, 1.0); c1 = (1 - s01(e + fnoise(81, 20, 80, .8) * .010, .003, .032)) * vis; c2 = (1 - s01(e2, .003, .022)) * s01(big - mid * .2, .3, 1.1) * .5
    curl = s01(e, .3, .05) * vis; sc = fnoise(82, 5, 80, 1.2, ax=.7, ay=2.2); h = curl * .006 + r.random(n)[i] * .006 * vis + big * .02 + mid * .014 + sc * .009 + fine * .002 - c1 * .026 - c2 * .010
    t = r.random(n)[i]; c = mix(col('#5c4232'), col('#7b5841'), s01(t * .25 + big * .4 + mid * .3 + sc * .25, -.5, 1.0)); c = mix(c, col('#94704f'), s01(sc + mid * .6 - big * .3, .3, 1.5) * .5); c = mix(c, col('#49352b'), s01(-big + mid * .5, .35, 1.4) * .55)
    c *= (1 + fine * .05)[..., None]; c = mix(c, col('#33231b'), np.clip(c1 + c2 * .8, 0, 1) * .62)
    for sd, cn, th, rm in ((85, 1400, .3, .05), (88, 240, .28, .13)):
        k, R, tt = pebbles(sd, cn, th, rm, m, .4); h += k * R * .55; pc = mix(col('#4d342b'), col('#8c5f4a'), tt); c = mix(c, pc, s01(k, .05, .45)); sh = np.roll(k, (3, -2), (0, 1)); c *= (1 - .4 * s01(sh, .1, .6) * (1 - s01(k, .05, .4)))[..., None]
    return finish(c, h, m, 1.3) + (m,)
def facets(seed, cnt, sx, sy, amp, m, warp=.01):
    r = rng(seed); p = r.random((cnt, 2)); i, e, dx, dy = cells(p, X + fnoise(seed + 1, 3, 30, 1.2) * warp, Y + fnoise(seed + 2, 3, 30, 1.2) * warp)
    t = r.normal(size=(cnt, 2)) * amp; return r.random(cnt)[i] * amp * .25 + (t[i, 0] * dx + t[i, 1] * dy) * m * .5, e * m, r.random(cnt)[i]
def rock():
    m = 5.0; a, ea, ta = facets(91, 26, 1, 1, .32, m, .02); b, eb, tb = facets(95, 150, 1, 1, .16, m, .012); c3, ec, tc = facets(99, 800, 1, 1, .07, m, .006)
    st = fnoise(103, 4, 70, 1.1); fine = fnoise(104, 40, 300, .5); big = fnoise(105, 2, 9, 1.2)
    h = a + b + c3 * .8 + st * .02 + fine * .004; ck = (1 - s01(ea, 0, .10)) * .6 + (1 - s01(eb, 0, .04)) * .35; h -= ck * .022
    c = mix(col('#5b5a58'), col('#8b8880'), s01(ta * .4 + tb * .35 + tc * .2 + st * .15 + big * .2, 0, 1)); c = mix(c, col('#7e705f'), s01(big + st * .4, .3, 1.2) * .5); c *= (1 + fine * .06 + st * .06)[..., None]; c = mix(c, col('#2a2828'), np.clip(ck, 0, 1) * .42)
    return finish(c, h, m, 1.0, cav=.85) + (m,)
# --- Bauteile
def dressed():
    m = 2.5; big = fnoise(111, 2, 10, 1.3); mid = fnoise(112, 8, 60, 1.0); fine = fnoise(113, 60, 350, .3); pits = s01(fnoise(114, 25, 110, .3), .6, 1.2)
    ch = fnoise(115, 20, 140, .4, ax=.28, ay=1.0)
    h = big * .006 + mid * .006 + fine * .0004 - pits * .008 + ch * .0025
    c = mix(col('#79756d'), col('#a39d92'), s01(big * .6 + mid * .4, -1, 1)); c = mix(c, col('#8d7f69'), s01(fnoise(116, 2, 12, 1.2), .2, 1.2) * .5); c *= (1 + fine * .02 + ch * .06 - pits * .18)[..., None]
    lich = s01(fnoise(117, 5, 40, .9), .75, 1.2); c = mix(c, col('#8f927a'), lich * .4)
    return finish(c, h, m, 1.2) + (m,)
def masonry():
    m = 4.0; rows = 9; r = rng(121); H = np.zeros((N, N)); C = np.zeros((N, N, 3)); E = np.full((N, N), 9.); T = np.zeros((N, N)); Wm = np.zeros((N, N))
    xw = (X + fnoise(122, 3, 40, 1) * .0035) % 1; yw = (Y + fnoise(123, 3, 40, 1) * .0035) % 1; row = np.minimum((yw * rows).astype(int), rows - 1); fy = yw * rows - row
    for a in range(rows):
        k = r.integers(5, 8); w = .7 + r.random(k) * .7; w = np.cumsum(w / w.sum()); off = r.random(); u = (xw + off) % 1; j = np.searchsorted(w, u.ravel()).reshape(u.shape); j = np.minimum(j, k - 1); lo = np.r_[0, w[:-1]][j]; hi = w[j]
        e = np.minimum(np.minimum(u - lo, hi - u) * m, np.minimum(fy, 1 - fy) / rows * m); s = row == a; E[s] = e[s]; T[s] = r.random(k)[j][s]; Wm[s] = r.random(k)[j][s]
    e = E + fnoise(124, 12, 90, .8) * .012; b = 1 - (1 - np.clip(e / .07, 0, 1)) ** 2.5; big = fnoise(125, 2, 10, 1.2); mid = fnoise(126, 10, 70, .9); fine = fnoise(127, 60, 300, .3)
    h = b * (.05 + T * .025) + b * mid * .007 + fine * .0015; g = 1 - s01(e, .006, .03)
    c = mix(col('#6c675f'), col('#a09a8e'), np.clip(T + mid * .2, 0, 1)); c = mix(c, col('#86765f'), (Wm > .7) * .5); c = mix(c, col('#6b7077'), (Wm < .22) * .5); c *= (1 + mid * .08 + fine * .05)[..., None]; c = mix(c, col('#35302a'), g * .85); c = mix(c, col('#515833'), s01(big + g * .5, .55, 1.3) * .55)
    return finish(c, h, m, 1.2) + (m,)
def wood():
    m = 1.6; r = rng(131); k = 6; row = np.minimum((Y * k).astype(int), k - 1); f = Y * k - row; e = np.minimum(f, 1 - f) / k * m; sh = r.random(k)[row]
    g = fnoise(132, 3, 200, .7, ax=.10 * 10, ay=1.0) ; g = fnoise(132, 2, 260, .75, ax=3.5, ay=.35 * 1); g2 = fnoise(133, 4, 400, .3, ax=6, ay=.5)
    # Maserung entlang x: hohe Frequenz quer (y)
    h = s01(e, 0, .018) * (.012 + sh * .006) + g * .003 + g2 * .0014; kn = pebbles(134, 60, .22, .07, m, .7)[0]; h -= kn * .004
    c = mix(col('#5f4a35'), col('#96795a'), s01(sh * .7 + g * .35, -.2, 1.1)); c = mix(c, col('#8a8071'), s01(fnoise(136, 2, 9, 1), .2, 1.2) * .4); c *= (1 + g * .16 + g2 * .10)[..., None]; c = mix(c, col('#3a2a1d'), kn * .6); c = mix(c, col('#1d1610'), (1 - s01(e, .0, .012)) * .9)
    return finish(c, h, m, 1.1) + (m,)
def metal():
    m = 1.0; big = fnoise(141, 2, 10, 1.2); fine = fnoise(142, 20, 90, .8); scr = fnoise(143, 6, 200, .6, ax=2.5, ay=.4); d, _, _ = pebbles(144, 160, .5, .05, m, .8)
    h = big * .0025 + fine * .0004 - d * .0022 + scr * .0004
    c = mix(col('#8a8782'), col('#c4c0b8'), s01(big * .5 + fine * .2 + scr * .4, -1, 1)); c = mix(c, col('#6d5a46'), s01(fnoise(145, 3, 30, 1), .55, 1.2) * .55)
    return finish(c, h, m, 1.2) + (m,)
def cloth():
    m = 1.2; wv = np.sin(X * 2 * np.pi * 128) * np.sin(Y * 2 * np.pi * 128); f = fnoise(151, 2, 14, 1.2, ax=1.4, ay=.5); mid = fnoise(152, 8, 60, .9)
    h = f * .012 + mid * .002 ; c = mix(col('#8d8980'), col('#c2bdb1'), s01(f * .5 + mid * .4, -1, 1)); c *= (1 + mid * .05)[..., None]; c = mix(c, col('#75695a'), s01(fnoise(153, 3, 20, 1), .6, 1.3) * .5)
    return finish(c, h, m, 1.) + (m,)
def bark():
    m = 1.6; a = fnoise(161, 3, 40, .8, ax=.5, ay=2.2); b = fnoise(162, 10, 100, .7, ax=.5, ay=2); r_ = 1 - np.abs(a) * 1.4; h = r_ * .035 + b * .006
    c = mix(col('#3a3027'), col('#80705d'), s01(r_ + b * .2, .1, 1)); c = mix(c, col('#5c6440'), s01(fnoise(163, 2, 14, 1), .3, 1.2) * .4)
    return finish(c, h, m, 1.) + (m,)
def stoneface(e, A, B, C, lx, ly, seed, m, dark='#54514b', light='#7a766d', gapc='#3b362d', depth=.05, tilt=.05, warm='#75695a', cool='#5a6066', bev=.05, nf=None):
    fnoise = nf or globals()['fnoise']
    big = fnoise(seed, 2, 9, 1.2); mid = fnoise(seed + 1, 8, 60, 1.0); fine = fnoise(seed + 2, 20, 120, .8); e = e + fnoise(seed + 3, 12, 90, .8) * .010
    b = 1 - (1 - np.clip(e / bev, 0, 1)) ** 2.4; pits = s01(fnoise(seed + 4, 25, 100, .5), .7, 1.3); h = b * (depth + A * .015 + (B - .5) * lx * tilt + (C - .5) * ly * tilt + mid * .005 + fine * .0015 - pits * .006)
    g = 1 - s01(e, .001, .026); c = mix(col(dark), col(light), np.clip(A * .55 + .22 + big * .30 + mid * .16, 0, 1)); c = mix(c, col(warm), (B > .7) * .22); c = mix(c, col(cool), (B < .28) * .25); c *= (1 + fine * .05 - pits * .15)[..., None]
    c = mix(c, col(gapc), g * .66); ms = s01(big * .7 + fnoise(seed + 5, 4, 40, 1) * .55 + g * .8, .35, 1.1); c = mix(c, col('#4c5432') * (1 + fine * .12)[..., None], ms * (g * .7 + .22)); return c, h
def polar_noise(r0, m):
    from scipy.ndimage import map_coordinates
    def f(seed, lo, hi, beta=1.0):
        b = globals()['fnoise'](seed, lo, hi, beta); rr = r0 + Y * m
        def at(th): return map_coordinates(b, [rr * np.sin(th) / m * N, rr * np.cos(th) / m * N], order=1, mode='wrap')
        th = X * np.pi / 4; w = s01(X, .30, .70); return at(th) * (1 - w * .0) * 1.0 if False else (at(th) * (1 - s01(X, .8, 1.)) + at(th - np.pi / 4) * s01(X, .8, 1.))
    return f
def disc():
    """Polar: u = 45 Grad, v (unten nach oben in y) = Radius 3.2 .. 16.4"""
    r0, r1 = 3.2, 16.4; m = r1 - r0; Rr = r0 + Y * m; r = rng(171); pf = polar_noise(r0, m); th = X + pf(172, 2, 20, 1.2) * .035 / (Rr * np.pi / 4); Rw = Rr + pf(173, 3, 30, 1.1) * .035
    rings = np.array([3.2, 4.1, 4.85, 5.7, 6.5, 7.4, 8.25, 9.2, 10.1, 11.05, 12.0, 12.85, 13.05, 13.75, 13.95, 15.1, 16.4]); cnt = [3, 5, 6, 7, 7, 8, 9, 9, 11, 11, 12, 6, 8, 6, 8, 6]
    ro = np.clip(np.searchsorted(rings, Rw) - 1, 0, 15); arc = Rw * np.pi / 4; e = np.minimum(Rw - rings[ro], rings[ro + 1] - Rw); A, B, C, LX = (np.zeros((N, N)) for _ in range(4)); LY = Rw - (rings[ro] + rings[ro + 1]) / 2
    for a, k in enumerate(cnt):
        q = ro == a; w = np.cumsum(.7 + r.random(k) * .6); w /= w[-1]; u = (th[q] + r.random()) % 1; j = np.minimum(np.searchsorted(w, u), k - 1); l, hh = np.r_[0, w[:-1]][j], w[j]
        e[q] = np.minimum(e[q], np.minimum(u - l, hh - u) * arc[q]); A[q], B[q], C[q] = r.random(k)[j], r.random(k)[j], r.random(k)[j]; LX[q] = (u - (l + hh) / 2) * arc[q]
    # Speiche in der Mitte (u=.5)
    sd = np.abs(th - .5) * arc; sw = .62; sp = (sd < sw) & (Rw > 4.1) & (Rw < 12.85); seg = Rw / 1.35; es = np.minimum(sw - sd, np.minimum(seg % 1, 1 - seg % 1) * 1.35); si = seg.astype(int) % 32
    e = np.where(sp, es, np.where((Rw > 4.1) & (Rw < 12.85), np.minimum(e, np.abs(sd - sw)), e)); ra = r.random(32); A = np.where(sp, .75 + .25 * ra[si], A); B = np.where(sp, .5, B); LX = np.where(sp, 0, LX)
    c, h = stoneface(e, A, B, C, LX, LY, 174, m, tilt=.035, nf=polar_noise(r0, m)); g = np.abs(sd - .36); grv = sp * (1 - s01(g, .02, .06)); h -= grv * .02; c = mix(c, col('#3a352c'), grv * .7); h += sp * .02
    ch = (Rw > 12.85) & (Rw < 13.95); h -= ch * .012; tr = ((Rw > 12.85) & (Rw < 13.05)) | ((Rw > 13.75) & (Rw < 13.95)); c = mix(c, col('#7d6a48'), tr * .55); h += tr * .02
    return finish(c, h, m, .92, cav=.40) + (m,)
def arm():
    """u quer 12 m, v laengs 15 m"""
    r = rng(191); x = X * 12 + fnoise(192, 2, 20, 1.2) * .03; y = Y * 15 + fnoise(193, 2, 20, 1.2) * .03; ed = np.minimum(x, 12 - x); A, B, C, LX, LY = (np.zeros((N, N)) for _ in range(5)); e = np.full((N, N), 9.)
    def lay(q, a, b, rows, r):  # Spalte a..b mit Reihen quer
        ey, t, w, t3, ly, lx = courses(Y * 1.0, np.clip((x - a) / (b - a), 0, .9999), 1, rows, 1, 1, r); return
    cols = [(0, .85, 1.5), (.85, 1.9, 1.05), (1.9, 3.0, .85), (3.0, 4.05, .95), (4.05, 5.1, .8), (5.1, 5.45, 1.2), (5.45, 6.55, 1.25), (6.55, 6.9, 1.2), (6.9, 7.95, .9), (7.95, 9.0, .8), (9.0, 10.1, 1.0), (10.1, 11.15, .85), (11.15, 12, 1.5)]
    for a, b, L in cols:
        q = (x >= a) & (x < b) if 0 < a and b < 12 else (x < b if a == 0 else x >= a); k = int(15 / L); w = np.cumsum(.75 + r.random(k) * .5); w /= w[-1]; u = ((y[q] / 15) + r.random()) % 1; j = np.minimum(np.searchsorted(w, u), k - 1); l, hh = np.r_[0, w[:-1]][j], w[j]
        e[q] = np.minimum(np.minimum(x[q] - a if a else 9, b - x[q] if b < 12 else 9), np.minimum(u - l, hh - u) * 15); A[q], B[q], C[q] = r.random(k)[j], r.random(k)[j], r.random(k)[j]; LX[q] = x[q] - (a + b) / 2; LY[q] = (u - (l + hh) / 2) * 15
    c, h = stoneface(e, A, B, C, LX, LY, 194, 13.); rail = (np.abs(x - 5.275) < .11) | (np.abs(x - 6.725) < .11); c = mix(c, col('#5a4e3a'), rail * .8); h -= rail * .02; wear = s01(1.9 - np.abs(np.abs(x - 6) - 2.4), 0, 1.4); c *= (1 + .10 * wear)[..., None]; c = mix(c, col('#4b4a30'), s01(1.2 - ed, 0, 1.1) * s01(fnoise(199, 3, 40, 1), -.2, 1) * .5)
    return finish(c, h, 13., .95, cav=.42) + (13.,)
def pack(name, fns, q):
    cs, ns = [], []
    for f in fns:
        c, nx, ny, h, m = f(); L = c.mean((0, 1)); print(name, f.__name__, 'mittel', np.round(L, 2), flush=True)
        cs.append(c); ns.append(np.hstack([nx * .5 + .5, ny * .5 + .5, h]))
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(u8(np.vstack(cs))).save(OUT + name + '_c.webp', quality=q, method=6)
    Image.fromarray(u8(np.vstack(ns))).save(OUT + name + '_n.webp', quality=q - 6, method=6)
    pv = u8(np.hstack(cs[:4])); Image.fromarray(np.vstack([pv, u8(np.hstack((cs + [cs[0] * 0] * 8)[4:8]))])).resize((2048, 1024), Image.LANCZOS).save('/root/fw/shots/world/tex_' + name + '.jpg', quality=90)
if __name__ == '__main__':
    pack('ground', [flag, cobble, dirt, grass, scorch, rock], 80)
    pack('prop', [dressed, masonry, wood, metal, cloth, bark, disc, arm], 78)
    # allgemeines Rauschen: R grob, G mittel, B warp, verlustarm klein
    n = 256; a = [fnoise(200 + k, *b, n=n) for k, b in enumerate([(2, 12, 1.2), (4, 40, 1.0), (2, 60, 1.4)])]
    Image.fromarray((np.clip(np.dstack(a) * .5 + .5, 0, 1) * 255).astype(np.uint8)).save(OUT + 'noise.webp', quality=92, method=6)
