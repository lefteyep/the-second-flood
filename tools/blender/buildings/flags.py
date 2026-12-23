"""Fahnentuch je Volk: game/assets/buildings/<Volk>_flags.webp (768x512) und index.json.
Linke Zelle 256x512 = Banner/Hängefahne (oben fest), rechts oben 512x256 = Wimpel (links fest), rechts unten 256x256 = Wappen allein.
Kanäle: R Helligkeit des Stoffs, G Wappen/Borte (Farbe steht in index.json 'emblem'), B frei, A Umriss mit ausgefransten Rändern."""
import os, sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import fbm
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../game/assets/buildings')); K = 4
def poly(d, pts, c, s, f=255): d.polygon([(c[0] + x * s, c[1] + y * s) for x, y in pts], fill=f)
def bez(p, n=14): p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]; return [tuple(q) for q in ((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2])]
def falcon(d, c, s):
    """Falke mit ausgebreiteten Schwingen, Einheitsgröße -1..1"""
    for m in (-1, 1):
        M = lambda P: [(m * x, y) for x, y in P]
        for i in range(7):                                                      # Schwungfedern
            t = i / 6; a = np.radians(66 - 92 * t); L = 1.02 - .42 * t; x0, y0 = .16 + .26 * (1 - t), -.18 - .13 * (1 - t) + .20 * t; dx, dy = np.cos(a), -np.sin(a); nx, ny = -dy, dx; w = .085
            tip = (x0 + dx * L * .74 + .02, y0 + dy * L * .74); poly(d, M([(x0 - nx * w, y0 - ny * w), (x0 + dx * L * .45 - nx * w, y0 + dy * L * .45 - ny * w), tip, (x0 + dx * L * .5 + nx * w * .7, y0 + dy * L * .5 + ny * w * .7), (x0 + nx * w, y0 + ny * w)]), c, s)
        poly(d, M([(0, -.22)] + bez([(.08, -.26), (.34, -.44), (.62, -.62)]) + bez([(.55, -.38), (.42, -.12), (.10, .16)]) + [(0, .1)]), c, s)
    poly(d, bez([(0, -.40), (.20, -.10), (.05, .42)]) + bez([(-.05, .42), (-.20, -.10), (0, -.40)]), c, s)
    for x in (-.17, 0, .17): poly(d, [(x * .25 - .05, .34), (x * .25 + .05, .34), (x * 1.25 + .055, .80 - abs(x) * .5), (x * 1.2, .88 - abs(x) * .5), (x * 1.25 - .055, .80 - abs(x) * .5)], c, s)
    poly(d, bez([(-.09, -.30), (-.12, -.58), (.04, -.60)]) + bez([(.04, -.60), (.17, -.58), (.27, -.42)]) + [(.15, -.47), (.10, -.30)], c, s)
def tusks(d, c, s):
    """Zwei gekreuzte Hauer über gebrochenem Reif"""
    for m in (-1, 1):
        o = bez([(-.62, .62), (.38, .52), (.66, -.78)], 24); i = bez([(.66, -.78), (.16, .18), (-.72, .30)], 24); poly(d, [(m * x, y) for x, y in o + i], c, s)
        for t in (.12, .24): x, y = -.60 + t * 1.2, .52 - t * .25; poly(d, [(m * (x - .03), y - .3), (m * (x + .03), y - .3), (m * (x + .07), y + .3), (m * (x + .01), y + .3)], c, s, 0)
    for a in range(5): t = np.radians(-150 + a * 30); x, y = np.cos(t), np.sin(t); poly(d, [(x * .50 - y * .1, y * .50 - .10 + x * .1), (x * .86, y * .86 - .10), (x * .50 + y * .1, y * .50 - .10 - x * .1)], c, s) if a in (1, 2, 3) else None
