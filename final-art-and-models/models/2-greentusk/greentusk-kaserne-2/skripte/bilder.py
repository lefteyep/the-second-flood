"""Vergleich mit dem Blatt und Uebersicht im Spiel (nach rend.py fein: out/f1, f2, f3a, f3b)"""
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); HIER = '/root/g4/'
def schrift(im, L):
    p = Image.fromarray(im[..., ::-1]); d = ImageDraw.Draw(p)
    for x, y, t in L: d.text((x, y), t, font=F, fill=(240, 238, 232), stroke_width=2, stroke_fill=(30, 30, 30))
    return np.array(p)[..., ::-1]
if __name__ == '__main__':
    a, b, f1, f2 = [cv2.imread(HIER+f'out/{n}.png') for n in ('f3a', 'f3b', 'f1', 'f2')]; w = a.shape[1]//3; t = [f1, f2, a[:, :w], a[:, w:2*w], a[:, 2*w:], b]; W = 1950; t = [cv2.resize(x, (W//3, round(x.shape[0]*W/3/x.shape[1])), interpolation=cv2.INTER_AREA) for x in t]; h = t[0].shape[0]; g = np.concatenate([np.concatenate(t[:3], 1), np.concatenate(t[3:], 1)]); z = np.full((56, W, 3), 60, np.uint8)
    cv2.imwrite(HIER+'out/modell.jpg', schrift(np.concatenate([z, g]), [(20, 12, '3D MODEL (no new painting to compare with yet), with your orc warrior at the gate'), (20, 70, 'Stage 1'), (W//3+20, 70, 'Stage 2'), (2*W//3+20, 70, 'Stage 3'), (20, h+70, 'Stage 3, front'), (W//3+20, h+70, 'Stage 3, back'), (2*W//3+20, h+70, 'Destroyed')]), [1, 91])
    g = [cv2.imread(HIER+f'test/aus/kas-{k}.jpg')[0:760, 170:930] for k in ('1-1-34', '1-2-34', '1-3-34', '1-ruin-34')]; g = np.concatenate([np.concatenate(g[:2], 1), np.concatenate(g[2:], 1)])
    cv2.imwrite(HIER+'out/im-spiel.jpg', schrift(g, [(16, 12, '3D MODEL in the game: stage 1'), (776, 12, 'Stage 2'), (16, 772, 'Stage 3'), (776, 772, 'Destroyed')]), [1, 92])
