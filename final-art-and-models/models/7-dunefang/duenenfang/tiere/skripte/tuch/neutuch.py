"""python3 neutuch.py wolf|hyaene|mastodon : new cloth, straps and iron on the finished animal (<name>.pkl stays) -> <name>_t.pkl"""
import sys, pickle, importlib, time
from bau import *; import kopf; from scipy.spatial import cKDTree
name = sys.argv[1]; t0 = time.time(); A = importlib.import_module(name); S, K = A.S, A.S.k; F = Field(A.body(), getattr(A, 'VOX', .006)); H = kopf.HeadFrame(S, **A.HEAD) if A.HEAD else None; o, cl = A.dress(F, H); D = pickle.load(open(name+'.pkl', 'rb')); b = [m for m in D['m'] if m.name == 'body'][0]; T = cKDTree(b.v)
NEU = {'gurt', 'schnalle'}; ERS = dict(hyaene={'tusk', 'muzzle', 'muzzlejaw', 'muzzlestud', 'muzzlejawstud'}, wolf={'scarf'}).get(name, set()); alt = [n for m, n, j in cl if hasattr(m, 'par')]; D['m'] = [m for m in D['m'] if m.name not in alt and m.name not in ERS]
tu = [m for m, n, j in cl if hasattr(m, 'par')][0]
# fur under the new cloth goes
cv = np.concatenate([m.v[::2] for m, n, j in cl if n not in NEU]); C = cKDTree(cv)
for q in D['m']:
    if q.name != 'coat': continue
    X = q.v.reshape(-1, 15, 3); r = X[:, 1]; bn = b.n if b.n is not None else vnorm(b.v, b.f); N = bn[T.query(r, workers=4)[1]]; _, j_ = C.query(r+N*10*K, workers=4); e = cv[j_]-r; h = (e*N).sum(1); lat = np.linalg.norm(e-N*h[:, None], axis=1); ok = ~((lat < 3.5*K) & (h > -6*K) & (h < 40*K)); print('fur under the cloth', (~ok).sum(), 'of', len(ok)); nv = len(q.v); k = np.repeat(ok, 15); nf = len(q.f)//len(ok); fk = np.repeat(ok, nf)
    for a, w_ in list(q.__dict__.items()):
        if isinstance(w_, np.ndarray) and a != 'f' and len(w_) == nv: setattr(q, a, w_[k])
        elif isinstance(w_, np.ndarray) and len(w_) == len(ok): setattr(q, a, w_[ok])
    q.f = (np.arange(ok.sum())[:, None, None]*15+(q.f.reshape(len(ok), nf, 3)-np.arange(len(ok))[:, None, None]*15)[ok]).reshape(-1, 3)
for m, n, j in [(m, n, j) for m, n, j in o if n in ERS]+cl:
    if n not in NEU | ERS and not hasattr(m, 'par'): continue
    A.bind(m, alt[0] if n in NEU else n, S.px(m.v), T, b.J, b.W); m.name = n; m.__dict__.pop('grid', None); D['m'].append(m)
pickle.dump(D, open(name+'_t.pkl', 'wb')); print(name, 'pieces', len(D['m']), [(m.name, len(m.f)) for m in D['m'][-9:]], f'{time.time()-t0:.0f} s')
