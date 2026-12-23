"""HE_Shaman, Urmok Rauchmaske: hunched orc shaman behind a beast skull with antlers.  Fur mantle, hide cape over a torn team cloth, censer staff."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves, anim, mats as M
from kit.main import kit_main
C, mix, val = M.C, M.mix, M.val

# ================================================================ own materials
def antler(c):
    "brown at the burr, polished pale points, long grooves"
    P = c.P; b = fbm(P, .05, 3); g = noise(np.c_[c.uv[:, 0] / .006, c.uv[:, 1] / .09, c.t], 1., 3); o = val(np.broadcast_to(C('#6B4A30'), P.shape), 1 + .10 * b + .12 * g); o = mix(o, C('#C9AE84'), np.clip(sstep(.45, 1., c.t) * .75 + sstep(.2, .8, c.curv) * .35, 0, .9)); o = mix(o, C('#2B1C13'), np.clip(np.clip(-c.curv, 0, 1) * .8 + (1 - c.ao) * .5 + sstep(.12, .0, c.t) * .4, 0, .85)); return dict(col=o, rough=.55 + .08 * g.clip(-1, 1), metal=np.zeros(len(P)), h=.0011 * g * (1 - .7 * c.t) + .0008 * b)
def beads(c, col='#8C6A3C', col2='#C9B68E', every=5, pitch=.02, rough=.42, metal=0.):
    "row of beads along a cord: colour changes every few beads"
    i = np.floor(c.uv[:, 1] / pitch); k = (np.mod(i, every) == 0); r = np.sin(i * 12.9898) * .5; o = val(np.where(k[:, None], C(col2), C(col)), 1 + .22 * r); f = np.abs(c.uv[:, 1] / pitch - i - .5) * 2; o = val(o, 1 - .72 * sstep(.62, .98, f)); o = mix(o, np.clip(o * 1.5, 0, 1), sstep(.2, .8, c.big) * .4); o = val(o, .5 + .5 * c.ao); return dict(col=o, rough=np.full(len(i), rough) + .3 * sstep(.7, 1, f), metal=np.full(len(i), metal), h=.0015 * np.sqrt(np.clip(1 - f * f, 0, 1)))
def oldbone(c):
    "beast skull: smoked and handled for years; dark in every hollow, worn pale on the ridges, hairline cracks"
    P = c.P; r = M.bone(c, col='#94805D', crack=.55, dark='#2E2015', rough=.60); b = fbm(P, .045, 4, .6, off=9); f = noise(P * [1, 1, .4], .006, 5); o = r['col']; o = mix(o, C('#5A4229'), sstep(.1, 1.6, b) * .55); o = mix(o, C('#2A1D13'), np.clip(np.clip(-c.big, 0, 1) * .8 + (1 - c.ao) * .55, 0, .85)); o = mix(o, C('#D8C8A2'), np.clip(sstep(.15, .8, c.big) * .42 + sstep(.3, 1., c.curv) * .3, 0, .7)); r['col'] = val(o, 1 + .07 * f); r['h'] = r['h'] + .0007 * f + .0010 * b; return r
def ember(c, power=1.25):
    "charcoal with glowing cracks"
    n = np.abs(noise(c.P, .013, 5)); k = sstep(.55, .05, n) * .9 + .25 * sstep(.2, -.6, c.curv); k = np.clip(k, 0, 1); o = mix(np.broadcast_to(C('#1C1412'), c.P.shape), C('#FF7A1E'), k * .8); e = mix(np.broadcast_to(C('#C22E06'), c.P.shape), C('#FFC04A'), k); return dict(col=o, rough=np.full(len(n), .85), metal=np.zeros(len(n)), h=.003 * n, emis=val(e, power * (.10 + .90 * k)))
def flame(c):
    o = mix(np.broadcast_to(C('#FFD36A'), c.P.shape), C('#FF7A18'), sstep(.05, .50, c.t)); o = mix(o, C('#B32608'), sstep(.5, 1., c.t)); return dict(col=o * .5, rough=np.full(len(o), .9), metal=np.zeros(len(o)), h=np.zeros(len(o)), emis=o)
def amber(c):
    f = .5 + .5 * noise(c.P, .012, 3); o = mix(np.broadcast_to(C('#8E3208'), c.P.shape), C('#F09A34'), np.clip(.35 * f + .7 * sstep(.0, .8, c.curv) + .25 * c.N[:, 2], 0, 1)); return dict(col=o, rough=np.full(len(f), .14), metal=np.zeros(len(f)), h=.0004 * f, emis=o * .42)
def carved(c, pale='#D2C6AA'):
    "openwork censer: worn silver bone scrolls over a dark, faintly glowing inside"
    q = np.c_[c.uv / .0125, c.t * 0]; w = noise(q * .55, 1., 7); a = np.abs(noise(q + np.c_[w, -w, w * 0] * .9, 1., 2)); k = sstep(1.20, .95, a); s = M.steel(c, col=pale, rough=.46, metal=.30, light=(.98, .93, .80), dent=.5, scr=.5); o = mix(np.broadcast_to(C('#1A0F0A'), c.P.shape), s['col'], k); heat = (1 - k) * sstep(.05, .75, c.t); return dict(col=o, rough=np.where(k > .5, s['rough'], .9), metal=s['metal'] * k, h=.0034 * k + s['h'], emis=val(np.broadcast_to(C('#E0480C'), c.P.shape), heat * .42))
def furm(c, col='#6E5A4B', tip='#A8937D', root='#241A14', size=.0052):
    "matted fur: strands bundled into clumps, dark roots, pale only at the very ends, uneven colour from patch to patch"
    x, y = c.uv[:, 0], c.uv[:, 1]; w = noise(np.c_[x / .05, y / .09, c.t * 0], 1., 3); a = noise(np.c_[x / size + w * 1.4, y / (size * 20), c.t * 0], 1.); d = noise(np.c_[x / (size * 3.4) + w * 1.2, y / (size * 34), c.t * 0 + 3], 1., 5); g = .55 * a + .8 * d; b = fbm(c.P, .11, 3, off=4); o = val(np.broadcast_to(C(col), c.P.shape), 1 + .13 * b + .26 * g.clip(-1.5, 1.5)); o = mix(o, C(tip), np.clip(sstep(.55, 1.05, c.t + .16 * g) * .62 + .22 * sstep(.6, 1.6, g), 0, .8)); o = mix(o, C(root), np.clip(sstep(.42, .02, c.t + .10 * g) * .85 + .55 * sstep(-.5, -1.5, g) + (1 - c.ao) * .45, 0, .9)); return dict(col=o, rough=np.full(len(x), .88), metal=np.zeros(len(x)), h=.0042 * d + .0018 * a)
def featherm(c, col='#B9B0A1', tip='#2C2624', L=.2):
    "barbs at an angle to the quill, dark tip"
    x, y = np.abs(c.uv[:, 0]), -c.uv[:, 1] / L; b = np.sin((c.uv[:, 1] + x * 1.1) / .0052 * 2 * np.pi); n = noise(np.c_[x / .02, c.uv[:, 1] / .02 + x / .02, x * 0], 1., 3); o = val(np.broadcast_to(C(col), c.P.shape), .94 + .10 * b + .07 * n); o = mix(o, C(tip), sstep(.62, .80, y + .05 * n) * .9 + .35 * sstep(.30, .34, y) * sstep(.42, .38, y)); o = mix(o, C('#8A7452'), sstep(.0026, .0014, x)); o = val(o, .45 + .55 * c.ao); return dict(col=o, rough=np.full(len(x), .8), metal=np.zeros(len(x)), h=.0009 * b + .002 * sstep(.003, .001, x))

# ================================================================ own shapes
def group(name, bars, bind, share=1, cell=(.17, .36), cols=6, **kw):
    "many small bars -> one Part.  share = number of members that use the same texels (more sharpness for the rest)"
    nv = max(1, int(np.ceil(len(bars) / share))); lo = []; hi = [q.hi for q in bars]; uv = {}
    for i, q in enumerate(bars):
        j = i % nv
        if j not in uv: u = q.lo.UV - q.lo.UV.reshape(-1, 2).min(0); uv[j] = u + [cell[0] * (j % cols), cell[1] * (j // cols)]
        q.lo.UV = uv[j].copy(); lo.append(q.lo)
    return Part(name, join(hi), bind, lo=join(lo), keep='all', **kw)
class Lump: pass
def tuft(p, d, n, L, w, mat, side=0., k=0, lift=.10, droop=.18, back=False, seed=0):
    "matted clump of fur with three ragged points: lies on the surface with normal n, points along d.  9 triangles (18 with back)"
    g = np.random.default_rng(seed); d, n = unit(d), unit(n); s = unit(np.cross(d, n)); j = lambda a: g.uniform(-a, a)
    def W(q): q = np.asarray(q, float); x, y, z = q[..., 0], q[..., 1], q[..., 2]; return p + (s * (x * w + side * L * .20 * np.clip(y, 0, 2) ** 2)[..., None]) + d * (y * L)[..., None] + n * (z * w + L * lift * np.sin(np.clip(y, 0, 1) * 2.6))[..., None] - Z * (L * droop * np.clip(y, 0, 2) ** 2)[..., None]
    t1, t2, t3 = (-.50 + j(.10), .80 + j(.12), -.05), (.04 + j(.14), 1.02 + j(.08), -.03), (.46 + j(.10), .72 + j(.14), -.05); n1, n2 = (-.22 + j(.05), .58 + j(.07), .05), (.24 + j(.05), .54 + j(.07), .05); V = np.array([(-.34, -.12, -.14), (.34, -.12, -.14), (-.52, .32 + j(.06), -.04), (.52, .32 + j(.06), -.04), (0, .30, .22), n1, n2, t1, t2, t3]); F = np.array([(0, 1, 4), (0, 4, 2), (1, 3, 4), (2, 4, 5), (2, 5, 7), (5, 4, 6), (5, 6, 8), (4, 3, 6), (6, 3, 9)]); P = W(V)
    if (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) @ n).sum() < 0: F = F[:, ::-1]
    uv = V[F][..., :2] * [w, L]; nf = len(F)
    if back: F = np.r_[F, F[:, ::-1] + len(P)]; P = np.r_[P, P - n * .003]; uv = np.r_[uv, uv[:, ::-1]]
    lo = Mesh(P, F); lo.UV = uv; lo.chart = np.zeros(len(F), int); hi = []
    for (x0, t, r_) in ((-.26, t1, .25), (.26, t3, .25), (.0, t2, .31)): q = [(x0 * .8, -.14, -.10), (x0 * 1.1, .22, .04 + .06 * (x0 == 0)), ((x0 * 1.1 + t[0]) / 2, (.22 + t[1]) / 2 + .04, .04), t]; hi.append(hard.bar(W(np.array(q)), np.array([.85, 1., .72, .05]) * r_ * w, 'x', n=4, k=2, flat=1.25, up=n, hi_n=16, mat=mat, cap=False).hi)
    r = Lump(); r.lo, r.hi = lo, join(hi); return r
def beadcord(P, r, mat, bind, pitch=.02, name='beads', k=16, n=5, **kw):
    "cord of beads: the beads are modelled in the high poly, the low poly is a plain tube"
    P = np.asarray(P, float); K = 40 * 6; Cv = catmull(P, K); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Cv, axis=0), axis=1))]; K = max(int(s[-1] / pitch * 7), 30); x = np.linspace(0, s[-1], K); Cv = np.stack([np.interp(x, s, Cv[:, i]) for i in range(3)], 1); f = np.abs(x / pitch - np.floor(x / pitch) - .5) * 2; up = unit(np.cross(Cv[K // 2] - Cv[0], Cv[-1] - Cv[K // 2]) + 1e-6)
    hi = tube(Cv, r * (.45 + .60 * np.sqrt(np.clip(1 - f ** 2, 0, 1))), 10, 1., up, True, 0, mat); p = hard.bar(P, [r * .97], bind, name, n=n, k=k, up=up, mat=mat, **kw); hi.at['uv'] = np.c_[hi.at['uv'][:, 0], hi.at['uv'][:, 1]]; p.hi = hi; return p
def feather(base, d, n, L, w, mat, bind, name='feather', bend=.10):
    "flat feather with a ragged outline, quill at base, pointing along d"
    d = unit(d); n = unit(np.asarray(n, float) - d * (np.asarray(n, float) @ d)); o = [(.0, 0), (.10, -.05), (.62, -.20), (1.0, -.42), (.70, -.47), (.98, -.60), (.80, -.80), (.40, -.94), (0, -1.), (-.46, -.90), (-.84, -.74), (-.60, -.68), (-.98, -.50), (-.90, -.30), (-.45, -.13), (-.08, -.04)]; P = np.array(o) * [w / 2, L]
    p = hard.slab(P, bind, name, thick=.007, bevel=w * .4, edge=.0008, mat=mat, lo_step=L, lo_inner=9., step=.004, simp=.004, warp=lambda q: np.c_[q[:, 0], q[:, 1], q[:, 2] + bend * L * (q[:, 1] / L) ** 2 - .9 * np.abs(q[:, 0]) ** 1.5], keep='all'); p.xf(np.stack([np.cross(-d, n), -d, n], 1), np.asarray(base, float)); return p
def tooth(p, d, L, r, mat, bind, name='tooth', bend=.18, n=4): d = unit(d); s = unit(np.cross(d, FRONT) + 1e-3); return hard.bar([p, p + d * L * .22, p + d * L * .62 + s * bend * L * .4, p + d * L + s * bend * L], np.array([.55, 1., .72, .06]) * r, bind, name, n=n, k=2, mat=mat, keep='all')
def antler_emblem():
    "own sign: antlered skull"
    t = emblem.taper; h = [t([(.10, .02), (.34, .16), (.56, .44), (.50, .80), (.62, 1.0)], [.10, .09, .08, .06, .01]), t([(.36, .18), (.62, .16), (.84, .32)], [.06, .05, .01]), t([(.55, .44), (.78, .54), (.92, .76)], [.06, .05, .01]), t([(.52, .66), (.34, .76), (.28, .94)], [.05, .04, .01])]; sk = [(-.24, .06), (-.10, .14), (.10, .14), (.24, .06), (.25, -.18), (.15, -.42), (.12, -.78), (0, -.92), (-.12, -.78), (-.15, -.42), (-.25, -.18)]; eye = [(.05, -.20), (.17, -.08), (.18, -.22), (.09, -.28)]; mir = lambda P: [(-x, y) for x, y in P]
    return emblem.Emblem([sk] + h + [mir(p) for p in h], [eye, mir(eye)], rough=.006)

class Mantle:
    "fur shell over back and shoulders: rays from the middle of the chest, open in front.  S(u,v): u round the neck, v from the neck down"
    def __init__(s, b, f, gap=34., off=.040):
        s.b, H = b, b.H; s.O = b.T(0, .012, .765); s.R = b.TR(.775); s.az = np.radians([gap, 360 - gap]); U, V = np.meshgrid(np.linspace(0, 1, 97), np.linspace(0, 1, 41), indexing='ij'); D = s.dir(U, V); r = f.rays(np.broadcast_to(s.O, D.shape), D, 0, .55, 160, first=True); a = s.az[0] + (s.az[1] - s.az[0]) * U; cap = H * (.140 + .130 * np.abs(np.sin(a)) ** 1.5); r = np.minimum(r, cap); g = r
        for _ in range(6): g = np.maximum(ndimage.gaussian_filter(g, (3.5, 2.5), mode='nearest'), r)
        s.r = ndimage.gaussian_filter(g, 1.5, mode='nearest') + off
    def dir(s, u, v):
        a = s.az[0] + (s.az[1] - s.az[0]) * u; bk = .5 - .5 * np.cos(a); sd = np.abs(np.sin(a)); e0 = np.radians(58 + 10 * bk); e1 = np.radians(-26 * sd - 24 * bk - 14 * (1 - bk)); e = e0 + (e1 - e0) * v; return np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1) @ s.R.T
    def __call__(s, u, v, extra=0.):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); r = ndimage.map_coordinates(s.r, [np.clip(u, 0, 1).ravel() * 96, np.clip(v, 0, 1).ravel() * 40], order=1, mode='nearest').reshape(u.shape); return s.O + s.dir(u, v) * (r + extra)[..., None]
    def inside(s, P):
        "True for body faces well below the shell"
        d = (P - s.O) @ s.R; r = np.linalg.norm(d, axis=1); a = np.mod(np.arctan2(d[:, 0], -d[:, 1]), 2 * np.pi); u = (a - s.az[0]) / (s.az[1] - s.az[0]); bk = .5 - .5 * np.cos(a); sd = np.abs(np.sin(a)); e0 = np.radians(58 + 10 * bk); e1 = np.radians(-26 * sd - 24 * bk - 14 * (1 - bk)); v = (np.arcsin(np.clip(d[:, 2] / r, -1, 1)) - e0) / (e1 - e0); q = np.linalg.norm(s(u, v) - s.O, axis=1); return (u > .06) & (u < .94) & (v > .10) & (v < .80) & (r < q - .004)
    def w(s, V):
        H = s.b.H; L = sstep(-.03, .03, V[:, 0]); x = np.abs(V[:, 0]) / H; a = .80 * sstep(.105, .205, x); k = .28 * sstep(.05, .12, x) * (1 - a); return {'arm.L': a * L, 'arm.R': a * (1 - L), 'clav.L': k * L, 'clav.R': k * (1 - L), 'chest': 1 - a - k}
class Drape:
    "cape surface S(u,v): falls from the shoulders over hump, belt and skirts.  Depth = furthest point of the body behind it, smoothed until it hangs"
    def __init__(s, b, L):
        H = b.H; g = np.linspace(0, 1, 81); q = np.linspace(0, 1, 61); U, V = np.meshgrid(g, q, indexing='ij'); X0 = (U - .5) * 2; top = b.T(0, .05, .812); half = H * (.118 + .125 * sstep(.0, .45, V) + .055 * V); x = X0 * half; z = top[2] + .010 * H * (1 - np.abs(X0)) - V * L; o = np.stack([x * .93, np.full_like(x, -.02 * H), z], -1); r = b.f.rays(o, np.broadcast_to(Y, o.shape), 0, .5, 160, first=False) - .02 * H
        off = .030 + .085 * sstep(.05, .50, V); need = np.where(r > -.015 * H, r + off, -1.); base = top[1] + .02 + V * L * .16 - .115 * H * np.abs(X0) ** 2.6 * (1 - .15 * V); y = np.maximum(need, base); y = np.maximum(y, np.where(np.abs(X0) > .7, base, y)); k = y
        for _ in range(10): k = np.maximum(ndimage.gaussian_filter(k, (4., 4.), mode='nearest'), need)
        k = ndimage.gaussian_filter(k, (2.2, 2.2), mode='nearest'); k = k + cl.folds(U, V, 4.5, .030, 2, -.05); s.P = np.stack([x, k, z], -1)
    def __call__(s, u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return np.stack([ndimage.map_coordinates(s.P[..., i], [np.clip(u, 0, 1).ravel() * 80, np.clip(v, 0, 1).ravel() * 60], order=1).reshape(u.shape) for i in range(3)], -1)
def skirt_w(H):
    def w(V): t = sstep(.555 * H, .40 * H, V[:, 2]) * .74; L = sstep(-.05, .05, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * L, 'thigh.R': t * (1 - L)}
    return w

# ================================================================ figure
def make(draft=False):
    b = Body(2.08, 'orc', hu=27, nf=.050, hd=1.36, hand=1.55, foot=1.50, arm=1.90, legsp=2.6, al=1.08); dh = A(0, -.040, -.047) * b.H; b.J['head'] = b.J['head'] + dh; b.J['crown'] = b.J['crown'] + dh; c = Character('HE_Shaman', b, draft=draft, tex=2048, gradient=(.84, 1.07)); r = c.rig; H = b.H; J = b.J; K = H / 1.8; T = b.T; h = b.h; u = b.hs; g = np.random.default_rng(21)
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E08A2A', centers=[h(s * .116, -.330, .487) for s in (1, -1)], size=.56); tusk = c.mat('bone', col='#D2C29A'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tusk, 252: mouth}
    bone = c.mat('bone', col='#B4A27E', crack=1., dark='#3E2C1B'); skullm = c.mat(oldbone); bone2 = c.mat('bone', col='#B9A67E', root='t'); dark = c.mat('plain', col='#120C09'); ant = c.mat(antler); team = c.mat('cloth', team=1, wear=1., weave=1.); tunic = c.mat('cloth', col='#3A2A22', weave=1.2, wear=.9); hide = c.mat('hide', col='#5F4A3A', light='#8C7259', dark='#241812', points=None, shag=.35); lea = c.mat('leather', col='#4A3325'); dlea = c.mat('leather', col='#2F221B'); cord = c.mat('leather', col='#7A5B38', light='#C09A62')
    fur = c.mat(furm, col='#5D4A38', tip='#9A8460', root='#1D140E'); furd = c.mat(furm, col='#3C3028', tip='#6E5E4C', root='#14100C'); hair = c.mat('hair', col='#2A2220', light='#6D5F54'); wood = c.mat('wood', col='#5B4633', light='#9A8260'); bronze = c.mat('bronze', col='#9A6A38'); horn = c.mat('bronze', col='#6E4428', rust=.25, rough=.50); silver = c.mat(carved); em = c.mat(ember); fl = c.mat(flame); amb = c.mat(amber); glow = c.mat('glow', col='#FF6A12', power=1.15); wht = c.mat(featherm, L=.21 * K); gry = c.mat(featherm, col='#8D8279', tip='#D8CFC0', L=.17 * K); gb = c.mat(beads, col='#A07A40', col2='#D8C49A', every=4, pitch=.021 * K); rb = c.mat(beads, col='#6E2C1A', col2='#B98A48', every=6, pitch=.016 * K); kb = c.mat(beads, col='#2E2925', col2='#7D7468', every=7, pitch=.018 * K); chalk = c.mat('bone', col='#C9BC9F', crack=.2, rough=.85)
    # ---------------------------------------------------------------- body: bare arms, knees and feet, dark tunic painted on the trunk
    f = b.sculpt(h=.0058 if not draft else .009, hands='grip', feet='bare', skin=skin); fine = .0030 if not draft else .0045; boxes = [(h(-.6, -.62, -.12), h(.6, .40, .60), fine)] + [(J['ankle.' + S] + A(-.12, -.27, -.11), J['ankle.' + S] + A(.12, .10, .06), fine) for S in 'LR']; m = f.multires(boxes); lat = np.abs(m.V[:, 0]); below = (m.V[:, 2] < T(0, 0, .80)[2]) & (m.V[:, 2] > .43 * H) & (lat < .150 * H) & ~b.hand_mask(m.V); m.at['mat'] = np.where(below, tunic, m.at['mat']); hq = (m.V - h(0, 0, 0)) / u; m.at['mat'] = np.where((np.abs(hq[:, 0]) < .44) & (hq[:, 1] < .02) & (hq[:, 2] > .47) & (hq[:, 2] < .80), dark, m.at['mat'])   # nothing green behind the sockets
    p = Part('body', m, 'skin', tris=3140, keep='cull'); p.src = f.mesh(); hz = h(0, 0, -.05)[2]; p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * u), 1.35)]; zf = .075 * H; BODY = p; p.weight = lambda V: 1 + .5 * (V[:, 2] > hz) + 1.2 * (V[:, 2] < zf) + .8 * (np.abs(V[:, 0]) > abs(J['wrist.L'][0]) - .02) + 1.0 * (np.minimum(np.linalg.norm(V - J['elbow.L'], axis=1), np.linalg.norm(V - J['elbow.R'], axis=1)) < .085 * K); c.add(p)
    # ---------------------------------------------------------------- beast skull
    q = ar.Helm(b, h=.0032 if not draft else .005, room=(.60, .92, .72)); X_ = q.f
    q.ell((0, .03, .73), (.375, .47, .37), mat=1); q.cut((0, 0, .60), unit(A(0, .22, -1))); q.mus([(0, -.30, .86), (0, -.40, .62), (0, -.48, .36), (0, -.55, .06)], [.240, .222, .180, .168], k=.10, mat=1); q.ell((0, -.60, .05), (.190, .125, .095), k=.06, mat=1)
    X_.muscle([h(.14, -.47, .50), h(.29, -.34, .47), h(.375, -.10, .52), h(.36, .06, .62)], np.array([.050, .062, .046, .03]) * u, k=.05 * u, mat=1, mir=True); X_.muscle([h(.03, -.605, .650), h(.16, -.600, .745), h(.31, -.44, .785), h(.40, -.22, .74)], np.array([.024, .046, .046, .018]) * u, k=.075 * u, mat=1, mir=True)
    X_.ell(h(.175, -.60, .605), np.array([.098, .20, .066]) * u, rot(Y, -16), k=.022 * u, mode='sub', mat=2, mir=True); X_.ell(h(.072, -.725, .12), np.array([.042, .10, .058]) * u, rot(Y, 14), k=.016 * u, mode='sub', mat=2, mir=True); q.mus([(0, -.590, .66), (0, -.640, .46), (0, -.690, .24)], [.030, .032, .024], k=.05, mat=1)
    X_.muscle([h(.150, -.555, .50), h(.165, -.61, .34), h(.150, -.67, .20)], np.array([.008, .030, .008]) * u, k=.03 * u, mode='sub', mir=True); X_.ell(h(.31, -.24, .605), np.array([.07, .12, .055]) * u, k=.03 * u, mode='sub', mat=2, mir=True); q.mus([(0, -.52, .80), (0, -.36, 1.02), (0, .05, 1.115), (0, .40, .96)], [.02, .034, .040, .02], k=.06, mat=1)
    for i in range(5): X_.cone(h(.035 + .040 * i, -.672 + .040 * i ** 1.35, .02), h(.036 + .043 * i, -.690 + .041 * i ** 1.35, -.120 - .075 * (i == 1)), .030 * u, .006 * u, k=.007 * u, mat=1, mir=True)
    X_.displace(lambda P: .0026 * noise(P, .024, 4) + .0016 * noise(P * [1, 1, .5], .009, 8) - .0030 * np.exp(-(noise(P * [1, 1, .5], .05, 31) / .06) ** 2)); mk = c.add(q.part({1: skullm, 2: dark}, name='mask', tris=1420, dens=1.75, it=1))
    # carved sign on the brow, cuts below the eyes, smoke-black paint
    on = lambda x, z, e=.0: (lambda o, d: o + d * X_.rays(o[None], d[None], 0, .5)[0])(h(x, -.12, z), unit(h(x, -1, z) - h(x, 0, z)))
    ln = lambda P, w=.0060, hh=-.0022, t=(.42, .30, .24): mk.line(np.array([on(*k) for k in P]), w * K, hh, tint=t, soft=.35)
    ln([(np.sin(t) * (.012 + .0105 * t), .885 + np.cos(t) * (.013 + .0120 * t)) for t in np.linspace(.6, 8.6, 46)], .0066); [ln([(x, .745 - .02 * abs(x) / .05), (x * 1.25, .705 - .02 * abs(x) / .05)], .006) for x in (-.05, 0., .05)]
    for s in (1, -1):
        ln([(s * .13, .93), (s * .20, .87), (s * .22, .80)], .005); ln([(s * .17, .97), (s * .26, .89)], .004); ln([(s * .13, .50), (s * .16, .40), (s * .13, .28)], .005); ln([(s * .20, .47), (s * .205, .38)], .004); ln([(s * .05, .44), (s * .07, .36), (s * .05, .28)], .004)
        c.add(hard.bar([h(s * .155, -.485, .600), h(s * .200, -.475, .612)], [.006 * u, .020 * u, .019 * u, .006 * u], 'head', 'ember_eye', n=7, k=3, mat=glow, keep='all'))
    top_ = lambda x, y: (lambda o, d: o + d * X_.rays(o[None], d[None], 0, .5)[0])(h(0, .03, .70), unit(h(x, y, 1.4) - h(0, .03, .70))); zig = lambda i: .035 * (-1) ** i
    mk.line(np.array([top_(x, -.05 + .25 * abs(x) + zig(i)) for i, x in enumerate(np.linspace(-1.5, 1.5, 26))]), .0045 * K, -.0022, tint=(.45, .36, .30)); mk.line(np.array([top_(zig(i), y) for i, y in enumerate(np.linspace(.0, 1.5, 18))]), .0045 * K, -.0022, tint=(.45, .36, .30))
    pz = h(0, 0, .50)[2]; mk.region(lambda P: (sstep(.10, .02, np.abs(P[:, 2] - pz + .02 * noise(P, .03, 6)) / u) * (np.abs(P[:, 0]) > .06 * u) * (P[:, 1] < h(0, -.18, 0)[1])) * .9, tint=(.60, .47, .40))
    # ---------------------------------------------------------------- antlers
    def beam(P, R, n=7, k=11, nm='antler'): return hard.bar([h(*x) for x in P], np.array(R) * u, 'head', nm, n=n, k=k, mat=ant, dens=1.0, keep='all')
    for s in (1, -1):
        B = np.array([(.20, -.10, .98), (.42, -.06, 1.10), (.74, .08, 1.30), (.93, .16, 1.62), (.84, .13, 1.98), (.72, .03, 2.26), (.74, -.07, 2.46)]) * [s, 1, 1]
        if s < 0: B[-2:] += [(-.03, .03, -.08), (-.02, .06, -.14)]
        M_ = beam(B, [.088, .074, .062, .056, .046, .030, .004]); M_.hi.V += M_.hi.N * (.0016 * noise(M_.hi.V, .016, 2))[:, None]; M_.hi._N = None; c.add(M_); c.add(am.torus(h(s * .215, -.10, .985), h(s * .42, -.06, 1.10) - h(s * .20, -.10, .98), .080 * u, .030 * u, 'head', 'burr', ant, n=9, k=4))
        cv = catmull(B, 61); at = lambda t: cv[int(t * 60)]
        for i, (t, d, l, w) in enumerate(((.10, (.25, -.75, .45), .30, .036), (.27, (.10, -.80, .75), .46, .042), (.44, (.95, -.15, .15), .40, .040), (.60, (.55, -.35, .90), .44, .038), (.76, (-.85, -.25, .62), .36, .032), (.36, (-.25, .35, .9), .20, .026))):
            if s < 0 and i == 3: l *= .42                       # one point broken off
            d = unit(A(d[0] * s, d[1], d[2])); q0 = at(t); c.add(beam([q0 - d * .02, q0 + d * l * .35, q0 + d * l * .72 + A(0, 0, .05 * l), q0 + d * l + A(-.10 * s * l, 0, .30 * l)], np.array([1.15, .95, .70, .08 if not (s < 0 and i == 3) else .55]) * w, 5, 3, 'tine'))
    # charm hanging from the left antler: cord, amber, feather
    q0 = h(.74, .06, 1.25); r.chain('charm', 'head', [q0, q0 - Z * .09 * K, q0 - Z * .26 * K], stiff=.12, radius=.01, collide=False); cw = lambda V: r.chain_weights(V, 'charm', .01); c.add(beadcord([q0, q0 - Z * .06 * K, q0 - Z * .12 * K], .0085 * K, rb, cw, .016 * K, 'charmcord', k=3, n=4)); c.add(feather(q0 - Z * .11 * K, A(.05, .02, -1), A(.3, -1, 0), .17 * K, .052 * K, gry, cw, 'charmf0')); c.add(tooth(q0 - Z * .10 * K + A(.012, -.012, 0), A(.12, 0, -1), .06 * K, .011 * K, bone2, cw, 'charmt'))
    # ---------------------------------------------------------------- mane from below the skull
    r.chain('mane', 'head', [h(0, .34, .52), h(0, .56, .30), h(0, .74, -.10), h(0, .86, -.60)], stiff=.55, radius=.02, collide=False); mw = lambda V: r.chain_weights(V, 'mane', .05); L_ = []
    for i, t in enumerate(np.radians(np.linspace(-72, 72, 9))): d = A(np.sin(t), np.cos(t), 0); e = (i % 3 - 1) * .05; L_.append(hard.bar([h(*(d * [.30, .38, 0] + [0, .03, .70])), h(*(d * [.40, .50, 0] + [e, .05, .42])), h(*(d * [.46, .70, 0] + [e, .06, .08 + e])), h(*(d * [.46, .84, 0] + [e * 2, .06, -.30 - .22 * (i % 2)]))], np.array([.040, .055, .046, .008]) * u, 'x', n=5, k=3, flat=1.5, up=d, hi_n=14, mat=hair))
    c.add(group('mane', L_, mw, share=2, dens=.8, cell=(.26, .6)))
    # ---------------------------------------------------------------- tunic with rolls of cloth, chest strap
    c.add(hard.plate(hard.Wrap(b.f, T(0, .004, .70), T(0, .004, .565), off=.014, relax=4, add=lambda u, v: .010 * np.abs(np.sin((v * 4.5 + .35 * np.sin(u * 6.283 + 1)) * np.pi)) ** .7), {'spine': .65, 'chest': .2, 'hips': .15}, 'waistwrap', nu=18, nv=6, closed=True, mat=tunic, thick=.006))
    st = c.add(hard.strap([T(-.10, .0, .845), T(-.085, -.07, .80), T(-.02, -.095, .72), T(.055, -.085, .65), T(.10, -.01, .60)], 'skin', f, w=.052, thick=.008, name='strap', mat=lea, n=9)); st.dots(np.array([st.curve[k_] + st.normals[k_] * .010 for k_ in range(10, 60, 5)]), .0070, .004, bronze)
    # ---------------------------------------------------------------- hide skirt, belt, torn team cloth
    sw = skirt_w(H); hem0, us = cl.torn(9, .20, 4); hem = lambda q_: hem0(q_) * (1 - .42 * np.exp(-((np.asarray(q_) - .5) / .24) ** 4)); s1 = c.add(cl.ring_skirt(b, sw, .575, .300, off=(.030, .070), n_folds=9, depth=.022, hem=hem, us=us, mat=hide, nv=5, name='hideskirt', seed=3, th=(20, 340))); s1.trim(.0035, -.0016, at=.014, line=False); s1.studs(at=.040, pitch=.060, r=.0062, h=.0035, mat=bronze); s1.region(lambda P: (sstep(.0, .012, P[:, 2] - .435 * H - .10 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 3.0)) ).astype(float), tint=(.66, .60, .56))
    for n_, y in (('tabF', -1),): r.chain(n_, 'hips', [(0, y * .165, .565 * H), (0, y * .215, .44 * H), (0, y * .235, .32 * H), (0, y * .245, .19 * H)], stiff=.34)
    tw = lambda n_: (lambda V: r.chain_weights(V, n_, root_len=.05)); E = antler_emblem()
    for n_, y, sd, wd, LL in (('tabF', -1, 5, .62, .40),):
        hem, us = cl.torn(4, .30, sd); us = np.unique(np.r_[us, .5]); D = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-wd, wd, 9)]; tp = [b.f.rays(A(0, 0, .55 * H)[None], d[None], 0, .4)[0] * d + A(0, 0, .565 * H) + d * .066 for d in D]; t = c.add(cl.panel(tp, unit(A(0, y * .16, -1)), tw(n_), L=LL * H, name=n_, nv=6, us=us, hem=hem, n_folds=2.5, depth=.018, flare=.06, mat=team, out=D, seed=sd, bulge=.012, gather=.006, dens=1.15)); t.trim(.0028, -.0014, at=.012, line=False)
        if y < 0: cc = t.S(np.array(.5), np.array(.66)); t.emblem(E, cc, X, unit(t.S(np.array(.5), np.array(.4)) - t.S(np.array(.5), np.array(.8))), .078 * K, h=.0012, mat=dlea, n=FRONT, wear=.6, depth=.14)
    bl = c.add(ar.belt(b, lea, z=.578, w=.082 * K, off=.046, thick=.012, bind={'hips': .8, 'spine': .2}, nu=20, lip=.02)); bl[0].trim(.008, .002, dlea); bs = bl[0].S; SP = lambda a_, z=.5: bs(np.array(.5 + a_ / 360.), np.array(z)); bl[0].dots(np.array([SP(x) for x in range(-175, 180, 14) if abs(x) > 24]), .0085, .005, bronze)
    c.add(ar.skull(SP(0) + FRONT * .022, A(0, -1, .1), Z, .086 * K, 'hips', bone, dark, kind='beast', tris=300))
    # cords with beads slung below the belt, bones, feathers, amber
    for i, (a0, a1, dr, mt_, rr) in enumerate(((-62, -10, .085, gb, .0095), (10, 62, .070, rb, .0085), (-100, -48, .060, kb, .0090), (50, 104, .085, gb, .0095))): P = [SP(a0 + (a1 - a0) * t, .7) + FRONT * .0 + (SP(a0 + (a1 - a0) * t) * [1, 1, 0]) * .06 - Z * dr * K * 4 * t * (1 - t) for t in np.linspace(0, 1, 7)]; c.add(beadcord(P, rr * K, mt_, sw, {gb: .021, rb: .016, kb: .018}[mt_] * K, f'swag{i}', k=8, n=4))
    for i, a_ in enumerate((-74, -34, 36, 78, 118, -120)): o = unit(SP(a_) * [1, 1, 0]); q0 = SP(a_, .85) + o * .018; c.add(tooth(q0, A(o[0] * .12, o[1] * .12, -1), (.105 + .02 * (i % 2)) * K, .0135 * K, bone2, sw, f'beltbone{i}', bend=.12 * (-1) ** i))
    for s, a_, l in ((1, 24, .25), (-1, -25, .23)):
        o = unit(SP(a_) * [1, 1, 0]); q0 = SP(a_, .9) + o * .020; c.add(feather(q0, A(s * .10, -.22, -1), o, l * K, .080 * K, wht, tw('tabF'), f'beltfeather{s}')); c.add(feather(q0 + A(s * .035, .008, .01), A(s * .30, -.20, -1), o, l * .72 * K, .062 * K, gry, tw('tabF'), f'beltfeather2{s}'))
    q0 = SP(4, .9) + FRONT * .055; q1 = q0 + A(0, -.040, -.155 * K); c.add(beadcord([q0, (q0 + q1) / 2, q1], .0075 * K, gb, tw('tabF'), .021 * K, 'amucord', k=3, n=4)); c.add(am.lathe([(.002, .046), (.016, .040), (.012, .030), (.024, .018), (.030, -.010), (.022, -.038), (.003, -.060)], tw('tabF'), 'amulet', n=8, c=q1 - Z * .045, mat=amb)); c.add(am.lathe([(.030, .012), (.034, .006), (.030, .0)], tw('tabF'), 'amuring', n=8, c=q1 - Z * .050, mat=bronze))
    c.add(am.pouch(b, dlea, at=(.13, -.028, .515), size=(.10 * K, .115 * K, .06 * K), trim=bronze, name='pouch')); c.add(am.pouch(b, lea, at=(-.13, -.022, .517), size=(.085 * K, .10 * K, .055 * K), trim=bronze, name='pouch2'))
    # ---------------------------------------------------------------- cape: long torn team cloth, over it a hide with fur
    r.chain('cape', 'chest', [T(0, .085, .80), T(0, .155, .64), A(0, .285, .40 * H), A(0, .33, .235 * H), A(0, .36, .08 * H)], stiff=.36, collide=False); kw = lambda V: r.chain_weights(V, 'cape', .06)
    HANG = Drape(b, L=.70 * H)      # one surface for all layers: they can never cut each other
    hem, us = cl.torn(7, .17, 17); pl = c.add(hard.plate(lambda u_, v_: HANG(u_, v_ * .47 * hem(u_)) + Y * .014, kw, 'pelt', nv=8, us=us, thick=.010, bevel=.004, lip=.004, mat=hide, double=True, out=Y, step=.0065)); PS = lambda u_, v_: HANG(np.array(float(u_)), np.array(float(v_) * .47)) + Y * .014; PE = lambda u_, v_: HANG(np.array(float(u_)), np.array(float(v_) * .70)) + Y * .014; CS = lambda u_, v_: HANG(np.array(.03 + .94 * u_), np.array(.28 + .72 * v_))
    hm2, us2 = cl.torn(9, .26, 12); ct = c.add(hard.plate(lambda u_, v_: HANG(.03 + .94 * u_, .28 + .72 * v_ * hm2(u_)) - (1 - v_)[..., None] * Y * .010, kw, 'capeteam', nv=6, us=us2, thick=.005, bevel=.002, lip=.004, mat=team, double=True, out=Y, step=.0065)); ct.trim(.0030, -.0014, at=.014, line=False)
    ct.emblem(E, CS(.5, .640), -X, unit(CS(.5, .5) - CS(.5, .8)), .160 * K, h=.0010, mat=chalk, n=Y, wear=.75, depth=.25, outline=(.024, dlea))
    for x0 in (.22, .80): P = np.array([PS(x0 + .02 * np.sin(v_ * 9), v_) for v_ in np.linspace(.12, .92, 24)]); pl.line(P, .0055, -.0025, tint=(.5, .42, .38)); [pl.line([PS(x0 - .022 + .02 * np.sin(v_ * 9), v_ - .012), PS(x0 + .022 + .02 * np.sin(v_ * 9), v_ + .012)], .0075, .0030, cord) for v_ in np.linspace(.40, .92, 7)]
    P0, P1 = PS(.36, .5), PS(.66, .62); pl.region(lambda P: (sstep(.02, .0, (P[:, 0] - .035 - .30 * (P[:, 2] - P0[2]) + .012 * np.sin(P[:, 2] * 31))) * (P[:, 2] < P0[2] + .10)).astype(float), tint=(.70, .64, .60)); pl.region(lambda P: (sstep(.0, .02, P[:, 2] - P1[2] - .55 * P[:, 0] + .010 * np.sin(P[:, 0] * 37)) * (P[:, 0] > -.05)).astype(float), tint=(1.16, 1.08, .96))
    Tf = []
    for v_, n__, l, w_ in ((.99, 17, .25, .115),):
        for i in range(n__): x0 = (i + .5) / n__ + g.uniform(-.02, .02); vv = PS(x0, .90); dd = unit(vv - PS(x0, .75)); nn = unit(A((x0 - .5) * 1.1, 1, .15)); Tf.append(tuft(vv + nn * .004, dd, nn, l * K * g.uniform(.75, 1.3), w_ * K, furd, g.uniform(-1, 1), lift=.05, droop=.05, back=True, seed=i))
    for s in (0, 1):
        for i, v_ in enumerate(np.linspace(.16, .92, 11)): vv = PE(s, v_); dn = unit(PE(s, min(v_ + .1, 1)) - PE(s, v_ - .05)); nn = unit(A((s - .5) * 1.0, .9, .1)); Tf.append(tuft(vv + nn * .006, unit(dn + A((s - .5) * .9, -.10, 0)), nn,   .22 * K * g.uniform(.8, 1.25), .105 * K, furd, g.uniform(-1, 1), lift=.08, droop=.05, back=True, seed=i + 40 * s))
    c.add(group('peltfur', Tf, kw, share=2, dens=.62))
    # ---------------------------------------------------------------- fur mantle in rows, clasps, trophies
    MT = Mantle(b, f); BODY.crop(MT.inside)
    def cwt(V):
        w = MT.w(V); k = sstep(.03, -.05, V[:, 1] - MT.O[1]); o = {n_: v_ * k for n_, v_ in w.items() if n_ != 'chest'}; o['chest'] = 1 - sum(o.values()); return o
    hem, us = cl.torn(12, .34, 31); q1 = lambda u_: unit(MT(u_, 1.) - MT(u_, .90)); q2 = lambda u_: unit((MT(u_, 1.) - MT.O) * [1, 1, .2]); c.add(hard.plate(lambda u_, v_: MT(u_, .93, -.012) + (q1(u_) + q2(u_) * .30 - Z * .3) * (v_ * hem(u_) * (.05 + .30 * np.abs(np.sin(2 * np.pi * (.10 + .80 * u_))) ** 1.3 * sstep(.27, .37, np.abs(u_ - .5))) * K)[..., None] + q2(u_) * cl.folds(u_, v_, 13, .012, 5)[..., None], cwt, 'teamcollar', us=us, nv=3, thick=.005, bevel=.002, lip=.004, mat=team, double=True, out=lambda G: G - MT.O, step=.0065)).trim(.0030, -.0014, at=.013, line=False)
    hm3, us3 = cl.torn(9, .52, 9); sh = c.add(hard.plate(lambda u_, v_: MT(.012 + .976 * u_, .05 + .41 * v_ * hm3(u_), .026 + .016 * v_) + (MT(.012 + .976 * u_, .2) - MT.O) * cl.folds(u_, v_, 11, .035, 8)[..., None], MT.w, 'shawl', us=us3, nv=4, thick=.007, bevel=.002, lip=.004, mat=team, double=True, out=lambda G: G - MT.O, step=.0065)); sh.trim(.0030, -.0014, at=.013, line=False); sh.region(lambda P: np.clip(.62 + .30 * fbm(P, .07, 3, off=5), 0, 1), tint=(.52, .50, .50))
    c.add(hard.plate(MT, MT.w, 'mantle', nu=20, nv=6, thick=.012, mat=furd, lip=.03, out=lambda G: G - MT.O, dens=.6))
    for j, (v_, cnt, l, w_) in enumerate(((.02, 20, .135, .094), (.36, 31, .185, .098), (.48, 36, .195, .102), (.65, 37, .210, .107), (.80, 38, .215, .110), (.96, 35, .205, .116))):
        Tf = []
        for i in range(cnt):
            x0 = np.clip((i + .5 * (j % 2) + g.uniform(-.22, .22) + .25) / cnt, .004, .996); vv = np.clip(v_ + g.uniform(-.05, .05), 0, 1); q0 = MT(x0, vv, .040 * (j == 0)); dn = unit(MT(x0, vv + .06 if vv < .94 else 1.) - MT(x0, vv - .06)); o = unit(q0 - MT.O); nn = unit(o - dn * (o @ dn)); sd = g.uniform(-1, 1); dn = unit(dn + np.cross(dn, nn) * sd * .26 + nn * (.14 + .40 * (j == 0)) - Z * .15 * (j / 5)); Tf.append(tuft(q0 - nn * .004, dn, nn, l * K * g.uniform(.80, 1.22), w_ * K * g.uniform(.85, 1.15), fur if (i * 7 + j) % 4 else furd, sd, lift=.10, droop=.10, back=j > 4, seed=i * 9 + j))
        c.add(group(f'fur{j}', Tf, MT.w, share=3, dens=.85))
    for s, x0 in ((1, .025), (-1, .975)):
        q0 = MT(x0, .38, .034); c.add(ar.skull(q0, unit(q0 - MT.O) + FRONT * .5, Z, .052 * K, MT.w, bone, dark, kind='human', tris=170, name='clasp')); [c.add(tooth(MT(x0, vz, .036), A(s * .10, -.15, -1), .095 * K, .0145 * K, bone2, MT.w, f'clasptooth{s}{k_}', bend=.15 * s)) for k_, vz in enumerate((.62, .82))]
    # spine bones down the back, feathers on the right shoulder
    for i, v_ in enumerate((.36, .52, .68, .84)): q0 = MT(.5, v_, .050 + .02 * (v_ < .5)); n0 = unit(q0 - MT.O); c.add(hard.bar([q0 - X * .052 * K * (1 - .08 * i) + Z * .012, q0 - X * .02 + n0 * .010, q0 + n0 * .022, q0 + X * .02 + n0 * .010, q0 + X * .052 * K * (1 - .08 * i) + Z * .012], np.array([.004, .013, .020, .013, .004]) * K, 'chest', f'vert{i}', n=5, k=4, mat=bone, up=n0, keep='all'))
    for i, (x0, v_, l) in enumerate(((.77, .50, .24), (.735, .47, .21), (.80, .56, .18))): q0 = MT(x0, v_, .036); d = unit(q0 - MT.O); c.add(feather(q0, unit(d * .30 + A(-.30, .75, .05 - .35 * i)), unit(d + Z * .6), l * K, .074 * K, wht if i % 2 == 0 else gry, MT.w, f'shoulderfeather{i}'))
    # ---------------------------------------------------------------- necklaces
    def hang(z0, drop, w, off, a0=1.35):
        P = []
        for a_ in np.linspace(-a0, a0, 11): x0 = np.sin(a_) * w; y0 = T(x0, 0, z0 - drop * (np.cos(a_) - np.cos(a0)) / (1 - np.cos(a0))); d = b.f.rays(y0[None], FRONT[None], 0, .4)[0]; P.append(y0 + FRONT * (d + off))
        for _ in range(2): P = [P[0]] + [(P[i - 1] + 2 * P[i] + P[i + 1]) / 4 for i in range(1, 10)] + [P[-1]]
        return np.array(P)
    N1 = hang(.835, .120, .100, .030); c.add(beadcord(N1, .0135 * K, gb, 'chest', .021 * K, 'neck1', k=18)); c.add(beadcord(hang(.840, .072, .080, .026), .0110 * K, rb, 'chest', .016 * K, 'neck2', k=14)); c.add(beadcord(hang(.842, .095, .088, .024), .0100 * K, kb, 'chest', .018 * K, 'neck3', k=14)); cv = catmull(N1, 100)
    for i, t in enumerate(np.linspace(.13, .87, 8)): q0 = cv[int(t * 99)]; c.add(tooth(q0 + FRONT * .008, A((t - .5) * .5, -.06, -1), (.088 + .030 * (1 - abs(2 * t - 1))) * K, .0165 * K, bone2, 'chest', f'neck_t{i}', bend=.22 * np.sign(t - .5)))
    for i, (dx, l) in enumerate(((.012, .20), (-.040, .16), (.052, .15))): c.add(feather(cv[int((.5 + dx * 1.2) * 99)] + FRONT * .016, A(dx * 3, -.14, -1), A(dx * 2, -1, 0), l * K, .066 * K, wht if i != 1 else gry, {'chest': .75, 'spine': .25}, f'chestfeather{i}'))
    # ---------------------------------------------------------------- arms
    for S in 'LR':
        sx = ar.side(S); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, lea, v=(.34, .84), off=.012, flare=(.007, .003), nu=10, nv=3, name='bracer.' + S, thick=.008, front=ou)); br.trim(.010, .0024, dlea); br.studs(at=.024, pitch=.036, r=.0058, h=.0035, mat=bronze); W = br.W
        for v_, rr in ((.02, .0100), (.98, .0090)): c.add(beadcord([W(np.array(x), np.array(v_)) + unit(W(np.array(x), np.array(v_)) - L(.34 + .5 * v_)) * .010 for x in np.linspace(0, 1, 13)], rr * K, gb, 'fore.' + S, .021 * K, f'cuff{v_}.' + S, k=11, n=4))
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=3, mat=chalk if False else tunic, off=.004, v0=.82, v1=1.10, name='wrist.' + S, nu=8, nv=3)); [br.line([W(np.array(.5 + dx), np.array(v_)) + 0 * d for dx, v_ in ((-.07, a_), (.07, a_ + .12))], .0065, .0028, cord) for a_ in (.25, .42, .59)]; [br.line([W(np.array(.5 - dx), np.array(v_)) for dx, v_ in ((-.07, a_), (.07, a_ + .12))], .0065, .0028, cord) for a_ in (.25, .42, .59)]
        a0, a1 = 'shoulder.' + S, 'elbow.' + S; Lu, du, fu, ouu = b.limb(a0, a1)
        if S == 'R':
            for v_ in (.60, .68): W2 = hard.Wrap(b.f, Lu(v_ - .03), Lu(v_ + .03), off=.006, relax=2); c.add(hard.bar([W2(np.array(x), np.array(.5)) for x in np.linspace(0, 1, 13)], [.0085 * K], 'arm.' + S, 'armcord', n=4, k=10, mat=cord, up=du))
            for x in (-.13, 0., .13): W2 = hard.Wrap(b.f, Lu(.56), Lu(.72), off=.022, relax=2, front=ouu); c.add(hard.bar([W2(np.array(.5 + x), np.array(v_)) for v_ in (0., .2, .8, 1.)], np.array([.012, .0165, .0165, .012]) * K, 'arm.' + S, 'armbone', n=6, k=3, mat=bone))
        else:
            W2 = hard.Wrap(b.f, Lu(.52), Lu(.70), off=.007, relax=2, add=lambda u_, v_: .005 * np.abs(np.sin((v_ * 2.5 + .3 * np.sin(u_ * 6.28)) * np.pi))); c.add(hard.plate(W2, 'arm.' + S, 'armcloth', nu=10, nv=3, closed=True, mat=team, thick=.005)); q0 = W2(np.array(.62), np.array(.5)) + ouu * .008
            for i, l in enumerate((.17,)): c.add(cl.panel([q0 + A(.0, -.018, 0) + A(0, .03 * i, 0), q0 + A(.004, 0, .004) + A(0, .03 * i, 0), q0 + A(0, .018, 0) + A(0, .03 * i, 0)], unit(A(.30, .10 * i, -1)), 'arm.' + S, L=l * K, name=f'armtail{i}', nu=2, nv=3, n_folds=1, depth=.006, flare=.3, mat=team, out=ouu))
        # ---------------------------------------------------------------- shins and feet
        c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=4, mat=team, off=.012, v0=.24, v1=.62, name='shinteam.' + S, amp=.011, nu=11, nv=4, seed=2 + (S == 'L'))); c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=5, mat=dlea, off=.012, v0=.56, v1=.89, name='shinwrap.' + S, amp=.009, nu=10, nv=4, seed=5)); Ls, ds, fs, os_ = b.limb('knee.' + S, 'ankle.' + S)
        for v_, mm in ((.60, cord), (.84, cord), (.90, bronze)): W2 = hard.Wrap(b.f, Ls(v_ - .03), Ls(v_ + .03), off=.022, relax=3); c.add(hard.bar([W2(np.array(x), np.array(.5)) + Z * .006 * np.sin(x * 12.6 + v_ * 9) for x in np.linspace(0, 1, 13)], [.0075 * K], 'shin.' + S, 'shincord', n=4, k=10, mat=mm, up=ds))
        W2 = hard.Wrap(b.f, Ls(.10), Ls(.26), off=.014, relax=2); Tf = []
        for row in range(2):
            for i in range(13): x0 = (i + .5 * row + g.uniform(-.2, .2)) / 13 % 1.; q0 = W2(np.array(x0), np.array(.25 + .5 * row)); o = unit((q0 - Ls(.18)) * [1, 1, 0]); Tf.append(tuft(q0, unit(ds + o * .45), o, .085 * K * g.uniform(.8, 1.2),     .078 * K, fur, g.uniform(-1, 1), lift=.10, droop=.1, seed=i + 20 * row))
        c.add(group('kneefur.' + S, Tf, 'shin.' + S, share=2, dens=.7)); c.add(hard.bar([W2(np.array(x), np.array(.1)) for x in np.linspace(0, 1, 13)], [.019 * K], 'shin.' + S, 'furroll', n=5, k=10, mat=furd, up=ds))
        for i, x in enumerate((-.13, .06, .22)): q0 = W2(np.array(.5 + x * sx), np.array(1.0), ) + unit(W2(np.array(.5 + x * sx), np.array(1.)) - Ls(.26)) * .020; c.add(tooth(q0, A(0, -.05, -1), .115 * K, .0150 * K, bone2, 'shin.' + S, f'shintooth{i}', bend=.10 * (-1) ** i))
        an = J['ankle.' + S]; t = b.toe if sx > 0 else b.toe * [-1, 1, 1]; o = np.cross(t, Z); kf = H * b.p['foot']; c.add(hard.plate(hard.Wrap(b.f, an + t * .034 * kf - Z * .020 * kf, an + t * .070 * kf - Z * .026 * kf, front=Z, off=.007, relax=1.2, convex=False, add=lambda u_, v_: .004 * np.abs(np.sin((v_ * 2.2 + .2 * np.sin(u_ * 6.28)) * np.pi))), 'foot.' + S, 'footwrap.' + S, nu=10, nv=3, closed=True, mat=dlea, thick=.005))
    # ---------------------------------------------------------------- staff
    cc, dd, pp, gg = b.hand_frame('R'); F = np.stack([dd, np.cross(gg, dd), gg], 1); W_ = lambda p_: cc + F @ (np.asarray(p_, float) * H); k = dict(bind='prop.R', held=True); s = .86 * H; ps = []; zt = .335; ab = lambda P: np.asarray(P, float) * H
    zz = np.linspace(-.50, zt, 12); PP = np.c_[.0060 * np.sin(zz * 17 + 1), .0065 * np.cos(zz * 13), zz]; PP[(np.abs(zz) < .09), :2] *= .15; rr = np.array([.0085, .0125, .0145, .0125, .0150, .0125, .0130, .0125, .0130, .0155, .0135, .0165]); ps.append(hard.bar(ab(PP), rr * H, name='haft', n=7, k=13, mat=wood, dens=1.1, **k)); hv = ps[0].hi; hv.V = hv.V + hv.N * (.0022 * noise(hv.V, .03, 3) + .0014 * noise(hv.V, .012, 7))[:, None]; hv._N = None
    ax = catmull(ab(PP), 120); axp = lambda z_: np.array([np.interp(z_ * H, ax[:, 2], ax[:, i]) for i in range(3)])
    for z0, z1, tn, rad, mm, tk in ((-.44, -.13, 2.2, .0165, wood, .0062), (.10, .33, 1.6, .0165, wood, .0060), (-.50, -.40, 5, .0140, cord, .0030), (-.33, -.27, 4, .0170, cord, .0032)): q_ = np.linspace(0, 1, int(tn * 6)); ps.append(hard.bar([axp(z0 + (z1 - z0) * x) + A(np.cos(x * tn * 6.283), np.sin(x * tn * 6.283), 0) * rad * H for x in q_], [tk * H], name='vine', n=4, k=int(tn * 5), mat=mm, dens=.8, **k))
    gr = hard.bar([axp(x) for x in np.linspace(-.075, .085, 5)], [.0150 * H], name='gripwrap', n=8, k=3, mat=dlea, **k); [gr.line([axp(z_ + a_ / 6.283 * .012) + A(np.cos(a_), np.sin(a_), 0) * .0152 * H for a_ in np.linspace(0, 6.283, 14)], .0040, -.0022) for z_ in np.arange(-.07, .078, .012)]; ps.append(gr); ps.append(am.lathe(ab([(.0005, -.575), (.0085, -.535), (.0135, -.500), (.0125, -.485), (.0165, -.480), (.0150, -.462)]), 'prop.R', 'ferrule', n=7, mat=horn, held=True))
    top = lambda P: [(x, z_ + zt) for x, z_ in P]; ps.append(am.lathe(ab(top([(.0140, -.045), (.0215, -.036), (.0190, -.022), (.0240, -.012), (.0205, .002)])), 'prop.R', 'collar', n=9, mat=horn, held=True))
    ps.append(am.lathe(ab(top([(.0200, 0), (.0290, .014), (.0265, .030), (.0305, .060), (.0385, .098), (.0480, .126), (.0525, .134)])), 'prop.R', 'censer', n=14, hi_n=72, mat=silver, held=True, dens=2.0)); rim = am.lathe(ab(top([(.0515, .130), (.0570, .134), (.0575, .146), (.0530, .150), (.0465, .149), (.0440, .138)])), 'prop.R', 'rim', n=14, hi_n=72, mat=horn, held=True, dens=1.3); rim.dots(np.array([[np.cos(a_) * .0575 * H, np.sin(a_) * .0575 * H, (zt + .140) * H] for a_ in np.arange(14) / 14 * 6.283]), .0052 * K, .003, silver); ps.append(rim)
    ps.append(am.lathe(ab(top([(.0470, .136), (.0380, .147), (.0220, .153), (.0010, .155)])), 'prop.R', 'coals', n=11, mat=em, held=True)); co = ps[-1].hi; co.V = co.V + co.N * (.008 * np.abs(noise(co.V, .022, 6)))[:, None]; co._N = None
    ps.append(am.lathe(ab(top([(.0125, .145), (.0135, .182), (.0190, .188), (.0190, .197), (.0135, .203), (.0170, .214), (.0150, .228), (.0215, .234), (.0205, .243), (.0125, .262), (.0008, .318)])), 'prop.R', 'finial', n=8, mat=bronze, held=True, dens=1.2))
    def branch(P, R, a_, nm='branch', kk=6): Q = [rot(Z, a_) @ A(x, 0, z_ + zt) * H for x, z_ in P]; return hard.bar(Q, np.array(R) * H, name=nm, n=6, k=kk, mat=horn, dens=1.0, **k)
    low = [(.012, .018), (.050, .006), (.092, .016), (.112, .056), (.102, .096), (.110, .122)]; up = [(.040, .108), (.070, .112), (.095, .140), (.098, .176), (.086, .212)]
    for i, (a_, q_) in enumerate(((90, 1.), (270, 1.), (0, .72), (180, .72))):
        ps.append(branch([(x * (q_ if x > .02 else 1), z_ * (.8 + .2 * q_)) for x, z_ in low], np.array([.015, .0135, .0115, .0095, .0060, .0006]) * (.75 + .25 * q_), a_)); ps.append(branch([(x * (.5 + .5 * q_) if x > .05 else x, z_ * (.88 + .12 * q_)) for x, z_ in up], np.array([.0125, .0105, .0085, .0060, .0006]) * (.75 + .25 * q_), a_ + 22, 'branch2', 5))
        for x, z_, ang, l in ((.070, .008, -70, .024), (.106, .040, -8, .024)): x *= q_; d = rot(Z, a_) @ A(np.cos(np.radians(ang)), 0, np.sin(np.radians(ang))); ps.append(hard.spike(rot(Z, a_) @ A(x, 0, z_ * (.8 + .2 * q_) + zt) * H, d, l * H, .0060 * H, name='thorn', n=4, k=1, mat=horn, **k))
    ps = [q_.xf(F, cc) for q_ in ps]; c.add(ps)
    # flames, amber drops, team cloth and feathers at the staff: own small chains
    r.chain('flame', 'prop.R', [W_((0, 0, zt + .145)), W_((0, 0, zt + .195)), W_((0, 0, zt + .270))], stiff=.42, radius=.01, gravity=-.25, collide=False); fw = lambda V: r.chain_weights(V, 'flame', .004); Tf = []
    for i in range(8): a_ = i * 2.4; rd = .036 - .010 * (i % 2); l = (.058, .092, .070, .105, .060, .085, .075, .066)[i]; q0 = A(np.cos(a_) * rd, np.sin(a_) * rd, zt + .142); sw_ = A(-np.sin(a_), np.cos(a_), 0) * .014 * (-1) ** i; Tf.append(hard.bar([W_(q0), W_(q0 * [1.12, 1.12, 1] + Z * l * .35 + sw_), W_(q0 * [.95, .95, 1] + Z * l * .7 - sw_ * .6), W_(q0 * [.75, .75, 1] + Z * l + sw_)], np.array([.010, .0125, .0070, .0006]) * H, 'x', n=4, k=4, flat=1.3, up=F @ A(np.cos(a_), np.sin(a_), 0), hi_n=10, mat=fl, cap=False))
    c.add(group('flames', Tf, fw, dens=.6, held=True))
    for nm, a_, ro, zo, l in (('dropA', 90, .098, .012, .060), ('dropB', 270, .098, .012, .075), ('dropC', 270, .062, .004, .048)):
        p0 = rot(Z, a_) @ A(ro, 0, zo + zt); q0, q1 = W_(p0), W_(p0 - Z * (l + .05)); r.chain(nm, 'prop.R', [q0, q1], stiff=.05, radius=.01, collide=False); dw = (lambda nm: (lambda V: r.chain_weights(V, nm, .002)))(nm); c.add(beadcord([q0, W_(p0 - Z * l * .5), W_(p0 - Z * l)], .0065 * K, gb, dw, .021 * K, nm + 'cord', k=2, n=4, held=True)); c.add(am.lathe(ab([(.0005, .030), (.0060, .027), (.0050, .022), (.0125, .010), (.0135, .000), (.0085, -.018), (.0006, -.036)]), dw, nm, n=6, c=W_(p0 - Z * (l + .022)), axis=gg, mat=amb, held=True, dens=1.2))
    r.chain('ribbon', 'prop.R', [W_((0, -.020, zt - .030)), W_((0, -.032, zt - .10)), W_((0, -.036, zt - .19))], stiff=.10, radius=.015, collide=False); rw = lambda V: r.chain_weights(V, 'ribbon', .01)
    for i, (sy, l) in enumerate(((0, .175), (.35, .135))): hem, us = cl.torn(2, .4, 3 + i); q0 = [W_((x + .004 * i, -.021 - .004 * i, zt - .026)) for x in (-.018, 0, .018)]; c.add(cl.panel(q0, -gg, rw, L=l * H, name=f'ribbon{i}', us=us, hem=hem, nv=3, n_folds=1.2, depth=.008, flare=.45 + sy, mat=team, out=-F[:, 1], seed=i, held=True))
    c.add(feather(W_((.014, -.026, zt - .040)), -gg + F[:, 0] * .25, -F[:, 1], .20 * K, .062 * K, wht, rw, 'stafffeather')); c.parts[-1].held = True; c.add(am.torus(W_((0, 0, zt - .032)), gg, .0205 * H, .0065 * H, 'prop.R', 'tie', cord, n=9, k=4, held=True))
    c.webp_q = dict(base=52, normal=28, orm=32); c.staff_top = W_((0, 0, zt + .165))
    # ---------------------------------------------------------------- nothing pokes through
    c.tuck('body', ['waistwrap', 'bracer*', 'wrist*', 'shinteam*', 'shinwrap*', 'footwrap*', 'armcloth'], .005); c.tuck('body', 'mantle', .012); c.tuck('body', 'mask', .006); c.tuck(['hideskirt', 'tabF'], 'belt', .004); c.tuck('hideskirt', 'tabF', .004); c.tuck(['pelt', 'capeteam'], 'mantle', .006); c.tuck('wrist*', 'bracer*', .003); c.tuck('shinwrap*', 'shinteam*', .003); return c, b

# ================================================================ animation
def clips(c):
    put, add = moves.put, moves.add
    st = dict(hips=(0, -.10, -.13), hipr=(2, 0, -12), spine=(2, 0, 3), chest=(2, 0, 4), head=(-4, 0, 3), footL=(.10, .13, 0), footR=(.12, -.15, 0), fpL=(0, 10), fpR=(0, 24), kneeL=(.40, 1), kneeR=(.55, 1), handR=(.12, .62, -.22), wdR=(.16, .16, 1), elR=(.9, -.3, -.5), handL=(.0, .5, -.5), wdL=(-.4, .5, .6), elL=(.9, -.2, -.5), second=(1,), grip2=(-.42,))
    free = dict(second=(0,)); D = 1.
    att = {0: st, .20: put(st, **free, hips=(-.02, -.16, -.12), hipr=(-6, 0, -26), spine=(-6, 0, -4), chest=(-9, 0, -8), handR=(.42, .16, .20), wdR=(.22, -.42, .90), elR=(.9, -.3, -.1), handL=(.05, .74, .02), wdL=(-.2, .5, .8), head=(0, 0, 14)), .31: put(st, **free, hips=(-.02, -.18, -.11), hipr=(-8, 0, -30), spine=(-7, 0, -5), chest=(-12, 0, -10), handR=(.44, .06, .28), wdR=(.24, -.55, .82), elR=(.9, -.3, 0), handL=(.02, .78, .08), wdL=(-.2, .5, .8), head=(2, 0, 18)),
           .40: put(st, **free, hips=(0, .08, -.19), hipr=(8, 0, 0), spine=(6, 0, 3), chest=(8, 0, 7), handR=(.06, .86, .02), wdR=(-.05, .78, .66), elR=(.9, 0, -.4), handL=(.46, .0, -.30), wdL=(0, .4, .8), footL=(.10, .32, 0), head=(-10, 0, -8)), .50: put(st, **free, hips=(0, .10, -.21), hipr=(11, 0, 4), spine=(8, 0, 4), chest=(10, 0, 9), handR=(.05, .86, -.06), wdR=(-.08, .86, .52), elR=(.9, 0, -.4), handL=(.50, -.08, -.34), wdL=(0, .4, .8), footL=(.10, .32, 0), head=(-14, 0, -10)), .72: put(st, second=(.5,), hips=(0, .0, -.15), handR=(.14, .70, -.18), wdR=(.05, .42, .9), footL=(.10, .22, .01)), 1.: st}
    # Q/W: crouches over the staff, then pulls the spirits up out of the ground with the left claw while the censer is swung overhead
    def cast(D=1.1): return {0: st, .22 * D: put(st, **free, hips=(0, -.08, -.25), hipr=(13, 0, -6), spine=(9, 0, 0), chest=(12, 0, -8), handR=(.20, .62, -.30), wdR=(.10, .45, .9), handL=(.16, .52, -.72), wdL=(-.5, .8, .1), elL=(1, -.2, .1), head=(6, 0, 8)), .34 * D: put(st, **free, hips=(0, -.08, -.27), hipr=(14, 0, -4), spine=(10, 0, 2), chest=(13, 0, -4), handR=(.24, .58, -.26), wdR=(.14, .30, .95), handL=(.12, .58, -.74), wdL=(-.5, .8, .1), elL=(1, -.2, .1), head=(4, 0, 6)),
        .54 * D: put(st, **free, hips=(0, -.02, -.02), hipr=(-10, 0, -10), spine=(-12, 0, -2), chest=(-15, 0, -6), handR=(.34, .34, .62), wdR=(.18, .05, 1), elR=(.9, -.1, .1), handL=(.52, .52, .42), wdL=(.1, .1, 1), elL=(.9, -.3, -.4), head=(-10, 0, 0)), .74 * D: put(st, **free, hips=(0, -.03, -.03), hipr=(-9, 0, -4), spine=(-10, 0, 2), chest=(-12, 0, 4), handR=(.26, .40, .64), wdR=(-.05, .12, 1), elR=(.9, -.1, .1), handL=(.60, .44, .46), wdL=(.2, 0, 1), elL=(.9, -.3, -.4), head=(-12, 0, 0)), D: st}
    # R, ash storm: staff sweeps a circle over the antlers, is raised in both hands and rammed into the ground; he stays low and lets it burn
    def ult(D=1.9):
        k = {0: st, .10 * D: put(st, **free, hips=(0, -.12, -.24), hipr=(12, 0, -20), spine=(8, 0, -4), chest=(10, 0, -14), handR=(.42, .22, -.30), wdR=(.75, -.10, .62), handL=(.34, .40, -.30), wdL=(-.2, .5, .7), head=(4, 0, 18))}
        for i, a in enumerate(np.linspace(-50, 310, 7)): t = np.radians(a); k[(.20 + .040 * i) * D] = put(st, **free, hips=(.03 * np.sin(t), -.05 + .03 * np.cos(t), -.08 + .06 * i / 6), hipr=(-4 + 4 * np.cos(t), -6 * np.sin(t), -8), spine=(-6, -3 * np.sin(t), 0), chest=(-10 + 4 * np.cos(t), -5 * np.sin(t), -8 * np.sin(t)), handR=(.26 - .16 * np.sin(t), .26 + .20 * np.cos(t), .70), wdR=(-.62 * np.sin(t), .62 * np.cos(t), .85), elR=(.9, -.1, .2), handL=(.62, .30, .30 + .15 * i / 6), wdL=(.1, .2, 1), elL=(.9, -.3, -.4), head=(-10, 0, 0))
        k[.50 * D] = put(st, hips=(0, -.04, .04), hipr=(-14, 0, -4), spine=(-13, 0, 0), chest=(-18, 0, 0), handR=(-.04, .34, .80), wdR=(.02, .06, 1), elR=(1, 0, .2), elL=(1, 0, .1), second=(1,), grip2=(-.30,), head=(-10, 0, 0)); k[.545 * D] = put(k[.50 * D], hips=(0, -.03, .06), handR=(-.04, .32, .86), chest=(-20, 0, 0))
        k[.62 * D] = put(st, hips=(0, -.04, -.36), hipr=(18, 0, 0), spine=(10, 0, 0), chest=(8, 0, 0), handR=(-.10, .72, -.20), wdR=(0, -.02, 1), elR=(1, 0, -.1), elL=(1, 0, -.1), second=(1,), grip2=(-.30,), footL=(.18, .24, 0), footR=(.20, -.22, 0), kneeL=(.7, 1), kneeR=(.8, 1), head=(-16, 0, 0)); k[.68 * D] = put(k[.62 * D], hips=(0, -.03, -.39), chest=(11, 0, 0), head=(-20, 0, 0)); k[.84 * D] = put(k[.62 * D], hips=(0, -.05, -.34), chest=(4, 0, 0), head=(-24, 0, 0)); k[D] = st; return k
    def ed(n, ch):
        if n == 'walk': m = len(ch['hips']); ch['second'][:] = 0; ch['handR'] = ch['handR'] * .5 + np.array((.26, .44, -.26)) * .5; ch['spine'][:, 0] -= 3; ch['head'][:, 0] -= 3
        return ch
    keep = dict(moves.ATTACK); moves.ATTACK['staff'] = lambda s_, d_: {t * d_: v for t, v in att.items()}
    try: cl_ = moves.make(c, 'staff', walk=4.0, attack=1.0, stance=st, heavy=.35, lean=7, custom=ed, death='front', idle_s=2.6)
    finally: moves.ATTACK.update(keep)
    S = anim.Solver(c); cl_['cast'] = S.solve(anim.track(cast(), 1.1, lag=dict(head=.03))); cl_['ult'] = S.solve(anim.track(ult(), 1.9, lag=dict(head=.03)))
    a = cl_['attack']; i = int(round(.4 * a.fps * 1.0)); j = c.rig.names.index('prop.R'); R, P = a.world[0][i, j], a.world[1][i, j]; c.meta['muzzle'] = (P + R @ (c.staff_top - c.rig.pos['prop.R'])).tolist(); return cl_

if __name__ == '__main__':
    kit_main(make, clips, team='#A3262B')
