"""python rockprobe.py : how much hidden thigh shows through the feather skirt in the real movements, seen from 50 degrees (pixels per picture), for several bindings"""
import sys, json, numpy as np; import yrsa, yrig, ygemalt
from yrsa import K; from ek import sst
S = '/mnt/project-files/footmen/modelle/bewegungen/yrsa/skripte/out/yrsa.'; B = json.load(open(S+'json')); D = np.fromfile(S+'bin', '<f4').reshape(-1, 32, 3, 4).astype(float); R = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0.]])   # figure -> file axes
P = [p for p in yrsa.make(.2, hands='game', cloak_on=True) if p.name in ('trousers', 'skirt', 'lining', 'panel', 'boot', 'fauld', 'belt') and getattr(p, 'wf', '') != 'pad']; print([(p.name, len(p.v)) for p in P][:12], len(P))
F = [(c['name'], c['start']+int(f*(c['frames']-1))) for c in B['clips'] if c['name'] in ('ready', 'walk', 'run', 'attack3', 'ult') for f in (.1, .4, .7)]
def test(sk, slim, F=F, log=True):
    w0 = yrig.table; res = {}
    def table(p):
        if getattr(p, 'wf', None) == 'skirt' and sk: y = 910-p.v[:, 2]/K; d = p.v[:, 1]/K; a = sk[2]*sst(sk[0], sk[1], y); l = sst(-.5, .5, d/sk[3]); return {'hips': 1-a, 'thighL': a*l, 'thighR': a*(1-l)}
        return w0(p)
    yrig.table = table; Q = []
    for p in P:
        W = yrig.weights(p); v = p.v.copy(); y = 910-v[:, 2]/K
        if p.name == 'trousers' and slim: s = 1-slim*sst(420, 470, y)*sst(640, 585, y) if 0 else 1-slim*np.clip(sst(410, 460, y), 0, 1)*(1-sst(590, 645, y)); c = np.array([yrsa.px(614, 46*np.sign(p.v[:, 1].mean()), 440)[:2]]); c = np.c_[np.interp(y, [440, 662], [yrsa.px(614, 0, 0)[0], yrsa.px(617, 0, 0)[0]]), np.sign(v[:, 1].mean())*np.interp(y, [440, 662], [46, 78])*K]; v[:, :2] = c+(v[:, :2]-c)*s[:, None]
        Q.append((p, W, v@R.T, y))
    yrig.table = w0
    for n, f in F:
        M = D[f]; vis = 0
        V = [np.einsum('nij,nj->ni', (T := np.einsum('nb,bij->nij', W, M))[..., :3], v)+T[..., 3] for p, W, v, y in Q]
        for yaw in (0, 90, 180, 270):
            a = np.radians(yaw); e = np.radians(50); d = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); u = np.cross(d, r); zb = np.full((420, 420), -1e9, 'f4'); zt = zb.copy()
            for (p, W, v, y), q in zip(Q, V):
                q = q-V[0].mean(0); X, Y, Z = 210+q@r*190, 210-q@u*190, q@d
                if p.name == 'trousers': g = p.f[(y[p.f] < 600).all(1)]; ygemalt.splat(zt, g, X, Y, Z)
                else: ygemalt.splat(zb, p.f, X, Y, Z)
            vis += (zt > zb+.004).sum()/4
        res.setdefault(n, []).append(vis)
    print(sk, slim, 'mean', round(np.mean([np.mean(v) for v in res.values()]), 1), {k: round(max(v)) for k, v in res.items()}, flush=True); return res
if __name__ == '__main__':
    C = [(None, 0), (None, .25), ((385, 500, .96, 85), 0), ((375, 470, .97, 85), 0), ((385, 500, .96, 85), .25), ((375, 470, .97, 85), .25), ((375, 470, .97, 60), .25), ((365, 440, .97, 60), .3)]
    for i in sys.argv[1:]: test(*C[int(i)])
