"""colour of the painted sheet laid onto fur and cloth (after modelle/methode/FIGUR-WIE-DAS-BLATT.md). The mean colour stays as tuned for the light, the sheet gives everything that varies"""
import numpy as np, cv2, os
from scipy.ndimage import distance_transform_edt, map_coordinates
D = '/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/'; F = dict(wolf=('22-goldwolf-real-2.png', 648), hyaene=('21-hyaene-tier-real.png', 684), mastodon=('28-kriegsmastodon-real.png', 785)); _c = {}; ABGLEICH = dict(wolf=[1.11, 1.11, 1.23], hyaene=[1.30, 1.31, 1.33])
def sheet(n):
    """side view and its classes: fur, cloth; no lips, iron, ivory, claws"""
    if n in _c: return _c[n]
    f, w = F[n]; im = cv2.imread(D+f)[:, :w, ::-1]; h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(float); H, S, V = h[..., 0]*2, h[..., 1]/255, h[..., 2]/255
    bg = (S < .10) & (abs(V-V[5, 5]) < .10); bg = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))) > 0; bg = cv2.dilate(bg.astype(np.uint8), np.ones((5, 5))) > 0
    gelb = cv2.blur(((S > .72) & (H > 26) & (H < 52)).astype(np.float32), (9, 9)) > .5; tuch = cv2.morphologyEx(gelb.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25))) > 0
    lim = dict(wolf=(.24, .72, .30), hyaene=(.22, .64, .18), mastodon=(.12, .75, .08))[n]; fell = ~bg & ~cv2.dilate(tuch.astype(np.uint8), np.ones((7, 7))).astype(bool) & (cv2.blur(S.astype(np.float32), (7, 7)) > lim[0]) & (cv2.blur(S.astype(np.float32), (7, 7)) < lim[1]) & (cv2.blur(V.astype(np.float32), (7, 7)) > lim[2])
    yy, xx = np.mgrid[:im.shape[0], :w]
    if n == 'wolf': fell &= ~((xx < 105) & (yy > 415)) & ~((yy > 690)) & ~((xx > 125) & (xx < 262) & (yy > 480) & (yy < 580)) & ~((xx > 170) & (xx < 400) & (abs(H-14) < 9) & (S < .45) & (V < .42))
    if n == 'mastodon': fell &= ~((xx < 330) & (yy > 230)) & ~((xx < 340) & (yy < 340) & (yy > 240)) & (yy < 590) & ~((xx > 415) & (xx < 545) & (yy > 230) & (yy < 385))
    if n == 'hyaene': fell &= ~((xx < 185) & (yy > 385)) & (yy < 665) & ~((xx > 225) & (xx < 440) & (yy > 270) & (yy < 470))
    fell = cv2.morphologyEx(fell.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))) > 0; _c[n] = im.astype(np.float32)/255, fell, tuch & ~bg; return _c[n]
def sample(im, ok, u, v, rng, jit):
    """class pixels only: outside them the nearest one, spread a little so that nothing smears"""
    h, w = ok.shape; j = distance_transform_edt(~ok, return_distances=False, return_indices=True); g = lambda a, n: np.clip(np.round(a).astype(int), 0, n-1); u = u+rng.normal(0, jit, len(u)); v = v+rng.normal(0, jit, len(v)); y, x = g(v, h), g(u, w); a, b = j[0][y, x], j[1][y, x]; out = ~ok[y, x]; r = rng.normal(0, 14, (2, len(u)))*out; y, x = g(a+r[0], h), g(b+r[1], w); return im[j[0][y, x], j[1][y, x]]
