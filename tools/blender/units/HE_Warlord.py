"""HE_Warlord - Gorrak Eberschaedel, orc warlord hero: boar skull helmet, black mane, spiked iron shoulders, engraved double axe.
Own technique here: the mouth is a real one.  The closed sculpture gets a slit, the lower jaw is turned open in the bind pose (bone 'jaw'),
every clip closes it again, the roars open it further."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, hard, moves
from kit.emblem import Emblem, taper, mir
from kit.sdf import Field
from kit.hard import plate, slab, bar, Wrap, edgecurve, smooth_poly
from kit.main import kit_main

NAME = 'HE_Warlord'
JAW_OPEN = 21.          # degrees the mouth stands open in the bind pose
JAW_SHUT = -24.         # channel value that closes it (a bit more than JAW_OPEN: also closes the slit)
HINGE = (0, -.02, .34); SLIT = .199

# ------------------------------------------------------------------ helpers
def cones(name, L, bind, mat, n=5, k=2, **kw):
    "many small horns, teeth, bones as one part.  L = [(points, radii), ...]"
    H = []; Lo = []
    for i, (P, r) in enumerate(L):
        q = bar(P, r, bind, 'x', n=n, k=k, hi_n=14, mat=mat); q.lo.UV = q.lo.UV + [i * 1., 0]; H.append(q.hi); Lo.append(q.lo)
    lo = join(Lo); return Part(name, join(H), bind, lo=lo, keep=kw.pop('keep', 'all'), **kw)
def merge(name, parts, bind, **kw):
    for i, q in enumerate(parts): q.lo.UV = q.lo.UV + [i * 1.5, 0]
    return Part(name, join([q.hi for q in parts]), bind, lo=join([q.lo for q in parts]), keep='all', **kw)
def snap(p):
    "puts the drawn lines of a part onto its surface"
    t = cKDTree(p.hi.V)
    for q in p.stamps:
        if q['k'] == 'line': P = q['P']; x = np.linspace(0, len(P) - 1, 8 * (len(P) - 1) + 1); q['P'] = p.hi.V[t.query(np.stack([np.interp(x, np.arange(len(P)), P[:, i]) for i in range(3)], 1))[1]]
def small_bone(p, d, L, r=.012):
    "knuckle bone from p in direction d"
    d = unit(d); return ([p, p + d * L * .22, p + d * L * .75, p + d * L], [r * 1.25, r * .72, r * .72, r * 1.35])
def star(r=1., w=.62, deep=.26):
    "four pointed bone star, long lower point"
    return np.array([(0, .80 * r), (.17, .30), (w, .16), (deep, -.10), (.13, -.36), (0, -r), (-.13, -.36), (-deep, -.10), (-w, .16), (-.17, .30)])

def knot():
    "engraving of the axe: tusk spirals and interlace (panel coordinates, x = toward the edge)"
    P = []
    for s in (1, -1):
        P.append(taper([(-.50, .10 * s), (-.25, .28 * s), (.02, .30 * s), (.22, .48 * s), (.30, .78 * s)], [.030, .040, .036, .030, .006], 40))
        t = np.linspace(0, 1, 26); a = .6 + t * 9.2; r = .25 * (1 - t) + .035
        P.append(taper([(.10 + r_ * np.cos(a_), s * (.40 + r_ * np.sin(a_) * .8)) for r_, a_ in zip(r, a)], [.012, .030, .030, .026, .02], 90))
        P.append(taper([(-.45, -.16 * s), (-.15, .02 * s), (.12, .16 * s), (.40, .10 * s), (.46, -.12 * s)], [.022, .034, .034, .028, .010], 40))
        P.append(taper([(.36, .34 * s), (.46, .52 * s), (.43, .74 * s)], [.03, .028, .004], 20)); P.append([(-.30, .42 * s), (-.24, .50 * s), (-.18, .42 * s), (-.24, .34 * s)])
    return Emblem(P)
def hem_ornament():
    "row of tusk marks for cloth"
    return Emblem([taper([(x - .10, -.30), (x, .02), (x + .02, .34)], [.05, .06, .004], 16) for x in (-.75, -.25, .25, .75)] + [[(-1, -.42), (1, -.42), (1, -.50), (-1, -.50)]])

def skirt_w(r, V, H):
    t = .90 * sstep(.545 * H, .45 * H, V[:, 2]); s = sstep(-.10, .10, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}

# ------------------------------------------------------------------ mouth
def jaw_weight(b, V):
    "0..1 share of the lower jaw, for points of the CLOSED head"
    q = (V - b.h(0, 0, 0)) / b.hs; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    zm = SLIT + (HINGE[2] - SLIT) * sstep(-.30, -.02, y); s = .004 + .085 * np.maximum(sstep(.120, .215, x), sstep(-.24, -.08, y))
    return sstep(zm + s, zm - s, z) * sstep(.09, -.12, y) * sstep(-.24, -.04, z)
def jaw_open(b, V, w=None):
    w = jaw_weight(b, V) if w is None else w; c = b.h(*HINGE); return V + np.asarray(w)[..., None] * ((V - c) @ rot(X, JAW_OPEN).T + c - V)

def make(draft=False):
    b = Body(2.28, 'orc', hd=1.32, sh=.192, ch=1.60, wa=1.66, hip=1.42, nk=2.05, leg=1.86, legsp=3.7, hu=15, hand=1.58, arm=2.05, foot=1.45, tusk=0, face=dict(ear='none'))
    c = Character(NAME, b, draft=draft, tex=2048, gradient=(.90, 1.08)); r = c.rig; H = b.H; J = b.J; T = b.T; hs = b.hs
    c.webp_q = dict(base=66, normal=47, orm=45)
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E9A92E', white='#B9AE8C', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.60, glow=.35); mouth = c.mat('plain', col='#3A1512', rough=.45); tooth = c.mat('bone', col='#CDBB8E', root=1)
    c.alias = {250: eye, 251: tooth, 252: mouth}
    iron = c.mat('iron', col='#625C56', rust=.12, dirt=1., light=(.70, .67, .64)); edge = c.mat('iron', col='#857F78', rough=.38, hammered=.35, rust=.10, light=(.88, .87, .85)); dark = c.mat('iron', col='#5C554E', rust=.08, hammered=.6, light=(.50, .49, .47))
    legiron = c.mat('iron', col='#857B70', rust=.12, metal=.55, dirt=.7, light=(.74, .71, .67)); legdark = c.mat('iron', col='#776E65', rust=.08, metal=.55, hammered=.6, light=(.70, .67, .63))
    blade = c.mat('steel', col='#A2A3A4', rough=.30, rust=.06, wear=1.2, scr=1.3); panel = c.mat('iron', col='#3E4044', rust=.05, hammered=.5, light=(.62, .64, .67)); brass = c.mat('bronze', col='#9A7236')
    lea = c.mat('leather', col='#4A2E1E', wear=1.2); dlea = c.mat('leather', col='#2C1E17'); wood = c.mat('wood', col='#4A2F1E'); team = c.mat('cloth', team=1, wear=1.2, weave=1.2, dirt=.9); rag = c.mat('cloth', col='#5F5140', weave=1.5, wear=1.2, dirt=.9)
    bone = c.mat('bone', col='#BCA57A', dark='#3E2A18', crack=1.8); ivory = c.mat('bone', col='#CDB888', root=1, crack=.8); hollow = c.mat('plain', col='#140D09'); hornm = c.mat('horn', col='#2A2421', tip='#6E6256'); hair = c.mat('hair', col='#171310', light='#4A3F38')

    # ================================================= body: sculpture, slit mouth, opened jaw
    f = b.sculpt(h=.0058 if not draft else .009, hands='grip', skin=skin); u = hs
    for z, x, w, hh in ((.722, .030, .027, .017), (.683, .029, .026, .017), (.645, .027, .025, .018), (.606, .024, .023, .020)):         # belly muscles
        q = T(x, 0, z); y = f.rays(q[None], FRONT[None], 0, .45, first=False)[0]; f.ell(q + FRONT * (y - .012), A(w, .020, hh) * H * A(1, .55, 1), k=.016, mat=skin)
    f.box(b.h(0, -.38, SLIT), A(.128, .17, .016 if not draft else .022) * u, r=.004, k=.002, mode='sub', mat=252, mir=False); f.ell(b.h(0, -.235, SLIT + .01), A(.118, .150, .070) * u, k=.008, mode='sub', mat=252, mir=False)
    m = f.multires([(b.h(-.75, -.72, -.12), b.h(.75, .55, 1.08), .0029 if not draft else .0045)]); base = f.mesh(); keepm = sstep(b.h(0, 0, -.13)[2], b.h(0, 0, -.20)[2], m.V[:, 2]) * (~b.hand_mask(m.V)); m = smooth(m, 14, mask=keepm)
    q_ = (m.V - b.h(0, 0, 0)) / u; m.at['mat'] = np.where((m.at['mat'] == 252) & (q_[:, 1] < -.355) & (m.N[:, 1] < -.25) & (np.abs(q_[:, 2] - SLIT) > .012), skin, m.at['mat'])
    wj = {}
    for q in (m, base): w = jaw_weight(b, q.V); q.V = jaw_open(b, q.V, w); q._N = None; wj[id(q)] = (q.V.copy(), w)
    p = Part('body', m, 'skin', tris=3440, keep='cull'); p.src = base; hz = b.h(0, 0, -.16)[2]
    p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * hs) & (q[:, 1] < .15), 1.7)]; p.weight = lambda V: 1 + 1.6 * ((V[:, 2] > hz) & (V[:, 1] < b.h(0, -.10, 0)[1])) + .8 * (np.abs(V[:, 0]) > abs(J['wrist.L'][0])); c.add(p)
    for P_, w_ in (([(.19, -.36, .66), (.17, -.41, .56), (.19, -.37, .40), (.21, -.30, .33)], .006), ([(-.10, -.45, .30), (-.17, -.39, .25), (-.23, -.30, .22)], .005)): p.line([b.h(*q) for q in P_], w_, -.0016, tint=(1.10, .78, .68), taper=True)
    for S in 'LR':
        cc, d_, p_, gx = b.hand_frame(S); uh = H * b.p['hand']; p.region(lambda P, cc=cc, d_=d_, uh=uh, S=S: ((P - cc) @ d_ > -.075 * uh) * ((P - cc) @ d_ < .004 * uh + .003 * uh * np.sin((P - cc) @ gx / uh * 420)) * (np.linalg.norm(P - cc, axis=1) < .10 * uh), mat=dlea, h=.003)
    ch = lambda x, z, o=.0: (lambda q: q + FRONT * (f.rays(q[None], FRONT[None], 0, .45, first=False)[0] + o))(T(x, 0, z))         # point on the front of the trunk
    for x0, z0, x1, z1 in ((.030, .735, .085, .700), (.036, .718, .090, .684), (-.075, .700, -.030, .655), (-.060, .625, .010, .610)): p.line([ch(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t - .006 * np.sin(t * 3.1)) for t in np.linspace(0, 1, 7)], .007, -.0022, tint=(1.12, .80, .70), taper=True)
    e_ = Field(b.h(-1.0, -.25, .25), b.h(1.0, .45, 1.0), .0040); e_.mir = True; pe = lambda *q: b.h(*q)
    e_.muscle([pe(.25, .02, .44), pe(.36, .025, .485), pe(.52, .075, .585), pe(.68, .13, .70), pe(.84, .19, .87)], np.array([.060, .092, .088, .054, .026]) * u, flat=.40, up=unit(A(.35, -.9, .15)), k=.01, mat=skin)
    e_.muscle([pe(.32, -.030, .475), pe(.43, -.005, .530), pe(.56, .040, .615), pe(.68, .095, .705)], np.array([.030, .052, .046, .008]) * u, flat=.5, up=unit(A(.35, -.9, .15)), k=.012, mode='sub', mat=skin)
    e_.ell(pe(.60, .115, .545), A(.030, .06, .022) * u, k=.006, mode='sub', mat=skin)                                                                        # torn notch
    ea = c.add(Part('ears', e_.mesh(), 'head', tris=250, dens=1.3)); en = unit(A(.35, -.9, .15))
    def shell(P):
        q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; C_ = np.array([pe(.30, -.02, .465), pe(.43, .0, .530), pe(.56, .045, .615), pe(.70, .10, .715)]); r_ = np.array([.020, .050, .046, .012]) * u; d = np.full(len(q), 9.)
        for i in range(3): e = C_[i + 1] - C_[i]; k = np.clip((q - C_[i]) @ e / (e @ e), 0, 1); v = q - C_[i] - k[:, None] * e; v = v - (v @ en)[:, None] * en; d = np.minimum(d, np.linalg.norm(v, axis=1) / (r_[i] + (r_[i + 1] - r_[i]) * k))
        return sstep(1.25, .45, d)
    ea.region(shell, tint=(.62, .48, .42))
    for s in (1, -1):
        for P_ in (((.40, .0, .50), (.52, .02, .60), (.66, .08, .70)), ((.42, .0, .49), (.54, .03, .56), (.62, .07, .62))): ea.line([pe(s * a_[0], a_[1] - .02, a_[2]) for a_ in P_], .004, .0018, tint=(1.1, .82, .7), taper=True)
    c.add(merge('earrings', [am.torus(pe(.47, .055, .455), unit(A(.9, .1, .3)), .050 * u, .011 * u, 'head', 'x', brass, n=9, k=4)], 'head'))
    # jaw bone: the automatic weights of the head are shared with it
    r.add('jaw', 'head', b.h(*HINGE), b.h(0, -.42, .07), 0); auto = r.skin; KV, KW = wj[id(base)]; tree = cKDTree(KV)
    def skin_jaw(mesh, blur=.045, bones=None):
        W = auto(mesh, blur, bones); d, j = tree.query(mesh.V); w = np.where(d < .03, KW[j], 0.); up = w > .02
        for k in list(W):
            if k != 'head': W[k] = np.where(up, W[k] * (1 - w), W[k])
        s = sum(v for k, v in W.items() if k != 'head'); hd = np.maximum(1 - s, 0); W['head'] = hd * (1 - w); W['jaw'] = hd * w; return W
    r.skin = skin_jaw
    # teeth, tongue, lower tusks
    arc = lambda t, y0, x0, z: b.h(np.sin(t) * x0, y0 + (1 - np.cos(t)) * .13, z)
    up_t = [([arc(t, -.395, .118, .232), arc(t, -.400, .117, .232 - L * .5), arc(t, -.396, .114, .232 - L)], np.array([.017, .015, .004]) * u) for t, L in zip(np.linspace(-1.35, 1.35, 8), (.055, .075, .05, .045, .045, .05, .075, .055))]
    lo_t = [([arc(t, -.385, .108, .160), arc(t, -.390, .107, .160 + L * .5), arc(t, -.386, .104, .160 + L)], np.array([.017, .015, .004]) * u) for t, L in zip(np.linspace(-.95, .95, 6), (.05, .045, .04, .04, .045, .05))]
    tk = [([b.h(s * .098, -.375, .150), b.h(s * .120, -.442, .200), b.h(s * .150, -.478, .285), b.h(s * .146, -.450, .415)], np.array([.036, .037, .028, .003]) * u) for s in (1, -1)]
    op = lambda P: jaw_open(b, np.asarray(P), np.ones(len(P)))
    c.add(cones('teeth_up', up_t, 'head', tooth, n=4, k=1), cones('teeth_lo', [(op(P), q) for P, q in lo_t], 'jaw', tooth, n=4, k=1), cones('tusks', [(op(P), q) for P, q in tk], 'jaw', ivory, n=7, k=4, dens=1.2))
    tongue = c.mat('skin', col='#7A3A34', crease=.6, rough=.35); c.add(bar(op([b.h(0, -.10, .165), b.h(0, -.24, .185), b.h(0, -.34, .170)]), np.array([.045, .040, .012]) * u, 'jaw', 'tongue', n=7, k=3, flat=1.7, mat=tongue, keep='all'))
    c.add(cones('goatee', [(op([b.h(x, -.415 + abs(x) * .4, .055), b.h(x * 1.1, -.455 + abs(x) * .4, -.02), b.h(x * .8, -.445, -.10 - l)]), np.array([.026, .024, .003]) * u) for x, l in ((-.055, .0), (.0, .05), (.055, .015))], 'jaw', hair, n=4, k=2))

    # ================================================= boar skull
    h = ar.Helm(b, h=.0036, room=(.66, .86, .70)); g = h.f
    h.ell((0, .05, .655), (.372, .455, .395), mat=1); h.mus([(0, -.22, .93), (0, -.42, .84), (0, -.545, .70), (0, -.560, .615)], [.20, .155, .112, .082], k=.10, mat=1)
    g.muscle([h.p(*q) for q in ((.07, -.47, .80), (.17, -.42, .895), (.29, -.28, .90), (.335, -.10, .84))], np.array([.020, .040, .046, .02]) * u, k=.03 * u, mat=1, mir=True)                              # brow ridges
    g.muscle([h.p(*q) for q in ((.10, -.50, .665), (.24, -.40, .660), (.345, -.22, .625), (.385, -.02, .640))], np.array([.030, .040, .046, .02]) * u, k=.03 * u, mat=1, mir=True)                             # cheek arch over the eyes
    g.muscle([h.p(*q) for q in ((.350, -.20, .62), (.352, -.235, .48), (.338, -.265, .36))], np.array([.060, .056, .034]) * u, flat=.55, up=X, k=.04 * u, mat=1, mir=True)                                        # cheek blades beside the face
    h.box((0, -.60, .30), (.268, .52, .268), r=.03, k=.02, mode='sub', mat=2); h.cut((0, 0, .50), unit(A(0, .55, -1)), k=.02) if False else None
    g.op(lambda P: ((.52 - .62 * sstep(-.02, -.20, (P[..., 1] - b.h(0, 0, 0)[1]) / u)) - (P[..., 2] - b.h(0, 0, 0)[2]) / u) * u, g.lo, g.lo + g.n * g.h, k=.012 * u, mode='int', mir=False)                             # lower rim: high behind, down to the cheek in front
    g.ell(h.p(.385, .06, .50), A(.10, .13, .13) * u, k=.02 * u, mode='sub', mat=1, mir=True)                                                                                                    # room for the ears
    g.ell(h.p(.190, -.445, .752), A(.086, .142, .062) * u, rot(Y, 24), k=.018 * u, mode='sub', mat=1, mir=True); g.ell(h.p(.040, -.635, .690), A(.022, .055, .040) * u, rot(Y, -14), k=.01 * u, mode='sub', mat=1, mir=True)      # sockets, nostrils
    g.displace(lambda P: .0016 * noise(P, .03, 5) + .0012 * noise(P, .011, 2) - .0035 * np.exp(-((P[..., 0] + .004 * noise(P, .016, 9)) / .0028) ** 2) * (P[..., 2] > h.p(0, 0, .74)[2]))
    sk = h.part({1: bone, 2: hollow}, name='boarskull', tris=1400, dens=1.75); c.add(sk)
    def pit(P):
        q = P * A(1, 1, 1); q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; a = np.linalg.norm((q - h.p(.190, -.445, .752)) @ rot(Y, 24) / (A(.086, .24, .062) * u), axis=1); e = np.linalg.norm((q - h.p(.040, -.635, .690)) @ rot(Y, -14) / (A(.024, .058, .042) * u), axis=1); return np.maximum(sstep(1.12, .80, a), sstep(1.10, .80, e))
    sk.region(pit, tint=(.09, .07, .055)); sk.region(lambda P: np.clip(.75 * sstep(.1, 1.5, fbm(P, .05, 3, off=3)) + .7 * sstep(.70, .52, (P[:, 2] - h.p(0, 0, 0)[2]) / u) * (P[:, 1] > h.p(0, -.1, 0)[1]), 0, 1), tint=(.74, .64, .50))
    for s in (1, -1):
        for P_ in (((.10, -.42, .97), (.14, -.38, .93), (.13, -.33, .99), (.18, -.26, 1.00)), ((.24, .10, 1.0), (.30, .16, .93), (.29, .24, .88)), ((.03, .30, 1.02), (.10, .34, .98), (.12, .42, .90))): sk.line([h.p(s * a_[0], a_[1], a_[2]) for a_ in P_], .0065, -.0042, tint=(.26, .20, .15), taper=True)
        sk.line([h.p(s * .05, -.30, 1.02), h.p(s * .13, -.22, 1.02), h.p(s * .17, -.10, 1.05), h.p(s * .27, .02, 1.00)], .0050, -.003, tint=(.36, .28, .21)); sk.line([h.p(s * .29, -.32, .88), h.p(s * .33, -.24, .80), h.p(s * .36, -.17, .78)], .003, -.002, tint=(.5, .42, .33), taper=True)
    snap(sk); snap(ea); sk.dots([h.p(s * .352, -.255, z) for s in (1, -1) for z in (.60, .44)], .009, .004, brass)
    c.add(cones('snoutteeth', [([h.p(s * x, y, .600), h.p(s * x * 1.05, y - .02, .600 - L * .5), h.p(s * x, y, .600 - L)], np.array([.022, .018, .003]) * u) for s in (1, -1) for x, y, L in ((.040, -.590, .050), (.088, -.555, .085))], 'head', ivory, n=4, k=1))
    c.add(cones('horns', [([h.p(s * .24, .02, .93), h.p(s * .36, .03, 1.03), h.p(s * .455, -.01, 1.19), h.p(s * .43, -.09, 1.40)], np.array([.080, .070, .048, .003]) * u) for s in (1, -1)], 'head', hornm, n=8, k=6, dens=1.2))
    c.add(cones('hangtusks', [([h.p(s * .350, -.245, .440), h.p(s * .425, -.330, .270), h.p(s * .420, -.445, .060), h.p(s * .330, -.520, -.075), h.p(s * .225, -.530, -.120)], np.array([.046, .062, .054, .034, .003]) * u) for s in (1, -1)], 'head', ivory, n=8, k=7, dens=1.25))
    c.add(merge('tuskrings', [am.torus(h.p(s * .372, -.270, .385), unit(A(s * .4, -.45, -1)), .060 * u, .015 * u, 'head', 'x', brass, n=9, k=4) for s in (1, -1)], 'head'))

    # ================================================= mane
    r.chain('mane', 'head', [b.h(0, .36, .55), b.h(0, .50, .10), b.h(0, .56, -.38), b.h(0, .60, -.85)], stiff=.62, radius=.02, collide=False); mb = lambda V: r.chain_weights(V, 'mane', .10); g_ = np.random.default_rng(4); L_ = []
    for row, (z0, ln, n) in enumerate(((.66, 1.50, 8), (.50, 1.28, 9), (.36, .98, 6))):
        for i, a in enumerate(np.linspace(-66, 66, n) if row < 2 else (-128, -112, -92, 92, 112, 128)):
            t = np.radians(a + g_.uniform(-4, 4)); d = A(np.sin(t), np.cos(t), 0); L = ln * g_.uniform(.78, 1.16); k = .045 * row; w_ = g_.uniform(.80, 1.10); j_ = lambda: g_.uniform(-.035, .035)
            if row < 2: P = [b.h(*(d * [.25, .33, 0] + [0, .08, z0 + .08])), b.h(*(d * [.36 + k, .47 + k, 0] + [0, .10, z0 - .16])), b.h(*(d * [.46 + k, .55 + k, 0] + [j_(), .12, z0 - L * .48])), b.h(*(d * [.47 + k, .58 + k, 0] + [j_(), .14, z0 - L * .80])), b.h(*(d * [.42, .57, 0] + [2 * j_(), .13, z0 - L]))]
            else: sd_ = np.sign(d[0]); q0 = (abs(a) - 92) / 36; P = [b.h(sd_ * .27, .22 - .10 * q0, .52), b.h(sd_ * (.37 + .03 * q0), .20 - .14 * q0, .28), b.h(sd_ * (.43 + .02 * q0), .18 - .22 * q0, -.02), b.h(sd_ * (.44 + .02 * q0) + j_(), .15 - .30 * q0, -.30), b.h(sd_ * .39, .12 - .34 * q0, .36 - L * .95)]
            L_.append(bar(P, np.array([.045, .070, .066, .042, .003]) * u * 1.2 * w_, mb, 'x', n=5, k=5, flat=1.9, up=d, mat=hair, hi_n=16))
    c.add(merge('mane', L_, mb, dens=.95)); c.add(ar.hair_cap(b, hair, front=.60, sides=.62, back=.05, thick=.050, tris=110))

    # ================================================= shoulders
    for S in 'LR': shoulder(c, b, S, dict(iron=iron, edge=edge, dark=dark, team=team, brass=brass), big=S == 'R')

    # ================================================= straps, disc, necklaces
    pt = T; s1 = c.add(hard.strap([pt(-.100, .0, .862), pt(-.088, -.066, .815), pt(-.02, -.085, .735), pt(.050, -.080, .665), pt(.098, -.010, .60), pt(.065, .065, .65), pt(-.0, .080, .725), pt(-.074, .068, .81)], 'skin', f, w=.076, thick=.011, name='strapA', mat=lea, closed=True, n=26))
    s2 = c.add(hard.strap([pt(.100, .0, .862), pt(.088, -.066, .815), pt(.02, -.085, .735), pt(-.050, -.080, .665), pt(-.098, -.010, .60), pt(-.065, .065, .65), pt(.0, .080, .725), pt(.074, .068, .81)], 'skin', f, w=.060, thick=.008, name='strapB', mat=dlea, closed=True, n=26))
    for s_, ks in ((s1, range(1, 64, 4)), (s2, range(3, 64, 4))):
        W = np.cross(unit(np.gradient(s_.curve, axis=0)), s_.normals)
        for k in ks: q = s_.curve[k] + s_.normals[k] * .012; s_.line([q + W[k] * x for x in np.linspace(-.04, .04, 5)], .005, -.0028); s_.dots([q + W[k + 1] * x for x in (-.02, .02)], .0062, .0035, brass)
    i = 13; c.add(hard.buckle(s1.curve[i] + s1.normals[i] * .015, s1.curve[i + 1] - s1.curve[i - 1], s1.normals[i], 'chest', w=.092, h=.108, r=.0095, mat=edge, tris=100))
    for s, zz in ((-1, .800), (1, .800)):
        q = ch(s * .098, zz, .016); n_ = unit(A(s * .35, -1, .35)); d_ = c.add(am.lathe([(.078, -.022), (.080, .002), (.070, .012), (.052, .012), (.040, .024), (.001, .032)], {'chest': .75, 'clav.' + 'RL'[s > 0]: .25}, f'disc{s}', n=12, axis=n_, c=q, mat=iron, dens=1.1)); F = frame(n_, X)
        d_.dots(hard.rivet_ring(q + n_ * .013, n_, .061, 8), .0065, .004, edge); [d_.line([q + n_ * .02 + F[:, 0] * np.cos(a) * .018 + F[:, 1] * np.sin(a) * .018, q + n_ * .02 + F[:, 0] * np.cos(a) * .048 + F[:, 1] * np.sin(a) * .048], .006, -.003) for a in np.arange(6) * np.pi / 3]
    def garland(z, drop, w, lift=.012, n=13): return np.array([(lambda q: q)(ch(np.sin(a) * w, z - drop * np.cos(a) + .5 * drop * (1 - np.cos(a)) * 0, lift)) for a in np.linspace(-1.35, 1.35, n)])
    G1 = garland(.832, .030, .080); G2 = garland(.838, .062, .090, .015); nb = {'chest': .85, 'neck': .15}
    ch1 = c.add(bar(G1, [.0125], nb, 'choker', n=4, k=10, mat=dlea)); C = catmull(G1, 34); ch1.dots(C[::2] + FRONT * .009, .008, .004, bone)
    ch2 = c.add(bar(G2, [.0105], nb, 'chain', n=5, k=14, mat=brass)); C2 = catmull(G2, 60); [ch2.dots(C2[::2] + o, .0075, .0045, brass) for o in (FRONT * .009, Z * .008 + FRONT * .005, -Z * .008 + FRONT * .005)]
    c.add(cones('neckteeth', [([C2[k] + FRONT * .006, C2[k] + A(x * .06, -.10, -.30) * s, C2[k] + A(x * .02, -.12, -.66) * s, C2[k] + A(-x * .10, -.02, -1.05) * s], np.array([.115, .150, .105, .006]) * s) for k, x, s in ((10, -1, .165), (20, -.5, .10), (30, 0, .125), (40, .5, .10), (50, 1, .165))], nb, ivory, n=6, k=4, dens=1.1))

    # ================================================= belt, hip plates, bones
    c.add(ar.belt(b, dlea, z=.575, w=.120, off=.016, thick=.012, bind={'hips': .6, 'spine': .4}, nu=20)); b2 = c.add(ar.belt(b, lea, z=.560, w=.062, off=.032, thick=.011, name='belt2', bind={'hips': .8, 'spine': .2}, nu=20))[0]
    b2.dots(np.array([b2.S(np.array(x), np.array(.5)) for x in np.arange(.02, 1, .035)]), .0085, .005, brass)
    qb = b2.S(np.array(.5), np.array(.5)); poly = np.array([(-.165, .062), (-.105, .098), (0, .088), (.105, .098), (.165, .062), (.158, -.010), (.085, -.085), (0, -.150), (-.085, -.085), (-.158, -.010)])
    bend = lambda q: np.c_[q[:, 0], qb[1] - .012 - q[:, 2] - .030 * np.exp(-(q[:, 0] / .045) ** 2) + 1.15 * q[:, 0] ** 2, q[:, 1] + qb[2] + .006]; bp = c.add(slab(poly, {'hips': .8, 'spine': .2}, 'beltplate', thick=.026, bevel=.010, edge=.004, warp=bend, mat=iron, lo_step=.06, lo_inner=.055, dens=1.25))
    ins = poly * .84; ins = np.r_[ins, ins[:1]]; bp.line(bend(np.c_[ins, np.full(len(ins), .013)]), .010, .0035, edge); bp.dots(bend(np.c_[poly * .925, np.full(10, .013)]), .0085, .0045, edge); bp.emblem(knot(), bend(np.array([[.062, .008, .013]]))[0], X, Z, .070, h=-.002, mat=dark, n=FRONT); bp.emblem(knot(), bend(np.array([[-.062, .008, .013]]))[0], -X, Z, .070, h=-.002, mat=dark, n=FRONT)
    hips(c, b, dict(iron=iron, edge=edge, dark=dark, team=team, rag=rag, ivory=ivory, bone=bone, brass=brass, hollow=hollow, lea=lea, ink=c.mat('cloth', col='#2B2320', weave=1.2)))

    # ================================================= arms and legs
    for S in 'LR':
        L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S); fo = 'fore.' + S; sx = ar.side(S)
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, fo, turns=5, mat=lea, off=.006, v0=.55, v1=1.10, name='wrap.' + S, nu=9, nv=3))
        br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, fo, iron, v=(.10, .84), off=.020, flare=(.030, .008), nu=14, nv=3, name='bracer.' + S, thick=.010, dens=1.1, front=ou)); br.trim(.014, .004, edge); br.studs(at=.030, pitch=.052, r=.0075, h=.005, mat=edge)
        ov = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, fo, dark, v=(.20, .72), th=(-62, 62), front=ou, off=.034, ridge=.022, point=.06, nu=8, nv=3, name='brace2.' + S, thick=.011, dens=1.2)); ov.trim(.011, .0035, edge)
        sp = [([ov.W(np.array(u_), np.array(v_)) - ou * .01, ov.W(np.array(u_), np.array(v_)) + n_ * ln * .4, ov.W(np.array(u_), np.array(v_)) + n_ * ln + Z * .02], [ln * .32, ln * .20, .002]) for u_, v_, ln in ((.5, .22, .135), (.5, .70, .105), (.17, .48, .085), (.83, .48, .085)) for n_ in [unit(ou * 1. + fr * (.5 - u_) * -1.6 * (1 if S == 'L' else -1) * -1)]]
        c.add(cones('bracespikes.' + S, sp, fo, edge, n=5, k=2)); cu = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, fo, edge, v=(.84, 1.0), off=.024, flare=(.004, .010), nu=12, nv=1, name='cuff.' + S, thick=.012)); cu.studs(at=.018, pitch=.045, r=.006, h=.004, mat=dark)
        c.add(cones('bracebone.' + S, [small_bone(ov.W(np.array(.5 + sx * .42), np.array(.55)) + (ou * .02), d * 1. - fr * .1, .10, .015), small_bone(ov.W(np.array(.5 - sx * .42), np.array(.35)) + ou * .02, d + ou * .2, .085, .013)], fo, bone, n=5, k=3))
        leg(c, b, S, dict(iron=legiron, edge=edge, dark=legdark, bone=bone, lea=lea, dlea=dlea, brass=brass, hollow=hollow, ivory=ivory))
    c.add(axe(b, dict(blade=blade, panel=panel, dark=dark, edge=edge, wood=wood, lea=dlea, brass=brass, iron=iron, hollow=hollow)))

    c.tuck('body', ['wrap.*', 'choker', 'belt'], .005); c.tuck('body', ['strap*'], .001); c.tuck('body', ['pad.*', 'lame*', 'bracer.*', 'cuff.*', 'greave.*', 'boarskull']); c.tuck('boot*', ['toecap*', 'instep*', 'ankle.*'], .006); c.tuck('wrap*', ['bracer.*', 'cuff.*'], .004)
    c.tuck(['skirt*', 'tabF', 'tabB', 'rag*'], ['belt', 'belt2', 'beltplate'], .004); c.tuck('skirt*', ['tabF', 'tabB', 'rag*'], .005); c.tuck('body', ['tabF', 'tabB', 'skirt*'], .008); c.tuck('sleeve*', ['pad.*', 'lame*'], .008); c.tuck('mane', ['strap*'], .01); c.tuck(['hair'], ['boarskull'], .01)
    return c, b

# ------------------------------------------------------------------ parts
def shoulder(c, b, S, m, big):
    "angular layered shoulder: cap, crest plate, spikes, two lames, two upright neck plates, torn cloth"
    H = b.H; sx = ar.side(S); k = 1.16 if big else 1.0; pole = unit(A(.46 * sx, .02, .88)); ex = unit(A(sx, 0, 0) - pole * (A(sx, 0, 0) @ pole)); F = np.stack([ex, FRONT, pole], 1); R0 = A(.212, .222, .172) * k; c0 = b.J['shoulder.' + S] - pole * .030 + ex * .020; g = np.random.default_rng(3 if big else 8)
    pk = lambda az, a0, w: np.exp(-(((az - np.radians(a0) + np.pi) % (2 * np.pi) - np.pi) / np.radians(w)) ** 2)
    def Sd(off, b0, b1, a0, a1, cc=c0, keel=.020, rs=1., rag=0.):
        def f(u, v):
            u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); az = a0 + (a1 - a0) * u; e = b1(az) if callable(b1) else b1; pb = np.radians(b0 + (e - b0) * v); d = np.stack([np.sin(pb) * np.cos(az), np.sin(pb) * np.sin(az), np.cos(pb)], -1); q = d * R0 * rs
            o = off + keel * pk(az, 0, 13) * np.sin(np.clip(pb, 0, 1.7)) + keel * .6 * (pk(az, 62, 12) + pk(az, -62, 12)) * np.sin(np.clip(pb, 0, 1.7)) + .018 * np.clip(v, 0, 1) ** 5 + rag * np.sin(az * 9 + 1) * v; return cc + (q + d * o[..., None]) @ F.T
        return f
    out = lambda G: G - c0; bd = {'clav.' + S: .50, 'arm.' + S: .50}; full = (0, 2 * np.pi)
    hem = lambda az: 78 + 17 * pk(az, 30, 26) + 17 * pk(az, -30, 26) + 8 * pk(az, 90, 25) - 6 * pk(az, 180, 60); cap = Sd(0, 3, hem, *full, rag=.0025); p = c.add(plate(cap, bd, 'pad.' + S, nu=22, nv=4, closed=True, thick=.011, lip=.022, mat=m['iron'], dens=1.35, out=out)); p.trim(.017, .0045, m['edge']); p.studs(at=.034, pitch=.062, r=.0088, h=.006, mat=m['edge'])
    hem2 = lambda az: 47 + 13 * pk(az, 0, 22) + 9 * pk(az, 90, 20) + 9 * pk(az, -90, 20) + 7 * pk(az, 180, 25); cr = Sd(.014, 3, hem2, *full, keel=.024); q = c.add(plate(cr, bd, 'crest.' + S, nu=20, nv=3, closed=True, thick=.011, lip=.016, mat=m['dark'], dens=1.35, out=out)); q.trim(.012, .004, m['edge'])
    for a in (45, 135, -45, -135): q.dots([cr(np.radians(a % 360) / (2 * np.pi), np.array(.72))], .0105, .007, m['edge'])
    for s_ in (1, -1): p.line([cap(np.radians((s_ * x) % 360) / (2 * np.pi), np.array(y)) for x, y in ((34, .70), (42, .78), (38, .86), (47, .83), (55, .88))], .0045, -.0022, tint=(.6, .58, .55), taper=True)       # old cuts
    sp = []
    for az, pol, ln, rd in ((0, 30, .235, .052), (0, 66, .165, .044), (52, 40, .150, .040), (-52, 40, .150, .040), (178, 26, .13, .036)) if big else ((0, 32, .19, .046), (0, 68, .135, .038), (54, 42, .115, .034), (-54, 42, .115, .034)):
        a = np.radians(az); t = np.radians(pol); d = F @ A(np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)); q0 = c0 + F @ (A(np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)) * R0); d = unit(d + Z * .35); sp.append(([q0 - d * .01, q0 + d * ln * .25, q0 + d * ln * .7 + Z * .012, q0 + d * ln + Z * .03], [rd * 1.12, rd * .86, rd * .40, .0015]))
    c.add(cones('padspikes.' + S, sp, bd, m['edge'], n=6, k=3, dens=1.1))
    for i in range(2):
        cc = c0 + ex * (.050 + .055 * i) - pole * (.030 + .045 * i); hm = lambda az, i=i: 92 + 13 * pk(az, 0, 26) + 9 * (pk(az, 70, 18) + pk(az, -70, 18)); a1 = np.radians(112 - 6 * i); fn = Sd(-.006 - .016 * i, 62, hm, -a1, a1, cc=cc, keel=.016)
        l = c.add(plate(fn, {'arm.' + S: .66 + .22 * i, 'clav.' + S: .34 - .22 * i}, f'lame{i}.{S}', nu=12, nv=2, thick=.010, lip=.014, mat=m['iron'] if i else m['dark'], dens=1.1, out=out)); l.trim(.012, .004, m['edge']); l.dots([fn(np.array(x), np.array(.62)) for x in (.10, .27, .73, .90)], .009, .006, m['edge'])
    # upright plates that guard the neck
    for i, (x, z, sc, tl) in enumerate(((.330, .850, 1.20, 24), (.235, .856, 1.0, 14)) if big else ((.325, .848, 1.02, 24), (.238, .852, .86, 14))):
        P = np.array([(-.135, -.085), (.135, -.085), (.150, .045), (.085, .085), (0, .205), (-.085, .085), (-.150, .045)]) * sc; R = np.stack([-FRONT * -1. * sx * -1, rot(Y, tl * sx) @ Z, rot(Y, tl * sx) @ A(sx, 0, 0)], 1); R[:, 0] = np.cross(R[:, 1], R[:, 2]); R = rot(Z, -38 * sx) @ R; o = A(x * sx, b.T(0, .0, z)[1] - .035, b.T(0, 0, z)[2] + .02)
        wp = lambda q, R=R, o=o: o + (np.c_[q[:, :2], q[:, 2] - 1.1 * q[:, 0] ** 2]) @ R.T; f_ = c.add(slab(P, {'chest': .35, 'clav.' + S: .65}, f'fin{i}.{S}', thick=.017, bevel=.006, edge=.004, warp=wp, mat=m['iron'] if i else m['dark'], lo_step=.10, lo_inner=.10, dens=1.0)); I = np.r_[P * .86, P[:1] * .86]
        for zz in (.009, -.009): f_.line(wp(np.c_[I, np.full(len(I), zz)]), .009, .003, m['edge']); f_.dots(wp(np.c_[P[[0, 1, 3, 5]] * .68, np.full(4, zz)]), .009, .005, m['edge'])
    # torn cloth under the iron
    L, d, fr, ou = b.limb('shoulder.' + S, 'elbow.' + S); t0 = .50; hm, us = cl.torn(7, .55, 21 if big else 33); th = np.linspace(-2.1, 2.1, 13); D = [unit(ou * np.cos(t) + fr * np.sin(t)) for t in th]; top = [L(t0) + q * (b.f.rays(L(t0)[None], q[None], 0, .3, first=True)[0] + .010) for q in D]
    c.add(cl.panel(top, unit(d + ou * .10), 'arm.' + S, L=.215 if big else .185, name='sleeve.' + S, nv=2, us=us, hem=hm, n_folds=5, depth=.008, flare=.03, mat=m['team'], out=D, seed=5, dens=1.05))

def hips(c, b, m):
    H = b.H; r = c.rig; f = b.f; cy = b.J['hips'][1]; wt = lambda V: skirt_w(r, V, H)
    holes = lambda s: (lambda P: (noise(P, .030, s) > 2.05) * (P[:, 2] < .50 * H) * 1.)
    for S in 'LR':
        hm, us = cl.torn(6, .42, 6 if S == 'L' else 16); sk = c.add(cl.ring_skirt(b, wt, .550, .322, off=(.012, .070), name='skirt.' + S, nv=5, us=us, hem=hm, n_folds=6, depth=.017, mat=m['team'], seed=4, dens=1.0, th=(26, 152) if S == 'L' else (-152, -26))); sk.region(holes(3), mat=m['hollow'], h=-.002)
    for y, n, sd, Lg, wd in ((-1, 'tabF', 5, .335, .68), (1, 'tabB', 8, .315, .80)):
        r.chain(n, 'hips', [(0, y * .20, .545 * H), (0, y * .285, .44 * H), (0, y * .315, .33 * H), (0, y * .325, .22 * H)], stiff=.34); bd = lambda V, n=n: r.chain_weights(V, n, root_len=.07)
        hm, us = cl.torn(5, .30, sd); us = np.unique(np.r_[us, .5]); ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-wd, wd, 9)]; tp = [f.rays(A(0, 0, .53 * H)[None], d[None], 0, .45, first=False)[0] * d + A(0, 0, .548 * H) + d * .052 for d in ds]
        t = c.add(cl.panel(tp, unit(A(0, y * .10, -1)), bd, L=Lg * H, name=n, nv=5, us=us, hem=hm, n_folds=3.2, depth=.021, flare=.06, point=.10, mat=m['team'], out=ds, seed=sd, bulge=.022, dens=1.25, gather=.008)); t.region(holes(sd), mat=m['hollow'], h=-.002)
        zc = .548 * H - Lg * H * .66; t.emblem(hem_ornament(), A(0, 0, zc), A(-y, 0, 0) * 1., Z, .165, h=.0014, mat=m['ink'], n=A(0, y, 0), depth=9., wear=.8)
        ro = [(-.74, 1), (.74, 2)] if y < 0 else []
        for x, i in ro:       # grey rags between tab and side cloth
            hm, us = cl.torn(2, .5, 40 + i); ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(x - .13, x + .13, 5)]; tp = [f.rays(A(0, 0, .53 * H)[None], d[None], 0, .45, first=False)[0] * d + A(0, 0, .548 * H) + d * .050 for d in ds]
            c.add(cl.panel(tp, unit(ds[2] * .26 - Z), wt, L=(.150 + .035 * (i % 2)) * H, name=f'rag{i}', nv=3, us=us, hem=hm, n_folds=1.5, depth=.010, flare=.05, mat=m['rag'], out=ds, seed=i, dens=.8))
    # hip plates
    for S in 'LR':
        sx = ar.side(S); W = Wrap(f, A(0, cy, .555 * H), A(0, cy + .001, .365 * H), th=(50, 132) if sx > 0 else (-132, -50), off=0, relax=6, first=False, rmax=.45); W.r = np.maximum.accumulate(W.r, 1); W.off = lambda u, v: .050 + .062 * v
        a = (lambda u: u) if sx > 0 else (lambda u: 1 - u); hi = lambda u: np.interp(a(u), [0, .10, .24, .36, .50, .64, .80, .92, 1], [.52, .60, .58, .74, .72, .88, .99, .84, .80]); Sp = edgecurve(W, hi=hi); bd = lambda V, S=S: {'hips': .55, 'thigh.' + S: np.full(len(V), .45)} if False else {'hips': np.full(len(V), .55), 'thigh.' + S: np.full(len(V), .45)}
        p = c.add(plate(Sp, bd, 'hip.' + S, us=np.array([0, .10, .24, .36, .50, .64, .80, .92, 1]) if sx > 0 else 1 - np.array([1, .92, .80, .64, .50, .36, .24, .10, 0]), nv=4, thick=.013, mat=m['dark'], dens=1.1, double=True, out=A(sx, 0, 0))); p.trim(.018, .005, m['edge']); p.studs(at=.036, pitch=.060, r=.008, h=.005, mat=m['edge'])
        q = lambda u, v, o=0.: Sp(np.array(a(u) if sx > 0 else 1 - u), np.array(v)) + unit(A(sx, 0, 0)) * o; L_ = []
        for u, v, s_, dz in ((.34, .16, .150, -.9), (.34, .30, .105, -.8), (.60, .20, .170, -.7), (.62, .48, .125, -.7), (.80, .62, .115, -.6)):       # tusks fastened to the plate
            o = q(u, v, .008); L_.append(([o - A(0, .03, 0), o + A(sx * .030, .01, dz * .25 * s_), o + A(sx * .055, .05, dz * .65 * s_), o + A(sx * .035, .10, dz * s_)], np.array([.15, .17, .115, .008]) * s_))
        c.add(cones('hiptusks.' + S, L_, bd, m['ivory'], n=6, k=3)); o = q(.45, .22, .035); n_ = unit(A(sx, -.45, .1))
        if S == 'L': c.add(ar.skull(o + n_ * .028, n_, Z, .118, bd, m['bone'], m['hollow'], kind='beast', tris=250, name='hipskull'))
        else: c.add(ar.skull(o + n_ * .020, n_, Z, .088, bd, m['bone'], m['hollow'], kind='human', tris=180, name='hipskull'))
    # bones and chain in front
    z0 = .505 * H; pt = lambda x, z, o: (lambda d: A(0, 0, z) + d * (f.rays(A(0, 0, .53 * H)[None], d[None], 0, .45, first=False)[0] + o))(unit(A(np.sin(x), -np.cos(x), 0)))
    c.add(cones('beltbones', [small_bone(pt(x, z0 + .03, .085), A(x * .15, -.12, -1), L, .0155) for x, L in ((-.56, .155), (-.46, .11), (.50, .17), (.62, .12))], 'hips', m['bone'], n=6, k=4))
    C = catmull([pt(-.40, z0 + .015, .085), pt(-.24, z0 - .075, .100), pt(0, z0 - .115, .105), pt(.24, z0 - .075, .100), pt(.40, z0 + .015, .085)], 40); q = c.add(bar(C, [.0095], 'hips', 'beltchain', n=5, k=12, mat=m['iron'])); q.dots(C[::2] + FRONT * .006, .0085, .005, m['edge']); q.dots(C[1::2] + FRONT * .006, .006, -.003)

def leg(c, b, S, m):
    H = b.H; J = b.J; sx = ar.side(S); sh = 'shin.' + S; kn, an = J['knee.' + S], J['ankle.' + S]; fd = unit(A(.20 * sx, -1, 0)); d = unit(an - kn); o = np.cross(d, fd); o = o * np.sign(o[0] * sx)
    gr = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, sh, m['iron'], v=(.10, .86), th=(-180, 180), front=fd, off=.018, ridge=.024, flare=(.022, .016), nu=14, nv=3, name='greave.' + S, thick=.010, dens=1.0)); gr.trim(.012, .0035, m['edge'])
    G = lambda t, v, e=0.: gr.W(np.array(.5 + t / 360), np.array(v), extra=e)
    for t in (-52, 52): gr.line([G(t * .82, v, .001) for v in np.linspace(.12, .92, 14)], .006, -.003); gr.dots([G(t, v) for v in (.30, .55, .80)], .0095, .006, m['brass'])
    for t in (-28, 28): x = unit(np.cross(Z, G(t, .5) - (kn + an) / 2)); gr.emblem(Emblem([[(0, 1), (.22, .22), (.75, 0), (.22, -.22), (0, -1), (-.22, -.22), (-.75, 0), (-.22, .22)]]), G(t, .52), x, Z, .030, h=.002, mat=m['brass'], wear=.6)
    # pointed knee plate with bone star
    a0 = kn - d * .135; e0 = kn + d * .150; W = Wrap(b.f, a0, e0, th=(-88, 88), front=fd, off=.040, relax=5, add=lambda u, v: .026 * np.exp(-((u - .5) / .10) ** 2) + .016 * v ** 3); S_ = edgecurve(W, lo=lambda u: .30 * np.abs(2 * u - 1) ** 1.0, hi=lambda u: 1 - .30 * np.abs(2 * u - 1) ** 1.0); bd = {sh: .72, 'thigh.' + S: .28}
    k = c.add(plate(S_, bd, 'knee.' + S, nu=10, nv=3, thick=.013, mat=m['dark'], dens=1.25, double=True, out=fd)); k.trim(.018, .0055, m['edge']); k.dots([S_(np.array(u), np.array(v)) for u in (.16, .84) for v in (.28, .5, .72)] + [S_(np.array(u), np.array(.2)) for u in (.32, .68)], .0105, .0065, m['edge'])
    o0 = S_(np.array(.5), np.array(.47)); up = unit(S_(np.array(.5), np.array(.2)) - S_(np.array(.5), np.array(.8))); n = unit(fd - up * (fd @ up)); R = np.stack([np.cross(up, n), up, n], 1); wp = lambda q: o0 + (np.c_[q[:, :2], q[:, 2] + .012 + .030 * np.exp(-(np.abs(q[:, 0]) / .03) ** 2) * np.exp(-(q[:, 1] / .08) ** 2) - 2.2 * q[:, 0] ** 2]) @ R.T
    st = c.add(slab(star() * .118, bd, 'star.' + S, thick=.030, bevel=.022, edge=.003, warp=wp, mat=m['bone'], lo_step=.06, lo_inner=.05, dens=1.3)); st.dots(wp(np.array([[0, .012, .016]])), .0125, -.006, m['hollow']); st.line(wp(np.array([(0, -.02 - .1 * t, .016) for t in np.linspace(0, .7, 6)])), .003, -.002, tint=(.5, .4, .3), taper=True)
    # ankle band, bone nubs at the sides
    aw = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, sh, m['edge'], v=(.72, .98), th=(-112, 112), front=fd, off=.040, ridge=.020, flare=(0, .022), point=.05, nu=10, nv=1, name='ankle.' + S, thick=.013)); aw.studs(at=.022, pitch=.055, r=.0085, h=.005, mat=m['dark'])
    cw = lambda t, v, L, e=.012: (lambda p_, o_: ([p_ - o_ * .025 - d * L * .1, p_ + o_ * L * .13 + d * L * .10, p_ + o_ * L * .20 + d * L * .52, p_ + o_ * L * .08 + d * L], np.array([.17, .20, .135, .008]) * L))(G(t, v, e), unit(G(t, v) - (kn + d * ((G(t, v) - kn) @ d))))
    c.add(cones('legbones.' + S, [cw(86, -.02, .165, .03), cw(-86, .0, .150, .03), cw(-100, .42, .10)], sh, m['ivory'], n=6, k=4))
    for v in (.36,): c.add(bar([G(t, v, .010) for t in np.linspace(100, 260, 9)], [.011], sh, 'legstrap.' + S, n=4, k=7, flat=.5, mat=m['lea'], up=Z))
    # boot with iron toe and instep
    c.add(ar.boot(b, S, m['lea'], m['dlea'], top=.10, tris=390, bulk=1.05, shaft=1.10, cuff=0, pointy=.1)); a = b.p['foot'] * 1.05; t = unit(A(.22 * sx, -1, 0)); s_ = np.cross(t, Z); Rf = np.stack([t, np.cross(Z, t), Z], 1); g0 = A(an[0], an[1], 0)
    tc = c.add(plate(hard.dome(g0 + t * .098 * H * a + Z * .003, Rf, A(.042, .0325, .034) * H * a, ((-100, 100), (8, 90)), lambda u, v: .016 * np.exp(-((u - .5) / .06) ** 2)), 'toe.' + S, 'toecap.' + S, nu=10, nv=3, thick=.009, mat=m['iron'], out=lambda q: q - g0 - t * .06 * H)); tc.trim(.014, .004, m['edge']); tc.dots([hard.dome(g0 + t * .098 * H * a + Z * .003, Rf, A(.043, .033, .035) * H * a, ((-100, 100), (8, 90)))(np.array(u), np.array(.62)) for u in (.2, .36, .64, .8)], .010, .006, m['brass'])
    def Si(u, v): x = (.004 + .044 * v) * H * a; w = (2 * u - 1); hgt = (.0530 - .34 * (.004 + .044 * v)) * H * a; an_ = w * 1.35; return g0 + t * (x + .012 * H * a * np.cos(an_))[..., None] + s_ * (np.sin(an_) * .0335 * H * a)[..., None] + Z * (.004 + np.cos(an_) ** .8 * hgt + .010 * np.exp(-(w / .12) ** 2))[..., None]
    c.add(plate(lambda u, v: Si(*np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))), 'foot.' + S, 'instep.' + S, nu=8, nv=2, thick=.009, mat=m['edge'], out=Z))

HEAD = 1.00      # middle of the axe head above the right hand, metres
def axe(b, m):
    k = dict(bind='prop.R', held=True); parts = []; g = np.random.default_rng(2)
    P = np.array([(.028, .085), (.110, .070), (.175, .100), (.225, .185), (.262, .345), (.345, .215), (.392, .075), (.400, -.060), (.372, -.200), (.292, -.360), (.236, -.215), (.180, -.115), (.110, -.075), (.028, -.085)]); P = P * A(1.10, 1.08); P = smooth_poly(P, 6, (0, 4, 9, 13)); P = ar.notch(P, [(.385, .012), (.44, .020), (.505, .010), (.57, .016), (.62, .008)], .016)
    prof = lambda d: .0010 + .0085 * np.clip(d / .042, 0, 1) - .0030 * sstep(.046, .054, d) + .0065 * sstep(.10, .16, d); K = knot()
    for s in (1, -1):
        w = lambda q: np.c_[q[:, 0], -q[:, 2] * (1 + 1.2 * np.exp(-(np.abs(q[:, 0]) - .03) / .05)), q[:, 1] + HEAD]; Q = P * [s, 1] if s > 0 else (P * [-1, 1])[::-1]; h = slab(Q, name=f'axehead{s}', prof=prof, bevel=.05, warp=w, mat=m['blade'], lo_step=.055, lo_inner=.10, dens=1.35, simp=.0035, **k)
        out = P; c_ = out.mean(0); cx = A(.215 * s, 0, HEAD); inner = Emblem([[((x - .215) / .30, y / .30) for x, y in shrink(P, .050)]], box=1.3); h.emblem(inner, cx, X * s, Z, .30, h=-.0012, mat=m['panel'], n=FRONT * 1., depth=9., wear=0.); h.emblem(K, A(.225 * s, 0, HEAD), X * s, Z, .175, h=.0022, mat=m['edge'], n=FRONT, depth=9., wear=.5)
        ed = shrink(P, .044); h.line(np.c_[ed[:, 0] * s, np.full(len(ed), -.011), ed[:, 1] + HEAD], .005, -.0022); parts.append(h)
    # haft: wood, leather, brass rings, iron socket
    zz = np.linspace(-.40, .86, 9); parts.append(bar(np.c_[zz * 0, zz * 0, zz], .0275 + .0015 * g.normal(size=9), name='haft', n=8, k=5, mat=m['wood'], **k)); wr = bar(np.c_[np.zeros(6), np.zeros(6), np.linspace(-.13, .60, 6)], [.0325], name='haftwrap', n=8, k=3, mat=m['lea'], **k)
    for z in np.arange(-.11, .58, .030): wr.line([(np.cos(t) * .033, np.sin(t) * .033, z + t / 6.283 * .030) for t in np.linspace(0, 6.283, 14)], .006, -.003)
    parts.append(wr); parts.append(merge('haftrings', [am.lathe([(.030, -.012), (.039, -.008), (.041, 0), (.039, .008), (.030, .012)], n=8, c=(0, 0, z), mat=m['brass'], **k) for z in (-.33, -.14, .64)], k['bind'], held=True))
    so = bar([(0, 0, .74), (0, 0, .80), (0, 0, .90), (0, 0, 1.12), (0, 0, 1.17)], [.040, .050, .054, .054, .044], name='socket', n=8, k=4, mat=m['dark'], squash=.72, **k)
    for z in (.80, 1.125): so.line([(np.cos(t) * .054, np.sin(t) * .054, z) for t in np.linspace(0, 6.283, 40)], .018, .004, m['edge'])
    so.dots([(x, y, z) for z in (.89, 1.03) for x, y in ((0, -.053), (0, .053))], .014, .007, m['edge']); so.emblem(K, A(0, -.052, .96), X, Z, .045, h=-.002, mat=m['edge'], n=FRONT, depth=.03); parts.append(so)
    parts.append(am.lathe([(.046, 1.165), (.050, 1.185), (.036, 1.215), (.040, 1.235), (.022, 1.275), (.001, 1.330)], name='axetop', n=8, mat=m['edge'], **k)); parts.append(am.lathe([(.001, -.545), (.030, -.490), (.046, -.440), (.034, -.400), (.030, -.385)], name='pommel', n=8, mat=m['iron'], **k))
    return ar.in_hand(b, 'R', parts, roll=ROLL)
ROLL = 0.
def shrink(P, d):
    "outline moved inwards by d (level set of the distance)"
    from skimage.measure import find_contours
    lo, hi = P.min(0) - .02, P.max(0) + .02; s = .004; x = np.arange(lo[0], hi[0], s); y = np.arange(lo[1], hi[1], s); G = np.stack(np.meshgrid(x, y, indexing='ij'), -1).reshape(-1, 2); D = hard._polysd(P, G).reshape(len(x), len(y)); C = max(find_contours(D, d), key=len); return C * s + lo

# ------------------------------------------------------------------ clips
G = dict(hips=(0, -.01, -.075), hipr=(6, 0, 16), spine=(3, 0, 0), chest=(3, 0, -2), footR=(.06, .17, 0), footL=(.09, -.18, 0), fpR=(0, 8), fpL=(0, 26), kneeR=(.28, 1), kneeL=(.6, 1),
         handR=(.05, .52, -.60), wdR=(-.80, .10, .60), elR=(.95, -.35, -.35), handL=(0, .5, -.5), second=(1,), grip2=(.42,), elL=(.95, -.1, -.6), head=(-4, 0, -8))
put, add = moves.put, moves.add
def attack(st, D):
    return {0: st, .18 * D: put(st, hips=(.02, -.09, -.09), hipr=(-2, 0, 36), spine=(-6, 0, 6), chest=(-8, 0, 12), handR=(-.43, .77, .14), wdR=(-.64, -.26, .72), elR=(.9, .3, -.2), elL=(1, .1, .1), head=(0, 0, -26), footR=(.06, .20, .03)),
            .31 * D: put(st, hips=(.02, -.11, -.02), hipr=(-10, 0, 40), spine=(-12, 0, 8), chest=(-16, 0, 14), handR=(-.43, .64, .70), wdR=(-.32, -.78, .54), elR=(.9, .3, .2), elL=(1, .2, .4), head=(6, 0, -30), footR=(.06, .26, .10), fpR=(-12, 8), fpL=(16, 26)),
            .40 * D: put(st, hips=(-.02, .19, -.22), hipr=(20, 0, 2), spine=(14, 0, -4), chest=(15, 0, -6), handR=(-.22, .86, -.10), wdR=(-.16, .97, .10), elR=(.9, 0, -.3), elL=(.9, 0, -.3), head=(-18, 0, 2), footR=(.07, .42, 0), fpR=(0, 8), fpL=(24, 20)),
            .47 * D: put(st, hips=(-.03, .21, -.31), hipr=(27, 0, -6), spine=(18, 0, -5), chest=(19, 0, -8), handR=(-.20, .78, -.34), wdR=(-.08, .97, .10), elR=(.9, 0, -.2), elL=(.9, 0, -.2), head=(-26, 0, 6), footR=(.07, .42, 0), fpR=(0, 8), fpL=(28, 20)),
            .60 * D: dict(hips=(-.03, .205, -.30), hipr=(26, 0, -6), chest=(18, 0, -8), handR=(-.20, .77, -.33)),
            .78 * D: put(st, hips=(0, .10, -.17), hipr=(14, 0, 8), spine=(9, 0, -2), chest=(9, 0, -3), handR=(-.10, .66, -.40), wdR=(-.52, .62, .52), head=(-10, 0, -4), footR=(.07, .30, .03)), D: st}
def cast(st, D):
    "Axtwirbel / Kriegsschrei: coils, one full turn with the axe at arm's length, ends in a roar with the axe held high"
    sp = dict(hips=(0, .02, -.17), spine=(4, 0, -4), chest=(3, 0, -8), handR=(-.24, .84, -.28), wdR=(-.42, .90, .16), elR=(.9, .1, -.3), elL=(.9, .1, -.3), look=(.35,), head=(-10, 0, -10)); y = lambda a, p=9: (p, 0, a)
    k = {0: st, .17 * D: put(st, hips=(.02, -.06, -.17), hipr=y(52, 8), spine=(4, 0, 9), chest=(2, 0, 14), handR=(-.26, .74, -.32), wdR=(-.93, .10, .10), head=(-8, 0, -34), look=(.6,))}
    for t, a in ((.27, 0), (.34, -75), (.40, -150), (.47, -230), (.54, -298), (.60, -334)): k[t * D] = put(st, hipr=y(a, 10 if t < .5 else 6), **sp)
    ro = dict(hips=(0, .03, -.05), hipr=(-7, 0, -338), spine=(-9, 0, 0), chest=(-15, 0, 0), handR=(.30, .40, .52), wdR=(.02, .22, .97), elR=(.95, -.1, .1), handL=(.62, .28, -.30), wdL=(.2, .7, .6), elL=(.8, -.6, -.3), second=(0,), head=(-13, 0, 0), look=(1,), footR=(.12, .14, 0), footL=(.14, -.14, 0))
    k[.72 * D] = put(st, **ro); k[.86 * D] = put(st, **{**ro, 'chest': (-13, 0, 3), 'head': (-15, 0, 5), 'handR': (.31, .40, .55)}); k[D] = put(st, hipr=(st['hipr'][0], 0, st['hipr'][2] - 360)); return k
def ult(st, D):
    "Erdspalter: gathers, leaps with the axe overhead, splits the ground, roars over the crack"
    top = dict(spine=(-13, 0, 2), chest=(-18, 0, 2), handR=(-.40, .50, .79), wdR=(-.10, -.89, .45), elR=(1, .2, .3), elL=(1, .2, .3)); low = dict(spine=(20, 0, 0), chest=(20, 0, 0), handR=(-.36, .74, -.36), wdR=(-.02, .97, .16), elR=(.9, 0, 0), elL=(.9, 0, 0), footR=(.14, .30, 0), footL=(.16, -.24, 0), fpL=(34, 22), kneeL=(.7, 1))
    return {0: st, .13 * D: put(st, hips=(0, -.05, -.26), hipr=(20, 0, 10), spine=(12, 0, 0), chest=(10, 0, 4), handR=(-.12, .60, -.48), wdR=(-.70, .30, .50), head=(4, 0, -4)), .26 * D: put(st, hips=(0, -.06, .06), hipr=(-9, 0, 6), head=(-6, 0, 0), footR=(.08, .16, .06), footL=(.10, -.16, .03), fpR=(22, 8), fpL=(30, 24), **top),
            .335 * D: put(st, hips=(0, .06, .22), hipr=(-10, 0, 2), head=(-2, 0, 0), footR=(.10, .24, .30), footL=(.12, -.22, .24), fpR=(20, 8), fpL=(50, 20), **{**top, 'handR': (-.41, .28, .88)}), .40 * D: put(st, hips=(0, .14, -.38), hipr=(26, 0, 0), head=(-22, 0, 0), **low), .47 * D: put(st, hips=(0, .15, -.44), hipr=(29, 0, 0), head=(-26, 0, 0), **low), .58 * D: put(st, hips=(0, .15, -.42), hipr=(27, 0, 0), head=(-30, 0, 0), **low),
            .74 * D: put(st, hips=(0, .08, -.16), hipr=(2, 0, 6), spine=(-6, 0, 0), chest=(-11, 0, 0), handR=(.20, .56, -.46), wdR=(-.20, .93, .02), second=(0,), handL=(.70, .18, -.10), wdL=(.2, .5, .8), elL=(.7, -.7, -.3), elR=(.9, -.4, -.2), head=(-18, 0, 0), footR=(.12, .28, 0), footL=(.14, -.20, 0)), .87 * D: dict(chest=(-13, 0, 3), head=(-20, 0, -5), handL=(.72, .18, -.06)), D: st}
moves.STANCE['warlord'] = G; moves.ATTACK['warlord'] = attack; moves.CAST['warlord_cast'] = cast; moves.CAST['warlord_ult'] = ult
moves.RUNPOSE['warlord'] = (((.02, .54, -.52), (.02, .06, .05), (-.80, .16, .56), (.05, .06, .09)), None)
JAW = {   # degrees beyond the closed mouth over the clip (0..1)
 'idle': ([0, .5, .8, 1], [1, 3.5, 1, 1]), 'walk': ([0, .25, .5, .75, 1], [5, 8, 5, 8, 5]), 'attack': ([0, .20, .33, .42, .58, .8, 1], [1, 2, 24, 30, 20, 4, 1]), 'death': ([0, .12, .5, .75, 1], [1, 30, 20, 10, 13]),
 'cast': ([0, .15, .26, .55, .68, .90, 1], [1, 6, 22, 24, 40, 38, 1]), 'ult': ([0, .12, .27, .38, .50, .62, .74, .92, 1], [1, 4, 32, 34, 14, 12, 40, 38, 1])}
def orbit(c, ch, D):
    "feet of the full turn: each foot waits, lifts, and swings around the body"
    b = c.body; J = b.J; leg = np.linalg.norm(J['thigh.L'] - J['knee.L']) + np.linalg.norm(J['knee.L'] - J['ankle.L']); n = len(ch['hips']); t = np.arange(n) / (n - 1); st = {S: np.array(G['foot' + S], float) for S in 'LR'}
    ks = {'L': ([0, .20, .31, .43, .54, .60, .68, 1], [0, 0, -165, -165, -330, -330, -360, -360]), 'R': ([0, .24, .27, .38, .49, .60, .66, 1], [0, 0, 0, -235, -235, -360, -360, -360])}
    from scipy.interpolate import PchipInterpolator as PC
    for S in 'LR':
        sx = 1 if S == 'L' else -1; a = PC(*ks[S])(t); v = np.abs(np.gradient(a)); lift = .09 * np.clip(v / 14, 0, 1); an = J['ankle.' + S]; f0 = ch['foot' + S].copy(); f0 = np.where((t < .70)[:, None], st[S], f0)
        for i in range(n): p = an * [1, 1, 0] + A(f0[i, 0] * sx, -f0[i, 1], 0) * leg; q = rot(Z, a[i]) @ p; e = (q - an * [1, 1, 0]) / leg; ch['foot' + S][i] = (e[0] * sx, -e[1], f0[i, 2] + lift[i])
        ch['fp' + S][:, 1] = G['fp' + S][1] + a * sx
TURN = {'attack': ([0, .10, .28, .72, 1], [0, 10, 90, 90, 0]), 'ult': ([0, .10, .24, .60, .76, 1], [0, 10, 90, 90, 0, 0])}      # the axe turns in the hands so that the edge leads the blow
def reach(c, ch):
    "pulls the axe towards the off hand where the left arm is too short for the haft"
    from kit.anim import Solver
    S = Solver(c); b = c.body; g = b.hand_frame('R')[3]; arm = np.linalg.norm(b.J['shoulder.L'] - b.J['elbow.L']) + np.linalg.norm(b.J['elbow.L'] - b.J['wrist.L']); mv = np.zeros((len(ch['hips']), 3))
    for f in range(len(mv)):
        if ch['second'][f][0] < .98: continue
        h0 = ch['handR'][f].copy()
        for _ in range(8):
            W, P = S.pose(ch, f); e = P['prop.L'] - (P['prop.R'] + W['prop.R'] @ g * G['grip2'][0] * arm); mv[f] = ch['handR'][f] - h0
            if np.linalg.norm(e) < .006: break
            ch['handR'][f] = ch['handR'][f] + (W['chest'] @ S.arm_axes('R')).T @ e / arm * .9
        mv[f] = ch['handR'][f] - h0; ch['handR'][f] = h0
    from scipy.ndimage import gaussian_filter1d; ch['handR'] = ch['handR'] + gaussian_filter1d(mv, 1., axis=0)
def lay(c, ch):
    "last frame of the death: hand and axe head lowered until the axe lies on the ground"
    from kit.anim import Solver, _settle
    S = Solver(c); b = c.body; g = b.hand_frame('R')[3]; f = len(ch['hips']) - 1; arm = np.linalg.norm(b.J['shoulder.L'] - b.J['elbow.L']) + np.linalg.norm(b.J['elbow.L'] - b.J['wrist.L'])
    for _ in range(14):
        W, P = S.pose(ch, f); _settle(S, [(W, P)]); C = W['chest'] @ S.arm_axes('R'); z = P['prop.R'][2]; w = W['prop.R'] @ g
        ch['handR'][f] += C.T @ Z * np.clip(.17 - z, -.06, .06) / arm; ch['wdR'][f] = C.T @ unit(unit(w * A(1, 1, 0)) + Z * (.07 - z) / HEAD)
    return ch['handR'][f].copy(), ch['wdR'][f].copy()
def ground(c, ch, low=.02):
    "lifts the axe where its head would sink into the floor"
    from kit.anim import Solver
    S = Solver(c); b = c.body; cc, d, p, g = b.hand_frame('R')
    for f in range(len(ch['hips'])):
        for _ in range(40):
            W, P = S.pose(ch, f); Rp = W['prop.R']; ax = Rp @ g; e = Rp @ rot(g, ch['_turn'][f]) @ np.cross(np.cross(g, d), g); hd = P['prop.R'] + ax * HEAD; z = hd[2] - max(.40 * abs(e[2]), .30 * abs(e[2]) + .35 * abs(ax[2]), .33 * abs(ax[2]))
            if z >= low: break
            C = W['chest'] @ S.arm_axes('R'); ch['wdR'][f] = unit(unit(ch['wdR'][f]) + C.T @ Z * np.clip((low - z) * .8, .01, .12))
def custom(c):
    from scipy.spatial.transform import Rotation; g = c.body.hand_frame('R')[3]
    def ed(n, ch):
        k = len(ch['hips']); t = np.arange(k) / (k - 1); from scipy.interpolate import PchipInterpolator as PC
        jt, jv = JAW[n]; v = JAW_SHUT + PC(jt, jv)(t)
        if n in ('cast', 'ult'): v = v + 2.0 * np.sin(t * k * 1.9) * (v > JAW_SHUT + 30)          # the roar trembles
        ch['bone:jaw'] = np.c_[v, v * 0, v * 0]
        if n == 'cast': orbit(c, ch, 1)
        tw = PC(*TURN[n])(t) if n in TURN else v * 0; ch['_turn'] = tw
        if n == 'death':       # the axe falls flat beside him
            q = sstep(.42, .72, t)[:, None]; tg = {'handR': A(.80, -.38, .12), 'wdR': A(.62, -.02, .78), 'elR': A(.7, -.1, -.7)}; o_ = {n_: ch[n_].copy() for n_ in tg}
            for n_ in tg: ch[n_] = o_[n_] * (1 - q) + tg[n_] * q
            tg['handR'], tg['wdR'] = lay(c, ch)
            for n_ in tg: ch[n_] = o_[n_] * (1 - q) + tg[n_] * q
            from kit.anim import Solver; S = Solver(c); W, _ = S.pose(ch, k - 1); d = c.body.hand_frame('R')[1]; x = unit(d - g * (d @ g)); tw = min(np.arange(-90, 91, 3), key=lambda a: abs((W['prop.R'] @ rot(g, a) @ x)[2])) * q[:, 0]; ch['_turn'] = tw
        if n in TURN: reach(c, ch); ground(c, ch); reach(c, ch); ground(c, ch)
        if n == 'cast': reach(c, ch)
        if n in TURN or n == 'death': ch['bone:prop.R'] = np.array([Rotation.from_matrix(rot(g, a)).as_euler('xyz', degrees=True) for a in tw])
        del ch['_turn']
        return ch
    return ed
def report(c, cl):
    R_, P_ = cl['death'].world; i = c.rig.names.index('prop.R'); g = c.body.hand_frame('R')[3]; print('death: grip z %.2f, axe head z %.2f' % (P_[-1, i, 2], (P_[-1, i] + R_[-1, i] @ g * HEAD)[2])); return cl
def clips(c): return report(c, moves.make(c, 'warlord', walk=4.7, attack=1.2, death='back', cast='warlord_cast', ult='warlord_ult', heavy=.6, lean=13, custom=custom(c), cast_s=1.5, ult_s=1.8, idle_s=2.4))
if __name__ == '__main__': kit_main(make, clips, team='#A3262B')
