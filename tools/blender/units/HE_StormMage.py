"""HE_StormMage: Orvell Sturmrune, storm mage.  Severe old man, swept-back grey hair, long white beard; open floor-length coat with a high collar
and wide hanging sleeves over a darker robe with two pointed, embroidered panels; belt with a rhombic clasp; tall staff, golden claw, glowing crystal.
All cloth layers are shot from ONE radius table of the armless body (Cloth.r0), so that they stay in order: tunic < robe < panels < belt < coat."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit.anim import track
from kit import armor as ar, arms as am, cloth as cl, emblem as em, hard, moves, mats
from kit.main import kit_main
TAU = 2 * np.pi
def mapc(M, q): q = np.broadcast_arrays(*q); return ndimage.map_coordinates(M, [np.ravel(x) for x in q], order=1, mode='nearest').reshape(q[0].shape)

# ------------------------------------------------------------------ materials
def team_cloth(c, k=1., brocade=0., **kw):
    "team coloured cloth, k = brightness of the layer, brocade = tone-on-tone woven lozenges"
    r = mats.cloth(c, team=1, weave=.45, wear=.45, dirt=.55, **kw); o = r['col'] * k
    if brocade:
        a, v = c.uv[:, 0] / .050, c.uv[:, 1] / .085; p, q = a + v, a - v; d = np.minimum(np.abs(p - np.round(p)), np.abs(q - np.round(q))); x = np.hypot(p - np.floor(p) - .5, q - np.floor(q) - .5); m = np.maximum(sstep(.075, .035, d), sstep(.20, .12, x)); o = o * (1 - brocade * .16 * m)[:, None]; r['rough'] = r['rough'] - .16 * m * brocade; r['h'] = r['h'] + .0004 * m * brocade
    r['col'] = o; return r
def thread(c, col='#B08A46', **kw):
    "gold embroidery: raised satin stitches, worn and darker in the folds"
    P = c.P; m = fbm(P, .03, 3, off=4); s = np.sin((P[:, 0] * .6 + P[:, 2] + P[:, 1] * .5) / .0028 * TAU); o = mats.val(np.broadcast_to(mats.C(col), P.shape), 1 + .10 * s + .10 * m); o = mats.mix(o, mats.C('#4A3418'), np.clip(np.clip(-c.big, 0, 1) * .7 + (1 - c.ao) * .6 + .5 * sstep(1.0, 2.0, m), 0, .85)); o = mats.mix(o, mats.C('#E9CC8C'), sstep(.1, .9, c.big + .25 * m) * .28)
    return dict(col=o, rough=np.clip(.46 + .08 * m, 0, 1), metal=np.full(len(P), .55), h=.0003 * s)

def old_hair(c, **kw):
    "hair with deep shadows between the locks (white hair burns out in the light of the game otherwise)"
    r = mats.hair(c, **kw); f = noise(np.c_[c.uv[:, 0] / .0034, c.uv[:, 1] / .10, c.uv[:, 0] * 0], 1., 11); g = noise(np.c_[c.uv[:, 0] / .013, c.uv[:, 1] / .16, c.uv[:, 0] * 0], 1., 17); v = np.clip(-c.curv * 1.1 - .6 * c.big, 0, 1); r['col'] = np.clip(mats.val(r['col'], (1 + .13 * f + .15 * g + .22 * np.clip(c.curv, 0, 1)) * (1 - .72 * v)) * mats.mix(A(1., 1., 1.), A(.92, .86, .78), np.clip(v + .3 * (1 - c.ao), 0, 1)), 0, 1); r['h'] = r['h'] + .0011 * f + .0012 * g; return r

# ------------------------------------------------------------------ ornaments (own designs, unit box)
def scroll(x, y, a, L, turn=1.15, w=.045, bend=1):
    "tendril that starts at (x, y) in direction a (degrees) and rolls up into a small volute"
    n = 34; t = np.linspace(0, 1, n); ang = np.radians(a) + bend * (t ** 2.1) * turn * TAU; st = L / n * (1.55 - 1.25 * t); q = np.c_[x + np.r_[0, np.cumsum(np.cos(ang) * st)[:-1]], y + np.r_[0, np.cumsum(np.sin(ang) * st)[:-1]]]; d = unit(np.gradient(q, axis=0)); nn = np.c_[-d[:, 1], d[:, 0]]; W = (w * np.sin(np.clip(t * 1.05 + .10, 0, 1) * np.pi) ** .6 + w * .16)[:, None]; e = q[-1]; dot = [(e[0] + w * 1.25 * np.cos(k), e[1] + w * 1.25 * np.sin(k)) for k in np.linspace(0, TAU, 14)[:-1]]
    return [[tuple(p) for p in np.r_[q + nn * W, (q - nn * W)[::-1]]], dot]
def loz(x, y, a, b, c=.0): return [(x, y + b), (x + a * (.5 - c), y + b * .32), (x + a, y), (x + a * (.5 - c), y - b * .32), (x, y - b), (x - a * (.5 - c), y - b * .32), (x - a, y), (x - a * (.5 - c), y + b * .32)]
def both(P): return P + [em.mir(p) for p in P]
def e_hem():
    "repeat for hems: lozenge between two storm scrolls"
    P = [loz(0, .12, .13, .74), loz(1, -.25, .09, .34), loz(-1, -.25, .09, .34)] + both(scroll(.13, -.45, 12, 1.55, 1.05, .062) + scroll(.62, -.62, 60, .75, .8, .045, -1)); return em.Emblem(P)
def e_tall():
    "spine of the upper panel: lozenges on a stem with antler-like scrolls (narrow)"
    P = [loz(0, .86, .050, .085), loz(0, .52, .045, .07), loz(0, .10, .050, .10), loz(0, -.55, .085, .16, .06), em.taper([(0, .80), (0, .1), (0, -.45)], [.007, .010, .007])]
    for y, L, w in ((.66, .34, .016), (.40, .42, .018), (.14, .40, .017)): P += both(scroll(.012, y - .12, 38, L, .95, w))
    P += both(scroll(.03, -.62, 20, .42, 1.0, .018) + [em.taper([(.02, .30), (.10, .42), (.15, .60)], [.004, .013, .002])]); return em.Emblem(P, n=1024)
def e_point():
    "ornament for the tip of the long panel"
    P = [loz(0, .28, .13, .52, .05), loz(0, -.42, .10, .20)] + both(scroll(.10, -.18, 18, 1.55, 1.05, .062) + scroll(.14, .15, 40, 1.0, .95, .055, -1) + [em.taper([(.05, -.55), (.30, -.42), (.62, -.10)], [.006, .030, .004])]); return em.Emblem(P)
def e_chest():
    P = [loz(0, .42, .11, .15), loz(0, -.22, .10, .20), em.taper([(0, .30), (0, 0)], [.022, .022]), em.taper([(0, -.4), (0, -.95)], [.022, .006])]
    P += both([em.taper([(.07, .42), (.30, .52), (.46, .95)], [.045, .040, .006]), em.taper([(.24, .50), (.50, .55), (.72, .78)], [.035, .030, .005]), em.taper([(.12, .38), (.45, .32), (.80, .46)], [.035, .030, .005])] + scroll(.05, .10, -8, .95, 1.1, .040)); return em.Emblem(P)
def e_sigil():
    "storm sigil on the back: broken ring, long star, lightning in the middle"
    P = []; H_ = []
    for a0 in (20, 110, 200, 290):
        t = np.radians(np.linspace(a0, a0 + 50, 16)); P.append([(np.cos(x) * .66, np.sin(x) * .66) for x in t] + [(np.cos(x) * .55, np.sin(x) * .55) for x in t[::-1]]); t = np.radians(np.linspace(a0 + 4, a0 + 46, 14)); P.append([(np.cos(x) * .50, np.sin(x) * .50) for x in t] + [(np.cos(x) * .465, np.sin(x) * .465) for x in t[::-1]])
    for i in range(4): a = i * np.pi / 2; L = (.74, 1.02, .74, 1.08)[i]; d, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); P.append([tuple(d * r + n * w) for r, w in ((.36, 0), (.60, .105), (L, 0), (.60, -.105))])
    P.append([(.07, .40), (-.20, -.05), (-.035, -.02), (-.10, -.42), (.20, .07), (.035, .04)]); P += both(scroll(.16, -.74, 5, .85, 1.0, .040) + scroll(.16, .74, -5, .70, 1.0, .034, -1)); return em.Emblem(P)

class OnSurf:
    "maps points in space back to (u, v) of a parametric surface; for ornaments that follow a hem"
    def __init__(s, S, nu=420, nv=150, v0=0., v1=1.):
        U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(v0, v1, nv), indexing='ij'); P = np.asarray(S(U, V)); du = np.gradient(P, axis=0) * (nu - 1); dv = np.gradient(P, axis=1) * (nv - 1) / (v1 - v0); s.P, s.U, s.V = P.reshape(-1, 3), U.ravel(), V.ravel(); s.du = (du / np.maximum((du ** 2).sum(-1, keepdims=True), 1e-9)).reshape(-1, 3); s.dv = (dv / np.maximum((dv ** 2).sum(-1, keepdims=True), 1e-9)).reshape(-1, 3); s.T = cKDTree(s.P)
        s.Lu = np.linalg.norm(np.diff(P[:, -1], axis=0), axis=-1).sum(); s.Lv = np.linalg.norm(np.diff(P[nu // 2], axis=0), axis=-1).sum() / (v1 - v0)
    def __call__(s, Q): d, j = s.T.query(Q, workers=2); w = Q - s.P[j]; return s.U[j] + (w * s.du[j]).sum(1), s.V[j] + (w * s.dv[j]).sum(1), d
def hem_tiles(S, E, n, h, at, **k):
    "region function: emblem E repeated n times along the hem, tile height h (m), centre `at` metres above the hem"
    o = OnSurf(S, v0=.55, **k)
    def f(P):
        u, v, d = o(P); e = (1 - v) * o.Lv; pitch = o.Lu / n; x = (u * n - np.floor(u * n)) * 2 - 1; y = (e - at) / (h * .5); q = sstep(-.02, .02, E(np.clip(x, -1, 1), np.clip(y, -1.1, 1.1))); return q * (np.abs(y) < 1.05) * (d < .02)
    return f
def panel_orn(S, E, y0, y1):
    "region function: emblem on the middle axis of a panel between y0 and y1 (metres above the hem)"
    o = OnSurf(S, 90, 260); hs = (y1 - y0) / 2
    def f(P): u, v, d = o(P); w = np.linalg.norm(np.diff(np.asarray(S(np.array([.49, .51]), np.array([.7, .7]))), axis=0)) / .02; x = (u - .5) * w / hs; y = ((1 - v) * o.Lv - (y0 + y1) / 2) / hs; return sstep(-.008, .008, E(x, y)) * (d < .02) * (np.abs(y) < 1.1)
    return f

# ------------------------------------------------------------------ cloth layers
class Cloth:
    def __init__(s, b, draft):
        s.b = b; H = s.H = b.H; J = b.J; f = Field([-.24 * H, -.17 * H, .02], [.24 * H, .20 * H, .96 * H], .008); f.mir = True; b._torso(f, 1, True); b._legs(f, 1, True, None); b._neck(f, 1)
        f.ell(J['shoulder.L'] + A(.014, 0, -.015) * H, A(.053, .052, .054) * H, k=.08, mat=1); s.f = f; s.th = np.linspace(0, TAU, 145); s.z = np.linspace(.50, .80, 61) * H
        T, Z_ = np.meshgrid(s.th, s.z, indexing='ij'); O = np.stack([0 * T, s.ay(Z_), Z_], -1); r = f.rays(O, s.dir(T), 0, .30 * H); r = ndimage.median_filter(r, 5, mode='nearest'); q = np.concatenate([r[:-1], r[:-1], r[:-1], r[:1]]); q = np.maximum(q, .6 * q + .4 * ndimage.gaussian_filter(ndimage.maximum_filter(q, (11, 5)), 3)); q = ndimage.gaussian_filter(q, (3, 2.2), mode='nearest'); s.R = q[144:289]
    def ay(s, z): z = np.asarray(z, float); return np.interp(z, np.linspace(.4, .9, 26) * s.H, [s.b.T(0, .004, q)[1] for q in np.linspace(.4, .9, 26)])
    def dir(s, t): t = np.asarray(t, float); return np.stack([np.sin(t), -np.cos(t), 0 * t], -1)
    def r0(s, t, z): t, z = np.broadcast_arrays(np.mod(t, TAU), z); return mapc(s.R, [t / TAU * 144, np.clip((z - s.z[0]) / (s.z[1] - s.z[0]), 0, 60)])
    def skirt(s, t, z, hem, zh, off, zw=.56, p=1.0):
        "radius of a long skirt: body + off above zw, then opening to the hem ellipse (side, front, back) at height zh"
        H = s.H; k = np.clip((zw * H - z) / ((zw - zh) * H), 0, 1.05); a = np.abs(np.sin(t)); fb = np.where(np.cos(t) > 0, hem[1], hem[2]); e = 1 / np.sqrt((a / hem[0]) ** 2 + (np.cos(t) / fb) ** 2) * H; r = s.r0(t, np.maximum(z, zw * H)) + off; return r + (np.maximum(e, r) - r) * k ** p
    def pt(s, t, z, r): return np.stack([np.sin(t) * r, s.ay(z) - np.cos(t) * r, z], -1)
    def robe_r(s, t, z): return s.skirt(t, z, (.168, .138, .158), .03, .012)
ZH = .085       # hem of the coat, units of H
def weights(b, r):
    "one weight function for all long layers: torso above the hips, robe chains and legs below, shoulders follow the arms a little"
    H = b.H; rw = cl.robe_weights(b, r)
    def w(V):
        z = V[:, 2] / H; t = sstep(.50, .60, z); d = {k: v * (1 - t) for k, v in rw(V).items()}; ch = sstep(.64, .74, z); hp = sstep(.62, .55, z); sp = np.clip(1 - ch - hp, 0, 1); x = np.abs(V[:, 0]) / H; sh = sstep(.070, .165, x) * sstep(.70, .80, z); S = V[:, 0] > 0
        for n, q in (('chest', ch * (1 - .80 * sh)), ('spine', sp), ('hips', hp)): d[n] = d.get(n, 0) + t * q
        for n, m in (('L', S), ('R', ~S)): d['clav.' + n] = t * ch * sh * .40 * m; d['arm.' + n] = t * ch * sh * .40 * m
        return d
    return w

def coat_surface(k):
    "u: left front edge -> around the back -> right front edge; v: neck, over the shoulders (0..VA), down to the hem"
    H = k.H; VA = .17; zc = .785 * H; yc = float(k.ay(zc)); nt, nv = 181, 121; T = np.linspace(0, TAU, nt); V = np.linspace(0, 1, nv); R = np.zeros((nt, nv)); ph = np.radians(np.interp(V, [0, VA], [31, 90])); z = np.interp(V, [VA, 1], [zc / H, ZH]) * H
    tt = T[:, None] + 0 * V; D = k.dir(tt) * np.sin(ph)[None, :, None] + Z * np.cos(ph)[None, :, None]; top = V <= VA; R[:, top] = k.f.rays(np.broadcast_to(A(0, yc, zc), D[:, top].shape), D[:, top], 0, .28 * H) + .020 + .012 * np.cos(tt[:, top]).clip(0) * sstep(.05, VA, V)[None, top]
    R[:, ~top] = k.skirt(tt[:, ~top], np.broadcast_to(z, tt.shape)[:, ~top], (.232, .176, .215), ZH, .040, zw=.62, p=1.05)
    R[:, ~top] -= .022 * sstep(.66 * H, .77 * H, z)[None, ~top] * np.sin(tt[:, ~top]) ** 2 - .012 * (sstep(.62 * H, .72 * H, z))[None, ~top] * np.cos(tt[:, ~top]).clip(0) ** .5; q = np.concatenate([R[:-1], R[:-1], R[:-1], R[:1]]); q = ndimage.gaussian_filter(q, (2.4, 3.2), mode='nearest'); R = q[nt - 1:2 * nt - 1]
    rad = lambda t, v: mapc(R, [np.mod(t, TAU) / TAU * (nt - 1), np.clip(v, 0, 1) * (nv - 1)])
    xe = lambda v: np.interp(v, [0, .06, .17, .30, .45, .62, 1], np.array([.046, .054, .057, .055, .053, .064, .104])) * H
    def S(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = np.radians(np.interp(v, [0, VA], [31, 90])); s_ = np.sin(a); t0 = np.full(u.shape, .4)
        for _ in range(4): t0 = np.arcsin(np.clip(xe(v) / np.maximum(rad(t0, v) * s_, 1e-6), 0, .93))
        t = t0 + (TAU - 2 * t0) * u; ed = sstep(0, .05, u) * sstep(1, .95, u); w = np.abs(2 * u - 1)
        fo = cl.folds(u, v, 9.5, .026, 5, .22, 1.35) * (.25 + .75 * ed) + .004 * np.sin(u * 61 + 3 * np.sin(v * 7)) * sstep(.25, .8, v) + .0045 * np.sin(v * 40 + 5 * np.sin(u * 9)) * bump(v, .20, .16) * ed
        r = rad(t, v) + fo * sstep(.05, .45, v) + .010 * (1 - ed) * sstep(.3, .9, v); zz = np.interp(v, [VA, 1], [zc / H, ZH]) * H; d = k.dir(t); up = np.where(v <= VA, np.cos(a), 0); sn = np.where(v <= VA, s_, 1.); p = d * (r * sn)[..., None]; p[..., 2] = np.where(v <= VA, zc + r * up, zz); p[..., 1] += np.where(v <= VA, yc, k.ay(zz)); return p
    return S

def collar_surface(k, coat):
    "standing collar: runs up the left lapel, around the neck and down the right lapel; pointed, flared tips"
    H = k.H; vs = np.linspace(.115, 0, 12); L = np.array([coat(np.array(0.), np.array(v)) for v in vs]); N = np.array([coat(np.array(u), np.array(0.)) for u in np.linspace(0, 1, 41)]); B = np.r_[L, N[1:-1], L[::-1] * [-1, 1, 1]]; B = ndimage.gaussian_filter1d(B, 1.2, axis=0, mode='nearest'); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; s_ /= s_[-1]
    c = A(0, k.ay(.85 * H), .85 * H); q = np.abs(2 * s_ - 1); hh = np.interp(1 - q, [0, .16, .30, .365, .42, .55, 1], np.array([.004, .026, .060, .102, .080, .064, .066])) * H
    o = unit((B - c) * [1, 1, 0]); fl = np.interp(1 - q, [0, .20, .36, .6, 1], [1.3, 1.25, 1.15, .66, .46]); D = unit(Z + o * fl[:, None] + FRONT * np.interp(1 - q, [0, .30, .36, .5, 1], [.1, .15, .28, .05, 0])[:, None]); G = lambda M, u: np.stack([np.interp(u, s_, M[:, i]) for i in range(3)], -1)
    def S(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); h = np.interp(u, s_, hh); d = G(D, u); oo = G(o, u); return G(B, u) - Z * .008 + d * (h * v)[..., None] + oo * (.012 * np.sin(v * np.pi) * -1 + .012 * v ** 3 - .004)[..., None]
    return S

def sleeve(k, r, S, mat, bind_top):
    "wide sleeve; the lower half hangs on its own simulated chain, so that it always falls from the forearm"
    b, H = k.b, k.H; J = b.J; sx = 1 if S == 'L' else -1; sh, el, wr = J['shoulder.' + S], J['elbow.' + S], J['wrist.' + S]; d1, d2 = unit(el - sh), unit(wr - el); C = catmull([sh + d1 * .008 * H, sh + (el - sh) * .5, el, el + (wr - el) * .55, wr - d2 * .004 * H], 80); Tn = unit(np.gradient(C, axis=0)); q = unit(A(-.12 * sx, 1, 0)); Q = unit(q - Tn * (Tn @ q)[:, None]); W = np.cross(Tn, Q); x = np.linspace(0, 1, 80); G = lambda M, u: np.stack([np.interp(u, x, M[:, i]) for i in range(3)], -1); hang = lambda v: np.interp(v, [0, .30, .48, .66, .84, 1], np.array([0, .004, .020, .068, .125, .165])) * H
    def Sf(u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a = u * TAU + np.pi; ro = np.interp(v, [0, .035, .12, .35, .55, .8, 1], np.array([.0440, .0585, .0570, .048, .045, .049, .054])) * H; e = np.cos(a); g = np.sin(a); lob = np.clip((1 + e) / 2, 0, 1) ** 1.25
        fo = .010 * sstep(.25, 1, v) * np.sin(a * 6 + 2.2 * np.sin(v * 5) + sx) * (.45 + .55 * lob) + .0036 * np.sin(v * 46 + 1.6 * np.sin(a + sx) + sx) * bump(v, .46, .30) + .003 * np.sin(a * 11 + v * 9) * v
        p = G(C, v) + G(Q, v) * ((ro + fo) * e + hang(v) * lob)[..., None] + G(W, v) * ((ro * (1 + .10 * v) + fo) * g * (1 - .30 * lob * sstep(.6, 1, v)))[..., None]; return p + G(Tn, v) * (.022 * H * lob * sstep(.7, 1, v))[..., None]
    n = 'slv' + S; ax = el + (wr - el) * .74; q2 = unit(q - d2 * (q @ d2)); r.chain(n, 'fore.' + S, [ax + q2 * .034 * H, ax + q2 * .105 * H + d2 * .012 * H, ax + q2 * .185 * H + d2 * .024 * H], stiff=.10, damp=.16, radius=.02, collide=False)
    def w(V):
        t1 = (V - sh) @ d1 / np.linalg.norm(el - sh); t2 = (V - el) @ d2 / np.linalg.norm(wr - el); s_ = (V - el) @ q2; k2 = sstep(-.22, .24, t2) ; k0 = sstep(.22, -.12, t1); hg = sstep(.030 * H, .075 * H, s_) * sstep(.02, .45, t2); cw = r.chain_weights(V, n, .02); out = {'clav.' + S: k0 * .45 * (1 - k2), 'chest': k0 * .10 * (1 - k2), 'arm.' + S: (1 - k0 * .55) * (1 - k2)}; fo = k2 * (1 - hg); out['fore.' + S] = fo
        for nn, vv in cw.items(): out[nn] = out.get(nn, 0) + vv * k2 * hg
        return out
    p = hard.plate(Sf, w, 'sleeve.' + S, nu=22, vs=np.r_[0, .018, .04, np.linspace(.11, 1, 10)], closed=True, thick=.005, bevel=.002, lip=.004, mat=mat, double=True, step=.0065, out=lambda G_: G_ - G(C, np.linspace(0, 1, G_.shape[1]))[None]); p.S = Sf; h_ = p.hi.at; h_['edge'] = np.where(h_['t'] < .5, 1., h_['edge']); return p      # hem trims at the cuff only

# ------------------------------------------------------------------ hair
def strands(name, L, mat, bind, box, h, tris, base=None, k=.004, up=None, dens=1.5):
    "one sculpture of many tapered strands: L = [(points, radii, flat)], painted along the strands"
    f = Field(box[0], box[1], h); base and base(f); C = []; TT = []; SS = []; I = []
    for i, (P, r, fl) in enumerate(L):
        u = up(np.mean(P, 0)) if up else FRONT; f.muscle(P, r, flat=fl, up=u, n=11, k=k, mat=1); c = catmull(P, 40); t = unit(np.gradient(c, axis=0)); C.append(c); SS.append(unit(np.cross(t, np.broadcast_to(u, t.shape)))); TT.append(np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); I.append(np.full(40, i))
    m = f.mesh(it=2); C, SS, TT, I = map(np.concatenate, (C, SS, TT, I)); j = cKDTree(C).query(m.V)[1]; m.set(uv=np.stack([((m.V - C[j]) * SS[j]).sum(1) + I[j] * .137, TT[j] + I[j] * .31], 1), mat=mat); return Part(name, m, bind, tris=tris, dens=dens)

def make(draft=False):
    b = Body(1.84, 'human', sh=.136, arm=1.08, leg=1.12, ch=1.10, wa=1.0, hd=1.10, hand=1.24, foot=1.14, nk=1.12, hu=5, face=dict(scowl=1.15, cheek=1.10, sock=1.02, brow=1.12, nose=1.08, lips=.75, jaw=.96, skull=.98)); c = Character('HE_StormMage', b, draft=draft, tex=2048); c.webp_q = dict(base=58, normal=42, orm=38); r = c.rig; H = b.H; J = b.J; u = b.hs; g = np.random.default_rng(4)
    coatm = c.mat(team_cloth, k=1., brocade=.8); deep = c.mat(team_cloth, k=.76); pan = c.mat(team_cloth, k=.86, brocade=1.); lining = c.mat(team_cloth, k=.46); gold = c.mat('gold', col='#B58A42'); th = c.mat(thread); lea = c.mat('leather', col='#4B3524'); dlea = c.mat('leather', col='#2C221C'); sole = c.mat('leather', col='#1F1713'); dark = c.mat('cloth', col='#2A2A31'); wood = c.mat('wood', col='#4B3323', light='#8A6A48'); silver = c.mat('steel', col='#A9B0BA', rough=.33); gem = c.mat('crystal', col='#1E7FF0', glow=.95); rune = c.mat('glow', col='#58BEFF', power=1.1)
    skin = c.mat('skin', col='#BD9078', blush='#A8584A', dark='#6A4334', crease=.70, marks=.30, light=1.12); white = c.mat(old_hair, col='#97948C', light='#D6D3CB', size=.0060); grey = c.mat(old_hair, col='#77777B', light='#BDBDC1', size=.0055); eye = c.mat('eye', iris='#5C93B8', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.54, glow=.12, white='#B4ABA0'); teeth = c.mat('bone'); mouth = c.mat('skin', col='#7E4A3C'); c.alias = {250: eye, 251: teeth, 252: mouth}
    # ---- body: head, hands, dark sleeves
    f = b.sculpt(h=.006 if not draft else .009, hands=('open', 'grip'), skin=skin)
    def hd(P): return b.hand_mask(P) | np.any([((P - J['wrist.' + S]) @ unit(J['wrist.' + S] - J['elbow.' + S]) > -.004) & (np.linalg.norm(P - J['wrist.' + S], axis=1) < .32) for S in 'LR'], 0)
    bx = [(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0025 if not draft else .004)] + ([(J['hand.' + S] - .16, J['hand.' + S] + .16, .0032) for S in 'LR'] if not draft else [])
    m = f.multires(bx); hz = b.h(0, 0, -.02)[2]; m.at['mat'] = np.where(((m.V[:, 2] < b.T(0, 0, .838)[2]) | (np.abs(m.V[:, 0]) > .062 * H)) & ~hd(m.V) & (m.V[:, 2] < b.h(0, 0, .05)[2]), dark, m.at['mat']); b.limb_uv(m); p = Part('body', m, 'skin', tris=3800, keep='cull'); p.src = f.mesh(); 
    p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * u), 2.5), (lambda q: hd(q), 1.5)]; p.weight = lambda V: 1 + 1.8 * (V[:, 2] > hz) + 1.4 * hd(V); arm_t = lambda q: np.max([(q - J['shoulder.' + S]) @ (J['elbow.' + S] - J['shoulder.' + S]) / np.sum((J['elbow.' + S] - J['shoulder.' + S]) ** 2) for S in 'LR'], 0)
    p.crop(lambda q: ((q[:, 2] < .74 * H) & (q[:, 2] > .09 * H) & (np.abs(q[:, 0]) < .16 * H) & ~hd(q)) | ((q[:, 2] < .87 * H) & (q[:, 2] > .09 * H) & (np.abs(q[:, 0]) > .058 * H) & (arm_t(q) < .72))); c.add(p)
    def face(x, z, off=.0): o = b.h(x * .6, -.05, z); d = unit((b.h(x, -.42, z) - o)); return o + d * (f.rays(o[None], d[None], 0, .45, 160, first=True)[0] + off * u)
    ln = lambda pts, w=.0032, h=-.0012: p.line([face(*q) for q in pts], w, h, tint=(.70, .60, .56), taper=True)
    ln([(-.17, .705), (-.08, .728), (0, .715), (.08, .730), (.17, .705)]); ln([(-.15, .765), (-.05, .782), (.06, .776), (.15, .762)]); ln([(-.10, .820), (.02, .832), (.11, .818)], .0026)
    for s in (1, -1): ln([(s * .225, .500), (s * .268, .530)], .0022); ln([(s * .225, .480), (s * .272, .480)], .0022); ln([(s * .060, .425), (s * .105, .405), (s * .165, .425)], .0028); ln([(s * .100, .345), (s * .150, .290), (s * .165, .230)], .0040, -.0018); ln([(s * .200, .390), (s * .190, .310), (s * .205, .240)], .0040, -.0014)
    # fingerless glove on the staff hand
    c0, d0, p0, g0 = b.hand_frame('R'); hu = H * b.p['hand']; gl = lambda P: sstep(.006 * hu, .001 * hu, (P - c0) @ d0) * (np.linalg.norm(P - c0, axis=1) < .12 * hu); p.region(gl, dlea, .0016); 
    # ---- chains
    for n, y in (('robF', -1), ('robB', 1)): r.chain(n, 'hips', [(0, y * .10 * H, .56 * H), (0, y * .125 * H, .40 * H), (0, y * .15 * H, .22 * H), (0, y * .17 * H, .05 * H)], stiff=.32, damp=.14)
    k = Cloth(b, draft); w = weights(b, r); out = lambda G: G * [1, 1, 0] - A(0, k.ay(.6 * H), 0)
    # ---- tunic, robe, panels
    def Tu(q, v): t = (q - .5) * np.radians(92); z = (.785 - .235 * v) * H; return k.pt(t, z, k.r0(t, z) + .009 + .0025 * np.sin(q * 24 + 3 * np.sin(v * 4)) * sstep(.2, .9, v) + .002 * np.sin(v * 30 + q * 12) * v)
    tun = c.add(hard.plate(Tu, w, 'tunic', nu=8, nv=7, thick=.005, mat=pan, out=out)); tun.emblem(e_chest(), Tu(np.array(.5), np.array(.44)), X, Z, .062 * H, h=.0014, mat=th, n=FRONT, wear=.15)
    def Ro(q, v): t = q * TAU + np.pi; z = (.575 - .545 * v) * H; a = np.sin(t * 13 + 1.7 * np.sin(t * 2) + .7 * np.sin(v * 4)); return k.pt(t, z, k.robe_r(t, z) + sstep(.05, .9, v) * (.0155 * np.sign(a) * np.abs(a) ** .75 + .004 * np.sin(t * 29 + v * 6)))
    ro = c.add(hard.plate(Ro, w, 'robe', nu=40, nv=9, closed=True, thick=.005, bevel=.002, lip=.004, mat=deep, double=True, step=.0065, out=out, dens=.85)); ro.trim(.014, .0016, th, at=.014)
    def panel(zt, zb, tip, w0, w1, off):
        def S(q, v): q, v = np.broadcast_arrays(np.asarray(q, float), np.asarray(v, float)); s_ = 2 * q - 1; z = (zt - (zt - zb + tip * (1 - np.abs(s_))) * v) * H; x = s_ * (w0 + (w1 - w0) * v) * H; rr = k.robe_r(np.arcsin(np.clip(x / (.14 * H), -.9, .9)), z) + off + .018 * sstep(0, .3, v) + .005 * np.sin(s_ * 4.5 + v * 3) * v; t = np.arcsin(np.clip(x / rr, -.95, .95)); return k.pt(t, z, rr)
        return S
    ql = np.linspace(0, 1, 7); PL = panel(.565, .150, .055, .066, .076, .004); pl = c.add(hard.plate(PL, w, 'panelLow', us=ql, nv=9, thick=.006, bevel=.0025, lip=.004, mat=deep, double=True, out=FRONT, step=.0045, dens=1.25)); pl.trim(.0135, .0024, th); pl.trim(.0025, .0012, th, at=.022, line=False); pl.region(panel_orn(PL, e_point(), .035, .215), th, .0015)
    PU = panel(.575, .325, .055, .050, .053, .016); pu = c.add(hard.plate(PU, w, 'panelUp', us=ql, nv=7, thick=.006, bevel=.0025, lip=.004, mat=pan, double=True, out=FRONT, step=.0045, dens=1.35)); pu.trim(.0125, .0024, th); pu.trim(.0022, .0012, th, at=.020, line=False); pu.region(panel_orn(PU, e_tall(), .045, .455), th, .0015)
    # ---- belt: broad leather with a second strap and the rhombic clasp
    def Be(q, v): t = q * TAU + np.pi; z = (.632 - .064 * v) * H; return k.pt(t, z, np.maximum(k.r0(t, .60 * H), k.r0(t, z)) + .024 + .003 * np.sin(v * np.pi))
    be = c.add(hard.plate(Be, w, 'belt', nu=20, nv=2, closed=True, thick=.010, mat=lea, out=out, dens=1.2)); be.trim(.0022, -.0011, at=.006, line=False)
    for v in (.30, .70): be.line(Be(np.linspace(.25, .75, 60), np.full(60, v)), .006, -.0022)
    be.dots(np.array([Be(np.array(.5 + s * q), np.array(v)) for s in (1, -1) for q in (.075, .10, .125) for v in (.15, .85)]), .0045, .0026, gold)
    bc = Be(np.array(.5), np.array(.5)); yw = lambda y, tilt=0.: (lambda q: np.c_[q[:, 0], -q[:, 2] * 1. - y - 4.0 * -q[:, 0] ** 2 * -1 * -1, q[:, 1]] + bc * [0, 1, 1]); R4 = lambda a, bb: [(0, bb), (a, 0), (0, -bb), (-a, 0)]
    for nm, a, h_, th_, y, mt in (('clasp', .038, .040, .014, .004, gold), ('claspIn', .025, .0265, .012, .012, dlea), ('claspGem', .013, .0155, .014, .017, gold)): c.add(hard.slab(R4(a * H, h_ * H), {'hips': .45, 'spine': .55}, nm, thick=th_, bevel=.007, edge=.0025, mat=mt, lo_step=.05, lo_inner=.2, step=.0025, warp=yw(y), dens=1.7))
    # ---- coat, collar
    S = coat_surface(k); co = c.add(hard.plate(S, w, 'coat', us=np.r_[0, .012, np.linspace(.03, .97, 50), .988, 1], vs=np.r_[np.linspace(0, .22, 9), np.linspace(.27, 1, 12)], thick=.007, bevel=.0028, lip=.005, mat=coatm, double=True, step=.0065, out=out, dens=.92)); co.trim(.0155, .0026, th); co.trim(.0030, .0013, th, at=.026, line=False); co.region(hem_tiles(S, e_hem(), 17, .092, .086, nu=700, nv=90), th, .0014)
    vb = .285; co.emblem(e_sigil(), S(np.array(.5), np.array(vb)), -X, Z, .100 * H, h=.0016, mat=th, n=Y, wear=.15, depth=.10)
    
    co.line(S(np.linspace(.27, .73, 140), .118 + .020 * np.cos((np.linspace(.27, .73, 140) - .5) * 13)), .0052, .0016, th)
    cs = collar_surface(k, S); ck = c.add(hard.plate(cs, {'chest': .72, 'neck': .28}, 'collar', us=np.unique(np.r_[np.linspace(0, 1, 33), .155, .1825, .21, 1 - .155, 1 - .1825, 1 - .21]), nv=4, thick=.007, bevel=.003, lip=.005, mat=coatm, double=True, step=.0040, out=lambda G: (G - b.T(0, .004, .86)) * [1, 1, .1], dens=1.35)); ck.trim(.0115, .0024, th); ck.trim(.0022, .0012, th, at=.018, line=False); cc = b.T(0, .012, .89)
    # ---- sleeves, bracers, boots
    for s_ in 'LR':
        q = c.add(sleeve(k, r, s_, coatm, w)); q.trim(.0130, .0024, th); o_ = OnSurf(q.S, 260, 160, 0, .3); q.region(lambda P, o_=o_: (lambda t: bump(t[1], .088, .012) * (t[2] < .02) * 2)(o_(P)).clip(0, 1), th, .0022); q.trim(.0026, .0012, th, at=.021, line=False); q.region(hem_tiles(q.S, e_hem(), 7, .062, .058, nu=300, nv=90), th, .0013)
        q = c.add(ar.limb_plate(b, 'elbow.' + s_, 'wrist.' + s_, 'fore.' + s_, dlea, v=(.42, 1.02), off=.008, flare=(.002, .004), nu=10, nv=3, name='bracer.' + s_, trim=gold, trimw=.006)); F = b.limb('elbow.' + s_, 'wrist.' + s_)[0]
        c.add(ar.boot(b, s_, dlea, sole, top=.10, tris=480, pointy=1.2, bulk=.94, h=.0035)); bo = c.parts[-1]; an = J['ankle.' + s_]; tq = unit(A(.22 * (1 if s_ == 'L' else -1), -1, 0)); al = lambda P, an=an, tq=tq: ((P - an) @ tq) / H; bo.region(lambda P, al=al: ((np.abs(al(P) - .030) < .0085) & (P[:, 2] > .020 * H)).astype(float), lea, .0022); bo.region(lambda P, al=al: ((np.abs(al(P) - .082) < .0014) & (P[:, 2] > .012 * H)).astype(float), None, -.0014, (.55, .5, .45))
    # ---- hair, beard, brows
    ce = b.h(0, .034, .650); rr = A(.306, .377, .343); z0 = b.h(0, 0, 0); hs_ = lambda P: (P - z0) / u; ridge = lambda x: np.abs(np.sin(x)) ** .55
    def cap(fd):
        fd.ell(ce, rr * A(1.085, 1.085, 1.10) * u, mat=1); fd.ell(b.h(0, .17, .42), A(.268, .245, .27) * u, k=.10 * u, mat=1)
        for s in (1, -1): fd.muscle([b.h(s * .300, -.10, .56), b.h(s * .312, -.045, .46), b.h(s * .292, -.055, .34)], np.array([.040, .040, .018]) * u, flat=.7, up=A(s, 0, 0), k=.03 * u, mat=1)
        def line(P): d = hs_(P); a = np.arctan2(np.abs(d[..., 0]), -(d[..., 1] - .03)); h = np.interp(a, [0, .16, .40, .75, 1.02, 1.22, 1.42, 1.60, 1.85, 2.2, 3.15], [.855, .895, .915, .80, .66, .42, .42, .60, .56, .32, .15]); return (h + .005 * np.sin(a * 33) - d[..., 2]) * u * .8
        fd.op(line, fd.lo, fd.lo + fd.n * fd.h, k=.022 * u, mode='int')
        def comb(P): d = hs_(P); a = np.arctan2(d[..., 0], d[..., 2] - .42) + .10 * np.sin(d[..., 1] * 6 + 3 * d[..., 0]); q = sstep(-.40, -.20, d[..., 1]); return u * (.020 * ridge(a * 5.5 + .5 * np.sin(d[..., 1] * 4)) + .012 * ridge(a * 13 + 1.1 * np.sin(d[..., 1] * 5 + 1)) + .005 * ridge(a * 31 + 2 * np.sin(d[..., 1] * 4))) * (.25 + .75 * q) - .018 * u
        fd.displace(comb)
    def mass(name, mat, bind, box, h, tris, sculpt, flow, dens):
        fd = Field(box[0], box[1], h); sculpt(fd); m = fd.mesh(it=1); m.set(uv=flow(hs_(m.V)) * u, mat=mat); return Part(name, m, bind, tris=tris, dens=dens)
    c.add(mass('hair', grey, 'head', (b.h(-.48, -.50, -.10), b.h(.48, .60, 1.16)), .0022 if not draft else .004, 1300, cap, lambda d: np.stack([(np.arctan2(d[:, 0], d[:, 2] - .42) + .10 * np.sin(d[:, 1] * 6 + 3 * d[:, 0])) * .38, d[:, 1]], 1), 1.7))
    r.chain('beard', 'head', [b.h(0, -.36, .10), b.h(0, -.50, -.22), b.h(0, -.62, -.60), b.h(0, -.68, -1.02)], stiff=.62, damp=.2, radius=.03, collide=False); yf = lambda z, x: k.ay(z) - np.sqrt(np.maximum((k.r0(0, z) + .004) ** 2 - x * x, .0004))
    def bp(x, y, z, o=0.):      # a beard point stays in front of the chest
        q = b.h(x, y, z); lim = yf(q[2], q[0]) - o * u if q[2] < .80 * H else 9; q[1] = min(q[1], lim); return q
    L = []; wd = lambda z: np.interp(z, [-1.1, -.8, -.45, -.1, .15, .5], [.10, .17, .235, .285, .300, .300]) / .30
    lat = lambda d: np.arctan2(d[..., 0], -(d[..., 1] - .10)) / wd(d[..., 2]) + .055 * np.sin(d[..., 2] * 9 + 2.5 * d[..., 0]) + .03 * np.sin(d[..., 2] * 19 + 9 * d[..., 0])
    def bsculpt(fd):
        fd.muscle([bp(0, -.31, .10), bp(0, -.42, -.16), bp(0, -.50, -.46), bp(0, -.52, -.78), bp(0, -.53, -1.04)], np.array([.215, .232, .185, .105, .012]) * u, flat=.50, up=FRONT, k=.05, mat=1)
        for s in (1, -1): fd.muscle([b.h(s * .304, -.050, .47), b.h(s * .284, -.085, .27), b.h(s * .234, -.175, .09), bp(s * .150, -.33, -.12), bp(s * .10, -.45, -.42)], np.array([.030, .062, .094, .104, .050]) * u, flat=.74, up=A(s * .9, -.5, 0), k=.05, mat=1)
        def comb(P): d = hs_(P); a = lat(d); q = sstep(.44, .20, d[..., 2]); return u * q * (.040 * ridge(a * 13 + 1.6 * np.sin(d[..., 2] * 4) + .4) + .024 * ridge(a * 31 + 2.6 * np.sin(d[..., 2] * 5 + 1)) + .009 * ridge(a * 67 + 4 * np.sin(d[..., 2] * 4))) - .044 * u
        fd.displace(comb)
        for P, rad, fl in L: fd.muscle(P, rad, flat=fl, up=FRONT, n=11, k=.0035, mat=1)
    for i, x in enumerate(np.linspace(-1, 1, 15)):      # free ends: uneven, slightly curled locks along the outline and the tip
        q = g.uniform(-1, 1, 6); a = abs(x); zt_ = -.22 - .52 * (1 - a ** 1.4) + .05 * q[0]; ze = zt_ - .30 - .06 * q[1]; w0 = wd(zt_) * .27 * x; L.append(([bp(w0 * .95, -.44 + .16 * a, zt_ + .16), bp(w0, -.50 + .14 * a, zt_, .015), bp(w0 * .92 + .018 * q[2], -.51 + .12 * a, (zt_ + ze) / 2, .015), bp(w0 * .70 + .030 * q[3], -.52 + .10 * a, ze, -.02)], np.array([.020, .046, .034, .003]) * u, .7))
    for s in (1, -1):
        for x0, zm, dx, e, rad in ((.012, .285, .0, -.36, .034), (.045, .275, .03, -.22, .034), (.080, .262, .055, -.05, .028)): L.append(([face(s * x0, zm, .010), face(s * (.085 + dx), .225 - dx * .3, .034), bp(s * (.150 + dx * .9), -.445 + dx, .06, .13), bp(s * (.150 + dx * .6), -.53, -.12, .135), bp(s * (.115 + dx * .5), -.56, e, .12)], np.array([.020, rad * 1.12, .038, .024, .003]) * u, .75))
    c.add(mass('beard', white, lambda V: r.chain_weights(V, 'beard', .05), (A(-.42 * u, b.h(0, -1.25, 0)[1], b.h(0, 0, -1.22)[2]), b.h(.42, .10, .56)), .0022 if not draft else .004, 2600, bsculpt, lambda d: np.stack([lat(d) * .62, d[:, 2]], 1), 1.6))
    L = []
    for s in (1, -1):
        for i, x in enumerate(np.linspace(.024, .205, 11)): z = .556 + .055 * sstep(.02, .20, x) ; L.append(([face(s * x, z - .018 - .006 * (i % 2), -.006), face(s * (x + .022), z + .010, .022), face(s * (x + .058), z + .026 - .016 * (i > 7) - .01 * (i % 2), .020)], np.array([.015, .021, .003]) * u, .8))
    c.add(strands('brows', L, grey, 'head', (b.h(-.32, -.56, .48), b.h(.32, -.12, .70)), .0016 if not draft else .0026, 260, None, .002, dens=1.8))
    c.add(staff(b, wood, gold, silver, gem, rune, lea, c))
    c.tuck('body', ['bracer*'], .004); c.tuck(['panelUp', 'panelLow', 'robe', 'tunic'], 'belt', .004); return c, b

L0, L1 = .655, .50      # staff below / above the hand, units of H
def staff(b, wood, gold, silver, gem, rune, wrap, c):
    H = b.H; kw = dict(bind='prop.R', held=True); P = ar.haft(L0 * H, L1 * H, .0128 * H, wood, 'prop.R', n=8, k=6, wrap_mat=wrap, wrap=(-.075, .075), knots=.0012, name='haft'); q = lambda *t: A(*t) * H; zt = L1; bars = lambda pts, rad, nm, n=6, k=6, **o: P.append(hard.bar([q(*t) for t in pts], np.array(rad) * H, name=nm, n=n, k=k, mat=gold, **{**kw, **o}))
    la = lambda pr, nm, m, n=10: P.append(am.lathe([(x * H, z * H) for x, z in pr], 'prop.R', nm, n=n, mat=m, held=True))
    la([(.004, -L0 - .030), (.013, -L0 + .018), (.0175, -L0 + .030), (.0150, -L0 + .042), (.0165, -L0 + .100), (.0200, -L0 + .106), (.0135, -L0 + .116)], 'butt', gold, 8); la([(.0150, -L0 + .150), (.0172, -L0 + .156), (.0150, -L0 + .164)], 'ringLow', silver, 8)
    la([(.0140, zt - .130), (.0175, zt - .122), (.0165, zt - .075), (.0215, zt - .068), (.0190, zt - .058), (.0215, zt - .050), (.0190, zt - .040), (.0215, zt - .032), (.0190, zt - .022)], 'sleeveSilver', silver); sl = P[-1]
    for i in range(6): a = i * TAU / 6; d = A(np.cos(a), np.sin(a), 0); sl.line([d * .0168 * H + Z * (zt - .113) * H, d * .0168 * H + Z * (zt - .098) * H + np.cross(Z, d) * .003 * H, d * .0168 * H + Z * (zt - .083) * H], .0042, -.0012, rune)
    la([(.0175, zt - .026), (.0250, zt - .016), (.0215, zt + .004), (.0290, zt + .022), (.0335, zt + .034), (.0230, zt + .050), (.0060, zt + .056)], 'crown', gold, 12)
    for i in range(8):      # layered feather leaves around the crown
        a = i * TAU / 8 + TAU / 16; d = A(np.cos(a), np.sin(a), 0); s = 1 if i % 2 else .82; bars([d * .018 + Z * (zt - .012), d * .034 + Z * (zt + .018), d * (.038 * s) + Z * (zt + .052 * s), d * (.030 * s) + Z * (zt + .092 * s)], [.0080, .0110, .0080, .0008], 'leaf', 5, 3, flat=1.35, up=tuple(d))
    for sx in (1, -1):
        bars([(sx * .012, 0, zt + .022), (sx * .054, 0, zt + .036), (sx * .086, 0, zt + .078), (sx * .094, 0, zt + .135), (sx * .072, 0, zt + .190), (sx * .062, 0, zt + .222), (sx * .030, 0, zt + .282)], [.0125, .0125, .0150, .0150, .0115, .0095, .0008], 'claw', 7, 11, flat=[1.25, 1.2, .95, .8, .8, .8, 1], up=Y); P[-1].line([q(sx * .098, -.012, zt + .085), q(sx * .106, -.010, zt + .135), q(sx * .084, -.008, zt + .188)], .005, -.0018)
        bars([(sx * .058, 0, zt + .046), (sx * .076, 0, zt + .020), (sx * .072, 0, zt - .030)], [.0100, .0098, .0006], 'barb', 5, 3); bars([(sx * .088, 0, zt + .112), (sx * .108, 0, zt + .108), (sx * .122, 0, zt + .140)], [.0085, .0070, .0005], 'spur', 5, 2); bars([(sx * .070, 0, zt + .188), (sx * .054, 0, zt + .190), (sx * .046, 0, zt + .170)], [.0075, .0060, .0005], 'tooth', 5, 2)
        bars([(0, sx * .012, zt + .022), (0, sx * .046, zt + .034), (0, sx * .060, zt + .074), (0, sx * .034, zt + .118)], [.0110, .0100, .0080, .0006], 'clawSide', 6, 5)
        P.append(hard.bar([q(sx * .079, 0, zt + .062), q(sx * .080, 0, zt + .078)], [.0118 * H, .0118 * H], name='band', n=7, k=1, mat=silver, **kw))
    zc = zt + .150; P.append(am.crystal(q(0, 0, zc), Z, .074 * H, .0265 * H, gem, name='crystal', n=6, **kw))
    for i in range(4): a = i * TAU / 4 + .5; d = A(np.cos(a), np.sin(a), 0); P.append(am.crystal(d * .036 * H + Z * (zc - .012) * H, unit(d * .35 + Z), .018 * H, .0066 * H, gem, name='shard', n=4, **kw))
    out = ar.in_hand(b, 'R', P, roll=90); c.gem = next(p for p in out if p.name == 'crystal').hi.V.mean(0); c0, d, p, g = b.hand_frame('R'); c.butt = c0 - g * (L0 + .03) * H; return out

# ------------------------------------------------------------------ clips
ST = dict(hips=(0, 0, -.025), hipr=(1, 0, -12), spine=(0, 0, 3), chest=(0, 0, 6), footL=(.05, .10, 0), footR=(.07, -.12, 0), fpL=(0, 8), fpR=(0, 28), handR=(.44, .46, -.34), wdR=(.03, .02, 1), elR=(.7, -.6, -.7), handL=(.50, .50, -.30), wdL=(1, -.15, .18), elL=(.5, -.5, -1), prL=(-12,), head=(5, 0, 4))
def attack(st, D):
    P = moves.put
    return {0: st, .20 * D: P(st, hips=(0, -.07, -.05), hipr=(-3, 0, -34), spine=(-4, 0, -6), chest=(-7, 0, -12), handR=(.46, .06, .06), wdR=(.20, -.42, .90), elR=(.9, -.4, -.3), handL=(.12, .74, -.10), wdL=(.2, .1, 1), prL=(0,), head=(2, 0, 20)), .31 * D: P(st, hips=(0, -.09, -.06), hipr=(-5, 0, -40), spine=(-5, 0, -8), chest=(-10, 0, -15), handR=(.46, -.04, .14), wdR=(.22, -.55, .84), elR=(.9, -.4, -.2), handL=(.08, .78, -.02), wdL=(.1, .1, 1), prL=(0,), head=(2, 0, 26)),
      .40 * D: P(st, hips=(0, .13, -.11), hipr=(9, 0, 4), spine=(7, 0, 4), chest=(9, 0, 10), handR=(.12, .84, .12), wdR=(.14, .58, .82), elR=(.9, 0, -.5), handL=(.52, .02, -.34), wdL=(.6, .3, .6), footL=(.05, .32, 0), head=(-6, 0, -12)), .52 * D: P(st, hips=(0, .14, -.12), hipr=(11, 0, 6), spine=(8, 0, 5), chest=(11, 0, 12), handR=(.10, .86, .06), wdR=(.12, .66, .75), elR=(.9, 0, -.5), handL=(.56, -.06, -.38), wdL=(.6, .3, .6), footL=(.05, .32, 0), head=(-8, 0, -14)), .76 * D: P(st, hips=(0, .05, -.07), hipr=(4, 0, -4), handR=(.28, .62, -.16), wdR=(0, .28, .95), footL=(.05, .20, 0)), D: st}
def cast(st, D):
    "gathers the storm in the free hand, then throws it: staff high, palm forward, deep lunge"
    P = moves.put
    return {0: st, .16 * D: P(st, hips=(0, -.06, -.10), hipr=(4, 0, -30), spine=(4, 0, -8), chest=(6, 0, -12), handR=(.40, .30, -.18), wdR=(.10, -.12, 1), handL=(.02, .40, -.42), wdL=(.1, .3, 1), prL=(0,), head=(6, 0, 20)), .30 * D: P(st, hips=(0, -.11, -.14), hipr=(-2, 0, -46), spine=(-3, 0, -12), chest=(-6, 0, -18), handR=(.44, .10, .10), wdR=(.20, -.30, .95), elR=(.9, -.4, -.2), handL=(.04, .26, -.22), wdL=(-.3, .3, 1), elL=(.9, -.5, -.3), prL=(20,), footL=(.05, .02, .05), head=(2, 0, 34)),
      .40 * D: P(st, hips=(0, .20, -.17), hipr=(10, 0, -10), spine=(8, 0, 4), chest=(8, 0, 4), handR=(.52, .14, .56), wdR=(.16, .12, 1), elR=(.9, -.3, .1), handL=(.06, .94, .10), wdL=(-1, .15, .25), elL=(.8, 0, -.6), prL=(58,), footL=(.06, .46, 0), footR=(.08, -.20, 0), fpR=(18, 30), head=(-8, 0, 6)), .60 * D: P(st, hips=(0, .22, -.18), hipr=(12, 0, -8), spine=(9, 0, 5), chest=(10, 0, 6), handR=(.54, .10, .60), wdR=(.18, .18, 1), elR=(.9, -.3, .1), handL=(.05, .95, .14), wdL=(-1, .15, .25), elL=(.8, 0, -.6), prL=(64,), footL=(.06, .46, 0), footR=(.08, -.20, 0), fpR=(20, 30), head=(-10, 0, 4)), .80 * D: P(st, hips=(0, .08, -.09), handL=(.30, .70, -.12), wdL=(.1, .1, 1), prL=(15,), handR=(.46, .40, -.04), wdR=(.08, .05, 1), footL=(.05, .26, .02)), D: st}
def ult(st, D):
    "calls the sky: crouch around the staff, rises on his toes with the staff overhead, holds against the storm, drives it to the ground"
    P = moves.put; sky = dict(hips=(0, .02, .025), hipr=(-7, 0, -4), spine=(-8, 0, 0), chest=(-13, 0, 0), handR=(.16, .20, .90), wdR=(.06, .10, 1), elR=(.95, -.1, .2), handL=(.78, .16, .52), wdL=(.5, -.75, .25), elL=(.8, -.5, -.3), prL=(-15,), footL=(.09, .10, .02), footR=(.10, -.12, .02), fpL=(14, 12), fpR=(18, 24), toeL=(14,), toeR=(18,), head=(-20, 0, 0))
    return {0: st, .14 * D: P(st, hips=(0, -.02, -.12), hipr=(12, 0, -6), spine=(8, 0, 0), chest=(10, 0, 0), handR=(.20, .54, .02), wdR=(-.05, -.12, 1), handL=(.10, .50, -.40), wdL=(.0, .2, 1), prL=(0,), head=(14, 0, 0)), .26 * D: P(st, hips=(0, -.03, -.24), hipr=(20, 0, -4), spine=(12, 0, 0), chest=(14, 0, 0), handR=(.14, .58, .34), wdR=(-.05, -.34, 1), handL=(.04, .50, -.34), wdL=(-.1, .2, 1), prL=(0,), kneeL=(.4, 1), kneeR=(.5, 1), head=(18, 0, 0)),
      .40 * D: P(st, **sky), .50 * D: P(st, **{**sky, 'chest': (-16, 2, 4), 'handR': (.18, .15, .94), 'handL': (.80, .10, .60)}), .60 * D: P(st, **{**sky, 'chest': (-15, -2, -4), 'handL': (.80, .14, .54), 'hips': (.01, .01, .02)}), .70 * D: P(st, **{**sky, 'chest': (-18, 1, 2), 'handR': (.18, .10, .97), 'handL': (.78, .06, .66), 'head': (-24, 0, 0)}),
      .80 * D: P(st, hips=(0, .10, -.20), hipr=(16, 0, 0), spine=(9, 0, 0), chest=(9, 0, 0), handR=(.22, .66, .32), wdR=(.02, -.36, 1), elR=(.9, -.2, -.3), handL=(.44, .66, -.30), wdL=(-1, .2, .2), elL=(.9, -.2, -.3), prL=(20,), footL=(.08, .30, 0), footR=(.10, -.18, 0), kneeL=(.3, 1), kneeR=(.4, 1), head=(-4, 0, 0)), .89 * D: P(st, hips=(0, .09, -.18), hipr=(14, 0, 0), spine=(8, 0, 0), chest=(7, 0, 0), handR=(.24, .64, .30), wdR=(.02, -.32, 1), handL=(.46, .62, -.32), wdL=(-1, .2, .2), prL=(16,), footL=(.08, .30, 0), footR=(.10, -.18, 0), head=(-4, 0, 0)), D: st}
def clips(c):
    moves.ATTACK['staff'] = attack; moves.CAST['storm'] = cast; moves.CAST['sky'] = ult; moves.RUNPOSE['staff'] = (((.42, .30, -.42), (.02, .12, .04), (.06, .16, .98), (0, .05, .02)), ((.36, .16, -.50), (.03, .26, .08), (-.1, .8, .5), (0, .1, .2)))
    def fix(n, ch):
        if n == 'walk': ch['prL'] = ch['prL'] * 0; ch['head'] = ch['head'] + A(4, 0, 0)
        if n == 'death':
            m = len(ch['hips']); t = sstep(.42, .80, np.arange(m) / (m - 1))[:, None]; ch['wdR'] = ch['wdR'] * (1 - t) + A(.42, -.09, .90) * t; ch['handR'] = ch['handR'] * (1 - t) + A(.80, -.50, .10) * t
        return ch
    cl_ = moves.make(c, 'staff', walk=3.7, stance=ST, cast='storm', ult='sky', cast_s=1.0, ult_s=2.0, lean=12, custom=fix); r = c.rig; i = r.names.index('prop.R'); pos = r.pos['prop.R']
    at = lambda k, p: k.world[1][:, i] + np.einsum('fij,j->fi', k.world[0][:, i], p - pos)
    for n, k in cl_.items(): z = at(k, c.butt)[:, 2]; print(f'{n}: gem last {at(k, c.gem)[-1].round(2)} butt last {z[-1]:.2f} min z {z.min():.2f} at frame {z.argmin()}/{len(z)}')
    k = cl_['attack']; f = int(round(.4 * (len(k.Q) - 1))); c.meta['muzzle'] = [float(x) for x in at(k, c.gem)[f]]; a = c.lo; print('H', c.H, 'muzzle', c.meta['muzzle']); return cl_
if __name__ == '__main__': kit_main(make, clips)
