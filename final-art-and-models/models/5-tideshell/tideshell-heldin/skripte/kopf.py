"""Head of the heroine: ICT scan head fitted to heldin-portraet-final-b.png (front + exact side, gesicht/fit_iva.py), painted from both views, crown, hair, earrings.
Portrait pixels: d = distance from the middle (426), sx = x in the side view, y = height. PF turns them into figure metres."""
import sys, os, numpy as np, cv2
GES = os.environ.get('GES', os.path.expanduser('~/w/gesicht')); BILD = os.environ.get('PORT', os.path.expanduser('~/w/heldin-portraet-final-b.png'))
import ek, iva
from ek import *
from iva import K, GROUND, shell, goldy, bead, PEARL, PEACH, LILAC, GOLD, GOLDL, bead, rim_d, disc, two, push
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
SC = .0080; CHIN = (1010., 617.); AT = A(.091, 0, (GROUND-168)*K)      # metres per head centimetre; where the chin sits on the figure
Q0 = np.load(GES+'/iva_fit.npz'); PO = Q0['pose']; FO = float(Q0['f']); KK = FO/(PO[5]*10); STC, STG = 3.6, 2.5
st = lambda z: sst(6.5, .2, z)
_zs = np.linspace(-16, 14, 3000); _pz = _zs-STC*st(_zs); _gz = _zs-STG*st(_zs)
def cm(sx, d, y): z = (PO[6]-(np.asarray(sx, float)-920)*3)/KK; return np.stack(np.broadcast_arrays(np.asarray(d, float)*3/KK, (750-(np.asarray(y, float)-180)*3)/KK-PO[4], np.interp(z, _pz, _gz)), -1)
_c0 = cm(CHIN[0], 0, CHIN[1])
def fig(p): p = np.asarray(p, float)-_c0; return np.stack([p[..., 2], p[..., 0], p[..., 1]], -1)*SC+AT
def PF(sx, d, y): return fig(cm(sx, d, y))
PX = SC*3/KK      # one portrait pixel in metres
out = []
def add(*p): out.extend(p)
def both(*ps):
    for p in ps: out.append(p); out.append(p.mirror('head'))
HAIR = hexc('#33251e'); HAIRL = hexc('#5c4334'); lin = lambda a: np.where(a < .04045, a/12.92, ((a+.055)/1.055)**2.4)
# ---------------------------------------------------------------- skin
def views():
    P = lin(cv2.imread(BILD)[:, :, ::-1].astype(np.float32)/255).astype(np.float32); o = []
    for x0, poly in ((176, [(300, 330), (555, 330), (585, 470), (560, 520), (520, 640), (555, 700), (440, 800), (330, 700), (330, 620), (275, 470)]), (920, [(1035, 345), (1095, 310), (1170, 440), (1200, 430), (1235, 425), (1268, 470), (1262, 520), (1240, 560), (1290, 640), (1150, 705), (1105, 625), (1000, 625), (985, 470)])):
        I = P[180:760, x0:x0+500]; m = np.zeros(I.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(poly, np.int32)-[x0, 180]], 1); lum = I@A(.3, .55, .15); sat = I[..., 0]/(I[..., 2]+.01); hair = (lum < .062)|(sat < 1.55); hair = cv2.dilate(cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2))), np.ones((9, 9)))
        keep = np.zeros_like(m)      # eyes, brows, lips, nostrils belong to the face
        for q in ([(331, 394), (345, 384), (405, 380), (405, 445), (337, 445)], [(440, 380), (508, 383), (524, 396), (518, 445), (440, 445)], [(380, 480), (475, 480), (475, 570), (380, 570)]) if x0 == 176 else (): cv2.fillPoly(keep, [np.array(q, np.int32)-[x0, 180]], 1)
        if x0 != 176:      # eye, brow and mouth come from the front view alone
            for q in ([(1005, 368), (1120, 368), (1125, 452), (1020, 452)], [(985, 455), (1050, 460), (1062, 565), (985, 565)]): cv2.fillPoly(m, [np.array(q, np.int32)-[x0, 180]], 0)
        ok = ((m > 0)&((hair == 0)|(keep > 0))).astype(np.float32); ok = cv2.erode(ok, np.ones((3, 3))); F_ = np.stack([cv2.GaussianBlur(I[..., i]*ok, (0, 0), 14) for i in range(3)], -1)/np.maximum(cv2.GaussianBlur(ok, (0, 0), 14), 1e-4)[..., None]; w = cv2.GaussianBlur(ok, (0, 0), 1.); w = np.clip(w*2-1, 0, 1); ks = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2); w2 = np.clip(cv2.GaussianBlur(ok, (0, 0), 5)*2-1, 0, 1); w = w*ks+w2*(1-ks); C = I*w[..., None]+F_*(1-w[..., None]); o.append((C.astype(np.float32), w))
    return o