def moth(d, c, s):
    """Motte mit offenen Flügeln über einem Kupferblatt"""
    s = s * .86
    poly(d, bez([(0, -.10), (.44, .30), (0, .98)]) + bez([(0, .98), (-.44, .30), (0, -.10)]), c, s)                              # Blatt hinten
    for m in (-1, 1):
        M = lambda P: [(m * x, y) for x, y in P]
        gap = M([(0, -.16)] + bez([(.10, -.42), (.50, -1.02), (1.06, -.92)]) + bez([(1.12, -.60), (.98, -.16), (.80, .10)]) + bez([(.84, .40), (.56, .66), (.30, .50)]) + [(0, .30)]); poly(d, gap, c, s, 0)
        poly(d, M([(.07, -.14)] + bez([(.16, -.40), (.52, -.92), (1.0, -.84)]) + [(.95, -.62), (1.0, -.50), (.90, -.34), (.92, -.20), (.78, -.06)] + bez([(.62, .02), (.30, .02), (.07, -.02)])), c, s)
        poly(d, M([(.07, .05)] + bez([(.30, .08), (.55, .08), (.73, .06)]) + [(.76, .20), (.68, .28), (.68, .40), (.56, .44), (.50, .56)] + bez([(.40, .58), (.20, .44), (.07, .22)])), c, s)
        for x, y, r in ((.62, -.46, .15), (.44, .27, .10)): poly(d, M([(x + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 6.28, 22)]), c, s, 0); poly(d, M([(x + r * .5 * np.cos(a), y + r * .5 * np.sin(a)) for a in np.linspace(0, 6.28, 16)]), c, s)
        for a, b in (((.12, -.12), (.88, -.76)), ((.12, -.08), (.86, -.27))): n = np.array([b[1] - a[1], a[0] - b[0]]) * .018; poly(d, M([(a[0] - n[0], a[1] - n[1]), b, (a[0] + n[0], a[1] + n[1])]), c, s, 0)
        poly(d, M(bez([(.02, -.34), (.10, -.70), (.36, -.98)]) + bez([(.31, -1.0), (.05, -.74), (-.02, -.36)])), c, s)      # Fühler
        for t in (.45, .65, .85): x, y = .02 + .34 * t * t + .05 * t, -.34 - .64 * t; poly(d, M([(x, y), (x + .13, y - .02), (x + .03, y + .06)]), c, s)
    poly(d, bez([(0, -.42), (.12, -.05), (0, .52)]) + bez([(0, .52), (-.12, -.05), (0, -.42)]), c, s)
