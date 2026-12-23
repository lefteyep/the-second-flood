"""kit.mats: hand-painted looking materials, evaluated per texel in numpy.  Colours are sRGB 0..1.
fn(c, **params) gets the context c (arrays over the texels of this material) and returns dict(col, rough, metal, h[, emis, team]).
c.P position, c.N normal, c.uv metres along the surface, c.edge metres to the open border, c.t 0..1 along the part,
c.curv edge/groove value about -1..1 (fine), c.big same but broad, c.ao 0..1 ambient occlusion, c.H figure height, c.sz scale of details (1 = human)."""
import numpy as np
from .core import *

def C(x):
    "colour from '#rrggbb' or tuple"
    return np.array([int(x[i:i+2], 16) / 255 for i in (1, 3, 5)]) if isinstance(x, str) else np.asarray(x, float)
def mix(a, b, t): t = np.asarray(t)[..., None] if np.ndim(t) else t; return a + (b - a) * t
def val(col, k): return col * np.asarray(k)[..., None]
def scratches(P, seed=0, dens=.5, L=.09, w=.0011):
    "thin straight scratches in three directions, 0..1"
    s = 0; g = np.random.default_rng(seed + 11)
    for i in range(3):
        R = np.linalg.qr(g.normal(size=(3, 3)))[0]; q = P @ R; n = noise(q * [1 / L, 1 / .016, 1 / .016], 1., 5 * i + seed); m = noise(q, .10, 9 + i + seed); g_ = noise(q * [1 / .3, 1 / .0085, 1 / .0085], 1., 31 * i + seed)
        s = np.maximum(s, sstep(1.9 - dens, 2.3 - dens, g_) * sstep(.0, .8, m) * sstep(-.3, .6, n))
    return s

def steel(c, col='#8F98A4', rough=.34, wear=1., dent=1., dirt=.5, rust=.0, hammered=0., metal=.88, light=(.90, .93, .97), scr=1., grad=.42):
    P = c.P; big = fbm(P, .16, 3); mid = fbm(P, .035, 3, off=4); col = np.broadcast_to(C(col), P.shape)
    tl = c.t - .5 if np.ptp(c.t) > .2 else -.45 * c.N[:, 2]                                      # every plate: light upper edge, dark lower edge
    o = val(col, (1 + .055 * big + .04 * mid) * (1 - grad * tl))
    o = mix(o, col * A(.62, .66, .74), sstep(.2, 1.7, -mid + big * .5) * .45)                                # darker smoky tempering
    cav = np.clip(-c.curv * 1.2, 0, 1) + .5 * np.clip(-c.big, 0, 1); o = mix(o, C('#23242A'), np.clip(cav * .75 + (1 - c.ao) * .55 * dirt, 0, .85))
    e = sstep(.25, .85, c.curv * wear + .22 * mid * (c.curv > .1)); o = mix(o, C(light), e * .85)
    s = scratches(P / c.sz, 0, .35 + .25 * wear) * scr; o = mix(o, C(light), s * .45); pit = sstep(1.5, 2.3, fbm(P, .012 * c.sz, 2, off=8)) * .7
    o = mix(o, C('#33302F'), pit * .45); h = -.00045 * s - .0004 * pit + .0009 * dent * c.sz * noise(P, .05 * c.sz, 3) - .0011 * dent * c.sz * sstep(1.1, 2.3, noise(P, .032 * c.sz, 21))
    if hammered: n1 = noise(P, .017 * c.sz, 2); h = h + .0011 * hammered * c.sz * np.abs(n1); o = val(o, 1 + .10 * hammered * (np.abs(n1) - .7))
    r = rough + .07 * big + .06 * mid + .18 * (cav > .3) * dirt - .10 * e + .1 * pit
    if rust:
        k = sstep(.9 - rust, 2.1 - rust, fbm(P, .05 * c.sz, 4, .65, 7) + 1.0 * np.clip(cav, 0, 1) - 1.2 * e + .4 * (1 - c.ao)); o = mix(o, mix(np.broadcast_to(C('#5A3424'), P.shape), C('#8A4E2C'), sstep(-1, 1.5, fbm(P, .02, 2, off=3))), k * .72); r = r + .3 * k; m = metal * (1 - .75 * k)
    else: m = np.full(len(P), metal)
    return dict(col=o, rough=np.clip(r, .16, .9), metal=np.clip(m - .35 * np.clip(cav, 0, 1), 0, 1), h=h)
