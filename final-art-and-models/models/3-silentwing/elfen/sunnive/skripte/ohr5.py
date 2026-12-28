"""Sunnive Kopf 5: Ohr sitzt wieder am Kopf. Form des Ohrs aus Kopf 3 (dort noch angewachsen), an den Kopf 4 angepasst, Spitze nach hinten oben gezogen. Schreibt kopf/sunnive5/"""
import numpy as np, shutil, sys
from scipy.interpolate import RBFInterpolator as RB
from scipy.spatial import cKDTree
A3 = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/footmen/modelle/probe-gesicht/sunnive-kopf3/'; A4, AUS = '/root/w/kopf/sunnive4/', '/root/w/kopf/sunnive5/'
st = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); zu = lambda v: np.stack([v[:, 2], v[:, 0], v[:, 1]], -1); her = lambda v: np.stack([v[:, 1], v[:, 2], v[:, 0]], -1)
def vn(P, F):
    _, i = np.unique(np.round(P, 6), axis=0, return_inverse=True); i = i.reshape(-1); f = i[F]; c = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); a = np.stack([sum(np.bincount(f[:, j], c[:, m], i.max()+1) for j in range(3)) for m in range(3)], 1); return (a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-12))[i]
V3, V4 = [zu(np.load(q+'Sunnive_voll.npz')['P']) for q in (A3, A4)]; MIT = np.array([.004, 1.712])      # Ohrmitte (vor, hoch)
r = lambda q: np.hypot((q[:, 0]-MIT[0])/.040, (q[:, 2]-MIT[1])/.047); FELD = {}
for sg in (1, -1):
    s = V3[:, 1]*sg > .035; ring = s & (r(V3) > 1.0) & (r(V3) < 1.5); i = np.nonzero(ring)[0]; i = i[::max(1, len(i)//700)]; d = RB(V3[i][:, [0, 2]], (V4-V3)[i], kernel='thin_plate_spline', smoothing=1e-6, neighbors=80); k = RB(V3[i][:, [0, 2]], V3[i][:, 1]*sg, kernel='thin_plate_spline', smoothing=1e-7, neighbors=80); FELD[sg] = (d, k)
    j = np.nonzero(s & (r(V3) < 1))[0]; h = V3[j, 1]*sg-k(V3[j][:, [0, 2]]); print('Ohr', sg, 'Höhe', h.max().round(4), 'Spitze', V3[j[h.argmax()]].round(4)); FELD[sg] += (h.max(),)
def ohr(p3, p4):
    p = p4.copy(); w = np.zeros(len(p))
    for sg in (1, -1):
        m = np.nonzero((p3[:, 1]*sg > .035) & (r(p3) < 1.5))[0]; d, k, hm = FELD[sg]; q = p3[m]; e = d(q[:, [0, 2]]); h = np.clip(q[:, 1]*sg-k(q[:, [0, 2]]), 0, None); ww = st(1.35, 1.0, r(q)); t = np.clip(h/hm, 0, 1.05)
        n = q+e; n += (t**1.25)[:, None]*np.array([-.019, -sg*.0075, .016])      # Spitze nach hinten oben, etwas nach innen
        n[:, 0] -= .004*np.sin(np.pi*np.clip(t, 0, 1))*st(1.70, 1.73, q[:, 2]); p[m] = p4[m]*(1-ww)[:, None]+n*ww[:, None]; w[m] = ww
    return p, w
def leiste(q, F, w, feld=None):      # Ohrrand (Helix) als Wulst, davor eine Rinne; q in Körperachsen
    n = her(q*0); n = vn(her(q), F); n = zu(n); s = np.sign(q[:, 1]); vorn = n[:, 0]*.75+n[:, 1]*s*.66 > .12; h = np.zeros(len(q))
    for sg in (1, -1):
        m = (q[:, 1]*sg > .035) & (w > .9); h[m] = q[m, 1]*sg-FELD[sg][1](q[m][:, [0, 2]]); hinten = m & ~vorn & (h > .008); v = np.nonzero(m & vorn & (h > .007))[0]
        if not hinten.any() or not len(v): continue
        d, _ = cKDTree(q[hinten]).query(q[v]); a = st(.007, .014, h[v])*st(1.688, 1.700, q[v, 2]); wu, ri = np.exp(-((d-.0012)/.0016)**2)*a, np.exp(-((d-.0062)/.0022)**2)*a; yield v, wu, ri, n[v]
for l in ('voll', '0', '1', '2'):
    a, b = dict(np.load(A3+f'Sunnive_{l}.npz')), dict(np.load(A4+f'Sunnive_{l}.npz')); assert a['P'].shape == b['P'].shape and (a['F'] == b['F']).all(), l
    p, w = ohr(zu(a['P']), zu(b['P'])); 
    if l in ('voll', '0'):
        ton = np.zeros((len(p), 2))
        for v, wu, ri, nn in leiste(p, b['F'], w): p[v] += nn*(.0010*wu-.0018*ri)[:, None]; ton[v] = np.stack([wu, ri], 1)
        if l == 'voll': TON = (ton, b['F'], b['UV'])
    q = her(p); n = vn(q, b['F']); N = b['N']*(1-w[:, None])+n*w[:, None]; b['N'] = (N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)).astype(b['N'].dtype); b['P'] = q.astype(b['P'].dtype); np.savez_compressed(AUS+f'Sunnive_{l}.npz', **b)
import cv2
C = cv2.imread(A4+'T_Sunnive_C.png'); ton, F, UV = TON; S = C.shape[0]; M = np.zeros((S, S, 2), 'f4')
for i in np.nonzero(ton[F].sum((1, 2)) > .05)[0]:
    p = np.round(UV[i]*[S, S]).astype('i4'); c = ton[F[i]].mean(0); cv2.fillConvexPoly(M, p, c.tolist())
M = cv2.GaussianBlur(cv2.dilate(M, np.ones((3, 3))), (0, 0), 2.2); f = 1+.18*M[..., :1]-.46*M[..., 1:]; C[..., :3] = np.clip(C[..., :3]*np.concatenate([f*(1-.05*M[..., 1:]), f, f**.8], -1), 0, 255); cv2.imwrite(AUS+'T_Sunnive_C.png', C); print('Ohrton', (M > .1).mean())
for k in ('T_Sunnive_N.png', 'T_Sunnive_O.png', 'haar.npz'): shutil.copyfile(A4+k, AUS+k)
