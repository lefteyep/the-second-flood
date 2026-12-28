"""Schneidet die gemalten Bilder auf reinem Schwarz frei: Gold deckend, Wasser innen deckend und am Rand weich, Gischt durchscheinend.
Aufruf: python3 freistellen.py eingang.png ausgang.png logo|zeichen"""
import sys, numpy as np, cv2
from PIL import Image
src, dst, art = sys.argv[1:4]
rgb = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255
H, W = rgb.shape[:2]; m = rgb.max(2); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
k = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1))
yy, xx = np.mgrid[:H, :W]
klein = (yy > 235) & (yy < 325) & (xx < 1112) if art == 'logo' else np.zeros((H, W), bool)   # Zeile THE SECOND
weich = cv2.GaussianBlur(m, (0, 0), 1.0)

def fuellen(maske, loch):
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - maske, connectivity=4)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < loch: maske[lab == i] = 1
    return maske

form = fuellen(cv2.morphologyEx((weich > .085).astype(np.uint8), cv2.MORPH_CLOSE, k(4)), 9000 if art == 'logo' else 1500)
form = cv2.morphologyEx(form, cv2.MORPH_OPEN, k(5))
# Gold: warm und hell genug, Risse und Schattenkanten dazu
gold = ((r > b * 1.45) & (weich > .10)).astype(np.uint8)
gold = cv2.morphologyEx(gold, cv2.MORPH_OPEN, k(1))
gold = fuellen(cv2.morphologyEx(gold, cv2.MORPH_CLOSE, k(5)), 1500)
gold = cv2.morphologyEx(gold, cv2.MORPH_OPEN, k(5)) & form
gold[klein] = 0
fest = cv2.GaussianBlur(cv2.erode(gold, k(1)).astype(np.float32), (0, 0), 1.0)
# Wasser: je weiter innen, desto deckender
tiefe = cv2.distanceTransform(form, cv2.DIST_L2, 5)
s = np.clip((tiefe - 6) / 24, 0, 1); innen = s * s * (3 - 2 * s)
innen[klein] = 0
hell = cv2.GaussianBlur(m, (0, 0), 9)                             # Russ zwischen der Gischt ausblenden
if art == 'logo':                                             # nur Wellenkamm und die Stelle neben dem D von SECOND
    ort = ((yy < 190) | ((yy < 325) & (xx < 1190))).astype(np.float32)
    ort = cv2.GaussianBlur(ort, (0, 0), 10)
    innen = innen * (1 - ort * (1 - np.clip((hell - .10) / .16, 0, 1)))
schein = np.clip((m - .03) / .42, 0, 1) ** .9
# kleine Zeile: nur die Buchstaben selbst, Augen offen
z = fuellen((weich > .16).astype(np.uint8), 25)
zeile = cv2.GaussianBlur(z.astype(np.float32), (0, 0), .8) * klein
a = np.maximum.reduce([fest, innen, schein, zeile])
decke = np.maximum.reduce([fest, innen, zeile])
frei = np.clip(rgb / np.maximum(a, .03)[..., None], 0, 1)
farbe = rgb * decke[..., None] + frei * (1 - decke[..., None])
dunkel = (innen * (1 - fest))[..., None]                       # schwarze Stellen im Wasser tief gruenblau statt schwarz
farbe = np.maximum(farbe, dunkel * np.array([.02, .075, .08], np.float32))
if art == 'logo':                                             # rechter Bildrand weich
    a *= np.clip((W - 1 - xx) / 10, 0, 1)
Image.fromarray((np.dstack([farbe, a]) * 255 + .5).astype(np.uint8), 'RGBA').save(dst)
