"""worn cloth over a back, leather straps and dark iron: shared by wolf, hyena, mastodon"""
from bau import *; import cv2
YEL = np.array([.98, .635, .085]); INK = np.array([.14, .09, .055]); HIDE = np.array([.34, .235, .19]); FE = np.array([.20, .19, .19])
def fetzen(x, seed, tief=70, breit=16, ab=38):
    """depth of the tears along a hem: narrow notches of very different depth, long strips stay between them"""
    r = np.random.default_rng(seed); e = 0*x; p = x.min()
    while p < x.max(): t = tief*r.uniform(.15, 1)**1.3; b = breit*r.uniform(.5, 1.25); d = np.abs(x-p)/b; e = np.maximum(e, t*np.clip(1-d, 0, 1)**.75); p += ab*r.uniform(.45, 1.5)
    return e
def cloth(F, S, us, ph, ax, off, folds, hem, front, cut, band=None, bw=14, per=24, amp=1., gap=None, dip=10, ulim=None, seed=1, tear=1., drop=.35, strip=70, lang=22, schraeg=.35, ab=38, dick=1.5, steil=1.35, fall=150, wurf=10, takt=.055, ende=None, mitte=0):
    """us columns along the body, ph angles from the ridge; folds(U, H) gives height 0..1 and px; hem(u), front(v), cut in sheet px"""
    K = S.k; U, H = np.meshgrid(us, ph, indexing='ij'); h = np.abs(H); sg = np.sign(H)+.1; Uc = np.minimum(U, ulim) if ulim else U; O = S(np.stack([U, ax(U), 0*U], -1)); Oc = S(np.stack([Uc, ax(Uc), 0*U], -1)); Hc = np.clip(H, -steil, steil); ex = np.clip(h-steil, 0, None)*fall; D = np.stack([0*U, np.sin(Hc), np.cos(Hc)], -1); b = 4
    t = cast(F, Oc[::b, ::b], D[::b, ::b], 1.0 if K < .005 else 2.2, K*off*np.ones(U[::b, ::b].shape), 60); t = gaussian_filter(t, 1.5, mode='nearest'); t = cv2.resize(t, (U.shape[1], U.shape[0]), interpolation=cv2.INTER_CUBIC)-K*drop*(np.minimum(U, ende or 1e9)-Uc)
    # from the widest place on the cloth hangs straight down, always outside the legs
    X = O+D*t[..., None]; X[..., 2] -= ex*K
    if ende: ue = np.clip(U-ende, 0, None); X += (S(np.stack([ende+.16*ue+18*(1-np.exp(-ue/18.)), 0*U, 0*U], -1))-S(np.stack([ende+ue, 0*U, 0*U], -1)))*(ue > 0)[..., None]; X[..., 2] -= 1.1*ue*K
    Q = X[::b, ::b].copy(); y0 = np.abs(Q[..., 1]); Q[..., 1] = 0; Q[..., 0] = Oc[::b, ::b, 0]; Dq = np.zeros(Q.shape); Dq[..., 1] = np.where(H[::b, ::b] > 0, 1, -1); ys = cast(F, Q, Dq, 1.0 if K < .005 else 2.2, K*off*np.ones(y0.shape), 60); hg = ex[::b, ::b] > 0; y1 = np.where(hg, np.maximum(y0+.05*ex[::b, ::b]*K, ys), y0); m1 = np.maximum.accumulate; mid = y1.shape[1]//2; y1[:, mid:] = np.where(hg[:, mid:], m1(np.where(hg[:, mid:], y1[:, mid:], 0), 1), y1[:, mid:]); y1[:, :mid] = np.where(hg[:, :mid], m1(np.where(hg[:, :mid], y1[:, :mid], 0)[:, ::-1], 1)[:, ::-1], y1[:, :mid]); dy = gaussian_filter((y1-y0)*np.where(H[::b, ::b] > 0, 1, -1), (3, 2.2), mode='nearest'); X[..., 1] += cv2.resize(dy, (U.shape[1], U.shape[0]), interpolation=cv2.INTER_CUBIC)
    r, px = folds(U, H); q0 = S.px(X); fl = np.clip((h-steil+.25)/.5, 0, 1); rp = ridge(U*takt+.9*noise3(np.stack([U/50, h, sg], -1), .5, 71)+schraeg*(q0[..., 1]-ax(U))*takt*-.6)**2; px = px*(1-.4*fl)+wurf*fl*rp; r = r*(1-.6*fl)+.75*fl*rp; n1 = lambda x, k: noise3(np.stack([x, sg*3, 0*U], -1), .5, k+seed); v = q0[..., 1]
    e = hem(U)+tear*(9*n1(U/40, 1)+12*n1(U/15, 2)+7*n1(U/6, 7)+4*n1(U/3, 3)); us_ = U-schraeg*(v-hem(U))+5*n1(v/22, 5); e = e+lang-np.where(H > 0, fetzen(us_, seed+3, strip, .42*ab, ab), fetzen(us_, seed+8, strip, .42*ab, ab)); e = e-(mitte*np.clip(1.2-h/.6, 0, 1)*np.clip((U-ende)/12, 0, 1) if mitte else 0); fr = front(v, U)+4*n1(v/13, 6)+2*n1(v/5, 16); cu = cut+tear*(14*n1(H*5, 8)+9*n1(H*14, 9)+5*n1(H*40, 10)); hole = noise3(np.stack([U/20, H*6, 0*U], -1), .5, 12+seed)
    keep = (v < e) & (U > fr) & (U < cu) & ~((hole > .70) & ((v > e-55) | (U > cu-60)))
    if gap is not None: keep &= h > gap(U)+.02*n1(U/12, 20)
    from scipy.ndimage import label; lb, nl = label(keep); sz = np.bincount(lb.ravel()); sz[0] = 0; keep = sz[lb] > .04*keep.sum()
    d = dip*np.clip(1-(U-fr)/22, 0, 1)**2; P = X+D*(K*(px*amp-d))[..., None]; z = 0*U
    if band is not None: z = zigsoft(U, v-band(U), bw, per, .15)*np.clip((U-fr)/6, 0, 1)*np.clip((cu-U)/8, 0, 1); z = z*np.clip(1.25-1.2*np.clip(noise3(P, .02, 31), 0, 1), 0, 1)
    dirt = np.clip(fbm(P, .10*K/.003, 4, 9)*1.5, 0, .8); w = noise3(P, 1.7*K, 5); c = YEL*(np.clip(.56+.54*r, 0, 1.12)*(1-.30*dirt)*(1+.12*w))[..., None]; di = np.clip(1-np.minimum(np.minimum(e-v, cu-U), 40)/40, 0, 1)**1.6*.55+np.clip(fbm(P, .035*K/.003, 3, 19)-.40, 0, .5)*1.3; di = np.clip(di, 0, .8)[..., None]; c = c*(1-di)+np.array([.30, .17, .07])*di; c = c*(1-z[..., None]*.9)+INK*z[..., None]*.9
    V, f, c, u, inn = sheet_mesh(P, keep, dick*K, c); return M(V, f, c, .93, team=1-z.ravel()[u])
