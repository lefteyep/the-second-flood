"""python umhang.py BANK.json OUT.json : where the cape floats in the spells it no longer stands out like a board: the angle from the vertical is softly limited, the lower half hangs steeper than the upper, and a slow wave runs down.
Only the six cape joints of the clips in CLIPS change."""
import json, sys, numpy as np
src, dst = sys.argv[1:3]; F = json.load(open('/root/bew/fig_maelis_bewegung.json')); J = json.load(open(src)); n = J['names']; D = np.fromfile(src.replace('.json', '.bin'), '<f4').reshape(-1, len(n), 3, 4).astype(float)
G = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]]); H = {k: G@np.array(v, float) for k, v in (F['heads'].items() if isinstance(F['heads'], dict) else zip(F['names'], F['heads']))}; TIP = {k: G@np.array(v, float) for k, v in F['tips'].items()}
CLIPS = ('cast', 'castw', 'ult', 'victory', 'victory2'); nrm = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True); UP = np.array([0, 1., 0])
def minrot(a, b):
    v = np.cross(a, b); c = (a*b).sum(1); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]; return np.eye(3)+K+K@K/(1+np.maximum(c, -.98))[:, None, None]
soft = lambda a, lim, k: np.where(a < lim, a, lim+(a-lim)*k)
for c in J['clips']:
    if c['name'] not in CLIPS: continue
    s = slice(c['start'], c['start']+c['frames']); t = np.arange(c['frames'])/30
    for x, (j0, j1, ph) in enumerate((('capeA', 'capeB', 0.), ('capeSL', 'capeTL', .8), ('capeSR', 'capeTR', -.8))):
        i0, i1 = n.index(j0), n.index(j1); R0, R1, T0 = D[s, i0, :, :3].copy(), D[s, i1, :, :3].copy(), D[s, i0, :, 3].copy(); r0 = nrm(H[j1]-H[j0]); r1 = nrm(TIP[j1]-H[j1]); out = []
        for R, r, lim, k, am, de in ((R0, r0, 24., .40, 1.5, 0.), (R1, r1, 16., .28, 5., 1.1)):
            d = nrm(R@r); a = np.degrees(np.arccos(np.clip(-d@UP, -1, 1))); h = nrm(d*[1, 0, 1]+1e-9); b = soft(a, lim, k); b = b+am*np.sin(2*np.pi*.75*t+ph-de)*np.clip((a-lim)/15, 0, 1); q = np.radians(np.maximum(b, 0))[:, None]; e = -UP*np.cos(q)+h*np.sin(q); out.append(minrot(d, e)@R); print(c['name'], j0 if R is R0 else j1, 'angle max', a.max().round(), '->', b.max().round()) if x < 2 else 0
        D[s, i0, :, :3] = out[0]; D[s, i1, :, :3] = out[1]; T = T0+R0@H[j0]-out[0]@H[j0]; D[s, i0, :, 3] = T; D[s, i1, :, 3] = out[0]@H[j1]+T-out[1]@H[j1]          # skinning matrices: place = R head + T
json.dump(J, open(dst, 'w')); D.astype('<f4').tofile(dst.replace('.json', '.bin'))