def at(I, x, y): return cv2.remap(I, x.astype(np.float32).reshape(-1, 1), y.astype(np.float32).reshape(-1, 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[:, 0] if len(x) < 32000 else np.concatenate([at(I, a, b) for a, b in zip(np.array_split(x, len(x)//30000+1), np.array_split(y, len(x)//30000+1))])
def skin():
    from scipy.spatial.transform import Rotation as R
    lv = 3 if ek.Q > .6 else 2; f = f'{GES}/iva_sub{lv}.npz'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(GES+'/iva_fit.npz'):
        import subprocess; subprocess.run([sys.executable, '-c', f"import geo; geo.subdivide('iva',{lv})"], cwd=GES, check=True)
    s = np.load(f); V, N, F = s['v'], s['n'], s['F']; k = np.unique(F); mp = np.zeros(len(V), int); mp[k] = np.arange(len(k)); V, N, F = V[k], N[k], mp[F]; c = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); n = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1)
    q = R.from_euler('yxz', PO[:3]).apply(c)+[PO[3], PO[4], 0]; z = PO[5]*10-q[:, 2]; fx, fy = (750+FO*q[:, 0]/z)/3, (750-FO*q[:, 1]/z)/3; sx = (PO[6]-KK*(c[:, 2]-STC*st(c[:, 2])))/3; sy = (750-KK*(c[:, 1]+PO[4]))/3; fy = 648-6*np.log1p(np.maximum(648-fy, 0)*0)-np.maximum(648-fy, 0)+4*np.tanh(np.maximum(fy-648, 0)/40); sy = np.where(sy > 640, 640+6*np.tanh((sy-640)/40), sy); sx = np.where(sy > 640, np.clip(sx, 1150-920, 1235-920) if False else sx, sx)
    (If, wf), (Is, ws) = views(); low = lambda I, w: np.stack([cv2.GaussianBlur(I[..., i], (0, 0), 16) for i in range(3)], -1); Lf, Ls = low(If, wf), low(Is, ws); cf, cs, lf, ls = at(If, fx, fy), at(Is, sx, sy), at(Lf, fx, fy), at(Ls, sx, sy)
    a, b_ = at(wf, fx, fy).clip(.02, 1)*np.clip(n[:, 2]-.12, .001, 1)**2, at(ws, sx, sy).clip(.02, 1)*np.clip(np.abs(n[:, 0])-.25, 0, 1)**2*1.2*sst(5.5, 7.2, np.abs(c[:, 0])+.35*np.clip(4-c[:, 2], 0, 9)); t = (b_/(a+b_))[:, None]; t = t*t*(3-2*t)
    cf, cs, lf, ls = [np.clip(np.nan_to_num(x), 0, 1) for x in (cf, cs, lf, ls)]
    # broad light of the lamps out: broad tones the same on both halves and closer to the mean; pores, freckles and redness stay
    fl = at(Lf, 500-fx, fy); lo = lerp((lf+fl)/2, ls, t); med = np.median(lo[(n[:, 2] > .5)&(c[:, 2] > 5)], 0); lum = lambda x: (x@A(.3, .55, .15))[:, None]; lo = lo*(lum(med[None])/lum(lo))**lerp(.55, .95, t); ch = med[None]/lum(med[None]); lo = lerp(lo, ch*lum(lo), .6*t); det = lerp(np.log((cf+.004)/(lf+.004)), np.log((cs+.004)/(ls+.004)), t); conf = np.maximum(at(wf, fx, fy)*np.clip(n[:, 2]*1.6, 0, 1), at(ws, sx, sy)*np.clip(np.abs(n[:, 0])*1.4, 0, 1)*(t[:, 0] > .3)); lo = np.nan_to_num(lo); C = lo*np.exp(np.clip(det, -2.6, lerp(.7, .16, t))*sst(.1, .75, conf)[:, None])
    c2 = c.copy(); c2[:, 2] -= STG*st(c[:, 2]); C = C*A(.90, .97, 1.04); C = lerp(C, np.repeat(C@A(.3, .55, .15)[:, None] if False else (C@A(.3, .55, .15))[:, None], 3, 1), .10); p = Part(fig(c2), F, np.clip(C, .003, 1), .48, 0., bone='head', name='skin'); v = p.v
    if (p.normals()*fig(n+_c0-0*c)).sum() < 0 and False: pass
    po = ridged(v, 620, 2, 5); fine = fbm(v, 900, 2, 8); zone = np.clip(.4+.9*sst(5, 9, c[:, 2]), 0, 1); push(p, (-.00010*sst(.45, .85, po)+.00003*fine)*zone); y = c[:, 1]; fr = noise(v, 520, 21); fr = sst(.62, .8, fr)*np.exp(-((y+1.2)/2.4)**2)*sst(1, 3, np.abs(c[:, 0]))*(c[:, 2] > 2); p.col = lerp(p.col, p.col*A(.55, .42, .38), (.5*fr)[:, None]); p.rough = np.clip(.58+.08*fbm(v, 90, 3, 3)-.05*np.exp(-(c[:, 0]/1.6)**2)*(c[:, 2] > 6), .3, .7); ek_mat(p, 'skin')
    LM = lms(); m = LM[[0, 17, 61, 291, 13, 14]].mean(0); g = np.exp(-(((c-m)/[2.6, .9, 2])**2).sum(1)); p.rough -= .15*g
    # the neck: pinched into the collar, one tube from there down; both carry the same muscles, so no step shows
    cx = -.004; v = p.v; yy = GROUND-v[:, 2]/K; an = np.arctan2(v[:, 1], v[:, 0]-cx); d = np.hypot(v[:, 0]-cx, v[:, 1]); bk = lambda a: sst(.45, 1.6, np.abs(a)); top = lambda a: lerp(187, 168.5, bk(a))
    def tube(a, y):
        rid = lerp(1.45, .16, sst(150, 226, y)); u = np.abs(a); w = sst(160, 184, y); m = .0046*np.exp(-((u-rid)/lerp(.30, .13, sst(160, 226, y)))**2)*w-.0052*np.exp(-(u/.24)**2)*sst(196, 222, y)-.0022*np.exp(-((u-rid*.45)/.2)**2)*w*sst(228, 200, y)+.0016*np.exp(-(u/.22)**2-((y-192)/7)**2)-.0025*sst(rid+.25, rid+.6, u)*sst(1.9, 1.3, u)*w; return np.hypot(.0525*np.cos(a), .0465*np.sin(a))*lerp(1, 1.05, sst(195, 235, y))+m
    kf = sst(top(an)-20, top(an)-6, yy); d2 = lerp(d, tube(an, yy), kf); v[:, 0] = cx+np.cos(an)*d2; v[:, 1] = np.sin(an)*d2; dead = yy > top(an)-1.
    ring = (yy > 173)&(yy < 183)&(np.abs(an) < 1); nc = np.nanmedian(p.col[ring], 0); fc = np.nanmedian(p.col[(c[:, 2] > 5)&(np.abs(c[:, 0]) > 2.5)&(yy < 150)], 0); nc = lerp(nc, fc, .7)*.92; tone = lambda V: nc*(1+.09*fbm(V, 26, 3, 4)+.05*fbm(V, 160, 2, 5))[:, None]; p.col = lerp(p.col, tone(v), sst(top(an)-20, top(an)-2, yy)[:, None])
    # the neck grows out of the open lower edge of the head: one surface, one row of points shared, so no seam
    f = p.f[~dead[p.f].any(1)]
    if f.shape[1] == 4: g_ = f[f[:, 2] != f[:, 3]]; f = np.r_[f[:, :3], g_[:, [0, 2, 3]]]
    ed = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; _, ix, ct = np.unique(np.sort(ed, 1), axis=0, return_index=True, return_counts=True); nx = dict(ed[ix[ct == 1]].tolist()); left = set(nx); L = []
    while left:
        l = [left.pop()]; b = nx[l[0]]
        while b in left: left.discard(b); l.append(b); b = nx.get(b, -1)
        if yy[l].mean() > 163 and len(l) > len(L): L = l
    L = np.array(L); m = len(L); nr = int(240*max(ek.Q, .3))+40; q0 = np.linspace(0, 1, nr)[1:, None]; an0 = np.arctan2(v[L, 1], v[L, 0]-cx); y0 = GROUND-v[L, 2]/K; aw = np.unwrap(an0); ev = aw[0]+np.sign(aw[-1]-aw[0])*2*np.pi*np.arange(m)/m; g3 = lambda a: gaussian_filter(np.r_[a, a, a], m/80)[m:2*m]; aw = ev+g3(aw-ev); aw = (aw+np.pi)%(2*np.pi)-np.pi; y0 = g3(y0)+2.5; r_ = tube(aw, y0); v[L] = np.stack([cx+r_*np.cos(aw), r_*np.sin(aw), (GROUND-y0)*K], -1)      # the shared row runs evenly round the neck
    # points above the shared row relax into place, then go back onto the neck: no folded slivers, no glints
    ad = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; ad = np.r_[ad, ad[:, ::-1]]; mv = (yy > top(an)-12)&~dead; mv[L] = False; near = mv[ad[:, 0]]; ad = ad[near]; cnt = np.maximum(np.bincount(ad[:, 0], minlength=len(v)), 1)
    for _ in range(80): av = np.stack([np.bincount(ad[:, 0], v[ad[:, 1], k], len(v)) for k in range(3)], -1)/cnt[:, None]; v[mv] = av[mv]
    a_, yn = np.arctan2(v[:, 1], v[:, 0]-cx), GROUND-v[:, 2]/K; kk = mv&(yy > top(an)-6); rn = tube(a_, yn); rr_ = np.hypot(v[:, 0]-cx, v[:, 1]); w_ = np.maximum(sst(top(an)-12, top(an)-6, yy), sst(top(a_)-14, top(a_)-5, yn)); rn = lerp(rr_, rn, w_); v[mv, 0] = (cx+rn*np.cos(a_))[mv]; v[mv, 1] = (rn*np.sin(a_))[mv]
    y1 = lerp(y0, 247, q0); At = np.broadcast_to(aw, y1.shape); dr = 0
    rr = tube(At, y1)+dr*sst(.2, 0, q0); X = np.stack([cx-.006*sst(205, 232, y1)+rr*np.cos(At), rr*np.sin(At), (GROUND-y1)*K], -1).reshape(-1, 3); id_ = np.r_[L[None], len(v)+np.arange(m*(nr-1)).reshape(nr-1, m)]; a, b = id_[:-1].ravel(), id_[1:].ravel(); a2, b2 = np.roll(id_[:-1], -1, 1).ravel(), np.roll(id_[1:], -1, 1).ravel(); T = np.r_[np.stack([a2, a, b], -1), np.stack([a2, b, b2], -1)]
    cn = lerp(np.tile(p.col[L], (nr-1, 1)), tone(X), np.repeat(sst(0, .25, q0[:, 0]), m)[:, None])*lerp(1, .6, sst(200, 232, y1)).reshape(-1, 1); print('neck ring', m, y0.min().round(1), y0.max().round(1)); q_ = Part(np.r_[v, X], np.r_[f, T], np.r_[p.col, cn], np.r_[p.rough, .59+.07*fbm(X, 90, 3, 3)], 0., bone='head', name='skin'); n_ = q_.normals(); q_.v[len(v):] += n_[len(v):]*((-.00007*sst(.5, .9, ridged(X, 620, 2, 5))+.00002*fbm(X, 900, 2, 8))*np.repeat(sst(0, .1, q0[:, 0]), m))[:, None]; q_.cmc = np.r_[c, np.tile([0, -30., 0], (len(X), 1))]; add(ek_mat(q_, 'skin')); return q_
def ek_mat(p, m): p.mat = m; return p
_lm = None
def lms():
    global _lm
    if _lm is None: q = np.load(GES+'/corr.npz'); _lm = (Q0['v'][q['idx']]*q['w'][..., None]).sum(1)
    return _lm
def cg(c): c = np.array(c, float); c[..., 2] = c[..., 2]-STG*st(c[..., 2]); return fig(c)
def eyes():
    d = np.load(GES+'/ict.npz'); LM = lms()
    for m, ids in ((4, (468,)), (6, (473,))):
        k = d['M'] == m; i = np.unique(d['F'][k]); i = i[i >= 0]; v = Q0['v'][i]; M = np.c_[2*v, np.ones(len(v))]; s = np.linalg.lstsq(M, (v**2).sum(1), rcond=None)[0]; c = s[:3]; r = np.sqrt(s[3]+c@c); th, ph = np.meshgrid(np.linspace(0, 1.9, int(420*ek.Q)+60), np.linspace(0, 2*np.pi, int(420*ek.Q)+60, endpoint=False), indexing='ij'); g = nrm(A(-.012*np.sign(c[0]), .0, 1)); x = nrm(np.cross([0, 1, 0], g)); y = np.cross(g, x); ri = .50; q = th/ri; rr = r*(1+.030*np.clip(1-q*q, 0, 1)); D = x*(np.sin(th)*np.cos(ph))[..., None]+y*(np.sin(th)*np.sin(ph))[..., None]+g*np.cos(th)[..., None]; P = c+D*rr[..., None]
        f = sum(a*np.sin(ph*n+o+1.6*np.sin(ph*5+o)+3*np.sin(q*4+o)) for n, a, o in ((34, .5, 1), (61, .4, 3), (97, .3, 5))); I = hexc('#4a2a16')*(1+.45*f)[..., None]; I = lerp(I, hexc('#6f451f'), (.7*np.exp(-((q-.52)/.13)**2))[..., None]); I = lerp(I, hexc('#170c07'), sst(.70, 1., q)[..., None]); I = lerp(hexc('#050303'), I, sst(.36, .42, q)[..., None]); W = lerp(hexc('#c9bdb2'), hexc('#a8705c'), sst(1.5, 2.8, q)[..., None]*.6); vein = sst(.62, .8, ridged(np.stack([np.cos(ph)*q, np.sin(ph)*q, 0*q], -1), 2.2, 3, 4))*sst(1.3, 2.2, q); W = lerp(W, hexc('#a4463a'), (.35*vein)[..., None]); C = lerp(I, W, sst(.95, 1.06, q)[..., None])
        # shade of the upper lid
        h = (P[..., 1]-c[1])/r; C = C*(1-.55*sst(.10, .42, h))[..., None]; p = Part(cg(P).reshape(-1, 3), grid_f(*th.shape, False, True), C.reshape(-1, 3), .10, bone='head', name='eye')
        if (p.normals()*(p.v-cg(c))).sum() < 0: p.f = p.f[:, ::-1]
        add(ek_mat(p, 'eye'))
def lashes_brows(sk):
    cwd = os.getcwd(); os.chdir(GES); sys.path.append(GES)
    try:
        import eyes as E; b_ = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); LM = b_(lms()); s = np.load('iva_sub2.npz') if os.path.exists('iva_sub2.npz') else np.load('iva_sub3.npz'); V, F = E.lashes('iva', LM, scale=1., width=.030); T = lambda V: cg(np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)); add(ek_mat(Part(T(V), F, hexc('#120b08'), .5, bone='head', name='lash'), 'hair')); V, F = E.brows('iva', LM, dict(v=s['v'], n=s['n']), n=300, ln=.62, width=.018, thick=.7, curves=[(LM[a], LM[b]) for a, b in (([107, 66, 105, 63], [55, 65, 52, 53]), ([336, 296, 334, 293], [285, 295, 282, 283]))]); add(ek_mat(Part(T(V), F, hexc('#1c120d'), .6, bone='head', name='brow'), 'hair'))
    finally: os.chdir(cwd)
# ---------------------------------------------------------------- crown
#        side x, half width, height of the lower edge | reach of the points: back, out, up
CB = A([1022, 0, 346, 178, 0, 330], [1040, 28, 330, 178, 0, 322], [1066, 62, 311, 178, 0, 300], [1118, 106, 299, 182, 0, 262], [1165, 140, 330, 188, 6, 244], [1190, 152, 360, 196, 18, 220], [1225, 159, 366, 206, 28, 182], [1272, 164, 364, 200, 34, 150], [1305, 165, 405, 186, 32, 142], [1352, 158, 429, 150, 28, 130], [1385, 142, 398, 118, 20, 92], [1425, 118, 356, 92, 14, 74], [1468, 84, 338, 62, 8, 66], [1488, 42, 326, 48, 0, 62], [1494, 0, 322, 44, 0, 62])
CB[:, 5] = CB[:, 5]*np.interp(CB[:, 0], [1022, 1165, 1300, 1494], [1.0, 1.04, 1.10, 1.1]); CB[:, 3] *= .80; CB[:, 4] = CB[:, 4]*1.25+np.interp(CB[:, 0], [1022, 1040, 1118, 1225, 1385, 1494], [0, 12, 30, 30, 14, 0])      # lower and wider than the portrait: high narrow points read as a hand from the game camera
_L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(CB[:, :3], axis=0), axis=1))]; UM = _L[-1]
def cw(U, H):
    """crown surface: U pixels along the lower edge (sign = side), H 0..1 up to the points"""
    a = np.abs(U).clip(0, UM); q = [crv(a, _L, CB[:, i]) for i in range(6)]; h = np.asarray(H, float); s = np.where(np.asarray(U) < 0, -1, 1); be = 1+.0*h; return PF(q[0]+q[3]*(.72*h+.28*h*np.abs(h)), s*(q[1]+q[4]*h+13*np.sin(np.pi*np.clip(h, 0, 1))*sst(0, 60, a)), q[2]-q[5]*h)
