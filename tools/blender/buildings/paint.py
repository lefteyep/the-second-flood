"""Malt aus den gebackenen Datenkarten Grundfarbe (Alpha = Teammaske), Höhe, Rauheit, Metall. Farben in sRGB 0..1."""
import numpy as np
from core import *
def C(*a): return np.array(a, np.float32) / 255
def mix(a, b, t): t = np.asarray(t, np.float32); t = t[:, None] if t.ndim else t; return a * (1 - t) + b * t
def line(n, w): return 1 - sstep(0, w, np.abs(n))          # dünne Linie bei Nulldurchgang

def stone(d, warm, cool, mortar, moss=1., pit=1.):
    l, w, r = d['lc'], d['w'], d['rnd']; big = fbm(w, 2.6, 1); med = fbm(l, .55, 2); fine = fbm(l, .13, 3)
    c = mix(warm, cool, np.clip(r * 1.0 + .35 * big, 0, 1)); v = 1 + (((r * 7.13) % 1) - .5) * .24 + .07 * med + .045 * fine
    c = c * v[:, None]; crack = line(fbm(l, .8, 4) + .05 * fine, .022) * sstep(.12, .5, fbm(l, 1.6, 5)); c = mix(c, c * .5, crack * .45)
    pits = sstep(.5, .8, fbm(l, .09, 0)) * pit; c = mix(c, c * .72, pits * .55)
    c = mix(c, np.minimum(c * 1.32 + .03, 1), d['edge'] * (.55 + .45 * sstep(-.4, .3, fine)) * .62)
    st = fbm(w * [1, .1, 1], .42, 5); c = mix(c, c * [.74, .72, .68], sstep(.15, .8, st) * .5 * (1 - np.clip(d['n'][:, 1], 0, 1)))
    low = 1 - sstep(.1, 1.9, w[:, 1] + .7 * big); c = mix(c, c * [.70, .67, .62], low * .60)
    m = sstep(.12, .45, fbm(w, .8, 3) + .30 * low + .24 * np.clip(d['n'][:, 1], 0, 1) + .35 * (d['ao2'] < .55) - .56) * moss
    mc = mix(C(70, 80, 48), C(98, 102, 62), np.clip(.5 + fine, 0, 1)); c = mix(c, mc * (1 + .25 * fine)[:, None], m * .46)
    mo = d['aux'] < -.5; mc = mortar * (1 + .16 * fine + .1 * med)[:, None]; c = np.where(mo[:, None], mix(mc, C(70, 78, 44), m * .8), c)
    h = .010 * fine + .012 * med - .014 * crack - .010 * pits + .006 * m
    return c, h, .86 - .08 * d['edge'], 0 * r

def wood(d, a, b, grey, cut):
    l, w, r = d['lc'], d['w'], d['rnd']; q = l * [.09, 1, 1]; g = fbm(q, .075, 1); g2 = fbm(q, .22, 2); big = fbm(w, 1.8, 3)
    c = mix(a, b, np.clip(.5 + 1.1 * (r - .5) + .35 * g2 + .2 * big, 0, 1)); c = c * (1 + .22 * g)[:, None]
    cr = line(g2 + .12 * g, .05) * sstep(-.1, .4, fbm(q, .7, 4)); c = mix(c, c * .38, cr * .85)
    up = np.clip(d['n'][:, 1], 0, 1); c = mix(c, grey * (1 + .2 * g)[:, None], np.clip(.42 * up + .2 * big, 0, .6)); c = mix(c, np.minimum(c * 1.6 + .04, 1), d['edge'] * .55 * (.6 + .4 * g))
    k = np.clip(d['aux'], 0, 1) * (1 - .45 * sstep(0, .6, big)); c = mix(c, cut * (1 + .2 * g2 + .12 * g)[:, None], k * .8)
    un = d['aux'] < -.25; c = np.where(un[:, None], c * .4, c)
    low = 1 - sstep(.0, 1.1, w[:, 1] + .4 * big); c = mix(c, c * [.58, .55, .5], low * .7)
    return c, .012 * g + .016 * g2 - .02 * cr, .82 - .06 * d['edge'], 0 * r

def iron(d, base, bright, rust, metal=.62, rustk=1.):
    l, w, r = d['lc'], d['w'], d['rnd']; f = fbm(l, .1, 1); m = fbm(l, .4, 2); big = fbm(w, 1.2, 3)
    c = base * (1 + .3 * (r - .5) + .22 * m + .1 * f)[:, None]; dent = sstep(.35, .75, fbm(l, .17, 4)); c = mix(c, c * .72, dent * .7); c = c * (.42 + .58 * sstep(.35, .95, d['ao1']))[:, None]; pat = sstep(.1, .7, fbm(w, .45, 2) + .4 * f); c = mix(c, c * [.80, .74, .68], pat * .6)
    ru = sstep(.28, .75, big * .6 + .35 * f + .45 * (1 - d['ao1'])) * rustk; c = mix(c, rust * (1 + .4 * f)[:, None], ru * .55)
    e = d['edge'] * (.6 + .4 * sstep(-.3, .3, f)); c = mix(c, bright, e * .72); sc = line(fbm(l * [1, .15, 1], .3, 5), .015) * .4; c = mix(c, bright, sc * (1 - ru) * .5)
    return c, .009 * f + .010 * m - .022 * dent, .70 + .22 * ru - .20 * e + .10 * f + .10 * pat, metal * (1 - .75 * ru) * (1 - .3 * pat)

