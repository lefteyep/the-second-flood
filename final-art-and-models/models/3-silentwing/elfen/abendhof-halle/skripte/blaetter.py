"""Flache Blaetter zum Uebermalen und zurueck.
python3 blaetter.py aus <Ordner>                          -> teile-1..3.png, teile.json
python3 blaetter.py ein <Ordner mit gemalten Bildern> [Anteil 0..1]  -> out/atlas_c.png neu (alte Fassung: out/atlas_c_vor-malerei.png)
Die Teile liegen auf den Blaettern genau wie im Atlas, nur verkleinert; es braucht keine Kamera."""
import sys, json, os, shutil, numpy as np, cv2
from tex import INSEL, N
W, H = 1672, 941; GRUEN = np.array([.155, .20, .10], np.float32)        # Teamstoff zeigt sich beim Malen dunkelgruen (BGR, linear)
PLAN = [[('blattA', 1.12), ('blattB', 1.12)], [('blattC', 1.12), ('dach', 1.32)], [('wand', .62), ('tor', .80), ('banner', .80), ('turm', 1.05), ('rinde', .62), ('stein', .62), ('feld', .62)]]
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055)
def lesen(p='out/atlas_c.png'): C = cv2.imread(p); X = cv2.imread('out/atlas_x.png')[..., 0].astype(np.float32)/255; return C, np.where(X < .475, np.clip(X/.45, 0, 1), 0)
def gefaerbt(C, T): c = lin(C.astype(np.float32)/255); return np.clip(srgb(c*(1-T[..., None])+c*GRUEN*T[..., None])*255+.5, 0, 255).astype(np.uint8)
def legen(teile):
    """Rechtecke nebeneinander, das letzte Paar uebereinander, wenn es nicht passt"""
    q = [(n, round(INSEL[n][2]*k), round(INSEL[n][3]*k)) for n, k in teile]; P = {}; x = 0; i = 0
    while i < len(q):
        n, w, h = q[i]
        if n == 'stein': m, w2, h2 = q[i+1]; P[n] = [x, 60, w, h]; P[m] = [x, 60+h+40, w2, h2]; x += max(w, w2); i += 2
        else: P[n] = [x, (H-h)//2, w, h]; x += w; i += 1
    luft = (W-x)//(len({p[0] for p in P.values()})+1); ordnung = sorted({p[0] for p in P.values()})
    for p in P.values(): p[0] += luft*(ordnung.index(p[0])+1)
    assert luft > 8, (luft, teile); return P
def aus(ziel):
    os.makedirs(ziel, exist_ok=True); C, T = lesen(); B = gefaerbt(C, T); J = {}
    for i, teile in enumerate(PLAN, 1):
        S = np.full((H, W, 3), 128, np.uint8); J[f'teile-{i}'] = legen(teile)
        for n, (x, y, w, h) in J[f'teile-{i}'].items(): a, b, w0, h0, _ = INSEL[n]; S[y:y+h, x:x+w] = cv2.resize(B[b:b+h0, a:a+w0], (w, h), interpolation=cv2.INTER_AREA if w < w0 else cv2.INTER_CUBIC)
        cv2.imwrite(f'{ziel}/teile-{i}.png', S)
    json.dump(J, open(f'{ziel}/teile.json', 'w'), indent=1)
def ein(quelle, anteil=1.):
    if not os.path.exists('out/atlas_c_vor-malerei.png'): shutil.copy('out/atlas_c.png', 'out/atlas_c_vor-malerei.png')
    C, T = lesen('out/atlas_c_vor-malerei.png'); B = gefaerbt(C, T); J = {f'teile-{i}': legen(t) for i, t in enumerate(PLAN, 1)}; neu = C.astype(np.float32)
    for bl, P in J.items():
        p = next((f'{quelle}/{f}' for f in sorted(os.listdir(quelle)) if f.startswith(bl) and f.endswith(('.png', '.jpg', '.webp'))), None)
        if not p: print('kein Bild fuer', bl); continue
        G = cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA)
        for n, (x, y, w, h) in P.items():
            a, b, w0, h0, _ = INSEL[n]; s = np.s_[b:b+h0, a:a+w0]; alt = lin(B[s].astype(np.float32)/255); g = lin(cv2.resize(G[y:y+h, x:x+w], (w0, h0), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255)
            t = T[s][..., None]; c = lin(C[s].astype(np.float32)/255); L = np.array([.1, .6, .3], np.float32); tl = lambda q: q@L
            rest = t[..., 0] < .1; k = tl(alt)[rest].mean()/max(1e-4, tl(g)[rest].mean()); g_ = g*k; print(f'{n}: Helligkeit x{k:.2f}')          # abgestimmte Helligkeit im Spiel bleibt
            m = t[..., 0] > .5; v = (tl(g)/np.maximum(tl(alt), 1e-4)); v = np.clip(v/max(1e-4, v[m].mean()), .4, 2.2) if m.any() else np.ones_like(v)     # Teamstoff: nur Hell und Dunkel uebernehmen
            r = g_*(1-t)+c*v[..., None]*t; neu[s] = np.clip(srgb(c*(1-anteil)+r*anteil)*255, 0, 255)
    cv2.imwrite('out/atlas_c.png', (neu+.5).clip(0, 255).astype(np.uint8))
if __name__ == '__main__': aus(sys.argv[2]) if sys.argv[1] == 'aus' else ein(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.)
