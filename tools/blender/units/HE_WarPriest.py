"""HE_WarPriest, Tamrin Lichthammer: broad bearded war priest, square war hammer on the shoulder, glowing book that opens in cast and ult."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit.sdf import Field
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves, anim, mats as M
from kit.anim import track
from kit.main import kit_main

# ================================================================ ornaments (own drawings)
def turn(P, deg): a = np.radians(deg); c, s = np.cos(a), np.sin(a); return [(x * c - y * s, x * s + y * c) for x, y in P]
def disc(x, y, r, n=28): return [(x + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
def leafcross():
    "cross of four lobed leaves around a ring: the sign of the order"
    h = [(.040, .245), (.105, .330), (.265, .315), (.225, .430), (.375, .560), (.235, .600), (.245, .735), (.120, .745), (0, 1.0)]; leaf = h + [(-x, y) for x, y in h[::-1]][1:]
    rib = [emblem.taper([(0, .30), (0, .60), (0, .86)], [.013, .011, .002])] + [emblem.taper([(0, y), (sx * w * .55, y + .055), (sx * w, y + .085)], [.010, .007, .001]) for sx in (1, -1) for y, w in ((.36, .17), (.50, .23), (.63, .14))]
    ring = [(emblem.taper([(.165 * np.cos(t), .165 * np.sin(t)) for t in np.linspace(a, a + np.pi, 9)], [.036, .036], 24)) for a in (0, np.pi)]
    return emblem.Emblem([turn(leaf, a) for a in (0, 90, 180, 270)] + ring + [disc(0, 0, .062)], [turn(r, a) for a in (0, 90, 180, 270) for r in rib])
def buds():
    "four narrow buds with stalks, fill the diagonals of the leaf cross"
    q = [emblem.taper([(0, .30), (0, .46)], [.012, .012]), emblem.taper([(0, .44), (0, .56), (0, .78)], [.010, .062, .003])] + [emblem.taper([(0, .42), (sx * .07, .46), (sx * .095, .55)], [.012, .020, .002]) for sx in (1, -1)]
    return emblem.Emblem([turn(p, a) for a in (45, 135, 225, 315) for p in q])
def sprig():
    "embroidered sprig with two scrolls, for hems"
    P = [emblem.taper([(0, -.95), (0, -.2), (0, .25)], [.018, .040, .028]), emblem.taper([(0, .10), (0, .42), (0, 1.0)], [.030, .165, .003]), disc(0, .02, .075)]
    for s in (1, -1): P += [emblem.taper([(0, -.10), (s * .22, .06), (s * .33, .30), (s * .20, .50)], [.03, .085, .06, .004]), emblem.taper([(0, -.48), (s * .30, -.62), (s * .58, -.44), (s * .54, -.16), (s * .36, -.16), (s * .36, -.30)], [.02, .045, .050, .042, .032, .030], 36), emblem.taper([(s * .12, -.62), (s * .20, -.82), (s * .42, -.90)], [.02, .045, .004])]
    return emblem.Emblem(P)

def scales(c, size=.037):
    "rows of overlapping rounded steel scales, tips down"
    a, v = c.uv[:, 0] / size, c.uv[:, 1] / size * 1.45; r0 = np.floor(v) - 1; ph = lambda r: a + .5 * (r % 2); x0 = ph(r0); x0 = x0 - np.round(x0); y0 = v - r0; top = np.abs(x0) < .5 * np.sqrt(np.clip(1 - (y0 - 1) ** 2, 0, 1)); r = np.where(top, r0, r0 + 1); x = np.where(top, x0, 0); q = ph(r); i = np.round(q); x = q - i; y = v - r; rim = np.where(y > 1, .5 * np.sqrt(np.clip(1 - np.clip(y - 1, 0, 1) ** 2, 0, 1)) - np.abs(x), .5 - np.abs(x)); tone = np.sin(i * 12.9 + r * 78.2)
    k = M.steel(c, col='#6A6E75', rough=.40, light=(.80, .82, .85), dent=.4, dirt=.9, grad=.25); sh = np.where(top, 1., .42 + .58 * sstep(0, .55, np.hypot(np.abs(x) - .5, y - 1) - .42)); k['col'] = M.val(k['col'], (.62 + .42 * y / 2) * sh * (1 + .13 * tone)); e = sstep(.15, .05, rim) * top; k['col'] = M.mix(k['col'], A(.72, .74, .77), e * .45); k['h'] = k['h'] * .4 + .0034 * (y / 2) + .0012 * np.exp(-(x / .07) ** 2) - .0014 * sstep(.05, 0, rim); return k
# ================================================================ body, book, hammer
BODY = dict(sh=.158, ch=1.36, wa=1.42, arm=1.62, leg=1.55, hd=1.14, hand=1.36, foot=1.32, nk=1.75, hip=1.28, legsp=3.4, belly=.18, hu=6, aa=39, face=dict(jaw=1.18, brow=1.35, scowl=1.15, cheek=1.12, nose=1.12, chin=1.15, sock=1.05, eye=.92))
def make(draft=False):
    b = Body(1.90, 'human', **BODY)
    c = Character('HE_WarPriest', b, draft=draft, tex=2048, gradient=(.88, 1.06)); r = c.rig; H = b.H; J = b.J; k = H / 1.8; u = b.hs
    skin = c.mat('skin', col='#B98A6C', blush='#9E5442', dark='#4A2C22', rough=.60, marks=.6, crease=1.0); eye = c.mat('eye', iris='#5B6E78', white='#C2B8A6', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.50); teeth = c.mat('bone'); mouth = c.mat('skin', col='#6E4034'); lip = c.mat('skin', col='#9C6152', rough=.5); c.alias = {250: eye, 251: teeth, 252: mouth}
    steel = c.mat('steel', col='#838A93', rough=.36, dirt=.8, wear=1.1); rim = c.mat('steel', col='#A9AEB4', rough=.30, dent=.3, grad=.3); dsteel = c.mat('steel', col='#5F646B', rough=.42, dent=1.3, dirt=.8); hsteel = c.mat('steel', col='#62666C', rough=.44, dent=1.6, hammered=.5, dirt=.7, grad=.2)
    gold = c.mat('gold', col='#B58A45'); thread = c.mat('gold', col='#C29A55', rough=.55, metal=.45, scr=0.); mail = c.mat('mail', col='#6C7076'); scl = c.mat(scales)
    quilt = c.mat('quilt', team=1, size=.062, depth=.0045, stud='#C0984F', dirt=.5); team = c.mat('cloth', team=1, weave=.6); cream = c.mat('leather', col='#CDBE9E', light='#F0E6CE', rough=.74, oil=0.); pale = c.mat('cloth', col='#E6DECB', light=1.06, dirt=.4, weave=.6)
    lea = c.mat('leather', col='#4B3526'); dlea = c.mat('leather', col='#33261D'); sole = c.mat('leather', col='#241A14'); trouser = c.mat('cloth', col='#3A342F'); wood = c.mat('wood', col='#5A3B25'); hair = c.mat('hair', col='#33241A', light='#7A573A', size=.0050); cover = c.mat('leather', col='#3E2A1D', light='#8A6442', rough=.55, grain=1.6)
    LC, BU, SP = leafcross(), buds(), sprig()
    # ---- sculpture: bare head, mail sleeves, dark trousers
    fd = b.sculpt(h=.0058 if not draft else .009, hands=None, skin=skin, lip=lip); m = fd.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0026 if not draft else .004)]); z = m.V[:, 2]; nz = b.T(0, 0, .848)[2]; hz0 = b.h(0, 0, .0)[2] - .01
    m.at['mat'] = np.where((z < nz) | (z < hz0) & (np.hypot(m.V[:, 0], m.V[:, 1] - J['neck'][1]) > .46 * u) | (np.abs(m.V[:, 0]) > .52 * u), np.where(z > .47 * H, mail, trouser), m.at['mat']); b.limb_uv(m); p = Part('body', m, 'skin', tris=2700, dens=.85, keep='cull'); hz = b.h(0, 0, -.02)[2]; p.src = fd.mesh(); p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * u), 2.3)]; p.weight = lambda V: 1 + 2.2 * (V[:, 2] > hz); c.add(p)
    p.line([b.h(-.245, -.27, .63), b.h(-.215, -.33, .52), b.h(-.205, -.335, .40), b.h(-.225, -.29, .30)], .0055, -.0014, tint=(1.10, .74, .66), taper=True); p.line([b.h(.07, -.42, .70), b.h(.16, -.38, .715)], .004, -.001, tint=(.82, .74, .70), taper=True); p.line([b.h(-.17, -.38, .72), b.h(.04, -.42, .735)], .004, -.001, tint=(.82, .74, .70), taper=True)
    p.region(lambda P: np.clip(sstep(.36, .24, (P[:, 2] - b.h(0, 0, 0)[2]) / u + .55 * (P[:, 1] - b.h(0, -.35, 0)[1]) / u * 0) * (.75 + .25 * noise(P, .004)) * (P[:, 2] > b.h(0, 0, .02)[2]), 0, .49), None, tint=(.60, .56, .56))
    head_hair(c, b, hair, lea, gold)
    c.webp_q = dict(base=59, normal=42, orm=40)
    # ---- quilted surcoat with the leaf cross, leather sides
    top = c.add(ar.breastplate(b, quilt, z=(.840, .575), off=.018, keel=.006, waist=.004, thick=.007, nu=22, nv=8, name='surcoat')); ang = lambda P: np.degrees(np.abs(np.arctan2(P[:, 0], -(P[:, 1] - J['chest'][1]))))
    top.region(lambda P: ((ang(P) > 62) & (ang(P) < 118)).astype(float), dlea, h=-.002); top.region(lambda P: ((np.abs(ang(P) - 60) < 3.6) | (np.abs(ang(P) - 120) < 3.6)).astype(float), cream, h=.0024)
    zs = [b.T(0, 0, z_)[2] for z_ in (.765, .705, .645)]; top.region(lambda P: ((ang(P) > 64) & (ang(P) < 116) & (np.min([np.abs(P[:, 2] - z_) for z_ in zs], 0) < .015)).astype(float), lea, h=.0035); top.region(lambda P: ((np.abs(ang(P) - 78) < 4.2) & (np.min([np.abs(P[:, 2] - z_) for z_ in zs], 0) < .020)).astype(float), rim, h=.003)
    q0 = b.T(0, -.12, .724); top.emblem(LC, q0, X, Z, .172, h=.0030, mat=pale, n=FRONT, depth=.2, wear=.12); top.emblem(BU, q0, X, Z, .172, h=.0020, mat=thread, n=FRONT, depth=.2, wear=.1); q1 = b.T(0, .12, .735); top.emblem(LC, q1, -X, Z, .150, h=.0030, mat=pale, n=Y, depth=.2, wear=.12); top.emblem(BU, q1, -X, Z, .150, h=.002, mat=thread, n=Y, depth=.2, wear=.1)
    co = c.add(cl.cowl(b, {'chest': .7, 'neck': .3}, mat=quilt, r=(.060, .088), z=(.870, .834), rolls=1, depth=.002, nu=18, nv=3, off=.012, field=fd))
    for g_ in (co.hi,): g_.at['edge'] = np.where(g_.at['t'] > .4, 1., g_.at['edge'])
    co.trim(.014, .004, cream)
    # ---- scale skirt, tassets, tabards
    for n, y in (('tabF', -1), ('tabB', 1)): r.chain(n, 'hips', [(0, y * .150, .560 * H), (0, y * (.195 if y < 0 else .235), .42 * H), (0, y * (.215 if y < 0 else .27), .27 * H), (0, y * (.225 if y < 0 else .285), .10 * H)], stiff=.34, radius=.02)
    sw = lambda V: skirt_w(r, V, H)
    sk = c.add(cl.ring_skirt(b, sw, .565, .365, off=(.020, .056), th=(17, 343), n_folds=5, depth=.004, mat=scl, nu=22, nv=4, name='scales', thick=.007, hem=lambda e: 1 - .13 * np.sin(np.pi * np.clip(e, 0, 1)) ** .6)); sk.trim(.024, .0035, cream); sk.trim(.0024, -.0012, at=.018, line=False)
    for q in ar.tassets(b, lambda S: sw, steel, z=(.562, .455), th=(38, 118), off=(.040, .066), rows=2, thick=.007, trim=rim): c.add(q); q.studs(at=.016, pitch=.060, r=.0050, h=.0032, mat=rim)
    D = lambda t, y: unit(A(np.sin(t), y * np.cos(t), 0)); tops = lambda w, y, o: [b.f.rays(np.array([[0, 0, .556 * H]]), D(t, y)[None], 0, .45, first=False)[0] * D(t, y) + A(0, 0, .566 * H) + D(t, y) * o for t in np.linspace(-w, w, 9)]; us = np.array([0, .12, .32, .5, .68, .88, 1])
    for n, y, w, L, pt, o, mt, nv in (('tabF', -1, .62, .395, .150, .040, quilt, 8), ('tabF', -1, .36, .215, .240, .054, team, 5), ('tabB', 1, .74, .370, .120, .046, quilt, 8)):
        i = len(c.pick('tab*')); q = c.add(cl.panel(tops(w, y, o), unit(A(0, y * (.10 if y < 0 else .20), -1)), (lambda V, n=n: r.chain_weights(V, n, root_len=.05)), L=L * H, name=f'{n}{i}', us=us, nv=nv, n_folds=1.2, depth=.010, flare=.05, point=pt, mat=mt, out=[D(t, y) for t in np.linspace(-w, w, 9)], seed=4 + i, bulge=.010 if y < 0 else .034, dens=1.0, thick=.006)); q.trim(.023 if mt == quilt else .015, .0030, cream); q.trim(.0022, -.0012, at=.004, line=False)
        if mt == team: q.trim(.0030, .0012, thread, at=.021, line=False)
        e = q.S(np.array(.5), np.array(.80 if mt == quilt else .72)); X_ = X * (1 if y < 0 else -1); q.emblem(SP, e, X_, Z, .066 if mt == quilt else .058, h=.0018, mat=thread, n=A(0, y, 0), depth=.10, wear=.1)
        if y > 0: q.emblem(SP, q.S(np.array(.5), np.array(.36)), X_, Z, .066, h=.0018, mat=thread, n=A(0, y, 0), depth=.10, wear=.1)
    # ---- belt with the pointed steel plate
    bd = {'hips': .55, 'spine': .45}; c.add(ar.belt(b, lea, z=.592, w=.066, off=.030, thick=.010, studs=gold)); a_ = lambda e: np.abs(2 * e - 1)
    W = hard.Wrap(b.f, b.T(0, 0, .642), b.T(0, 0, .548), th=(-66, 66), off=.043, add=lambda e, v: .020 * np.exp(-(a_(e) / .16) ** 2) * np.sin(np.pi * np.clip(v, 0, 1)) + .004 * np.sin(np.pi * v), relax=5, first=False)
    bp = c.add(hard.plate(hard.edgecurve(W, lo=lambda e: .27 * np.minimum(1, a_(e) * 1.6), hi=lambda e: 1 - .27 * np.minimum(1, a_(e) * 1.6)), bd, 'beltplate', nu=10, nv=4, thick=.009, mat=steel)); bp.trim(.013, .0034, cream); [bp.line([W(np.array(e0), np.array(v0)) for e0, v0 in L_], .0042, -.0018) for L_ in (((.5, .14), (.36, .5), (.5, .86)), ((.5, .14), (.64, .5), (.5, .86)))]; bp.dots([W(np.array(e), np.array(.5)) for e in (.12, .25, .75, .88)], .0075, .005, gold)
    side_gear(c, b, bd, lea, dlea, gold, cream, pale)
    # ---- shoulders, arms, legs
    for S in 'LR':
        sx = ar.side(S); ps = pauldron(b, S, steel, rim, 1.0 if S == 'L' else .95); c.add(ps); cap = ps[0]; o = unit(A(.62 * sx, -.62, .62)); e = J['shoulder.' + S] + o * .11 * H; ux = unit(np.cross(Z, o)); cap.emblem(LC, e, ux, np.cross(o, ux), .046, h=-.0016, mat=None, n=o, depth=.12, wear=0.); cap.trim(.0026, .0010, gold, at=.0135, line=False)
        elbow(c, b, S, steel, rim, gold); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); dn = np.cross(d, fr)
        v = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.20, .84), off=.012, ridge=.008, flare=(.020, .004), front=ou, trim=rim, nu=12, nv=4, name='vambrace.' + S)); v.trim(.0024, .001, gold, at=.011, line=False); g = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.78, 1.10), off=.017, flare=(.0, .010), front=ou, trim=rim, nu=10, nv=2, name='cuff.' + S)); g.dots([g.W(np.array(e), np.array(.35)) for e in np.arange(0, 1, .125)], .0052, .0035, rim); c.add(hard.strap([v.W(np.array(e), np.array(.62), extra=.006) for e in np.linspace(0, 1, 12, endpoint=False)], 'fore.' + S, w=.022, thick=.005, name='armstrap.' + S, mat=lea, closed=True, n=9))
        c.add(ar.glove(b, S, lea, kind='grip' if S == 'R' else 'open', plate_mat=dsteel, tris=640 if S == 'R' else 700, h=.0028))
        c.add(ar.boot(b, S, dlea, sole, top=.085, tris=620, cuff=0, pointy=.35))
        c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, dsteel, v=(.44, .95), th=(-150, 150), off=.009, ridge=.006, flare=(.004, .010), trim=rim, nu=9, nv=3, name='cuisse.' + S)); gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, steel, v=(.10, .97), off=.010, ridge=.012, flare=(.010, .014), trim=rim, nu=12, nv=4, name='greave.' + S)); gr.trim(.0024, .001, gold, at=.011, line=False)
        for i, (v0, v1, of) in enumerate(((.10, .36, .024), (.27, .52, .018))): q = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, steel, v=(v0, v1), th=(-100, 100), off=of, ridge=.014, trim=rim, nu=8, nv=1, name=f'shinlame{i}.{S}')); q.V0 = 1; chevron(q, .034)
        knee(c, b, S, steel, rim, gold); sabaton(c, b, S, steel, dsteel, rim)
        for i, vv in enumerate((.66, .86)): c.add(hard.strap([gr.W(np.array(e), np.array(vv), extra=.007) for e in np.linspace(0, 1, 12, endpoint=False)], 'shin.' + S, w=.020, thick=.005, name=f'shinstrap{i}.{S}', mat=lea, closed=True, n=9))
    hammer(c, b, hsteel, rim, wood, lea, gold, LC, SP); book(c, b, cover, gold, dlea, LC, SP)
    c.tuck('body', ['surcoat', 'greave*', 'cuisse*', 'vambrace*', 'cowl', 'boot*']); c.tuck('body', ['pauldron*'], .014, .05); c.tuck('boot*', ['greave*', 'sab*'], .005); c.tuck('scales', 'tabB*', .006); c.tuck('cuisse*', 'scales', .010); c.tuck(['scales', 'surcoat'], ['belt', 'beltplate'], .006); c.tuck('surcoat', 'cowl', .008, .04); c.tuck('belt', 'beltplate', .006); c.tuck('greave*', 'shinlame*', .004)
    return c, b
def pauldron(b, S, mat, rim, size):
    """deep shoulder: domed cap with a standing collar toward the neck, a broken front edge, embossed rim, four lames"""
    H = b.H * size; J = b.J['shoulder.' + S]; sx = ar.side(S); pole = unit(A(.38 * sx, -.05, .92)); ex = unit(A(sx, 0, 0) - pole * (A(sx, 0, 0) @ pole)); ey = np.cross(pole, ex) * sx; ey = ey if ey[1] < 0 else -ey; F = np.stack([ex, ey, pole], 1); c0 = J + A(-.018 * sx, 0, -.004) * H; rr = A(.108, .106, .098) * H
    def S_(u, v):
        az = u * 2 * np.pi; ca, sa = np.cos(az), np.sin(az); pb = np.radians(.5 + (81 + 15 * ca - 4 * np.abs(sa)) * v); sq = 1 + .055 * np.cos(4 * az) * v ** 2      # slightly square plan, lower on the arm side
        q = np.stack([np.sin(pb) * ca * sq, np.sin(pb) * sa * sq, np.cos(pb)], -1); neck = np.exp(-((az - np.pi) / .85) ** 2); p = q * rr
        g = .010 * sstep(.86, 1, v) + .006 * np.exp(-((v - .84) / .03) ** 2) + .007 * np.exp(-(np.minimum(az, 2 * np.pi - az) / .13) ** 2) * np.sin(np.pi * v) ** .6 - .012 * neck * v; p = p + q * g[..., None]; p[..., 2] += (.034 * neck * sstep(.62, 1, v)); return c0 + p @ F.T
    bd = {'clav.' + S: .45, 'arm.' + S: .55}; cap = hard.plate(S_, bd, 'pauldron.' + S, nu=20, nv=7, closed=True, thick=.011, lip=.022, double=True, mat=mat, dens=1.3, out=lambda G: G - c0); cap.trim(.013, .0034, rim)
    cap.dots([S_(np.array(u), np.array(.74)) for u in np.arange(.03, 1, .1)], .0072, .0045, rim); cap.line([S_(np.array(u), np.array(.80)) for u in np.linspace(0, 1, 90)], .0045, -.0022); cap.line([S_(np.array(u), np.array(.36)) for u in np.linspace(0, 1, 60)], .0035, -.0014)
    ps = [cap]; L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); Wb = hard.Wrap(b.f, L(0), L(1.), th=(-132, 132), front=ou, off=0., relax=7)
    for i in range(4):
        t0 = .30 + .125 * i; t1 = t0 + .20; o0 = .046 - .0085 * i
        q = hard.plate(lambda u, v, t0=t0, t1=t1, o0=o0: Wb(u, t0 + (t1 - t0) * v * (1 - .18 * np.abs(2 * u - 1) ** 2), extra=o0 + .010 * v), {'arm.' + S: min(.74 + .1 * i, 1), 'clav.' + S: max(.26 - .1 * i, 0)}, f'lame{i}.{S}', nu=9, nv=1, thick=.008, lip=.010, double=True, mat=mat, dens=1.1); q.trim(.0085, .0026, rim); q.dots([Wb(np.array(e), np.array(t0 + (t1 - t0) * .62), extra=o0 + .006) for e in (.14, .86)], .0062, .004, rim); ps.append(q)
    return ps
def knee(c, b, S, mat, rim, gold):
    "peaked knee shield with a horizontal keel"
    L = b.limb('thigh.' + S, 'knee.' + S)[0]; G = b.limb('knee.' + S, 'ankle.' + S)[0]; W = hard.Wrap(b.f, L(.80), G(.24), th=(-104, 104), off=.024, relax=6, add=lambda e, v: (.030 * np.exp(-((v - .50) / .20) ** 2) + .012 * np.exp(-(np.abs(2 * e - 1) / .13) ** 2)) * np.cos((e - .5) * np.pi * .8)); a = lambda e: np.minimum(np.abs(2 * e - 1) * 1.15, 1)
    q = c.add(hard.plate(hard.edgecurve(W, lo=lambda e: .24 * a(e), hi=lambda e: 1 - .30 * a(e)), {'thigh.' + S: .40, 'shin.' + S: .60}, 'kneecop.' + S, nu=10, nv=6, thick=.009, lip=.012, double=True, mat=mat, dens=1.1)); q.trim(.011, .003, rim); q.trim(.0024, .001, gold, at=.016, line=False); q.dots([W(np.array(e), np.array(.5)) for e in (.14, .26, .74, .86)], .0072, .0045, rim)
def elbow(c, b, S, mat, rim, gold):
    L = b.limb('shoulder.' + S, 'elbow.' + S)[0]; G, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); W = hard.Wrap(b.f, L(.74), G(.30), th=(-112, 112), front=unit(Y + .55 * ou), off=.020, relax=6, add=lambda e, v: (.026 * np.exp(-((v - .5) / .20) ** 2) + .012 * np.exp(-(np.abs(2 * e - 1) / .15) ** 2)) * np.cos((e - .5) * np.pi * .8)); a = lambda e: np.minimum(np.abs(2 * e - 1) * 1.15, 1)
    q = c.add(hard.plate(hard.edgecurve(W, lo=lambda e: .27 * a(e), hi=lambda e: 1 - .27 * a(e)), {'arm.' + S: .5, 'fore.' + S: .5}, 'elbowcop.' + S, nu=10, nv=4, thick=.008, lip=.010, double=True, mat=mat)); q.trim(.009, .0028, rim); q.dots([W(np.array(e), np.array(.5)) for e in (.2, .8)], .0068, .0045, rim)
def sabaton(c, b, S, mat, dark, rim):
    "five articulated plates over the boot, the last one closes the toe"
    H = b.H * b.p['foot']; sx = ar.side(S); an = b.J['ankle.' + S]; t = unit(A(.22 * sx, -1, 0)); o = np.cross(t, Z); O = A(an[0], an[1], 0); X_ = [-.02, .02, .055, .085, .108, .124, .138, .142]; wd = lambda x: np.interp(x, X_, [.024, .0235, .0275, .0290, .0255, .0185, .0080, .002]) * H; ht = lambda x: np.interp(x, X_, [.078, .068, .056, .0455, .0385, .0320, .0170, .008]) * H
    for i, (x0, x1) in enumerate(((.004, .036), (.028, .060), (.052, .083), (.075, .104), (.095, .1415))):
        def S_(u, v, x0=x0, x1=x1, i=i):
            a = np.pi * (.03 + .94 * u); x = x0 + (x1 - x0) * v - .010 * np.cos(a) ** 2 * (i < 4); e = .0070 - .0035 * v + (.0055 * np.exp(-((v - 1) / .22) ** 2) if i < 4 else 0); ca, sa = np.cos(a), np.sin(a); w, h = wd(x) + e, ht(x) + e; return O + t * (x * H)[..., None] + o * (np.sign(ca) * np.abs(ca) ** .75 * w)[..., None] + Z * (.010 * b.H + (h - .010 * b.H) * np.abs(sa) ** .85 + .004 * np.exp(-(ca / .16) ** 2))[..., None]
        q = c.add(hard.plate(S_, ('toe.' if i > 2 else 'foot.') + S, f'sab{i}.{S}', nu=8, nv=1 if i < 4 else 4, thick=.006, lip=.006, mat=mat if i % 2 == 0 else dark, out=lambda G: G - (O + t * .06 * H))); q.trim(.006, .002, rim)
def chevron(q, d):
    "pulls the lower border of a shin plate down to a point in front"
    for m in (q.hi, q.lo):
        t = m.at['t'] if 't' in m.at else 0; x = m.V[:, 0]; c = (x.max() + x.min()) / 2; w = np.clip(1 - np.abs(x - c) / ((x.max() - x.min()) / 2), 0, 1) * (m.V[:, 1] < m.V[:, 1].mean() + .02); m.V = m.V - Z * (d * (w - .25) * np.clip(.4 + .6 * t, 0, 1))[:, None]; m._N = None
def skirt_w(r, V, H):
    t = .94 * sstep(.560 * H, .45 * H, V[:, 2]); s = sstep(-.10, .10, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}

def head_hair(c, b, hair, tie, gold):
    "hair combed back into a tied tail, dense full beard, brows"
    u = b.hs; r = c.rig; h = b.h; K = h(0, .47, .60)
    cap = ar.hair_cap(b, hair, front=.835, sides=.56, back=.20, thick=.026, spikyness=.010, tris=420); q = cap.hi.V - K; ax = unit(K - h(0, .02, .60)); F = frame(ax, X); a = np.arctan2(q @ F[:, 1], q @ F[:, 0]); d = np.linalg.norm(q, axis=1); cap.hi.at['uv'] = np.stack([a * .26 * u, d], 1); c.add(cap)
    for i in range(15): t = np.radians(-84 + 12 * i); s = [h(.33 * np.sin(t), -.345 * np.cos(t) + .01, .80 - .12 * abs(np.sin(t))), h(.27 * np.sin(t), -.02, .985 - .22 * np.sin(t) ** 2), h(.16 * np.sin(t), .33, .86 - .10 * np.sin(t) ** 2)]; cap.line(s, .0055, -.0022, taper=True, tint=(.66, .62, .60))
    r.chain('tail', 'head', [K, K + A(0, .055, -.030), K + A(0, .075, -.115)], stiff=.6, radius=.015, collide=False); tw = lambda V: r.chain_weights(V, 'tail', .02)
    c.add(hard.bar([K + A(0, -.022, .006), K + A(0, .012, .0), K + A(0, .034, -.010)], np.array([.150, .125, .105]) * u, 'head', 'tailbase', n=9, k=2, mat=hair)); c.add(am.torus(K + A(0, .026, -.006), unit(A(0, 1, -.35)), .100 * u, .030 * u, 'head', 'tie', tie, n=10, k=5))
    for i, (x, l) in enumerate(((0, 1.), (-.045, .86), (.045, .90), (0, .78))): y = .028 if i != 3 else .012; c.add(ar.lock([K + A(x * u * .8, .022, -.008), K + A(x * u * 1.7, .062 * l + y * .5, -.030 * l), K + A(x * u * 2.0, .078 * l + y * .3, -.085 * l), K + A(x * u, .068 * l, -.150 * l)], np.array([.060, .085, .070, .006]) * u, tw, hair, f'tailock{i}', flat=1.25, n=6, k=4, up=Y))
    # beard as one sculpted mass that lies on the jaw, mouth left free
    w = ar.Helm(b, h=.0030); g = w.f; mm = lambda P, rr, kk=.05, **o: w.mus(P, rr, k=kk, **o); both = lambda P: ([(-x, y, z) for x, y, z in P])
    w.ell((0, -.31, .045), (.215, .165, .155), k=.05, mat=1); w.ell((0, -.455, -.140), (.185, .135, .215), k=.10, mat=1)
    for f_ in (lambda P: P, both): mm(f_([(.318, -.015, .47), (.300, -.060, .30), (.235, -.180, .135), (.10, -.315, .045)]), [.040, .074, .108, .112], .07, mat=1); mm(f_([(.205, -.275, .205), (.150, -.355, .130), (.05, -.40, .07)]), [.040, .055, .06], .07, mat=1); mm(f_([(.012, -.482, .283), (.068, -.468, .262), (.128, -.392, .190), (.155, -.355, .085)]), [.030, .050, .048, .032], .015, mat=1)
    mm([(0, -.425, .145), (0, -.425, .06)], [.032, .05], .03, mat=1); w.ell((0, -.475, .200), (.090, .070, .034), k=.02, mode='sub', mat=None)
    kd = lambda P: -.0002 + .0046 * noise(np.stack([P[..., 0] / .0085, P[..., 1] / .0085, P[..., 2] / .075], -1), 1.) + .0024 * noise(np.stack([P[..., 0] / .020, P[..., 1] / .020, P[..., 2] / .13], -1), 1., 3); g.displace(lambda P: kd(P)); m = g.mesh(it=1); o = h(0, -.08, .1); m.set(uv=np.stack([np.arctan2(m.V[:, 0] - o[0], -(m.V[:, 1] - o[1])) * .27 * u, -m.V[:, 2]], 1), edge=1.); m.at['t'] = np.clip((h(0, 0, .45)[2] - m.V[:, 2]) / (.7 * u), 0, 1); c.add(Part('beard', m, 'head', tris=760, mat=hair, dens=1.7))
    rg = np.random.default_rng(4)
    for i in range(9): x = (i - 4) / 4; ln = (.27 - .12 * x * x) * rg.uniform(.85, 1.15); z0 = -.13 + .15 * x * x; c.add(ar.lock([h(x * .165, -.490 + .13 * x * x, z0 + .10), h(x * .180, -.590 + .13 * x * x, z0 - .02), h(x * .140, -.625 + .12 * x * x, z0 - ln * .7), h(x * .075, -.615 + .09 * x * x, z0 - ln)], np.array([.034, .056, .042, .004]) * u, 'head', hair, f'tuft{i}', flat=1.35, n=5, k=3, up=FRONT))
    for s in (1, -1): c.add(ar.lock([h(s * .026, -.436, .545), h(s * .085, -.450, .572), h(s * .165, -.408, .606), h(s * .238, -.305, .585)], np.array([.015, .024, .020, .004]) * u, 'head', hair, f'brow{s}', flat=1.3, n=5, k=4, up=FRONT))

def side_gear(c, b, bd, lea, dlea, gold, cream, pale):
    "pouch, scroll case and keys on the belt behind the hips"
    H = b.H; k = H / 1.8
    for S, a in (('L', 138), ('R', -138)):
        t = np.radians(a); d = A(np.sin(t), -np.cos(t), 0); rr = b.f.rays(np.array([[0, 0, .56 * H]]), d[None], 0, .45, first=False)[0]; o = np.cross(Z, d); p = A(0, 0, .535 * H) + d * (rr + .092 * k); R = np.stack([o, d, Z], 1)
        if S == 'L':
            f = Field([-.09, -.07, -.10], [.09, .07, .10], .0032); f.box((0, 0, -.008), (.050, .026, .054), r=.020, k=0, mat=1); f.box((0, .010, .022), (.055, .026, .032), r=.014, k=.002, mat=2); f.cone((0, .034, -.004), (0, .042, -.004), .010, .008, k=.001, mat=3); m = f.mesh(); m.at['mat'] = np.array([lea, lea, dlea, gold])[m.at['mat']]; c.add(Part('pouch', m.xf(R * k, p), 'hips', tris=260))
        else:
            q = p + Z * .01; c.add(am.lathe([(.020 * k, -.095 * k), (.027 * k, -.088 * k), (.024 * k, -.060 * k), (.024 * k, .060 * k), (.027 * k, .088 * k), (.020 * k, .095 * k)], 'hips', 'scroll', n=9, axis=unit(o + Z * .35), c=q, mat=lea)); [c.add(am.torus(q + unit(o + Z * .35) * s * .052 * k, unit(o + Z * .35), .026 * k, .0055 * k, 'hips', f'scrollring{s}', gold, n=9, k=4)) for s in (1, -1)]

def hammer(c, b, st, rim, wood, lea, gold, LC, SP):
    "square headed war hammer: block with chamfered striking caps, middle band, langets"
    k = b.H / 1.8; zh = .68 * k; bind = 'prop.R'; ps = ar.haft(.25 * k, .62 * k, .0205 * k, wood, bind, wrap_mat=lea, wrap=(-.12 * k, .13 * k), n=9); s = 1.0 * k
    f = Field(A(-.22, -.16, -.16) * s, A(.22, .16, .16) * s, .0034); X0 = .178 * s
    f.box((0, 0, 0), A(.150, .088, .084) * s, r=.006, k=0, mat=1); [f.box((x * .126 * s, 0, 0), A(.052, .108, .103) * s, r=.004, k=.001, mat=2) for x in (1, -1)]; f.box((0, 0, 0), A(.030, .099, .095) * s, r=.005, k=.001, mat=3)
    for x in (1, -1):
        for y in (1, -1):
            f.cut(A(X0, .108 * s * y, 0) * [x, 1, 1] - unit(A(x, y, 0)) * .016 * s, unit(A(x, y, 0)), k=.001); f.cut(A(X0 * x, 0, .103 * s * y) - unit(A(x, 0, y)) * .016 * s, unit(A(x, 0, y)), k=.001); f.cut(A(0, .108 * s * x, .103 * s * y) - unit(A(0, x, y)) * .016 * s, unit(A(0, x, y)), k=.001)
    m = f.mesh(); m.at['mat'] = np.array([st, st, st, rim])[m.at['mat']]; hd = Part('hammerhead', m, bind, tris=900, held=True, dens=1.25)
    for y in (1, -1): hd.emblem(SP, (0, y * .1 * s, 0), X * -y, Z, .070 * s, h=.0022, mat=gold, n=Y * y, depth=.04, wear=.15)
    for x in (1, -1):
        hd.emblem(LC, (x * X0, 0, 0), Y * x, Z, .078 * s, h=-.0030, n=X * x, depth=.02, wear=0.)
        for y in (1, -1): hd.line([(x * .080 * s, y * .108 * s, -.09 * s), (x * .080 * s, y * .108 * s, .09 * s)], .004, -.002); hd.line([(x * .158 * s, y * .108 * s, -.08 * s), (x * .158 * s, y * .108 * s, .08 * s)], .0035, -.0018); hd.dots([(x * .118 * s, y * .108 * s, q * .066 * s) for q in (1, -1)], .0085 * s, .005, rim); hd.dots([(x * .118 * s, y * .070 * s, .103 * s)], .0085 * s, .005, rim)
        hd.line([(x * .158 * s, -.08 * s, .103 * s), (x * .158 * s, .08 * s, .103 * s)], .0035, -.0018); hd.line([(x * .080 * s, -.08 * s, .103 * s), (x * .080 * s, .08 * s, .103 * s)], .004, -.002)
    hd.xf(None, A(0, 0, zh)); K = dict(held=True); ps.append(hd)
    ps.append(am.lathe([(.024 * s, 0), (.030 * s, .010 * s), (.020 * s, .026 * s), (.004 * s, .034 * s)], bind, 'pin', n=9, c=(0, 0, zh + .090 * s), mat=gold, **K)); ps.append(am.lathe([(.024 * s, -.050 * s), (.034 * s, -.036 * s), (.030 * s, -.008 * s), (.044 * s, .004 * s)], bind, 'socket', n=10, c=(0, 0, zh - .088 * s), mat=rim, **K))
    ps.append(am.lathe([(.006 * s, -.052 * s), (.024 * s, -.040 * s), (.034 * s, -.018 * s), (.026 * s, .004 * s), (.022 * s, .012 * s)], bind, 'pommel', n=9, c=(0, 0, -.25 * k), mat=rim, **K)); [ps.append(am.lathe([(.0215 * s, -.012 * s), (.028 * s, -.007 * s), (.028 * s, .007 * s), (.0215 * s, .012 * s)], bind, f'ring{i}', n=9, c=(0, 0, q * k), mat=rim, **K)) for i, q in enumerate((-.128, .138))]
    c.add(ar.in_hand(b, 'R', ps))

BW, BH, BT = .285, .365, .098          # book: width, height, thickness
def book_frame(b):
    "x' toward the spine, y' up along the spine, z' from the palm to the body; origin = middle of the cover on the hand"
    o, d, p, g = b.hand_frame('L'); u = b.H * b.p['hand']; q = np.radians(15); x = d * np.cos(q) + p * np.sin(q); return np.stack([x, g, np.cross(x, g)], 1) if np.cross(x, g) @ p > 0 else np.stack([x, g, -np.cross(x, g)], 1), o - p * .0088 * u + x * .035 + g * .085
def book(c, b, cover, gold, dlea, LC, SP):
    "iron bound book in two halves; the half away from the hand turns on bone bookB"
    R, t = book_frame(b); r = c.rig; W, Hh, T = BW, BH, BT; hx = A(W / 2, 0, T / 2); c.hinge = t + R @ hx; r.add('bookB', 'prop.L', c.hinge, rad=0); c.R_book = R
    def pages(q, half=0):
        "cut edges glow warm, the open page shows written lines with a gilded leaf cross"
        P = (q.P - t) @ R; N = q.N @ R; n = len(P); face = sstep(.5, .8, np.abs(N[:, 2])); ln = .5 + .5 * np.sin(P[:, 2] / .0030 * 2 * np.pi + .8 * noise(P, .05)); z_ = P[:, 1]; x = P[:, 0]
        ed = M.mix(np.broadcast_to(M.C('#7A3E12'), P.shape), M.C('#D08A3C'), ln); em = M.val(M.mix(np.broadcast_to(M.C('#F47A14'), P.shape), M.C('#FFC05A'), ln), 1.25 * (.62 + .38 * ln) * (.75 + .25 * sstep(-.15, .15, z_)))
        rows = np.abs((z_ / .0145) - np.round(z_ / .0145)); mar = (np.abs(x) < W / 2 - .040) & (np.abs(z_) < Hh / 2 - .045); word = noise(np.c_[x / .010, np.round(z_ / .0145) * 7.3, z_ * 0], 1.) > -.55; ink = ((rows < .20) & mar & word).astype(float); s = LC((x + .0) / .062, (z_ - .05) / .062); ink = np.where(s > -.12, 0, ink); g = sstep(-.02, .03, s); fr = sstep(.0035, .002, np.minimum(np.abs(np.abs(x) - (W / 2 - .030)), np.abs(np.abs(z_) - (Hh / 2 - .035)))) * (np.abs(x) < W / 2 - .026) * (np.abs(z_) < Hh / 2 - .031); g = np.maximum(g, fr)
        pc = M.mix(M.mix(np.broadcast_to(M.C('#C9A566'), P.shape), M.C('#5A3418'), ink * .8), M.C('#E0A03C'), g); pe = M.mix(M.val(np.broadcast_to(M.C('#FFB850'), P.shape), .42 + .35 * sstep(-W / 2, W / 2, x)), M.C('#FFE6A8'), g) * (1 - .75 * ink)[:, None]
        return dict(col=M.mix(ed, pc, face), rough=np.full(n, .8), metal=np.zeros(n), h=.0007 * ln * (1 - face), emis=M.mix(em, pe, face))
    pg = c.mat(pages); rect = lambda w, h, x0=0: [(x0 - w / 2, -h / 2), (x0 + w / 2, -h / 2), (x0 + w / 2, h / 2), (x0 - w / 2, h / 2)]; ct = .013; pt = T / 2 - ct
    K = dict(held=True, step=.0045, lo_step=.3, lo_inner=1., simp=.001)
    for half, bone, z0, s in ((0, 'prop.L', 0, 1), (1, 'bookB', T, -1)):
        cv = hard.slab(rect(W, Hh), bone, f'cover{half}', thick=ct, bevel=.004, edge=.0045, mat=cover, share=False, warp=lambda q, z0=z0, s=s: q + A(0, 0, z0 + s * ct / 2), dens=1.25, **K); zf = z0; n = A(0, 0, -s)
        cv.trim(.0030, -.0015, at=.020, line=False); cv.trim(.0022, .0014, gold, at=.026, line=False); cv.emblem(LC, (0, 0, zf), X * (1 if s < 0 else -1), Y, .088, h=.0034, mat=gold, n=n, depth=.008, wear=.2); [cv.emblem(SP, (0, y * .128, zf), X * y * (1 if s < 0 else -1), Y * y, .032, h=.002, mat=gold, n=n, depth=.008, wear=.25) for y in (1, -1)]
        pp = hard.slab(rect(W - .016, Hh - .026, .006), bone, f'pages{half}', thick=pt, bevel=.003, edge=pt / 2 - .001, mat=pg, share=False, warp=lambda q, z0=z0, s=s: q + A(0, 0, z0 + s * (ct + pt / 2)), dens=1.25, **K); parts = [cv, pp]
        for y in (1, -1):      # iron corners at the fore edge and flat ones at the spine
            for x, l in ((-1, .062), (1, .050)): P = np.array([(x * W / 2, y * Hh / 2), (x * (W / 2 - l), y * Hh / 2), (x * (W / 2 - l * .62), y * (Hh / 2 - l * .30)), (x * (W / 2 - l * .30), y * (Hh / 2 - l * .62)), (x * W / 2, y * (Hh / 2 - l))]) * 1.022; q = hard.slab(P, bone, f'corner{half}{x}{y}', thick=ct + .009, bevel=.004, edge=ct / 2 + .001, mat=gold, warp=lambda q, z0=z0, s=s: q + A(0, 0, z0 + s * ct / 2), **{**K, "lo_step": .068}); q.dots([(x * (W / 2 - .017), y * (Hh / 2 - .017), zf - s * .0045)], .0055, .003, gold); parts.append(q)
        for q in parts: q.xf(R, t); c.add(q)
    sp = hard.bar([hx + A(0, -Hh / 2, 0), hx, hx + A(0, Hh / 2, 0)], [T / 2 + .001] * 3, 'prop.L', 'spine', n=10, k=2, mat=cover, held=True, flat=1.)
    for y in (-.13, -.045, .045, .13): sp.line([hx + A(np.cos(a) * T / 2, y, np.sin(a) * T / 2) for a in np.linspace(0, 2 * np.pi, 40)], .012, .0040, gold)
    c.add(sp.xf(R, t))
    for y in (1, -1): q = hard.slab([(-.013, -T / 2 - .004), (.013, -T / 2 - .004), (.013, T / 2 + .004), (-.013, T / 2 + .004)], 'bookB', f'clasp{y}', thick=.007, bevel=.002, edge=.0025, mat=dlea, warp=lambda q, y=y: np.c_[-W / 2 - .006 + q[:, 2], q[:, 0] + y * .095, q[:, 1] + T / 2], **{**K, "lo_step": .11}); q.dots([(-W / 2 - .010, y * .095, .010)], .010, .004, gold); c.add(q.xf(R, t))

# ================================================================ clips
CARRY = dict(handL=(-.06, .50, -.50), wdL=(.02, .10, 1), elL=(.9, -.25, -.6))
ST = dict(hips=(0, -.02, -.055), hipr=(3, 0, -14), spine=(2, 0, 3), chest=(2, 0, 5), footL=(.08, .17, 0), footR=(.11, -.17, 0), fpL=(0, 10), fpR=(0, 28), kneeR=(.5, 1), kneeL=(.2, 1), handR=(.13, .38, .13), wdR=(.04, -.76, .64), elR=(.8, .2, -.8), head=(-2, 0, 5), **CARRY)
moves.STANCE['hammer_book'] = ST
moves.RUNPOSE['hammer_book'] = (((.14, .38, .13), (.01, .04, .03), (.05, -.74, .66), (.02, .05, .04)), ((-.04, .50, -.48), (.02, .05, .03), (.02, .12, 1), (0, .04, 0)))
class Aim:
    "keys with hammer and book given in world space (x = the figure's left, -y = front, z = up, metres) instead of chest space"
    def __init__(s, c): s.s = anim.Solver(c); s.r, s.b, s.R = c.rig, c.body, c.R_book; J = s.b.J; s.arm = np.linalg.norm(J['shoulder.L'] - J['elbow.L']) + np.linalg.norm(J['elbow.L'] - J['wrist.L']); s.leg = np.linalg.norm(J['thigh.L'] - J['knee.L']) + np.linalg.norm(J['knee.L'] - J['ankle.L'])
    def chest(s, p):
        r = s.r; g = lambda n: np.asarray(p.get(n, (0, 0, 0)), float); h = g('hips'); W = euler(*g('hipr')); P = r.pos['hips'] + A(h[0], -h[1], h[2]) * s.leg
        for a, n in (('hips', 'spine'), ('spine', 'chest')): P = P + W @ (r.pos[n] - r.pos[a]); W = W @ euler(*g(n))
        return W, P
    def __call__(s, st, R=None, dR=None, L=None, dL=None, page=None, **d):
        p = {**st, **d}; W, P = s.chest(p)
        for S, g, w in (('R', R, dR), ('L', L, dL)):
            C = W @ s.s.arm_axes(S)
            if g is not None: p['hand' + S] = tuple(C.T @ (A(*g) - P - W @ (s.r.pos['arm.' + S] - s.r.pos['chest'])) / s.arm)
            if w is not None: p['wd' + S] = tuple(C.T @ unit(A(*w)))
        p['prL'] = (0,)
        if page is not None:      # wrist bend that turns the open page toward the wanted direction
            best = -9
            for a in range(-90, 91, 6):
                W_, _ = s.s.pose({k: np.array([np.atleast_1d(np.asarray({**anim.DEF, **p, 'prL': (a,)}[k], float))]) for k in anim.DEF}, 0); q = (W_['prop.L'] @ s.R[:, 2]) @ unit(A(*page)) - abs(a) * .0008
                if q > best: best, k_ = q, a
            p['prL'] = (k_,)
        return p
def clips(c):
    from scipy.spatial.transform import Rotation as Ro
    R = c.R_book; g = R[:, 1]; sg = 1 if (rot(g, 90) @ -R[:, 0]) @ R[:, 2] > 0 else -1; k = Aim(c); UP = (0, .30, .95); bL = dict(L=(.26, -.42, 1.12), dL=(0, .05, 1)); st0 = {**ST, 'prL': (0,), 'bopen': (0,)}
    def attack(st, D):
        lo = dict(footL=(.08, .37, 0), elR=(.9, 0, -.1)); return {0: st0,
        .15 * D: k(st, R=(-.44, -.12, 1.62), dR=(.02, .72, .70), hips=(-.03, -.06, -.10), hipr=(3, 2, -26), spine=(-2, 0, -5), chest=(-4, -3, -9), elR=(.9, .1, -.3), head=(0, 0, 14), **bL),
        .30 * D: k(st, R=(-.36, .14, 1.92), dR=(.16, .92, .22), hips=(-.03, -.09, -.02), hipr=(-7, 2, -34), spine=(-9, 0, -7), chest=(-13, -4, -13), elR=(.9, -.1, .5), clavR=(0, -12, 0), head=(3, 0, 20), L=(.20, -.44, 1.28), dL=(0, .1, 1)),
        .355 * D: k(st, R=(-.30, -.32, 1.96), dR=(.05, .15, 1), hips=(0, .05, -.05), hipr=(3, 0, -14), spine=(0, 0, 0), chest=(-2, 0, -2), elR=(.9, 0, .4), footL=(.08, .33, .05), head=(-4, 0, 6), L=(.26, -.40, 1.22), dL=(0, .1, 1)),
        .40 * D: k(st, R=(-.16, -.80, 1.14), dR=(.08, -.97, -.16), hips=(.02, .14, -.17), hipr=(16, 0, 6), spine=(13, 0, 5), chest=(14, 0, 10), head=(-14, 0, -8), L=(.40, -.40, 1.04), dL=(.1, -.1, 1), **lo),
        .47 * D: k(st, R=(-.04, -.72, .80), dR=(.24, -.88, -.44), hips=(.03, .15, -.24), hipr=(23, 0, 12), spine=(17, 0, 7), chest=(18, 0, 14), head=(-20, 0, -13), L=(.46, -.36, .96), dL=(.15, -.15, 1), **lo),
        .57 * D: k(st, R=(-.02, -.69, .77), dR=(.28, -.87, -.42), hips=(.03, .14, -.25), hipr=(23, 0, 13), spine=(17, 0, 7), chest=(18, 0, 15), head=(-20, 0, -13), L=(.46, -.35, .95), dL=(.15, -.15, 1), **lo),
        .77 * D: k(st, R=(-.36, -.56, 1.20), dR=(-.04, -.50, .88), hips=(.01, .06, -.12), hipr=(8, 0, -2), spine=(6, 0, 4), chest=(6, 0, 6), elR=(.9, .1, -.5), footL=(.08, .26, .02), head=(-8, 0, 0), L=(.30, -.42, 1.06), dL=(.05, 0, 1)), D: st0}
    def cast(st, D):
        up = dict(elL=(.5, .1, -1), footL=(.08, .22, 0), dL=(.98, .15, .05), page=UP); return {0: st0,
        .22 * D: k(st, L=(.24, -.50, .98), dL=(.72, -.1, .65), hips=(0, -.03, -.12), hipr=(9, 0, -8), spine=(6, 0, 0), chest=(9, 0, -6), elL=(.6, -.1, -.9), head=(12, 0, 4), bopen=(8,)),
        .48 * D: k(st, L=(.66, -.34, 1.62), hips=(0, .05, -.01), hipr=(-3, 0, -2), spine=(-6, 0, 2), chest=(-10, 0, 6), clavL=(0, -8, 0), R=(-.52, -.26, 1.40), dR=(-.30, .55, .78), head=(-10, 0, -4), bopen=(150,), **up),
        .72 * D: k(st, L=(.66, -.36, 1.58), hips=(0, .05, -.02), hipr=(-2, 0, -2), spine=(-5, 0, 2), chest=(-9, 0, 6), clavL=(0, -8, 0), R=(-.52, -.28, 1.39), dR=(-.28, .55, .78), head=(-8, 0, -4), bopen=(158,), **up), D: st0}
    def ult(st, D):
        lo = dict(hips=(0, .16, -.38), hipr=(26, 0, 2), spine=(16, 0, 2), chest=(17, 0, 4), elR=(.9, 0, 0), elL=(.6, -.1, -1), footL=(.10, .42, 0), footR=(.13, -.26, 0), fpR=(26, 24), toeR=(26,), R=(-.12, -.76, .56), dR=(.02, -.78, -.60), dL=(.95, .2, .1), page=UP); hi = dict(elR=(.95, .1, .3), clavR=(0, -16, 0), elL=(.6, .2, -1), L=(.66, -.42, 1.46), dL=(.95, .25, .05), page=UP); return {0: st0,
        .16 * D: k(st, R=(-.48, -.20, 1.32), dR=(0, .6, .8), hips=(0, -.04, -.14), hipr=(8, 0, -14), spine=(6, 0, -3), chest=(6, 0, -6), head=(8, 0, 10), L=(.30, -.46, 1.04), dL=(.5, 0, .8), bopen=(6,)),
        .40 * D: k(st, R=(-.32, -.10, 2.14), dR=(-.02, .35, .94), hips=(0, -.02, .0), hipr=(-7, 0, -10), spine=(-8, 0, -2), chest=(-12, 0, -4), head=(-10, 0, 4), bopen=(148,), **hi),
        .50 * D: k(st, R=(-.30, .06, 2.16), dR=(.04, .84, .54), hips=(0, -.05, .01), hipr=(-10, 0, -12), spine=(-10, 0, -3), chest=(-16, 0, -6), head=(-6, 0, 6), footL=(.08, .20, .06), bopen=(156,), **hi),
        .58 * D: k(st, L=(.64, -.62, 1.02), head=(-24, 0, 0), bopen=(156,), **lo), .78 * D: k(st, L=(.62, -.62, 1.06), head=(-18, 0, 0), bopen=(150,), **lo), D: st0}
    moves.ATTACK['hammer_book'] = attack; moves.CAST['lift_book'] = cast; moves.CAST['hammer_slam'] = ult
    def ed(n, ch):
        a = ch.pop('bopen', None)
        if a is not None and np.max(a) > 0: ch['bone:bookB'] = Ro.from_rotvec(g * np.radians(sg * np.maximum(a, 0))).as_euler('xyz', degrees=True)
        if n == 'death':      # the heavy hammer drops beside the body
            F = len(ch['hips']); names = ('hips', 'hipr', 'spine', 'chest')
            for f in range(F):
                w = sstep(.40, .74, f / (F - 1)); q = k({x: ch[x][f] for x in names}, R=(-.74, 1.02, .13), dR=(-.80, .60, .01)); ch['handR'][f] += (np.array(q['handR']) - ch['handR'][f]) * w; ch['wdR'][f] = unit(ch['wdR'][f] * (1 - w) + np.array(q['wdR']) * w)
        return ch
    return moves.make(c, 'hammer_book', walk=4.6, attack=1.15, lean=9, heavy=.45, cast='lift_book', ult='hammer_slam', cast_s=1.0, ult_s=1.6, death='back', custom=ed)
if __name__ == '__main__': kit_main(make, clips, team='#2C5FC4')
