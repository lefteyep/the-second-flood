"""Vergleich mit dem Blatt und Uebersicht im Spiel (nach rend.py fein: out/f1, f2, f3a, f3b)"""
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); HIER = '/root/d/'
def schrift(im, L):
    p = Image.fromarray(im[..., ::-1]); d = ImageDraw.Draw(p)
    for x, y, t in L: d.text((x, y), t, font=F, fill=(240, 238, 232), stroke_width=2, stroke_fill=(30, 30, 30))
    return np.array(p)[..., ::-1]
if __name__ == '__main__':
    s = cv2.imread('/mnt/project-files/footmen/bilder/v4/dune/paulo/entwuerfe/29-kaserne-real-2.png'); W = 1800; s = cv2.resize(s, (W, round(s.shape[0]*W/s.shape[1])), interpolation=3)
    a, b, f1, f2 = [cv2.imread(HIER+f'out/{n}.png') for n in ('f3a', 'f3b', 'f1', 'f2')]; h = a.shape[0]; w = a.shape[1]//3; t = [f1, f2, a[:, :w], a[:, w:2*w], a[:, 2*w:], b]; t = [cv2.resize(x, (W//3, round(h*W/3/w)), interpolation=cv2.INTER_AREA) for x in t]; g = np.concatenate([np.concatenate(t[:3], 1), np.concatenate(t[3:], 1)]); z = np.full((56, W, 3), 60, np.uint8)
    cv2.imwrite(HIER+'out/vergleich.jpg', schrift(np.concatenate([z, s, z, g]), [(20, 12, 'SHEET (the painting)'), (20, 56+s.shape[0]+12, '3D MODEL (what I built), with a hyena warrior at the gate')]), [1, 91])
    g = [cv2.imread(HIER+f'test/aus/kas-{k}.jpg')[0:760, 170:930] for k in ('0-1-34', '0-2-34', '0-3-34', '3-ruin-34')]; g = np.concatenate([np.concatenate(g[:2], 1), np.concatenate(g[2:], 1)])
    cv2.imwrite(HIER+'out/im-spiel.jpg', schrift(g, [(16, 12, '3D MODEL in the game: stage 1'), (776, 12, 'Stage 2'), (16, 772, 'Stage 3'), (776, 772, 'Destroyed')]), [1, 92])
