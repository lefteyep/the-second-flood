"""Orc axe thrower: leaner, topknot, sleeveless leather vest, broad bandolier with throwing axes, bone necklace, wrists and ankles bound in clan cloth, an axe in each hand."""
import sys, os; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_d, '..'), _d]
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, emblem, hard, moves
from kit.main import kit_main
from OR_Warrior import orc_body, tab, eyes, tusks, band, in_grip, hemband

HATCHET = ([(-.030, .040), (.036, .038), (.082, .056), (.138, .098), (.168, .040), (.176, -.022), (.166, -.086), (.132, -.150), (.108, -.104), (.078, -.064), (.040, -.042), (-.030, -.040)], (0, 3, 7, 11))

def snug(b, p, a, e, v0, v1, k=.25, w=.16):
    "draws both rims of a wrap in to the limb, so that they do not stand open like a cuff"
    A_ = b.J[a]; d = b.J[e] - A_; V = p.hi.V; t = ((V - A_) @ d / (d @ d) - v0) / (v1 - v0); x = A_ + ((V - A_) @ d / (d @ d))[:, None] * d; q = 1 - k * (sstep(w, 0, t) + sstep(1 - w, 1, t)); p.hi.V = x + (V - x) * q[:, None]; return p

def make(draft=False):
    b = Body(1.86, 'orc', arm=1.56, leg=1.40, wa=1.20, ch=1.28, sh=.157, hu=10, nf=.028, nk=1.55, hd=1.32, hip=1.18, hand=1.50, foot=1.38, legsp=3.2, face=dict(jaw=1.28, skull=.95), tusk=0); c = Character('OR_AxeThrower', b, draft=draft, gradient=(.84, 1.08)); r = c.rig; H = b.H; J = b.J; T = b.T
    skin = c.mat('orcskin', col='#5B592F'); eye = c.mat('eye', iris='#E08A22', glow=.30, white='#B3A67C', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.52); tusk = c.mat('bone', col='#CFC09A', root='t'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tusk, 252: mouth}
    vest = c.mat('leather', col='#5F3B25', light='#9A6C46', rough=.70, grain=1.7, wear=1.4); lea = c.mat('leather', col='#45291B', light='#7E583F'); dlea = c.mat('leather', col='#2E2A2A', light='#6F6A66', rough=.60, wear=1.3); hidem = c.mat('leather', col='#3A2C20', light='#6A5440', rough=.85, grain=1.8); iron = c.mat('iron', col='#4B4D53', rough=.50, rust=.16); bright = c.mat('iron', col='#63666B', rough=.44, hammered=.4, rust=.1, light=(.74, .75, .77)); axem = c.mat('steel', col='#6C6E73', rough=.40, rust=.16, dirt=.9, hammered=.35, light=(.88, .89, .90)); brass = c.mat('bronze', col='#A07838', rough=.40)
    team = c.mat('cloth', team=1, wear=1., dirt=.75); bone = c.mat('bone', col='#CDBE98', root='t'); hw = c.mat('wood', col='#6A4A30', axis=(0, -1, 0)); hw2 = c.mat('wood', col='#543824'); hair = c.mat('hair', col='#241A15', light='#5E4837'); paint = c.mat('bone', col='#CFC19A', crack=.3, rough=.85); cord = c.mat('leather', col='#2A1C14')
    f, p = orc_body(c, b, skin, hidem, draft, tris=4460, hip=(.470, .56), sandal=lea); B = b.f
    eyes(c, b, eye); tusks(c, b, tusk, .6); p.line([b.h(-.10, -.42, .63), b.h(-.13, -.44, .54), b.h(-.17, -.38, .43), b.h(-.19, -.33, .34)], .007, -.0018, tint=(1.12, .74, .62), taper=True)
    # ---- shaved sides, topknot
    c.add(ar.hair_cap(b, hair, front=.83, sides=.66, back=.44, thick=.034, tris=230)); kn = b.h(0, .13, 1.0); r.chain('hair', 'head', [kn + A(0, .02, .03), kn + A(0, .10, .015), kn + A(0, .160, -.07), kn + A(0, .175, -.19)], stiff=.40, radius=.02, collide=False); hw_ = lambda V: r.chain_weights(V, 'hair', .02)
    c.add(hard.bar([kn + A(0, -.012, -.025), kn + A(0, .010, .018), kn + A(0, .032, .038)], [.031, .025, .025], 'head', 'knot', n=8, k=2, mat=team)); [c.parts[-1].line([kn + A(.034 * np.cos(a), .010 + .034 * np.sin(a), z + .006 * np.sin(a)) for a in np.linspace(0, 6.283, 24)], .005, -.0025) for z in (-.012, .0, .012, .024)]
    for i, (dx, l, w) in enumerate(((0, 1., .030), (.026, .86, .021), (-.024, .92, .022), (.012, .74, .020))): c.add(ar.lock([kn + A(dx * .3, .022, .034), kn + A(dx * .8, .085, .050 - .010 * i), kn + A(dx * 1.3, .150 * l, -.045 * l), kn + A(dx * 1.1, .165 * l, -.205 * l)], np.array([.022, w, w * .85, .003]), hw_, hair, f'tail{i}', n=6, k=5, flat=1.5))
    # ---- vest: thick hide, stitched, laced over the breastbone
    v = c.add(ar.breastplate(b, vest, z=(.852, .606), off=.013, keel=0., waist=.012, thick=.009, nu=20, nv=6, name='vest')); W = lambda u, w: v.W(np.array(u), np.array(w)); v.trim(.013, .0028, lea); v.trim(.0024, -.0014, at=.019, line=False)
    v.line([W(.5, w) for w in np.linspace(.06, .99, 24)], .010, -.0045, soft=.8)
    for i, w in enumerate(np.linspace(.16, .90, 7)): v.line([W(.478, w), W(.522, w + .055)], .0060, .0030, cord); v.line([W(.522, w), W(.478, w + .055)], .0060, .0030, cord); v.dots(np.array([W(.474, w), W(.526, w)]), .0052, .003, brass)
    for u in (.27, .73): v.line([W(u, w) for w in np.linspace(.36, .99, 20)], .0055, -.0024); v.dots(np.array([W(u + d, w) for w in np.linspace(.40, .95, 9) for d in (-.012, .012)]), .0036, .0020, lea)
    v.line([W(.0, w) for w in np.linspace(.04, .99, 24)], .007, -.003); v.dots(np.array([W(d, w) for w in np.linspace(.10, .95, 11) for d in (.010, .990)]), .0040, .0022, lea)
    # ---- bandolier: segmented hide band over the left shoulder, throwing axes in loops
    k = H / 1.8; s1 = c.add(hard.strap([T(.090, .0, .866), T(.083, -.060, .825), T(.045, -.085, .755), T(-.020, -.085, .690), T(-.075, -.050, .625), T(-.092, .005, .598), T(-.060, .060, .640), T(.0, .080, .715), T(.055, .072, .795)], 'skin', B, w=.092, thick=.010, off=.028, name='bandolier', mat=dlea, closed=True, n=26)); s1.trim(.0050, .0022, bright, at=.004); C, Nn = s1.curve, s1.normals; Tn = unit(np.gradient(C, axis=0)); side = np.cross(Tn, Nn)
    for i in range(0, 64, 4): s1.line([C[i] + side[i] * d + Nn[i] * .010 for d in (-.040, .040)], .0040, -.0026)
    s1.dots(np.array([C[i] + Nn[i] * .012 + side[i] * d for i in range(2, 64, 4) for d in (-.028, .028)]), .0052, .0040, brass)
    prof = lambda d: .0010 + .0085 * k * np.clip(d / (.030 * k), 0, 1) ** .7
    for i, (j, bd) in enumerate(((8, 'chest'), (14, 'chest'), (20, {'chest': .5, 'spine': .5}), (43, 'chest'), (49, 'chest'))):      # small axes: head on the band, haft pointing down under it
        n = Nn[j]; up = unit(side[j] if side[j][2] > 0 else -side[j]); x = np.cross(up, n); F = np.stack([x, up, n], 1); o = C[j] + n * .024; P = hard.smooth_poly(np.array(HATCHET[0]) * .62 * k, 4, HATCHET[1]); h_ = hard.slab(P, bd, f'throwaxe{i}', prof=prof, bevel=.014 * k, mat=axem, lo_step=.040 * k, lo_inner=1., dens=1.1, simp=.003, warp=lambda q: q - A(.030, 0, 0) * k); h_.line([(.020 * k, y, .008) for y in np.linspace(-.02, .02, 5)], .003, -.0012); c.add(h_.xf(F, o + up * .022)); q = lambda y, z=0.: o + up * y * k - x * .030 * k + n * z
        c.add(hard.bar([q(.052, .000), q(.0, .000), q(-.070, -.010), q(-.125, -.022)], np.array([.0130, .0120, .0105, .0135]) * k, bd, f'throwhaft{i}', n=5, k=2, mat=hw2)); s1.line([C[j] + side[j] * d - x * .030 * k + Nn[j] * .010 for d in (-.03, .03)], .03, .001, lea)
    # ---- necklace of teeth and a jaw bone
    P = []
    for a in np.linspace(-1.45, 1.45, 11): u = .5 + a / (2 * np.pi) * .62; z = .868 - .052 * np.cos(a); o = T(np.sin(a) * .058, 0, z); P.append(o + FRONT * (B.rays(o[None], FRONT[None], 0, .4)[0] + .010 + .020 * sstep(.862, .838, z)))
    c.add(hard.bar(P, [.0065], 'chest', 'cord', n=5, k=10, mat=cord)); C2 = catmull(P, 90); dn = unit(b.TR(.80) @ A(0, -.10, -1))
    for i in range(9): x = (i - 4) / 4; q = C2[int(44.5 + 34 * x)]; l = .098 - .040 * abs(x) + (.012 if i % 2 == 0 else -.006); e = unit(dn + X * x * .55); c.add(hard.bar([q - e * .008, q + e * l * .45 + FRONT * .010, q + e * l + FRONT * .001], np.array([.0125, .0130, .0012]) * (1.25 - .35 * abs(x)), 'chest', f'tooth{i}', n=5, k=2, mat=bone, up=FRONT, flat=1.25, keep='all'))
    # ---- belt, sash, skirt flaps, loincloth
    r.chain('tabF', 'hips', [(0, -.140, .548 * H), (0, -.170, .43 * H), (0, -.185, .285 * H)], stiff=.30); r.chain('tabB', 'hips', [(0, .140, .548 * H), (0, .170, .43 * H), (0, .185, .285 * H)], stiff=.30)
    be = c.add(ar.belt(b, lea, z=.598, w=.080, off=.027, thick=.011, name='belt', bind={'hips': .6, 'spine': .4}, buckle_mat=brass, nu=18)); b0 = be[0]; b0.dots(np.array([b0.S(np.array(u), np.array(w)) for u in np.arange(.03, 1, .055) if abs(u - .5) > .07 for w in (.22, .78)]), .0055, .0040, brass)
    sash = c.add(ar.belt(b, team, z=.558, w=.070, off=.017, thick=.012, name='sash', bind='hips', nu=18, tilt=-.012, sag=-.008))[0]; [sash.line([sash.S(np.array(u), np.array(w + .10 * np.sin(u * 20 + i))) for u in np.linspace(0, 1, 60)], .009, -.0045, soft=.9) for i, w in enumerate((.26, .50, .74))]
    for S in 'LR':
        s = ar.side(S); th = [np.radians(a) * s for a in np.linspace(40, 148, 9)]; ds = [unit(A(np.sin(t), -np.cos(t), 0)) for t in th]; tp = [B.rays(np.array([[0, 0, .535 * H]]), d[None], 0, .32, first=False)[0] * d + A(0, 0, .548 * H) + d * .030 for d in ds]; wf = lambda V, S=S: (lambda q: {'hips': 1 - q, 'thigh.' + S: q})(.66 * sstep(.545 * H, .46 * H, V[:, 2]))
        fl = c.add(cl.panel(tp, -Z, wf, L=.135 * H, name='flap.' + S, nu=7, nv=2, n_folds=1.2, depth=.006, flare=.22, mat=vest, out=ds, seed=3 + s, thick=.008, hem=lambda u: 1 - .16 * np.sin(u * 7) * u)); fl.trim(.011, .0024, lea); fl.trim(.0024, -.0013, at=.017, line=False); fl.dots(np.array([fl.S(np.array(u), np.array(.80)) for u in (.10, .30, .50, .70, .90)]), .0062, .0045, brass)
        # ---- wrists and ankles bound in clan cloth, hide straps below
        c.add(snug(b, cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=5, mat=team, off=.008, v0=.42, v1=.97, name='wrap.' + S, nu=11, nv=5, amp=.010, tilt=.6, seed=2 + s), 'elbow.' + S, 'wrist.' + S, .42, .97)); c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=4, mat=lea, off=.007, v0=.74, v1=.89, name='shinwrap.' + S, nu=9, nv=2, amp=.005)); c.add(snug(b, cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=4, mat=team, off=.010, v0=.50, v1=.80, name='legwrap.' + S, nu=11, nv=4, amp=.010, tilt=.6, seed=5 + s), 'knee.' + S, 'ankle.' + S, .50, .80))
        band(b, p, 'shoulder.' + S, 'elbow.' + S, .66, .024, cord, h=.004, tilt=.004, turns=1)
        # ---- hand axes
        ax = ar.axe(b, S, axem, hw, lea, kind=HATCHET, L=(.15, .33), size=1.30, r=.0170, back='hammer', spots=((.36, .009), (.45, .014), (.53, .006)), dens=1.15)
        for q in ax: q.name += S
        c.add(ax); kk = 1.30 * k; hd = c.pick('axehead' + S)[0]; G = in_grip(b, S); zh = .33 * k - .055 * kk; hd.line([G([x * kk, 0, zh + z * kk]) for x, z in ((.140, .066), (.148, .0), (.142, -.060), (.124, -.104))], .0050, -.0018); hd.line([G([x * kk, 0, zh + z * kk]) for x, z in ((.045, .026), (.075, .036), (.105, .052))], .0045, -.0020)
        hd.region(lambda P, a=G([0, 0, zh]), d=G([1, 0, 0]) - G([0, 0, 0]): (np.abs((P - a) @ d - .008 * kk) < .026 * kk).astype(float), iron, h=.0022); c.add(hard.bar([G([0, 0, .312 * k]), G([0, 0, .350 * k])], [.026, .021], 'prop.' + S, 'nut' + S, n=6, k=1, mat=bright, held=True))
    t0 = tab(c, b, 'tabFu', -1, hidem, .62, .175, 11, off=.012, n_folds=2, depth=.008, nv=2); t1 = tab(c, b, 'tabF', -1, team, .52, .300, 21, off=.026, n_folds=2.6, rip=.32, depth=.020); t1.trim(.0035, -.0014, at=.010, line=False); hemband(t1, paint, 7, v=.58)
    t3 = tab(c, b, 'tabB', 1, team, .62, .275, 9, off=.026, n_folds=2.6, rip=.34); t3.trim(.0035, -.0014, at=.010, line=False); hemband(t3, paint, 9, v=.58); c.add(am.pouch(b, lea, at=(.10, .055, .535), size=(.085, .095, .05), trim=brass)); c.add(am.bones_row(b, bone, n=2, z=.548, span=14, L=.10, off=.050)) if False else None
    c.tuck('body', ['wrap*', 'shinwrap*', 'legwrap*'], .012, .05); c.tuck('body', ['vest', 'belt', 'sash'], .013); c.tuck('vest', ['belt'], .009); c.tuck('shinwrap*', 'legwrap*', .004); c.tuck(['tabF', 'tabB', 'tabFu', 'flap*'], 'sash', .003); c.tuck('body', ['tabFu', 'flap*'], .024, .07)
    c.webp_q = dict(base=78, normal=68, orm=60); return c, b
