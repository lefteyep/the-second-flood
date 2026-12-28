"""lowest points of a figure in its clips: python low.py FIG [clip ...]  -> lowest point of each joint's share (metres above the floor): least over the clip, and at its end"""
import sys, json, numpy as np
f = sys.argv[1]; v = np.array(json.load(open(f'mesh_{f}.json'))['v']); ib = np.array(json.load(open(f'mesh_{f}.json'))['ib']).reshape(-1, 4, 4); b = json.load(open(f'out/{f}.json')); nb = b['joints']; A = np.fromfile(f'out/{f}.bin', '<f4').reshape(-1, nb, 3, 4); P = v[:, :3]; j = v[:, 3:7].astype(int); w = v[:, 7:11]; ip = ib[:, 3, :3]; dom = j[np.arange(len(P)), w.argmax(1)]; use = P[:, 1] > -.2
def low(a):      # joint matrices: rotation and place of the joint
    y = np.zeros(len(P))
    for k in range(3): r = a[j[:, k]]; y += w[:, k] * (np.einsum('ni,ni->n', r[:, 1, :3], P + (ip[j[:, k]] if JM else 0)) + r[:, 1, 3])
    return y
JM = np.abs(A[0][:, :, 3] + 0).max() > 1
for c in b['clips']:
    if len(sys.argv) > 2 and c['name'] not in sys.argv[2:]: continue
    F = range(c['start'], c['start'] + c['frames'], 3); Y = np.array([low(A[i]) for i in F]); G = {}
    for d in np.unique(dom[use]): m = (dom == d) & use; G[b['names'][d]] = (round(float(np.sort(Y[:, m], 1)[:, :3].mean(1).min()), 2), round(float(np.sort(Y[-1, m])[:3].mean()), 2))
    o = sorted(G.items(), key=lambda t: t[1][0])[:5]; print(f"{c['name']:9s}", ' '.join(f'{k} {x[0]}/{x[1]}' for k, x in o), '| item', G.get('itemR'), G.get('itemL'))
