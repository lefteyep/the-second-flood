"""woven Dunefang cloth painted straight onto the texture, at its full sharpness: threads, borders of fangs, stripes, sewn patches, wear.
Places on the cloth come from tuch.cloth (m.par: along the back, across from the ridge, distance to the edge, in sheet px)."""
import numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter; from bau import noise3, fbm
KNOCHEN = np.array([.60, .53, .41]); TINTE = np.array([.050, .034, .026]); st = lambda x, a, b: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1))
def texel(tri, px, size):
    """texels of all triangles: row, column, triangle, weights"""
    R, C, I, B = [], [], [], []
    for i, p in enumerate(px):
        lo = np.floor(p.min(0)-1.5).astype(int).clip(0, size-1); hi = np.ceil(p.max(0)+1.5).astype(int).clip(0, size-1); X, Y = np.meshgrid(np.arange(lo[0], hi[0]+1), np.arange(lo[1], hi[1]+1)); X, Y = X.ravel(), Y.ravel(); d = p[1:]-p[0]; de = d[0, 0]*d[1, 1]-d[0, 1]*d[1, 0]
        if abs(de) < 1e-9: continue
        r = np.stack([X+.5, Y+.5], 1)-p[0]; b1 = (r[:, 0]*d[1, 1]-r[:, 1]*d[1, 0])/de; b2 = (d[0, 0]*r[:, 1]-d[0, 1]*r[:, 0])/de; e = 1.2/np.sqrt(abs(de)); ok = (b1 > -e) & (b2 > -e) & (b1+b2 < 1+e); n = ok.sum(); R.append(Y[ok]); C.append(X[ok]); I.append(np.full(n, i)); B.append(np.stack([1-b1[ok]-b2[ok], b1[ok], b2[ok]], 1))
    R, C, I, B = [np.concatenate(x) for x in (R, C, I, B)]; o = np.argsort(np.minimum(B.min(1), 0), kind='stable'); return R[o], C[o], I[o], B[o]      # the real inside is written last
def zahn(x, t, per, h):
    """fangs standing on the line t=0, tip at t=h, slightly bent: 1 inside"""
    u = ((x/per) % 1)-.5; q = np.clip(t/h, 0, 1); return ((np.abs(u-.16*q**2) < .40*(1-q)**.80) & (t > 0) & (t < h)).astype(float)
def borte(d, x, w, per, wob):
    """border around d=0: dark ground, fangs of bone from one side, of team cloth from the other, a bone cord on each edge. -> dark, bone"""
    a = np.abs(d+wob); g = (a < w).astype(float); z1 = zahn(x, d+wob+w*.80, per, w*1.22); z2 = zahn(x+per/2, w*.80-d-wob, per, w*1.22); k = ((a > w+1.2) & (a < w+4.6)).astype(float)*(((x+d*.8)/4.4 % 1) < .80); r = ((a >= w) & (a < w+6.4)).astype(float); return np.clip(g*(1-z1)*(1-z2)+r*(1-k), 0, 1), np.clip(g*z1+k, 0, 1)
