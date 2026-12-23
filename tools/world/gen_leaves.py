# Blattkarten-Atlas 1024 (2x2): Laub | Tanne / Busch | Grasbueschel. Gemalt aus einzelnen Blaettern, hinten dunkel, vorne hell.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S = 3; T = 512; W = T * S; r = np.random.default_rng(5)
def c8(c, a=255): return tuple(int(max(0, min(255, v))) for v in c) + (a,)
def leaf(d, x, y, an, L, w, c):
    t = np.linspace(0, 1, 9); wd = np.sin(np.pi * t ** .8) * w; bend = (r.random() - .5) * .5 * L; ax, ay = np.cos(an), np.sin(an); nx, ny = -ay, ax; cx = x + ax * t * L + nx * bend * t * t; cy = y + ay * t * L + ny * bend * t * t
    up = [(a + nx * b, e + ny * b) for a, e, b in zip(cx, cy, wd)]; dn = [(a - nx * b, e - ny * b) for a, e, b in zip(cx, cy, wd)]; mid = list(zip(cx, cy)); side = .84 if ny < 0 else 1.12
    d.polygon(up + mid[::-1], fill=c8(c * side)); d.polygon(dn + mid[::-1], fill=c8(c * (1.96 - side))); d.line(mid, fill=c8(c * 1.28), width=max(1, int(w * .16)))
def sprig(n, L, rad, w, cols, twig):
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = W / 2
    for k in range(9): a = k / 9 * 6.283 + r.random() * .5; d.line([(C, C), (C + np.cos(a) * rad * .8, C + np.sin(a) * rad * .8)], fill=c8(twig), width=int(6 * S / 2))
    for k in range(n):
        q = k / n; a = r.random() * 6.283; R = rad * np.sqrt(r.random()) * (1 - .25 * q); x, y = C + np.cos(a) * R, C + np.sin(a) * R; an = a + r.normal() * .7; l = L * (.7 + .5 * r.random()); c = cols[0] * (1 - q) + cols[1] * q; c = c * (.85 + .3 * r.random()) + r.normal(size=3) * 4; leaf(d, x, y, an, l, w * l / L, c)
    return im
def fir():
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = W / 2     # Zweig waechst nach oben im Bild (Wurzel unten)
    for ps in range(2):
        for side in (-1, 1):
            for k in range(9):
                t = (k + r.random() * .5) / 9; y0 = W * (.98 - .92 * t); L = W * (.46 * (1 - t) ** .75 + .05); an = -np.pi / 2 + side * (1.05 - .35 * t + r.normal() * .06); x1, y1 = C + np.cos(an) * L, y0 + np.sin(an) * L
                if ps == 0: d.line([(C, y0), (x1, y1)], fill=(58, 46, 32, 255), width=5)
                m = int(L / 9)
                for j in range(m):
                    u = (j + .5) / m; px, py = C + (x1 - C) * u, y0 + (y1 - y0) * u
                    for s2 in (-1, 1):
                        aa = an + s2 * (.75 + r.normal() * .16); l = W * .060 * (1.15 - .6 * u); g = (.52 + .30 * ps + .30 * u) * (.85 + .3 * r.random()); d.line([(px, py), (px + np.cos(aa) * l, py + np.sin(aa) * l)], fill=c8(np.array([76, 90, 60]) * g * 1.15), width=6)
    return im
def tuft():
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(120):
        q = k / 120; x = W * (.5 + r.normal() * .10); L = W * (.45 + .48 * r.random()) * (1 - .3 * q); an = -np.pi / 2 + (x / W - .5) * 2.2 + r.normal() * .28; b = r.normal() * .5; w = 7 + 8 * r.random(); t = np.linspace(0, 1, 9); cx = x + np.cos(an) * L * t + b * L * .35 * t * t; cy = W * .995 + np.sin(an) * L * t + np.abs(b) * L * .15 * t * t
        ww = w * (1 - t) ** .7; c = np.array([70, 74, 40]) * (1 - q) + np.array([124, 122, 72]) * q; c *= .85 + .3 * r.random()
        if r.random() < .2: c = np.array([142, 124, 82]) * (.7 + .3 * q)
        for j in range(8): d.polygon([(cx[j] - ww[j], cy[j]), (cx[j] + ww[j], cy[j]), (cx[j + 1] + ww[j + 1], cy[j + 1]), (cx[j + 1] - ww[j + 1], cy[j + 1])], fill=c8(c * (.55 + .6 * t[j])))
    return im
A = [sprig(520, W * .100, W * .39, W * .024, (np.array([30, 40, 22.]), np.array([94, 110, 54.])), np.array([60, 48, 34])), fir(), sprig(560, W * .078, W * .41, W * .020, (np.array([34, 42, 24.]), np.array([96, 106, 58.])), np.array([60, 48, 34])), tuft()]
out = Image.new('RGBA', (1024, 1024))
for k, im in enumerate(A):
    im = im.resize((T, T), Image.LANCZOS); a = np.asarray(im).astype(float)       # Farbe in durchsichtige Raender ausdehnen
    rgb, al = a[..., :3], a[..., 3:] / 255; acc, wt = rgb * al, al.copy()
    for s in (2, 6, 20, 60):
        from scipy.ndimage import gaussian_filter as g
        b = g(rgb * al, (s, s, 0)); w = g(al, (s, s, 0)); f = np.clip(1 - wt * 50, 0, 1); acc = acc + f * b; wt = wt + f * w
    rgb = np.where(al > .5, rgb, acc / np.maximum(wt, 1e-5)); out.paste(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al[..., 0] * 255]).astype(np.uint8), 'RGBA'), ((k % 2) * T, (k // 2) * T))
out.save('/root/fw/game/assets/world/leaves.webp', quality=84, method=6, exact=True)
bg = Image.new('RGBA', out.size, (90, 90, 90, 255)); bg.alpha_composite(out); bg.convert('RGB').save('/root/fw/shots/world/leaves.jpg')
