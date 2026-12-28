"""plain test body: cannon on its sled and the two men -> doll_kanone.glb"""
import os; os.environ['FIG'] = 'crewA'
import doll as d; from kanone import *; import struct
def man(front, back, th, off, mir, o):
    d.P_.clear(); d.crew(front, back, th); v, f, J, W, C = d.build(); v = v.copy()
    if mir: v = v @ S; f = f[:, ::-1]; J = np.array(SW)[J]
    return v + off, f, J + o, W, C
parts = [man(.95, .45, .016, OFF[0], 0, 8), man(1.05, .85, .022, OFF[1], 1, 32)]; d.P_.clear(); wood, br, fe, st = (.20, .13, .08), (.42, .26, .12), (.42, .40, .37), (.25, .25, .26); I_ = d.I
def box(c, s, j, col_): d.plate(np.array(c, float), X, Y, Z, [(-s[0], -s[1]), (s[0], -s[1]), (s[0], s[1]), (-s[0], s[1])], s[2], 0, col_); p = d.P_[-1]; d.P_[-1] = (p[0], p[1], np.full_like(p[2], j), p[3], p[4])
d.I = lambda x: x if isinstance(x, int) else I_(x); d.__dict__['I'] = d.I
for y in (-.45, .45): box((.0, y, .09), (1.5, .09, .09), 1, st); box((.15, y * .85, .42), (.95, .06, .09), 1, wood)
box((.1, 0, .30), (.85, .36, .16), 1, wood); box((-.2, 0, .60), (.45, .22, .16), 1, wood)
def tb(pts, rad, js, c): v, f, J, W = d.tube([np.array(p, float) for p in pts], [(r, r) for r in rad], js, None, 14, 4); d.P_.append((v, f, J, W, np.tile(np.array(c, float), (len(v), 1))))
tb([(-.68, 0, .91), (-.6, 0, .91), (.2, 0, .91), (1.4, 0, .91), (1.48, 0, .91)], [.06, .17, .17, .13, .15], [2] * 5, br); tb([(-.05, 0, .95), (.15, 0, .97), (.45, 0, .93)], [.30, .32, .22], [3] * 3, fe)
for i, y in ((5, 1), (7, -1)): box((-.62, .56 * y, .42), (.06, .02, .16), i, (.05, .10, .30))
for i, j, h in ((4, 8 + N24.index('itemR'), OFF[0] + H('itemR')), (6, 32 + N24.index('itemL'), OFF[1] + H('itemL'))): tb([CH[i], CH[i] * .67 + h * .33, CH[i] * .33 + h * .67, h], [.022] * 4, [i, i, j, j], (.45, .36, .22))
v = []; f = []; J = []; W = []; C = []; o = 0
for a, b, c, e, g in parts + [d.build()]: v.append(a); f.append(b + o); J.append(c); W.append(e); C.append(g); o += len(a)
full = [np.concatenate(x) for x in (v, f, J, W, C)]; d.build = lambda b=None: full; d.NB = 56; d.NAMES = CN + ['a_' + x for x in N24] + ['b_' + x for x in N24]
class B: H = np.r_[CH, HEAD[:24] + OFF[0], HEAD[:24] + OFF[1]]
d.glb(B, D + '/doll_kanone.glb')