def crown():
    ln = lambda a: np.hypot(crv(a, _L, CB[:, 5]), crv(a, _L, CB[:, 3])*.9)      # length of the points at each place
    rc = np.random.default_rng(12); FL = [(0., 1.06, 46, 1)]
    for sd in (1, -1):
        c = 94.
        while c < UM-14: q = c/UM; w0 = lerp(46, 27, q)*rc.uniform(.86, 1.12); FL.append((c, (rc.uniform(.92, 1.0) if len(FL) % 2 else rc.uniform(.84, .90))*lerp(.94, .92, sst(0, .5, q)), w0, sd)); c += w0*rc.uniform(2.12, 2.34)
    st_ = 2.2 if ek.Q < .5 else 1.25; U = np.linspace(-UM, UM, int(2*UM/st_)|1); su_ = U[1]-U[0]; H = np.arange(-16, 420, st_); u, h = np.meshgrid(U, H, indexing='ij'); D = np.full(u.shape, 1e3); T = np.full(u.shape, 0.); best = np.full(u.shape, 1e3)
    La = ln(np.abs(u).clip(0, UM)); seg = []
    for i, (c, k, w, s) in enumerate(FL):
        for _ in (0,):
            L = ln(c)*k; r = w/30; path = spline(np.array([(c+0*r, 0, w*.95), (c+5*r, .30*L, w*.92), (c+12*r, .54*L, w*.80), (c+16*r, .72*L, w*.62), (c+13*r, .87*L, w*.43), (c+2*r, .965*L, w*.31), (c-13*r, .975*L, w*.225), (c-23*r, .925*L, w*.16), (c-22*r, .865*L, w*.12), (c-15*r, .845*L, w*.09)] if i else [(0, 0, w*1.2), (0, .3*L, w*1.12), (-1*r, .56*L, w*1.0), (-2*r, .74*L, w*.78), (0, .87*L, w*.52), (5*r, .96*L, w*.30), (13*r, 1.0*L, w*.18), (20*r, .985*L, w*.10)]), 90); x = u*s; d = np.full(u.shape, 1e3); tt = np.zeros(u.shape)
            box = np.abs(x-c) < w*1.6+45
            pts = np.c_[x[box], h[box]]; m = np.min(np.stack([np.hypot(pts[:, 0]-q[0], pts[:, 1]-q[1])-q[2] for q in path], 0), 0); d[box] = m; D = smin(D, d, 4*r+2)
    val = np.interp(np.abs(u), [0, 60, 140, 210, 272, 326, 370, 425, UM], [.64, .59, .56, .53, .51, .50, .49, .49, .49])*La*(1+.05*np.sin(u*.061)+.04*np.sin(u*.137+1)); body = np.maximum(h-val, -h); D = smin(D, body, 26.); D = np.maximum(D, -h)
    n = np.arange(-9, 9.01, st_*.8); th = 4.6*np.sqrt(np.clip(1-(1-np.clip(-D/6., 0, 1))**2, 0, 1))+np.clip(D, 0, 30)*-1.
    from skimage.measure import marching_cubes
    vol = (np.abs(n)[None, None]-th[..., None]).astype(np.float32); v, f, _, _ = marching_cubes(vol, 0.); uu = U[0]+v[:, 0]*su_; hh = H[0]+v[:, 1]*st_; nn = n[0]+v[:, 2]*st_*.8; Lv = ln(np.abs(uu).clip(0, UM)); e = -map_coordinates(D, [v[:, 0], v[:, 1]], order=1); P0 = cw(uu, hh/Lv); du = cw(uu+1, hh/Lv)-cw(uu-1, hh/Lv); dh = cw(uu, (hh+1)/Lv)-cw(uu, (hh-1)/Lv); nm = nrm(np.cross(du, dh)); cen = PF(1230, 0, 330); nm = nm*np.where(((P0-cen)*nm).sum(1) < 0, -1, 1)[:, None]
    # growth ribs: run up into every point and fan out
    a = np.abs(uu); rel = hh/Lv; x = a-9*sst(0, 1, rel); rib = np.abs(np.sin(np.pi*(x/27+.5*np.sin(rel*3+a*.02)+2.6*noise(np.stack([x*.021, rel*1.6, 0*x], -1), 1., 5))))**.8; fib = noise(np.stack([x*.30, rel*3.2, 0*x+uu*0], -1), 1., 6); outer = (nn > 0); cor = ridged(np.stack([uu*.055, hh*.055, 0*uu], -1), 1., 3, 9); disp = (3.4*(rib-.6)*(.55+.9*sst(-.4, .5, noise(np.stack([x*.013, rel*1.1, 0*x+7], -1), 1., 15)))+.35*fib+1.6*(cor-.5)*sst(.45, .85, rel))*sst(1., 9, e)*outer
    p = Part(P0+nm*((nn+disp)*PX)[:, None], f, PEARL, .4, bone='head', name='crown').orient(); shell(p, None, 21, .4*(rib-.5)+.8*fib, 1.); edge = sst(10, 1, e); p.col = lerp(p.col, hexc('#dcae93')*.9, (.55*edge)[:, None]); groove = sst(.62, .08, rib)*np.where(outer, 1, .5); p.col = lerp(p.col, hexc('#b98f5c'), (.34*groove*sst(1.05, .35, rel))[:, None]); p.col = lerp(p.col, hexc('#8d93b4'), (.30*groove*sst(.4, 1., rel))[:, None]); p.col *= (lerp(.84, 1.10, rib)*np.where(outer, 1, .72))[:, None]*(1-.0*edge)[:, None]; add(p)
    O = lambda u_, H_, o: cw(u_, H_/ln(np.abs(u_).clip(0, UM)))+nrm(cw(u_, H_/ln(np.abs(u_).clip(0, UM)))-PF(1230+0*u_, 0*u_, 330+0*u_))*o*PX
    a = np.linspace(-UM, UM, 220); add(goldy(tube(O(a, 0*a+3, 4.), 6.2*PX, 1500, 30, bone='head', name='crowngold', flat=1.0), 1., 31)); add(goldy(tube(O(a, 0*a+12, 6.), 3.0*PX, 1500, 20, bone='head', name='crowngold'), 1., 32))
    q = spline(np.array([(20, 62, 0), (46, 34, 0), (72, 42, 0), (118, 52, 0), (170, 78, 0), (232, 86, 0), (285, 52, 0), (312, 14, 0)], float), 60)
    for s in (1, -1): add(goldy(tube(O(s*q[:, 0], q[:, 1], 6.), 4.4*PX, 900, 26, bone='head', name='crowngold'), 1., 33)); add(goldy(tube(O(s*q[:, 0], q[:, 1]-8.5, 7.), 2.6*PX, 900, 18, bone='head', name='crowngold'), 1., 34))
    # jewel: big faceted drop and a small one above, both framed
    l0 = ln(A(0.))[0] if np.ndim(ln(A(0.))) else ln(0.); C_ = lambda y: cw(np.array([0.]), np.array([y/l0]))[0]; up = nrm(C_(180)-C_(30)); nj = nrm(np.cross(A(0, 1, 0), up)); nj = nj if nj[0] > 0 else -nj; J = C_(104)+nj*5*PX
    def jewel(c, O_, dep, rim, seed):
        O_ = iva.spl2(O_); O_[:, 0] = O_[:, 0].clip(0); x, z, R = disc(O_, (0, 0), 300); w = O_[:, 0].max(); P = c+(A(0, 1, 0)*x[..., None]+up*z[..., None]+nj*(dep*(1-R**3)*.5)[..., None])*PX; e = rim_d(P, 'tblr')*K/PX; h = 3.0*np.sqrt(np.clip(1-((e-rim/2)/(rim/2))**2, 0, 1))-1.4*np.exp(-((e-rim-1)/1.2)**2); fac = np.abs(np.sin(np.arctan2(x, z+44)*7.5))**.8*2.2*sst(rim+1, rim+5, e); add(goldy(sheet(P, 6*PX, (h+fac+dep*.7*np.clip(1-R*1.25, 0, 1))*PX, c=c-nj*.1, bone='head', name='jewel'), 1., seed, GOLD*1.08))
    jewel(J, [(0, -84), (10, -66), (25, -46), (41, -24), (46, 0), (42, 14), (30, 22), (27, 32), (16, 42), (0, 48)], 13, 7, 41); jewel(J+up*66*PX+nj*3*PX, [(0, -26), (13, -18), (21, -6), (20, 4), (11, 14), (5, 26), (0, 40)], 9, 5, 42)