def paint_all(D):
    """D: Karten als flache Felder (n,...) -> base(n,3), mask, height, rough, metal, emis(n,3)"""
    n = len(D['mat']); mat = np.rint(D['mat']).astype(int); base = np.zeros((n, 3), np.float32); hgt = np.zeros(n, np.float32); ro = np.ones(n, np.float32); me = np.zeros(n, np.float32); em = np.zeros((n, 3), np.float32); mask = np.clip(D['mask'], 0, 1).astype(np.float32).copy()
    for m in np.unique(mat):
        i = np.where(mat == m)[0]; d = {k: v[i] for k, v in D.items()}; l, w, r = d['lc'], d['w'], d['rnd']; E = 0.
        d['edge'] = np.clip(d['edge'], 0, 1); d['aux'] = np.clip(d['aux'], -1, 1)
        if m == STONE: c, h, a, b = stone(d, C(190, 183, 167), C(170, 172, 171), C(112, 105, 92))
        elif m == ROCK: c, h, a, b = stone(d, C(134, 126, 114), C(108, 111, 116), C(74, 67, 58), .8)
        elif m == ASH: c, h, a, b = stone(d, C(84, 72, 62), C(58, 56, 58), C(44, 40, 36), 0.)
        elif m == STATUE:
            c, h, a, b = stone(d, C(184, 179, 166), C(168, 169, 166), C(96, 89, 77), .5, .4); c = mix(c, C(92, 86, 70) * (1 + .2 * fbm(l, .2, 1))[:, None], np.clip((.80 - d['ao1']) * 1.7, 0, .8)); h = h * .5
        elif m == EARTH: c = mix(C(96, 74, 50), C(70, 54, 38), np.clip(.5 + fbm(l, .4, 1), 0, 1)); h, a, b = .02 * fbm(l, .15, 2), .95 + 0 * r, 0 * r
        elif m == TILE:
            f = fbm(l, .09, 1); s = fbm(l * [1, .16, 1], .09, 2); g = fbm(l, .5, 3); big = fbm(w, 1.9, 4); v = .56 + .15 * (r - .5) + .10 * (((r * 5.7) % 1) - .5) + .025 * f + .04 * s + .02 * g + .05 * big
            v = v * (1 - .34 * sstep(.0, .5, 1 - d['ao1'])); v = v + d['edge'] * (.13 + .06 * f); c = np.repeat(np.clip(v, .16, .98)[:, None], 3, 1); c = c * mix(C(255, 250, 240), C(238, 246, 255), r)
            li = sstep(.45, .95, fbm(w, .5, 5) + .35 * (1 - d['ao1'])); c = c * (1 - .26 * li)[:, None]; mask[i] *= 1 - .12 * li      # Wetterspuren nur dunkler, nie heller
            wear = d['edge'] * sstep(.0, .5, f + .3 * big); c = mix(c, C(176, 172, 164), wear * .16); mask[i] *= 1 - .10 * wear
            h, a, b = .005 * f + .006 * s, .60 + .1 * f + .2 * li, 0 * r
        elif m == WOOD: c, h, a, b = wood(d, C(110, 80, 57), C(70, 53, 41), C(132, 118, 100), C(160, 130, 94))
        elif m == LIVEWOOD: c, h, a, b = wood(d, C(128, 104, 82), C(94, 78, 66), C(160, 150, 134), C(206, 176, 128))
        elif m == IRON: c, h, a, b = iron(d, C(84, 86, 90), C(166, 168, 172), C(104, 68, 46), .30, .9)
        elif m == SILVER: c, h, a, b = iron(d, C(176, 184, 196), C(244, 246, 250), C(96, 92, 84), .5, .5)
        elif m == GOLD: c, h, a, b = iron(d, C(178, 136, 66), C(246, 218, 146), C(92, 74, 44), .7, .6)
        elif m == BONE:
            f = fbm(l, .1, 1); g = fbm(l * [.2, 1, 1], .16, 2); big = fbm(w, 1.4, 3); c = mix(C(222, 206, 170), C(190, 166, 120), np.clip(.35 + .5 * big + .3 * g, 0, 1)); cr = line(fbm(l * [.3, 1, 1], .5, 4) + .1 * f, .03) * sstep(-.1, .4, big + .2)
            c = mix(c, C(96, 70, 44), cr * .7); c = mix(c, C(112, 84, 54), np.clip((.86 - d['ao1']) * 1.6, 0, .75)); c = mix(c, C(248, 240, 218), d['edge'] * .5); c = c * (1 + .06 * f)[:, None]; c = mix(c, C(118, 88, 56) * (1 + .3 * f)[:, None], .7 * (1 - sstep(.3, 2.2, w[:, 1] + .5 * big)) + 0.)
            h, a, b = .006 * g - .014 * cr, .5 + .2 * cr, 0 * r
        elif m in (HIDE, CLOTH):
            f = .6 * fbm(l * [2.0, .34, 1], .085, 1) + .4 * fbm(l * [2.6, .4, 1], .05, 4); g = fbm(l, .35, 2); big = fbm(l, 1.1, 3); fold = d['aux']
            if m == HIDE: c = mix(C(132, 104, 75), C(78, 60, 46), np.clip(.5 + .6 * big + .8 * (r - .5), 0, 1)) * (1 + .24 * f + .16 * g)[:, None]
            else: c = np.repeat((.66 + .05 * f + .06 * g + .06 * big)[:, None], 3, 1)
            c = c * (1 + .42 * fold)[:, None]; e = d['edge']
            c = mix(c, C(74, 58, 42), np.clip(e * .75 + .3 * sstep(.4, .8, g) - .15, 0, .8) * .7)
            if m == CLOTH: mask[i] *= 1 - np.clip(e * .7 + .25 * sstep(.4, .8, g) - .2, 0, .75)
            h, a, b = (.006 if m == HIDE else .003) * f + .006 * g, .92 + 0 * r, 0 * r
        elif m == ROPE:
            s = np.sin(l[:, 0] * 95 + np.arctan2(l[:, 2] % .06 - .03, l[:, 1] % .06 - .03) * 2); f = fbm(l, .1, 1); c = mix(C(158, 128, 84), C(104, 80, 52), np.clip(.5 + .5 * f, 0, 1)) * (1 + .16 * s)[:, None]; h, a, b = .004 * s, .92 + 0 * r, 0 * r
        elif m == GLOW:
            f = fbm(l, .14, 1); t = np.clip(d['aux'] + .45 * f, 0, 1); c = mix(C(52, 24, 14), C(255, 150, 50), t); E = mix(C(60, 10, 2), C(255, 150, 40), t) * t[:, None]; h, a, b = .01 * f, .9 + 0 * r, 0 * r
        elif m == CRYSTAL:
            f = fbm(l, .3, 1); t = np.clip(.5 + .5 * f + .5 * d['edge'], 0, 1); c = mix(C(70, 110, 140), C(200, 236, 250), t); E = c * (.25 + .3 * t)[:, None]; h, a, b = .004 * f, .25 + 0 * r, 0 * r
        elif m == LEAF:
            f = fbm(l, .1, 1); g = fbm(w, .8, 2); c = mix(C(64, 86, 42), C(124, 132, 62), np.clip(.5 + .5 * g + .6 * (r - .5), 0, 1)) * (1 + .3 * f)[:, None]; c = mix(c, C(168, 172, 96), d['edge'] * .4); h, a, b = .008 * f, .85 + 0 * r, 0 * r
        elif m == VOID: c = np.repeat((C(26, 22, 19)[None]), len(i), 0) * (1 + .3 * fbm(l, .2, 1))[:, None]; h, a, b = 0 * r, .95 + 0 * r, 0 * r
        else: c = np.full((len(i), 3), .6); h, a, b = 0 * r, .8 + 0 * r, 0 * r
        if m not in (TILE, CLOTH, HIDE) and mask[i].max() > .01:               # Kriegsbemalung / Farbe auf Holz, Eisen, Stein
            f = fbm(l * [.35, 1, 1], .16, 5); k = mask[i] * sstep(-.42, -.1, f - .7 * d['edge'] + .1); v = np.repeat((.68 + .12 * f)[:, None], 3, 1) * (.75 + .25 * d['ao1'])[:, None]; c = mix(c, v, k * .9); mask[i] = k * .92; b = b * (1 - k); a = a * (1 - k) + .75 * k
        if m == HIDE: mask[i] *= .85
        base[i] = c; hgt[i] = h; ro[i] = a; me[i] = b; em[i] = E
    # Licht nur sanft: oben hell, unten dunkel, Fugen und Ecken dunkel
    y = D['w'][:, 1] / max(D['ymax'][0], 1); g = .89 + .17 * sstep(-.05, .85, y); up = .94 + .10 * np.clip(D['n'][:, 1], -1, 1)
    ao = np.clip(D['ao1'], 0, 1) ** .9 * (.30 + .70 * np.clip(D['ao2'], 0, 1) ** .8); shade = (.66 + .34 * ao) * g * up; em_ = em.max(1) > .02
    tint = np.stack([ao * .06 + .94, ao * .10 + .90, ao * .12 + .88], 1); base = np.where(em_[:, None], base, base * shade[:, None] * tint)
    return np.clip(base, 0, 1), np.clip(mask, 0, 1), hgt, np.clip(ro, .08, 1), np.clip(me, 0, 1), np.clip(em, 0, 1), ao
