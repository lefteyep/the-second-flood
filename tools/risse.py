# Gemalte Risse und Fugen der Kasernen abschwächen: python3 tools/risse.py <Ordner mit den Originalen> <Zielordner>
# Was auf den Steinfeldern dunkler als SCHWELLE mal seine Umgebung ist, behält nur REST seines Abstands. Nur einmal je Bild anwenden
import sys, io, os
import numpy as np
from PIL import Image, ImageFilter
SCHWELLE, REST = .74, .42
FELDER = {  # x, y, Breite, Höhe: wie BAU in game/js/render/arena/nah.js
 'steelcrown': [(0,0,1024,896),(0,896,640,512),(0,1408,896,448)],
 'greentusk': [(0,0,1024,896),(0,896,640,512),(0,1408,896,448)],
 'nightsworn': [(0,0,1024,768),(1024,0,640,640),(0,768,640,512),(256,1664,768,384)],
 'tideshell': [(0,0,1024,1024),(0,1024,768,512),(0,1536,1024,512)],
 'duenefang': [(0,0,1024,896),(0,896,768,640),(0,1536,1024,512),(1024,0,384,1152)],
 'elfa': [(1184,1408,864,640)],
 'bronzehorn': [(0,2048,2048,1024)] }
def sichern(im, ziel, groesse):   # höchste Güte, die nicht größer wird als das Original
    lo, hi = 40, 95
    while lo < hi:
        q = (lo + hi + 1) // 2; b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=2)
        if b.tell() <= groesse * 1.02: lo = q
        else: hi = q - 1
    im.save(ziel, 'WEBP', quality=lo, method=6); return lo
def mach(v, von, nach):
    c = np.asarray(Image.open(f'{von}/{v}_c.webp').convert('RGB')).copy(); x = np.asarray(Image.open(f'{von}/{v}_x.webp').convert('RGB')).copy(); s = c.shape[0] / x.shape[0]; metall = 0
    for X, Y, W, H in FELDER[v]:
        f = (c[Y:Y+H, X:X+W].astype(np.float32) / 255) ** 2.2; L = f @ np.float32([.2126, .7152, .0722]); r = 4
        k_ = L[::r, ::r]
        u = np.asarray(Image.fromarray((np.pad(k_, 60, mode='edge') ** .5 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30 * s / r)).crop((60, 60, 60 + k_.shape[1], 60 + k_.shape[0])).resize((W, H), Image.BILINEAR), np.float32) ** 2 / 65025
        q = L / np.maximum(u, 1e-4); z = np.where(q < SCHWELLE, SCHWELLE - (SCHWELLE - q) * REST, q); k = np.minimum(z / np.maximum(q, .03), 5)[..., None]
        n = f * k; n = np.where(k > 1.6, n * .75 + .25 * u[..., None] * z[..., None] * (f.mean((0, 1)) / f.mean()), n)   # fast schwarze Stellen haben keine eigene Farbe mehr
        c[Y:Y+H, X:X+W] = np.clip(n, 0, 1) ** (1 / 2.2) * 255 + .5
        if v == 'tideshell':  # Metall in den Fugen des Mauerwerks spiegelt nur Schwarz
            t = int(s); g = x[int(Y/s):int((Y+H)/s), int(X/s):int((X+W)/s), 1]; metall += (g > 60).mean(); np.minimum(g, 40, out=g)
    for n, a in (('c', c), ('x', x) if v == 'tideshell' else (None, None)):
        if n: p = f'{von}/{v}_{n}.webp'; print(v, n, 'Güte', sichern(Image.fromarray(a), f'{nach}/{v}_{n}.webp', os.path.getsize(p)), os.path.getsize(p), os.path.getsize(f'{nach}/{v}_{n}.webp'), metall, flush=True)
if __name__ == '__main__':
    from multiprocessing import Pool
    von, nach = sys.argv[1:3]; assert os.path.realpath(von) != os.path.realpath(nach); os.makedirs(nach, exist_ok=True)
    with Pool(4) as p: p.starmap(mach, [(v, von, nach) for v in FELDER])