def iron(c, col='#54565B', **k): return steel(c, **{**dict(col=col, rough=.47, wear=1.05, dent=1.6, rust=.35, hammered=.9, metal=.80, light=(.70, .71, .73), dirt=.8), **k})
def gold(c, col='#C79A4B', **k): return steel(c, **{**dict(col=col, rough=.32, wear=1.0, dent=.5, metal=.90, light=(1., .88, .62), scr=.6), **k})
def bronze(c, col='#A67838', **k):
    r = gold(c, col=col, light=(.95, .78, .48), **k); v = sstep(.6, 1.8, fbm(c.P, .06, 3, off=2) + 1.2 * np.clip(-c.curv, 0, 1)); r['col'] = mix(r['col'], C('#4C6B58'), v * .4); r['rough'] = np.clip(r['rough'] + .25 * v, 0, 1); return r

def leather(c, col='#523C2C', rough=.62, wear=1., grain=1., light='#92745A', oil=.3):
    P = c.P; b = fbm(P, .12, 3); m = fbm(P, .022 * c.sz, 3, off=3); o = val(np.broadcast_to(C(col), P.shape), 1 + .10 * b + .07 * m); cav = np.clip(-c.curv, 0, 1)
    o = mix(o, C(col) * A(.38, .34, .36), np.clip(cav * .8 + (1 - c.ao) * .5, 0, .85)); e = sstep(.2, .85, c.curv * wear + .25 * m * (c.curv > .1)); e = np.maximum(e, .5 * sstep(.007, .001, c.edge) * sstep(-.8, .8, m)); o = mix(o, C(light), e * .62)
    s = scratches(P / c.sz, 5, .3); o = mix(o, C(light), s * .3); cr = np.abs(noise(P, .0075 * c.sz, 6)); h = grain * c.sz * (.00035 * cr + .0008 * m) - .0004 * s
    return dict(col=o, rough=np.clip(rough + .1 * m - .12 * oil * (b > .4) - .1 * e, .25, 1), metal=np.zeros(len(P)), h=h)

def wood(c, col='#6B4A2E', rough=.72, plank=0., axis=None, wear=1., light='#A07C52', ring=.010):
    "grain runs along c.uv v (or `axis` in space); plank = board width in metres (0 = one piece)"
    P = c.P; gu, gv = (c.uv[:, 0], c.uv[:, 1]) if axis is None else (lambda F: (P @ F[:, 0], P @ F[:, 2]))(frame(axis, X if abs(unit(axis)[0]) < .8 else Z))
    if plank: idx = np.floor(gu / plank); fr = gu / plank - idx; gap = np.minimum(fr, 1 - fr) * plank; j = np.sin(idx * 78.2 + 1.3)
    else: idx = 0; gap = np.full(len(P), 1.); j = 0
    q = np.stack([gu / ring + j * 3, gv / (ring * 14) + j * 7, P[:, 2] * 0 + 1.5], 1); w = noise(np.c_[gu / .06, gv / .3, gu * 0 + j], 1., 2); g = noise(q + np.c_[w * .8, w * 0, w * 0], 1.); f = noise(q * [3.1, 1.6, 1], 1., 4); b = fbm(P, .15, 2)
    o = val(np.broadcast_to(C(col), P.shape), 1 + .10 * b + .15 * j + .16 * g + .07 * f); o = mix(o, C(col) * .42, np.clip(sstep(.7, 2, g) * .55 + sstep(.0035, .0008, gap) * .9 + np.clip(-c.curv, 0, 1) * .6 + (1 - c.ao) * .45, 0, .9))
    e = sstep(.2, .9, c.curv * wear + .3 * f * (c.curv > .1)); o = mix(o, C(light), e * .6); return dict(col=o, rough=np.clip(rough + .08 * g, 0, 1), metal=np.zeros(len(P)), h=.0006 * c.sz * g + .0003 * f - .0022 * sstep(.0045, .0005, gap))

