"""vergleich.py eber|bestie OUT.jpg : painting beside 3D model, side on top, front and back below, labelled"""
import sys, subprocess, numpy as np; from PIL import Image, ImageDraw, ImageFont
n, out = sys.argv[1:3]; B = dict(eber=[('side', '5 10 700 870'), ('front', '703 10 1120 870'), ('back', '1130 10 1530 870')], bestie=[('side', '5 160 735 780'), ('front', '736 160 1072 780'), ('back', '1098 160 1440 780')])[n]; P = []
for v, b in B: subprocess.run(['python3', 'neben.py', n, v, *b.split()], check=True, capture_output=True); P.append(Image.open('/tmp/n.jpg').convert('RGB'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34); W = 2600
def lab(im, w):
    h = int(im.height*w/im.width); im = im.resize((w, h), 3); d = ImageDraw.Draw(im); 
    for x, t in ((16, 'Painting'), (w//2+16, '3D model')): b = d.textbbox((x, 12), t, font=F); d.rectangle((b[0]-8, b[1]-6, b[2]+8, b[3]+8), fill=(25, 25, 28)); d.text((x, 12), t, font=F, fill=(245, 240, 230))
    return im
a = lab(P[0], W); r1, r2 = [p.width/p.height for p in P[1:]]; w1 = int((W-10)*r1/(r1+r2)); f, b = lab(P[1], w1), lab(P[2], W-10-w1); t = Image.new('RGB', (W, a.height+10+max(f.height, b.height)), (25, 25, 28)); t.paste(a, (0, 0)); t.paste(f, (0, a.height+10)); t.paste(b, (w1+10, a.height+10)); t.save(out, quality=90); print(t.size)