RACES = {'Human': dict(emblem=falcon, color=[.88, .88, .84], ragged=.35, trim=True, rubble=[.42, .37, .30]), 'Orc': dict(emblem=tusks, color=[.80, .73, .56], ragged=1., trim=False, rubble=[.115, .075, .05]), 'Elf': dict(emblem=moth, color=[.90, .84, .70], ragged=.5, trim=True, rubble=[.20, .115, .06])}
def edge_noise(n, seed, amp): q = np.stack([np.arange(n) / 60. / K, np.full(n, seed * 3.1), np.zeros(n)], 1); return (fbm(q, .35, seed % 6) * .6 + fbm(q, .09, (seed + 2) % 6) * .4) * amp
def build(race, emblem, color, ragged, trim, **_):
    W, H = 768 * K, 512 * K; A, G = [Image.new('L', (W, H), 0) for _ in range(2)]; a, g = ImageDraw.Draw(A), ImageDraw.Draw(G); rng = np.random.default_rng(len(race) * 7 + ord(race[0])); r = np.random.default_rng(3 + ord(race[0]))
    w, h = 256 * K, 512 * K; m = 10 * K                                         # --- Banner
    if trim: out = [(m, 0), (w - m, 0), (w - m, h * .80), (w / 2, h * .985), (m, h * .80)]
    else:
        xs = np.sort(np.r_[0, 1, np.linspace(.07, .93, 10) + r.uniform(-.03, .03, 10)]); ys = [.60 + .36 * r.random() * (1 if i % 2 else .45) + .06 * (abs(x - .4) < .2) for i, x in enumerate(xs)]; out = [(m, 0)] + [(w * (.25 * t + .06), h * .045 * np.sin(t * np.pi / 1.)) for t in ()] + [(w - m, 0)] + [(m + (w - 2 * m) * x, h * y) for x, y in zip(xs[::-1], ys[::-1])]
    a.polygon(out, fill=255)
    if not trim:
        for _ in range(4): x, y, q = r.uniform(.2, .8) * w, r.uniform(.42, .62) * h, r.uniform(5, 13) * K; a.polygon([(x + np.cos(t) * q * r.uniform(.4, 1), y + np.sin(t) * q * r.uniform(.8, 2.2)) for t in np.linspace(0, 6.28, 9)[:-1]], fill=0)
    emblem(g, (w / 2, h * (.33 if trim else .30)), w * (.36 if trim else .36))
    if trim:
        for k, t in ((20, 5), (30, 2)): k *= K; g.line([(m + k, k * .5), (m + k, h * .80 - k * .25), (w / 2, h * .985 - k * 1.25), (w - m - k, h * .80 - k * .25), (w - m - k, k * .5)], fill=255, width=t * K, joint='curve')
        g.line([(w * .30, h * .66), (w / 2, h * .76), (w * .70, h * .66)], fill=255, width=6 * K); g.line([(w * .36, h * .62), (w / 2, h * .70), (w * .64, h * .62)], fill=255, width=4 * K)
    x0, pw, ph = 256 * K, 512 * K, 256 * K                                      # --- Wimpel
    if trim: a.polygon([(x0, 0), (x0 + pw * .55, ph * .06), (x0 + pw * .97, ph * .10), (x0 + pw * .70, ph * .5), (x0 + pw * .97, ph * .90), (x0 + pw * .55, ph * .94), (x0, ph)], fill=255)
    else: a.polygon([(x0, 0), (x0 + pw * .5, ph * .1), (x0 + pw * .95, ph * .2), (x0 + pw * .7, ph * .34), (x0 + pw * .88, ph * .5), (x0 + pw * .62, ph * .6), (x0 + pw * .8, ph * .78), (x0 + pw * .4, ph * .9), (x0, ph)], fill=255)
    emblem(g, (x0 + pw * .30, ph * .53), ph * .40)
    if trim: g.line([(x0, ph * .10), (x0 + pw * .55, ph * .145), (x0 + pw * .86, ph * .175)], fill=255, width=4 * K); g.line([(x0, ph * .90), (x0 + pw * .55, ph * .855), (x0 + pw * .86, ph * .825)], fill=255, width=4 * K)
    emblem(g, (x0 + 128 * K, 384 * K), 112 * K); a.rectangle([x0, 256 * K, x0 + 256 * K, H], fill=255)
    # Ränder ausfransen, Gewebe, Schmutz
    yy, xx = np.mgrid[0:H, 0:W]; P = np.stack([xx / 300. / K * 4, yy / 300. / K * 4, 0 * xx + ord(race[0])], -1).astype(np.float32); n1 = fbm(P, .16, 1); n2 = fbm(P, .9, 2); n3 = fbm(P * [6, .6, 1], .5, 3)
    al = np.asarray(A.filter(ImageFilter.GaussianBlur(3.2 * K)), np.float32) / 255; al = np.clip((al - .5 + (.13 * n1 + .16 * np.maximum(n3, 0)) * ragged * (al < .97)) * 9 + .5, 0, 1); al[:3 * K] = np.maximum(al[:3 * K], np.asarray(A)[:3 * K] / 255.)
    gg = np.asarray(G, np.float32) / 255 * np.clip(.98 - .9 * np.clip((n1 * .7 + n2 * .7 - .42) * 2.4, 0, 1) * (.35 + .65 * ragged), 0, 1); weave = .03 * np.sin(xx * np.pi / K / 1.5) * np.sin(yy * np.pi / K / 1.5); low = np.clip((yy / K / 512. - .45) * 1.6, 0, 1) * (xx < 256 * K); sh = .72 + .08 * n1 + .10 * n2 + weave - .24 * low * (.6 + .5 * n2) - .20 * np.clip(1 - np.asarray(A.filter(ImageFilter.GaussianBlur(12 * K)), np.float32) / 255 * 1.05, 0, .5) * 2
    im = np.dstack([sh, gg, .5 + .5 * n2, al]); im = im.reshape(512, K, 768, K, 4).mean((1, 3)); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8), 'RGBA').save(f'{OUT}/{race}_flags.webp', quality=88, method=6, exact=True)
def index():
    """index.json: welche Völker es gibt. buildings.js lädt nur, was hier steht."""
    f = f'{OUT}/index.json'; r = {}
    for n in sorted(os.listdir(OUT)):
        if n.endswith('.glb'): q, s = n[:-4].rsplit('_', 1); r.setdefault(q, dict(stages=[]))['stages'].append(s)
    for q, v in r.items(): v['flags'] = os.path.exists(f'{OUT}/{q}_flags.webp'); k = RACES.get(q, RACES['Human']); v['emblem'] = k['color']; v['rubble'] = k['rubble']
    json.dump(r, open(f, 'w'), indent=1); print(f, list(r))
if __name__ == '__main__':
    for k, v in RACES.items(): build(k, **v)
    index()