def leather(F, S, pts, hw, off, n=260, m=25, sm=5, thick=4.5, closed=False):
    """stitched strap along sheet points lying on the body; returns piece, points, normals, tangent, cross"""
    K = S.k; prof = lambda s: K*(2.2*np.clip((1-np.abs(s))/.16, 0, 1)-1.4*np.exp(-((np.abs(s)-.70)/.06)**2)); q = np.array(pts, float); pp = S(q)
    for i in range(len(q)):
        if abs(q[i, 2]) > 18 and q[i, 1] < 470: g = np.sign(q[i, 2]); O = S([(q[i, 0], q[i, 1], 0)]); D = np.array([[0, g, 0.]]); pp[i] = (O+D*cast(F, O, D, 1.0, np.full(1, off*K), 80)[:, None])[0]
    P, N, T, X = strip(F, pp, hw*K, off*K, 0, n, m, prof=prof, sm=sm); A, Q = np.meshgrid(np.arange(n), np.linspace(-1, 1, m), indexing='ij'); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, m//2], axis=0), axis=1))]/K
    P = P+N[:, None]*(K*1.2*fbm(P, 9*K, 3, 5))[..., None]; c = HIDE*(1+.55*fbm(P, 18*K, 4, 3)[..., None]); ed = np.clip((np.abs(Q)-.80)/.2, 0, 1)[..., None]*.55; c = c*(1-ed)+np.array([.52, .36, .25])*ed; st = ((np.abs(np.abs(Q)-.70) < .07) & ((L[:, None]/11 % 1) < .55))[..., None]; c = np.where(st, np.array([.66, .50, .34])*(1+.3*noise3(P, .02, 8)[..., None]), c); scr = np.clip(1-np.abs(noise3(P, 7*K, 13))/.05, 0, 1)[..., None]*.35; c = c*(1-scr)+np.array([.55, .40, .30])*scr
    V, f, c, u, inn = sheet_mesh(P, np.ones(A.shape, bool), thick*K, np.clip(c, 0, 1)); return M(V, f, c, .62), P, N, T, X
def old_iron(v, K, sd=1, rim=0., bronze=0.):
    """colour, roughness, metal of pitted dark iron with rust"""
    g = fbm(v, 14*K, 4, sd); m = np.clip(-.12+1.4*fbm(v, 26*K, 5, sd+4)+.45*rim, 0, .85); b = FE*(1-bronze)+np.array([.46, .29, .16])*bronze; ru = np.array([.34, .20, .125])*(1+.7*fbm(v, 6*K, 3, sd+3))[..., None]; c = b*(1+.7*g)[..., None]*(1-m[..., None])+ru*m[..., None]; sc = np.clip(1-np.abs(noise3(v, 11*K, sd+9))/.035, 0, 1)[..., None]*.4*(1-m[..., None]); return np.clip(c+sc*.35, 0, 1), .45+.4*m, .85-.7*m
def poly_sdf(x, y, pts):
    """distance to the polygon edge, + inside"""
    p = np.array(pts, float); d = np.full(x.shape, 1e9); s = np.zeros(x.shape, bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        ab = b-a; t = np.clip(((x-a[0])*ab[0]+(y-a[1])*ab[1])/(ab@ab), 0, 1); d = np.minimum(d, np.hypot(x-a[0]-t*ab[0], y-a[1]-t*ab[1])); s ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(s, d, -d)
def boss(p, n, r, K, sd=1):
    u, w = np.meshgrid(np.linspace(0, np.pi/2, 20), np.linspace(0, 2*np.pi, 40, endpoint=False), indexing='ij'); a = nrm(np.cross(n, [.3, .9, .1])); b = np.cross(n, a); R = np.sin(u); z = np.cos(u)*.62+.10*np.exp(-((R-.92)/.05)**2); v = p+(z[..., None]*n+R[..., None]*(np.cos(w)[..., None]*a+np.sin(w)[..., None]*b)).reshape(-1, 3)*r; c, ro, me = old_iron(v, K, sd, bronze=.8); return M(*orient(v, grid_faces(20, 40, True)), c, ro, me, kind='metal')
def join_c(ms): return join(ms)
