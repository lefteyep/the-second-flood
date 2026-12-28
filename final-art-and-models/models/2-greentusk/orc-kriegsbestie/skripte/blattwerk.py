"""painted model sheet -> 3D: colour and fine relief of one class of the sheet (skin, fur, cloth, iron, ivory) on any piece; shells that follow a body and are cut along sheet outlines; chains"""
from bau import *; import cv2
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
class Blatt:
    """views: side (u, v), front (centre x), back (centre x); all at one scale"""
    def __init__(s, path, sheet, xf, xb, split, dv=(0, 0, 0)):
        s.im = cv2.imread(path)[..., ::-1].astype(np.float32)/255; s.S = sheet; s.xf, s.xb = xf, xb; s.sp = split; s.dv = dv; h = cv2.cvtColor(s.im, cv2.COLOR_RGB2HSV); s.H, s.Sa, s.V = h[..., 0], h[..., 1], h[..., 2]; b = lambda a, k=5: cv2.blur(a.astype(np.float32), (k, k)); s.b = b; g0 = np.median(s.im[:30], (0, 1)); d = np.abs(s.im-g0).max(-1); bg = (b(d, 5) < .045); s.bg = cv2.dilate(cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9))), np.ones((5, 5))) > 0; s.k = {}; s.idx = {}; s.lum = s.im.mean(-1); s.yy, s.xx = np.mgrid[:s.im.shape[0], :s.im.shape[1]]
    def klasse(s, name, ok, er=1): ok = ok & ~s.bg; ok = cv2.morphologyEx(ok.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))); s.k[name] = (cv2.erode(ok, np.ones((2*er+1,)*2)) if er else ok) > 0
    def views(s, P):
        q = s.S.px(P); return (q[:, 0], q[:, 1]+s.dv[0]), (s.xf+q[:, 2], q[:, 1]+s.dv[1]), (s.xb-q[:, 2], q[:, 1]+s.dv[2])
    def farbe(s, name, P, N, p=3., wv=(1, 1, 1), relief=0., rng=None, jit=0., glatt=.6, far=30, hp=7, seite=None):
        """colour of the class at every point (nearest class pixel when hidden), and the fine light/dark as height -1..1"""
        rng = rng or np.random.default_rng(4); im = cv2.GaussianBlur(s.im, (0, 0), glatt); l = np.log(s.lum+.03); hpf = np.clip((l-cv2.GaussianBlur(l, (0, 0), hp))*2.2, -1, 1); ww = np.stack([np.abs(N[:, 1]), np.clip(N[:, 0], 0, 1), np.clip(-N[:, 0], 0, 1)], 1)**p*np.array(wv)+1e-5; C = 0; Hh = 0; W = 0; sp = [0, s.sp[0], s.sp[1], s.sp[2]]
        for i, (x, y) in enumerate(s.views(P)):
            if wv[i] == 0: continue
            key = (name, i); a, b = sp[i], sp[i+1]
            if key not in s.idx: ok = s.k[name][:, a:b]; s.idx[key] = distance_transform_edt(~ok, return_indices=True)
            D, J = s.idx[key]; x = x+rng.normal(0, jit, len(x)); y = y+rng.normal(0, jit, len(y)); xi = np.clip(np.round(x-a).astype(int), 0, b-a-1); yi = np.clip(np.round(y).astype(int), 0, len(im)-1); d = D[yi, xi]; r = np.stack([noise3(P, .05*s.S.k/.0042, 91), noise3(P, .05*s.S.k/.0042, 92)])*np.minimum(d*.9, 26)*(d > 0); y2 = np.clip(np.round(J[0][yi, xi]+r[0]).astype(int), 0, len(im)-1); x2 = np.clip(np.round(J[1][yi, xi]+r[1]).astype(int), 0, b-a-1); yj, xj = J[0][y2, x2], J[1][y2, x2]; fr = d == 0
            c = im[yj, xj+a]; c[fr] = np.stack([map_coordinates(im[..., q], [y[fr], x[fr]], order=1, mode='nearest') for q in range(3)], 1); h = np.where(fr, map_coordinates(hpf, [y, x], order=1, mode='nearest'), 0); w = ww[:, i]*np.exp(-d/far)+1e-7; C = C+c*w[:, None]; Hh = Hh+h*w; W = W+w
        return C/W[:, None], Hh/W
