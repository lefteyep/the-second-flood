"""Painted sheets back onto Maelis (after ygemalt.py of Yrsa). The staff is painted standing beside her and is moved there from her hand for the projection. Test: python mgemalt.py"""
import json, os, numpy as np
from PIL import Image
from scipy.spatial import cKDTree as cKDTree_
from scipy.ndimage import map_coordinates, minimum_filter, distance_transform_edt
import maelis, mflach
SHEETS = ('blatt1-ganze-figur', 'blatt3-schraeg-von-oben', 'blatt2-ohne-umhang', 'blatt4-stab')
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def splat(zb, f, x, y, z):
    H, W = zb.shape; f = f if f.shape[1] == 4 else np.c_[f, f[:, 2]]; X, Y, Z = x[f], y[f], z[f]; n = np.clip(np.ceil(np.maximum(np.ptp(X, 1), np.ptp(Y, 1))*1.3).astype(int)+1, 1, 24)
    for k in np.unique(n):
        s = np.flatnonzero(n == k); t = (np.arange(k)+.5)/k if k > 1 else np.array([.5])
        for a in t:
            for b in t:
                w = np.array([(1-a)*(1-b), a*(1-b), a*b, (1-a)*b]); ix = np.rint(X[s]@w).astype(int); iy = np.rint(Y[s]@w).astype(int); o = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); np.maximum.at(zb, (iy[o], ix[o]), (Z[s]@w)[o].astype(np.float32))
def beside(p):
    """points and normals as on the sheets: the staff stands beside her there"""
    n = np.nan_to_num(p.normals())
    if p.name not in ('staff', 'light') or getattr(maelis, 'STANDS', False): return p.v, n
    def fr(at, up): up = up/np.linalg.norm(up); sd = np.array([0, 1., 0])-up*up[1]; sd /= np.linalg.norm(sd); return np.asarray(at, float), np.stack([up, sd, np.cross(up, sd)])
    a, A = fr(*maelis.gripframe()); b, B = fr((0, -4., 1.2), np.array([0, 0, 1.])); return (p.v-a)@A.T@B+b, n@A.T@B
