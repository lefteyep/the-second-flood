"""HU_RuneGuard: tall elite guard.  Winged closed helmet, laminated pauldrons, split coat with luminous rune embroidery, very large rune glaive."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves, mats as M
from kit.anim import track
from kit.main import kit_main

# ------------------------------------------------------------------ ornaments (strokes in metres, x right, y down)
RUNES = [   # own flowing glyphs, box 0.8 x 1
 [[(.72, .06), (.18, .16), (.04, .55), (.32, .94), (.76, .82)], [(.36, .50), (.80, .50)]], [[(.40, 0), (.42, .68), (.12, .98)], [(.40, .34), (.72, .14), (.80, .48)]], [[(0, .40), (.18, .06), (.40, .40), (.62, .06), (.80, .40)], [(.40, .40), (.40, 1)]],
 [[(.08, 0), (.08, .60), (.40, .96), (.74, .60), (.74, .28)], [(.41, .04), (.41, .54)]], [[(.78, .96), (.10, .86), (.02, .36), (.42, .04), (.76, .34), (.46, .62), (.32, .42)]], [[(0, .20), (.50, .02), (.78, .28), (.38, .50), (.02, .76), (.34, .98), (.80, .84)]],
 [[(.22, .74), (.02, .38), (.40, .02), (.78, .38), (.58, .74)], [(.08, .98), (.72, .98)]], [[(.08, 1), (.08, .34), (.40, .02), (.72, .34), (.72, 1)], [(.40, .42), (.40, .78)]]]
def dense(P, n=40, smooth=True):
    P = np.asarray(P, float); P3 = np.c_[P, np.zeros(len(P))]
    if smooth and len(P) > 2: return catmull(P3, n)[:, :2]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]
def curl(x, y, r, a0, turns, n=34):
    "spiral that ends in (x, y)"
    t = np.linspace(0, 1, n); a = np.radians(a0) + turns * 2 * np.pi * t; q = r * (1 - .82 * t); return np.c_[x + np.cos(a) * q, y + np.sin(a) * q]
def mirr(L): return L + [np.asarray(p, float) * [-1, 1] for p in L]
def sew(p, S, W, L, strokes, w, mat, h=.0016, u0=.5):
    "embroiders strokes (metres from the point u0, top edge) onto the surface S(u, v)"
    for q in strokes: q = np.asarray(q, float); u = u0 + q[:, 0] / W; v = q[:, 1] / L; p.line(S(u, v), w, h, mat, soft=.35)
def rune_row(n, x0, x1, y, hgt, seed=0):
    out = []; g = np.random.default_rng(seed); idx = [int(i) for i in g.permutation(len(RUNES))] * 6
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        for s in RUNES[idx[i]]: out.append(dense([(x + (a - .4) * hgt * .85, y + (b - .5) * hgt) for a, b in s], 30))
    return out

# ------------------------------------------------------------------ rune blade: outline (x cutting side, z along the shaft), metres at 1.8 m
BLADE = [(-.012, .075), (.050, .098), (.072, .165), (.112, .245), (.110, .350), (.040, .520), (.150, .425), (.222, .280), (.254, .110), (.244, -.060), (.200, -.205), (.166, -.172), (.098, -.365), (.080, -.215), (.092, -.115), (.058, -.052), (-.012, -.035)]
SHARP = (0, 2, 5, 10, 11, 12, 16)
def blade_mat(c, k=1.):
    "dark blue steel, white-hot cutting edge, engraved runes that glow; local coordinates come from the slab"
    x, z = np.abs(c.uv[:, 0]) / k, c.uv[:, 1] / k; Q = np.c_[x, z]; O = dense(BLADE[5:11], 160); I = np.r_[dense(BLADE[1:6], 90), dense(BLADE[11:16], 90)]; do = cKDTree(O).query(Q)[0]; di = cKDTree(I).query(Q)[0]
    st = []; rows = [(.196, .275, 0), (.196, .180, 1), (.200, .085, 2), (.196, -.010, 4), (.180, -.105, 3)]
    for cx, cz, i in rows: st += [dense([(cx - .020 + (a - .4) * .052, cz + (.5 - b) * .066) for a, b in s], 50) for s in RUNES[i]]
    st += [dense([(.035, .020), (.075, .050), (.118, .030), (.105, -.012), (.082, .008)], 60), dense([(.075, .050), (.110, .085), (.142, .150)], 50), dense([(.105, -.012), (.135, -.060), (.128, -.120), (.112, -.200)], 60), dense([(.150, .300), (.140, .370), (.100, .435)], 50)]
    dr = cKDTree(np.concatenate(st)).query(Q)[0]; run = sstep(.0068, .0042, dr); halo = np.exp(-(dr / .016) ** 2)
    hot = sstep(.030, .024, do + .0025 * noise(c.P, .02, 3)); warm = np.exp(-(np.maximum(do - .024, 0) / .030) ** 2); rim = sstep(.0085, .0055, di)
    n = fbm(c.P, .05, 3); s = M.steel(c, col='#2C5C96', rough=.26, dent=.2, wear=.4, grad=.1, light=(.75, .90, 1.)); o = s['col']; o = M.mix(o, M.C('#5FA6E2'), np.clip(.55 * warm + .25 * halo, 0, 1)); o = M.mix(o, M.C('#CFEBFF'), np.clip(hot * .92 + rim * .75, 0, 1)); o = M.mix(o, M.C('#F2FBFF'), run)
    e = np.outer(.10 + .03 * n, (.10, .34, .80)) + np.outer(.46 * warm * (1 - hot), (.10, .42, .95)) + np.outer(.42 * halo * (1 - run), (.10, .45, 1.)) + np.outer(hot * (.66 + .22 * sstep(.018, .002, do)), (.42, .80, 1.)) + np.outer(rim * .34, (.35, .72, 1.)) + np.outer(run * .92, (.66, .92, 1.))
    s['col'] = o; s['emis'] = np.clip(e, 0, 1); s['metal'] = s['metal'] * (1 - .8 * np.maximum(np.maximum(hot, run), .4 * warm)); s['h'] = s['h'] - .0014 * run + .0010 * sstep(.030, .034, do); return s
def thread(c, col='#93C6F0', em=(.10, .38, .80), power=.80):
    "silver-blue embroidery thread: satin stitch, moderately luminous"
    n = noise(c.P, .006, 4); o = M.val(np.broadcast_to(M.C(col), c.P.shape), (1 + .06 * n) * (.72 + .28 * c.ao)); return dict(col=o, rough=np.full(len(o), .42), metal=np.full(len(o), .25), h=.0002 * n, emis=np.broadcast_to(np.asarray(em) * power, o.shape).copy())

def coat_cloth(c, **k):
    "team cloth heavy dyed wool with broad uneven tone, little dirt so that the team stays readable"
    r = M.cloth(c, team=1, weave=.8, wear=.5, dirt=.35, **k); r['col'] = r['col'] * (1.02 + .05 * np.clip(fbm(c.P, .22, 2, off=9), -1, 1))[:, None]; return r
def on(part, c, D):
    "points of a finished plate seen from c in the directions D"
    V = part.hi.V[part.hi.at['under'] < .5]; d, i = cKDTree(unit(V - c)).query(unit(np.asarray(D, float))); return V[i]

def glaive(b, S, m):
    H = b.H; s = H / 1.8; k = dict(bind='prop.' + S, held=True); r = .0172 * s; L0, L1 = .50 * H, .86 * H; zh = L1 - .085 * s; ps = ar.haft(L0, L1 * .62, r, m['wood'], k['bind'], n=8, k=4, wrap_mat=m['dlea'], wrap=(-.075 * s, .075 * s)); hs = 1.14 * s
    P = hard.smooth_poly(np.array(BLADE) * hs, 5, SHARP); bl = hard.slab(P, name='blade', prof=lambda d: .0012 + .0165 * s * np.clip(d / (.050 * hs), 0, 1) ** .8, bevel=.030 * hs, warp=lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1] + zh], mat=m['blade'], lo_step=.055 * hs, lo_inner=.12 * hs, simp=.0042, dens=1.55, **k); ps.append(bl)
    # steel sleeve that carries the blade, gold rings, engraved bands
    z0 = L1 * .56; pr = [(r * 1.05, z0 - .012 * s), (r * 1.60, z0), (r * 1.62, z0 + .018 * s), (r * 1.28, z0 + .026 * s), (r * 1.34, zh - .30 * s), (r * 1.95, zh - .285 * s), (r * 1.95, zh - .255 * s), (r * 1.36, zh - .240 * s), (r * 1.42, zh - .085 * s), (r * 1.75, zh - .070 * s), (r * 1.80, zh + .115 * s), (r * 1.45, zh + .130 * s), (r * .9, zh + .150 * s)]
    sl = am.lathe(pr, k['bind'], 'sleeve', n=8, mat=m['silver'], held=True, dens=1.15); ps.append(sl)
    for t0 in np.linspace(0, 2 * np.pi, 4)[:3]:      # winding gold tendrils on the sleeve
        for a, e in ((z0 + .04 * s, zh - .32 * s), (zh - .235 * s, zh - .10 * s), (zh - .06 * s, zh + .105 * s)):
            t = np.linspace(0, 1, 60); R = np.interp(a + (e - a) * t, [p[1] for p in pr], [p[0] for p in pr]); an = t0 + .75 * np.sin(t * (e - a) / (.055 * s) * np.pi); sl.line(np.c_[np.cos(an) * R, np.sin(an) * R, a + (e - a) * t], .0050 * s, .0009, m['gold'])
    for z, w, q in ((z0 + .009 * s, .020 * s, 1.72), (zh - .27 * s, .032 * s, 2.05), (zh - .075 * s, .020 * s, 1.95), (zh + .118 * s, .020 * s, 1.95)): ps.append(am.lathe([(r * q * .80, -w * .75), (r * q, -w * .40), (r * q, w * .40), (r * q * .80, w * .75)], k['bind'], 'goldring', n=8, c=(0, 0, z), mat=m['gold'], held=True))
    # back beak, langets, lower fittings with a pommel
    bk = hard.slab(hard.smooth_poly(np.array([(.005, .070), (-.050, .062), (-.110, .070), (-.200, .030), (-.125, .026), (-.070, .000), (-.045, -.045), (.005, -.055)]) * hs, 5, (0, 3, 7)), name='beak', thick=.030 * s, bevel=.022 * s, edge=.0012, warp=lambda q: np.c_[q[:, 0], -q[:, 2], q[:, 1] + zh], mat=m['silver'], lo_step=.06 * s, lo_inner=1., simp=.003, dens=1.1, **k); bk.trim(.008 * s, .0014, m['gold'], at=.004); ps.append(bk)
    for z in (-L0 + .20 * s, -L0 + .24 * s): ps.append(am.lathe([(r * 1.02, -.017 * s), (r * 1.28, -.009 * s), (r * 1.28, .009 * s), (r * 1.02, .017 * s)], k['bind'], 'wire', n=7, c=(0, 0, z), mat=m['steel'], held=True))
    ps.append(am.lathe([(.001, -L0 - .075 * s), (r * 1.25, -L0 - .066 * s), (r * 1.75, -L0 - .045 * s), (r * 1.30, -L0 - .020 * s), (r * 1.15, -L0 - .010 * s), (r * 1.45, -L0 + .10 * s), (r * 1.75, -L0 + .110 * s), (r * 1.70, -L0 + .125 * s), (r * 1.02, -L0 + .135 * s)], k['bind'], 'pommel', n=8, mat=m['silver'], held=True))
    return ar.in_hand(b, S, ps, 0.)

def wing(b, sx, m):
    "tall metal wing: six long feathers behind a short covert row, gold root with boss"
    u = b.hs; out = []; o = A(sx, 0, 0)
    def put(poly, off, name, mt, w):
        def warp(q):
            y, z = q[:, 0] / u, q[:, 1] / u; return b.h(0, 0, 0) + np.stack([sx * (.440 + off + .30 * np.clip(z - .55, 0, 2) ** 1.25 - .10 * np.clip(z - 1.15, 0, 1)) * u + q[:, 2], y * u, z * u], 1)
        q = hard.slab(np.array(poly) * u, 'head', name, thick=.034 * u, bevel=w * u * .8, edge=.0030, warp=warp, mat=mt, lo_step=.24 * u, lo_inner=1., simp=.021 * u, dens=1.15); out.append(q); return q
    for i, (y, z, a, L, w) in enumerate(((-.06, .56, 102, 1.20, .076), (.04, .57, 93, 1.17, .076), (.13, .56, 83, 1.08, .074), (.21, .53, 72, .94, .072), (.27, .49, 60, .78, .066), (.31, .43, 47, .60, .060))):
        q = put(emblem.feather(y, z, a, L, w, 34 - 3 * i, n=9, tip=.62), -.012 * i, f'feather{i}.{sx}', m['silver'], w); ln = np.array(emblem.feather(y, z, a, L * .93, .0008, 34 - 3 * i, n=9))[:9]
        q.line(np.array([b.h(0, 0, 0) + A(sx * (.440 - .012 * i + .30 * max(zz - .55, 0) ** 1.25 - .10 * max(zz - 1.15, 0)) * u + sx * .017 * u, yy * u, zz * u) for yy, zz in ln]), .0042, .0016, m['gold'], taper=True)
    for i, (y, z, a, L, w) in enumerate(((-.07, .50, 96, .50, .070), (.04, .50, 84, .48, .070), (.14, .48, 70, .42, .066), (.21, .43, 54, .34, .060))): q = put(emblem.feather(y, z, a, L, w, 26, n=8, tip=.6), .022 - .006 * i, f'covert{i}.{sx}', m['gold'] if i % 2 else m['silver'], w)
    out.append(am.lathe([(.001, .075 * u), (.050 * u, .066 * u), (.074 * u, .030 * u), (.088 * u, .022 * u), (.092 * u, -.02 * u)], 'head', f'wingboss.{sx}', n=7, c=b.h(sx * .455, .02, .53), axis=o, mat=m['gold'])); return out

def helm(b, m):
    "tall closed helmet: raised comb, gold brow and nasal, ribbed face plate with slots, two flared neck lames"
    h = ar.Helm(b); f = h.f; u = h.u; g = m['gold']
    h.ell((0, .03, .62), (.405, .475, .52), mat=1); h.ell((0, .08, .32), (.385, .43, .36), k=.10, mat=1); h.ell((0, -.15, .36), (.345, .405, .38), k=.06, mat=1); h.mus([(0, -.42, .90), (0, -.60, .55), (0, -.60, .28), (0, -.45, .04)], [.02, .050, .060, .03], k=.15, mat=1); h.cut((0, 0, .06), unit(A(0, .10, -1)))
    h.mus([(0, -.55, .70), (0, -.36, 1.03), (0, .02, 1.20), (0, .32, 1.10), (0, .54, .72)], [.024, .046, .056, .046, .020], k=.03, flat=1, mat=1); h.mus([(0, -.60, .70), (0, -.40, 1.055), (0, .02, 1.235), (0, .33, 1.13), (0, .565, .72)], [.018, .022, .024, .022, .014], k=.008, mat=2)
    h.mus([(.415, .02, .62), (.30, -.38, .635), (0, -.60, .675), (-.30, -.38, .635), (-.415, .02, .62)], [.030, .038, .050, .038, .030], k=.015, mat=2); h.mus([(0, -.62, .67), (0, -.672, .44), (0, -.62, .22), (0, -.50, .05)], [.040, .034, .028, .020], k=.015, mat=2)
    p = h.part({1: m['steel'], 2: g}, tris=690); q = lambda a, z: h.p(0, .0, z) + f.rays(h.p(0, 0, z)[None], unit(A(np.sin(a), -np.cos(a), 0))[None], 0, .4)[0] * unit(A(np.sin(a), -np.cos(a), 0)); path = lambda P, n=40: np.array([q(np.radians(a), z) for a, z in dense(P, n)])
    c0 = h.p(0, 0, .535); p.region(lambda P: ((np.abs(P[:, 2] - c0[2] - .14 * np.abs(P[:, 0] - c0[0])) < .034 * u) & (P[:, 1] < c0[1] - .13 * u) & (np.abs(P[:, 0] - c0[0]) > .040 * u) & (np.abs(P[:, 0] - c0[0]) < .31 * u)).astype(float), m['dark'], h=-.005)
    for s in (1, -1):
        for i in range(4): p.line(np.array([q(np.radians(s * (17 + 10 * i)), z) for z in np.linspace(.40 + .012 * i, .20 + .035 * i, 12)]), .0062, -.003, m['dark'])
        p.line(path([(s * 62, .56), (s * 58, .36), (s * 40, .16), (s * 12, .095)]), .0080, .0018, g); p.line(path([(s * 20, .79), (s * 45, .74), (s * 66, .84), (s * 48, .93), (s * 38, .84)]), .0066, .0013, g); p.line(path([(s * 172, .60), (s * 140, .54), (s * 112, .70), (s * 135, .84), (s * 150, .70)]), .0066, .0013, g)
        p.dots(np.array([q(np.radians(s * a), .725) for a in (100, 120, 140, 160)]), .0050, .003, g)
    out = [p]
    for i in range(2):
        def S(U, v, i=i): t = U * 2 * np.pi; R = (.375 + .085 * i + .115 * v ** 1.2) * u; fr = np.clip(np.cos(t), 0, 1); return np.stack([np.sin(t) * R * 1.0, b.h(0, .02, 0)[1] - np.cos(t) * R * (1.10 + .06 * fr), b.h(0, 0, 0)[2] + (.165 - .095 * i - .130 * v - .045 * fr ** 6 * v) * u], -1)
        w = hard.plate(S, {'head': .75, 'neck': .25} if i == 0 else {'head': .4, 'neck': .4, 'chest': .2}, f'aventail{i}', nu=14, nv=1, closed=True, thick=.006, mat=m['steel'], out=lambda P: (P - b.h(0, 0, 0)) * [1, 1, 0]); w.trim(.0078, .0024, g); out.append(w)
    return out

def make(draft=False):
    b = Body(1.95, 'human', legsp=2.7, sh=.138, arm=1.32, leg=1.32, wa=1.04, ch=1.20, hd=1.10, hand=1.28, foot=1.16, nk=1.3); c = Character('HU_RuneGuard', b, draft=draft); r = c.rig; H = b.H; J = b.J; q_ = H / 1.8
    c.webp_q = dict(base=71, normal=53, orm=46)
    steel = c.mat('steel', col='#77808C', dirt=.9, rough=.33); lsteel = c.mat('steel', col='#A2AAB6', dirt=.35, grad=.2, metal=.50, rough=.40); fsteel = c.mat('steel', col='#5E666F', dirt=.8, metal=.6, rough=.42); silver = c.mat('steel', col='#A9B0BA', rough=.30, dent=.35); gold = c.mat('gold', col='#B98D45'); mail = c.mat('mail', col='#8A9098', size=.020, rust=0., dark='#36383D'); lea = c.mat('leather', col='#453226'); dlea = c.mat('leather', col='#2E2520'); team = c.mat(coat_cloth); dark = c.mat('plain', col='#08090B'); wood = c.mat('wood', col='#573A26'); sole = c.mat('leather', col='#2A1E17'); goldT = c.mat('gold', col='#B4904F', metal=.62, rough=.46, scr=.2, dent=0.); sil = c.mat('steel', col='#A2A8B2', rough=.42, metal=.62, dent=.2)
    glow = c.mat(thread); gem = c.mat('crystal', col='#2F78C4', glow=.42); bmat = c.mat(blade_mat, k=1.14 * q_); m = dict(steel=steel, goldT=goldT, silver=silver, gold=gold, wood=wood, lea=lea, dlea=dlea, blade=bmat, dark=dark); fal = emblem.falcon(); trous = c.mat('cloth', col='#2C2A2C')
    # ---- mail body
    f = b.sculpt(h=.006, head=False, hands=None, skin=1); f.displace(lambda P: .005 * sstep(.45 * H, .50 * H, P[..., 2])); ms = f.mesh(); ms.at['mat'] = np.where(ms.V[:, 2] > .30 * H, mail, trous); b.limb_uv(ms); p = c.add(Part('body', ms, 'skin', tris=700, dens=.74, keep='cull'))
    # ---- cloth chains
    for n, y in (('robF', -1), ('robB', 1)): r.chain(n, 'hips', [(0, y * .115, .575 * H), (0, y * .150, .46 * H), (0, y * .175, .33 * H), (0, y * .19, .17 * H)], stiff=.36)
    rw = cl.robe_weights(b, r, follow=.86)
    # ---- surcoat on the torso
    top = c.add(ar.breastplate(b, team, z=(.838, .580), off=.013, keel=.006, waist=.004, thick=.005, name='surcoat', nu=18, nv=7, add=lambda u, v: cl.folds(u, v, 8, .0060, 6, .25))); W = top.W; TW, TL = .95 * q_, (.838 - .580) * H; SW = lambda u, v: W(np.mod(u, 1.), v)
    front = mirr([dense([(.030, .115), (.062, .085), (.102, .080), (.112, .115), (.086, .128), (.078, .105)], 50), dense([(.026, .165), (.066, .150), (.098, .175), (.082, .215), (.050, .205)], 50)])
    sew(top, SW, TW, TL, [p * [q_, q_] for p in front], .0085, glow); sew(top, SW, TW, TL, [p * q_ for p in mirr([dense([(.012, .05), (.045, .055), (.075, .035)], 30), dense([(.0, .205), (.026, .225), (.0, .250)], 30, False)])], .0075, goldT)
    # sigil between the shoulder blades: ring, rune, rays
    a = np.linspace(0, 2 * np.pi, 90); sig = [np.c_[np.cos(a) * .082, .165 + np.sin(a) * .082]] + [dense([((x - .4) * .085, .165 + (y - .5) * .100) for x, y in s_], 50) for s_ in RUNES[2]]; sew(top, SW, TW, TL, [p * q_ for p in sig], .0095, glow, u0=0.); sew(top, SW, TW, TL, [p * q_ for p in mirr([dense([(.012, .072), (.045, .060), (.078, .078), (.062, .098)], 40), dense([(.0, .285), (.030, .262), (.066, .272), (.056, .250)], 40)])], .0075, goldT, u0=0.)
    # ---- coat: two long panels, open in front and slit behind
    D = lambda t: unit(A(np.sin(t), -np.cos(t), 0)); rim = lambda t, o: b.f.rays(np.array([[0, 0, .57 * H]]), D(t)[None], 0, .4, first=False)[0] * D(t) + A(0, 0, .585 * H) + D(t) * o
    for sx, n in ((1, 'coat.L'), (-1, 'coat.R')):
        ts = np.linspace(.40, 3.10, 13); Lc = .425 * H; q = c.add(cl.panel([rim(sx * t, .012) for t in ts], [unit(D(sx * t) * (.22 + .06 * np.sin(t)) - Z) for t in ts], rw, L=Lc, name=n, nu=12, nv=6, n_folds=4.6, depth=.026, flare=.07, mat=team, out=[D(sx * t) for t in ts], seed=5 + sx, bulge=.012, start=.08, dens=1.12)); q.trim(.0165, .0020, goldT)
        Wc = np.linalg.norm(np.diff(q.S(np.linspace(0, 1, 60), np.full(60, .90)), axis=0), axis=1).sum(); q.line(q.S(np.linspace(.03, .97, 120), np.full(120, .845)), .0065, .0012, goldT)
        sew(q, q.S, Wc, Lc, rune_row(8, -.42 * Wc, .47 * Wc, .905 * Lc, .066 * q_, 3 + sx), .0095, glow, .0014)
        q.dots(np.array([q.S(np.array(.052), np.array(v)) for v in np.arange(.10, .84, .062)]), .0062, .0034, gold)
        k = [dense([(.035, .70), (.075, .66), (.110, .70), (.095, .745), (.066, .73)], 50), dense([(.035, .77), (.075, .80), (.13, .775), (.165, .80), (.150, .765)], 50)]; w1 = .80 * Wc; sew(q, q.S, w1, 1., [p * [q_, 1] for p in k], .0085, goldT, u0=.02); sew(q, q.S, w1, 1., [p * [-q_, 1] for p in k], .0085, goldT, u0=.98)
        u_ = .36; g_ = lambda du, dv: q.S(np.array(u_ + du), np.array(.45 + dv)); tx = unit(g_(.13, 0) - g_(-.13, 0)); ty = unit(g_(0, -.2) - g_(0, .2)); nn = unit(np.cross(tx, ty)); nn = nn * np.sign(nn @ D(sx * (.4 + 2.7 * u_))); tx = np.cross(ty, nn); q.emblem(fal, g_(0, 0), tx, ty, .118 * q_, h=.0022, mat=sil, n=nn, depth=.16)
    # ---- pointed tabard in front
    ts = np.linspace(-.50, .50, 9); Lt = .315 * H; q = c.add(cl.panel([rim(t, .023) for t in ts], unit(A(0, -.15, -1)), lambda V: r.chain_weights(V, 'robF', .05), L=Lt, name='tabard', nu=6, nv=7, n_folds=1.2, depth=.007, flare=.02, point=.12, mat=team, out=FRONT, seed=2, bulge=.010, dens=1.55, us=[0, .16, .33, .5, .67, .84, 1])); q.trim(.0150, .0022, goldT)
    Wt = np.linalg.norm(q.S(np.array(0.), np.array(.6)) - q.S(np.array(1.), np.array(.6))); q.emblem(fal, q.S(np.array(.5), np.array(.262)), X, Z, .066 * q_, h=.0022, mat=sil, n=FRONT, depth=.08)
    y = lambda P: [np.asarray(p, float) * [Wt, Lt] for p in P]; sew(q, q.S, Wt, Lt, mirr(y([dense([(.06, .56), (.16, .50), (.22, .42), (.18, .35)], 40), dense([(.19, .475), (.31, .43), (.33, .36)], 30), dense([(.08, .66), (.24, .62), (.33, .55), (.24, .515), (.18, .56)], 50), dense([(.04, .87), (.13, .78), (.29, .76), (.31, .84), (.20, .85)], 50)])), .0098, glow, .0016)
    sew(q, q.S, Wt, Lt, mirr(y([dense([(0, .66), (.13, .59)], 20, False), dense([(0, .76), (.12, .70), (.34, .69)], 30)])), .0085, goldT); q.dots(q.S(np.full(2, .5), np.array([.53, .60])), .0085, .004, gold)
    # ---- girdle with points, rune clasp
    G = hard.Wrap(b.f, b.T(0, 0, .640), b.T(0, 0, .560), off=.031, relax=6, first=False, rmax=.30 * q_, add=lambda u, v: .012 * v ** 2 + .0035 * (np.abs(v - .5) < .16)); pt = lambda u: 1. + .42 * np.exp(-((u - .5) / .055) ** 2) + .18 * np.exp(-((np.minimum(u, 1 - u)) / .06) ** 2); gd = c.add(hard.plate(hard.edgecurve(G, hi=pt), {'hips': .45, 'spine': .55}, 'girdle', nu=22, nv=3, closed=True, thick=.007, mat=steel, us=np.sort(np.r_[np.linspace(0, .40, 9), .46, .5, .54, np.linspace(.60, 1, 9)]))); gd.trim(.0110, .0028, gold); gd.dots(np.array([G(np.array(u), np.array(.5)) for u in np.arange(.02, 1, .0465) if abs(u - .5) > .09]), .0058, .0036, gold)
    cc = G(np.array(.5), np.array(.50)) + FRONT * .004; bd = {'hips': .45, 'spine': .55}; cp = c.add(am.lathe([(.066 * q_, -.012), (.067 * q_, .007), (.060 * q_, .014), (.053 * q_, .006), (.0005, .010)], bd, 'clasp', n=12, axis=FRONT, c=cc, mat=gold, dens=1.7)); cp.region(lambda P: (np.linalg.norm((P - cc) * [1, 0, 1], axis=1) < .0535 * q_).astype(float), dark)
    for s_ in RUNES[2]: cp.line(np.array([cc + FRONT * .009 + X * (x - .4) * .080 * q_ + Z * (.5 - y_) * .078 * q_ for x, y_ in dense(s_, 40)]), .0125, .0018, glow)
    for sx in (1, -1): c.add(hard.bar([cc + X * sx * .060 * q_, cc + A(sx * .095, .003, .018) * q_, cc + A(sx * .128, .012, .004) * q_, cc + A(sx * .118, .010, -.022) * q_], np.array([.009, .0085, .0075, .003]) * q_, bd, f'claspwing{sx}', n=5, k=5, mat=gold))
    # ---- crossed baldrics with plates, bosses under the shoulders
    for sx in (1, -1):      # laid on the surcoat itself, so they never sink in: angle and height run along the strap
        for back in (0, 1):
            ua = lambda q: (.5 + sx * (.115 - .245 * q)) if not back else (-sx * (.122 + .012 * q))
            def Sb(u, v, back=back, ua=ua, sx=sx): w_ = .046 * q_; return W(np.mod(ua(u) + (v - .5) * w_ * (1. if back else .89) / TW * sx, 1.), .05 + (.70 if back else .715) * u + (0 if back else 1) * (v - .5) * w_ * .47 / TL, extra=(.0045 if back else .0085 + .004 * (sx > 0)) + .0015 * (1 - (2 * v - 1) ** 2))
            st = c.add(hard.plate(Sb, {'chest': .62, 'spine': .38}, f'baldric{sx}{back}', nu=7, nv=1, thick=.011, mat=lea, lip=.004, out=(lambda G_: (G_ - b.T(0, 0, .7)) * [1, 1, 0]))); st.bind = top.bind; st.trim(.0070, .0018, gold); st.dots(np.array([Sb(np.array(u), np.array(.5)) for u in np.linspace(.12, .88, 6)]), .0062, .0038, gold)
    cm = W(np.array(.5), np.array(.50)); c.add(am.lathe([(.036 * q_, -.014), (.038 * q_, .010), (.030 * q_, .017), (.025 * q_, .012), (.0005, .022)], top.bind, 'chestboss', n=9, axis=FRONT, c=cm + FRONT * .013, mat=gold)); c.parts[-1].region(lambda P: (np.linalg.norm((P - cm) * [1, 0, 1], axis=1) < .0255 * q_).astype(float), gem)
    # ---- gorget: high steel collar
    gz0, gz1 = .893, .838
    def Gg(u, v): t = u * 2 * np.pi; R = (.062 + .034 * v ** 1.6 + .006 * (1 - v) ** 3) * H; z = (gz0 + (gz1 - gz0) * v) * H - (.020 * np.clip(np.cos(t), 0, 1) ** 2 * (.7 + .5 * v)) * H + .004 * H * np.clip(-np.cos(t), 0, 1); cy = b.T(0, .004, .86)[1]; return np.stack([np.sin(t) * R * 1.10, cy - np.cos(t) * R, z], -1)
    c.add(hard.plate(Gg, {'chest': .75, 'neck': .25}, 'gorget', nu=16, nv=3, closed=True, thick=.006, mat=steel, out=lambda P: P * [1, 1, 0])).trim(.0095, .0026, gold); go = c.parts[-1]
    for sg in (1, -1):
        for st_ in ([(.02, .30), (.06, .62), (.12, .50), (.09, .34), (.065, .46)], [(.14, .62), (.20, .45), (.26, .62), (.23, .72)]): z = dense(st_, 50); go.line(Gg(np.mod(sg * z[:, 0], 1.), z[:, 1]), .0068, .0014, gold)
    go.dots(Gg(np.arange(.03, 1, .0625), np.full(16, .80)), .0052, .0032, gold)
    # ---- arms and legs
    for S in 'LR':
        sx = ar.side(S); pa = c.add(ar.pauldron(b, S, silver if False else steel, size=1.17 if S == 'R' else 1.12, lames=4, trim=gold, flare=.013, collar=.008, ridge=.010, nu=14)); cap = pa[0]; Jc = J['shoulder.' + S]
        for sy in (1, -1):
            for st_ in ([(10, 30), (38, 52), (62, 40), (50, 24), (36, 32)], [(66, 62), (92, 52), (112, 62), (104, 70)]): z = np.radians(dense(st_, 60)); el, po = z[:, 0] * sy, z[:, 1]; cap.line(on(cap, Jc - A(0, 0, .012), np.c_[sx * np.sin(po) * np.cos(el), -np.sin(po) * np.sin(el), np.cos(po)]), .0068, .0013, gold)
        def Hp(u, v, sx=sx): t = (u - .5) * 2; k_ = np.cos(t * np.pi / 2) ** .5 if np.ndim(t) == 0 else np.clip(np.cos(t * np.pi / 2), 0, 1) ** .5; return np.stack([sx * (.0800 - .006 * t ** 2 + .026 * v ** 1.2 * k_) * H, b.T(0, .004, .84)[1] + (t * .070) * H, (.876 - .012 * t ** 2 + (.038 * v) * k_ + .004 * v) * H], -1)
        c.add(hard.plate(Hp, {'clav.' + S: .8, 'chest': .2}, 'haute.' + S, nu=7, nv=1, thick=.007, mat=steel, double=True, out=lambda P, sx=sx: P * 0 + A(sx, 0, -.2))).trim(.0085, .0024, gold); bs = b.T(sx * .098, -.098, .800); c.add(am.lathe([(.034 * q_, -.012), (.036 * q_, .004), (.028 * q_, .011), (.022 * q_, .007), (.0005, .016)], {'chest': .6, 'clav.' + S: .4}, 'boss.' + S, n=8, axis=unit(A(sx * .35, -1, .10)), c=bs, mat=gold)); c.parts[-1].region(lambda P, o=bs: (np.linalg.norm((P - o) * [1, .4, 1], axis=1) < .0225 * q_).astype(float), silver)
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=.010, r=.037, point=.020, nu=8, front=A(sx, .30, 0))); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        va = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.20, .98), off=.012, ridge=.004, flare=(.013, .010), front=ou, trim=gold, nu=11, nv=3, name='vambrace.' + S)); VW = va.W; vl = np.linalg.norm(J['wrist.' + S] - J['elbow.' + S]) * .78
        oval = dense([(.5 + .13 * np.sin(t), .50 - .36 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 13)], 90); va.line(VW(oval[:, 0], oval[:, 1]), .0062, .0018, gold)
        for s_ in ([(.5, .22), (.46, .36), (.54, .50), (.46, .64), (.5, .78)], [(.46, .36), (.42, .44), (.45, .50)], [(.54, .50), (.58, .58), (.55, .64)]): z = dense(s_, 40); va.line(VW(z[:, 0], z[:, 1]), .0072, .0012, glow)
        c.add(ar.glove(b, S, dlea, plate_mat=steel, tris=258)); c.add(ar.boot(b, S, fsteel, sole, top=.085, tris=325, cuff=0, plates=5, plate_mat=lsteel, bulk=.91)); c.add(ar.cop(b, 'knee', S, lsteel, gold, wing=.016, r=.039, nu=8, point=.015))
        gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, lsteel, v=(.13, .95), off=.009, ridge=.011, flare=(.010, .010), trim=gold, point=.028, nu=10, nv=4, name='greave.' + S)); gr.line(gr.W(np.linspace(.30, .70, 30), .30 + .10 * np.abs(np.linspace(-1, 1, 30))), .0055, .0016, gold)
        c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, lsteel, v=(.35, .94), th=(-150, 150), off=.010, ridge=.005, flare=(.004, .008), nu=8, nv=3, name='cuisse.' + S, trim=gold))
    # ---- helmet
    c.add(helm(b, m)); [c.add(wing(b, s_, m)) for s_ in (1, -1)]
    c.add(glaive(b, 'R', m))
    c.tuck('body', ['surcoat', 'greave*', 'cuisse*', 'vambrace*']); c.tuck('body', 'elbowcop*', .012, .05); c.tuck('body', ['pauldron*', 'gorget'], .014, .05); c.tuck('boot*', 'greave*'); c.tuck(['coat.L', 'coat.R'], 'tabard', .006); c.tuck(['coat.L', 'coat.R', 'tabard', 'surcoat'], 'girdle', .005); c.tuck('surcoat', 'gorget', .010, .05)
    return c, b

STANCE = dict(handR=(.12, .32, -.50), wdR=(-.36, .50, .80), grip2=(.56,), handL=(-.05, .60, -.35), hipr=(3, 0, -28), head=(-2, 0, 12))
def slash(st, D=1.1):
    "heavy diagonal cut from the right shoulder: load the back leg, step in, blade lands at 40 %, sweeps through low left, recover"
    P = moves.put
    return {0: st, .12 * D: P(st, hips=(0, -.05, -.09), chest=(5, 0, 2), handR=(.14, .26, -.46), wdR=(-.18, .40, .90)),
            .24 * D: P(st, hips=(-.02, -.13, -.08), hipr=(-4, 0, -50), spine=(-6, 0, -6), chest=(-9, 0, -12), handR=(.26, .14, -.14), wdR=(.30, -.10, .95), elR=(.9, -.5, -.2), grip2=(.42,), elL=(.7, .3, -.3), head=(0, 0, 36)),
            .31 * D: P(st, hips=(-.02, -.14, -.07), hipr=(-6, 0, -56), spine=(-8, 0, -8), chest=(-12, 0, -15), handR=(.28, .08, -.04), wdR=(.40, -.38, .83), elR=(.9, -.5, .0), grip2=(.40,), elL=(.7, .3, -.1), head=(2, 0, 42)),
            .40 * D: P(st, hips=(.02, .17, -.18), hipr=(14, 0, -4), spine=(10, 0, 5), chest=(12, 0, 9), handR=(-.02, .48, -.34), wdR=(-.12, .90, .46), elR=(.9, -.3, -.4), grip2=(.42,), footL=(.05, .44, 0), kneeL=(.1, 1), head=(-12, 0, -4)),
            .50 * D: P(st, hips=(.03, .19, -.21), hipr=(17, 0, 10), spine=(12, 0, 8), chest=(14, 0, 16), handR=(-.12, .42, -.46), wdR=(-.62, .74, .14), elR=(.9, -.1, -.3), grip2=(.42,), footL=(.05, .44, 0), kneeL=(.1, 1), head=(-14, 0, -14)),
            .60 * D: P(st, hips=(.03, .17, -.20), hipr=(15, 0, 12), spine=(10, 0, 8), chest=(13, 0, 17), handR=(-.10, .40, -.48), wdR=(-.72, .66, .12), elR=(.9, -.1, -.3), grip2=(.43,), footL=(.05, .44, 0), head=(-12, 0, -14)),
            .80 * D: P(st, hips=(.01, .06, -.12), hipr=(7, 0, -12), handR=(.02, .36, -.46), wdR=(-.52, .62, .52), grip2=(.50,), footL=(.04, .30, .02), head=(-5, 0, 2)), D: st}
def fall(ch):
    "the glaive drops flat beside the body instead of standing up"
    n = len(ch['wdR']); t = np.arange(n) / (n - 1); k = sstep(.46, .74, t)[:, None]; ch['wdR'] = ch['wdR'] * (1 - k) + np.array([.80, -.13, .56]) * k; ch['handR'] = ch['handR'] + np.array([0, -.07, 0]) * k; return ch
def clips(c):
    st = {**moves.STANCE['polearm'], **STANCE}
    def ed(n, ch): return track(slash(st, 1.1), 1.1, lag=dict(head=.02)) if n == 'attack' else fall(ch) if n == 'death' else ch
    return moves.make(c, 'polearm', walk=3.7, attack=1.1, stance=STANCE, heavy=.25, custom=ed)
if __name__ == '__main__': kit_main(make, clips, team='#2C5FC4')
