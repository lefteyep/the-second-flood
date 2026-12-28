"""sheet (left) against model (right): side, front, game camera, same height"""
from PIL import Image, ImageDraw, ImageFont; import numpy as np
D = '/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/'; BG = (112, 112, 112)
def cut(im, m): y, x = np.flatnonzero(m.sum(1) > 3), np.flatnonzero(m.sum(0) > 3); return im.crop((x[0], y[0], x[-1]+1, y[-1]+1))
def sheet(f, boxes):
    im = Image.open(D+f).convert('RGB'); a = np.asarray(im).astype(int); bg = np.median(a[:20], axis=(0, 1)); return [(lambda c, m: cut(Image.composite(c, Image.new('RGB', c.size, BG), Image.fromarray((m*255).astype('uint8'))), m))(im.crop((x, 0, y, im.height)), np.abs(a[:, x:y]-bg).max(2) > 22) for x, y in boxes]
def model(n, k): im = Image.open(f'/root/w/t/{n}_{k}.png').convert('RGBA'); a = np.asarray(im)[..., 3]; o = Image.new('RGB', im.size, BG); o.paste(im, (0, 0), im); return cut(o, a > 30)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); Z = [('Golden wolf', 'wolf', '22-goldwolf-real-2.png', [(5, 650), (652, 925), (1215, 1659)]), ('Muzzled hyena', 'hyaene', '21-hyaene-tier-real.png', [(5, 684), (684, 1010), (1340, 1774)]), ('War mastodon', 'mastodon', '28-kriegsmastodon-real.png', [(5, 795), (800, 1125), (1398, 1907)])]
H = 430; rows = []
for t, n, f, b in Z:
    r = Image.new('RGB', (2700, H+60), BG); d = ImageDraw.Draw(r); d.text((20, 12), t+': picture on the left, 3D model on the right of each pair', font=F, fill=(255, 255, 255)); x = 20
    for s, k in zip(sheet(f, b), ('side', 'front', 'game')):
        for im in (s, model(n, k)): q = min(H/im.height, 520/im.width); im = im.resize((int(im.width*q), int(im.height*q)), 3); r.paste(im, (int(x), 50+(H-im.height)//2)); x += im.width+16
        x += 40
    rows.append(r.crop((0, 0, 2700, H+60))); print(n, x)
o = Image.new('RGB', (2700, sum(r.height for r in rows)), BG); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save('vergleich.jpg', quality=88)