def cloth(c, col='#8C8577', rough=.88, team=0., weave=0., wear=.6, dirt=.6, light=1.18, stripe=None):
    "team=1: painted as neutral light grey, takes the team colour"
    P = c.P; base = np.broadcast_to(A(.69, .69, .70) if team else C(col), P.shape); b = fbm(P, .14, 3); m = fbm(P, .03, 3, off=5); o = val(base, 1 + .045 * b + .04 * m)
    fold = np.clip(c.big * .9 + c.curv * .35, -1, 1); o = val(o, 1 + .17 * np.clip(fold, 0, 1) + .42 * np.clip(fold, -1, 0)); o = val(o, 1 - .50 * (1 - c.ao)); dk = np.clip(-c.curv, 0, 1); o = val(o, 1 - .3 * dk)
    o = mix(o, np.clip(base * light, 0, 1), sstep(.35, 1., c.curv + .2 * m) * .5 * wear); w = np.zeros(len(P)); T = np.full(len(P), float(team))
    fr = sstep(.022, .0, c.edge + .010 * m) * wear * .5; o = val(o, 1 - .28 * fr)
    d = dirt * sstep(.30 * c.H, .05 * c.H, c.z + .05 * m) * (.55 + .3 * b); d = np.clip(d, 0, .7); o = mix(o, C('#4A3D30'), d); T = T * (1 - .75 * d)
    if weave:
        a, v = c.uv[:, 0], c.uv[:, 1]; k = 2 * np.pi / (.016 * c.sz); w = weave * .0005 * c.sz * (np.sin(a * k) * np.sin(v * k))
    return dict(col=o, rough=np.clip(rough + .04 * m, 0, 1), metal=np.zeros(len(P)), h=w + .0007 * m + .0002 * noise(P, .008 * c.sz, 3), team=T)
def quilt(c, col='#6E6252', size=.055, team=0., depth=.006, stud=None, **k):
    "padded gambeson: diamonds"
    r = cloth(c, col=col, team=team, **k); s = size * c.sz; a, v = c.uv[:, 0] / s, c.uv[:, 1] / s; p, q = a + v * .8, a - v * .8; d = np.minimum(np.abs(p - np.round(p)), np.abs(q - np.round(q))); puff = np.sqrt(np.clip(d * 2, 0, 1)); r['h'] = r['h'] + depth * puff; r['col'] = val(r['col'], .60 + .46 * sstep(0, .30, d)); 
    if stud: x = np.hypot(p - np.round(p), q - np.round(q)); m = x < .11; r['h'] = r['h'] + .003 * np.sqrt(np.clip(1 - (x / .11) ** 2, 0, 1)); r['col'][m] = C(stud) * (.7 + .4 * sstep(.11, .02, x[m]))[:, None]; r['metal'] = np.where(m, .85, r['metal']); r['rough'] = np.where(m, .35, r['rough']); r['team'] = np.where(m, 0, r['team'])
    return r
def mail(c, col='#80858C', size=.0125, rough=.42, dark='#1B1C20', rust=.15):
    "chain mail: overlapping ring rows"
    s = size * c.sz; a, v = c.uv[:, 0] / s, c.uv[:, 1] / s * 1.25; row = np.floor(v); H = np.zeros(len(a)); 
    for dr in (0, 1):
        r = row + dr; x = a + .5 * (r % 2); x = x - np.round(x); y = (v - r) ; d = np.hypot(x, y * .9); ring = np.sqrt(np.clip(1 - ((d - .40) / .17) ** 2, 0, 1)); H = np.maximum(H, ring * (.75 + .25 * np.where(dr, 1, .6)))
    big = fbm(c.P, .10, 3); o = mix(np.broadcast_to(C(dark), c.P.shape), C(col), sstep(.05, .75, H)); o = val(o, 1 + .10 * big); o = val(o, 1 - .55 * (1 - c.ao)); o = val(o, 1 + .3 * np.clip(c.big, 0, 1) + .3 * np.clip(c.big, -1, 0)); k = sstep(1.2 - rust, 2.4 - rust, fbm(c.P, .06, 3, off=5)); o = mix(o, C('#5C3C2A'), k * .5)
    return dict(col=o, rough=np.clip(rough + .3 * (1 - H) + .05 * big, 0, 1), metal=.85 * sstep(.1, .6, H), h=.0024 * c.sz * H)