def earrings():
    x0, d0, y0 = 1212, 126, 512; O = lambda r, z: (r, z); c = PF(x0, d0, y0); t, a = np.meshgrid(np.linspace(0, 1, 180), np.linspace(0, 2*np.pi, 60), indexing='ij'); z = np.interp(t, np.linspace(0, 1, 13), [0, 3, 8, 13, 17, 19, 22, 28, 34, 38, 41, 44, 48]); r = np.interp(t, np.linspace(0, 1, 13), [0, 5, 7, 5.5, 2.5, 2.5, 6, 9.5, 7, 3, 7, 9.5, 8]); both(goldy(Part((c+np.stack([r*np.cos(a), r*np.sin(a), -z], -1)*PX).reshape(-1, 3), grid_f(*t.shape), GOLD, .3, bone='head', name='earring').orient(), 1., 51))
    o = iva.spl2([(0, 0), (9, 4), (17, 20), (25, 42), (26, 50), (19, 60), (10, 68), (0, 73)]); o[:, 0] = o[:, 0].clip(0); x, y, R = disc(o, (0, 38), 220); w = np.abs(np.cos(np.arctan2(x, y+14)*9.5))**.7; f = nrm(A(.75, .66, 0)); s = np.cross(A(0, 0, 1), f)
    for q in (1, -1): P = c+(s*x[..., None]-A(0, 0, 1)*(y+44)[..., None]+q*f*(6.5*np.sqrt(np.clip(1-R**2.2, 0, 1)))[..., None])*PX; p = sheet(P, 2.*PX, 3.4*(w-.6)*sst(1., .85, R)*PX, c=c-A(0, 0, 80*PX), bone='head', name='earring'); shell(p, None, 52, two(w-.5), 1.1); p.col *= two(lerp(.5, 1.05, w))[:, None]; both(p)
