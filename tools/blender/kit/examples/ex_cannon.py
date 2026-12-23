import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from kit.core import *; from kit.body import Body; from kit.char import Character; from kit.part import Part
from kit import armor as ar, arms as am, cloth as cl, hard, moves, multi; from kit.main import kit_main
def man(name, draft, prop=True):
    b = Body(1.78, 'human', legsp=2., arm=1.25, leg=1.25, hd=1.14, hand=1.25, foot=1.12); c = Character(name, b, draft=draft); H = b.H
    skin = c.mat('skin'); eye = c.mat('eye', centers=[b.h(s * .116, -.330, .487) for s in (1, -1)]); mouth = c.mat('plain', col='#3A1614'); teeth = c.mat('bone'); c.alias = {250: eye, 251: teeth, 252: mouth}; steel = c.mat('steel'); team = c.mat('quilt', team=1, size=.05); lea = c.mat('leather'); tr = c.mat('cloth', col='#4E4840'); gold = c.mat('gold'); wood = c.mat('wood'); hair = c.mat('hair', col='#5A3A22', light='#9A6A40'); fire = c.mat('glow', col='#FF8A30')
    f = b.sculpt(h=.0055 if not draft else .009, hands='grip', skin=skin); m = f.mesh(); z = m.V[:, 2]; arm = b.hand_mask(m.V); m.at['mat'] = np.where((z < .50 * H) & ~arm, tr, np.where(((z < b.T(0, 0, .845)[2]) | (np.abs(m.V[:, 0]) > .078 * H)) & ~arm, team, m.at['mat'])); b.limb_uv(m)
    p = Part('body', m, 'skin', tris=1700, dens=.9, keep='cull'); hz = b.h(0, 0, -.02)[2]; p.zones = [(lambda q: (q[:, 2] > hz) & (np.abs(q[:, 0]) < .8 * b.hs), 1.8)]; p.weight = lambda V: 1 + 1.2 * (V[:, 2] > hz); c.add(p)
    c.add(am.helm_kettle(b, steel)); c.add(cl.cowl(b, {'chest': .8, 'neck': .2}, mat=team, r=(.054, .125), z=(.876, .775), nu=14, nv=4, off=.02, field=f)); c.add(ar.beard(b, hair, L=.30)); c.add(cl.ring_skirt(b, lambda V: {'hips': 1 - (t := .8 * sstep(.55 * H, .46 * H, V[:, 2])), 'thigh.L': t * sstep(-.08, .08, V[:, 0]), 'thigh.R': t * (1 - sstep(-.08, .08, V[:, 0]))}, .56, .44, off=(.012, .04), mat=team, nu=12, nv=2)); c.add(ar.belt(b, lea, buckle_mat=gold)); c.add(am.pouch(b, lea, trim=gold)); c.add(am.bandolier(b, lea, studs=gold))
    for S in 'LR': c.add(ar.boot(b, S, lea, top=.12, tris=220))
    if prop: k = ar.haft(.10, .55, .012, wood, 'prop.R'); c.add(ar.in_hand(b, 'R', k + [hard.bar([(0, 0, .53), (0, .02, .58), (.01, 0, .62)], [.018, .014, .002], 'prop.R', 'match', n=5, k=2, mat=fire, held=True)]))
    return c
def make(draft=False):
    C = Character('ex_cannon', None, height=1.9, draft=draft); wood = C.mat('wood', col='#6A4527'); iron = C.mat('iron', rust=.1); bronze = C.mat('bronze'); gold = C.mat('gold'); dark = C.mat('plain', col='#0C0A09'); r = C.rig
    ax = A(0, -.12, .52); r.add('gun', None, A(0, 0, 0), A(0, 0, .5), 0); r.add('barrel', 'gun', A(0, -.10, .74), A(0, -.9, .8), 0); r.add('wheel.L', 'gun', ax + A(.42, 0, 0), None, 0); r.add('wheel.R', 'gun', ax - A(.42, 0, 0), None, 0)
    C.add(am.cannon_barrel(A(0, .22, .74), A(0, -1, .10), 1.45, .125, bronze, gold, dark, 'barrel', n=12))
    for S, s in (('L', 1), ('R', -1)): C.add(am.wheel(ax + A(.42 * s, 0, 0), X, .52, wood, iron, 'wheel.' + S, spokes=8, n=16)); C.add(hard.bar([(s * .20, -.42, .60), (s * .19, .10, .62), (s * .13, .90, .30), (s * .08, 1.45, .075)], [.052, .060, .050, .042], 'gun', 'cheek' + S, n=4, k=5, flat=.55, up=X, mat=wood))
    C.add(hard.bar([ax - A(.46, 0, 0), ax + A(.46, 0, 0)], [.035], 'gun', 'axle', n=6, k=1, mat=iron)); C.add(hard.bar([(-.2, .16, .60), (.2, .16, .60)], [.04], 'gun', 'cross1', n=5, k=1, mat=wood)); C.add(hard.bar([(-.13, 1.3, .13), (.13, 1.3, .13)], [.035], 'gun', 'cross2', n=5, k=1, mat=iron))
    C.a = man('a', draft); C.b = man('b', draft, False); multi.join(C, C.a, (.62, .95, 0), 12, 'a_'); multi.join(C, C.b, (-.62, 1.05, 0), -14, 'b_'); return C, None
def clips(C):
    a = moves.make(multi.view(C, C.a), 'gunner', walk=2.0, kind='walk', attack=1.2); b = moves.make(multi.view(C, C.b), 'loader', walk=2.0, kind='walk', attack=1.2, death='front'); m = lambda n, k, d, **q: multi.merge(C, multi.machine(C, k, d, n=len(a[n].Q), **q), [a[n], b[n]]); w = a['walk']; T = (len(w.Q) - 1) / 30; turn = np.degrees(w.speed * T / .52)
    turn = round(turn / 45) * 45      # whole spokes, so that the loop closes
    return {'idle': m('idle', {0: {}}, 2.), 'walk': m('walk', {0: {'wheel.L': (0, 0, 0)}, T: {'wheel.L': (turn, 0, 0), 'wheel.R': (turn, 0, 0)}}, T, speed=w.speed),
            'attack': m('attack', {.47: {'gun@': (0, 0, 0), 'gun': (0, 0, 0), 'barrel': (0, 0, 0)}, .56: {'gun@': (0, -.30, .03), 'gun': (-4, 0, 0), 'barrel': (-3, 0, 0), 'wheel.L': (-33, 0, 0), 'wheel.R': (-33, 0, 0)}, .70: {'gun@': (0, -.26, 0), 'gun': (0, 0, 0)}, 1.2: {'gun@': (0, 0, 0), 'wheel.L': (0, 0, 0), 'wheel.R': (0, 0, 0)}}, 1.2), 'death': m('death', {.3: {'gun': (0, 0, 0)}, .8: {'gun': (6, 9, 0), 'gun@': (0, 0, -.05), 'wheel.R': (0, 0, 0)}, 1.0: {'wheel.R': (0, 14, 0)}}, 1.2)}
if __name__ == '__main__': kit_main(make, clips)
