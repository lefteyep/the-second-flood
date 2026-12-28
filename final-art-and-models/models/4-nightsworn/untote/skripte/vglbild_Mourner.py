"""Vergleichsbild fuer Paulo: oben gemaltes Blatt, unten 3D-Modell, gleicher Massstab, ruhiger Grund, Beschriftung englisch. Braucht out/Mourner_blattv/s/h/spiel.png aus pruef.py"""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
B='/root/un/';S=Image.open(B+'blatt/Mourner.png').convert('RGB');W=(440,400,450,440);H=941;o=Image.new('RGB',(sum(W),2*H+120),(116,116,116));d=ImageDraw.Draw(o);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
for i,(v,c) in enumerate((('blattv',228),('blatts',640),('blatth',1050),('kamera',1452))):
    X=sum(W[:i]);w=W[i];a=max(c-w//2,0);o.paste(S.crop((a,0,min(c+w//2,1672),H)),(X+a-(c-w//2),60));im=Image.open(B+f'out/Mourner_{v}.png').convert('RGB').resize((H,H))
    if v=='blatts': im=ImageOps.mirror(im);x0=470+(c-580)-w//2
    elif v=='blatth': x0=470+(c-1029)-w//2
    else: x0=470-w//2
    o.paste(im.crop((x0,0,x0+w,H)),(X,H+120))
for y,t in((10,'Painting'),(H+70,'3D model')): d.text((20,y),t,font=f,fill=(240,240,240))
o.save('/tmp/paulo.jpg',quality=92)
