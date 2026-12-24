# python3 tools/ersatzfahnen.py: Fahnen für Bronzehorn (Stufenwinkel vom Umhang) und Dunefang (gekreuzte Stoßzähne) auf dem Tuch der Menschenfahne. R = Tuch, G = Zeichen, Alpha = Schnitt.
import numpy as np, os; from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/assets/buildings/'); B = np.asarray(Image.open(D + 'Human_flags.webp').convert('RGBA')); H, W = B.shape[:2]; K = 4
def zeichen(d, art, cx, cy, s):
    p = lambda l: [(int((cx + x * s) * K), int((cy + y * s) * K)) for x, y in l]
    if art == 'Bronzehorn':
        for y in (-.62, -.1, .42): d.line(p([(-.72, y + .42), (0, y - .06), (.72, y + .42)]), fill=255, width=int(.2 * s * K), joint='curve')
    else:
        for m in (-1, 1):
            t = np.linspace(0, 1, 30); x = (-.75 + 1.5 * t - .35 * np.sin(np.pi * t)) * m; y = .75 - 1.5 * t + .12 * np.sin(np.pi * t); w = .16 * (1 - t) ** .8 + .012; dx, dy = np.gradient(x), np.gradient(y); l = np.hypot(dx, dy); nx, ny = -dy / l * w, dx / l * w
            d.polygon(p(list(zip(x + nx, y + ny)) + list(zip(x - nx, y - ny))[::-1]), fill=255); q = 5; d.line(p([(x[q] + nx[q] * 1.4, y[q] + ny[q] * 1.4), (x[q] - nx[q] * 1.4, y[q] - ny[q] * 1.4)]), fill=0, width=int(.05 * s * K))
for art in ('Bronzehorn', 'Dunefang'):
    g = Image.new('L', (W * K, H * K)); d = ImageDraw.Draw(g)
    for x in (12, W // 3 - 14): d.line([(x * K, 0), (x * K, 396 * K)], fill=255, width=5 * K)
    for cx, cy, s in ((W / 6, 150, 78), (W * .54, 126, 72), (W * .5, 380, 90)): zeichen(d, art, cx, cy, s)
    g = np.asarray(g.resize((W, H), Image.LANCZOS)).astype(float); n = np.asarray(Image.fromarray(np.random.default_rng(3).integers(0, 255, (H // 6, W // 6), np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))).astype(float); g *= np.clip((n - 60) / 40, 0, 1)
    o = B.copy(); r = B[..., 0].astype(float); alt = np.asarray(Image.fromarray((B[..., 1] > 40).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7))) > 0; weich = np.asarray(Image.fromarray(B[..., 0]).filter(ImageFilter.MedianFilter(41))).astype(float); r[alt] = weich[alt]
    o[..., 0] = r; o[..., 1] = g; Image.fromarray(o).save(D + art + '_flags.webp', quality=90, exact=True)
