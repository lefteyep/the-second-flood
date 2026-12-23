"""Orc warrior: iron cap, riveted leather chest piece with the tusked skull, spiked shoulder yokes, sash and torn loincloth, greaves, bare feet, cleaver axe, plank shield."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves
from kit.main import kit_main

# ---------------------------------------------------------------- shared by the orc foot soldiers (OR_AxeThrower imports these)
def tusk_skull(rough=.004):
    "clan sign: boar skull, two horns up, two tusks down, crossed like an X"
    hn = emblem.taper([(.16, .12), (.42, .34), (.58, .62), (.60, .98)], [.17, .150, .085, .004], 30); tk = emblem.taper([(.13, -.16), (.30, -.44), (.48, -.70), (.72, -.93)], [.125, .135, .095, .004], 30)
    sk = [(-.36, .30), (-.16, .24), (0, .28), (.16, .24), (.36, .30), (.38, .08), (.28, -.12), (.17, -.30), (.09, -.47), (0, -.52), (-.09, -.47), (-.17, -.30), (-.28, -.12), (-.38, .08)]; eye = [(.10, .02), (.17, .11), (.27, .10), (.27, .01), (.18, -.05)]; no = [(.015, -.25), (.055, -.36), (.02, -.37)]; cr = [(.02, .28), (.045, .16), (.015, .07), (.032, .17)]
    return emblem.Emblem([hn, emblem.mir(hn), tk, emblem.mir(tk), sk], [eye, emblem.mir(eye), no, emblem.mir(no), cr], rough=rough)
def orc_body(c, b, skin, shorts, draft, tris=3500, hip=(.468, .565), sandal=None):
    "sculpted body with bare feet; loins painted as dark hide; finer grid and texture for the face"
    H = b.H; f = b.sculpt(h=.0055 if not draft else .008, hands='grip', feet='bare', skin=skin); m = f.multires([(b.h(-.75, -.72, -.12), b.h(.75, .55, 1.08), .0026 if not draft else .004)]); z = m.V[:, 2]; hem = hip[0] * H + .008 * np.sin(m.V[:, 0] * 90) + .006 * np.sin(m.V[:, 1] * 140); k = (z < hip[1] * H) & (z > hem) & (np.abs(m.V[:, 0]) < .19 * H) & ~b.hand_mask(m.V); m.at['mat'] = np.where(k & (m.at['mat'] == skin), shorts, m.at['mat']); b.limb_uv(m)
    p = Part('body', m, 'skin', tris=tris); p.src = f.mesh(); p.keep = 'cull'; nz = b.h(0, 0, 0)[2]; wx = abs(b.J['wrist.L'][0]); p.zones = [(lambda q: (q[:, 2] > b.h(0, 0, -.02)[2]) & (np.abs(q[:, 0]) < .8 * b.hs), 2.4)]
    p.weight = lambda V: 1 + 2.2 * sstep(nz - .03, nz + .02, V[:, 2]) + .8 * (np.abs(V[:, 0]) > wx) + .8 * (V[:, 2] < .05 * H)
    if sandal is not None:      # leather straps over the instep and around the heel, sole
        for S in 'LR':
            an = b.J['ankle.' + S]; t = unit(A(.22 * ar.side(S), -1, 0)); a = b.p['foot'] * H; near = lambda P, an=an: np.linalg.norm(P[:, :2] - an[:2], axis=1) < .2 * H
            p.region(lambda P, an=an, t=t, near=near: (near(P) & (np.abs((P - an) @ t - .050 * a - .25 * (P[:, 2] - .02)) < .0115 * a) & (P[:, 2] < .06 * H)).astype(float), sandal, h=.004); p.region(lambda P, near=near: (near(P) & (P[:, 2] < .0075 * H)).astype(float), sandal, h=.002)
    c.add(p); return f, p
def band(b, p, j0, j1, v, w, mat, h=.004, tilt=.0, turns=1):
    "cloth or hide wound tightly around a limb: painted and raised on the skin itself, no polygons, never a gap"
    L, d, fr, ou = b.limb(j0, j1); a = np.linspace(0, 2 * np.pi, 49); D = np.cos(a)[:, None] * fr + np.sin(a)[:, None] * ou
    for i in range(turns): c0 = L(v) + d * (i - (turns - 1) / 2) * w * .86; O = c0 + d * (tilt * (-1) ** i * np.cos(a + i))[:, None]; r = b.f.rays(O, D, 0, .25, first=True); p.line(O + D * r[:, None], w, h, mat, soft=.35)
def eyes(c, b, mat):
    "eyeballs as own small domes: sharp iris even at 1024 px"
    k = b.hs
    for sx in (1, -1): R = np.stack([X, Z, FRONT], 1); o = b.h(sx * .116, -.336, .485); q = c.add(hard.plate(hard.dome(o, R, A(1, 1, 1) * .061 * k, ((0, 360), (3, 72))), 'head', 'eye' + 'LR'[sx < 0], nu=8, nv=2, closed=True, thick=.002, lip=.0, bevel=.0005, mat=mat, dens=3.2, step=.002, out=lambda G, o=o: G - o)); q.keep = 'all'
def tusks(c, b, mat, size=1.):
    "tusks as clean separate horns (Body(tusk=0) leaves them out of the sculpture)"
    k = b.hs
    for sx in (1, -1): c.add(hard.bar([b.h(sx * .104, -.385, .165), b.h(sx * .122, -.445, .205), b.h(sx * .143, -.468, .262), b.h(sx * .143, -.450, .262 + .095 * size)], np.array([.034, .033, .023, .0015]) * k * (.55 + .45 * size), 'head', 'tusk' + 'LR'[sx < 0], n=6, k=4, mat=mat, dens=1.4, keep='all'))
def tab(c, b, name, y, mat, half, L, seed, off=.018, z=.548, **kw):
    "torn loincloth panel on the simulated chain `name`"
    H = b.H; hem, us = cl.torn(kw.pop('teeth', 4), kw.pop('rip', .30), seed); us = np.unique(np.r_[us, .5]); ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-half, half, 9)]; tp = [b.f.rays(np.array([[0, 0, (z - .008) * H]]), d[None], 0, .32)[0] * d + A(0, 0, z * H) + d * off for d in ds]
    return c.add(cl.panel(tp, unit(A(0, y * .10, -1)), lambda V: c.rig.chain_weights(V, name[:4], root_len=.05), L=L * H, name=name, nv=kw.pop('nv', 4), us=us, hem=hem, mat=mat, out=ds, seed=seed, **{**dict(n_folds=3, depth=.019, flare=.12, bulge=.018, dens=1.1, gather=.006), **kw}))
def hemband(t, mat, n, v=.60, h=.042):
    "embroidered zigzag between two threads across a cloth panel"
    S = lambda u, w: t.S(np.array(u), np.array(w)); t.line([S(u, v + (h if i % 2 else -h)) for i, u in enumerate(np.linspace(.03, .97, 2 * n + 1))], .0062, .0010, mat)
    for w in (v - 1.9 * h, v + 1.9 * h): t.line([S(u, w) for u in np.linspace(.02, .98, 30)], .0050, .0010, mat)
def in_grip(b, S):
    "local weapon coordinates (x = cutting side, z = along the haft) -> space, for stamps on a finished weapon"
    c, d, p, g = b.hand_frame(S); F = np.stack([d, np.cross(g, d), g], 1); return lambda P: np.asarray(P, float) @ F.T + c

CLEAVER = ([(-.036, .062), (.050, .058), (.098, .070), (.150, .108), (.226, .122), (.262, .040), (.272, -.060), (.256, -.150), (.214, -.236), (.176, -.196), (.128, -.176), (.092, -.128), (.072, -.066), (-.036, -.062)], (0, 4, 8, 9, 13))

def shield_wood(c, frame_=None):
    "planks of the shield with a worn ring of clan paint (team colour) inside the iron rim"
    from kit import mats as M
    q = (c.P - frame_['t']) @ frame_['R']; c.uv = np.stack([q[:, 0], q[:, 1]], 1); r = M.wood(c, col='#4C3225', plank=.082, light='#8A6648'); d = np.hypot(q[:, 0], q[:, 1]); worn = sstep(-1.1, .5, fbm(c.P, .035, 3, off=5) + .9 * noise(np.c_[q[:, 0] / .010, q[:, 1] / .13, q[:, 0] * 0], 1., 9) * .7 + .3); k = sstep(.232, .240, d + .004 * noise(c.P, .02, 3)) * worn * (q[:, 2] > -.10) * (c.N @ frame_['R'][:, 2] > .2) * (r['h'] > -.0012)
    g = r['col'].mean(1) / .26; r['col'] = M.mix(r['col'], np.clip(.50 * g, .12, .74)[:, None] * A(1., 1., 1.01), k * .92); r['team'] = k * .95; r['rough'] = r['rough'] + .06 * k; return r

def make(draft=False):
    b = Body(1.88, 'orc', tusk=0); c = Character('OR_Warrior', b, draft=draft, gradient=(.84, 1.08)); r = c.rig; H = b.H; J = b.J; T = b.T
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E08A22', glow=.30, white='#B3A67C', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.52); tusk = c.mat('bone', col='#CFC09A', root='t'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tusk, 252: mouth}
    iron = c.mat('iron', col='#4B4D53', rough=.50, rust=.16); bright = c.mat('iron', col='#63666B', rough=.44, hammered=.4, rust=.10, light=(.74, .75, .77)); grm = c.mat('iron', col='#6E7076', rough=.56, rust=.12, dirt=.35, metal=.50, light=(.78, .79, .81)); lea = c.mat('leather', col='#4B2C1F', light='#8A5F45', rough=.72, grain=1.6, wear=1.4); dlea = c.mat('leather', col='#35241A', light='#6E5340'); hidem = c.mat('leather', col='#3A2C20', light='#6A5440', rough=.85, grain=1.8); brass = c.mat('bronze', col='#8F6A34', rough=.42)
    team = c.mat('cloth', team=1, wear=1., dirt=.75); bone = c.mat('bone', col='#CDBE98'); dark = c.mat('plain', col='#17100C'); SW = {}; wood = c.mat(shield_wood, frame_=SW); hw = c.mat('wood', col='#5C402B', axis=(0, -1, 0)); paint = c.mat('bone', col='#CFC19A', crack=.5, rough=.82); axem = c.mat('steel', col='#6C6E73', rough=.40, rust=.22, dirt=.9, hammered=.35, light=(.88, .89, .90)); E = tusk_skull()
    f, p = orc_body(c, b, skin, hidem, draft, tris=3900, sandal=dlea); B = b.f
    eyes(c, b, eye); tusks(c, b, tusk, 1.); p.line([b.h(.19, -.36, .66), b.h(.17, -.41, .56), b.h(.19, -.37, .40), b.h(.21, -.30, .33)], .007, -.0018, tint=(1.12, .74, .62), taper=True)
    # ---- iron cap with brow band, comb and cheek plates
    hp = c.add(am.helm_iron(b, iron, bright, nose=False, cheeks=True)); h0 = hp[0]; h0.tris = 620; ctr = b.h(0, 0, .72)
    for sx in (1, -1): h0.dots([b.h(sx * .352, -.17, .50), b.h(sx * .322, -.25, .38), b.h(sx * .30, -.27, .30)], .0062, .004, bright); h0.line([b.h(sx * .37, -.10, .56), b.h(sx * .33, -.17, .40), b.h(sx * .28, -.23, .27)], .004, -.0016)
    c.add(hard.spike(b.h(0, -.02, 1.075), unit(A(0, .05, 1)), .15 * b.hs, .085 * b.hs, 'head', 'capspike', mat=bright, n=6))
    # ---- chest piece: thick leather, iron rim, clan skull; back plate of the same leather with straps
    cp = c.add(ar.breastplate(b, lea, z=(.838, .664), off=.017, keel=0., waist=.004, thick=.010, nu=18, nv=4)); cp.trim(.021, .0045, iron); cp.studs(at=.0105, pitch=.052, r=.0068, h=.0055, mat=bright); cp.line([T(x, -.16, z) for x, z in ((-.095, .700), (-.05, .688), (0, .684), (.05, .688), (.095, .700))], .004, -.0016)
    for u in (.31, .69): P = [cp.W(np.array(u), np.array(v)) for v in np.linspace(.18, .97, 20)]; cp.line(P, .006, -.0026); cp.dots(np.array(P)[1::2] + (P[1] - P[0]) * 0 + A(.011 * np.sign(u - .5), 0, 0), .0036, .0022, dlea)
    for u in (.002, .998): cp.line([cp.W(np.array(u), np.array(v)) for v in np.linspace(.03, .99, 20)], .036, .0050, iron)
    cp.dots(np.array([cp.W(np.array(.0), np.array(v)) for v in (.14, .34, .54, .74, .92)]), .0075, .0065, bright)
    for v in (.42, .72): cp.line([cp.W(np.array(u), np.array(v)) for u in np.linspace(.045, .20, 14)], .022, .0040, dlea); cp.line([cp.W(np.array(u), np.array(v)) for u in np.linspace(.80, .955, 14)], .022, .0040, dlea); cp.dots(np.array([cp.W(np.array(u), np.array(v)) for u in (.06, .185, .815, .94)]), .0060, .0045, brass)
    n = b.TR(.75) @ FRONT; o = T(0, 0, .752); cp.emblem(E, o + n * B.rays(o[None], n[None], 0, .4)[0], X, b.TR(.75) @ Z, .098, h=.0045, mat=paint, n=n, depth=.12, wear=.5)
    for S in 'LR':
        s = ar.side(S); c.add(hard.strap([T(.076 * s, -.088, .822), T(.081 * s, -.062, .843), T(.083 * s, .0, .862), T(.078 * s, .062, .840), T(.073 * s, .084, .818)], 'skin', B, w=.044, thick=.005, off=.006, name='yoke.' + S, mat=dlea, n=8))
        # ---- shoulder yokes: square iron plates with a rim, two lames and spikes
        c.add(ar.pauldron(b, S, iron, size=1.0 if S == 'R' else .92, lames=2, trim=bright, collar=.030, step=.0045, seed=4, hang=.50, spikes=[(178, 34, .095, .019, bright), (128, 52, .075, .016, bright), (232, 52, .075, .016, bright), (70, 50, .062, .014, bright), (290, 50, .062, .014, bright)] if S == 'R' else [(178, 36, .085, .018, bright), (125, 52, .066, .015, bright), (235, 52, .066, .015, bright)]))
        # ---- arms
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=5, mat=lea, off=.006, v0=.26, v1=1.00, name='wrap.' + S, nu=9, nv=3, amp=.006)); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, iron, v=(.20, .86), th=(-88, 88), front=ou, off=.017, flare=(.010, .004), nu=6, nv=3, name='bracer.' + S, thick=.009, ridge=.005, point=.018)); br.trim(.011, .003, bright); br.studs(at=.022, pitch=.046, r=.0060, h=.0045, mat=brass)
        if S == 'R': c.add([hard.spike(br.W(np.array(.5), np.array(v)), ou, .050, .013, 'fore.R', f'brspike{i}', mat=bright, n=5) for i, v in enumerate((.18, .58))])
        band(b, p, 'shoulder.' + S, 'elbow.' + S, .70, .030, team, h=.0045, tilt=.006, turns=3)
        # ---- greaves, ankle wraps
        c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=6, mat=dlea, off=.007, v0=.18, v1=.86, name='shinwrap.' + S, amp=.006, nu=9, nv=3))
        g = c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, grm, v=(.13, .84), th=(-122, 122), front=unit(A(.22 * s, -1, 0)), off=.018, flare=(.016, .013), ridge=.007, nu=9, nv=4, name='greave.' + S, thick=.009, point=.030)); g.trim(.015, .0036, bright); g.studs(at=.030, pitch=.060, r=.0075, h=.0055, mat=bright); g.line([g.W(np.array(u), np.array(.66)) for u in np.linspace(.04, .96, 24)], .010, .0030, bright); g.line([g.W(np.array(u), np.array(.60)) for u in np.linspace(.04, .96, 24)], .004, -.0015)
        for i, u in enumerate((.24, .76)): q = g.W(np.array(u), np.array(.16)); c.add(hard.spike(q, unit((q - J['knee.' + S]) * [1, 1, 0]), .044, .013, 'shin.' + S, f'gspike{i}.{S}', mat=bright, n=5))
    # ---- sash, belt with round iron buckle, loincloth in layers, hip plates, trophies
    r.chain('tabF', 'hips', [(0, -.155, .545 * H), (0, -.190, .43 * H), (0, -.205, .285 * H)], stiff=.30); r.chain('tabB', 'hips', [(0, .155, .545 * H), (0, .190, .43 * H), (0, .205, .285 * H)], stiff=.30)
    sash = c.add(ar.belt(b, team, z=.596, w=.078, off=.012, thick=.011, name='sash', bind={'hips': .6, 'spine': .4}, nu=18, tilt=.006))[0]; [sash.line([sash.S(np.array(u), np.array(v + .10 * np.sin(u * 20 + k))) for u in np.linspace(0, 1, 60)], .009, -.0045, soft=.9) for k, v in enumerate((.26, .50, .74))]
    be = c.add(ar.belt(b, dlea, z=.566, w=.062, off=.018, thick=.011, name='belt', bind='hips', nu=18))[0]; be.dots(np.array([be.S(np.array(u), np.array(v)) for u in np.arange(.03, 1, .055) if abs(u - .5) > .10 for v in (.24, .76)]), .0052, .0036, brass); bc = be.S(np.array(.5), np.array(.5))
    bk = c.add(am.lathe([(.001, .020), (.026, .019), (.030, .011), (.043, .012), (.048, .023), (.060, .022), (.064, .004)][::-1], 'hips', name='buckle', n=14, axis=FRONT, c=bc + FRONT * .002, mat=iron, cap=False)); ring = lambda q, k: bc + FRONT * k + q * np.stack([np.cos(np.linspace(0, 6.283, 40)), np.zeros(40), np.sin(np.linspace(0, 6.283, 40))], 1); bk.dots(ring(.054, .023)[::5], .0050, .0036, bright); bk.region(lambda P: (np.linalg.norm((P - bc) * [1, 0, 1], axis=1) < .029).astype(float), lea, h=.0)
    t0 = tab(c, b, 'tabFu', -1, hidem, .80, .200, 11, off=.013, n_folds=2.5, depth=.010, nv=2); t0.trim(.003, -.0012, at=.008, line=False)
    t1 = tab(c, b, 'tabF', -1, team, .50, .315, 5, off=.034, n_folds=2.2, rip=.34, depth=.021); t1.trim(.0035, -.0014, at=.010, line=False); hemband(t1, paint, 7)
    t2 = tab(c, b, 'tabBu', 1, hidem, .95, .205, 12, off=.013, n_folds=3, depth=.010, nv=2); t2.trim(.003, -.0012, at=.008, line=False); t3 = tab(c, b, 'tabB', 1, team, .72, .300, 8, off=.024, n_folds=3, rip=.34, teeth=5); t3.trim(.0035, -.0014, at=.010, line=False); hemband(t3, paint, 11)
    W = lambda S: (lambda V: (lambda k: {'hips': 1 - k, 'thigh.' + S: k})(.62 * sstep(.545 * H, .47 * H, V[:, 2])))
    for q in c.add(ar.tassets(b, W, iron, z=(.545, .425), th=(48, 128), trim=bright, off=(.026, .050), rows=2, thick=.008, name='hip')): q.studs(at=.020, pitch=.050, r=.0060, h=.0045, mat=bright)
    for i, (a, l) in enumerate(((-37, .115), (-44, .150))): d = unit(A(np.sin(np.radians(a)), -np.cos(np.radians(a)), 0)); q = d * (B.rays(A(0, 0, .55 * H)[None], d[None], 0, .45, first=False)[0] + .046) + A(0, 0, .552 * H); e = q - Z * l + d * .010; c.add(hard.bar([q, q * .78 + e * .22, q * .25 + e * .75, e], [.017, .0088, .0088, .018], 'hips', f'trophy{i}', n=6, k=4, mat=bone, up=d))
    c.add(am.pouch(b, lea, at=(.105, -.075, .528), size=(.085, .095, .048), trim=brass))
    # ---- cleaver axe: forged blade with hook, square poll, pyramid nut
    c.add(ar.axe(b, 'R', axem, hw, dlea, kind=CLEAVER, L=(.20, .43), size=1.16, r=.0195, back='hammer', spots=((.33, .010), (.40, .016), (.47, .008)), dens=1.25)); k = 1.16 * H / 1.8; hd = c.pick('axehead')[0]; G = in_grip(b, 'R'); zh = .43 * H / 1.8 - .055 * k
    for w_, h_, P in ((.0050, -.0022, [(.066, .040), (.118, .062), (.176, .088), (.206, .080)]), (.0050, -.0022, [(.084, -.060), (.112, -.118), (.150, -.150), (.186, -.170)]), (.0045, -.0018, [(.222, .070), (.232, -.010), (.232, -.090), (.214, -.160)])): hd.line(np.concatenate([G(np.array([(x * k, y_, zh + z * k) for x, z in P])) for y_ in (0,)]), w_ * 1.1, h_)
    hd.region(lambda P, a=G([0, 0, zh]), g=G([0, 0, 1]) - G([0, 0, 0]), d=G([1, 0, 0]) - G([0, 0, 0]): (np.abs((P - a) @ d - .030 * k) < .034 * k).astype(float) * (np.abs((P - a) @ g) < .07 * k), iron, h=.0025)
    q = G([-.075 * k, 0, zh]); c.add(hard.spike(q, G([-1, 0, 0]) - G([0, 0, 0]), .070, .030, 'prop.R', 'pollspike', mat=bright, n=4, held=True)); c.add(hard.bar([G([0, 0, .405 * H / 1.8]), G([0, 0, .445 * H / 1.8]), G([0, 0, .475 * H / 1.8])], [.030, .032, .020], 'prop.R', 'nut', n=6, k=2, mat=iron, held=True))
    # ---- plank shield
    sh = c.add(ar.shield_round(b, 'L', wood, iron, dlea, E, paint, r=.345, boss=False, esize=.60, crook=.003, push=.125)); R, t = ar.shield_place(b, 'L', push=.125); SW.update(R=R, t=t); k_ = H / 1.8; ds = [q for q in sh[0].stamps if q['k'] == 'dots'][0]; ds['P'] = ds['P'][::3]; ds['r'] *= .9
    rim = am.torus((0, 0, -.050 * k_), Z, .338 * k_, .0165 * k_, 'fore.L', 'rim', mat=iron, n=26, k=6, held=True); rim.dots(np.array([[.334 * k_ * np.cos(a), .334 * k_ * np.sin(a), -.034 * k_] for a in np.arange(12) / 12 * 6.283]), .0095, .006, bright); c.add(rim.xf(R, t)); g = np.random.default_rng(4); w = lambda x, y: R @ A(x, y, .020 - .06 * (x * x + y * y) / .12) + t; sh[0].dots([w(x, y) for x in (-.205, -.123, -.041, .041, .123, .205) for y in (-.205, .205) if x * x + y * y < .083], .0062, .004, iron)
    for i in range(7): x, y = g.uniform(-.24, .24, 2); sh[0].line([w(x, y), w(x + g.uniform(-.05, .05), y + g.uniform(.05, .11))], .0045, -.0022, tint=(1.25, 1.15, 1.0), taper=True)
    c.tuck('body', ['wrap*', 'yoke*'], .004); c.tuck('body', 'shinwrap*', .017, .05); c.tuck('body', 'helm', .010); c.tuck('body', ['cuirass', 'pauldron*', 'lame*', 'sash', 'belt', 'greave*'], .007); c.tuck('shinwrap*', 'greave*', .005); c.tuck('wrap*', 'bracer*', .005); c.tuck('yoke*', ['pauldron*', 'cuirass'], .005); c.tuck(['tabF', 'tabB', 'tabFu', 'tabBu'], 'belt', .003); c.tuck('body', ['tabFu', 'tabBu'], .006)
    c.webp_q = dict(base=78, normal=68, orm=60); return c, b
def attack(st, D=1.0):
    "overhead cleave across the body: coil behind the shield, step in, blade lands in front, weight sinks, slow drag back"
    from kit.anim import track
    P = moves.put; hold = dict(footL=(.06, .38, 0), kneeL=(.25, 1)); K = {0: st, .10 * D: P(st, hips=(-.01, .02, -.12), hipr=(9, 0, -16), handR=(.26, .34, -.58), head=(-4, 0, 4)),
        .24 * D: P(st, hips=(-.03, -.08, -.05), hipr=(-6, 0, -42), spine=(-8, 0, -6), chest=(-11, 0, -13), handR=(.36, -.10, .46), wdR=(.18, -.45, .90), elR=(.9, -.2, .3), handL=(.02, .60, -.18), head=(0, 0, 20)), .32 * D: P(st, hips=(-.03, -.06, -.03), hipr=(-8, 0, -46), spine=(-10, 0, -8), chest=(-15, 0, -17), handR=(.34, -.22, .56), wdR=(.22, -.85, .50), elR=(.9, -.2, .5), handL=(.05, .62, -.14), head=(3, 0, 24), footL=(.06, .30, .06)),
        .40 * D: P(st, hips=(.02, .13, -.13), hipr=(11, 0, 4), spine=(9, 0, 6), chest=(11, 0, 12), handR=(.00, .92, -.08), wdR=(-.12, .95, .22), elR=(.9, 0, -.2), handL=(.36, .10, -.40), head=(-14, 0, -6), **hold), .49 * D: P(st, hips=(.03, .15, -.19), hipr=(17, 0, 14), spine=(13, 0, 8), chest=(15, 0, 16), handR=(-.26, .74, -.42), wdR=(-.62, .74, .10), elR=(.9, .1, 0), handL=(.44, -.02, -.40), head=(-18, 0, -14), **hold),
        .60 * D: P(st, hips=(.03, .13, -.18), hipr=(15, 0, 12), spine=(12, 0, 7), chest=(14, 0, 15), handR=(-.24, .70, -.46), wdR=(-.62, .74, .06), elR=(.9, .1, 0), handL=(.38, .05, -.42), head=(-16, 0, -10), **hold), .80 * D: P(st, hips=(.01, .04, -.12), hipr=(9, 0, -10), spine=(6, 0, 4), chest=(7, 0, 9), handR=(.12, .46, -.56), wdR=(-.12, .88, .36), handL=(.06, .40, -.40), footL=(.05, .28, .015), head=(-9, 0, 0)), D: st}
    return track(K, D, lag=dict(head=.02))
def clips(c): return moves.make(c, 'axe_shield', walk=4.0, death='front', heavy=.25, extra=dict(attack=attack))
if __name__ == '__main__':
    kit_main(make, clips, team='#A3262B')
