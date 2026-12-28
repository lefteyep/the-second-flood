"""Beschriftete Bilder: Gemälde oben, 3D-Modell unten. vergl.py Fig -> aus/<Fig>-vergleich.jpg, aus/<Fig>-kopf.jpg"""
import sys, json, re, os, subprocess, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor as TP
K = dict(Sunnive=dict(blatt='silentwing-a-11-sunnive.png', c=(261, 645, 1025), rand=((60, 460), (520, 790), (845, 1210)), boden=720, m=.0027, waffe='bogen|sehne', wpose='a@-90', wbox=(1680, 1890), wx=1785, wy=365, wz=.9153, wm=.00221, weg='bogen|sehne|schuss|spitze', kopf=((1200, 0, 1620, 724), (1660, 0, 2172, 724)), kz=1.70, khh=.50),
         Thessar=dict(blatt='silentwing-a-10-thessar.png', c=(250, 605, 1022), rand=((40, 455), (510, 750), (800, 1225)), boden=717, m=.00287, waffe='hammer', wpose='a@0', wbox=(1780, 2035), wx=1907, wy=380, wz=1.0, wm=.0026, weg='hammer', kopf=((60, 0, 560, 724), (600, 0, 1090, 724)), kz=1.765, khh=.63))[sys.argv[1]]
n = sys.argv[1]; Z = dict(np.load(f'/root/w/s/aus/{n}_voll.npz')); T = json.loads(str(Z['teile'])); B = cv2.imread('/root/w/b/'+K['blatt'])[..., :3]; ft = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
def aus(rx, drin):
    k = np.zeros(len(Z['P']), bool)
    for t, L in T.items():
        if re.match(rx, t):
            for a, b in L: k[a:b] = True
    f = Z['F']; q = k[f].any(1); return dict(Z, F=f[q] if drin else f[~q])
def bild(ziel, netz, pose, zm, br, hh, px): np.savez(ziel+'.npz', **netz); subprocess.run([sys.executable, '/root/w/s/schau.py', ziel+'.png', ziel+'.npz', f'/root/w/s/aus/T_{n}', pose, '0', str(zm), str(br), str(hh), str(px)], env=dict(os.environ, FREI='1'), capture_output=True); a = cv2.imread(ziel+'.png', -1).astype('f4'); al = a[..., 3:]/255; return (a[..., :3]*al+110*(1-al)).astype('u1')
px = 480; zo, hh = 1.0, 2.14
with TP(3) as ex: a = ex.submit(bild, '/tmp/vg1', aus(K['weg'], False), 'a@0,a@-90,a@180', zo, 1.36, hh, px); w = ex.submit(bild, '/tmp/vg2', aus(K['waffe'], True), K['wpose'], 0, 0, 0, 0) if False else None; k = ex.submit(bild, '/tmp/vg3', aus(K['weg'], False), 'a@0,a@-90', K['kz'], .55, K['khh'], 1300); a, k = a.result(), k.result()
q = aus(K['waffe'], True); 
if n == 'Thessar':      # Hammer aufrecht: Stiel nach oben, Kopf quer
    Zz = np.array([.975, .090, .201]); Zz /= np.linalg.norm(Zz); X = np.array([.221, -.400, -.889]); X -= Zz*(X@Zz); X /= np.linalg.norm(X); R = np.stack([np.cross(X, Zz), X, Zz]); q['P'] = q['P']@R.T; q['N'] = q['N']@R.T
P = q['P'][np.unique(q['F'])]; mi = (P.min(0)+P.max(0))/2; g = P.max(0)-P.min(0); q['P'] = q['P']-mi; lang = g[2]; w = bild('/tmp/vg2', q, K['wpose'], 0, .75, hh, px); H = a.shape[0]
def ein(c, x0, x1, m_, ymit, W_):      # Blattausschnitt im Maßstab des Modells
    s = m_*px; b = cv2.resize(B, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); M = np.full((H, W_, 3), 110, 'u1'); oy = int(H/2-ymit*s); ox = int(W_/2-c*s); X0, X1 = int(x0*s), int(x1*s); p = b[max(0, -oy):H-oy, X0:X1]; l = X0+ox; p = p[:, max(0, -l):]; l = max(l, 0); p = p[:, :W_-l]; M[max(0, oy):max(0, oy)+len(p), l:l+p.shape[1]] = p; return M
W1 = a.shape[1]//3; ob = np.hstack([ein(c, r0, r1, K['m'], K['boden']-zo/K['m'], W1) for c, (r0, r1) in zip(K['c'], K['rand'])]+[ein(K['wx'], *K['wbox'], K['wm'], K['wy'], w.shape[1])]); un = np.hstack([a, w])
def fertig(ob, un, ziel):
    W = max(ob.shape[1], un.shape[1]); ob, un = [np.pad(q, ((0, 0), (0, W-q.shape[1]), (0, 0)), constant_values=110) for q in (ob, un)]; bar = np.full((60, W, 3), 38, 'u1'); I = Image.fromarray(np.vstack([bar, ob, bar, un])[..., ::-1]); d = ImageDraw.Draw(I); d.text((24, 10), 'PAINTING', font=ft(34), fill=(255, 255, 255)); d.text((24, 70+ob.shape[0]), '3D MODEL', font=ft(34), fill=(255, 215, 120)); I.save(ziel, quality=92); print(ziel, I.size)
fertig(ob, un, f'/root/w/s/aus/{n}-vergleich.jpg')
S = cv2.imread('/root/w/b/silentwing-a-koepfe-2.png')[..., :3]; hh_ = k.shape[0]; w_ = k.shape[1]//2; t = []
for x0, y0, x1, y1 in K['kopf']: p = S[y0:y1, x0:x1]; s = hh_/p.shape[0]; p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); M = np.full((hh_, w_, 3), 110, 'u1'); o = (w_-p.shape[1])//2; p = p[:, max(0, -o):max(0, -o)+w_]; o = max(o, 0); M[:, o:o+p.shape[1]] = p; t.append(M)
fertig(np.hstack(t), k, f'/root/w/s/aus/{n}-kopf.jpg')
