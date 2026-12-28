"""Flache Blaetter zum Uebermalen und zurueck.
python3 blaetter.py aus <Ordner>                          -> teile-1..4.png, teile.json
python3 blaetter.py ein <Ordner mit gemalten Bildern> [Anteil 0..1]  -> out/atlas_c.png neu (alte Fassung: out/atlas_c_vor-malerei.png)
Die Teile liegen auf den Blaettern genau wie im Atlas, nur verkleinert; es braucht keine Kamera."""
import sys, json, os, shutil, numpy as np, cv2
from tex import INSEL, N
W, H = 1672, 941; GRUEN = np.array([.040, .045, .80], np.float32)        # Teamstoff zeigt sich beim Malen rot (BGR, linear)
PLAN = [[('mauer', 1.0), ('stein', .9)], [('platte1', 1.0), ('platte2', 1.0), ('horn', .87)], [('amb', 1.0), ('pfeiler', 1.0)], [('segel', 1.0), ('band', 1.0), ('leiste', 1.0), ('dorn', 1.0)]]
ANGLEICH = {'eisen': 'platte1', 'boden': 'mauer'}; KANTE = ('platte1', 'platte2', 'horn', 'amb', 'pfeiler', 'leiste')      # KANTE: helle, blank geschlagene Kanten der alten Fassung bleiben hell
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4)-.055)
def lesen(p='out/atlas_c.png'): C = cv2.imread(p); X = cv2.imread('out/atlas_x.png')[..., 0].astype(np.float32)/255; return C, np.where(X < .475, np.clip(X/.45, 0, 1), 0)
def gefaerbt(C, T): c = lin(C.astype(np.float32)/255); return np.clip(srgb(c*(1-T[..., None])+c*GRUEN*T[..., None])*255+.5, 0, 255).astype(np.uint8)
def legen(teile):
    """Rechtecke nebeneinander, das letzte Paar uebereinander, wenn es nicht passt"""
    q = [(n, round(INSEL[n][2]*k), round(INSEL[n][3]*k)) for n, k in teile]; P = {}; x = 0; i = 0
    while i < len(q):
        n, w, h = q[i]
        if n == 'nie': m, w2, h2 = q[i+1]; P[n] = [x, 60, w, h]; P[m] = [x, 60+h+40, w2, h2]; x += max(w, w2); i += 2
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
        p = next((f'{quelle}/{f}' for f in sorted(os.listdir(quelle)) if f.startswith(bl+'-gemalt') and f.endswith(('.png', '.jpg', '.webp'))), None)
        if not p: print('kein Bild fuer', bl); continue
        G = cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA)
        for n, (x, y, w, h) in P.items():
            a, b, w0, h0, _ = INSEL[n]; s = np.s_[b:b+h0, a:a+w0]; alt = lin(B[s].astype(np.float32)/255); g = lin(cv2.resize(cv2.copyMakeBorder(G[y+2:y+h-2, x+2:x+w-2], 2, 2, 2, 2, cv2.BORDER_REPLICATE), (w0, h0), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255)
            t = T[s][..., None]; c = lin(C[s].astype(np.float32)/255); L = np.array([.1, .6, .3], np.float32); tl = lambda q: q@L
            rest = t[..., 0] < .1; k = tl(alt)[rest].mean()/max(1e-4, tl(g)[rest].mean()) if rest.any() else 1.; g_ = g*k; print(f'{n}: Helligkeit x{k:.2f}')          # abgestimmte Helligkeit im Spiel bleibt
            m = t[..., 0] > .5; v = (tl(g)/np.maximum(tl(alt), 1e-4)); v = np.clip(v/max(1e-4, v[m].mean()), .4, 2.2) if m.any() else np.ones_like(v)     # Teamstoff: nur Hell und Dunkel uebernehmen
            if m.any(): gr = cv2.GaussianBlur(v, (0, 0), 24); v = v/gr**.6                                                       # grosse Schmutzflecken im Teamstoff schwaecher
            if n in KANTE:
                la, lg = tl(alt), tl(g_); hell = np.clip((la/np.maximum(np.median(la), 1e-4)-3)/3, 0, 1)*np.clip(la/np.maximum(lg, 1e-4)-1, 0, 1); hell = cv2.GaussianBlur(hell.astype(np.float32), (0, 0), 1)[..., None]
                g_ = g_*(1-hell)+(alt*.75+g_*la[..., None]/np.maximum(lg, 1e-3)[..., None].clip(lg.mean()*.3)*.25)*hell
            td = np.maximum(t, cv2.dilate(T[s], np.ones((5, 5), np.uint8))[..., None]*(t < .9)); r = g_*(1-td)+c*(v[..., None]*t+(1-t))*td; neu[s] = np.clip(srgb(c*(1-anteil)+r*anteil)*255, 0, 255)
    # nicht gemalte Teile im Farbton an die gemalten Nachbarn angleichen, Helligkeit bleibt
    sch = lambda n: np.s_[INSEL[n][1]:INSEL[n][1]+INSEL[n][3], INSEL[n][0]:INSEL[n][0]+INSEL[n][2]]
    for ziel, von in ANGLEICH.items():
        q0 = C[sch(von)].reshape(-1, 3).astype(np.float32).mean(0); q1 = neu[sch(von)].reshape(-1, 3).mean(0); neu[sch(ziel)] = np.clip(neu[sch(ziel)]*(q1/q0)/(q1.mean()/q0.mean()), 0, 255)
    cv2.imwrite('out/atlas_c.png', (neu+.5).clip(0, 255).astype(np.uint8))
if __name__ == '__main__': aus(sys.argv[2]) if sys.argv[1] == 'aus' else ein(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.)