def scale(c, col='#5D6066', size=.032, metal=.8, rough=.42, light='#B9BDC4', **k):
    "scale or lamellar armour"
    s = size * c.sz; a, v = c.uv[:, 0] / s, c.uv[:, 1] / s * 1.5; row = np.floor(v); best = np.zeros(len(a)); sh = np.zeros(len(a)); idn = np.zeros(len(a))
    for dr in (1, 0):
        r = row + dr; x = a + .5 * (r % 2); ix = np.round(x); x = x - ix; y = v - r + 1.0; inside = (np.abs(x) < .5) & (y > (np.hypot(x * 1.0, 0) ** 2) * 1.4 - .0); hgt = .3 + .7 * (1 - np.clip(y / 2, 0, 1)); e = np.minimum((.5 - np.abs(x)) * 2, y - 1.4 * x * x); w = inside; best = np.where(w, hgt * .8 + .2 * sstep(0, .2, e), best); sh = np.where(w, sstep(0, .22, e), sh); idn = np.where(w, np.sin(ix * 12.9 + r * 78.2), idn)
    r = steel(c, col=col, metal=metal, rough=rough, light=C(light), hammered=.3, **k); r['col'] = val(r['col'], (.42 + .62 * sh) * (1 + .10 * idn)); r['h'] = r['h'] + .004 * c.sz * best; return r

def skin(c, col='#C08E6F', rough=.56, blush='#B4614C', dark='#5E3A30', light=1.14, marks=0., wart=0., spots=None, vein=0., crease=1.):
    "crease = darkness of folds and sockets (faces of women, elves: .45)"
    P = c.P; b = fbm(P, .13, 3); m = fbm(P, .035, 3, off=6); f = noise(P, .0065 * c.sz, 2); base = np.broadcast_to(C(col), P.shape); o = val(base, 1 + .045 * b + .045 * m + .018 * f)
    o = mix(o, C(blush), np.clip(.10 + .09 * m, 0, .3)); cr = np.clip(-c.curv * .9 - c.big * .5, 0, 1); o = mix(o, C(dark), np.clip(cr * .72 + (1 - c.ao) * .42, 0, .82) * crease); hi = np.clip(c.big * .75 + c.curv * .35, 0, 1); o = mix(o, np.clip(base * light + .02, 0, 1), hi * .62)
    if spots is not None: k = sstep(.75, 1.25, fbm(P, .055 * c.sz, 3, off=12)); o = mix(o, C(spots), k * .5)
    h = .00035 * c.sz * f + .0006 * m
    if wart: k = sstep(1.9, 2.5, noise(P, .018 * c.sz, 9)); h = h + .002 * wart * k; o = val(o, 1 + .08 * k)
    if vein: k = np.exp(-(noise(P * [1, 1, .45], .035 * c.sz, 15) / .07) ** 2) * sstep(.2, 1., noise(P, .12, 17)); h = h + .0011 * vein * k; o = mix(o, C(dark), .14 * k * vein)
    if marks: s = scratches(P / c.sz, 40, .1, .05); o = mix(o, C(blush) * .8, s * .55 * marks); h = h - .0008 * s * marks
    return dict(col=o, rough=np.clip(rough + .05 * m - .10 * hi + .12 * cr, 0, 1), metal=np.zeros(len(P)), h=h)