# ---------------------------------------------------------------- hair
FINE = True; GAME = False      # GAME: every lock is a part of its own, no single hairs, painted brows
def strand(P, r, seed, tone, n, m, flat):
    p = tube(P, r, n, m, flat=flat, up=nrm(np.asarray(P[0])-CEN+1e-4), raw=True, bone='head', name='hair'); a, t = p.a, p.t; s = noise(np.c_[a*.8+seed, t*4, 0*t], 1., 7); c = HAIR*tone*np.clip(1+.40*s+.22*np.sin(a*5+seed), .35, 1.9)[:, None]; p.col = lerp(c, HAIRL*tone, (.34*sst(.0, .8, s)+.16*sst(.6, 1, t))[:, None])*lerp(.50, 1., sst(0, .18, t))[:, None]; p.rough = np.clip(.33+.16*s, .22, .55)+(.17 if GAME else 0); p.col = p.col*(1.45 if GAME else 1.); return ek_mat(p, 'hair')
def lock(P, r, seed, tone=1., n=70, m=9, flat=1.7):
    r = np.asarray(r, float)
    if not GAME or r.max()/PX < 3.4: return lock1(P, r, seed, tone, n, m, flat)
    from iva import yrsa
    C = spline(np.asarray(P, float), 44); t = np.linspace(0, 1, 44); R_ = np.interp(t, np.linspace(0, 1, len(r)), r); T, X, Y = frames(C, nrm(C[0]-CEN+1e-4)); g = np.random.default_rng(int(abs(seed)*1e6) % 2**31); w0 = g.uniform(.3, 1.6)
    for i in range(3):
        w = i*2.094+seed+w0*t; ex = R_*.66*(1+1.1*sst(.55, 1, t)*g.uniform(.1, 1.2)); S = C+(X*(np.cos(w)*1.25)[:, None]+Y*np.sin(w)[:, None])*ex[:, None]; k = 44-int(g.uniform(0, 7)); EXTRA.append(lock1(S[:k], R_[:k]*np.array([.62, .54, .46])[i]*lerp(1, .35, t[:k]**4), seed+1.7*i, tone*g.uniform(.88, 1.22), n, m, flat))