def iso(F, level=0., asym=False):
    G = np.concatenate([F.D[:, 1:][:, ::-1], F.D], 1); v, f, _, _ = marching_cubes(G, level); v = v*F.h+F.lo-[0, (F.n[1]-1)*F.h, 0]; f = f[:, ::-1] if ((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0) else f; return v, f
def split4(v, f, *att):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel(); m = len(v); a, b, c = [m+x for x in np.split(i, 3)]; mid = lambda x: np.concatenate([x, (x[u[:, 0]]+x[u[:, 1]])/2]); return (mid(v), np.concatenate([np.stack([f[:, 0], a, c], 1), np.stack([a, f[:, 1], b], 1), np.stack([c, b, f[:, 2]], 1), np.stack([a, b, c], 1)]))+tuple(mid(x) for x in att)
def clip(v, f, s):
    """keeps s > 0, triangles cut exactly along s = 0"""
    v0 = v; k = (s[f] > 0).sum(1); keep = f[k == 3]; out = [keep]; new = []; at = len(v); ed = {}
    P = []; Fz = []
    for n in (1, 2):
        g = f[k == n]; pos = s[g] > 0; i = np.argmax(pos if n == 1 else ~pos, 1); a = g[np.arange(len(g)), i]; b = g[np.arange(len(g)), (i+1) % 3]; c = g[np.arange(len(g)), (i+2) % 3]; cut = lambda x, y: (np.sort(np.stack([x, y], 1), 1)); ab, ac = cut(a, b), cut(a, c); Fz.append((n, a, b, c, ab, ac))
    E = np.concatenate([x for z in Fz for x in (z[4], z[5])]); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); t = s[u[:, 0]]/(s[u[:, 0]]-s[u[:, 1]]+1e-12); nv = v[u[:, 0]]+(v[u[:, 1]]-v[u[:, 0]])*t[:, None]; o = 0
    for n, a, b, c, ab, ac in Fz:
        m = len(a); i1 = inv[o:o+m]+at; i2 = inv[o+m:o+2*m]+at; o += 2*m
        if n == 1: out.append(np.stack([a, i1, i2], 1))
        else: out += [np.stack([i1, b, c], 1), np.stack([i1, c, i2], 1)]
    F = np.concatenate(out); V = np.concatenate([v, nv]); U, i = np.unique(F, return_inverse=True); return V[U], i.reshape(-1, 3)
def thick(v, f, th):
    """gives a cut shell a back and an edge; th number or per point. returns v, f, inner flag, index of the source point"""
    n = vnorm(v, f); o = len(v); a = v; b = v-n*(np.broadcast_to(th, (o,)))[:, None]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = np.sort(e, 1); u, ix, ct = np.unique(key[:, 0]*o+key[:, 1], return_index=True, return_counts=True); e = e[ix[ct == 1]]; F = np.concatenate([f, f[:, ::-1]+o, np.stack([e[:, 1], e[:, 0], e[:, 0]+o], 1), np.stack([e[:, 1], e[:, 0]+o, e[:, 1]+o], 1)]); return np.r_[a, b], F, np.r_[np.zeros(o, bool), np.ones(o, bool)], np.r_[np.arange(o), np.arange(o)]