def _orc_zones(c):
    """soft masks 0..1 on a Body for the orc skin: hand, joint (elbows, knees, knuckles), ear, lip, nose, eye (sockets), back.  All zero when the figure has no body"""
    n = len(c.P); z = {k: np.zeros(n) for k in ('hand', 'joint', 'ear', 'lip', 'nose', 'eye', 'back', 'foot')}; b = getattr(c, 'body', None)
    if b is None or not hasattr(b, 'J'): return z
    P = c.P.astype(float); N = c.N; J = b.J; H = b.H
    for S in 'LR':
        w, e = J['wrist.' + S], J['elbow.' + S]; d = unit(w - e); q = P - w; near = sstep(.17 * H, .12 * H, np.linalg.norm(q, axis=1)); hand = sstep(-.02, .045, q @ d) * near; z['hand'] = np.maximum(z['hand'], hand); r = .036 * H * b.p['arm'] ** .7
        z['joint'] = np.maximum(z['joint'], np.exp(-(np.linalg.norm(P - e, axis=1) / (r * 1.25)) ** 2) * sstep(-.1, .7, N[:, 1])); k = J['knee.' + S]; z['joint'] = np.maximum(z['joint'], .8 * np.exp(-(np.linalg.norm(P - k, axis=1) / (.050 * H * b.p['leg'] ** .7)) ** 2) * sstep(.1, .8, -N[:, 1])); z['joint'] = np.maximum(z['joint'], hand * sstep(.15, .6, c.big + .4 * c.curv) * .8); a = J['ankle.' + S]; z['foot'] = np.maximum(z['foot'], sstep(.07 * H, .02 * H, P[:, 2]) * sstep(.02, .14, a[1] - P[:, 1]))
    heads = [(J['crown'], b.Rhead, b.hs, 1)] if not getattr(b, 'twin', None) else [(o + R @ (J['crown'] - J['head']) * k, R, b.hs * k, sx) for sx, R, o, k in b.twin]
    for cr, R, u, sx in heads:
        q = (P - cr) @ R / u; x, y, h = np.abs(q[:, 0]), q[:, 1], q[:, 2] + 1; m = (h > -.05) & (h < 1.2) & (x < .8) & (np.abs(y) < .75); f = lambda cx, cy, cz, rx, ry, rz: np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((h - cz) / rz) ** 2)) * m
        z['ear'] = np.maximum(z['ear'], sstep(.31, .44, x) * sstep(.25, .35, h) * sstep(-.2, -.05, y) * m); z['lip'] = np.maximum(z['lip'], np.clip(f(0, -.43, .197, .135, .12, .040) * 1.3, 0, 1)); z['nose'] = np.maximum(z['nose'], f(0, -.49, .35, .10, .10, .07)); z['eye'] = np.maximum(z['eye'], np.clip(f(.115, -.36, .480, .095, .12, .062) * 1.2, 0, 1))
    z['back'] = sstep(.1, .8, N[:, 1]) * sstep(.55 * H, .75 * H, P[:, 2]); return z