def fell(n, q, c, ny, w=.8, seed=5, smooth=1.2, flecken=True):
    """q sheet px of every point of a coat (15 a strand), c its colours, ny how far the root looks sideways"""
    im, ok, _ = sheet(n); rng = np.random.default_rng(seed); k = 15; a = cv2.GaussianBlur(im, (0, 0), smooth)
    if not flecken: l = a.mean(-1); m = cv2.blur(l, (61, 61)); dunkel = l < .80*m; ok = ok & ~(cv2.dilate(dunkel.astype(np.uint8), np.ones((5, 5))) > 0)
    r = q.reshape(-1, k, 3)[:, 1]; C = c.reshape(-1, k, 3); s = sample(a, ok, r[:, 0], r[:, 1], rng, 2.5); m = np.median(s, 0); mc = np.median(C.mean(1), 0); lz = s.mean(1, keepdims=True)/m.mean(); z = np.clip(lz, .42, 1.6)*np.clip(s/m/lz, [.94, .93, .84], [1.08, 1.05, 1.06]); st = C.mean(-1)/np.maximum(C.mean((1, 2)), 1e-4)[:, None]; neu = mc*z; neu = neu[:, None]*st[..., None]
    lu = C.mean((1, 2)); w = w*(np.clip((ny-.05)/.35, .35, 1)*np.clip((lu/np.median(lu)-.42)/.25, 0, 1))[:, None, None]      # own dark marks (spots, mane, brow) stay
    C = C*(1-w)+neu*w; C = C/np.maximum(C.max(-1, keepdims=True), 1); assert np.isfinite(C).all(); return C.reshape(-1, 3)
def tuch(n, q, c, w=.75, seed=6):
    """weave and wear of the painted cloth: only what is finer than its folds"""
    im, _, ok = sheet(n); l = im.mean(-1); g = lambda s: cv2.GaussianBlur(l*ok, (0, 0), s)/np.maximum(cv2.GaussianBlur(ok.astype(np.float32), (0, 0), s), .05); ink = l < .55*g(14); ok2 = ok & ~(cv2.dilate(ink.astype(np.uint8), np.ones((5, 5))) > 0); f = np.clip(cv2.GaussianBlur(l, (0, 0), .7)/np.maximum(g(7), .05), .5, 1.6); rng = np.random.default_rng(seed); z = sample(f[..., None], ok2, q[:, 0], q[:, 1], rng, 0)[:, 0]; return np.clip(c*(1+w*(z-1))[:, None], 0, 1)
