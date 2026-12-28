"""python tier.py wolf|hyaene|mastodon : builds the full model -> <name>.pkl (list of pieces, joints) """
import sys, pickle, time, importlib
from bau import *; import kopf
from scipy.spatial import cKDTree
def fur(F_v, F_f, n, dens, G, rng, wpx, cover, S, hide=20, wmin=0., lk=None, lfk=1., **k):
    k = {**FUR, **k}
    N = vnorm(F_v, F_f); i, B, P = scatter(F_v, F_f, dens, n//3, rng); i, B, P = [np.repeat(x, 3, 0) for x in (i, B, P)]; P = P+rng.normal(0, 1.3*S.k, P.shape); Nn = nrm((N[F_f[i]]*B[..., None]).sum(1)); D, L, lf, C = G(P); L = L*(lk[F_f[i, 0]] if lk is not None else 1); lf = lf*lfk; keep = np.ones(len(P), bool)
    if cover is not None: d, j = cover[0].query(P+Nn*10*S.k); e = cover[1][j]-P; h = (e*Nn).sum(1); lat = np.linalg.norm(e-Nn*h[:, None], axis=1); keep = ~((lat < 2.5*S.k) & (h > -6*S.k) & (h < 32*S.k)); nah = np.clip(1-(lat/S.k-2.5)/30, 0, 1)*(h > 0); lf = lf*(1-.75*nah); L = L*(1-.35*nah)
    i, B, P, Nn, D, L, lf, C = [x[keep] for x in (i, B, P, Nn, D, L, lf, C)]; mott = fbm(P, .10, 3, 5); C = C*(1+.16*mott[:, None]); T = k.pop('tuft', None)
    if not T: w = np.maximum(L*wpx, wmin*S.k); v, f, c, uv, nn, r = clumps(P, Nn, D, L, lf, w, C, rng, **k); m = M(v, f, c, .8, 0, uv=uv, n=nn, kind='fur'); m.lead = np.zeros(len(v)//15); return m, i, B, r
    # undercoat: short and dense; over it tufts, the longer the hair the more
    kids = T.get('kids', 10); a = np.arange(len(P)) % 100 < 100*T.get('under', .5); g = np.flatnonzero(~a)[::kids]; a = np.flatnonzero(a); Lu = np.minimum(L[a]*.62, T.get('umax', .09)); v, f, c, uv, nn, r = clumps(P[a], Nn[a], D[a], Lu, lf[a], np.maximum(Lu*wpx, wmin*S.k), C[a]*.86, rng, **k); Lt = L[g]*T.get('long', 1.3)
    v2, f2, c2, uv2, n2, r2 = tufts(P[g], Nn[g], D[g], Lt, lf[g], np.clip(Lt*wpx*.55, wmin*S.k*.8, T.get('wmax', .006)), C[g], rng, kids=kids, **{**k, **T.get('k', {})}); m = M(np.r_[v, v2], np.r_[f, f2+len(v)], np.r_[c, c2], .8, 0, uv=np.r_[uv, uv2], n=np.r_[nn, n2], kind='fur'); m.lead = np.r_[np.zeros(len(a)), np.tile(np.r_[1., np.zeros(kids-1)], len(g))]; j = np.r_[a, g]; return m, i[j], B[j], np.r_[r, r2+len(a)]
FUR = {}
def run(name, nbody=99000, nhead=42000, seed=1):
    t0 = time.time(); A = importlib.import_module(name); importlib.import_module(name+'_dress'); S, NAMES = A.S, A.NAMES; K = S.k; rng = np.random.default_rng(seed); IX = NAMES.index; out = []; FUR.clear(); FUR.update(getattr(A, 'FUR', {}))
    B = A.body(); F = Field(B, getattr(A, 'VOX', .006)); v, f = F.mesh(); J, W = weights(B, NAMES, v, 9*K); G = Guides(S, A.G)
    H = None
    if A.HEAD: H = kopf.HeadFrame(S, **A.HEAD); HP, HX, info = kopf.build(H, S, A.KIND); FH = Field(HP, .0022, pad=.02); hv, hf = FH.mesh(); hJ, hW = weights(HP, NAMES, hv, 5*K); _, _, _, hc = G(hv); hc, hr, bare, earin = kopf.paint(H, HP, info, hv, hc*.75)
    o, cl = A.dress(F, H); allc = [m for m, _, _ in o if m.kind != 'metal' or 1]+[m for m, _, _ in cl]; cv = np.concatenate([m.v for m, n_, _ in o+cl if n_ in A.COVER]); cover = (cKDTree(cv), cv)
    _, L, _, C = G(v); skin = M(v, f, C*.60, .85, 0, J, W, kind='skin', name='body'); out.append(skin)
    dens = 1/np.maximum(L, 8*K)**1.25; dens = dens*(A.dens(S.px(v)) if hasattr(A, 'dens') else 1); C_ = A.color if hasattr(A, 'color') else None
    m, i, Bb, r = fur(v, f, getattr(A, 'NB', nbody), dens, G, rng, A.WID, cover, S, lk=A.kurz(S.px(v)) if hasattr(A, 'kurz') else None); wt(m, i, Bb, r, f, J, W, len(NAMES)); m.name = 'coat'
    if C_: m.c = C_(S.px(m.v), m.c, m.uv); skin.c = C_(S.px(skin.v), skin.c, None)
    if hasattr(A, 'relief'): A.relief(skin)
    out.append(m)
    FC = dict(auge=.35, schnauze=.48, wmin=.95, lift=1., **{}) | getattr(A, 'FACE', {})      # face: hair length round the eye and on the muzzle, least width, how far it stands off
    if H:
        head = M(hv, hf, hc, hr, 0, hJ, hW, kind='skin', name='head'); q = H.inv(hv); L = G(hv)[1]; ew = ((hJ == IX('earL'))*hW+(hJ == IX('earR'))*hW).sum(1); ed = np.linalg.norm((np.c_[q[:, 0], np.abs(q[:, 1]), q[:, 2]]-info['eye'])/[1, 1, .8], axis=1); lk = (1-.72*np.clip(ew*1.5, 0, 1))*np.clip(FC['auge']+(ed-13)/40, .3, 1)*np.interp(q[:, 0], [0, 45], [1, FC['schnauze']]); L = L*lk; dn = np.clip(1-1.6*bare, 0, 1)*np.clip(1-1.3*earin, 0, 1)*np.where(F(hv) < -.012, 0, 1)/np.maximum(L, 5*K)**1.3; m, i, Bb, r = fur(hv, hf, getattr(A, 'NH', nhead), dn, G, rng, A.WID*1.05, cover, S, wmin=FC['wmin'], lfk=FC['lift'], lk=lk, **getattr(A, 'HF_', {})); wt(m, i, Bb, r, hf, hJ, hW, len(NAMES)); m.name = 'headcoat'
        if C_: m.c = C_(S.px(m.v), m.c, m.uv); head.c = np.where(bare[:, None] > .3, head.c, C_(S.px(head.v), head.c, None))
        out += [head, m]
        for x, jw in HX: out.append(x.rigid(IX('jaw' if jw else 'head')))
    out += A.claw_list() ; T = cKDTree(v)
    for m, n_, j in o+cl: A.bind(m, n_, S.px(m.v), T, J, W); m.name = m.name or n_; out.append(m)
    pl = [m.v for m in out if m.name == 'ruecken']
    for m in out if pl else []:      # no hair grows through the back plates
        if m.name != 'coat': continue
        t = cKDTree(np.concatenate(pl)); w = m.v.reshape(-1, 15, 3); u = S.px(w[:, 1])[:, 0]; bad = (t.query(w[:, 1])[0] < 42*S.k) & (u > 400)
        for r_ in (4, 7, 10, 13): p_ = w[:, r_]; bad |= (t.query(p_)[0] < 16*S.k) & (S.px(p_)[:, 0] > 500)
        print('hair under plates', bad.sum()); keep = ~bad; R = np.repeat(keep, 15); new = np.cumsum(R)-1; nv = len(R); fm = m.f[R[m.f].all(1)]; m.f = new[fm]
        for a in ('v', 'c', 'r', 'm', 't', 'J', 'W', 'n', 'uv'):
            x = getattr(m, a, None)
            if x is not None and np.ndim(x) and len(x) == nv: setattr(m, a, x[R])
        if getattr(m, 'lead', None) is not None and len(m.lead) == len(keep): m.lead = m.lead[keep]
    n = sum(len(m.f) for m in out); print(name, 'triangles', n, 'fur', sum(len(m.f) for m in out if m.kind == 'fur'), f'{time.time()-t0:.0f} s'); pickle.dump(dict(m=out, names=NAMES), open(name+'.pkl', 'wb')); return out, H
def wt(m, i, B, r, f, J, W, nb):
    D = np.zeros((len(i), nb), np.float32)
    for k in range(3):
        for q in range(3): np.add.at(D, (np.arange(len(i)), J[f[i, k], q]), W[f[i, k], q]*B[:, k])
    a, b = top3(D); m.J, m.W = a[r], b[r]
def picture(name, views=('side', 'front', 'back', 'game', 'head'), res=1., samples=20, src=None):
    import szene as z; d = pickle.load(open(src or name+'.pkl', 'rb')); A = importlib.import_module(name); q = A.VIEW; ims = {}
    z.reset((900, 700), samples); mt = z.mats(); [z.add(m, mt) for m in d['m'] if not (len(m.J) and 'spear' in d['names'] and (m.J[0, 0] == d['names'].index('spear')))]; z.light(); import bpy; r = bpy.context.scene.render
    T = np.array(q['c']); w = q['w']; V = dict(side=((0, 20, 0), (1300, 850), w), front=((20, 0, 0), (700, 850), None), back=((-20, 0, 0), (700, 850), None), game=(tuple(A.VIEW.get('d', 9)*np.array([np.cos(np.radians(50))*.80, np.cos(np.radians(50))*.60, np.sin(np.radians(50))])), (1100, 850), w*1.02))
    for k in views:
        if k == 'head': r.resolution_x, r.resolution_y = 1100, 850; t = np.array(q['h']); z.cam(t, t+np.array([2.4, 1.7, .55]), q['hw'])
        else: d_, rs, o = V[k]; r.resolution_x, r.resolution_y = rs; z.cam(T, T+np.array(d_), o or w*850/1300*(1 if rs[1] > rs[0] else 1))
        z.render(f'/root/w/o/{name}_{k}.png')
if __name__ == '__main__':
    n = sys.argv[1]
    if 'nur' not in sys.argv: run(n); pass
    from multiprocessing import Process
    vs = [a for a in sys.argv[2:] if a in ('side', 'front', 'back', 'game', 'head')]; vs = vs or ['side', 'front', 'game', 'head']; ps = [Process(target=picture, args=(n, vs[i::2])) for i in range(min(2, len(vs)))]; [p.start() for p in ps]; [p.join() for p in ps]