def orcskin(c, col='#5D5C30', **k):
    """thick olive hide: leather creases, pores, veins, old scars, blotches; warm dark hands, elbows, knees, ears and lips.
    k: everything skin() takes (blush dark light rough wart vein marks spots crease) + leather = depth of the creases, zones = strength of the warm areas"""
    p = {**dict(blush='#6E4A2C', dark='#201E0D', light=1.36, rough=.70, wart=.5, vein=.55, marks=.7, spots=None, crease=1., leather=1., zones=1.), **k}; P = c.P; s = c.sz; n = len(P); base = np.broadcast_to(C(col), P.shape); Zn = _orc_zones(c)
    b = fbm(P, .17, 3); m = fbm(P, .045 * s, 3, off=6); q = P + .010 * s * np.stack([noise(P, .05 * s, 41), noise(P, .05 * s, 47), noise(P, .05 * s, 53)], 1)
    # blotches: ochre and a colder dark green side by side, never one flat colour
    o = val(base, 1 + .08 * b + .07 * m); o = mix(o, base * A(1.16, .99, .80), sstep(.1, 1.5, fbm(P, .085 * s, 3, off=21)) * .55); o = mix(o, base * A(.70, .82, .80), sstep(.2, 1.6, fbm(P, .11 * s, 3, off=33)) * .60)
    if p['spots'] is not None: o = mix(o, C(p['spots']), sstep(.75, 1.25, fbm(P, .055 * s, 3, off=12)) * .5)
    # hide: a net of creases (two sizes) with raised cells between them, pores
    n1 = np.abs(noise(q, .021 * s, 61)); n2 = np.abs(noise(q, .0095 * s, 67)); net = np.exp(-(n1 / .16) ** 2); fine = np.exp(-(n2 / .20) ** 2); mask = .12 + .88 * sstep(.0, 1.3, noise(P, .055 * s, 71)); L = p['leather']
    pore = sstep(1.0, 1.9, noise(P, .0068 * s, 73)); h = L * s * (-.00085 * net * mask - .00042 * fine - .0006 * pore + .0007 * m); o = val(o, 1 - L * (.20 * net * mask + .11 * fine + .16 * pore))
    # sculpted light: recesses fall to a warm near black, the crown of a muscle is pale and dry
    cr = np.clip(-c.curv * 1.05 - c.big * 1.0, 0, 1); shade = np.clip((cr * .92 + (1 - c.ao) * .46) * p['crease'], 0, .80); hi = np.clip(c.big * .95 + c.curv * .40 + .16 * c.N[:, 2] + .10 * m, 0, 1); o = mix(o, np.clip(base * A(1.02, 1., .97) * p['light'] + .02, 0, 1), hi * .62)
    o = mix(o, C(p['blush']), np.clip(.08 + .07 * m + .25 * cr, 0, .32)); g = p['zones']
    if p['wart']: w = sstep(1.9, 2.5, noise(P, .017 * s, 9)); h = h + .0019 * p['wart'] * w * s; o = mix(o, C(p['blush']) * 1.05, w * .35 * p['wart'])
    if p['vein']: v = np.exp(-(noise(q * [1, 1, .42], .034 * s, 15) / .065) ** 2) * sstep(.1, .9, noise(P, .12, 17)) * (1 - Zn['eye']); h = h + .0016 * p['vein'] * v * s; o = mix(o, base * A(.62, .78, .62), .42 * v * p['vein'])
    # warm, worn areas
    t = np.clip(.78 * Zn['hand'] * (.75 + .25 * m) + .85 * Zn['joint'] + .60 * Zn['ear'] + .55 * Zn['nose'] + .45 * Zn['foot'], 0, .9) * g; o = mix(o, C('#5B4C26') * (1 + .10 * m[:, None]), t * .60); o = mix(o, C('#54301F'), Zn['lip'] * .72 * g); o = mix(o, C('#2C1D12'), Zn['eye'] * .62 * g); o = val(o, 1 - .16 * Zn['back'] * g)
    if p['marks']:      # a few long healed cuts: pale ridge with a sore border
        a = scratches(P / s, 40, .1, .05); g_ = np.zeros(n); w_ = np.zeros(n)
        for i, (sc, off) in enumerate(((.20, 81), (.23, 97))): R = np.linalg.qr(np.random.default_rng(off).normal(size=(3, 3)))[0]; x = (P @ R) / (sc * s); d = noise(x * [.55, 1.7, 1.7], 1., off) * .055; gate = sstep(1.25, 1.75, noise(P, .115 * s, off + 4)); g_ = np.maximum(g_, np.exp(-(d / .0032) ** 2) * gate); w_ = np.maximum(w_, np.exp(-(d / .0085) ** 2) * gate)
        o = mix(o, C('#6B3F2C'), w_ * .55 * p['marks']); o = mix(o, C('#A89A72'), g_ * .75 * p['marks']); h = h + (.0011 * g_ - .0008 * w_) * s * p['marks'] - .0007 * a * p['marks']; o = mix(o, C(p['blush']) * .8, a * .4 * p['marks'])
    o = mix(o, C(p['dark']), shade * .92); r = p['rough'] + .07 * m + .05 * b + .16 * cr + .12 * net - .20 * hi * sstep(-.3, 1.2, fbm(P, .06 * s, 2, off=88)) - .16 * Zn['lip'] - .08 * Zn['nose'] + .08 * Zn['joint']
    return dict(col=np.clip(o, 0, 1), rough=np.clip(r, .36, .97), metal=np.zeros(n), h=h)
