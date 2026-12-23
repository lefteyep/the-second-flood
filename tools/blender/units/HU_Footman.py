import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from kit.core import *
from kit.body import Body
from kit.char import Character
from kit.part import Part
from kit import armor as ar, cloth as cl, emblem, hard, moves
from kit.main import kit_main

def make(draft=False):
    b = Body(1.80, 'human', legsp=2.6, sh=.138, arm=1.34, leg=1.36, wa=1.08, ch=1.20, hd=1.12, hand=1.28, foot=1.16, nk=1.3); c = Character('HU_Footman', b, draft=draft); r = c.rig; H = b.H; J = b.J
    # ---- materials
    steel = c.mat('steel'); gold = c.mat('gold'); mail = c.mat('mail'); lea = c.mat('leather'); dlea = c.mat('leather', col='#3A2C22'); trouser = c.mat('cloth', col='#5A5148'); team = c.mat('cloth', team=1); dark = c.mat('plain', col='#0B0B0D'); wood = c.mat('wood', plank=.07); silver = c.mat('steel', col='#C9CED6', rough=.36, metal=.75, dent=.3); sole = c.mat('leather', col='#2A1E17')
    blade = c.mat('steel', col='#A9B0BA', rough=.28, dent=.2)
    fal = emblem.falcon()
    # ---- under layer: mail shirt and trousers
    f = b.sculpt(h=.006, head=False, hands=None, skin=1); f.displace(lambda P: .006 * sstep(.45 * H, .50 * H, P[..., 2]))
    m = f.mesh(); m.at['mat'] = np.where(m.V[:, 2] > .47 * H, mail, trouser); b.limb_uv(m); c.add(Part('body', m, 'skin', tris=1100, dens=.62, keep='cull'))
    # ---- secondary bones for the tabard
    r.chain('tabF', 'hips', [(0, -.115, .565 * H), (0, -.150, .46 * H), (0, -.165, .345 * H)], stiff=.30); r.chain('tabB', 'hips', [(0, .125, .565 * H), (0, .150, .46 * H), (0, .165, .345 * H)], stiff=.30)
    # ---- mail skirt below, surcoat on the chest, tabard front and back
    sk = c.add(cl.ring_skirt(b, lambda V: skirt_w(r, V, H), .56, .415, off=(.010, .030), n_folds=7, depth=.005, mat=mail, nu=16, nv=3, name='mailskirt', dens=.8))
    top = c.add(ar.breastplate(b, team, z=(.835, .565), off=.013, keel=.004, waist=.004, thick=.005, name='surcoat', add=lambda u, v: cl.folds(u, v, 9, .0085, 6, .1) + .003 * np.sin(u * 23 + v * 7)))
    top.emblem(fal, b.T(0, -.10, .682), X, Z, .112, h=.0022, mat=silver, n=FRONT)
    # split surcoat skirt: two broad panels in front, one behind, gold hem (ref 03)
    D = lambda t, y: unit(A(np.sin(t), y * np.cos(t), 0)); tops = lambda t0, t1, y: [b.f.rays(np.array([[0, 0, .57 * H]]), D(t, y)[None], 0, .4, first=False)[0] * D(t, y) + A(0, 0, .572 * H) + D(t, y) * .024 for t in np.linspace(t0, t1, 9)]
    for y, n, spans in ((-1, 'tabF', ((-1.50, -.035), (.035, 1.50))), (1, 'tabB', ((-1.60, 1.60),))):
        for i, (t0, t1) in enumerate(spans):
            wide = t1 - t0; q = c.add(cl.panel(tops(t0, t1, y), [unit(D(t, y) * .25 - Z) for t in np.linspace(t0, t1, 9)], coat(r, n, H), L=.232 * H, name=f'{n}{i}', nu=5 if wide < 2 else 9, nv=3, n_folds=1.5 * wide, depth=.011, flare=.06, point=0, mat=team, out=[D(t, y) for t in np.linspace(t0, t1, 9)], seed=3 + y + i, bulge=.012, dens=1.05)); q.trim(.013, .0018, silver); q.line(q.S(np.linspace(.06, .94, 24), np.full(24, .80)), .004, .0012, silver) if False else None
    # ---- belt, pouch
    c.add(ar.belt(b, lea, z=.578, w=.044, off=.024, buckle_mat=gold)); c.add(ar.belt(b, dlea, z=.560, w=.026, off=.029, tilt=.022, name='belt2', thick=.007))
    c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=team, r=(.054, .112), z=(.874, .782), nu=16, nv=5, depth=.010, dens=1.1, off=.020, field=f)).trim(.010, .0016, gold)
    # ---- arms
    for S in 'LR':
        c.add(ar.pauldron(b, S, steel, size=1.12, lames=3, trim=gold, flare=.010, collar=.018))
        c.add(ar.cop(b, 'elbow', S, steel, gold, wing=.008)); L, d, fr, ou = b.limb('elbow.' + S, 'wrist.' + S)
        c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, steel, v=(.24, 1.0), off=.010, ridge=.005, flare=(.006, .008), front=ou, trim=gold, nu=9, nv=3, name='vambrace.' + S))
        c.add(ar.glove(b, S, dlea, plate_mat=steel))
        # ---- legs
        c.add(ar.boot(b, S, lea, sole, top=.075, tris=300, cuff=0)); c.add(ar.cop(b, 'knee', S, steel, gold, wing=.012, r=.036))
        c.add(ar.limb_plate(b, 'knee.' + S, 'ankle.' + S, 'shin.' + S, steel, v=(.14, .93), off=.008, ridge=.008, flare=(.008, .007), trim=gold, point=.02, nu=9, nv=3, name='greave.' + S))
        c.add(ar.limb_plate(b, 'thigh.' + S, 'knee.' + S, 'thigh.' + S, steel, v=(.30, .93), th=(-150, 150), off=.010, ridge=.004, flare=(.004, .006), nu=8, nv=3, name='cuisse.' + S))
    c.add(ar.helm_sallet(b, steel, gold, dark))
    # ---- shield and sword
    c.add(ar.shield_kite(b, 'L', team, steel, wood, lea, fal, silver, line=gold)); c.add(ar.sword(b, 'R', blade, gold, dlea))
    c.tuck('body', ['surcoat', 'mailskirt', 'greave*', 'cuisse*', 'vambrace*']); c.tuck('body', ['cowl', 'pauldron*'], .014, .05); c.tuck('boot*', 'greave*'); c.tuck(['mailskirt', 'body'], ['tabF*', 'tabB*']); c.tuck(['tabF*', 'tabB*', 'surcoat', 'mailskirt'], ['belt', 'belt2'], .004); c.tuck('surcoat', 'cowl', .012, .05)
    return c, b
def coat(r, n, H):
    "cloth over the legs: middle follows the simulated chain, the sides follow the thighs"
    def w(V):
        k = sstep(.085, .02, np.abs(V[:, 0])); a = r.chain_weights(V, n, root_len=.05); d = {q: v * k for q, v in a.items()}
        for q, v in skirt_w(r, V, H).items(): d[q] = d.get(q, 0) + v * (1 - k)
        return d
    return w
def skirt_w(r, V, H):
    "skirt weights: hips at the belt, thighs toward the hem, soft change in the middle"
    t = .92 * sstep(.560 * H, .47 * H, V[:, 2]); s = sstep(-.09, .09, V[:, 0]); return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}
def clips(c): return moves.make(c, 'sword_shield', walk=4.0)
if __name__ == '__main__':
    kit_main(make, clips, team='#2C5FC4')
