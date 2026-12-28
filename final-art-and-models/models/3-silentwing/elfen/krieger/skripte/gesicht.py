"""Gesicht aus ICT-FaceKit (MIT), auf Nasenspitze (Bildpunkte vor der Mitte) und Augenhöhe (Meter) gesetzt; schmal = Kiefer schmaler"""
import math, json, numpy as np; from scipy.ndimage import distance_transform_edt
def gesicht(m, nase, auge_z, breit=.93, schmal=0.):
    # Gesicht: ICT-Kopf (MIT), sternförmig abgetastet
    V0, F0 = [], []
    for l in open('/tmp/ict/FaceXModel/generic_neutral_mesh.obj'):
        if l[:2] == 'v ': V0.append([float(q) for q in l.split()[1:4]])
        elif l[:2] == 'f ': f = [int(q.split('/')[0])-1 for q in l.split()[1:]]; F0 += [(f[0], f[i], f[i+1]) for i in range(1, len(f)-1)]
    V0 = np.array(V0); F0 = np.array(F0); F0 = F0[(F0 < 14062).all(1)]; N = 14062      # Gesicht, Kopf, Hals, Augenhöhle ohne Einzelteile; Augäpfel folgen unten
    AUGE = [V0[21451:23021], V0[23021:24591]]; auge = np.mean([q.mean(0) for q in AUGE], 0); z = (V0-auge); sk = .01*1.0; X = np.stack([z[:, 2]*sk, z[:, 0]*sk, z[:, 1]*sk], -1); nx = X[:9409, 0].max(); X[:, 0] += nase*m-nx; X[:, 2] += auge_z; X[:, 1] *= breit; X[:, 1] *= 1-schmal*np.clip((auge_z-.035-X[:, 2])/.05, 0, 1)
    M = np.array([nase*m-.111, 0, auge_z-.0215]); h, w = (220, 260); ph = np.linspace(math.radians(18), math.radians(150), h); th = np.linspace(-math.radians(118), math.radians(118), w); tief = np.zeros((h, w), 'f4')
    def tiefe(X, F):      # Zentralprojektion mit Tiefenspeicher
        d = X-M; r = np.linalg.norm(d, axis=1); pt = np.arccos(np.clip(d[:, 2]/r, -1, 1)); tt = np.arctan2(d[:, 1], d[:, 0]); u = (tt-th[0])/(th[-1]-th[0])*(w-1); v = (pt-ph[0])/(ph[-1]-ph[0])*(h-1)
        for f in F:
            a, b, c = [(u[i], v[i]) for i in f]; x0, x1 = int(max(0, math.floor(min(a[0], b[0], c[0])))), int(min(w-1, math.ceil(max(a[0], b[0], c[0])))); y0, y1 = int(max(0, math.floor(min(a[1], b[1], c[1])))), int(min(h-1, math.ceil(max(a[1], b[1], c[1]))))
            if x1 < x0 or y1 < y0 or x1-x0 > w/2: continue
            de = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(de) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); l1 = ((b[1]-c[1])*(gx-c[0])+(c[0]-b[0])*(gy-c[1]))/de; l2 = ((c[1]-a[1])*(gx-c[0])+(a[0]-c[0])*(gy-c[1]))/de; l3 = 1-l1-l2; o = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6); q = l1*r[f[0]]+l2*r[f[1]]+l3*r[f[2]]; t = tief[y0:y1+1, x0:x1+1]; t[o] = np.maximum(t[o], q[o])
    tiefe(X, F0)
    tief = np.where(ph[:, None] > math.radians(100), np.minimum(tief, np.interp(np.abs(np.degrees(th)), [0, 40, 60, 118], [.12, .10, .058, .028])/np.sin(ph[:, None])), tief)
    leer = tief == 0; i = distance_transform_edt(leer, return_indices=True)[1]; R = tief[i[0], i[1]]; ausw = np.zeros((h, w), 'f4')
    for A in AUGE:      # Augäpfel als Kugeln
        q = (A-auge)*sk; c = np.array([q[:, 2].mean()+nase*m-nx, q[:, 0].mean()*breit, q[:, 1].mean()+auge_z]); rk = .0122; D = np.stack([np.sin(ph)[:, None]*np.cos(th), np.sin(ph)[:, None]*np.sin(th), np.cos(ph)[:, None]*np.ones(w)], -1); o = M-c; b = (D@o); di = b*b-(o@o-rk*rk); t = np.where(di > 0, -b+np.sqrt(np.maximum(di, 0)), 0); sel = (di > 0) & (t > R); R = np.where(sel, t, R)
    D = np.stack([np.sin(ph)[:, None]*np.cos(th), np.sin(ph)[:, None]*np.sin(th), np.cos(ph)[:, None]*np.ones(w)], -1); P = M+D*R[..., None]
    LM = json.load(open('/tmp/ict/FaceXModel/vertex_indices.json')); lm = LM.get('idx_to_landmark_verts') or [v for k_, v in LM.items() if 'landmark' in k_.lower() and len(v) >= 60][0]; return P, np.array([X[i] for i in lm])
