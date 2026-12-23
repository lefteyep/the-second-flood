"""HE_BladeDancer: Shezra Zwillingsklinge, orc blade dancer.  Scale bodice with iron chest plate, one iron shoulder, sash and torn skirts
that sweep to her left, bone ornaments, bound arms, plated boots, two heavy sabres.  Own clips: twin slash, leap, whirl."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves, anim, mats as M
from kit.main import kit_main

side = lambda S: 1 if S == 'L' else -1
tab = lambda xs, ys: (lambda x: np.interp(x, xs, ys))

class Dancer(Body):
    "the soft female head without the kit's big tusks: wider, harder mouth and two short lower tusks"
    def _head(s, f, m, **k):
        s.race = 'elf'; Body._head(s, f, m, **k); s.race = 'orcfemale'; h, u = s.h, s.hs; lm = k.get('mat_lip') or m; mu = lambda P, r_, kk=.008, **q: f.muscle([h(*c) for c in P], np.array(r_) * u, k=kk * u, **q)
        mu([(.030, -.392, .222), (.062, -.374, .214), (.088, -.348, .203)], [.0110, .0095, .0040], mat=lm); mu([(.030, -.390, .187), (.060, -.373, .190), (.086, -.346, .199)], [.0125, .0100, .0040], mat=lm); mu([(.045, -.412, .2045), (.070, -.386, .203), (.098, -.350, .197)], [.0028, .0032, .0018], .004, mode='sub', mat=252)
        mu([(.050, -.362, .486), (.088, -.386, .512), (.130, -.382, .521), (.186, -.322, .506)], [.007, .0165, .0175, .010], .008, mat=m); mu([(.052, -.362, .470), (.092, -.380, .450), (.132, -.375, .449), (.180, -.326, .478)], [.006, .0120, .0120, .008], .010, mat=m)          # heavy lids
        mu([(.098, -.345, .200), (.108, -.330, .165), (.106, -.312, .125)], [.004, .007, .003], .02, mode='sub'); mu([(.052, -.378, .186), (.057, -.402, .208), (.058, -.400, .240)], [.0100, .0085, .0015], .002, mat=251)
def torso_only(b):
    "torso and neck without arms: bodice, straps and belts are shot onto this, so that no plate climbs onto an arm"
    t = b.f.like(); t.mir = True; b._torso(t, 1, True); b._neck(t, 1); return t

def drop_scales(c, col='#5C5F66', size=.028, light='#C6C9CE', dark='#17171A'):
    "overlapping forged scales with a rounded point and a keel; rows run around the body, tips hang down"
    a, v = c.uv[:, 0] / size, c.uv[:, 1] / (size * .62); n = len(a); H_ = np.zeros(n); E = np.zeros(n); K = np.zeros(n); I = np.zeros(n); done = np.zeros(n, bool)
    for d in (1, 0):
        r = np.floor(v) - d; y = v - r; x = a + .5 * (r % 2); ix = np.round(x); x = x - ix; w = .49 * np.where(y < 1, 1, np.clip(1 - np.clip(y - 1, 0, 1) ** 1.7, 0, 1)); q = (np.abs(x) < w) & ~done; e = w - np.abs(x); H_[q] = (.35 + .32 * y + .25 * sstep(0, .16, e))[q]; E[q] = sstep(.0, .13, e)[q]; K[q] = (np.exp(-(x / .07) ** 2) * sstep(.5, 1.2, y))[q]; I[q] = np.sin(ix * 12.9 + r * 78.2)[q]; done |= q
    r = M.steel(c, col=col, rough=.40, metal=.80, light=(.80, .81, .83), hammered=.3, rust=.03, wear=.8, scr=.6); g = E * np.where(done, 1, .0); o = r['col'] * ((.30 + .74 * g) * (1 + .13 * I))[:, None]; o = M.mix(o, M.C(light), np.clip(.40 * K + .35 * (1 - np.abs(2 * g - 1)) * (H_ > .75), 0, .6)); r['col'] = M.mix(o, M.C(dark), .8 * (1 - np.clip(g * 1.6, 0, 1))); r['h'] = r['h'] + .0040 * H_ + .0008 * K; return r
# ------------------------------------------------------------------ hair
def hair_mass(b, r, hair, draft):
    u = b.hs; h = b.h; f = Field(h(-.72, -.62, -1.35), h(.72, .92, 1.16), .0034 if not draft else .005); z0 = h(0, 0, 0); g = np.random.default_rng(6); K = dict(mat=1, mir=False)
    R = A(.330, .410, .378); C = A(0, .03, .645)
    def e(a, z, k=1.):          # point on the skull shell, azimuth a (0 = face, + = her left)
        q = np.sqrt(np.clip(1 - ((z - C[2]) / R[2]) ** 2, 0, 1)) if z > C[2] else 1 - .10 * (C[2] - z); return A(np.sin(a) * R[0] * q * k, C[1] - np.cos(a) * R[1] * q * k, z)
    f.ell(h(*C), R * u * .985, **K); f.ell(h(0, -.235, .72), A(.215, .160, .165) * u, k=.08 * u, **K); f.ell(h(0, .18, .32), A(.27, .25, .34) * u, k=.12 * u, **K)
    def line(P):
        d = (P - z0) / u; a = np.arctan2(np.abs(d[..., 0]), -(d[..., 1] - .03)); lim = np.interp(a, [0, .35, .8, 1.15, 1.5, 1.8, 2.3, 3.15], [.87, .85, .74, .50, .40, .18, .0, -.02]); return (lim - d[..., 2]) * u * .8
    f.op(line, f.lo, f.lo + f.n * f.h, k=.012 * u, mode='int', mir=False)
    part = lambda q: A(.035, -.24 + .50 * q, 0)
    for s in (1, -1):
        for i, a in enumerate((.66, .86, 1.10, 1.38, 1.70, 2.05, 2.42, 2.82)):
            q = i / 7; t = part(q); zt = C[2] + R[2] * np.sqrt(max(1 - (t[0] / R[0]) ** 2 - ((t[1] - C[1]) / R[1]) ** 2, 0)); P = [A(t[0] - s * .01, t[1], zt - .012), e(s * a * (.72 + .28 * q), .90, 1.0), e(s * a, .68, 1.02), e(s * (a + .10), .44, 1.02)]
            if s < 0 and i > 1: P += [e(s * (a + .12), .12, .98) + A(0, .02, 0), e(s * (a + .10), -.30, .90) + A(0, .07, 0), e(s * (a + .05), -.72 - .26 * g.random(), .82) + A(0, .10, 0)]; rr = [.045, .085, .092, .090, .080, .066, .010]
            elif s > 0 and i > 1: P += [A(.27, .27 + .03 * q, .22), A(.30, .37, .06)]; rr = [.045, .085, .090, .085, .070, .040]      # gathered into the braid on her left
            else: P[-1] = e(s * (a + .34), .47, 1.0); rr = [.040, .070, .070, .030]
            f.muscle([h(*p) for p in P], np.array(rr) * u, flat=.42, up=A(np.sin(s * a), -np.cos(a), .35), n=16, k=.024 * u, **K)
    for i in range(5):          # loose strands down the back
        a = 2.35 + .34 * i; P = [e(a, .55, .97), e(a, .20, .98) + A(0, .03, 0), e(a, -.22, .90) + A(0, .07, 0), e(a, -.66 - .22 * (i % 2), .80) + A(0, .09, 0)]; f.muscle([h(*p) for p in P], np.array([.08, .088, .070, .008]) * u, flat=.45, up=A(np.sin(a), -np.cos(a), 0), n=14, k=.010 * u, **K)
    m = f.mesh(it=2); d = m.V - z0; an = np.arctan2(d[:, 0], -(d[:, 1] - .03 * u)); m.set(uv=np.stack([an * .33 * u, np.where(d[:, 2] > .645 * u, np.arctan2(np.hypot(d[:, 0], d[:, 1]), np.maximum(d[:, 2] - .645 * u, 1e-6)) * .4 * u, .63 * u + .645 * u - d[:, 2])], 1), mat=hair)
    r.chain('hair', 'head', [h(0, .34, .22), h(0, .46, -.12), h(0, .50, -.52), h(0, .52, -.95)], stiff=.50, radius=.03, collide=False)
    def w(V): k = sstep(h(0, 0, .30)[2], h(0, 0, -.05)[2], V[:, 2]); q = r.chain_weights(V, 'hair', .08); q = {n: v * k for n, v in q.items()}; q['head'] = q['head'] + 1 - k; return q
    return Part('hair', m, w, tris=1500, dens=1.1), e, f

# ------------------------------------------------------------------ cloth that sweeps to her left
def flow(b, r, name, t0, t1, L, sweep, mat, off=.018, z=.566, n=5, seed=1, folds=2.4, depth=.018, flare=.16, tear=.34, nv=6, out=.10, back=0., follow=.42, stiff=.42):
    """torn skirt panel hanging from the sash between the angles t0..t1 (deg, 0 = front, + = her left).  sweep = (deg at t0, deg at t1): how far the hem is blown to her left"""
    H = b.H; hem, us = cl.torn(n, tear, seed, notch=.35); th = np.linspace(t0, t1, 33); D = np.stack([np.sin(np.radians(th)), -np.cos(np.radians(th)), 0 * th], 1)
    c = A(0, b.J['hips'][1], z * H); rad = b.f.rays(np.tile(c, (33, 1)), D, 0, .34, first=False); from scipy.ndimage import gaussian_filter1d as gf; rad = gf(rad, 4, mode='nearest') + off; x = np.linspace(0, 1, 33); sd = unit(A(1, back, 0))
    def S(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); d = np.stack([np.interp(u, x, D[:, i]) for i in range(3)], -1); d = unit(d); rr = np.interp(u, x, rad); s = v * L * H * hem(u); ph = np.radians(sweep[0] + (sweep[1] - sweep[0]) * u); a = 0.; h_ = 0.
        for k in range(20): q = (k + .5) / 20; w = ph * sstep(0, .75, q * v) * (1 + .10 * np.sin(q * v * 7 + seed)); a = a + np.sin(w) / 20; h_ = h_ + np.cos(w) / 20
        p = c + d * (rr + out * s * (.5 + v))[..., None] + sd * (a * s)[..., None] - Z * (h_ * s)[..., None]; tan = np.stack([-d[..., 1], d[..., 0], 0 * u], -1); p = p + tan * ((u - .5) * 2 * flare * s * .6)[..., None]
        o = cl.folds(u, v, folds, depth, seed) + .010 * v * np.sin(v * 8 + u * 3 + seed); p = p + d * o[..., None]
        for _ in range(4): dd = b.f.at(p, .3); g_ = b.f.grad(p, .012); p = p + np.where((dd < .012)[..., None], g_ * (.012 - dd)[..., None], 0)
        return p
    pts = [S(np.array(.5), np.array(q)) for q in (.02, .34, .67, .98)]; r.chain(name, 'hips', pts, stiff=stiff, radius=.03, damp=.10)
    def w(V):
        q = r.chain_weights(V, name, root_len=.05); k = follow * sstep(.555 * H, .47 * H, V[:, 2]) * sstep(.25 * H, .38 * H, V[:, 2]); l = sstep(-.05, .05, V[:, 0]); q = {n_: v_ * (1 - k) for n_, v_ in q.items()}; q['thigh.L'] = k * l; q['thigh.R'] = k * (1 - l); return q
    m = np.radians((t0 + t1) / 2); p = hard.plate(S, w, name, us=us, nv=nv, nu=len(us) - 1, thick=.005, bevel=.002, lip=.004, mat=mat, double=True, step=.006, out=A(np.sin(m), -np.cos(m), 0)); p.S = S; p.hem = hem; return p

# ------------------------------------------------------------------ sabre
def sabre(b, S, steel, brass, grip, L=.86):
    k = dict(bind='prop.' + S, held=True); s = b.H / 1.8; L *= s; g0 = .062 * s * b.p['hand']; t = np.linspace(0, 1, 46); c = (.055 * np.sin(np.pi * t * .95) - .150 * t ** 2.2) * s
    w = np.interp(t, [0, .06, .30, .55, .74, .86, .95, 1], [.0265, .0255, .0250, .0305, .0395, .0330, .0155, .0]) * s; e = c + w; bk = c - w * np.where(t > .72, 1 - .30 * sstep(.72, .80, t), 1); ny = [(.31, .0035), (.52, .005), (.565, .0035), (.83, .004)]
    for q, d in ny: e = e - d * s * np.exp(-((t - q) / .006) ** 2)
    P = np.r_[np.c_[e, t * L], np.c_[bk, t * L][::-1][1:]]
    bl = hard.slab(P, name='blade', prof=lambda d: .0006 + .0064 * s * np.clip(d / (.017 * s), 0, 1) ** .8, bevel=.013 * s, warp=lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1]] + A(0, 0, g0), mat=steel, lo_step=L / 11, lo_inner=1., step=.0045, simp=.0016, dens=1.45, **k)
    G = lambda i0, i1, fr: np.c_[(bk + (e - bk) * fr)[i0:i1], np.zeros(i1 - i0), (t * L + g0)[i0:i1]]
    bl.line(G(3, 32, .30), .0060 * s, -.0016, soft=.9); bl.line(G(3, 30, .46), .0022 * s, -.0010, tint=(.55, .52, .50))
    for i in range(6): j = 4 + i * 2; a, z_ = (bk + (e - bk) * .62)[j], (t * L + g0)[j]; bl.line([(a - .006 * s, 0, z_ - .008 * s), (a + .004 * s, 0, z_), (a - .006 * s, 0, z_ + .008 * s)], .0024 * s, -.0011, tint=(.42, .36, .30))
    gr = hard.bar([(-.004 * s, 0, -g0 - .012 * s), (.002 * s, 0, -g0 * .3), (0, 0, g0)], np.array([.0150, .0172, .0150]) * s, name='grip', n=7, k=3, mat=grip, flat=1.2, up=Y, **k)
    for i in range(9): gr.line([(np.cos(a) * .022 * s, np.sin(a) * .019 * s, -g0 + (a / 6.283 + i) * g0 * 2 / 9) for a in np.linspace(0, 6.283, 14)], .003, -.0016)
    gd = hard.bar([(-.070 * s, 0, g0 + .034 * s), (-.066 * s, 0, g0 + .010 * s), (-.032 * s, 0, g0 - .003 * s), (0, 0, g0 - .002), (.036 * s, 0, g0 - .001 * s), (.070 * s, 0, g0 + .004 * s)], np.array([.0085, .0105, .0095, .0150, .0100, .0095]) * s, name='guard', n=7, k=6, mat=brass, up=Y, **k)
    bw = hard.bar([(.066 * s, 0, g0 + .003 * s), (.086 * s, 0, g0 * .30), (.080 * s, 0, -g0 * .75), (.040 * s, 0, -g0 - .030 * s), (-.004 * s, 0, -g0 - .024 * s)], np.array([.0088, .0072, .0068, .0065, .0072]) * s, name='bow', n=6, k=7, flat=1.7, up=Y, mat=brass, **k)
    ln = hard.slab(hard.smooth_poly(np.array([(-.023, -.008), (.023, -.008), (.019, .016), (0, .052), (-.019, .016)]) * s, 3, (0, 1, 3)), name='langet', thick=.022 * s, bevel=.005 * s, edge=.0075 * s, warp=lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1] + g0], mat=brass, lo_step=.03, lo_inner=1., **k); ln.line([(0, 0, g0 + .004), (0, 0, g0 + .036 * s)], .004, -.0014, tint=(.5, .42, .35))
    pm = am.lathe([(.006 * s, -.046 * s), (.0155 * s, -.040 * s), (.0205 * s, -.026 * s), (.0140 * s, -.010 * s), (.0165 * s, -.002 * s)], 'prop.' + S, 'pommel', n=9, c=(-.004 * s, 0, -g0 - .006 * s), mat=brass, held=True)
    return ar.in_hand(b, S, [bl, gr, gd, bw, ln, pm])

def make(draft=False):
    b = Dancer(1.90, 'orcfemale', hd=1.16, sh=.122, ch=.95, wa=.74, arm=1.02, leg=1.10, hand=1.14, foot=1.02, nk=.80, hip=1.02, legsp=2.6, aa=36, face=dict(scowl=.62, brow=.62, jaw=.64, chin=.62, cheek=1.0, lips=.95, ear='orc'))
    c = Character('HE_BladeDancer', b, draft=draft, tex=2048, gradient=(.88, 1.08)); c.webp_q = dict(base=64, normal=47, orm=46); r = c.rig; H = b.H; J = b.J; T = b.T; h = b.h; u = b.hs
    # ---- materials
    skin = c.mat('orcskin', crease=.66, wart=0., vein=.25, marks=.5, leather=.35, zones=.7); eye = c.mat('eye', iris='#8C8FC4', white='#CFC8B4', centers=[h(s * .113, -.316, .487) for s in (1, -1)], size=.60); tusk = c.mat('bone', col='#D8CBA6'); mouth = c.mat('skin', col='#4A2A22'); lip = c.mat('skin', col='#6C4F38', blush='#7A4638', dark='#33201A', crease=.5, rough=.44); c.alias = {250: eye, 251: tusk, 252: mouth}
    iron = c.mat('iron', col='#50525A', rust=.18, hammered=.6); edge = c.mat('iron', col='#77797F', rough=.38, hammered=.3, rust=.1, light=(.88, .89, .90)); scale = c.mat(drop_scales); ironl = c.mat('iron', col='#74777F', rust=.16, hammered=.6, dirt=.4); steel = c.mat('steel', col='#9AA0A8', wear=1.1, rust=.05); brass = c.mat('bronze', col='#8E6C3A')
    lea = c.mat('leather', col='#4B2C20', light='#8E6248'); dlea = c.mat('leather', col='#30211A', light='#6B4D3B'); legm = c.mat('leather', col='#33271F', light='#5E4938', grain=1.4); team = c.mat('cloth', team=1, wear=1., dirt=.75, weave=.25); bone = c.mat('bone', col='#CDBD95', crack=1.2); dark = c.mat('plain', col='#17100C'); paint = c.mat('bone', col='#C9BC9A', crack=.4, rough=.85); hair = c.mat('hair', col='#17140F' if False else '#1B1816', light='#5B5450', rough=.42); cord = c.mat('leather', col='#8A6A3E', light='#C7A468'); gold = c.mat('gold', col='#A98445', wear=.8)
    # ---- body
    f = b.sculpt(h=.0052 if not draft else .009, hands='grip', skin=skin, lip=lip); tor = torso_only(b); m = f.multires([(h(-.6, -.62, -.12), h(.6, .55, 1.06), .0022 if not draft else .0036)]); z = m.V[:, 2]; hand = b.hand_mask(m.V); m.at['mat'] = np.where((z < .60 * H) & (np.abs(m.V[:, 0]) < .30) & ~hand, legm, m.at['mat']); b.limb_uv(m)
    p = Part('body', m, 'skin', tris=5850, keep='cull'); p.src = f.mesh(); hz = h(0, 0, -.02)[2]; p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * u), 2.0)]; p.crop(lambda q: (q[:, 2] < np.where(np.abs(q[:, 0]) > .11, T(0, 0, .776)[2], T(0, 0, .752)[2])) & (q[:, 2] > T(0, 0, .585)[2]) & (np.abs(q[:, 0]) < .225)); p.crop(lambda q: (np.abs(q[:, 0]) < .262) & (q[:, 2] < T(0, 0, .776)[2] - .031) & (q[:, 2] > T(0, 0, .585)[2]));   # second cut: strip of the flank below the armpit
    p.weight = lambda V: 1 + 2.2 * sstep(hz - .02, hz + .02, V[:, 2]) * (V[:, 1] < h(0, .1, 0)[1]) + 7. * np.exp(-(np.linalg.norm((V - h(0, -.36, .487)) * A(0, 1, 1) + A(1, 0, 0) * (np.abs(V[:, :1]) - .115 * u), axis=1) / (.075 * u)) ** 2) + .8 * b.hand_mask(V) + .8 * (V[:, 2] > T(0, 0, .74)[2]) * (V[:, 2] <= hz); c.add(p)
    def on(P, o=0.):            # drops points onto the sculpture
        P = np.asarray(P, float)
        for _ in range(4): P = P - f.grad(P, .004) * (f.at(P, .05) - o)[:, None]
        return P
    for s in (1, -1):           # brows, kohl, war paint
        for dz in (0, .014): p.line(on(catmull([h(s * .044, -.40, .555 + dz * .4), h(s * .110, -.41, .588 + dz), h(s * .165, -.36, .600 + dz), h(s * .215, -.29, .580 + dz * .3)], 14)), .0060, .0006, tint=(.20, .18, .17), taper=True)
        ec = h(s * .113, -.345, .487); p.region(lambda P, ec=ec: .75 * sstep(.105 * u, .055 * u, np.linalg.norm((P - ec) * [1, .8, 1.35], axis=1)), tint=(.46, .40, .38))
        def lid(P, s=s, ec=ec):          # everything of the eyeball outside the almond is skin; dark lash line along the upper lid
            x = s * (P[:, 0] - h(0, 0, 0)[0]) / u; zz_ = (P[:, 2] - h(0, 0, 0)[2]) / u; k = np.clip((x - .115) / .064, -1, 1); up = .489 + .004 * k + .0245 * (1 - np.abs(k) ** 2.2); dn = .489 + .004 * k - .0200 * (1 - np.abs(k) ** 2.4); near = np.linalg.norm(P - ec, axis=1) < .115 * u; return x, zz_, up, dn, near
        def off_eye(P): x, q, up, dn, near = lid(P); return (near & ((q > up) | (q < dn))).astype(float)
        def lash(P): x, q, up, dn, near = lid(P); return near * np.clip(np.exp(-((q - up - .002) / .0065) ** 2) + .55 * np.exp(-((q - dn + .002) / .005) ** 2), 0, 1) * (np.abs(x - .115) < .075)
        p.region(off_eye, mat=skin); p.region(lash, tint=(.16, .14, .13))
        p.line(on(catmull([h(s * .125, -.38, .405), h(s * .135, -.36, .32), h(s * .130, -.32, .23)], 10)), .0085, .0, tint=(.48, .22, .18), taper=True)
    p.line(on(catmull([h(-.205, -.30, .66), h(-.165, -.36, .57), h(-.170, -.34, .40), h(-.200, -.28, .28)], 16)), .0050, -.0012, tint=(1.18, .92, .80), taper=True)
    # ---- hair, headband, braid
    hp, e, hf = hair_mass(b, r, hair, draft); c.add(hp); bp = [h(.29, .33, .20), h(.36, .42, -.02), h(.47, .48, -.38), h(.57, .48, -.82), h(.62, .42, -1.30), h(.64, .36, -1.74)]; r.chain('braid', 'head', [bp[0], bp[1], bp[2], bp[3], bp[5]], stiff=.38, radius=.025, collide=False); wb = lambda V: r.chain_weights(V, 'braid', .03)
    c.add(ar.braid(bp, np.array([.105, .110, .098, .084, .066, .040]) * u, wb, hair, cord, n=34, tris=620, h=.0024)); c.add(am.torus(bp[0] * .5 + bp[1] * .5, unit(bp[1] - bp[0]), .098 * u, .020 * u, wb, 'braidring', brass, n=10, k=5))
    for i, (o, l) in enumerate(((.05, 1.0), (-.05, .8), (.11, .62))): P = [h(.26 + o, .24, .30), h(.42 + o, .30, .02), h(.60 + o * 2, .34, -.30 * l), h(.74 + o * 2, .28, -.80 * l)]; c.add(ar.lock(P, np.array([.026, .030, .018, .002]) * u, wb, hair, name=f'wisp{i}', flat=1.6, n=4, k=4))
    for s, l in ((1, 1.), (-1, .85)): c.add(ar.lock([e(s * .52, .90, 1.02) * 0 + 0 if False else h(*e(s * .50, .90, 1.02)), h(*e(s * .80, .66, 1.05)), h(*e(s * .98, .38, 1.06)), h(s * .335, -.12, .10), h(s * .33, -.13, -.28 * l)], np.array([.012, .022, .021, .016, .002]) * u, 'head', hair, name=f'front{s}', up=A(s, -.7, 0), flat=2.1, n=6, k=6))
    for i, a_ in enumerate((-1.75, -2.15, -2.55, -2.95, 2.85, 2.45)): zz = (-1.02, -1.30, -1.12, -1.42, -1.18, -.98)[i]; c.add(ar.lock([h(*e(a_, .16, .95)), h(*(e(a_, -.35, .96) + A(0, .12, 0))), h(*(e(a_ * 1.02, -.80, .92) + A(0, .15, 0))), h(*(e(a_ * .97, zz, .84) + A(0, .17, 0)))], np.array([.016, .036, .034, .003]) * u, lambda V: r.chain_weights(V, 'hair', .08), hair, name=f'tress{i}', up=A(np.sin(a_), -np.cos(a_), 0), flat=2.4, n=6, k=5))
    Pb = []
    for t in np.linspace(0, 2 * np.pi, 25): d = A(np.sin(t), -np.cos(t), 0); o = h(0, .03, .885 - .15 * .5 * (1 - np.cos(t))); Pb.append(o + d * (max(F_.rays((o + Z * q * .012)[None], d[None], 0, .30, first=False)[0] for q in (-1, 0, 1) for F_ in (hf, f)) + .0025))
    from scipy.ndimage import gaussian_filter1d; Pb = np.array(Pb); Pb[:-1] = gaussian_filter1d(Pb[:-1], .8, axis=0, mode='wrap'); Pb[-1] = Pb[0]; hb = c.add(hard.strap(Pb[:-1], 'head', None, w=.027, thick=.005, name='headband', mat=team, closed=True, n=20)); hb.line(Pb, .003, .0010, gold)
    for i in range(2): c.add(cl.panel([h(.29, .24 + .06 * i, .755), h(.31, .29 + .06 * i, .74), h(.30, .35 + .06 * i, .73)], unit(A(.42 + .2 * i, .35, -1)), wb, L=.27 - .05 * i, name=f'ribbon{i}', nu=2, nv=5, n_folds=1, depth=.012, flare=.25, wave=.02, mat=team, out=[1, .4, 0], seed=i + 3, thick=.004))
    for s in (1, -1): c.add(hard.bar([h(s * .325, -.01, .33), h(s * .335, -.015, .24), h(s * .340, -.015, .13), h(s * .338, -.01, .02)], np.array([.008, .017, .021, .005]) * u, 'head', 'earring', n=6, k=4, mat=bone))
    # ---- bodice: scales all round, chest and back plate, leather borders
    a, q0 = T(0, .004, .838), T(0, .004, .565); zv = lambda z_: (.838 - z_) / .273
    def tw(V): k = sstep(T(0, 0, .60)[2], T(0, 0, .70)[2], V[:, 2]); g = sstep(T(0, 0, .60)[2], T(0, 0, .55)[2], V[:, 2]); return {'chest': k, 'spine': (1 - k) * (1 - g), 'hips': (1 - k) * g}
    neck = tab([0, 22, 38, 52, 72, 92, 112, 138, 180], [.796, .801, .819, .819, .790, .783, .790, .812, .818]); deg = lambda u_, t0, t1: np.abs(t0 + (t1 - t0) * u_)
    Wb = hard.Wrap(tor, a, q0, off=.009, relax=3, convex=False); bod = c.add(hard.plate(hard.edgecurve(Wb, lo=lambda u_: zv(neck(deg(u_, -180, 180)))), tw, 'bodice', nu=26, nv=10, closed=True, thick=.006, mat=scale, dens=1.15)); bod.trim(.013, .0030, lea)
    Wc = hard.Wrap(tor, a, q0, th=(-84, 84), off=.020, relax=6, convex=False, n=(60, 48), add=lambda u_, v: .007 * np.exp(-((u_ - .5) / .06) ** 2)); low = tab([0, 14, 40, 66, 84], [.716, .698, .682, .700, .730]); chest = c.add(hard.plate(hard.edgecurve(Wc, lo=lambda u_: zv(neck(deg(u_, -84, 84)) - .004), hi=lambda u_: zv(low(deg(u_, -84, 84)))), 'chest', 'chestplate', nu=20, nv=7, thick=.006, mat=iron, dens=1.25)); chest.trim(.0115, .0030, lea); chest.studs(at=.0058, pitch=.036, r=.0040, h=.0028, mat=brass)
    for s in (1, -1):           # engraved lines that follow the lower border
        for dz, ww in ((.020, .0032), (.030, .0018)): chest.line([Wc(np.array(.5 + s * t / 168), np.array(zv(low(t) + dz))) for t in np.linspace(5, 74, 24)], ww, -.0013, tint=(.55, .52, .50))
        ce = Wc(np.array(.5 + s * 33 / 168), np.array(zv(.757))); nn = tor.grad(ce[None], .02)[0]; xx = unit(np.cross(Z, nn)) * s; claw = [emblem.taper([(-.42 + .40 * k, .95 - .12 * abs(k - 1)), (-.36 + .40 * k, .35), (-.20 + .40 * k, -.25), (.10 + .40 * k, -.90 + .14 * abs(k - 1))], [.01, .085, .105, .006]) for k in range(3)]
        if s > 0: chest.emblem(emblem.Emblem(claw, rough=.02), ce, xx, unit(np.cross(nn, xx)), .058, h=.0003, mat=paint, n=nn, depth=.6, wear=.8)
    Wk = hard.Wrap(tor, a, q0, th=(118, 242), off=.020, relax=6, convex=False); c.add(hard.plate(hard.edgecurve(Wk, lo=lambda u_: zv(.806 - .022 * (2 * u_ - 1) ** 2), hi=lambda u_: zv(.690 + .055 * (2 * u_ - 1) ** 2)), 'chest', 'backplate', nu=12, nv=5, thick=.006, mat=iron)).trim(.011, .0028, lea).studs(at=.0055, pitch=.036, r=.0040, h=.0028, mat=brass)
    s1 = c.add(hard.strap([T(-.078, -.004, .850), T(-.066, -.055, .815), T(-.025, -.085, .752), T(.040, -.080, .672), T(.088, -.008, .612), T(.055, .065, .665), T(-.010, .080, .745), T(-.062, .060, .822)], tw, tor, w=.044, thick=.007, off=.026, name='baldric', mat=lea, closed=True, n=30)); s1.trim(.005, .0012, dlea)
    i = 15; c.add(hard.buckle(s1.curve[i] + s1.normals[i] * .010, s1.curve[i + 1] - s1.curve[i - 1], s1.normals[i], 'chest', w=.050, h=.060, r=.0058, mat=brass)); s1.dots(np.array([s1.curve[k] + s1.normals[k] * .008 for k in (11, 13, 19, 21, 23)]), .0052, .003, brass)
    i = 6; md = s1.normals[i]; mc = s1.curve[i] + md * .006; disc = c.add(am.lathe([(.001, .016), (.016, .0155), (.027, .0125), (.0335, .008), (.0340, .001), (.030, -.004)][::-1], {'chest': .75, 'clav.R': .25}, 'medallion', n=14, c=mc, axis=md, mat=bone)); F = frame(md, X); disc.emblem(emblem.polygon_star(7, .45), mc + md * .012, F[:, 0], F[:, 1], .022, h=-.0018, n=md, depth=.10)
    s2 = c.add(hard.strap([T(.052, -.062, .802), T(.066, -.030, .838), T(.066, .020, .846), T(.056, .058, .806)], {'chest': .7, 'clav.L': .3}, tor, w=.030, thick=.006, off=.014, name='shoulderstrap', mat=lea, n=9)); s2.dots(s2.curve[[6, 58]] + s2.normals[[6, 58]] * .007, .007, .004, brass)
    c.add(am.necklace(b, dlea, bone, n=7, z=.835, drop=.030, size=.040, field=tor))
    # ---- right shoulder: iron over leather with a raised peak; left upper arm: bone clasp on a cloth band
    c.add(ar.pauldron(b, 'R', iron, size=1.05, lames=2, trim=lea, collar=.020, jag=.0022, seed=4, studs=brass, lame_mat=lea, step=.003, hang=.46))
    sx = -1; Hp = H * 1.02; pole = unit(A(.42 * sx, .02, .90)); ex = unit(A(sx, 0, 0) - pole * (A(sx, 0, 0) @ pole)); Fp = np.stack([ex, FRONT, pole], 1); cp = J['shoulder.R'] - pole * .008 * H - ex * .010 * H; k_ = b.p['arm'] ** .62
    def crest(u_, v): az = (u_ - .5) * 2 * np.pi; return   .006 + .030 * np.exp(-(az / .50) ** 2) * sstep(.35, 1, v) + .004 * np.exp(-((np.abs(az) - np.pi) / .7) ** 2) * v + .006 * np.exp(-(az / .16) ** 2)
    cr = c.add(hard.plate(hard.dome(cp, Fp, A(.078, .074, .063) * Hp * k_, ((-180, 180), (3, 57)), crest), {'clav.R': .5, 'arm.R': .5}, 'crest.R', nu=16, nv=5, closed=True, thick=.007, mat=iron, dens=1.2, out=lambda G: G - cp)); cr.trim(.012, .003, lea)
    for S, vv in (('R', .64), ('L', .42)):
        bd = c.add(ar.limb_plate(b, 'shoulder.' + S, 'elbow.' + S, 'arm.' + S, lea if S == 'R' else team, v=(vv, vv + .16), off=.012, nu=10, nv=2, name='armband.' + S, thick=.006, add=None if S == 'R' else (lambda u_, v: .004 * np.sin(v * 9 + 2 * np.sin(u_ * 6.28)))))
        if S == 'R': bd.trim(.0045, .0014, dlea)
        L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); n_ = unit(ou + fr * .55); q = L(vv + .08); q = q + n_ * (b.f.rays(q[None], n_[None], 0, .15, first=True)[0] + .012); c.add(am.lathe([(.022, -.004), (.024, .002), (.018, .008), (.001, .011)], 'arm.' + S, 'clasp.' + S, n=10, c=q, axis=n_, mat=bone)).dots(q + n_ * .010, .006, -.003, dark)
        # forearm: leather binding, iron plate outside, cords
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=8, mat=lea, off=.006, amp=.0055, v0=.16, v1=1.03, name='wrap.' + S, nu=10, nv=7, seed=2 + side(S)))
        L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, iron, v=(.17, .74), th=(-72, 72), front=ou, off=.014, ridge=.007, flare=(.009, .002), nu=8, nv=4, name='bracer.' + S, thick=.006, point=.045)); br.trim(.008, .0024, edge); br.studs(at=.016, pitch=.042, r=.0045, h=.003, mat=brass)
        for v_ in (.36, .60):
            cc = L(v_); ds = [rot(d, a_) @ fr for a_ in np.linspace(0, 340, 18)]; br_ = [cc + q * (b.f.rays(cc[None], q[None], 0, .12, first=True)[0] + .009 + .0125 * sstep(.05, .35, q @ ou)) for q in ds]; c.add(hard.bar(br_ + br_[:1], [.0050], 'fore.' + S, 'cord.' + S, n=4, k=18, mat=cord, up=d, cap=False))
    # ---- skirts (under the hip armour), sash, bones
    A1 = flow(b, r, 'skA', -40, 14, .385, (10, 24), team, seed=4, n=4, off=.030, tear=.32); A2 = flow(b, r, 'skB', 2, 52, .425, (20, 40), team, seed=11, n=4, off=.020, tear=.36); A3 = flow(b, r, 'skC', 40, 96, .405, (34, 50), team, seed=7, n=4, off=.012, tear=.42, back=.25)
    B1 = flow(b, r, 'skD', 126, 188, .40, (30, 16), team, seed=15, n=4, off=.014, tear=.34, back=.20); B2 = flow(b, r, 'skE', 178, 238, .36, (18, 6), team, seed=21, n=4, off=.024, tear=.38, back=.20); c.add(A1, A2, A3, B1, B2)
    for q, sd in ((A1, 0), (A2, 1), (A3, 2), (B1, 3), (B2, 4)):          # stitched ornament along the hem, seams, tears
        uu = np.linspace(.03, .97, 80); dv = lambda u_, d_: np.clip(d_ / q.hem(u_), 0, .97); zz = np.linspace(.03, .97, 33)
        for d_, w_ in ((.535, .0052), (.625, .0052), (.505, .0026)): q.line(q.S(uu, dv(uu, d_)), w_, .0014, cord)
        q.line(q.S(zz, dv(zz, np.where(np.arange(33) % 2, .555, .605))), .0036, .0014, cord)
        g = np.random.default_rng(sd + 30)
        for _ in range(3): x0, y0 = g.uniform(.15, .85), g.uniform(.68, .80); q.line(q.S(np.array([x0, x0 + .01, x0 - .004]), np.array([y0, y0 + .035, y0 + .07])), .0060, -.0022, tint=(.18, .16, .16), taper=True)
    for S in 'LR':
        sx = side(S); rg = (34, 152) if sx > 0 else (-152, -34); wf = lambda V, S=S: (lambda k: {'thigh.' + S: k, 'hips': 1 - k})(.72 * sstep(.545 * H, .44 * H, V[:, 2]))
        W = hard.Wrap(b.f, A(0, J['hips'][1], .565 * H), A(0, J['hips'][1] + .001, .415 * H), th=rg, off=0, relax=6, first=False, rmax=.34); W.r = np.maximum.accumulate(W.r, 1)
        fa = c.add(hard.plate(lambda u_, v, W=W: W(u_, v * (1 - .16 * np.abs(2 * u_ - 1) ** 2.5), extra=.027 + .024 * v), wf, 'fauld.' + S, nu=11, nv=5, thick=.007, mat=scale, dens=1.05)); fa.trim(.017, .0032, lea); fa.studs(at=.0085, pitch=.045, r=.0048, h=.003, mat=brass)
        fb = c.add(hard.plate(lambda u_, v, W=W: W(.10 + .80 * u_, .02 + .36 * v * (1 - .5 * np.abs(2 * u_ - 1) ** 2), extra=.036 + .018 * v), wf, 'fauldtop.' + S, nu=8, nv=2, thick=.006, mat=lea)); fb.trim(.006, .0016, dlea)
    Ws = hard.Wrap(tor, T(0, .004, .618), T(0, .004, .550), off=.019, relax=4, convex=False, first=False); roll = lambda u_, v: .0095 * np.abs(np.sin(np.pi * (v * 3.2 + .35 * np.sin(u_ * 6.283 + 1) + .16 * np.sin(u_ * 19)))) ** .7 + .010 * np.sin(np.pi * v) + .0025 * np.sin(u_ * 75 + v * 4)
    c.add(hard.plate(lambda u_, v: Ws(u_, v, extra=roll(u_, v)) - Z * (.010 * np.sin(u_ * 6.283 - 3.4))[..., None], {'hips': .62, 'spine': .38}, 'sash', nu=22, nv=6, closed=True, thick=.008, mat=team, dens=1.1))
    R_ = lambda t, z_: (lambda d: A(0, J['hips'][1], z_ * H) + d * (np.max(b.f.rays(np.tile(A(0, J['hips'][1], z_ * H), (3, 1)) + Z * np.array([[-.03], [0], [.03]]), np.tile(d, (3, 1)), 0, .34, first=False))))(unit(A(np.sin(np.radians(t)), -np.cos(np.radians(t)), 0))); od = lambda t: unit(A(np.sin(np.radians(t)), -np.cos(np.radians(t)), 0)); at = lambda t, z_, o: R_(t, z_) + od(t) * o
    c.add(ar.skull(at(0, .580, .058), A(0, -1, .08), Z, .084, 'hips', bone, dark, kind='orc', tris=520))
    for s in (1, -1):
        c.add(hard.bar([at(s * 13, .582, .056), at(s * 32, .572, .060), at(s * 55, .553, .064), at(s * 76, .524, .064), at(s * 90, .492, .060)], np.array([.0165, .0110, .0110, .0120, .0145]), 'hips', f'rib{s}', n=7, k=7, mat=bone, dens=1.1))
        for j, (t, l, z_) in enumerate(((17, .200, .572), (31, .165, .562))):
            p0 = at(s * t, z_, .070); dn = unit(A(s * .10 + .10, -.12, -1)); P = [p0, p0 + dn * l * .3, p0 + dn * l * .72, p0 + dn * l + A(s * .012, -.004, 0)]; wd = {'hips': .62, 'thigh.L' if s > 0 else 'thigh.R': .38}; c.add(hard.bar(P, np.array([.0125, .0085, .0090, .0150]), wd, f'bone{s}{j}', n=6, k=4, mat=bone, keep='all')); c.add(am.lathe([(.006, -.014), (.0135, -.008), (.0135, .006), (.006, .012)], wd, f'bead{s}{j}', n=7, c=p0 + Z * .014, axis=dn, mat=brass if j else lea))
        for j in range(2): p0 = at(s * 6, .568 - .008 * j, .058); c.add(hard.strap([p0, p0 + A(s * .040, -.004, -.018 - .015 * j), p0 + A(s * (.075 + .01 * j), .002, -.052 - .020 * j)], 'hips', None, w=[.022, .018, .010], thick=.005, normal=FRONT, name=f'tie{s}{j}', mat=lea, n=3, stitch=False))
    c.add(am.pouch(b, dlea, at=(-.07, .085, .545), out=A(-.55, .8, 0), size=(.080, .090, .045), trim=brass))
    # ---- legs
    for S in 'LR':
        c.add(cl.wraps(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, turns=4, mat=lea, off=.007, amp=.006, v0=.40, v1=.80, name='thighwrap.' + S, nu=11, nv=4, tilt=.5, seed=3 + side(S)))
        c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=9, mat=lea, off=.011, amp=.0070, v0=.10, v1=.98, name='shinwrap.' + S, nu=11, nv=8, seed=6 + side(S)))
        P0, P1 = J['knee.' + S], J['ankle.' + S]; dd = P1 - P0; fr = unit(A(.18 * side(S), -1, 0)); gl = lambda o, th, rd, a0, a1: hard.Wrap(b.f, P0 + dd * a0, P0 + dd * a1, th=th, front=fr, off=o, relax=4, add=lambda u_, v: rd * np.exp(-((u_ - .5) / .10) ** 2))
        W1 = gl(.023, (-98, 98), .013, .08, .62); g1 = c.add(hard.plate(hard.edgecurve(W1, lo=lambda u_: .06 * np.abs(2 * u_ - 1), hi=lambda u_: 1 - .62 * np.abs(2 * u_ - 1) ** 1.2), 'shin.' + S, 'greave.' + S, nu=10, nv=5, thick=.007, mat=ironl, dens=1.1)); g1.trim(.009, .0028, edge)
        for s in (1, -1): g1.line([W1(np.array(.5 + s * x_), np.array(y_)) for x_, y_ in ((.06, .30), (.17, .20), (.20, .34), (.10, .46), (.16, .56))], .0050, .0010, gold)
        W2 = gl(.028, (-104, 104), .017, -.20, .25); g2 = c.add(hard.plate(hard.edgecurve(W2, lo=lambda u_: .30 * np.abs(2 * u_ - 1) ** 1.5, hi=lambda u_: 1 - .34 * np.abs(2 * u_ - 1) ** 1.3), {'shin.' + S: .55, 'thigh.' + S: .45}, 'kneeplate.' + S, nu=10, nv=5, thick=.007, mat=ironl, dens=1.15)); g2.trim(.009, .0028, edge); g2.studs(at=.018, pitch=.050, r=.0050, h=.0032, mat=brass)
        bt = c.add(ar.boot(b, S, dlea, lea, top=.10, tris=480, pointy=.7, shaft=1.05, cuff=0)); an = J['ankle.' + S]; t = unit(A(.22 * side(S), -1, 0)); o = np.cross(Z, t); fs = b.p['foot']; g0 = A(an[0], an[1], 0)
        tc = c.add(hard.plate(hard.dome(g0 + t * .088 * H * fs + A(0, 0, .004), np.stack([t, o, Z], 1), A(.0475, .0300, .0265) * H * fs, ((-100, 100), (6, 90)), lambda u_, v: .005 * np.exp(-((u_ - .5) / .07) ** 2)), 'toe.' + S, 'toecap.' + S, nu=8, nv=3, thick=.005, mat=ironl, out=lambda G, g0=g0, t=t: G - (g0 + t * .06 * H))); tc.trim(.009, .0024, edge); tc.studs(at=.018, pitch=.03, r=.004, h=.003, mat=brass)
        for x_, z_ in ((.048, .052), (.022, .066)): w_ = .0275 * H * fs; c.add(hard.strap([g0 + t * x_ * H * fs + o * w_ * k + Z * zz_ * H * fs for k, zz_ in ((-1.02, .010), (-.88, z_ * .66), (-.42, z_ * .95), (0, z_ * 1.02), (.42, z_ * .95), (.88, z_ * .66), (1.02, .010))], 'foot.' + S, None, w=.026, thick=.005, name='footstrap.' + S, mat=lea, n=7))
    c.add(sabre(b, 'R', steel, brass, dlea), sabre(b, 'L', steel, brass, dlea))
    # ---- nothing may poke through
    c.tuck('body', ['wrap*', 'shinwrap*', 'thighwrap*'], .003); c.tuck('body', ['bodice', 'sash', 'armband*', 'baldric', 'shoulderstrap'], .001, .02); c.tuck('wrap*', 'bracer*', .003, .02); c.tuck('boot*', ['shinwrap*', 'footstrap*', 'toecap*'], .003); c.tuck(['skA', 'skB', 'skC', 'skD', 'skE'], 'sash', .004, .04)
    return c, b

# ------------------------------------------------------------------ clips
def turn(c, ch, yaw):
    "turns the whole pose about the vertical axis by yaw[frame] degrees: hips, feet and head direction follow"
    r = c.rig; J = c.body.J; leg = np.linalg.norm(J['thigh.L'] - J['knee.L']) + np.linalg.norm(J['knee.L'] - J['ankle.L']); n = len(yaw); o = r.pos['hips'] * [1, 1, 0]
    for f in range(n):
        R = rot(Z, yaw[f]); h = ch['hips'][f]; v = R @ A(h[0], -h[1], 0); ch['hips'][f] = (v[0], -v[1], h[2]); ch['hipr'][f][2] += yaw[f]
        for S in 'LR':
            sx = side(S); q = ch['foot' + S][f]; p = r.pos['foot.' + S]; w = o + R @ (p * [1, 1, 0] + A(q[0] * sx, -q[1], 0) * leg - o) - p * [1, 1, 0]; ch['foot' + S][f] = (w[0] * sx / leg, -w[1] / leg, q[2]); ch['fp' + S][f][1] += yaw[f] * sx
    return ch
put, add = moves.put, moves.add
GUARD = dict(hips=(0, -.02, -.11), hipr=(7, 0, -16), spine=(4, 0, 4), chest=(3, 2, 7), footL=(.10, .20, 0), footR=(.12, -.20, 0), fpL=(0, 14), fpR=(0, 34), kneeR=(.6, 1), kneeL=(.30, 1), handL=(.46, .42, -.60), wdL=(.30, .88, .22), elL=(.6, -.6, -.5), handR=(.50, -.02, -.70), wdR=(.42, .84, -.12), elR=(.6, -.7, -.4), head=(-6, 0, 5))

def attack(st, D=1.0):          # right blade cuts inward at 40 %, the body keeps turning and the left blade follows backhand
    return anim.track({0: st, .20 * D: put(st, hips=(-.03, -.07, -.10), hipr=(2, 0, -48), spine=(0, 0, -9), chest=(-5, 5, -18), handR=(.66, -.22, .16), wdR=(.55, -.70, .50), elR=(.8, -.5, .2), handL=(-.20, .60, -.22), wdL=(-.85, .35, .30), elL=(.8, .3, -.2), head=(0, 0, 32), footR=(.12, -.26, 0)),
      .31 * D: put(st, hips=(-.03, -.08, -.12), hipr=(3, 0, -56), spine=(-1, 0, -12), chest=(-6, 6, -22), handR=(.68, -.30, .22), wdR=(.45, -.85, .35), elR=(.8, -.5, .3), handL=(-.26, .56, -.18), wdL=(-.92, .15, .30), elL=(.8, .3, -.1), head=(0, 0, 40), footR=(.12, -.26, 0)),
      .40 * D: put(st, hips=(.02, .16, -.17), hipr=(13, 0, 8), spine=(9, 0, 8), chest=(8, -4, 14), handR=(.06, .90, -.10), wdR=(-.12, .92, .42), elR=(.9, .1, .1), handL=(-.10, .55, -.10), wdL=(-.85, .30, .45), elL=(.8, .4, .1), head=(-10, 0, -8), footL=(.10, .42, 0), kneeL=(.2, 1)),
      .50 * D: put(st, hips=(.04, .19, -.19), hipr=(13, 0, 26), spine=(8, 0, 12), chest=(9, -4, 20), handR=(-.45, .56, -.40), wdR=(-.90, .20, .10), elR=(.8, .4, 0), handL=(.12, .74, -.02), wdL=(-.30, .85, .35), elL=(.9, 0, .1), head=(-10, 0, -26), footL=(.10, .42, 0)),
      .62 * D: put(st, hips=(.03, .17, -.16), hipr=(9, 0, 6), spine=(5, 0, -6), chest=(4, 4, -8), handR=(-.30, .50, -.45), wdR=(-.80, .45, .05), elR=(.8, .3, 0), handL=(.72, .30, .02), wdL=(.72, .60, .32), elL=(.8, -.3, .2), head=(-8, 0, 4), footL=(.10, .40, 0)),
      .74 * D: put(st, hips=(.02, .10, -.14), hipr=(8, 0, -6), spine=(4, 0, -5), chest=(4, 3, -6), handR=(.05, .40, -.55), wdR=(-.30, .85, .15), handL=(.70, .10, -.10), wdL=(.80, .35, .25), elL=(.8, -.4, 0), footL=(.10, .30, .03), head=(-6, 0, 6)), D: st}, D, lag=dict(head=.02))
def leap(st, D=.95):            # Q: coil, fly with both blades behind the head, land in a deep lunge and cut down
    return anim.track({0: st, .16 * D: put(st, hips=(0, -.05, -.34), hipr=(24, 0, -8), spine=(14, 0, 0), chest=(12, 0, 0), handR=(.45, -.45, -.55), wdR=(.25, -.75, -.10), handL=(.45, -.45, -.55), wdL=(.25, -.75, -.10), elR=(.7, -.9, .2), elL=(.7, -.9, .2), head=(-26, 0, 4)),
      .34 * D: put(st, hips=(0, .10, .30), hipr=(-4, 0, -6), spine=(-10, 0, 0), chest=(-16, 0, 0), handR=(.40, .10, .72), wdR=(.25, -.60, .75), elR=(.9, -.1, .3), handL=(.40, .10, .72), wdL=(.25, -.60, .75), elL=(.9, -.1, .3), footL=(.06, .38, .52), fpL=(30, 6), footR=(.06, -.40, .46), fpR=(62, 10), toeR=(10,), kneeL=(.2, 1), kneeR=(.3, 1), head=(4, 0, 0)),
      .50 * D: put(st, hips=(0, .20, .44), hipr=(6, 0, -4), spine=(-10, 0, 0), chest=(-20, 0, 0), handR=(.36, -.04, .80), wdR=(.20, -.85, .45), elR=(.9, -.1, .4), handL=(.36, -.04, .80), wdL=(.20, -.85, .45), elL=(.9, -.1, .4), footL=(.06, .55, .64), fpL=(4, 6), footR=(.08, -.42, .60), fpR=(66, 10), kneeL=(.2, 1), kneeR=(.3, 1), head=(-4, 0, 0)),
      .66 * D: put(st, hips=(0, .20, -.36), hipr=(30, 0, 0), spine=(16, 0, 0), chest=(16, 0, 0), handR=(.10, .82, -.34), wdR=(.10, .88, .48), elR=(.9, 0, 0), handL=(.12, .80, -.30), wdL=(.10, .84, .54), elL=(.9, 0, 0), footL=(.08, .56, 0), fpL=(0, 8), footR=(.12, -.34, .05), fpR=(38, 20), toeR=(34,), head=(-30, 0, 0)),
      .78 * D: put(st, hips=(0, .19, -.34), hipr=(28, 0, 0), spine=(14, 0, 0), chest=(16, 0, 0), handR=(.30, .58, -.52), wdR=(.40, .80, .40), handL=(.32, .56, -.50), wdL=(.40, .78, .46), footL=(.08, .56, 0), footR=(.12, -.34, .05), fpR=(38, 20), toeR=(34,), head=(-30, 0, 0)), D: put(st, toeR=(0,))}, D)
def whirl(c):                   # R: two and a half beats: wind up, two full turns with the blades at two heights, stop
    def f(st, D=1.6):
        o = dict(elR=(.6, -.6, .1), elL=(.6, -.6, .1), look=(0,)); lo = dict(hips=(0, 0, -.24), hipr=(12, 5, 0), spine=(4, 0, 4), chest=(4, 0, 8), footL=(.18, .10, 0), footR=(.18, -.12, 0), kneeL=(.5, 1), kneeR=(.5, 1), fpL=(6, 14), fpR=(16, 24))
        k = {0: st, .20 * D: put(st, hips=(0, -.03, -.24), hipr=(14, 0, -30), spine=(8, 0, -12), chest=(8, 0, -20), handR=(.60, -.36, -.18), wdR=(.70, -.70, .05), elR=(.7, -.7, 0), handL=(-.34, .52, -.24), wdL=(-.95, .20, .05), elL=(.8, .3, 0), head=(-10, 0, 40)),
             .34 * D: put(st, **o, **lo, handR=(.90, .10, -.08), wdR=(.93, -.32, .05), handL=(.86, .16, .06), wdL=(.90, .38, .16)),
             .48 * D: put(st, **o, **{**lo, 'hips': (0, 0, .02), 'hipr': (2, -7, 0), 'footL': (.05, .02, .14), 'footR': (.02, .0, .05), 'fpL': (40, 6), 'fpR': (34, 10)}, handR=(.80, .10, .36), wdR=(.86, -.34, .30), handL=(.84, .16, -.26), wdL=(.90, .36, -.18)),
             .62 * D: put(st, **o, **lo, handR=(.86, .10, -.26), wdR=(.92, -.34, -.10), handL=(.82, .16, .30), wdL=(.88, .38, .22)),
             .76 * D: put(st, **o, **{**lo, 'hips': (0, .02, -.20)}, handR=(.86, .20, .02), wdR=(.90, .30, .10), handL=(.86, .10, .02), wdL=(.90, -.30, .10)),
             .86 * D: put(st, hips=(0, .05, -.24), hipr=(14, 0, 4), chest=(8, 0, 6), handR=(.62, .45, -.30), wdR=(.60, .75, .15), handL=(.62, .30, -.30), wdL=(.65, .70, .20), look=(1,), head=(-12, 0, -4)), D: put(st, look=(1,))}
        ch = anim.track(k, D); n = len(ch['hips']); t = np.arange(n) / (n - 1); from scipy.interpolate import PchipInterpolator as PC; return turn(c, ch, PC([0, .20, .30, .72, .86, 1], [0, 0, 90, 640, 720, 720])(t))
    return f
def clips(c):
    def ed(n, ch):              # run: low, forward, blades trailing
        if n == 'walk':
            w = 2 * np.pi * np.arange(len(ch['hips'])) / (len(ch['hips']) - 1); s = np.sin(w)
            for S, k in (('R', 1), ('L', -1)): ch['hand' + S] = np.stack([.48 + .03 * s * k, -.12 - .22 * np.cos(w) * k, -.62 + .03 * np.cos(2 * w)], 1); ch['wd' + S] = np.stack([.42 + 0 * w, -.72 + .16 * np.cos(w - .4) * k, -.10 + .10 * np.cos(2 * w)], 1); ch['el' + S] = np.tile([.7, -.8, .1], (len(w), 1))
        return ch
    return moves.make(c, 'dual', walk=5.2, stance=GUARD, lean=17, death='back', custom=ed, extra=dict(attack=attack, cast=leap, ult=whirl(c)))
if __name__ == '__main__': kit_main(make, clips, team='#A3262B')
