import json, sys, hirsch, reitbewegung, numpy as np
r = hirsch.rig(); Z = dict(np.load('aus_hi/netz.npz')); clips, L, sp, g = reitbewegung.alle(r, (Z['P'], Z['J'], Z['w'])); s = 0; CL = {}
for n, c in clips: CL[n] = (s, len(c)); s += len(c)
Z.update(M=np.concatenate([c for _, c in clips]), L=L, CL=json.dumps(CL)); 
w, J, P = Z['w'], Z['J'], Z['P']; k = np.arange(0, len(P), 40)
for n, A in clips+[('run', L)]:
    lo = [];
    for a in A: T = np.einsum('nk,nkij->nij', w[k], a[J[k]]); lo.append((np.einsum('nij,nj->ni', T[..., :3], P[k])+T[..., 3])[:, 2].min())
    print(n, len(A), 'tiefster Punkt', '%.3f .. %.3f' % (min(lo), max(lo)), 'bei', int(np.argmin(lo)))
np.savez('aus_hi/netz.npz', **Z)