def bone(c, col='#D6C9A6', rough=.55, dark='#5B4428', crack=1., root=None):
    "root: name nothing or 't' to darken the start of the part (tusks, horns)"
    P = c.P; b = fbm(P, .06, 3); m = noise(P * [1, 1, .35], .012 * c.sz, 5); o = val(np.broadcast_to(C(col), P.shape), 1 + .06 * b + .05 * m); k = np.exp(-(noise(P * [1, 1, .4], .03 * c.sz, 25) / .05) ** 2) * sstep(.3, 1.2, noise(P, .07, 27)) * crack
    o = mix(o, C(dark), np.clip(.62 * k + np.clip(-c.curv, 0, 1) * .85 + (1 - c.ao) * .55 + (sstep(.42, .0, c.t + .06 * b) * .75 if root else 0), 0, .9)); o = mix(o, A(.97, .94, .84), sstep(.25, 1, c.curv) * .6); return dict(col=o, rough=np.clip(rough + .1 * k, 0, 1), metal=np.zeros(len(P)), h=.0003 * m - .0012 * k)
def horn(c, col='#4A4038', tip='#CFC3A8', rough=.45): r = bone(c, col=col, dark='#1E1916', crack=.4, rough=rough); r['col'] = mix(r['col'], C(tip), sstep(.55, 1., c.t) * .6); s = np.sin(c.uv[:, 1] / (.011 * c.sz) * 2 * np.pi); r['h'] = r['h'] + .0009 * c.sz * s * (1 - c.t); r['col'] = val(r['col'], 1 + .08 * s * (1 - c.t)); return r
def hair(c, col='#2B221D', light='#6E5A47', rough=.52, size=.0055, team=0., root=None):
    "strands run along c.uv v; root = colour at the start of every lock (use the coat colour for fur tufts)"
    s = size * c.sz; w = noise(np.c_[c.uv / .05, c.t], 1., 3); a = noise(np.c_[c.uv[:, 0] / s + w * .7, c.uv[:, 1] / (s * 22), c.t * 0], 1.); b = noise(np.c_[c.uv[:, 0] / (s * 3.2) + w, c.uv[:, 1] / (s * 40), c.t * 0 + 3], 1.); g = .6 * a + .7 * b
    base = np.broadcast_to(A(.70, .70, .71) if team else C(col), c.P.shape); base = base if root is None else mix(np.broadcast_to(C(root), c.P.shape), base, sstep(.12, .75, c.t)); o = val(base, 1 + .16 * g); o = mix(o, np.clip(A(.95, .95, .95) if team else C(light), 0, 1), sstep(.3, 1.8, g + .9 * np.clip(c.big, -1, 1)) * .5); o = val(o, 1 - .55 * np.clip(-c.big, 0, 1) - (.4 if root is None else .22) * (1 - c.ao)); return dict(col=o, rough=np.full(len(c.P), rough), metal=np.zeros(len(c.P)), h=.0016 * c.sz * g, team=np.full(len(c.P), float(team)))
def fur(c, col='#6B5846', light='#A89378', size=.010, **k): return hair(c, col=col, light=light, size=size, rough=.85, **k)
def hide(c, col='#6A4327', light='#A9774A', dark='#2A1A12', points='#1E1512', leg=.42, belly=0., dapple=0., shag=0., rough=.62, size=.010):
    "short coat of animals (horse, ox, wolf).  points = colour of the lower legs up to `leg` metres; belly = lighter underside; dapple = grey horses; shag 0..1 = long matted fur (boar, mammoth): locks from the sculpture are painted light at the tip and dark at the root"
    P = c.P; b = fbm(P, .16, 3); m = fbm(P, .05, 3, off=6); q = P * A(1.6, .55, .55) if not shag else P * A(1.4, .9, .30); f = noise(q, size * c.sz * (1 + shag), 2); g = noise(q, size * .45 * c.sz * (1 + shag), 4); base = np.broadcast_to(C(col), P.shape); o = val(base, 1 + .06 * b + .05 * m + (.035 + .06 * shag) * f + (.02 + .04 * shag) * g)
    hi = np.clip(c.big * .75 + c.curv * (.25 + .6 * shag), 0, 1); cr = np.clip(-c.big * .5 - c.curv * (.5 + .4 * shag), 0, 1); o = mix(o, C(light), hi * (.50 + .15 * shag) + .10 * np.clip(c.N[:, 2], 0, 1)); o = mix(o, C(dark), np.clip(cr * .8 + (1 - c.ao) * .45, 0, .85))
    if dapple: k = sstep(.35, .9, noise(P, .045 * c.sz, 8)) * sstep(.45, .7, c.z); o = mix(o, C(light), k * .5 * dapple)
    if belly: o = mix(o, C(light), sstep(-.2, -.9, c.N[:, 2]) * belly)
    if points: o = mix(o, C(points), sstep(leg * 1.25, leg * .75, c.z + .04 * m) * .8)
    return dict(col=o, rough=np.clip(rough + .06 * m + .12 * cr + .15 * shag, 0, 1), metal=np.zeros(len(P)), h=(.0003 + .0009 * shag) * f + (.0002 + .0006 * shag) * g)
