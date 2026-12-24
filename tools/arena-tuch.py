"""nimmt die Scheibe mit Strahlen von den Tüchern der Arena und setzt eine schlichte Raute hinein. Aufruf: arena-tuch.py <ordner mit team_x.webp und banner.webp>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = sys.argv[1]
def fuell(a, x0, x1, y0, y1, q0, q1):
    "ersetzt y0..y1 durch sauberes Tuch aus q0..q1, gespiegelt aneinandergelegt, mit weichem Rand"
    q = a[q0:q1, x0:x1]; s = np.concatenate([q, q[::-1]] * (1 + (y1 - y0) // (2 * len(q))))[:y1 - y0]; h, w = s.shape[:2]
    m = np.minimum.reduce([np.arange(h)[:, None] * np.ones(w), np.arange(h)[::-1][:, None] * np.ones(w)]) / 14.; m = np.clip(m, 0, 1)[..., None]
    a[y0:y1, x0:x1] = (s * m + a[y0:y1, x0:x1] * (1 - m)).astype(np.uint8); return a
def raute(im, c, r, k, farbe, breit):
    S = 4; M = Image.new('L', (im.width * S, im.height * S), 0); d = ImageDraw.Draw(M); p = lambda f: [((c[0] + x * r * f) * S, (c[1] + y * r * k * f) * S) for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    d.polygon(p(1), fill=255); d.polygon(p(1 - breit), fill=0); d.polygon(p(.42), fill=255); M = M.resize(im.size, Image.LANCZOS); im.paste(farbe, (0, 0), M); return im
for n, kasten, quelle, c, r in (('team_x', (62, 450, 410, 850), (90, 390), (256, 640), 82), ('banner', (24, 232, 90, 430), (440, 590), (128, 262), 46)):
    p = f'{D}/{n}.webp'; im = Image.open(p).convert('RGB'); a = np.array(im); x0, x1, y0, y1 = kasten
    if n == 'team_x': farbe = Image.new('RGB', im.size, tuple(int(v) for v in np.percentile(a[450:830, 90:420].reshape(-1, 3)[a[450:830, 90:420, 1].ravel() > 150], 50, axis=0)))
    else: farbe = im.point(lambda v: int(v * .72)).filter(ImageFilter.GaussianBlur(.6))
    if n == 'banner': a = fuell(a, 0, 256, 172, 322, 545, 630)      # Strahlen über dem Saum
    im = Image.fromarray(fuell(a, x0, x1, y0, y1, *quelle)); im = raute(im, c, r, 1.75, farbe, .16); im.save(p, quality=92, method=6)