def gesicht(n, m, A, w=.85, seed=8):
    """wolf's face: colours of the painted FRONT view on all head strands that look forward (eyes and nose laid on each other)"""
    import kopf; H = kopf.HeadFrame(A.S, **A.HEAD); im = cv2.imread(D+F[n][0])[..., ::-1]; h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(float); X0, X1, Y0, Y1, MX, AX, AY, NY, eye, nase, smin, vmin = dict(wolf=(675, 895, 240, 490, 783.5, 28, 361, 404, (41.5, 18.8, 8.5), (121, 0, -3), .24, .36), hyaene=(775, 930, 285, 381, 851.7, 36.7, 367.5, 400, (42, 27.5, 12), (119, 0, -5), .14, .12))[n]; Sa, V = h[..., 1]/255, h[..., 2]/255; b = lambda x: cv2.blur(x.astype(np.float32), (5, 5)); ok = (b(Sa) > smin) & (b(Sa) < .74) & (b(V) > vmin)
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; ax = np.abs(xx-MX); ok &= (xx > X0) & (xx < X1) & (yy > Y0) & (yy < Y1) & ~((np.abs(ax-AX) < 10) & (abs(yy-AY) < 7)) & ~((ax < 14) & (abs(yy-406) < 11)) & ~((yy > 412) & (ax < 30-.25*(yy-412))); ok &= ~((yy > 372) & (h[..., 1]/255 > .80)); ok = cv2.morphologyEx(ok.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))) > 0
    e, z = [A.S.px(H([p]))[0] for p in (eye, nase)]; q = A.S.px(m.v).reshape(-1, 15, 3)[:, 1]; nx = m.n.reshape(-1, 15, 3)[:, 1, 0]; u = MX+q[:, 2]*AX/abs(e[2]); v = np.where(q[:, 1] < e[1], AY+(q[:, 1]-e[1]), AY+(q[:, 1]-e[1])*(NY-AY)/(z[1]-e[1]))
    rng = np.random.default_rng(seed); s = sample(cv2.GaussianBlur(im.astype(np.float32)/255, (0, 0), .8), ok, u, v, rng, .8); C = m.c.reshape(-1, 15, 3); f = H.inv(m.v.reshape(-1, 15, 3)[:, 1]); g = w*np.clip((nx-.05)/.4, 0, 1)*np.clip((f[:, 0]+15)/25, 0, 1)*np.clip((62-f[:, 2])/12, 0, 1); g = g*(np.clip((Y1+8-v)/10, 0, 1) if n == 'hyaene' else 1); hell = g > .5; mc = np.median(C[hell].mean(1), 0); ms = np.median(s[hell], 0); st = C.mean(-1)/np.maximum(C.mean((1, 2)), 1e-4)[:, None]; hl = s.mean(1, keepdims=True)/ms.mean(); s = np.clip(hl, .15, 1.45)**1.5*np.clip(s/ms/np.maximum(hl, 1e-3), [.94, .90, .70], [1.10, 1.02, 1.05]); neu = (mc*s)[:, None]*st[..., None]; lu = C.mean((1, 2)); g = g*np.clip((lu/np.median(lu)-.45)/.3, .15, 1); g = g[:, None, None]; C = C*(1-g)+neu*g; x, y, z_ = f[:, 0], np.abs(f[:, 1]), f[:, 2]; b_ = lambda a, b, t: np.clip((t-a)/(b-a), 0, 1); wange = b_(4, -8, z_)*b_(-30, -5, x)*b_(75, 45, x)*b_(8, 18, y); braue = np.exp(-(((z_-17-.5*(y-15))/5.5)**2+((x-42)/14)**2))*b_(3, 8, y)*b_(38, 30, y); steg = np.exp(-(y/6)**2)*b_(4, 9, z_)*b_(0, 25, x)*b_(75, 55, x); C = C*(1+.30*wange-.72*braue-.45*steg)[:, None, None] if n == 'wolf' else C; C = C/np.maximum(C.max(-1, keepdims=True), 1); assert np.isfinite(C).all(); return C.reshape(-1, 3)
def auftragen(d, n, A):
    """on the finished pieces of tier.py"""
    if d.get('blatt'): return d
    for m in d['m']:
        q = A.S.px(m.v)
        if m.kind == 'fur': m.c = fell(n, q, m.c, np.abs(m.n.reshape(-1, 15, 3)[:, 1, 1]), flecken=n != 'hyaene')
        if m.kind in ('fur', 'skin') and n == 'hyaene': f = .38*np.clip((q[:, 1]-575)/70, 0, 1)+.30*np.clip((112-q[:, 0])/45, 0, 1); m.c = m.c*(1-f[:, None]*np.array([.92, 1, 1.04]))      # dark paws and muzzle
        if m.kind in ('fur', 'skin') and n in ABGLEICH: m.c = m.c*ABGLEICH[n]; m.c = m.c/np.maximum(m.c.max(1, keepdims=True), 1)      # measured with farbmass.py
        elif m.name in ('cloth', 'scarf', 'tail'): m.c = tuch(n, q, m.c)
        if n in ('wolf', 'hyaene') and m.name == 'headcoat': m.c = gesicht(n, m, A)
    d['blatt'] = True; return d
if __name__ == '__main__':
    import sys, pickle, importlib, time; t = time.time(); n = sys.argv[1]; d = auftragen(pickle.load(open(n+'.pkl', 'rb')), n, importlib.import_module(n)); pickle.dump(d, open(n+'.pkl', 'wb')); print(n, f'{time.time()-t:.0f} s')
