# Macht aus den Ansichten von tools/karte.mjs die Bilder der kleinen Karte: Brücke heraus (die zeichnet das Spiel drehend darüber), ruhiger und dunkler
import os, sys
import numpy as np
from PIL import Image, ImageFilter
S = 1024; y, x = np.mgrid[0:S, 0:S] - 512.; r = np.hypot(x, y); d = np.minimum(abs(x - y), abs(x + y)) / 2**.5
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game/assets/ui')
for n in sys.argv[1:] or ('Human', 'Orc', 'Elf', 'Undead', 'Tideshell', 'Bronzehorn', 'Dunefang'):
    out = n.lower()
    im = Image.open(f'/tmp/karte-{n}.png').convert('RGB'); a = np.asarray(im).astype(np.float32); q = np.asarray(im.rotate(45, Image.BICUBIC)).astype(np.float32)
    m = ((d < 46) & (r > 96) & (r < 236)).astype(np.uint8) * 255; m = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., None] / 255
    a = a * (1 - m) + q * m; k = np.clip((286 - r) / 30, 0, 1)[..., None]                  # Schlucht
    l = a.mean(2, keepdims=True); aussen = (l + (a - l) * .7) * .8; innen = (l + (a - l) * .5) * .42 * np.array([.92, 1., 1.08], np.float32) + np.array([5, 9, 13], np.float32)
    Image.fromarray(np.clip(aussen * (1 - k) + innen * k, 0, 255).astype(np.uint8)).save(f'{ZIEL}/karte-{out}.webp', quality=88, method=6)
