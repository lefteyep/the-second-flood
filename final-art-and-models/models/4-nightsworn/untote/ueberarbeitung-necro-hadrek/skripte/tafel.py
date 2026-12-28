"""python skripte/tafel.py <Figur> <Spielname> : Uebersicht Gemaelde / vorher / nachher und Spielkamera vorher / nachher"""
import sys;from PIL import Image,ImageDraw,ImageFont
n,g=sys.argv[1:3];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34);A=Image.open(f'out/{n}_vor.jpg');N=Image.open(f'out/{n}_paulo.jpg');print(A.size,N.size);bg=N.getpixel((4,300))
o=Image.new('RGB',(1700,2490),bg);o.paste(N.crop((0,0,1700,830)),(0,0));o.paste(A.crop((0,830,1700,1660)),(0,830));o.paste(N.crop((0,830,1700,1660)),(0,1660));d=ImageDraw.Draw(o)
for y,t in((0,'Gemälde'),(830,'Vorher'),(1660,'Jetzt')): d.rectangle((0,y+10,330,y+75),fill=bg);d.text((30,y+22),t,font=F,fill=(245,245,245))
o.save(f'out/{n}_vergleich.jpg',quality=92)
a,b=(Image.open(f'/tmp/schau/{k}/{g}_bild.jpg') for k in('alt','neu'));a,b=(i.crop((0,60,1280,600)) for i in(a,b));o=Image.new('RGB',(1280,1090));o.paste(a,(0,0));o.paste(b,(0,550));d=ImageDraw.Draw(o)
for y,t in((0,'Vorher'),(550,'Jetzt')): d.text((22,y+16),t,font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
o.save(f'out/{n}_spielkamera.jpg',quality=92)
