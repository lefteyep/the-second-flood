"""Painted sheets back onto Yrsa (after malerei-zurueck/gemalt.py of the Footman; works on her own groups, no change of shape)."""
import json, os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, minimum_filter, distance_transform_edt
import kit, yflach
SHEETS = ('blatt1-koerper', 'blatt3-schraeg-von-oben', 'blatt2-umhang-schwert'); LIGHT = 1.15
TEAM = np.minimum(3, np.array(kit.hexc('#2c55b0'))[:3]*2.6)          # what the browser multiplies the grey cloth with
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def splat(zb, f, x, y, z):
    H, W = zb.shape; f = f if f.shape[1] == 4 else np.c_[f, f[:, 2]]; X, Y, Z = x[f], y[f], z[f]; n = np.clip(np.ceil(np.maximum(np.ptp(X, 1), np.ptp(Y, 1))*1.3).astype(int)+1, 1, 24)
    for k in np.unique(n):
        s = np.flatnonzero(n == k); t = (np.arange(k)+.5)/k if k > 1 else np.array([.5])
        for a in t:
            for b in t:
                w = np.array([(1-a)*(1-b), a*(1-b), a*b, (1-a)*b]); ix = np.rint(X[s]@w).astype(int); iy = np.rint(Y[s]@w).astype(int); o = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); np.maximum.at(zb, (iy[o], ix[o]), (Z[s]@w)[o].astype(np.float32))
def flach(im, alt):
    """the folds of the cloak are newly shaped, so the folds painted for the old shape have to go: broad light and dark becomes level, weave, stains and tears stay (left part of sheet 2 = cloak)"""
    from scipy.ndimage import gaussian_filter as gf
    W = im.shape[1]; m = (alt > 2)*1.; m[:, int(W*.71):] = 0; L = im@np.array([.2126, .7152, .0722]); lo = gf(L*m, W/1672*9)/np.maximum(gf(m, W/1672*9), 1e-3); k = (np.median(L[m > 0])/np.maximum(lo, 1e-3))**.9; return np.where(m[..., None] > 0, im*np.clip(k, .3, 3)[..., None], im)
def project(P, folder, suffix='-gemalt', log=print):
    """best = the view that sees a point straight on wins; every point keeps the paint of few views, so lines stay sharp"""
    acc = {id(p): [np.zeros((len(p.v), 3)), np.zeros(len(p.v))] for p in P}; nor = {id(p): np.nan_to_num(p.normals()) for p in P}
    for sh in SHEETS:
        f = f'{folder}/{sh}{suffix}.png'
        if not os.path.exists(f): log('missing', sh); continue
        im = Image.open(f).convert('RGB'); k = im.width/1672; im = lin(np.asarray(im).astype(np.float32)/255); H, W = im.shape[:2]; alt = distance_transform_edt(np.asarray(Image.open(f'{folder}/{sh}-maske.png').convert('L').resize((W, H))) > 127); im = flach(im, alt) if 'umhang' in sh else im
        for c in json.load(open(f'{folder}/{sh}-kameras.json')):
            L = [p for p in P if yflach.group(p) == c['gruppe']]
            if not L: continue
            r, u, d = (np.array(c[x]) for x in ('rechts', 'hoch', 'blick')); S = c['px_je_m']*k; X0, Y0 = np.array(c['mitte_px'])*k; ca, cb = c['mitte_m']; pos = {}; zb = np.full((H, W), -1e9, np.float32)
            for p in L: x = X0+(p.v@r-ca)*S-.5; y = Y0-(p.v@u-cb)*S-.5; z = p.v@d; pos[id(p)] = (x, y, z); splat(zb, p.f, x, y, z)
            hit = zb > -1e8; edge = distance_transform_edt(hit); jump = (-minimum_filter(-zb, 3)-minimum_filter(np.where(hit, zb, 1e9), 3) > .05) & hit; dj = distance_transform_edt(~jump)
            for p in L:
                x, y, z = pos[id(p)]; ix, iy = np.clip(np.rint(x).astype(int), 0, W-1), np.clip(np.rint(y).astype(int), 0, H-1); vis = np.clip(1-(zb[iy, ix]-z-.0045)/.006, 0, 1); face = np.clip((nor[id(p)]@d-.18)/.82, 0, 1)**2.2
                w = vis*face*np.clip((alt[iy, ix]-2)/3, 0, 1)*np.clip((edge[iy, ix]-1)/3, 0, 1)*np.clip((dj[iy, ix]-.5)/2.5, .10, 1); w = w**2.2; col = np.stack([map_coordinates(im[..., a], [y, x], order=1, mode='nearest') for a in range(3)], -1)/LIGHT; acc[id(p)][0] += col*w[:, None]; acc[id(p)][1] += w
    tot = got = 0; by = {}
    for p in P: by.setdefault((p.name, getattr(p, 'wf', '')), []).append(p)
    for n, L in by.items():
        O = []; N = []
        for p in L:
            c, w = acc[id(p)]; s = w > .004; p._c = np.where(s[:, None], c/np.maximum(w, 1e-9)[:, None], 0); p._w = np.clip(w/.03, 0, 1); O.append(p.col[s]); N.append(p._c[s]); tot += len(s); got += s.sum()
        O, N = np.concatenate(O), np.concatenate(N); k = np.clip(np.median(N, 0)/np.maximum(np.median(O, 0), 1e-3), .25, 4) if len(O) > 200 else np.ones(3)
        for p in L: w = p._w[:, None]; p.col = np.clip(p.col*k*(1-w)+p._c*w, 0, 1.5)
        log(n, 'seen', round(sum((p._w > .5).sum() for p in L)/sum(len(p.v) for p in L), 2), 'factor', np.round(k, 2))
    log(f'painted points {got/max(tot, 1):.0%}'); return P
MUTE = .62      # share of the team colour in the cloth; the rest stays grey, so that the blue is as muted as on the model sheet
def team(P, gain=1.):
    """blue paint becomes grey times team colour; how blue the paint is decides the mask"""
    mix = 1-MUTE+MUTE*TEAM
    for p in P:
        if p.team.max() < .5: continue
        c = p.col; b = np.clip(((c[:, 2]-c[:, 0])/np.maximum(c[:, 2], 1e-3)-.18)/.40, 0, 1); L = np.array([.2126, .7152, .0722]); g = (c@L/(mix@L))[:, None]*gain; p.col = c*(1-b)[:, None]+np.repeat(g, 3, 1)*b[:, None]; p.team = b*MUTE
    return P
def ridge(p, it=14):
    import copy; q = copy.copy(p); n = np.nan_to_num(p.normals()); q.v = p.v.copy(); q.smooth(it); h = ((p.v-q.v)*n).sum(1); return np.clip(h/(np.percentile(np.abs(h), 88)+1e-6), -1, 1)
