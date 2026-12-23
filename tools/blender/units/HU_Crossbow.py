"""HU_Crossbow: hooded marksman.  Deep hood and wound scarf in team colour, one engraved plate pauldron, bolt bandolier, hip quiver, quilted trousers, high strapped boots.
The crossbow is a working machine: the string snaps forward and the bolt leaves at the hit frame, both come back while he spans it (bones 'string' and 'bolt')."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves
from kit.main import kit_main

SPAN, ZF, NUT, YB, BRACE = .325, .335, .050, .036, .165        # half span, bow position, nut, height of the bolt channel, string at rest (all in H)

def scroll():
    "engraved acanthus scroll for plates, box -1..1"
    P = []
    for s in (1, -1):
        P.append(emblem.taper([(0, -.9), (.10 * s, -.45), (.42 * s, -.20), (.62 * s, .12), (.42 * s, .36), (.22 * s, .20), (.34 * s, .06)], [.03, .055, .06, .055, .045, .035, .012]))
        P.append(emblem.taper([(.10 * s, -.45), (.30 * s, -.62), (.52 * s, -.55)], [.04, .05, .005])); P.append(emblem.taper([(.60 * s, .10), (.86 * s, .16), (.90 * s, .42)], [.04, .05, .005])); P.append(emblem.taper([(.05 * s, -.30), (.16 * s, .20), (.10 * s, .62), (0, .92)], [.02, .05, .05, .01]))
    return emblem.Emblem(P)

def crossbow(b, r, m):
    "own weapon.  local axes: x across, y up, z toward the enemy; grip of the right hand at the origin"
    H = b.H; k = dict(bind='prop.R', held=True); W, S, L, G, B, ST, F = m['wood'], m['steel'], m['leather'], m['gold'], m['bow'], m['string'], m['fletch']; out = []; q = lambda *P: np.array(P) * H
    prof = q((-.225, -.052), (-.232, .018), (-.215, .034), (-.150, .030), (-.085, .012), (-.040, .012), (.012, .026), (.050, .030), (ZF + .012, .030), (ZF + .020, .010), (ZF + .006, -.010), (.22, -.012), (.13, -.020), (.075, -.018), (.045, -.012), (-.035, -.012), (-.090, -.016), (-.150, -.030))
    st = hard.slab(prof, name='stock', thick=.040 * H, bevel=.010 * H, edge=.012 * H, warp=lambda v: np.c_[v[:, 2], v[:, 1], v[:, 0]], mat=W, lo_step=.10 * H, lo_inner=1., simp=.003, dens=1.5, **k); out.append(st)
    for sx in (1, -1):      # carved panel lines and silver inlay on the fore-stock, chequered grip
        x = sx * .020 * H; st.line(q(*[(0, y, z) for z, y in ((.085, -.004), (.20, .000), (.30, .004), (.30, .018), (.10, .017), (.085, -.004))]) + A(x, 0, 0), .0045, -.0022); st.line(q((0, .010, .115), (0, .007, .15), (0, .012, .19), (0, .008, .235), (0, .011, .28)) + A(x, 0, 0), .006, .0012, G, taper=True)
        st.line(q((0, -.030, -.210), (0, -.010, -.185), (0, .016, -.205)) + A(x, 0, 0), .005, .0012, G); [st.line(q((0, .010 - .0, z), (0, -.012, z + .012)) + A(x, 0, 0), .0022, -.0011) for z in np.linspace(-.075, -.02, 7)]
    out.append(hard.slab(q((-.030, -.018), (.030, -.018), (.030, .018), (-.030, .018)) * [1.45, .78], name='butt', thick=.014 * H, bevel=.004 * H, edge=.004 * H, warp=lambda v: np.c_[v[:, 1], v[:, 0] - .010 * H, v[:, 2] - .232 * H], mat=S, lo_step=.2, lo_inner=1., simp=.001, **k))
    # steel rail with the bolt channel, nut housing, sear nut, trigger, sight
    rail = hard.slab(q((-.013, .055), (.013, .055), (.013, ZF - .004), (-.013, ZF - .004)), name='rail', thick=.014 * H, bevel=.002 * H, edge=.005 * H, warp=lambda v: np.c_[v[:, 0], v[:, 2] + .0325 * H, v[:, 1]], mat=S, lo_step=.4, lo_inner=1., simp=.001, dens=1.3, **k); rail.line(q((0, .040, .058), (0, .040, ZF)), .010, -.004); out.append(rail)
    hs = hard.slab(q((.012, -.016), (.082, -.016), (.082, .034), (.060, .041), (.030, .041), (.012, .030)), name='lock', thick=.050 * H, bevel=.004 * H, edge=.021 * H, warp=lambda v: np.c_[v[:, 2], v[:, 1], v[:, 0]], mat=S, lo_step=.2, lo_inner=1., simp=.001, dens=1.4, **k); hs.trim(.0035 * H, .0014, G)
    for sx in (1, -1): hs.dots(q((sx * .025, .012, .026), (sx * .025, .012, .068)), .0075, .004, G); hs.dots(q((sx * .025, .012, .047)), .013, .003, S); hs.line(q((sx * .025, .012, .047), (sx * .025, .027, .047)), .005, -.002)
    out.append(hs); out.append(am.lathe([(.001, -.010 * H), (.0125 * H, -.010 * H), (.0125 * H, .010 * H), (.001, .010 * H)], 'prop.R', 'nut', n=6, axis=X, c=q(0, .036, NUT - .010), mat=G, held=True))
    out.append(hard.bar(q((0, -.012, .030), (0, -.030, .024), (0, -.044, .004), (0, -.046, -.040), (0, -.040, -.085)), q(.0055, .005, .0048, .0045, .003), name='trigger', n=5, k=5, mat=S, up=X, flat=1.4, **k))
    out.append(hard.slab(q((-.020, .0), (.020, .0), (.020, .020), (.012, .026), (.006, .012), (-.006, .012), (-.012, .026), (-.020, .020)), name='sight', thick=.006 * H, bevel=.002 * H, edge=.002 * H, warp=lambda v: np.c_[v[:, 0], v[:, 1] + .038 * H, v[:, 2] + .012 * H], mat=S, lo_step=.1, lo_inner=1., simp=.001, **k))
    # the prod: thick recurved bow, wood with steel back plates, bindings, forged tips
    t = np.linspace(-1, 1, 15); zz = lambda t: (ZF - .006 - .105 * np.abs(t) ** 1.7 + .030 * sstep(.80, 1., np.abs(t))) * H; Pb = np.c_[t * SPAN * H, np.full(15, .022 * H), zz(t)]
    out.append(hard.bar(Pb, np.interp(np.abs(t), [0, .15, .8, 1], [.0135, .0145, .0100, .0065]) * H, name='bow', n=8, k=14, flat=1.9, up=Z, mat=B, dens=1.5, squash=.75, **k)); bow = out[-1]
    for u in (.16, .34, .52, .70):      # sinew bindings painted and raised on the limbs
        for s in (1, -1): x0 = s * u * SPAN * H; bow.region(lambda P, x0=x0: None if P is None else np.zeros(len(P)), None) if False else None
    for s in (1, -1):
        tip = np.array([s * SPAN * H, .022 * H, zz(1.)]); out.append(hard.bar([tip + q(-s * .028, 0, .002), tip, tip + q(s * .016, .0, .010), tip + q(s * .020, .0, .026)], q(.0115, .0125, .0100, .0045), name='limbtip', n=6, k=3, flat=1.5, up=Z, mat=S, **k))
        for u, w in ((.13, .022), (.44, .016), (.72, .014)): c = np.array([s * u * SPAN * H, .022 * H, np.interp(u, np.abs(t[7:]), Pb[7:, 2])]); d = unit(np.array([1, 0, (zz(np.array([u + .04])) - zz(np.array([u - .04])))[0] / (.08 * SPAN * H)])) if s > 0 else unit(np.array([1, 0, -(zz(np.array([u + .04])) - zz(np.array([u - .04])))[0] / (.08 * SPAN * H)])); rr = np.interp(u, [0, .15, .8, 1], [.0135, .0145, .0100, .0065]) * 1.18; out.append(hard.bar([c - d * w * .5 * H, c + d * w * .5 * H], [rr * H], name='limbband', n=8, k=1, flat=1.75, up=Z, squash=.75, mat=S if u != .44 else L, hi_n=28, **k))
    for x in (-.026, .026): out.append(hard.bar(q((x, .000, ZF - .030), (x, .000, ZF + .014), (x, .040, ZF + .014), (x, .040, ZF - .030)), [.0058 * H], name='bridle', n=5, k=4, mat=S, up=X, **k))
    # stirrup: forged D ring
    a = np.linspace(-.1, np.pi + .1, 9); out.append(hard.bar(np.r_[q((.030, .010, ZF + .010)), np.c_[np.cos(a) * .040, np.full(9, .008), ZF + .036 + np.sin(a) * .058] * H, q((-.030, .010, ZF + .010))], q(.0068, .0062, .0075, .0088, .0075, .0062, .0068), name='stirrup', n=6, k=10, mat=S, up=Y, flat=1.3, **k))
    # spanning lever folded on top of the butt
    out.append(hard.bar(q((.024, .020, .040), (.026, .036, -.010), (.026, .046, -.090), (.018, .046, -.175)), q(.0060, .0070, .0055, .0065), name='goatfoot', n=5, k=4, mat=S, up=X, flat=1.3, **k)); out.append(hard.bar(q((-.024, .020, .040), (-.026, .036, -.010), (-.026, .046, -.090), (-.018, .046, -.175)), q(.0060, .0070, .0055, .0065), name='goatfoot2', n=5, k=4, mat=S, up=X, flat=1.3, **k)); out.append(hard.bar(q((-.026, .046, -.175), (.026, .046, -.175)), [.0062 * H], name='goatbar', n=5, k=1, mat=L, **k))
    # leather binding on the fore-stock where the left hand holds
    out.append(hard.bar(q((0, .004, .150), (0, .004, .225)), [.0215 * H], name='wrap', n=8, k=1, mat=L, squash=.6, up=Y, flat=1.12, **k)); [out[-1].line(q(*[(np.cos(x) * .028, .004 + np.sin(x) * .026, .152 + (x / 6.283 + i) * .010) for x in np.linspace(0, 6.283, 14)]), .0028, -.0014) for i in range(7)]
    # string: two halves meeting at the nut; the middle belongs to its own bone
    for s in (1, -1): c1 = np.array([0, .043 * H, NUT * H]); p0 = np.array([s * (SPAN + .012) * H, .024 * H, zz(1.) + .012 * H]); w = lambda V, p0=p0, c1=c1: (lambda x: {'string': x, 'prop.R': 1 - x})(np.clip((V - to(p0)) @ (to(c1) - to(p0)) / ((c1 - p0) @ (c1 - p0)), 0, 1)); out.append(hard.bar([p0, c1], [.0030 * H], w, 'string', n=4, k=1, mat=ST, held=True))
    # bolt with steel bodkin and vanes
    zb = ZF + .060; kb = dict(bind='bolt', held=True); out.append(hard.bar(q((0, .044, NUT + .004), (0, .044, zb)), [.0062 * H], name='boltshaft', n=5, k=1, mat=W, **kb)); out.append(hard.bar(q((0, .044, zb - .012), (0, .044, zb + .008), (0, .044, zb + .022), (0, .044, zb + .062)), q(.0075, .0085, .0135, .0008), name='bodkin', n=4, k=3, mat=S, **kb))
    for an in (90, 210, 330): d = A(np.cos(np.radians(an)), np.sin(np.radians(an)), 0); out.append(hard.slab(q((.008, .0), (.020, .008), (.085, .0), (.085, -.004), (.008, -.004)), name='vane', thick=.003 * H, bevel=.001, edge=.001, warp=lambda v, d=d: q((0, .044, NUT)) + Z * v[:, :1] + d * (v[:, 1:2] * 1.9 + .005 * H) + np.cross(d, Z) * v[:, 2:], mat=F, lo_step=.3, lo_inner=1., simp=.001, **kb))
    c, d, p, g = b.hand_frame('R'); R = np.stack([d, np.cross(g, d), g], 1) @ rot(Z, -10); to_ = lambda v: R @ np.asarray(v, float) + c; TO.append(to_); r.R_ = R; r.tip = to_(q(0, .044, zb + .062))
    return [o.xf(R, c) for o in out], R
TO = []; to = lambda v: TO[-1](v)

def bolt(p, d, L, bind, m, i, r=.0055):
    d = unit(d); return [hard.bar([p, p + d * L * .82], [r], bind, f'qb{i}', n=4, k=1, mat=m['shaft'], keep='all'), hard.bar([p + d * L * .52, p + d * L * .60, p + d * L * .92, p + d * L], np.array([.8, 2.9, 3.0, 1.2]) * r, bind, f'qf{i}', n=3, k=3, mat=m['fletch'], keep='all')]

def make(draft=False):
    b = Body(1.80, 'human', legsp=2.6, sh=.134, arm=1.30, leg=1.30, wa=1.04, ch=1.16, hd=1.12, hand=1.26, foot=1.16, nk=1.2); c = Character('HU_Crossbow', b, draft=draft); r = c.rig; H = b.H; J = b.J
    skin = c.mat('skin', col='#A97A5D', crease=.62, light=1.08); eye = c.mat('eye', iris='#46606A', white='#B9B0A0', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)]); teeth = c.mat('bone'); mouth = c.mat('skin', col='#6E4338'); c.alias = {250: eye, 251: teeth, 252: mouth}
    steel = c.mat('steel', col='#868E99', dent=1.3); dsteel = c.mat('steel', col='#5F656E', rough=.42, rust=.12); gold = c.mat('gold', col='#A8854A'); mail = c.mat('mail'); lea = c.mat('leather', col='#43321F', light='#7C6750'); dlea = c.mat('leather', col='#2D221A', light='#6B5946'); blea = c.mat('leather', col='#48311F', light='#80674C', wear=1.2)
    team = c.mat('cloth', team=1, weave=.8); tquilt = c.mat(channels); sleeve = c.mat('quilt', col='#3D3833', size=.042, depth=.005); silver = c.mat('steel', col='#C3C6CB', rough=.38, metal=.75, dent=.3); sole = c.mat('leather', col='#241A14'); dark = c.mat('cloth', col='#1C1D22')
    wood = c.mat('wood', col='#4C3623', light='#8E7352'); bow = c.mat('wood', col='#3F2C1D', light='#86694A'); string = c.mat('plain', col='#CFC4A6'); shaft = c.mat('wood', col='#8A6C48'); fletch = c.mat('cloth', col='#B9B1A2'); M = dict(wood=wood, steel=dsteel, leather=dlea, gold=silver, bow=bow, string=string, fletch=fletch, shaft=shaft)
    fal = emblem.falcon(); scr = scroll()
    # ---- body: head in full detail, quilted sleeves and trousers with folds
    f = b.sculpt(h=.0055 if not draft else .009, hands=None, skin=skin)
    kz = J['knee.L'][2]; f.displace(lambda P: (.007 + .005 * np.sin((P[..., 2] - kz) / .021 + 2.2 * np.sin(P[..., 0] * 30)) * sstep(.12, .03, np.abs(P[..., 2] - kz - .085))) * sstep(.52 * H, .46 * H, P[..., 2]) * sstep(kz - .06, kz, P[..., 2]))
    m = f.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0026 if not draft else .0045)]); below = m.V[:, 2] < b.T(0, 0, .845)[2]; arms = np.abs(m.V[:, 0]) > .125 * H; z = m.V[:, 2]
    m.at['mat'] = np.where(below, np.where((z < .50 * H) & ~arms, tquilt, sleeve), m.at['mat']); b.limb_uv(m); p = Part('body', m, 'skin', tris=1850, keep='cull', dens=.85); hz = b.h(0, 0, -.02)[2]; p.src = f.mesh(); p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 1.9)]; p.weight = lambda V: 1 + 1.4 * (V[:, 2] > hz)
    h0 = b.h(0, 0, 0); u = b.hs                                                                                                                                          # stubble, scar
    def stubble(P): q = (P - h0) / u; return sstep(.33, .20, q[:, 2] + .25 * np.abs(q[:, 0])) * sstep(-.05, .06, q[:, 2]) * (q[:, 1] < -.05) * (.62 + .2 * noise(P, .004)) * (1 - .8 * np.exp(-((q[:, 0] / .085) ** 2 + ((q[:, 2] - .205) / .03) ** 2)))
    p.region(stubble, tint=(.50, .47, .47)); p.region(lambda P: (lambda q: np.exp(-(((np.abs(q[:, 0]) - .12) / .10) ** 2 + ((q[:, 2] - .585) / .030) ** 2)) * (q[:, 1] < -.2))((P - h0) / u), tint=(.38, .33, .30)); p.region(lambda P: (lambda q: sstep(.52, .80, q[:, 2]) * (q[:, 2] < 1.2) * (q[:, 1] < .3))((P - h0) / u), tint=(.50, .46, .46)); p.line([b.h(-.20, -.42, .44), b.h(-.17, -.45, .34), b.h(-.15, -.45, .25)], .005, -.0016, tint=(1.12, .86, .80), taper=True)
    p.crop(lambda C: (C[:, 2] < kz - .105) | ((np.abs(C[:, 0]) > .285 * u) & (C[:, 1] > b.h(0, -.12, 0)[1]) & (np.abs(C[:, 2] - b.h(0, 0, .43)[2]) < .20 * u))); c.add(p)          # hidden: legs in the boots, ears under the hood
    r.chain('tabF', 'hips', [(0, -.120, .565 * H), (0, -.150, .52 * H), (0, -.160, .46 * H)], stiff=.35); r.chain('tabB', 'hips', [(0, .125, .565 * H), (0, .150, .52 * H), (0, .160, .46 * H)], stiff=.35)
    st0 = b.T(-.062, .098, .838); r.chain('scarf', 'chest', [st0, st0 + A(-.01, .05, -.14), st0 + A(-.02, .07, -.29)], stiff=.30)
    r.add('string', 'prop.R', r.pos['prop.R'], None, 0); r.add('bolt', 'prop.R', r.pos['prop.R'], None, 0)
    # ---- mail, studded tunic, split skirt
    c.add(cl.ring_skirt(b, lambda V: skirt_w(r, V, H), .56, .400, off=(.010, .030), n_folds=7, depth=.005, mat=mail, nu=18, nv=3, name='mailskirt', dens=.85))
    top = c.add(ar.breastplate(b, team, z=(.835, .565), off=.013, keel=.004, waist=.004, thick=.006, nu=20, nv=7, name='tunic', add=lambda u_, v: cl.folds(u_, v, 9, .0095, 6, .1) + .003 * np.sin(u_ * 23 + v * 7))); W = top.W
    top.dots(np.concatenate([W(np.linspace(.04, .96, 26), np.full(26, v)) for v in (.36, .55, .74)]), .0062, .0040, silver); top.line(W(np.full(20, .5), np.linspace(.1, .98, 20)), .006, -.003); top.trim(.010, .0018, lea); top.region(lambda P: np.ones(len(P)), tint=(.80, .80, .82))
    D = lambda t, y: unit(A(np.sin(t), y * np.cos(t), 0)); tops = lambda t0, t1, y: [b.f.rays(np.array([[0, 0, .57 * H]]), D(t, y)[None], 0, .4, first=False)[0] * D(t, y) + A(0, 0, .572 * H) + D(t, y) * .024 for t in np.linspace(t0, t1, 9)]
    for y, n, spans in ((-1, 'tabF', ((-1.46, -.10), (.10, 1.46))), (1, 'tabB', ((-1.55, -.03), (.03, 1.55)))):
        for i, (t0, t1) in enumerate(spans):
            q = c.add(cl.panel(tops(t0, t1, y), [unit(D(t, y) * .30 - Z) for t in np.linspace(t0, t1, 9)], coat(r, n, H), L=.108 * H, name=f'{n}{i}', nu=6, nv=3, n_folds=1.6, depth=.010, flare=.10, mat=team, out=[D(t, y) for t in np.linspace(t0, t1, 9)], seed=3 + y + i, bulge=.012, dens=1.15, thick=.007)); q.trim(.014, .0022, lea); q.trim(.0022, .0014, silver, at=.0165)
            q.dots(np.concatenate([q.S(np.linspace(.17, .83, 5), np.full(5, v)) for v in (.38, .66)]) + 0, .0075, .0045, silver)
    # ---- belts, pouches, bandolier with bolts, quiver on his right hip
    c.add(ar.belt(b, lea, z=.612, w=.036, off=.022, buckle_mat=silver, thick=.009)); c.add(ar.belt(b, dlea, z=.566, w=.046, off=.030, tilt=.020, name='belt2', buckle_mat=gold, studs=silver))
    T = b.T; bp = [T(.080, 0, .858), T(.066, -.066, .81), T(0, -.08, .72), T(-.055, -.075, .655), T(-.088, 0, .608), T(-.055, .068, .655), T(0, .08, .725), T(.064, .066, .81)]
    s = c.add(hard.strap(bp, {'chest': .75, 'spine': .25}, b.f, w=.054, thick=.010, off=.031, mat=blea, closed=True, n=22, name='bandolier')); s.trim(.004, .0016, dlea, at=.002); Tn = unit(np.gradient(s.curve, axis=0)); Bn = np.cross(Tn, s.normals)
    for j, i in enumerate((12, 15, 18, 21, 24)):
        o = s.curve[i] + s.normals[i] * .017; d = Bn[i] * (1 if Bn[i][2] > 0 else -1); c.add(hard.bar([o - d * .050, o + d * .030, o + d * .050], [.0062, .0062, .0015], {'chest': .75, 'spine': .25}, f'cart{j}', n=5, k=2, mat=dsteel, keep='all')); c.add(hard.bar([o - d * .078, o - d * .046], [.0115, .0085], {'chest': .75, 'spine': .25}, f'cartf{j}', n=4, k=1, mat=fletch, keep='all')); c.add(hard.bar([o - Tn[i] * .014 + d * .006, o + s.normals[i] * .009 + d * .006, o + Tn[i] * .014 + d * .006], [.010], {'chest': .75, 'spine': .25}, f'cartl{j}', n=4, k=2, flat=.4, up=d, mat=dlea, keep='all'))
    qa = A(-.205, .070, .425 * H); qd = unit(A(-.26, .26, 1)); qw = {'hips': .75, 'thigh.R': .25}; F = frame(qd, X); L = .31
    qv = am.lathe([(.001, 0), (.040, .003), (.046, .03), (.060, L), (.052, L), (.048, L - .03)], qw, 'quiver', n=10, c=qa, axis=qd, mat=blea, dens=1.2); ring = lambda h_, rr: [qa + qd * h_ + (F[:, 0] * np.cos(t) + F[:, 1] * np.sin(t)) * rr for t in np.linspace(0, 6.3, 40)]; qv.line(ring(L - .018, .059), .030, .003, dlea); qv.line(ring(L * .42, .052), .020, .003, dlea); qv.line(ring(.02, .045), .030, .003, dsteel); qv.dots(ring(L - .018, .059)[::4], .0055, .003, silver); qv.emblem(fal, qa + qd * L * .68 + F @ A(-.6, -.6, 0) * .055, unit(np.cross(qd, unit(F @ A(-.7, -.7, 0)))), qd, .042, h=.002, mat=silver, n=unit(F @ A(-.7, -.7, 0)), depth=1.); c.add(qv); g = np.random.default_rng(5)
    for i in range(6): a = i * 2.4; o = (F[:, 0] * np.cos(a) + F[:, 1] * np.sin(a)) * .034 * (i / 5.) ** .5; c.add(bolt(qa + qd * (L - .05) + o, qd + o * g.uniform(1, 4), .20 * g.uniform(.85, 1.1), qw, M, i))
    c.add(hard.strap([qa + qd * L * .92 + A(.05, 0, 0), qa + qd * L * 1.1 + A(.075, -.03, .05), A(-.13, -.06, .575 * H)], qw, None, w=.022, thick=.006, mat=dlea, normal=A(-1, -.3, .2), n=3, name='qstrap'))
    c.add(am.pouch(b, blea, at=(.100, -.05, .528), size=(.078, .090, .050), trim=gold, name='pouch')); c.add(am.pouch(b, lea, at=(.075, .085, .530), size=(.085, .075, .045), trim=silver, name='pouch2'))
    # ---- arms: one engraved plate pauldron on the leading shoulder, layered leather on the other
    pa = c.add(ar.pauldron(b, 'L', steel, size=1.20, lames=3, trim=gold, flare=.012, collar=.026, wide=1.06)); cap = pa[0] if isinstance(pa, list) else pa; js = J['shoulder.L']; n = unit(A(.62, -.62, .62)); up = unit(Z - n * n[2]); cap.emblem(scr, js + n * .10, np.cross(up, n), up, .066, h=-.0016, mat=None, n=n, depth=2., wear=.1); boss(cap, gold, .012, base=steel)
    pr = c.add(ar.pauldron(b, 'R', blea, nu=10, size=1.0, lames=2, trim=dlea, flare=.006, ridge=.002, studs=silver)); boss(pr[0] if isinstance(pr, list) else pr, silver, .011, base=blea)
    for S in 'LR':
        lm, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.20, 1.02), off=.011, ridge=.004, flare=(.008, .008), front=ou, trim=gold, nu=10, nv=3, name='vambrace.' + S)); v = c.parts[-1]; v.line(v.W(np.linspace(0, 1, 40), np.full(40, .34)), .005, .0022, gold); v.line(v.W(np.linspace(0, 1, 40), np.full(40, .74)), .005, .0022, gold); v.dots(v.W(np.linspace(.06, .94, 8), np.full(8, .54)), .0055, .003, gold)
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=0, nu=8)); boss(c.parts[-1], gold, .007, base=steel); c.add(ar.glove(b, S, dlea, plate_mat=lea, tris=280))
        # ---- legs: poleyns, high boots with turned cuff and buckled straps
        c.add(ar.cop(b, 'knee', S, steel, gold, wing=0, r=.037, nu=9)); boss(c.parts[-1], gold, .008, base=steel)
        bt = c.add(ar.boot(b, S, blea, sole, top=.195, tris=395, cuff=.012, shaft=1.14)); a0, a1 = J['ankle.' + S], J['knee.' + S]
        td = unit(A(.22 * ar.side(S), -1, 0)); an = J['ankle.' + S]; dx = lambda P, an=an, td=td: ((P - an) @ td) / H; lo_ = lambda P: P[:, 2] > .016 * H
        bt.region(lambda P, an=an, td=td, dx=dx: ((np.abs(dx(P) + .55 * (P[:, 2] - an[2]) / H - .030) < .0085) & lo_(P)).astype(float), dlea, h=.0026); bt.region(lambda P, an=an, td=td, dx=dx: np.exp(-((dx(P) - .098 + .012 * ((P[:, 2] / H - .03) / .02) ** 2) / .0011) ** 2) * lo_(P), h=-.0020, tint=(.55, .55, .55)); bt.region(lambda P, an=an, td=td, dx=dx: np.exp(-((dx(P) - .102 + .012 * ((P[:, 2] / H - .03) / .02) ** 2) / .0009) ** 2) * lo_(P) * (np.sin(((P - an) @ np.cross(td, Z)) / .0011) > 0), h=.0010, tint=(1.35, 1.3, 1.2))
        bt.region(lambda P, an=an, td=td, dx=dx: np.exp(-((P[:, 2] - .013 * H) / .0016) ** 2), h=-.0018, tint=(.5, .5, .5)); bt.region(lambda P, an=an, td=td, dx=dx: np.exp(-(((P - an) @ np.cross(td, Z)) / .0022) ** 2) * (dx(P) < -.004) * (P[:, 2] > .03 * H), h=.0024, tint=(.75, .75, .75))
        shaftW = hard.Wrap(b.f, a1, a0, off=.0, n=(48, 24), relax=3)
        c.add(hard.plate(lambda u_, v: shaftW(u_, .16 + .20 * v + .02 * np.cos(2 * np.pi * u_) , .0215 + .008 * np.sin(np.pi * v) - .006 * v + .0015 * np.sin(u_ * 44)), 'shin.' + S, 'cuff.' + S, nu=11, nv=1, closed=True, thick=.007, mat=lea, lip=.036)); c.parts[-1].trim(.007, .0016, dlea)
        ring = lambda u_: shaftW(u_, np.full(np.shape(u_), .235), .0135); mid = ring(np.linspace(0, 1, 24, endpoint=False)).mean(0)
        c.add(hard.plate(lambda u_, v: mid + (ring(u_) - mid) * (.25 + .75 * v)[..., None], 'shin.' + S, 'cufflining.' + S, nu=9, nv=1, closed=True, thick=.004, lip=.004, rim=False, mat=dlea, out=Z))      # closes the mouth of the cuff around the trousers
        for j, vv in enumerate((.52, .74)):
            ax_ = unit(a1 - a0); up_ = a0 + ax_ * .195 * H; f0 = unit(FRONT - ax_ * (FRONT @ ax_)); l0 = np.cross(f0, ax_); l0 = l0 * np.sign(l0[0]); rs = b.p['leg'] ** .7 * 1.14 * H; zs = .070 + .064 * (1 - j)
            def sw(u_, v, zs=zs): t_ = (u_ - .5) * 2 * np.pi; h_ = zs + .022 * (.5 - v); r_ = (.0215 + .0050 * h_ / .195) * rs + .0052 + .0015 * np.cos(t_) ** 2; return a0 + ax_ * (h_ * H)[..., None] + (np.cos(t_)[..., None] * f0 + np.sin(t_)[..., None] * l0) * r_[..., None]
            c.add(hard.plate(sw, 'shin.' + S, f'bstrap{j}.' + S, nu=8, nv=1, closed=True, thick=.005, mat=dlea, lip=.004)); c.parts[-1].trim(.002, -.0008, None, at=.003, line=False); sx = ar.side(S); uu = .5 + .13 * sx; pc = sw(np.array(uu), np.array(.5)); pn = unit((lambda d_: d_ - ax_ * (d_ @ ax_))(pc - a0)); c.add(hard.buckle(pc + pn * .005, np.cross(Z, pn), pn, 'shin.' + S, w=.032, h=.036, r=.0036, mat=silver, name=f'bb{j}.' + S, tris=44))
    # ---- hood and wound scarf
    hd = c.add(hood(b, team, dark, tris=660, h=.0046 if not draft else .007)); a = np.linspace(0, 2 * np.pi, 80); from scipy.spatial import cKDTree
    e = np.array([b.h(np.sin(t) * HO[0] * 1.10, -.56 + .20 * abs(np.sin(t)), HO[2] - np.cos(t) * HO[1] * 1.08) for t in a]); e = hd.hi.V[cKDTree(hd.hi.V).query(e)[1]]; hd.line(ndi(e), .020, .0026); hd.line(ndi(e) + unit(e - b.h(0, -.4, HO[2])) * .013, .0035, -.0016, tint=(.6, .6, .6)); sm = b.h(0, 0, 0)[0]; hd.region(lambda P: np.exp(-((P[:, 0] - sm) / .0028) ** 2) * (P[:, 1] > b.h(0, -.35, 0)[1]), h=-.0028, tint=(.6, .6, .6)); hd.region(lambda P: np.exp(-((np.abs(P[:, 0] - sm) - .010) / .0018) ** 2) * (np.sin(P[:, 1] / .0022 + P[:, 2] / .0022) > -.2) * (P[:, 1] > b.h(0, -.35, 0)[1]), h=.0012, tint=(1.15, 1.15, 1.15))
    cw = c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=team, r=(.060, .102), z=(.880, .796), nu=20, nv=6, depth=.012, rolls=2.6, dens=1.2, off=.020, field=f)); cw.trim(.010, .0018, gold); cw.trim(.0030, -.0014, None, at=.016, line=False)
    for i, (zc, rx, ry, rr, tl) in enumerate(((.853, .073, .072, .0235, 9), (.876, .066, .069, .0205, -8))):
        t = np.pi + np.linspace(0, 2 * np.pi + .25, 16); P = [b.T(np.sin(x) * rx, -.006 - np.cos(x) * ry, zc - .010 * np.cos(x) + .006 * np.sin(x + i) + .0025 * np.sin(3 * x + i)) for x in t]; ro = c.add(hard.bar(P, np.array([1.1, .95, 1.05, .9, 1.0, 1.08, .92, 1.1]) * rr * H, {'neck': .5, 'chest': .3, 'head': .2}, f'roll{i}', n=7, k=14, hi_n=40, mat=team, up=Z, flat=.86, dens=1.15)); V = ro.hi.V; cc = b.T(0, -.006, zc); an = np.arctan2(V[:, 0] - cc[0], -(V[:, 1] - cc[1])); ra = np.hypot(V[:, 0], V[:, 1] - cc[1]); ph = np.arctan2(V[:, 2] - cc[2], ra - rx * H); ro.hi.V = V + ro.hi.N * (.0050 * np.sin(ph * 4 + an * tl * .5 + 1.2 * np.sin(an * 2)) + .003 * np.sin(an * 7 + ph * 2))[:, None]; ro.hi._N = None
    tail = [st0 + A(x, 0, .01) for x in (-.030, -.01, .015, .036)]; c.add(cl.panel(tail, unit(A(-.05, .24, -1)), lambda V: r.chain_weights(V, 'scarf', root_len=.05), L=.30, name='tail', nu=4, nv=5, n_folds=1.3, depth=.011, flare=.16, mat=team, out=Y, field=b.f, off=.046, hem=lambda u_: 1 - .20 * u_ - .10 * (1 - np.abs(2 * u_ - 1)), thick=.006, bulge=.012)); c.parts[-1].region(lambda P: (np.sin(P[:, 0] / .0016) > 0) * (P[:, 2] < st0[2] - .235), h=-.002, tint=(.62, .62, .62))
    xb, R = crossbow(b, r, M); c.add(xb)
    c.webp_q = dict(base=73, normal=58, orm=54)
    c.tuck('body', ['tunic', 'mailskirt', 'vambrace*', 'boot*', 'cuff*']); c.tuck('body', ['cowl', 'pauldron*', 'hood'], .014, .05); c.tuck(['mailskirt', 'body'], ['tabF*', 'tabB*']); c.tuck('boot*', ['cuff*', 'bstrap*'], .003, .02); c.tuck(['tabF*', 'tabB*', 'tunic', 'mailskirt'], ['belt', 'belt2'], .004); c.tuck('tunic', 'cowl', .012, .05); c.tuck('cowl', 'roll*', .004, .02); c.tuck('hood', ['cowl', 'roll*'], .006, .03)
    return c, b
HO = (.258, .440, .355)         # opening of the hood: half width, half height, centre (head units)
def hood(b, mat, liner, tris=660, h=.0046):
    "deep pointed cowl hood: brim pulled over the forehead, ears covered, drape folds falling to the nape"
    from kit.sdf import Field
    u = b.hs; p = b.h; f = Field(p(-.95, -.95, -.60), p(.95, .95, 1.45), h); mu = lambda P, r, k=.1, **kw: f.muscle([p(*q) for q in P], np.array(r) * u, k=k * u, **{'mat': 1, 'mir': False, **kw}); z0 = p(0, 0, 0).astype(np.float32); U = np.float32(u)
    f.ell(p(0, .05, .60), np.array([.415, .500, .490]) * u, mat=1); f.ell(p(0, -.20, .62), np.array([.360, .420, .430]) * u, k=.10 * u, mat=1); mu([(0, -.50, .93), (0, -.22, 1.05), (0, .14, 1.11), (0, .46, 1.02), (0, .60, .78)], [.075, .10, .12, .12, .07], k=.22); f.ell(p(0, .10, .22), np.array([.415, .46, .44]) * u, k=.14 * u, mat=1); mu([(.33, -.02, -.10), (0, -.22, -.18), (-.33, -.02, -.10), (0, .32, -.05), (.33, -.02, -.10)], [.17] * 5, k=.2)
    f.op(lambda P: np.sqrt((((P - p(0, -.66, HO[2]).astype(np.float32)) / U / np.array([HO[0], .62, HO[1]], np.float32)) ** 2).sum(-1)) * U * .27 - U * .27, f.lo, f.lo + f.n * f.h, k=.03 * u, mode='sub', mir=False); f.ell(p(0, -.05, .50), np.array([.335, .43, .445]) * u, k=.02 * u, mode='sub', mir=False)
    def fold(P):
        q = (P - z0) / U; ab = np.abs(np.arctan2(q[..., 0], -(q[..., 1] - .05))); face = sstep(.55, 1.15, ab); n = noise(P, .15); low = sstep(.95, .25, q[..., 2])
        a = np.sin(ab * 8.5 + 1.3 * n + 1.8 * q[..., 2]); drape = np.sign(a) * np.abs(a) ** .7 * low * face; sag = np.sin((q[..., 2] * 1.0 + .42 * ab) * 19 + noise(P, .11, 4)) * sstep(.62, .20, q[..., 2]); return .0080 * low * face + .0068 * drape + .0040 * sag * (.35 + .65 * face) + .0022 * noise(P, .045, 9) * (.4 + .6 * face)
    f.displace(fold); f.op(lambda P: -((P - p(0, 0, -.42).astype(np.float32)) @ Z.astype(np.float32)), f.lo, f.lo + f.n * f.h, k=.004, mode='int', mir=False)
    m = f.mesh(mats=False); q = (m.V - p(0, 0, 0)) / u; cin = ((m.V - p(0, .0, .52)) * m.N).sum(1) < 0; m.set(mat=np.where(cin, liner, mat), edge=1.); zc = lambda V: sstep(-.30, .12, (V[:, 2] - p(0, 0, 0)[2]) / u)
    return Part('hood', m, lambda V: {'head': zc(V), 'chest': (1 - zc(V)) * .8, 'neck': (1 - zc(V)) * .2}, tris=tris, dens=1.3)
def channels(c, col='#7C6C54', size=.030, depth=.0050):
    "padded cloth stitched in long channels"
    from kit import mats as M; r = M.cloth(c, col=col, wear=.8); a = c.uv[:, 0] / size + .12 * noise(c.P, .06); d = np.abs(a - np.round(a)); e = c.uv[:, 1] / .0075; puff = np.sqrt(np.clip(d * 2, 0, 1)); pk = np.clip(np.sin(e * 3.1 + 2.5 * noise(c.P, .02, 3)), 0, 1) * np.exp(-(d / .20) ** 2); r['h'] = r['h'] + depth * puff - .0010 * pk; r['col'] = M.val(r['col'], .66 + .38 * sstep(0, .20, d) - .10 * pk); return r
def boss(p, mat, r=.010, h=.005, base=None):
    "rosette rivet on the crown of a dome (pauldron, cop)"
    t = p.hi.at['t']; q = p.hi.V[t <= t.min() + 1e-6].mean(0); q = q + unit(q - p.hi.V.mean(0)) * .004; base and p.region(lambda P: (np.linalg.norm(P - q, axis=1) < r * 2.6).astype(float), base); p.dots(q, r * 1.7, h * .5, mat); p.dots(q, r, h, mat); return p
def ndi(P): from scipy import ndimage; return ndimage.gaussian_filter1d(P, 1.2, axis=0, mode='wrap')
def coat(r, n, H):
    def w(V):
        k = sstep(.085, .02, np.abs(V[:, 0])); a = r.chain_weights(V, n, root_len=.05); d = {q: v * k for q, v in a.items()}
        for q, v in skirt_w(r, V, H).items(): d[q] = d.get(q, 0) + v * (1 - k)
        return d
    return w
def skirt_w(r, V, H): t = .92 * sstep(.560 * H, .47 * H, V[:, 2]); s = sstep(-.09, .09, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}

def clips(c):
    cl_ = moves.make(c, 'crossbow', walk=4.2, attack=1.0, death='back'); r = c.rig; H = c.body.H; at = cl_['attack']; n = len(at.Q); t = np.arange(n) / at.fps; fwd = r.R_[:, 2]; up = r.R_[:, 1]
    s = np.where(t < .398, 0, np.interp(t, [.398, .43, .47, .52, .60, .80, .84], [1, 1.10, .95, 1.02, 1, 0, 0])); at.T['string'] = s[:, None] * fwd * (BRACE + .035) * H - (s[:, None] * up * .016 * H)
    d = np.where((t > .395) & (t < .895), 1., 0.); at.T['bolt'] = -d[:, None] * (up * .034 * H + fwd * .055 * H)          # the shot bolt hides inside the stock until the next one is laid in
    i = r.names.index('prop.R'); f = int(round(.4 * at.fps)) - 1; Rw, Pw = at.world; c.meta['muzzle'] = (Pw[f, i] + Rw[f, i] @ (r.tip - r.pos['prop.R'])).tolist(); return cl_
if __name__ == '__main__': kit_main(make, clips, team='#2C5FC4')