def pieces(v, f, least=.02):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; k, l = connected_components(coo_matrix((np.ones(2*len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v))), False); c = np.bincount(l); ok = c[l] > least*len(v); g = f[ok[f].all(1)]; u, i = np.unique(g, return_inverse=True); return v[u], i.reshape(-1, 3)
def poly(pts, x, y):
    p = np.array(pts, float); d = np.full(x.shape, 1e9); s = np.zeros(x.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        ab = b-a; t = np.clip(((x-a[0])*ab[0]+(y-a[1])*ab[1])/(ab@ab), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-t*ab[0], y-a[1]-t*ab[1])); s ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(s, d, -d)
def star(cx, cy, r, turn=0.): a = np.radians(-90+turn)+np.arange(10)*np.pi/5; q = np.where(np.arange(10) % 2, r*.42, r); return [(cx+q[i]*np.cos(a[i]), cy+q[i]*np.sin(a[i])) for i in range(10)]
def link(L, W, r, n=30, m=12):
    """one oval chain link in the x-y plane, long in x"""
    a = np.linspace(0, 2*np.pi, n, endpoint=False); s = (L-W)/2; c = np.stack([np.cos(a)*W/2+np.clip(np.cos(a)*3, -1, 1)*s, np.sin(a)*W/2, 0*a], 1); d = nrm(np.roll(c, -1, 0)-np.roll(c, 1, 0)); z = np.array([0, 0, 1.]); w = np.cross(d, z); b = np.linspace(0, 2*np.pi, m, endpoint=False); v = (c[:, None]+(np.cos(b)[None, :, None]*w[:, None]+np.sin(b)[None, :, None]*z)*r).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); i2, j2 = (i+1) % n, (j+1) % m; f = np.concatenate([np.stack([i*m+j, i2*m+j, i2*m+j2], 1), np.stack([i*m+j, i2*m+j2, i*m+j2], 1)]); return orient(v, f)
def chain(C, K, L=17., W=11., r=2.9, up=None, sd=1, n=30, m=12, closed=False, col=None):
    """links along a dense curve C (metres), sizes in sheet px; up = surface normal along the curve"""
    from tuch import old_iron
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; st = (L-2*r-1.2)*K; k = max(int(d[-1]/st), 1); s = (np.arange(k)+.5)*d[-1]/k; c = np.stack([np.interp(s, d, C[:, i]) for i in range(3)], 1); T = nrm(np.gradient(C, axis=0)); T = nrm(np.stack([np.interp(s, d, T[:, i]) for i in range(3)], 1)); U = np.stack([np.interp(s, d, up[:, i]) for i in range(3)], 1) if up is not None else np.tile([.1, .2, 1.], (k, 1)); U = nrm(U-T*(U*T).sum(1, keepdims=True)); B = np.cross(U, T); v0, f0 = link(L*K, W*K, r*K, n, m); rg = np.random.default_rng(sd); V = []; F = []
    for i in range(k): a = np.radians(45*(1 if i % 2 else -1)+rg.normal(0, 7)); X = T[i]; Y = np.cos(a)*B[i]+np.sin(a)*U[i]; Z = np.cross(X, Y); V.append(c[i]+v0@np.stack([X, Y, Z])); F.append(f0+i*len(v0))
    V = np.concatenate(V); F = np.concatenate(F); c_, ro, me = old_iron(V, K*.8, sd, .15); g_ = c_.mean(1, keepdims=True); c_ = (c_*.45+g_*.55)*1.55*(1+.25*(noise3(V, .1, sd)[:, None])); return M(V, F, np.clip(c_, 0, 1), ro, me, kind='metal', name='kette')
def haut(F, bl, name, relief, sub=0, level=0., **k):
    """closed skin of a field with painted colour and relief (metres)"""
    v, f = iso(F, level)
    for _ in range(sub): v, f = split4(v, f)
    if sub: v = v-F.grad(v, F.h)*np.clip(F(v)-level, -.01, .01)[:, None]*.7
    N = vnorm(v, f); c, h = bl.farbe(name, v, N, **k); v = v+N*(h*relief)[:, None]; return v, f, N, c, h