lerp_ = lambda a, b, t: a+(b-a)*t
def fit(im, im0, ma):
    """the painter shifts lines by a pixel or two: move the painting back onto the unpainted sheet (smooth flow, at most 2.5 pixels)"""
    import cv2; g = lambda a: cv2.createCLAHE(3., (12, 24)).apply(cv2.cvtColor((a*255).astype(np.uint8), cv2.COLOR_RGB2GRAY)); f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f.setVariationalRefinementAlpha(40.); f.setFinestScale(1)
    q = f.calc(g(im0), g(im), None); w = ma.astype(np.float32)+1e-3; q = np.dstack([cv2.GaussianBlur(q[..., k]*w, (0, 0), 7)/cv2.GaussianBlur(w, (0, 0), 7) for k in (0, 1)]); q = np.clip(q, -2.5, 2.5); H, W = ma.shape; y, x = np.mgrid[:H, :W].astype(np.float32)
    print('  shift, median and 95 %:', np.round(np.quantile(np.linalg.norm(q[ma], axis=1), (.5, .95)), 2)); return cv2.remap(im.astype(np.float32), x+q[..., 0].astype(np.float32), y+q[..., 1].astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
def blur(a, ma, s):
    from scipy.ndimage import gaussian_filter as gf; m = ma.astype(np.float32); d = np.maximum(gf(m, s), 1e-4); return np.dstack([gf(a[..., k]*m, s)/d for k in range(3)])
def project(P, folder, suffix='-gemalt', log=print):
    """best = the view that sees a point straight on wins. The soft shade that lies in the sheets (rendered against true colour, blurred) is taken out; detail finer than a sheet pixel is kept from the model."""
    acc = {id(p): [np.zeros((len(p.v), 3)), np.zeros(len(p.v))] for p in P}; BN = {id(p): beside(p) for p in P}; nor = {k: q[1] for k, q in BN.items()}; pv = {k: q[0] for k, q in BN.items()}
    for sh in SHEETS:
        f = f'{folder}/{sh}{suffix}.png'
        if not os.path.exists(f): log('missing', sh); continue
        o = Image.open(f'{folder}/{sh}.png').convert('RGB'); im = np.asarray(Image.open(f).convert('RGB').resize(o.size, Image.LANCZOS)).astype(np.float32)/255; im0 = np.asarray(o).astype(np.float32)/255; ma = np.asarray(Image.open(f'{folder}/{sh}-maske.png').convert('L')) > 127
        im = lin(fit(im, im0, ma) if suffix else im); im0 = lin(im0); H, W = ma.shape; alt = distance_transform_edt(ma)
        for c in json.load(open(f'{folder}/{sh}-kameras.json')):
            L = [p for p in P if mflach.ingroup(p, c['gruppe'])]
            if not L: continue
            r, u, d = (np.array(c[x]) for x in ('rechts', 'hoch', 'blick')); S = c['px_je_m']; X0, Y0 = np.array(c['mitte_px']); ca, cb = c['mitte_m']; pos = {}; zb = np.full((H, W), -1e9, np.float32)
            for p in L: x = X0+(pv[id(p)]@r-ca)*S-.5; y = Y0-(pv[id(p)]@u-cb)*S-.5; z = pv[id(p)]@d; pos[id(p)] = (x, y, z); splat(zb, p.f, x, y, z)
            hit = zb > -1e8; edge = distance_transform_edt(hit); jump = (-minimum_filter(-zb, 3)-minimum_filter(np.where(hit, zb, 1e9), 3) > .05) & hit; dj = distance_transform_edt(~jump); V = {}; sm = np.zeros((H*W, 3)); cn = np.zeros(H*W)
            for p in L:
                x, y, z = pos[id(p)]; ix, iy = np.clip(np.rint(x).astype(int), 0, W-1), np.clip(np.rint(y).astype(int), 0, H-1); vis = np.clip(1-(zb[iy, ix]-z-.0045)/.006, 0, 1); V[id(p)] = (ix, iy, vis); k = (iy*W+ix)[vis > .5]; cn += np.bincount(k, minlength=H*W); q = p.col[vis > .5]
                for a in range(3): sm[:, a] += np.bincount(k, q[:, a], H*W)
            ok = (cn > 0).reshape(H, W); true = (sm/np.maximum(cn, 1)[:, None]).reshape(H, W, 3); far = distance_transform_edt(~ok, return_indices=True)[1]; true = true[far[0], far[1]]; L3 = np.array([.2126, .7152, .0722]); use = ok & ma; shade = np.clip((blur(im0, use, 5)@L3)/np.maximum(blur(true, use, 5)@L3, 1e-4), .30, 1.6)[..., None]; pic = im/shade
            for p in L:
                x, y, z = pos[id(p)]; ix, iy, vis = V[id(p)]; face = np.clip((nor[id(p)]@d-.18)/.82, 0, 1)**2.2; w = vis*face*np.clip((alt[iy, ix]-2)/3, 0, 1)*np.clip((edge[iy, ix]-1)/3, 0, 1)*np.clip((dj[iy, ix]-.5)/2.5, .10, 1); w = w**2.2
                col = np.stack([map_coordinates(pic[..., a], [y, x], order=1, mode='nearest') for a in range(3)], -1); fein = np.clip((p.col@L3)/np.maximum(true[iy, ix]@L3, 1e-4), .70, 1.35)**.5; acc[id(p)][0] += col*(fein*w)[:, None]; acc[id(p)][1] += w
    tot = got = 0; by = {}
    for p in P: by.setdefault((p.name, getattr(p, 'wf', '')), []).append(p)
    for n, L in by.items():
        O = []; N = []
        for p in L:
            c, w = acc[id(p)]; s = w > .004; p._c = np.where(s[:, None], c/np.maximum(w, 1e-9)[:, None], 0); p._w = np.clip(w/.03, 0, 1); p._w0 = p._w; p._st = (p.team < .3) & (p.team.max() > .5); O.append(np.c_[p.col[s], p._st[s]]); N.append(p._c[s]); tot += len(s); got += s.sum()
        O, N = np.concatenate(O), np.concatenate(N); st = O[:, 3] > .5; O = O[:, :3]; fac = lambda m: np.clip(np.median(N[m], 0)/np.maximum(np.median(O[m], 0), 1e-3), .4, 2.5) if m.sum() > 200 else np.ones(3); k0, k1 = fac(~st), fac(st); k = k0       # cloth and embroidery each get their own tone
        k1 = lerp_(k1, k1.mean(), .5)
        for p in L:
            if suffix and p.team.max() > .5 and (p.team < .3).any():          # embroidery: the raised threads of the model stay the pattern, the painting only gives tone
                p._w = p._w*(.25+.75*np.clip((cKDTree_(p.v[p.team < .3]).query(p.v)[0]-.001)/.004, 0, 1))
            w = p._w[:, None]; p.col = np.clip(p.col*np.where(p._st[:, None], k1, k0)*(1-w)+p._c*w, 0, 1.5)
            if suffix and p.mat in ('silver', 'scale') and p.name != 'stole': L_ = (p.col@np.array([.2126, .7152, .0722]))[:, None]; p.col = lerp_(p.col, L_*np.array([.985, 1., 1.02]), .75)       # the silver stays cool
            if suffix and p.team.max() > .5:
                t = (p.col[:, 1]-p.col[:, 0])/np.maximum(p.col[:, 1], 1e-3); t = np.clip((t-.06)/.22, 0, 1); t = t*t*(3-2*t); cloth = np.clip((p.team-.45)/.15, 0, 1); near = np.clip(cKDTree_(p.v[cloth < .5]).query(p.v)[0]/.004, 0, 1) if (cloth < .5).any() else np.ones(len(p.v)); velvet = cloth*near          # velvet away from the embroidery: painted wear stays a faint sheen, not a grey stripe
                L_ = p.col@np.array([.2126, .7152, .0722]); m_ = np.median(L_[velvet > .9]) if (velvet > .9).any() else .03; soft = np.where(L_ > 1.6*m_, 1.6*m_*(np.maximum(L_, 1e-5)/(1.6*m_))**.82, L_); gr = np.median(p.col[velvet > .9], 0)/m_ if (velvet > .9).any() else np.ones(3); tint = soft[:, None]*gr
                p.col = lerp_(p.col, lerp_(p.col*(soft/np.maximum(L_, 1e-5))[:, None], tint, .3), velvet[:, None]); p.team = p.team*(1-p._w)+p._w*np.maximum(t, .95*velvet)
        log(n, 'seen', round(sum((p._w0 > .5).sum() for p in L)/sum(len(p.v) for p in L), 2), 'factor', np.round(k0, 2), np.round(k1, 2) if st.any() else '')
    # the band above the cheeks belongs to the same hair: give the hair on the head the tone of the painted long hair
    log(f'painted points {got/max(tot, 1):.0%}'); h = [p for p in P if p.name == 'hair']; b = [p for p in P if p.name in ('hairloose', 'braid')]
    if h and b and suffix:
        t = np.median(np.concatenate([p.col[p._w > .5] for p in b]), 0)/np.median(np.concatenate([p.col for p in h]), 0); log('hair on the head', np.round(t, 2))
        for p in h: p.col = np.clip(p.col*np.clip(t, .5, 1.6), 0, 1)
    return P
if __name__ == '__main__':          # round trip with the unpainted sheets: the colours have to stay as they are
    import sys; P = [p for p in maelis.make(.12, None, 'game', weapon=True) if len(p.v)]; old = {id(p): p.col.copy() for p in P}; project(P, sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
    for n in sorted({p.name for p in P}): L = [p for p in P if p.name == n]; print(n, 'colour before', np.round(np.concatenate([old[id(p)] for p in L]).mean(0), 3), 'after', np.round(np.concatenate([p.col for p in L]).mean(0), 3))