EXTRA = []
def comb(C, R, seed, tone, big, flat):
    """game file: one lock as a closed surface with fine combed grooves, on the same path and section as its light version, so the bake finds no gaps between strands"""
    n = int(np.clip(len(C)*.8, 22, 46)) if big > 2.2 else 64; tone = tone*(1. if big > 2.2 else 1.7); m = 120 if big > 2.2 else 14; t0 = np.linspace(0, 1, len(C)); t1 = np.linspace(0, 1, n); C = np.stack([np.interp(t1, t0, C[:, k]) for k in range(3)], 1); R = np.interp(t1, t0, R)
    p = tube(C, R, n, m, flat=flat, up=nrm(C[0]-CEN+1e-4), raw=True, bone='head', name='hair'); a, t = p.a, p.t; ctr = np.stack([np.interp(t, t1, C[:, k]) for k in range(3)], 1); q = a+.5*np.sin(t*3+seed)
    F = lambda k, l, sd: noise(np.c_[np.cos(q)*k, np.sin(q)*k, t*l+seed*3.7], 1., sd)
    if m > 20: g1, g2, g3 = F(1.7, .8, 3), F(4.2, 1.2, 5), F(8.5, 1.6, 9); fs = np.sin(q*17+4.5*g2+3*g1+seed*5); g3 = .5*g3+.38*fs; h = .17*g1+.14*g2+.11*g3; p.v = ctr+(p.v-ctr)*(1+h)[:, None]
    else: g1 = g2 = g3 = 0*t
    lum = np.clip(1+.30*g1+.65*g2+1.05*g3, .30, 2.6); hi_ = sst(.18, .62, g3+.35*g2)*.75+.14*sst(.6, 1, t); p.col = lerp(HAIR*tone*lum[:, None], HAIRL*tone, hi_[:, None])*.60*lerp(.50, 1., sst(0, .18, t))[:, None]; sh = np.exp(-((t-.34-.05*np.sin(seed*9))/.13)**2)+.6*np.exp(-((t-.72)/.10)**2); p.col = p.col+HAIRL*(sh*np.clip(.55+.8*g3, 0, 1.4)*.32)[:, None]; p.rough = np.clip(.47-.10*g2-.10*g3-.05*sh, .32, .66); return ek_mat(p, 'hair')
def lock1(P, r, seed, tone=1., n=70, m=9, flat=1.7):
    """a curl: many fine strands that share its path and close to a tip, over a dark core. FINE = False gives one solid strand (game levels)"""
    P = np.asarray(P, float); R_ = np.asarray(r, float); r_, flat = (r, flat) if not GAME or flat < 1.5 else (r, 2.5); R_ = R_*(1.22 if GAME else 1); big = R_.max()/PX; nn = max(10, int(n*(.5+.5*min(ek.Q, 1)))); C = spline(P, nn); t = np.linspace(0, 1, nn); Rt = np.interp(t, np.linspace(0, 1, len(R_)), R_)
    if GAME and not FINE:
        V = np.diff(C, axis=0); V = V/np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12); nn = int(np.clip(4+np.arccos(np.clip((V[1:]*V[:-1]).sum(1), -1, 1)).sum()/(.40 if big > 2.2 else .27), 7, 44)); p = strand(spline(P, nn), np.interp(np.linspace(0, 1, nn), t, Rt), seed, tone, nn, 5 if big > 2.2 else 3, flat); p.keepall = True; return p
    if GAME: return comb(C, Rt, seed, tone, big, flat)
    if not FINE or big < 2.5: return strand(C, Rt, seed, tone, nn, max(m, 6), flat)
    from iva import yrsa
    T, X, Y = frames(C, nrm(P[0]-CEN+1e-4)); g = np.random.default_rng(int(abs(seed)*1e6) % 2**31); ns = int((9+big*4.6)*(.42 if GAME else 1.7)); o = [strand(C, Rt*.74, seed, tone*.45, nn, 6, flat)]
    for i in range(ns):
        q = i*2.39996+seed; rho = np.sqrt((i+.6)/ns)*g.uniform(.85, 1.12); w = q+(g.uniform(-1.6, 1.6)*t+.5*np.sin(t*g.uniform(4, 9)+q)+.35*np.sin(t*g.uniform(12, 22)+q*3))*(.35 if GAME else 1); ex = 1+(.45*sst(.7, 1, t)+.9*sst(.45, 1, t)*(g.random() < .35))*g.uniform(-.3, 1.5); S = C+(X*(np.cos(w)*flat)[:, None]+Y*np.sin(w)[:, None])*(Rt*rho*ex)[:, None]; k = g.uniform(.82, 1.); mm = max(int(nn*k), 8); o.append(strand(S[:mm], np.maximum(Rt[:mm]*g.uniform(.06, .135)*(1.8 if GAME else 1), .24*PX)*lerp(1, .35, t[:mm]**3), q, tone*g.uniform(.7, 1.35)*(g.choice([1., 1., 1.7]) if GAME else 1), mm, 5, 1.2))
    p = yrsa.join(o); p.mat = 'hair'; return p
CEN = PF(1240, 0, 430)
def curl(p0, p1, rg, amp, turns, sag=0., n=26, side=None, grow=1.):
    """path from p0 to p1 that winds; amp in pixels"""
    k = np.linspace(0, 1, n); P = p0+(p1-p0)*k[:, None]; ax = nrm(p1-p0); x = nrm(np.cross(ax, A(.3, .2, 1) if abs(ax[2]) < .9 else A(1, .2, 0))); y = np.cross(ax, x); ph = rg.uniform(0, 6.28); w = ph+2*np.pi*turns*k*(1+.15*np.sin(k*5+ph)); g = (sst(0, .25, k)*(.55+.45*k**grow))[:, None]; out_ = nrm((p0+p1)/2-CEN) if side is None else nrm(np.asarray(side, float)); return P+(x*np.cos(w)[:, None]+y*np.sin(w)[:, None])*g*amp*PX+out_*(np.sin(np.pi*k)*sag*PX)[:, None]
