"""Blatt oben, Modell unten, gleicher Massstab. Seite: eigene rechte Seite, gespiegelt (auf dem Blatt ist dort die Glockenhand gemalt)."""
import sys
from PIL import Image,ImageOps
B='/root/un/';S=Image.open(B+'blatt/Mourner.png').convert('RGB');o=Image.new('RGB',(1290,1882),(118,)*3)
for i,(v,c,w) in enumerate((('blattv',228,440),('blatts',640,400),('blatth',1050,450))):
    im=Image.open(B+f'out/Mourner_{v}.png').convert('RGB').resize((941,941));m=470
    if v=='blatts': im=ImageOps.mirror(im);x0=470+(c-580)-w//2
    elif v=='blatth': x0=470+(c-1029)-w//2
    else: x0=470-w//2
    X=sum((440,400,450)[:i]);o.paste(S.crop((max(c-w//2,0),0,c+w//2,941)),(X+max(w//2-c,0),0));o.paste(im.crop((x0,0,x0+w,941)),(X,941))
o.save('/tmp/v.jpg',quality=93)