def weben(L, teile, hi, tex, team, size, MU, spiel, log=print):
    """L: linear colour; tex: normal (0..1), M (ao, rough, metal); teile: [(name, points, faces, uv px)]. Changes them in place"""
    for name, V, F, px in teile:
        ms = [m for m in hi if m.name == name]; mu = MU.get(name)
        if not ms or mu is None: continue
        R, C, I, B = texel(F, px, size); P = (V[F[I]]*B[..., None]).sum(1); m = ms[0]; h = len(m.par)//2; T = cKDTree(m.v[:h]); d, j = T.query(P, k=4, workers=4); w = 1/np.maximum(d, 1e-4)**2; w /= w.sum(1, keepdims=True); u, s, e = [(m.par[:h, k][j]*w).sum(1) for k in range(3)]; q = mu['q']; u0 = u; n = lambda f, sd, a=u, b=s: noise3(np.stack([a/f, b/f, 0*a+sd], -1), .5, sd)
        a_ = np.abs(s); uw, sw = u+2.2*n(46, 1), s+2.2*n(46, 2)
        # threads: plain weave of coarse yarn, uneven, some thick
        p = mu['faden']; fx, fy = uw/p, sw/p; ix, iy = np.floor(fx), np.floor(fy); cx, cy = np.abs(fx-ix-.5)*2, np.abs(fy-iy-.5)*2; ob = ((ix+iy) % 2 == 0); hf = np.where(ob, 1-cy**2, 1-cx**2)*(.55+.45*np.where(ob, 1-cx**2, 1-cy**2)); hsh = lambda i, k: (np.sin(i*127.1+k*311.7)*43758.5453) % 1; ton = np.where(ob, hsh(iy, 1), hsh(ix, 2)); hell = .70+.36*hf+.20*(ton-.5)
        dark = 0*u; bone = 0*u; tief = 0*u
        for b in mu['borten']:      # (kind, place, half width, period, from, to)
            art, wo, hw, per, v0, v1 = b; d_, x_ = (uw-wo-.0006*s**2*0, sw) if art == 'quer' else (np.abs(sw)-wo, uw); in_ = (x_ > v0) & (x_ < v1) if art == 'laengs' else (np.abs(x_) > v0) & (np.abs(x_) < v1); D, K = borte(d_, x_, hw, per, 1.5*n(30, 9)); zone = in_ & (np.abs(d_) < hw+7); dark = np.where(zone, D, dark); bone = np.where(zone, K, bone); tief = np.where(zone, 0, tief)
        frei = np.ones(len(u), bool)
        for b in mu['borten']: art, wo, hw, per, v0, v1 = b; d_, x_ = (uw-wo, np.abs(sw)) if art == 'quer' else (np.abs(sw)-wo, uw); frei &= ~((np.abs(d_) < hw+9) & (x_ > v0) & (x_ < v1))
        # field: tone in tone rows of dune chevrons, thin double stripes between
        per = mu['reihe']; y = (uw-mu['ab'])/per; f = y-np.floor(y); zz = np.abs(((sw/(per*.42)) % 1)-.5)*2; ch = np.abs(f-.52+.20*(zz-.5)); tief = np.where(frei, np.maximum(((ch < .055) | (np.abs(ch-.125) < .025))*.42, ((f < .035) | ((f > .955)))*.0), tief); li = frei & bool(mu.get('linie', 1)) & ((np.abs(f-.02) < .022) | (np.abs(f-.115) < .012)); dark = np.where(li & (np.abs(f-.02) < .022), 1, dark); bone = np.where(li & (np.abs(f-.115) < .012), 1, bone)*1.
        # wear: thread by thread the pattern is rubbed off, more at the edges and on the crest of folds
        ver = st(.60*n(34, 21)+.40*n(11, 22)+.30*(ton-.5), .18, .55); ver = np.maximum(ver, .8*st(.5*n(26, 23)+.6*st(e, 26, 0), .35, .8)); dark = dark*(1-.80*ver); bone = bone*(1-.70*ver); hell = hell*(1-tief*(1-.7*ver))*(1+.16*ver)
        # sewn patches of other cloth
        flick = 0*u; naht = 0*u; fell = 0*u
        for (pu, ps, pa, pb, ro, to) in mu['flicken']:
            c, s_ = np.cos(ro), np.sin(ro); x = (u-pu)*c+(s-ps)*s_; y = -(u-pu)*s_+(s-ps)*c; r = np.maximum(np.abs(x)/pa, np.abs(y)/pb)+.05*n(9, 31); dd = np.maximum(np.abs(x)-pa, np.abs(y)-pb)+1.2*n(9, 31); k = dd < 0; g = np.abs(((x/p) % 1)-.5)*2; hell = np.where(k, (.62+.30*(1-g**2)+.18*n(8, 33))*abs(to), hell); dark = np.where(k, 0, dark); bone = np.where(k, 0, bone); fell = np.where(k & (to < 0), 1, fell); flick = np.where(k, 1, flick); al = np.where(np.abs(x)/pa > np.abs(y)/pb, y, x); z = (np.abs(dd+.6) < 2.8+1.2*n(5, 37)) & (((al/7.5+.25*n(7, 38)) % 1) < .28); naht = np.where(z, 1, naht); hell = np.where((np.abs(dd) < 1.3) & ~z, hell*.45, hell)
        bone = np.maximum(bone, naht*.46); dark = dark*(1-naht)
        # hem: bound edge is gone, dirty and thin
        saum = st(e, 15, 0); staub = np.clip(st(e, 60, 0)*.42+.55*st(fbm(P, .16*mu['m'], 3, 41), .15, .75), 0, .75)*mu.get('staub', 1.); hell = hell*(1-.25*saum)
        lum = np.array([.3, .59, .11]); g = L[R, C]; gl = g@lum; gl = gl/np.median(gl); gl = np.clip(gl, .2, 2.4)**.75; grund = mu['hell']*gl*hell
        base = grund[:, None]*(np.array([1.02, 1., .96]) if spiel else np.array([1.75, .84, .10])); sch = np.clip(gl*(.72+.28*hell/.9), .25, 1.35)[:, None]; c = base*(1-dark[:, None])+TINTE*sch*dark[:, None]; c = c*(1-bone[:, None])+KNOCHEN*mu['bein']*sch*bone[:, None]; dreck = np.array([.17, .105, .058])*sch; c = c*(1-fell[:, None]*(1-naht[:, None]))+np.array([.052, .029, .018])*(1+.5*n(5, 39)[:, None])*sch*(fell*(1-naht))[:, None]; t_ = (1-dark)*(1-bone)*(1-fell); sf = staub[:, None]*(.55 if spiel else .8); c = c*(1-sf)+dreck*sf*(.55+.45*t_[:, None]) if not spiel else c*(1-sf*.5)*(1-.18*staub[:, None])+dreck*sf*.5*(1-t_[:, None])
        L[R, C] = np.clip(c, 0, 1); team[R, C] = np.clip(t_, 0, 1)*(1-.12*staub); H = np.zeros((size, size), np.float32); M_ = np.zeros((size, size), bool); H[R, C] = .9*hf*(1-.5*ver)+1.6*flick+1.5*naht+.8*bone; M_[R, C] = True
        gy = np.zeros_like(H); gx = gy.copy(); ok = M_[2:, 1:-1] & M_[:-2, 1:-1] & M_[1:-1, 2:] & M_[1:-1, :-2]; gy[1:-1, 1:-1] = (H[2:, 1:-1]-H[:-2, 1:-1])/2*ok; gx[1:-1, 1:-1] = (H[1:-1, 2:]-H[1:-1, :-2])/2*ok; N = tex['N'][R, C]*2-1; k = mu['tiefe']; N[:, 0] -= k*gx[R, C]; N[:, 1] -= k*gy[R, C]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); tex['N'][R, C] = N*.5+.5; O = tex['O'][R, C]; O[:, 1] = np.clip(.93-.05*hf+.03*staub-.08*bone, 0, 1); O[:, 2] = 0; tex['O'][R, C] = O; log('woven', name, 'texels', M_.sum(), 'texel per px', round(float(np.sqrt(M_.sum()/max((h and 1)*np.ptp(u0)*np.ptp(s)*.62, 1))), 2), 'team share', round(float((t_ > .5).mean()), 2))
