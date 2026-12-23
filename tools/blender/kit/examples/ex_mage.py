import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, hard, moves; from kit.main import kit_main
def make(draft=False):
    "hero with robe, cape, loose hair and staff: shows long cloth on chains and the clips cast / ult"
    b = Body(1.78, 'female', hd=1.16, hand=1.15); c = Character('ex_mage', b, draft=draft); H = b.H; r = c.rig
    skin = c.mat('skin', col='#D9A98A', blush='#C06A58', dark='#9A6250', crease=.45); eye = c.mat('eye', iris='#2E7FC8', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)], size=.62); lip = c.mat('plain', col='#6A2A28', rough=.5); red = c.mat('skin', col='#B5605A', crease=.3, rough=.42); teeth = c.mat('bone'); c.alias = {250: eye, 251: teeth, 252: lip}
    team = c.mat('cloth', team=1); under = c.mat('cloth', col='#D8D0BE'); gold = c.mat('gold'); lea = c.mat('leather', col='#4A3020'); wood = c.mat('wood', col='#6B4A2C'); gem = c.mat('crystal', col='#58B8FF'); hair = c.mat('hair', col='#C9C4BC', light='#FFFFFF')
    f = b.sculpt(h=.0055 if not draft else .009, hands=('open', 'grip'), skin=skin, lip=red); m = f.multires([(b.h(-.6, -.62, -.12), b.h(.6, .55, 1.06), .0026 if not draft else .004)]); z = m.V[:, 2]; hand = b.hand_mask(m.V); m.at['mat'] = np.where((z < b.T(0, 0, .845)[2]) & ~hand, team, m.at['mat']); b.limb_uv(m)
    p = Part('body', m, 'skin', tris=3200, dens=1., keep='cull'); hz = b.h(0, 0, -.02)[2]; p.src = f.mesh(); p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 2.2)]; p.weight = lambda V: 1 + 1.6 * (V[:, 2] > hz); p.crop(lambda q: (q[:, 2] < .46 * H) & (q[:, 2] > .09 * H) & (np.abs(q[:, 0]) < .25) & ~b.hand_mask(q)); c.add(p)
    # hair: cap, long locks at the back on a chain
    c.add(ar.hair_cap(b, hair, front=.80, sides=.40, back=.10, thick=.045)); r.chain('hair', 'head', [b.h(0, .36, .40), b.h(0, .46, -.05), b.h(0, .48, -.55), b.h(0, .50, -1.0)], stiff=.55, radius=.03, collide=False)
    for i, a in enumerate(np.linspace(-78, 78, 9)): t = np.radians(a); d = A(np.sin(t), np.cos(t), 0); P = [b.h(*(d * [.27, .36, 0] + [0, .03, .75])), b.h(*(d * [.36, .44, 0] + [0, .03, .30])), b.h(*(d * [.34, .46, 0] + [0, .05, -.25])), b.h(*(d * [.24, .44, 0] + [0, .08, -.65 - .18 * (i % 2)]))]; c.add(ar.lock(P, np.array([.055, .070, .055, .006]) * b.hs * 1.5, lambda V: r.chain_weights(V, 'hair', .10), hair, name=f'lock{i}', up=d, flat=.45, n=6, k=5))
    for s in (1, -1): c.add(ar.lock([b.h(s * .10, -.33, .86), b.h(s * .30, -.26, .62), b.h(s * .345, -.17, .25), b.h(s * .30, -.20, -.10)], np.array([.03, .062, .055, .006]) * b.hs * 1.3, 'head', hair, name=f'front{s}', up=A(s, -.6, 0), flat=.45, n=5, k=5))
    c.add(am.torus(b.h(0, -.02, .70), unit(A(0, .25, 1)), .375 * b.hs, .018 * b.hs, 'head', 'circlet', gold, n=16)); c.add(am.crystal(b.h(0, -.425, .66), Z, .055 * b.hs, .030 * b.hs, gem))
    # robe: skirt in front and back on chains, belt, cape, collar
    for n, y in (('robF', -1), ('robB', 1)): r.chain(n, 'hips', [(0, y * .10, .60 * H), (0, y * .14, .44 * H), (0, y * .17, .26 * H), (0, y * .19, .06 * H)], stiff=.35)
    q = c.add(cl.ring_skirt(b, cl.robe_weights(b, r), .615, .035, off=(.008, .10), mat=team, nu=22, nv=8, n_folds=11, depth=.022, name='robe', dens=1.05)); q.trim(.022, .0016, gold)
    c.add(ar.belt(b, lea, z=.612, w=.05, buckle_mat=gold)); r.chain('cape', 'chest', [b.T(0, .075, .80), b.T(0, .14, .62) + A(0, .02, 0), A(0, .24, .36 * H), A(0, .30, .10 * H)], stiff=.35, collide=False)
    c.add(cl.cape(b, lambda V: r.chain_weights(V, 'cape', .05), width=.17, L=.72, mat=under, name='cape')).trim(.018, .0015, gold); c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=team, r=(.046, .098), z=(.868, .795), nu=16, nv=5, off=.014)).trim(.010, .0016, gold)
    for S in 'LR': c.add(ar.pauldron(b, S, gold, size=.85, lames=1)); c.add(ar.limb_plate(b, 'elbow.' + S, 'wrist.' + S, 'fore.' + S, gold, v=(.45, .98), th=(-150, 150), nu=8, nv=2, name='vambrace.' + S)); c.add(ar.boot(b, S, lea, tris=140))
    c.add(am.staff(b, 'R', wood, gold, gem, wrap_=lea)); c.tuck('body', ['cowl', 'belt', 'pauldron*', 'vambrace*']); c.tuck('robe', 'belt', .004); return c, b
def clips(c): return moves.make(c, 'staff', walk=3.6, cast='point', ult='raise')
if __name__ == '__main__': kit_main(make, clips)