def stone(c, col='#77746E', rough=.85): P = c.P; b = fbm(P, .1, 4, .6); o = val(np.broadcast_to(C(col), P.shape), 1 + .10 * b); o = mix(o, C(col) * .35, np.clip(np.clip(-c.curv, 0, 1) + (1 - c.ao) * .6, 0, .9)); o = mix(o, np.clip(C(col) * 1.45, 0, 1), sstep(.2, .8, c.curv) * .7); return dict(col=o, rough=np.full(len(P), rough), metal=np.zeros(len(P)), h=.002 * b)
def crystal(c, col='#4FB4FF', glow=1.2, rough=.15): P = c.P; f = .5 + .5 * noise(P, .03, 3); o = mix(np.broadcast_to(C(col), P.shape), A(.9, .97, 1), sstep(.2, .9, c.curv) * .8); return dict(col=o, rough=np.full(len(P), rough), metal=np.zeros(len(P)), h=.0004 * f, emis=val(o, glow * (.55 + .45 * np.clip(f, 0, 1))))
def glow(c, col='#5CC0FF', power=1.4): o = np.broadcast_to(C(col), c.P.shape); return dict(col=o * .8, rough=np.full(len(o), .6), metal=np.zeros(len(o)), h=np.zeros(len(o)), emis=o * power)
def plain(c, col='#111111', rough=.8, metal=0.): return dict(col=val(np.broadcast_to(C(col), c.P.shape), 1 - .4 * (1 - c.ao)), rough=np.full(len(c.P), rough), metal=np.full(len(c.P), metal), h=np.zeros(len(c.P)))
def eye(c, iris='#5A3A1A', white='#D9D2C2', centers=None, fwd=FRONT, r=.02, size=.52, glow=0.):
    "painted eyeball; centres come from the head sculpture"
    P = c.P; o = np.broadcast_to(C(white), P.shape).copy(); em = np.zeros_like(o)
    if centers is not None and len(centers):
        D = np.stack([np.linalg.norm(P - q, axis=1) for q in centers]); k = D.argmin(0); d = unit(P - np.asarray(centers)[k]); a = np.arccos(np.clip(d @ unit(fwd), -1, 1)); o = val(o, .55 + .45 * sstep(1.4, .5, a)); ir = sstep(size + .05, size - .05, a); o = mix(o, C(iris) * .55, ir); o = mix(o, C(iris) * 1.35, sstep(size * .85, size * .45, a) * ir); o = mix(o, A(.03, .03, .03), sstep(size * .48, size * .38, a)); hl = np.linalg.norm(d - unit(unit(fwd) + A(-.28, 0, .34)), axis=1); o = mix(o, A(1, 1, 1), sstep(.17, .11, hl)); em = mix(np.zeros_like(o), C(iris) * glow, ir)
    r = dict(col=o, rough=np.full(len(P), .18), metal=np.zeros(len(P)), h=np.zeros(len(P)))
    if glow: r['emis'] = em
    return r
FN = {k: v for k, v in globals().items() if callable(v) and k in 'steel iron gold bronze leather wood cloth quilt mail scale skin orcskin bone horn hair fur hide stone crystal glow plain eye'.split()}