def hair(sk):
    rg = np.random.default_rng(5); c = sk.cmc; v = sk.v; n = sk.normals(); H = []
    # dark scalp and a closed cap: the skin above the hairline pushed out
    y, z, x = c[:, 1], c[:, 2], np.abs(c[:, 0]); line = np.interp(x, [0, 3, 5.4, 6.6, 7.6, 9], [11.5, 11., 9.4, 6.6, 2.4, -1.5]); hz = np.maximum(sst(-.5, .5, y-line+.6*fbm(v, 60, 3, 3)), sst(.3, -1.0, z)*sst(-9.5, -7, y)*(1-np.exp(-(((x-8.2)/1.1)**2+((y+.8)/3.2)**2))*sst(-3.2, -2, z))); sk.col = lerp(sk.col, HAIR*.6, hz[:, None]*.95)
    cap = ek.Part(v.copy(), sk.f, HAIR*.7, .6, bone='head', name='hair'); ear = sst(6.9, 7.5, x)*sst(-4.4, -3.4, y)*sst(3.6, 2.8, y)*sst(-3.5, -2.6, z)*(z < 3); m = hz > .8; m &= ear < .4; cap.f = cap.f[m[cap.f].all(1)]; us = np.unique(cap.f); mp = np.zeros(len(v), int); mp[us] = np.arange(len(us)); cap.f = mp[cap.f]; [setattr(cap, k, getattr(cap, k)[us]) for k in ('v', 'col', 'rough', 'metal', 'team', 'glow')]; w = np.abs(np.sin(np.arctan2(c[us, 0], c[us, 2]+2)*16+3*noise(cap.v, 30, 4)))**.7; cap.v = cap.v+n[us]*((.0040+.0012*w)*sst(.78, 1., hz[us]))[:, None]; cap.col = cap.col*lerp(.5, 1.5, w)[:, None]; add(ek_mat(cap, 'hair'))
    q = ek.Q; big = max(.45, min(1, q)); W = lambda a, b: rg.uniform(a, b)
    BUN = PF(1482, 0, 432)
    vk = c[:, 1] > -4; o_ = A(0, 2., 0); tr = cKDTree(nrm(c[vk]-o_)); RR = np.linalg.norm(c[vk]-o_, axis=1)
    def over(D, up_): D = nrm(D); dd, ii = tr.query(D, k=8); return cg(o_+D*((RR[ii]/(dd+.01)).sum(1)/(1/(dd+.01)).sum(1)+up_)[:, None])
    for i in range(60):
        l = lerp(-1.15, 1.15, i/59)+W(-.03, .03); a_ = np.linspace(W(.84, .94)+.14*abs(l), 3.05, 26); D = np.stack([np.sin(l)*np.sin(a_)**.6*(1-.55*sst(2.1, 3.05, a_)), np.sin(a_), np.cos(a_)], -1); D[:, 0] += .03*np.sin(a_*W(3, 5)+W(0, 6)); H.append(lock(over(D, .6+W(0, .4)+.25*np.sin(a_*3+i)+.7*np.abs(D[:, 0])**2), [3*PX, 9*PX, 10*PX, 9*PX, 4*PX], rg.uniform(0, 9), W(.8, 1.25), 60, 9))
    for s in (1, -1):      # swept back from forehead and temple under the crown, over the ear, into the bun
        for i in range(34):
            k = i/33; sx = lerp(1064, 1245, k)+W(-6, 6); d = lerp(66, 128, k**.6)+W(-3, 5); y0 = lerp(301, 388, k)+W(-6, 10); A0 = PF(sx, s*d, y0); M1 = PF(lerp(1150, 1310, k)+W(-8, 8), s*(lerp(128, 134, k)+W(0, 12)), lerp(392, 452, k)+W(-22, 26)); M2 = PF(1385+W(-15, 15), s*(104+W(-10, 14)), lerp(405, 475, k)+W(-24, 24)); E = BUN+PF(1240, s*W(5, 55), 430+W(-45, 60))-CEN; P = spline(np.array([A0, M1, M2, E]), 30); t = np.linspace(0, 1, 30)[:, None]; P = P+nrm(P-CEN)*np.sin(t*W(9, 15)+W(0, 6))*W(1.5, 5)*PX; H.append(lock(P, [2.*PX, 6.5*PX, 7.5*PX, 6*PX, 3*PX], rg.uniform(0, 9), W(.8, 1.2)))
        for i in range(16):      # fills the space under the crown's edge
            k = i/15; P = spline(np.array([PF(1066+W(-4, 8), s*lerp(48, 80, k), 306+W(-6, 6)), PF(1120+W(-8, 8), s*(lerp(88, 124, k)+W(-4, 4)), lerp(312, 338, k)+W(-8, 8)), PF(1235+W(-10, 10), s*(lerp(122, 150, k)+W(-4, 4)), lerp(372, 398, k)+W(-10, 10)), PF(1400, s*W(60, 110), 415+W(-10, 20)), BUN+PF(1240, s*W(0, 40), 420)-CEN]), 32); H.append(lock(P, [3*PX, 8*PX, 9*PX, 7*PX, 3*PX], rg.uniform(0, 9), W(.75, 1.15)))
        for i in range(40):      # curls before and behind the ear that fall to the collar
            k = rg.random(); k = k*.30 if i < 5 else .72+.40*k; A0 = PF(lerp(1085, 1290, k), s*lerp(108, 134, min(1, k*1.8)), lerp(345, 420, k)+W(0, 25)); L = W(170, 330)*(1-.25*(k < .3)); E = PF(lerp(1125, 1335, k)+W(-15, 25), s*(lerp(146, 160, k)+W(-6, 72)), min(410+L, 742)); P = curl(A0, E, rg, W(12, 32), W(1.1, 2.7), W(10, 46), side=(0, s, 0)); H.append(lock(P, [2*PX, W(4, 7)*PX, W(4, 7)*PX, 3.5*PX, .8*PX], rg.uniform(0, 9), W(.8, 1.3)))
        for i in range(44):      # the full, wide part behind the ear: bulges out to the painting's outline and falls in slow waves
            k = i/43; x0 = lerp(1255, 1420, k)+W(-14, 14); wide = lerp(212, 172, k**1.5)*W(.80, 1.02); y0 = lerp(366, 420, k)+W(-8, 26); yb = W(600, 752); A0 = PF(x0, s*lerp(132, 118, k), y0); M1 = PF(x0+W(0, 34), s*wide*.93, y0+W(60, 95)); M2 = PF(x0+W(10, 60), s*wide, lerp(y0, yb, W(.52, .66))); E = PF(x0+W(10, 95), s*wide*W(.80, 1.08), yb); P1 = spline(np.array([A0, M1, M2, E]), 34); w_ = curl(A0, E, rg, W(9, 24), W(1.2, 2.6), 0, n=34)-(A0+(E-A0)*np.linspace(0, 1, 34)[:, None]); H.append(lock(P1+w_, [2.5*PX, W(5, 8.5)*PX, W(5, 8)*PX, 3.6*PX, .7*PX], rg.uniform(0, 9), W(.8, 1.25), 80, 9))
        for i in range(30):      # airy loose waves outside the outline, each a single thin strand
            k = rg.random(); x0 = lerp(1190, 1430, k); y0 = W(380, 560); d0 = W(140, 196); A0 = PF(x0, s*d0, y0); E = PF(x0+W(-10, 110), s*(d0+W(14, 74)), y0+W(130, 290)); E = E if E[2] > PF(1240, 0, 748)[2] else np.array([E[0], E[1], PF(1240, 0, 748)[2]]); P = curl(A0, E, rg, W(12, 30), W(.8, 1.9), W(6, 34), n=30, side=(-.2, s, 0)); H.append(lock(P, [1.1*PX, W(1.3, 2.1)*PX, 1.3*PX, .35*PX], rg.uniform(0, 9), W(1., 1.35), 70, 7))
        for i in range(8):      # thin ones at the forehead
            A0 = PF(1085+W(-15, 40), s*(92+W(-14, 22)), 335+W(0, 12)); E = PF(1130+W(-10, 45), s*(128+W(-6, 24)), 440+W(0, 85)); P = curl(A0, E, rg, W(5, 12), W(1.2, 2.2), W(2, 14), side=(.4, s, 0)); H.append(lock(P, [1.2*PX, 2.*PX, 1.6*PX, .5*PX], rg.uniform(0, 9), 1.1, 60, 7))
    for i in range(46):      # a loose knot of big soft loops, open and uneven
        th = i*2.4; ph = np.arccos(1-2*(i+.5)/46); ax = nrm(A(np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th), np.cos(ph))+rg.normal(0, .2, 3)); x = nrm(np.cross(ax, A(.1, .3, 1))); yv = np.cross(ax, x); t0 = W(0, 6); t = np.linspace(t0, t0+W(3.4, 5.6), 26); R = W(52, 74)*(1+W(0, .38)*np.sin(np.linspace(0, np.pi, 26))**2); h = W(4, 34); c0 = rg.normal(0, 13, 3); P = BUN+(c0+x*(np.cos(t)*R)[:, None]+yv*(np.sin(t)*R)[:, None]+ax*h)*PX*A(1.08, 1.12, 1.); H.append(lock(P, [2*PX, W(9, 14)*PX, W(10, 15)*PX, 2.5*PX], rg.uniform(0, 9), W(.8, 1.3), 90, 11))
    for i in range(34):      # ends that slip out of the knot, so it is no ball
        e = nrm(rg.normal(size=3)*A(1, 1, .8)+A(-.5, 0, .1)); A0 = BUN+e*W(30, 56)*PX; E = BUN+nrm(e+rg.normal(0, .45, 3)+A(-.2, 0, -.35))*W(100, 165)*PX; P = curl(A0, E, rg, W(8, 18), W(.35, .8), W(14, 48), n=28, side=(-.7, e[1], .5)); H.append(lock(P, [3*PX, W(5, 9.5)*PX, W(4, 8)*PX, .6*PX], rg.uniform(0, 9), W(.85, 1.25), 80, 9))
    for i in range(38):      # long curls that leave the knot and swing back and down, as in the side view
        d0 = W(-80, 80); y0 = W(400, 540); ye = W(620, 850); A0 = PF(1500+W(-30, 40), d0, y0); M1 = PF(1582+W(-16, 44), d0*1.2+W(-15, 15), lerp(y0, ye, .35)); M2 = PF(1556+W(-22, 40), d0*1.3+W(-20, 20), lerp(y0, ye, .7)); E = PF(1596+W(-40, 64), d0*1.3+W(-30, 30), ye); P1 = spline(np.array([A0, M1, M2, E]), 36); w_ = curl(A0, E, rg, W(14, 32), W(.9, 1.8), 0, n=36)-(A0+(E-A0)*np.linspace(0, 1, 36)[:, None]); H.append(lock(P1+w_, [3*PX, W(6, 11)*PX, W(6, 10)*PX, 4*PX, .6*PX], rg.uniform(0, 9), W(.85, 1.3), 100, 9))
    u, a = np.meshgrid(np.linspace(0, np.pi, 60), np.linspace(0, 2*np.pi, 80), indexing='ij'); H.append(ek_mat(Part((BUN+np.stack([np.sin(u)*np.cos(a), np.sin(u)*np.sin(a)*1.1, np.cos(u)], -1)*62*PX).reshape(-1, 3), grid_f(*u.shape), HAIR*.45, .8, bone='head', name='hair').orient(), 'hair'))
    for i in range(120):     # long curls down the back, wide in front of the shoulder blades, narrow below
        k = i/119; d0 = W(-92, 92); A0 = PF(1395+W(-60, 95), d0, 470+W(-20, 75)); L = W(.35, 1.)**.8; zb = lerp(560, 1010, L); wd = np.interp(zb, [560, 760, 900, 1010], [150, 125, 75, 35]); xb = np.interp(zb, [560, 700, 850, 1010], [1490, 1532, 1546, 1522]); M = PF(xb-30+W(-40, 40), d0*1.15+W(-20, 20), (470+zb)/2); E = PF(xb+W(-45, 60), W(-1, 1)*wd, zb); P1 = spline(np.array([A0, M, E]), 40); P = P1+(curl(A0, E, rg, W(16, 36), W(1.0, 2.3), 0, n=40)-(A0+(E-A0)*np.linspace(0, 1, 40)[:, None])); H.append(lock(P, [3*PX, W(7, 12)*PX, W(7, 12)*PX, 5*PX, .7*PX], rg.uniform(0, 9), W(.75, 1.35), 110, 9))
    for i in range(34):      # loose ends that swing out behind, seen from the side
        d0 = W(-120, 120); A0 = PF(1470+W(-30, 40), d0, W(470, 700)); E = PF(1540+W(-10, 75), d0*1.2+W(-30, 30), W(620, 880)); E[2] = min(E[2], A0[2]-90*PX); P = curl(A0, E, rg, W(14, 34), W(.9, 1.9), W(8, 40), n=30, side=(-1, 0, 0)); H.append(lock(P, [1.6*PX, W(1.6, 4.2)*PX, W(1.5, 3.4)*PX, .4*PX], rg.uniform(0, 9), W(.9, 1.3), 80, 8))
    for i in range(60 if GAME else int(950*big)):      # single fine hairs that leave the shape
        g = rg.random()
        if g < .45: s = rg.choice([-1, 1]); A0 = PF(1100+W(0, 190), s*(118+W(-10, 22)), 360+W(0, 120)); E = A0+PF(1240+W(-30, 60), s*W(10, 95), 430+W(40, 260))-CEN
        elif g < .75: e = nrm(rg.normal(size=3)); A0 = BUN+e*60*PX; E = BUN+nrm(e+rg.normal(0, .5, 3))*W(95, 135)*PX
        else: A0 = PF(1470+W(-40, 50), W(-95, 95), W(520, 800)); E = A0+PF(1240+W(-20, 110), W(-80, 80), 430+W(30, 170))-CEN
        P = curl(A0, E, rg, W(5, 18), W(.8, 2.2), W(0, 12)); H.append(lock(P, [(.8 if GAME else .5)*PX, (.9 if GAME else .62)*PX, (.35 if GAME else .3)*PX], rg.uniform(0, 9), 1.5, 34, 4, 1.))
    for p in H+EXTRA:
        if p is not None: p.bone = 'head'
    if GAME: add(*[setattr(h, 'name', 'hair') or h for h in H+EXTRA if h is not None]); EXTRA.clear(); return
    from iva import yrsa; h = yrsa.join(H); h.name = 'hair'; h.mat = 'hair'; add(h)
def parts(q=None):
    if q: ek.Q = q
    out.clear(); s = skin(); eyes(); (None if GAME else lashes_brows(s)); crown(); earrings(); hair(s); return list(out)
