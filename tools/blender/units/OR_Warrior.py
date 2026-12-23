import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, cloth as cl, emblem, hard, moves
from kit.main import kit_main

def make(draft=False):
    b = Body(1.88, 'orc'); c = Character('OR_Warrior', b, draft=draft, gradient=(.86, 1.07)); r = c.rig; H = b.H; J = b.J
    skin = c.mat('orcskin'); eye = c.mat('eye', iris='#E08A2A', white='#C9BC94', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.56); tusk = c.mat('bone', col='#DDD0AE'); mouth = c.mat('plain', col='#2A1212'); c.alias = {250: eye, 251: tusk, 252: mouth}
    iron = c.mat('iron'); bright = c.mat('iron', col='#7C7F84', rough=.38, hammered=.4, rust=.15, light=(.88, .89, .90)); lea = c.mat('leather', col='#4A3223'); dlea = c.mat('leather', col='#33241B'); team = c.mat('cloth', team=1, wear=1.); bone = c.mat('bone'); dark = c.mat('plain', col='#17100C'); wood = c.mat('wood', col='#5E3F28', plank=.095); hw = c.mat('wood', col='#6A4A30', axis=(0, -1, 0)); hair = c.mat('hair', col='#211A17'); paint = c.mat('bone', col='#D8CDB0', crack=.3, rough=.8); steelc = c.mat('steel', col='#8A8E94', rust=.1)
    # ---- skin with fine head and hands
    f = b.sculpt(h=.0055 if not draft else .008, hands='grip', skin=skin); lo = b.h(-.75, -.72, -.12); hi = b.h(.75, .55, 1.08)
    m = f.multires([(lo, hi, .0026 if not draft else .004)]); p = Part('body', m, 'skin', tris=3000, dens=1.0); base = f.mesh(); p.lo = None; p.src = base; p.keep = 'cull'; p.zones = [(lambda q: (q[:, 2] > b.h(0, 0, -.02)[2]) & (np.abs(q[:, 0]) < .8 * b.hs), 2.0)]; headz = b.h(0, 0, .0)[2]; p.weight = lambda V: 1 + 1.0 * sstep(headz - .03, headz + .02, V[:, 2]) + .9 * (np.abs(V[:, 0]) > abs(J['wrist.L'][0])) ; c.add(p)
    p.line([b.h(.19, -.36, .66), b.h(.17, -.41, .56), b.h(.19, -.37, .40), b.h(.21, -.30, .33)], .006, -.0016, tint=(1.05, .72, .62), taper=True)
    # ---- hair, braid
    c.add(ar.hair_cap(b, hair, front=.86, sides=.62, back=.30)); kn = b.h(0, .16, 1.02); r.chain('hair', 'head', [kn + A(0, .02, .03), kn + A(0, .115, -.01), kn + A(0, .165, -.10), kn + A(0, .165, -.20)], stiff=.45, radius=.02, collide=False)
    c.add(hard.bar([kn + A(0, -.01, -.035), kn + A(0, .0, .02), kn + A(0, .02, .045)], [.034, .026, .024], 'head', 'topknot', n=7, k=2, mat=lea)); c.add(ar.braid([kn + A(0, .015, .035), kn + A(0, .06, .055), kn + A(0, .115, -.005), kn + A(0, .150, -.10), kn + A(0, .150, -.18)], [.032, .037, .034, .028, .018], lambda V: r.chain_weights(V, 'hair', .02), hair, lea, tris=190))
    # ---- iron shoulder on the right, leather on the left, straps
    c.add(ar.pauldron(b, 'R', iron, size=1.08, lames=3, trim=None, collar=.026, jag=.0035, seed=4, studs=bright, lame_mat=iron, spikes=[(178, 40, .10, .017, bright), (150, 62, .075, .014, bright), (212, 60, .075, .014, bright), (95, 58, .06, .013, bright)]))
    c.add(ar.pauldron(b, 'L', lea, size=.80, lames=1, trim=None, seed=9, step=.003, studs=bright, jag=.001))
    B = b.f; T = b.T; pt = lambda x, y, z: T(x, y, z)
    s1 = c.add(hard.strap([pt(-.092, .0, .862), pt(-.080, -.066, .815), pt(-.02, -.085, .735), pt(.045, -.080, .665), pt(.092, -.010, .60), pt(.060, .065, .65), pt(-.0, .080, .725), pt(-.066, .068, .81)], 'skin', f, w=.056, thick=.008, name='strapA', mat=lea, closed=True, n=30)); c.add(hard.strap([pt(.158, -.050, .800), pt(.118, -.034, .855), pt(.094, .012, .864), pt(.066, .072, .80), pt(0, .085, .715), pt(-.060, .065, .65), pt(-.095, .0, .605)], 'skin', f, w=.045, thick=.006, name='strapB', mat=dlea, n=16))
    i = 14; c.add(hard.buckle(s1.curve[i] + s1.normals[i] * .011, s1.curve[i + 1] - s1.curve[i - 1], s1.normals[i], 'chest', w=.070, h=.078, r=.0075, mat=bright)); s1.dots(np.array([s1.curve[k] + s1.normals[k] * .0085 for k in (19, 22, 25, 28)]), .006, .003, bright)
    # ---- belt, skull, loincloth
    r.chain('tabF', 'hips', [(0, -.150, .545 * H), (0, -.185, .44 * H), (0, -.200, .31 * H)], stiff=.32); r.chain('tabB', 'hips', [(0, .150, .545 * H), (0, .185, .44 * H), (0, .200, .31 * H)], stiff=.32); tab = lambda n: (lambda V: r.chain_weights(V, n, root_len=.05))
    c.add(ar.belt(b, iron, z=.560, w=.070, off=.014, thick=.012, studs=bright, bind='hips', sag=.0)); c.add(ar.belt(b, dlea, z=.582, w=.030, off=.010, thick=.008, name='belt2', bind={'hips': .7, 'spine': .3}))
    q = B.rays(np.array([[0, 0, .562 * H]]), FRONT[None], 0, .4)[0]; c.add(ar.skull((0, -q - .030, .555 * H), A(0, -1, .10), Z, .100, 'hips', bone, dark, kind='orc', tris=230))
    for y, n, sd in ((-1, 'tabF', 5), (1, 'tabB', 8)):
        hem, us = cl.torn(5, .30, sd); us2 = np.unique(np.r_[us, .5]); ds = [unit(A(np.sin(t), y * np.cos(t), 0)) for t in np.linspace(-1.12, 1.12, 9)]; tp = [B.rays(np.array([[0, 0, .54 * H]]), d[None], 0, .30)[0] * d + A(0, 0, .548 * H) + d * .018 for d in ds]
        t = c.add(cl.panel(tp, unit(A(0, y * .13, -1)), tab(n), L=.275 * H, name=n, nv=3, us=us, hem=hem, n_folds=3.5, depth=.019, flare=.10, point=.0, mat=team, out=[0, y, 0] if False else ds, seed=sd, bulge=.018, dens=1.15, gather=.006))
        g = np.random.default_rng(sd); 
    # ---- arms
    for S in 'LR':
        L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        c.add(cl.wraps(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, turns=6, mat=lea, off=.005, v0=.30, v1=1.02, name='wrap.' + S, nu=8, nv=3)); br = c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, iron, v=(.36, .90), th=(-110, 110), front=ou, off=.015, flare=(.006, .004), nu=7, nv=2, name='bracer.' + S, thick=.008)); br.studs(at=.014, pitch=.040, r=.0062, h=.0045, mat=bright)
        # ---- legs: wrapped shins, iron capped boots
        c.add(ar.boot(b, S, lea, dlea, top=.14, tris=300, bulk=1.05, shaft=1.12, cuff=0)); c.add(cl.wraps(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, turns=7, mat=lea, off=.010, v0=.16, v1=.98, name='shinwrap.' + S, amp=.007, nu=9, nv=4))
        t = unit(A(.22 * ar.side(S), -1, 0)); an = J['ankle.' + S]; a = b.p['foot'] * 1.05; o = np.cross(t, Z); cp = c.add(hard.plate(hard.dome(A(an[0], an[1], 0) + t * .082 * H * a + A(0, 0, .004), np.stack([t, np.cross(Z, t), Z], 1), A(.054, .0335, .040) * H * a, ((-95, 95), (6, 90))), 'toe.' + S, 'toecap.' + S, nu=6, nv=2, thick=.006, mat=iron, out=lambda G: G - (A(an[0], an[1], 0) + t * .06 * H))); cp.trim(.010, .002, bright)
    # ---- axe and shield
    c.add(ar.axe(b, 'R', bright, hw, dlea, kind='bearded', L=(.17, .42), size=1.30, r=.0185, back='hammer', band=iron)); c.add(ar.shield_round(b, 'L', wood, iron, dlea, emblem.tusks(), paint, r=.345, boss=False, esize=.74))
    c.tuck('body', ['wrap*', 'shinwrap*', 'strap*'], .004); c.tuck('body', ['pauldron*', 'lame*']); c.tuck('boot*', 'toecap*', .006); c.tuck('boot*', 'shinwrap*', .004); c.tuck('wrap*', 'bracer*', .004); c.tuck(['tabF', 'tabB'], ['belt', 'belt2'], .003); c.tuck('body', ['tabF', 'tabB'], .006)
    return c, b
def clips(c): return moves.make(c, 'axe_shield', walk=4.0, death='front')
if __name__ == '__main__':
    kit_main(make, clips, team='#A3262B')
