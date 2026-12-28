"""raw GLB from a .fig with the true joint centres as pivots:  python figglb.py GraveGuard LEVEL SIZE  (reads in/, needs JOINTS from in/<Name>_joints.json) -> in/web/<Name>.glb + mesh_<Name>.json"""
import sys, json, re, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); os.environ['FIG_OUT'] = D + '/in'; name, lv, sz = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
s = open('/mnt/project-files/footmen/modelle/methode/malerei-zurueck/fig2glb.py').read(); J = json.load(open(f'{D}/in/{name}_joints.json'))
a = "    TT = np.einsum('fbij,bj->fbi', R, H)+T"; assert s.count(a) == 1
s = s.replace(a, "    H = np.array(HEADS)[:, [1, 2, 0]]\n" + a).split("if __name__")[0]
g = dict(__file__=D + '/x.py', HEADS=J); exec(compile(s, 'fig2glb', 'exec'), g); g['OUT'] = D + '/in'; g['convert'](name, lv, sz)
L, A = g['read'](f'{D}/in/{name}.fig', 3); P = L['P'] @ g['C'].T / 100; j = np.where(L['W'] > 0, L['J'], 0)
ib = np.tile(np.eye(4), (len(J), 1, 1)); ib[:, 3, :3] = -np.array(J)[:, [1, 2, 0]]
json.dump(dict(v=np.c_[P, j, 0 * j[:, :1], L['W'], 0 * j[:, :1]].tolist(), ib=ib.reshape(-1).tolist()), open(f'{D}/mesh_{name}.json', 'w'))
dom = j[np.arange(len(P)), L['W'].argmax(1)].astype(int)
for b in range(len(J)): q = P[dom == b]; print(b, len(q), np.round(J[b], 2), (np.round(q.min(0), 2), np.round(q.max(0), 2)) if len(q) else '')
