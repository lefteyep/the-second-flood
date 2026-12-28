"""plain test body for knight and horse -> doll.glb"""
from kmotion import *; import doll as HD, struct
_s = open(D + '/../tier/doll.py').read(); hv, hf, hJ, hW, hC = HD.build(HORSE); hdrop = np.isin(hJ[:, 0], [I35(x) for x in ('flapL', 'flapR', 'sailA', 'sailB')]) ; inv = {I35(v): J(k) for k, v in HO.items() if v and k[:5] != 'cloth'}
bl = np.isin(hJ[:, 0], [I35('bladeL'), I35('bladeR')]); lum = hC.max(1) > .7; hdrop |= lum
NAMES = NAMES57; HEAD = HEAD57; I = J; H = lambda n: HEAD57[J(n)] if n in NAMES57 else r('head') + V(0, 0, -.055); NB = 57; g = globals(); exec(_s[_s.index('def tube'):_s.index('def build')], g); exec(_s[_s.index('def glb'):_s.index("if __name__")], g)
bone, cloth, steel, dark, wood = (.40, .40, .42), (.05, .10, .32), (.30, .30, .32), (.14, .10, .07), (.24, .14, .07)
_u = open(D + '/../un/doll.py').read().replace("'neck')", "'head')").replace('from umotion import *', ''); a = _u.index('P_ = []'); exec(_u[a:_u.index('def sword')], g); b_ = _u.index('\ndef build(b=None)')
man(1.05); add([r('head') + V(0, 0, -.12), r('head') + V(0, 0, .10)], [.07, .07], 'head', dark); P_[:] = [q for q in P_ if not np.isin(q[2][:, 0], [J('skirtF'), J('skirtB')]).any()]
for j, x in () if TAB else (('skirtF', .13), ('skirtB', -.13)): o = H(j); plate(V(x, 0, o[2] - .25), V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), [(-.13, .25), (.13, .25), (.17, -.17), (.05, -.27), (-.04, -.19), (-.16, -.24)], .008, j, cloth)
G = H('itemR'); add([G + D0 * BUTT, G + D0 * .3, G + D0 * 1.34], [.017, .019, .016], 'itemR', wood); add([G + D0 * 1.32, G + D0 * 1.38, G + D0 * TIP], [(.022, .022), (.034, .012), (.003, .003)], 'itemR', steel)
p1, p2 = H('pennant1'), H('pennant2'); nn = np.cross(D0, C0); plate(p1, C0, D0, nn, [(.0, .12), (.0, -.12), (.29, -.09), (.29, .09)], .006, 'pennant1', cloth); plate(p2, C0, D0, nn, [(.0, .09), (.0, -.09), (.34, -.10), (.10, .0), (.34, .10)], .006, 'pennant2', cloth)
for s, y in (('L', 1), ('R', -1)): o = H('cloth' + s); plate(o + V(0, 0, 0), X, V(0, .18 * y, -1), V(0, 1, 0), [(-.36, 0), (.20, 0), (.24, .62), (.02, .72), (-.20, .62), (-.38, .70)], .008, 'cloth' + s, cloth); add([STIR * V(1, y, 1) + V(.09, 0, -.10), STIR * V(1, y, 1) + V(.09, -y * .05, .3)], [.012, .012], 'hSpine', dark); add([STIR * V(1, y, 1) + V(.09, -.07, -.10), STIR * V(1, y, 1) + V(.09, .07, -.10)], [(.02, .012)] * 2, 'hSpine', steel)
add([V(-.42, 0, 1.70), V(-.56, 0, 1.66), V(-.78, 0, 1.52)], [(.24, .02), (.26, .02), (.14, .02)], 'hHips', cloth); add([V(-.26, 0, 1.76), V(-.20, 0, 1.68), V(0, 0, 1.64), V(.16, 0, 1.70), V(.22, 0, 1.80)], [(.16, .03), (.22, .05), (.22, .05), (.18, .05), (.05, .04)], 'hSpine', dark); add([V(.42, 0, 1.55), V(.60, 0, 1.66)], [(.03, .06), (.03, .08)], 'neck1', dark); add([V(.68, 0, 1.70), V(.90, 0, 1.98)], [(.03, .08), (.03, .07)], 'neck2', dark); hd, no = H('hHead'), V(1.36, 0, 1.46); add([hd + V(.10, 0, .06), (hd + no) / 2 + V(.09, 0, .07)], [(.08, .02), (.05, .02)], 'hHead', steel)
if TAB:
    t = nrm(V(np.sin(np.radians(SF0)), 0, -np.cos(np.radians(SF0)))); o = H('skirtF'); plate(o + t * .25, V(0, 1, 0), t, np.cross(t, V(0, 1, 0)), [(-.14, -.25), (.14, -.25), (.17, .17), (.05, .27), (-.04, .19), (-.16, .24)], .008, 'skirtF', cloth); o = H('skirtB'); t = nrm(V(-.8, 0, -.45)); plate(o + t * .25, V(0, 1, 0), t, np.cross(t, V(0, 1, 0)), [(-.14, -.25), (.14, -.25), (.17, .17), (.05, .27), (-.04, .19), (-.16, .24)], .008, 'skirtB', cloth)
class B_: H = HEAD57
_pk = eval('lambda: build0()') if 'build0' in g else None
def build(b=None):
    keep = ~hdrop; mp = np.cumsum(keep) - 1; f = hf[keep[hf].all(1)]; v = [hv[keep]]; F = [mp[f]]; Jx = np.vectorize(lambda x: inv.get(x, 0))(hJ[keep]); JJ = [Jx]; WW = [hW[keep]]; CC = [hC[keep]]; o = keep.sum()
    for q in P_: v.append(q[0]); F.append(np.asarray(q[1]) + o); JJ.append(q[2]); WW.append(q[3]); CC.append(q[4]); o += len(q[0])
    return [np.concatenate(x) for x in (v, F, JJ, WW, CC)]
glb(B_, D + '/doll.glb')