def throw(st, D=1.0):
    "wind-up on the back foot, long arc over the shoulder, release in frame 4, the arm whips through and the body follows"
    from kit.anim import track
    P = moves.put; F = dict(footL=(.06, .36, 0), kneeL=(.25, 1)); K = {0: st, .10 * D: P(st, hips=(0, .02, -.10), hipr=(8, 0, -20), handR=(.24, .30, -.60), head=(-4, 0, 12)), .23 * D: P(st, hips=(0, -.11, -.05), hipr=(-7, 0, -52), spine=(-7, 0, -8), chest=(-11, 0, -14), handR=(.54, -.32, .26), wdR=(.15, -.55, .82), elR=(.8, -.5, .1), handL=(.10, .82, .10), wdL=(.1, .8, .55), elL=(.7, 0, -.6), head=(0, 0, 42)), .33 * D: P(st, hips=(0, -.12, -.05), hipr=(-9, 0, -58), spine=(-9, 0, -10), chest=(-15, 0, -18), handR=(.50, -.42, .42), wdR=(.15, -.92, .35), elR=(.8, -.5, .3), handL=(.10, .84, .16), wdL=(.1, .8, .55), elL=(.7, 0, -.6), head=(0, 0, 48), footL=(.05, .28, .07)),
        .40 * D: P(st, hips=(0, .14, -.11), hipr=(10, 0, 4), spine=(9, 0, 8), chest=(11, 0, 16), handR=(.06, .92, .18), wdR=(-.05, .92, .38), elR=(.9, 0, .1), handL=(.46, .02, -.38), wdL=(.3, .85, .3), head=(-12, 0, -12), **F), .50 * D: P(st, hips=(0, .18, -.17), hipr=(18, 0, 24), spine=(13, 0, 9), chest=(16, 0, 21), handR=(-.34, .66, -.40), wdR=(-.66, .70, .10), elR=(.9, .1, 0), handL=(.56, -.12, -.36), wdL=(.4, .8, .3), head=(-16, 0, -28), footR=(.07, -.12, .04), **F), .62 * D: P(st, hips=(0, .16, -.16), hipr=(16, 0, 22), spine=(12, 0, 8), chest=(14, 0, 18), handR=(-.32, .62, -.44), wdR=(-.62, .74, .05), elR=(.9, .1, 0), handL=(.50, -.06, -.40), wdL=(.4, .8, .3), head=(-15, 0, -24), footR=(.07, -.12, .0), **F),
        .82 * D: P(st, hips=(0, .04, -.09), hipr=(8, 0, -4), handR=(.10, .42, -.56), wdR=(-.10, .85, .30), footL=(.06, .24, .015), footR=(.07, -.17, .02)), D: st}
    return track(K, D, lag=dict(head=.02))
def clips(c):
    cl_ = moves.make(c, 'throw', walk=4.3, death='back', stance=dict(handL=(.36, .26, -.56), wdL=(.10, .92, -.05), handR=(.30, .20, -.54), wdR=(.06, .86, .22), head=(-6, 0, 5)), extra=dict(attack=throw)); k = cl_['attack']; n = c.rig.names.index('prop.R'); c.meta['muzzle'] = [float(x) for x in k.world[1][int(round(.4 * k.fps)), n]]; print('muzzle', c.meta['muzzle']); return cl_
if __name__ == '__main__':
    kit_main(make, clips, team='#A3262B')
