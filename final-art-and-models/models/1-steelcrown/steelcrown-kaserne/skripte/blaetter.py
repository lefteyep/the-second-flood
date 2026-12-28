"""Flache Blaetter zum Uebermalen und zurueck.
python3 blaetter.py aus <Ordner>                          -> teile-1..3.png, teile.json
python3 blaetter.py ein <Ordner mit gemalten Bildern> [Anteil 0..1]  -> out/atlas_c.png neu (alte Fassung: out/atlas_c_vor-malerei.png)
Die Teile liegen auf den Blaettern genau wie im Atlas, nur verkleinert; es braucht keine Kamera."""
import sys, json, os, shutil, numpy as np, cv2
from tex import INSEL, N
W, H = 1672, 941; GRUEN = np.array([1.0, .16, .06], np.float32)        # Teamstoff zeigt sich beim Malen blau (BGR, linear)
PLAN = [[('mauer', 1.0), ('boden', .80)], [('feder', .85), ('feder2', .85), ('banner', .85), ('schindel', 1.0)], [('holz', 1.0), ('bretter', 1.0), ('putz', 1.0), ('segel', 1.0), ('leiste', 1.0)]]
ANGLEICH = {'deck': 'feder', 'deck2': 'feder2', 'eisen': 'leiste'}; STOFF = {'wimpel': ('segel', 0, 0, 512, 330)}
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
        p = next((f'{quelle}/{f}' for f in sorted(os.listdir(quelle)) if f.startswith(bl+'-gemalt') and f.endswith(('.png', '.jpg', '.webp'))), None)
        if not p: print('kein Bild fuer', bl); continue
        G = cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA)
        for n, (x, y, w, h) in P.items():
            a, b, w0, h0, _ = INSEL[n]; s = np.s_[b:b+h0, a:a+w0]; alt = lin(B[s].astype(np.float32)/255); g = lin(cv2.resize(cv2.copyMakeBorder(G[y+2:y+h-2, x+2:x+w-2], 2, 2, 2, 2, cv2.BORDER_REPLICATE), (w0, h0), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255)
            t = T[s][..., None]; c = lin(C[s].astype(np.float32)/255); L = np.array([.1, .6, .3], np.float32); tl = lambda q: q@L
            rest = t[..., 0] < .1; k = tl(alt)[rest].mean()/max(1e-4, tl(g)[rest].mean()); g_ = g*k; print(f'{n}: Helligkeit x{k:.2f}')          # abgestimmte Helligkeit im Spiel bleibt
            m = t[..., 0] > .5; v = (tl(g)/np.maximum(tl(alt), 1e-4)); v = np.clip(v/max(1e-4, v[m].mean()), .4, 2.2) if m.any() else np.ones_like(v)     # Teamstoff: nur Hell und Dunkel uebernehmen
            td = np.maximum(t, cv2.dilate(T[s], np.ones((5, 5), np.uint8))[..., None]*(t < .9)); r = g_*(1-td)+c*(v[..., None]*t+(1-t))*td; neu[s] = np.clip(srgb(c*(1-anteil)+r*anteil)*255, 0, 255)
    # nicht gemalte Teile an die gemalten Nachbarn angleichen: Farbe und Streuung, beim Stoff ruhigere Flecken und die gemalte Webart
    sch = lambda n: np.s_[INSEL[n][1]:INSEL[n][1]+INSEL[n][3], INSEL[n][0]:INSEL[n][0]+INSEL[n][2]]
    for ziel, von in ANGLEICH.items():
        z = neu[sch(ziel)]; q0 = C[sch(von)].astype(np.float32).reshape(-1, 3); q1 = neu[sch(von)].reshape(-1, 3); f = (q1.mean(0)/q0.mean(0))*(z.mean()/q0.mean())/((q1.mean()/q0.mean())*(z.mean()/q0.mean())); neu[sch(ziel)] = np.clip(z*f, 0, 255)
    for ziel, (von, x, y, w, h) in STOFF.items():
        a, b, w0, h0, _ = INSEL[ziel]; u, o, _, _, _ = INSEL[von]; q = neu[o+y:o+y+h, u+x:u+x+w].mean(-1); q = q/cv2.GaussianBlur(q, (0, 0), 14); q = np.pad(q, ((0, max(0, h0-h)), (0, max(0, w0-w))), mode='symmetric')[:h0, :w0]; k = T[b:b+h0, a:a+w0]; z = neu[b:b+h0, a:a+w0]; g = z.mean(-1); m = g[k > .5].mean(); s_ = np.where(k > .5, (m+(g-m)*.45)*q/np.maximum(g, 1), 1)*(g > 60)+(g <= 60); neu[b:b+h0, a:a+w0] = np.clip(z*s_[..., None], 0, 255)
    for n in ('eisen', 'rest'): z = neu[sch(n)]; neu[sch(n)] = z*.45+cv2.GaussianBlur(z, (0, 0), 9)*.55       # gekoerntes Blech am First ruhiger
    cv2.imwrite('out/atlas_c.png', (neu+.5).clip(0, 255).astype(np.uint8))
if __name__ == '__main__': aus(sys.argv[2]) if sys.argv[1] == 'aus' else ein(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.)
