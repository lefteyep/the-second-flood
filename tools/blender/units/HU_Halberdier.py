"""HU_Halberdier: elite guard in full plate (reference 03-armee-menschen.jpg, third from the left).
Open burgonet with a falling horsehair crest, gorget, quilted coat with wine red lining, long halberd with fluted langets."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, mats, moves
from kit.main import kit_main
from HU_Footman import falcon_up, filigree, knot, Lay, lay_on, dyed, gorget, leg_armour, engrave, skirt_w, coat

def quilted(c, size=.086, team=.95, stud='#B9AC90'):
    "padded coat in the team colour: deep diamonds, sewn grooves, small rivets at the crossings"
    r = mats.quilt(c, team=1, size=size, depth=.0085, stud=stud, wear=.8, dirt=.8, weave=1.); r['team'] = r['team'] * team; r['col'] = mats.val(r['col'], .84 + .12 * np.clip(c.big, -1, 1)); return r
def horsehair(c):
    "coarse dyed strands: dark roots between bright locks"
    a, v = c.uv[:, 0], c.uv[:, 1]; w = .35 * noise(np.c_[a / .05, v / .10, 0 * a], 1., 3); f = noise(np.c_[a / .0085 + w, v / .30, 0 * a], 1., 1); g = noise(np.c_[a / .020 + w, v / .45, 0 * a], 1., 5); n = len(a); k = .60 + .26 * f + .22 * g + .10 * np.clip(c.big, -1, 1)
    k = np.clip(k, .20, 1.) * (.55 + .45 * c.ao); return dict(col=np.repeat(k[:, None], 3, 1), rough=np.full(n, .62), metal=np.zeros(n), h=.0028 * f + .0022 * g, team=np.full(n, .97))
def trefoil(): t = np.linspace(0, 2 * np.pi, 24, endpoint=False); C = lambda x, y, r: [(x + r * np.cos(a), y + r * np.sin(a)) for a in t]; return emblem.Emblem([C(-.36, -.10, .27), C(.36, -.10, .27), C(0, .40, .27), [(-.10, -.95), (.10, -.95), (.05, .1), (-.05, .1)]])
def rosette(): return emblem.Emblem([emblem.feather(.22 * np.cos(a), .22 * np.sin(a), np.degrees(a), .62, .20) for a in np.arange(8) * np.pi / 4] + [[(.17 * np.cos(a), .17 * np.sin(a)) for a in np.linspace(0, 6.28, 20)]])

def burgonet(b, steel, dsteel, trim, liner):
    "open helmet: high comb, pointed peak over the brow, raised brow plate, separate cheek plates, flared neck lames"
    h = ar.Helm(b, h=.0031); f = h.f; u = h.u
    h.ell((0, .05, .65), (.415, .485, .465), mat=1); h.mus([(0, -.42, .80), (0, -.24, 1.06), (0, .08, 1.150), (0, .36, 1.02), (0, .54, .68)], [.020, .034, .038, .034, .018], k=.045, mat=1)
    h.ell((0, .17, .40), (.405, .42, .40), k=.08, mat=1); h.mus([(.36, .20, .24), (.27, .50, .11), (0, .64, .06), (-.27, .50, .11), (-.36, .20, .24)], [.030, .042, .050, .042, .030], k=.15, mat=1)
    f.ell(h.p(0, -.42, .33), A(.325, .42, .375) * u, k=.010 * u, mode='sub', mir=False, mat=None); f.op(lambda P: -((P - h.p(0, 0, .10).astype(np.float32)) @ unit(A(0, .10, 1)).astype(np.float32)), f.lo, f.lo + f.n * f.h, k=.002, mode='int', mir=False)
    f2 = f.like(); v = ar.Helm.__new__(ar.Helm); v.b, v.u, v.f = b, u, f2          # brow plate and peak, folded in the middle
    v.ell((0, .0, .70), (.450, .66, .40), mat=2)
    for s in (1, -1): v.cut((0, -.665, .70), unit(A(.62 * s, -.78, .16)), k=.006)
    v.cut((0, -.02, .7), unit(A(0, 1, .25))); v.cut((0, -.4, .655), unit(A(0, -.16, -1))); v.cut((0, -.45, .895), unit(A(0, -.42, 1)))
    f.merge(f2); f.muscle([h.p(.405, -.02, .60), h.p(.385, -.16, .40), h.p(.300, -.300, .17)], np.array([.060, .110, .045]) * u, flat=.26, up=unit(A(.86, -.5, 0)), k=.004 * u, mat=3, mir=True)
    for s in (1, -1): h.mus([(s * .42, .02, .64), (s * .490, .02, .64)], [.066, .054], k=.004, mat=4)
    p = h.part({0: steel, 1: steel, 2: steel, 3: dsteel, 4: trim}, tris=900, dens=1.6); ring = lambda z, k: am._ring(h, z, k); q = h.p(0, 0, 0)
    back = [w for w in ring(.62, .0) if w[1] > h.p(0, .02, 0)[1]]; back.sort(key=lambda w: np.arctan2(w[0], w[1])); p.line(back, .010, .0024, trim); p.dots(back[2::5], .0050, .0035, trim); low = [w for w in ring(.24, -.10) if w[1] > h.p(0, .10, 0)[1]]; low.sort(key=lambda w: np.arctan2(w[0], w[1])); p.line(low, .005, .0018, trim); low = [w + A(0, 0, .030) for w in low]
    F = lambda x, z: A(x * u + q[0], h.p(0, 0, 0)[1] - f.rays(A(x * u + q[0], h.p(0, 0, 0)[1], q[2] + z * u)[None], FRONT[None], 0, .3)[0], q[2] + z * u)
    for s in (1, -1):
        p.line([F(s * x, .700) for x in np.linspace(.01, .40, 24)], .0085, .0026, trim); p.line([F(s * x, .800) for x in np.linspace(.02, .36, 24)], .0032, -.0014); p.dots([F(s * x, .750) for x in (.08, .19, .30)], .0050, .0034, trim)
        p.dots([h.p(s * .43, -.15, .45), h.p(s * .39, -.25, .28)], .0056, .003, trim)
    return p
def crest(b, r, team, socket):
    "horsehair crest: springs from the socket, rolls over and falls down the back in heavy locks"
    u = b.hs; P = [b.h(0, .10, 1.13), b.h(0, .05, 1.34), b.h(0, .16, 1.54), b.h(0, .40, 1.60), b.h(0, .66, 1.42), b.h(0, .80, 1.05), b.h(0, .84, .62), b.h(0, .90, .22)]
    r.chain('plume', 'head', [P[2], P[4], P[5], P[6], P[7]], stiff=.5, radius=.02, collide=False); w = lambda V: r.chain_weights(V, 'plume', .02); out = [hard.bar(P, np.array([.050, .125, .185, .210, .215, .190, .140, .012]) * u, w, 'crest', n=9, k=11, flat=.70, up=X, mat=team, dens=1.35)]
    g = np.random.default_rng(4)
    for i, (dx, up, L) in enumerate(((.115, .05, 1.06), (-.115, .06, .98), (.06, .10, .88), (-.055, .02, 1.14), (.17, -.05, .84), (-.17, -.04, .90))):
        Q = []
        for k, p in enumerate(P): t = k / 7; s = np.sin(t * np.pi * .5) ** .8; Q.append(p + A(dx * u * s * (1 + .45 * t * t), (.05 * np.sin(k * 1.3 + i)) * u * t, (up * np.sin(np.pi * min(t * 1.2, 1)) - (L - 1) * .75 * t * t + .03 * g.normal() * t) * u))
        out.append(hard.bar(Q, np.array([.02, .060, .085, .095, .098, .090, .070, .006]) * u, w, f'crest{i}', n=6, k=8, flat=.62, up=X, mat=team, dens=1.1))
    out.append(am.lathe([(.070 * u, -.06 * u), (.082 * u, .0), (.050 * u, .035 * u), (.050 * u, .07 * u), (.078 * u, .10 * u), (.056 * u, .15 * u)], 'head', 'crestsocket', n=9, c=b.h(0, .09, 1.13), mat=socket)); return out
def halberd(b, steel, dsteel, wood, gold, dark):
    "crescent blade with pierced trefoil, lozenge beak, long four-edged point, fluted langets, turned butt"
    H = b.H / 1.8; r = .0160; top = 1.12; s = 1.50 * H
    out_ = ([(-.022, .046), (.028, .040), (.070, .052), (.098, .098), (.120, .172), (.158, .090), (.168, .0), (.156, -.088), (.112, -.176), (.094, -.096), (.066, -.046), (.028, -.040), (-.022, -.046)], (0, 4, 8, 12))
    ps = am.halberd(b, 'R', steel, wood, None, dsteel, L=(.92, top), size=1.50, r=r, blade_out=out_, runes=trefoil(), glow_mat=dark, spike=False, top=False); zh = top * H - .06 * s; ax = [p for p in ps if p.name == 'axehead'][0]
    q = [st for st in ax.stamps if st['k'] == 'emblem'][0]; e = dict(q); e['c'] = q['c'] * 1.; q['size'] = .034 * s; e2 = dict(q); e2['n'] = -q['n']; ax.stamps.append(e2); k = dict(bind='prop.R', held=True)
    ex = [hard.slab(hard.smooth_poly(np.array([(.012, .030), (-.052, .020), (-.070, .040), (-.150, -.004), (-.070, -.046), (-.052, -.024), (.012, -.030)]) * s, 3, (0, 2, 3, 4, 6)), name='beak', thick=.030 * s, bevel=.026 * s, edge=.0016, warp=ar.warp_y(zh), mat=steel, lo_step=.05 * s, lo_inner=1., simp=.002, **k)]
    z1 = top * H; R_ = r * H
    ex.append(am.lathe([(R_ * 1.25, -.03), (R_ * 2.0, -.015), (R_ * 1.3, .012), (R_ * 1.0, .035), (R_ * 1.75, .075), (R_ * 1.35, .16), (R_ * .75, .27), (.0012, .385)], 'prop.R', 'point', n=8, c=(0, 0, z1), mat=steel, held=True, dens=1.2)); a = np.arange(4) * np.pi / 2
    ex[-1].line([(0, -R_ * 1.8, z1 + .08), (0, -.001, z1 + .37)], .003, .0010)
    z = zh - .085 * s; pr = [(R_ * 1.15, -.47), (R_ * 1.55, -.46), (R_ * 1.55, -.43), (R_ * 1.25, -.42), (R_ * 1.25, -.335), (R_ * 1.85, -.325), (R_ * 1.85, -.295), (R_ * 1.35, -.28), (R_ * 1.45, -.06), (R_ * 2.0, -.048), (R_ * 2.0, -.015), (R_ * 1.45, 0)]; lg = am.lathe(pr, 'prop.R', 'langet', n=9, c=(0, 0, z), mat=dsteel, held=True)
    for t in np.arange(8) * np.pi / 4: lg.line([(np.cos(t) * R_ * 1.42, np.sin(t) * R_ * 1.42, z + v) for v in (-.265, -.075)], .0042, -.0022)
    lg.region(lambda P: 0 * P[:, 0]) if False else None; ex.append(lg)
    ex.append(am.lathe([(.002, -.150), (R_ * .95, -.045), (R_ * .8, -.03), (R_ * 1.7, -.012), (R_ * 1.7, .012), (R_ * 1.05, .035), (R_ * 1.65, .075), (R_ * 1.65, .10), (R_ * 1.1, .12)], 'prop.R', 'ferrule', n=8, c=(0, 0, -.92 * H), mat=dsteel, held=True)); ps = [p for p in ps if p.name != 'butt']
    return ps + ar.in_hand(b, 'R', ex)
def quilt_coat(c, b, r, qm, red, gold):
    "three quilted panels to the knee, broad wine red binding, red inside; long plain red-lined train behind"
    H = b.H; D = lambda t, y: unit(A(np.sin(t), y * np.cos(t), 0)); N = 11; out = []
    ray = lambda t, y, o=.022: b.f.rays(np.array([[0, 0, .57 * H]]), D(t, y)[None], 0, .4, first=False)[0] * D(t, y) + A(0, 0, .572 * H) + D(t, y) * o
    for name, n, y, t0, t1, L, op, o, nv in (('coat0', 'tabF', -1, -1.62, -.05, .232, .10, .026, 5), ('coat1', 'tabF', -1, .05, 1.62, .232, .10, .026, 5), ('coatB', 'tabB', 1, -1.50, 1.50, .222, 0, .026, 5), ('train', 'tabB', 1, -1.30, 1.30, .330, 0, .012, 6)):
        ts = np.linspace(t0, t1, N); wide = y > 0; sx = 0 if wide else np.sign(t0 + t1); dn = [unit(D(t, y) * (.26 if name != 'train' else .24) - Z + X * sx * op * (1 - .75 * min(abs(t) / 1.5, 1))) for t in ts]
        q = cl.panel([ray(t, y, o) for t in ts], dn, coat(r, n, H), L=L * H, name=name, nu=(8 if name == 'train' else 11) if wide else 8, nv=nv, n_folds=(3.4 if name == 'train' else 2.6) if wide else 1.3, depth=.012 if name == 'train' else .008, flare=.05, mat=qm if name != 'train' else c._team, out=[D(t, y) for t in ts], seed=5 + y + len(out), bulge=.016, thick=.009 if name != 'train' else .005, dens=1.1 if name != 'train' else .8)
        q.trim(.024, .0030, red); q.trim(.0028, -.0012, at=.026, line=False); k = q.hi.at; k['mat'] = np.where((k['under'] > .5) & (k['t'] > (.62 if name == 'train' else .26)), red, k['mat']); out.append(q)
    return out

def make(draft=False):
    b = Body(1.86, 'human', legsp=2.8, sh=.140, arm=1.34, leg=1.34, wa=1.04, ch=1.24, hd=1.08, hand=1.24, foot=1.14, nk=1.35); c = Character('HU_Halberdier', b, draft=draft); r = c.rig; H = b.H; J = b.J
    skin = c.mat('skin', col='#AD8468', crease=1.0, dark='#4A2E26', blush='#8E5A48', marks=.5); steel = c.mat('steel', col='#8D9299', rough=.31, wear=1.1, dent=.6, dirt=.7, light=(.90, .91, .93)); dsteel = c.mat('steel', col='#5E6268', rough=.40, wear=1.1, dent=1.2, dirt=.9, light=(.76, .77, .79)); lsteel = c.mat('steel', col='#8F949B', rough=.40, metal=.72, wear=1.15, dent=1.2, dirt=.75, light=(.88, .89, .90)); gold = c.mat('gold', col='#A98A55', light=(.93, .82, .60), rough=.38, dirt=.8)
    lea = c.mat('leather', col='#5A3B26'); dlea = c.mat('leather', col='#36281F'); arming = c.mat('quilt', col='#332C28', size=.050, depth=.004); red = c.mat('cloth', col='#6A1F1C', light=1.25, weave=1.5); qm = c.mat(quilted); team = c._team = c.mat(dyed); hair = c.mat(horsehair); dhair = c.mat('hair', col='#1D1512', light='#4A3628'); dark = c.mat('plain', col='#0B0B0D'); wood = c.mat('wood', col='#4A3020', light='#86623F'); sole = c.mat('leather', col='#231A14')
    eye = c.mat('eye', iris='#4A5A62', size=.62, white='#8F8778', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)]); teeth = c.mat('bone'); mouth = c.mat('skin', col='#7E4A3C'); c.alias = {250: eye, 251: teeth, 252: mouth}
    # ---- body: head with stubble, dark padded arming clothes
    f = b.sculpt(h=.0055 if not draft else .009, hands=None, skin=skin); m = f.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0026 if not draft else .004)]); below = (m.V[:, 2] < b.T(0, 0, .845)[2]) | (np.abs(m.V[:, 0]) > .062 * H) & (m.V[:, 2] < b.h(0, 0, 0)[2]); m.at['mat'] = np.where(below, arming, m.at['mat']); b.limb_uv(m); p = Part('body', m, 'skin', tris=1600, dens=.8, keep='cull'); hz = b.h(0, 0, -.02)[2]; p.src = f.mesh()
    p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 2.2)]; p.weight = lambda V: 1 + 1.4 * (V[:, 2] > hz); u = b.hs; o = b.h(0, 0, 0)
    def stub(P): x = np.abs(P[:, 0] - o[0]) / u; y = (P[:, 1] - o[1]) / u; z = (P[:, 2] - o[2]) / u; k = sstep(.30, .20, z + .10 * noise(P, .010, 3) - .55 * np.clip(x - .16, 0, 1)) * sstep(-.14, .02, z); k = np.maximum(k, sstep(.030, .012, np.abs(z - .275 + .35 * x)) * (x < .15)); return k * (1 - sstep(.030, .018, np.abs(z - .215)) * (x < .085)) * (y < .15)
    p.region(lambda P: sstep(.026, .012, np.abs((P[:, 2] - o[2]) / u - .562 - .30 * (np.abs(P[:, 0] - o[0]) / u - .12))) * (np.abs(np.abs(P[:, 0] - o[0]) / u - .125) < .085), None, .001, (.42, .36, .34)); p.region(stub, None, .0004, (.66, .61, .60)); p.region(lambda P: sstep(.12, .2, stub(P)) * sstep(.17, .10, np.abs(P[:, 0] - o[0]) / u) * sstep(.17, .12, (P[:, 2] - o[2]) / u), None, .0022, (.55, .50, .50))
    def goatee(P): x = np.abs(P[:, 0] - o[0]) / u; z = (P[:, 2] - o[2]) / u; n = noise(P, .006, 7); m = (np.abs(z - .272 + .42 * x) < .024 + .008 * n) & (x > .012) & (x < .150); d = (z < .165 + .02 * n - .3 * x) & (z > -.07) & (x < .118 + .02 * n) | (np.abs(x - .140) < .020 + .008 * n) & (z > .06) & (z < .22); return ((m | d) & ((P[:, 1] - o[1]) / u < -.10)).astype(float)
    p.region(goatee, dhair, .0025); c.add(p)
    [c.add(ar.lock([b.h(s * .33, .14, .38), b.h(s * .37, .20, .20), b.h(s * .33, .30, .02)], np.array([.05, .06, .006]) * u, 'head', dhair, f'hairlock{s}', n=5, k=3)) for s in (1, -1)]
    r.chain('tabF', 'hips', [(0, -.115, .565 * H), (0, -.150, .46 * H), (0, -.165, .345 * H)], stiff=.35); r.chain('tabB', 'hips', [(0, .125, .565 * H), (0, .160, .45 * H), (0, .185, .34 * H), (0, .200, .24 * H)], stiff=.30)
    # ---- cuirass with pointed plackart
    cu = c.add(ar.breastplate(b, steel, trim=gold, z=(.822, .590), off=.020, keel=.020, waist=.012, nu=22, nv=8)); zt = b.T(0, 0, .705)[2]; pl = lambda P: zt - .62 * np.abs(P[:, 0]) + .25 * np.abs(P[:, 0]) ** 2 * 0 - P[:, 2]
    cu.region(lambda P: sstep(-.0015, .0015, pl(P)) * (P[:, 1] < .02), None, .0060); cu.region(lambda P: np.exp(-((pl(P) + .003) / .0028) ** 2) * (P[:, 1] < .02), None, 0, (.40, .40, .42)); cu.region(lambda P: ((np.abs(pl(P) - .007) < .0042) & (P[:, 1] < .02)).astype(float), gold, .0012)
    c.webp_q = dict(base=72, normal=62, orm=54); W = cu.W; cu.region(lambda P: sum(np.exp(-((np.abs(P[:, 0]) - x - .22 * (P[:, 2] - zt + .10)) / .0035) ** 2) for x in (.045, .085, .125)) * sstep(.028, .045, pl(P)) * (P[:, 1] < 0), None, -.0040, (.50, .50, .52)); cu.trim(.0032, .0012, gold, at=.015, line=False); cu.dots([W(np.array(.5 + s * x), np.array(v)) for s in (1, -1) for x, v in ((.115, .64), (.105, .84), (.20, .74), (.19, .90))], .0060, .004, gold)
    cu.emblem(falcon_up(), b.T(0, .10, .70), -X, Z, .115, h=.0022, mat=gold, n=Y, wear=.3); cu.line([W(np.array(.0), np.array(v)) for v in np.linspace(.1, .95, 30)], .004, -.0014)
    kno = knot(); g, Sg = gorget(b, f, steel, off=.036, r=(.064, .092), z=(.866, .818), dip=.030, back=.004); c.add(g); g.trim(.009, .003, gold); lg = Lay(Sg, square=True).flip(A(0, 0, 1)); lay_on(g, lg, kno, lambda x, y, w: (((x / .030 + 1) % 2 - 1), (y - .036) / .019), gold, h=.0016)
    # ---- quilted coat and belts
    c.add(quilt_coat(c, b, r, qm, red, gold)); c.add(ar.belt(b, lea, z=.588, w=.048, off=.028, buckle_mat=gold, bw=1.1, studs=gold)); c.add(ar.belt(b, lea, z=.560, w=.036, off=.036, tilt=.040, name='belt2', thick=.008, studs=gold, buckle_mat=steel)); c.add(ar.belt(b, dlea, z=.553, w=.030, off=.041, tilt=-.044, name='belt3', thick=.007)); c.add(am.pouch(b, lea, at=(.095, .035, .515), out=A(1, .35, 0), size=(.080, .100, .050), trim=gold))
    ro = rosette()
    for S in 'LR':
        sx = ar.side(S); ps = ar.pauldron(b, S, steel, size=1.11, lames=3, trim=gold, flare=.012, collar=.034, hang=.74, nu=12, nv=4); c.add(ps); q = b.J['shoulder.' + S]
        cc = b.T(.128 * sx, -.108, .792); n = unit(A(.55 * sx, -1, .15)); R = np.stack([unit(np.cross(Z, n)), np.cross(n, unit(np.cross(Z, n))), n], 1); d = hard.plate(hard.dome(cc, R, (.037, .037, .017), ((0, 360), (4, 90)), lambda u_, v_: .004 * sstep(.7, .9, v_)), {'clav.' + S: .55, 'arm.' + S: .45}, 'besagew.' + S, nu=8, nv=2, closed=True, thick=.005, mat=steel, out=lambda G, n=n: 0 * G + n, step=.003, dens=1.2); d.trim(.007, .002, gold); d.emblem(ro, cc + n * .02, R[:, 0], R[:, 1], .025, h=.002, mat=gold, n=n); c.add(d)
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=.022, r=.036, nu=12)); L, dd, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        va = ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.16, 1.0), off=.012, ridge=.008, flare=(.012, .013), front=ou, trim=gold, nu=11, nv=4, name='vambrace.' + S, point=.018); engrave(va, va.W, .15, .22, .88, mat=gold); c.add(va); va.dots([va.W(np.array(.5 + s * .25), np.array(v)) for s in (1, -1) for v in (.25, .55, .85)], .005, .0032, gold)
        c.add(ar.glove(b, S, dlea, plate_mat=steel, tris=280)); c.add(ar.boot(b, S, lsteel, sole, top=.075, tris=320, cuff=0, pointy=.7, plates=5, plate_mat=lsteel, h=.0040)); leg_armour(c, b, S, lsteel, gold)
    c.add(burgonet(b, steel, dsteel, gold, dlea)); c.add(crest(b, r, hair, gold)); c.add(halberd(b, steel, dsteel, wood, gold, dark))
    c.tuck('body', ['cuirass', 'greave*', 'cuisse*', 'vambrace*', 'pauldron*', 'gorget']); c.tuck('cuirass', 'gorget', .002, .018); c.tuck('cuirass', ['besagew*'], .003, .03); c.tuck('boot*', 'greave*'); c.tuck('train', 'coatB', .004); c.tuck(['coat*', 'train', 'cuirass'], ['belt'], .004); c.tuck(['coat*', 'train'], ['belt2', 'belt3'], .003); c.tuck('greave*', 'kneelame*', .002, .02)
    return c, b
def lift(n, ch):
    "the halberd is longer than a spear: keep its point off the ground in the thrust"
    if n == 'attack': t = np.linspace(0, 1, len(ch['wdR'])); ch['wdR'] = ch['wdR'] + A(0, 0, .26) * (sstep(.30, .40, t) * sstep(.95, .60, t))[:, None]
    return ch
def clips(c): return moves.make(c, 'polearm', walk=3.8, heavy=.15, stance=dict(wdR=(-.34, .58, .74)), custom=lift)
if __name__ == '__main__':
    kit_main(make, clips, team='#2C5FC4')
