"""python vergleich.py : comparison pictures artwork / old / new (close and at game size)."""
import os
from PIL import Image,ImageDraw,ImageFont
o='/root/w/'; F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
op=lambda p:Image.open(p).convert('RGB')
def lab(im,x,y,t,s=30): d=ImageDraw.Draw(im); b=d.textbbox((x,y),t,font=F(s)); d.rectangle((b[0]-10,b[1]-8,b[2]+10,b[3]+8),fill=(20,20,22)); d.text((x,y),t,font=F(s),fill=(245,240,225))
# close: sheet, old, new, all with the figure at the same height
W=1800; rows=[]
s=op(o+'ref_b2.png'); k=700/868; s=s.resize((int(s.width*k),int(s.height*k)),3); a=Image.new('RGB',(W,s.height),(115,116,117)); a.paste(s,((W-s.width)//2,0)); lab(a,24,20,'Artwork (Modellblatt)'); rows.append(a)
for t,f in (('Alt','meth/Footman_blatt.png'),('Entwurf 2: Stahlfedern','o2/Footman_blatt.png')):
    i=op(o+f).crop((0,120,1600,870)); k=W/1600; i=i.resize((W,int(i.height*k)),3); lab(i,24,20,t); rows.append(i)
m=Image.new('RGB',(W,sum(r.height for r in rows)+20)); y=0
for r in rows: m.paste(r,(0,y)); y+=r.height+10
m.save(o+'vergleich-nah.jpg',quality=90)
# game size: figure = about 12 % of the picture height, same scale everywhere (doubled so it can be judged)
g=op('/mnt/project-files/footmen/bilder/voll/02-spielansicht-nah.jpg').crop((350,520,1000,1010)); H=g.height
def row(f): return op(o+f).crop((390,440,1210,700)).resize((790,250),3)
p=[]
for t,i in (('Artwork (Spielansicht)',g),('Alt',None),('Neu',None)):
    if i is None: i=op(o+('meth' if t=='Alt' else 'o2')+'/Footman_spiel.png').crop((400,205,1050,695))
    i=i.resize((i.width*3//2,i.height*3//2),3); lab(i,18,16,t,28); p.append(i)
m=Image.new('RGB',(sum(i.width for i in p)+20,p[0].height)); x=0
for i in p: m.paste(i,(x,0)); x+=i.width+10
m.save(o+'vergleich-spielgroesse.jpg',quality=90); print(m.size)
# the real browser scenes: artwork cropped to the same share of the picture height
A=op('/mnt/project-files/footmen/bilder/voll/02-spielansicht-nah.jpg').crop((330,560,1150,1240))
p=[('Artwork (Spielansicht)',A),('Bisher im Browser',op(o+'g_alt.jpg').crop((600,300,1082,700))),('Neu, Lichtprobe mit mehr Himmelslicht',op(o+'b_licht2.jpg').crop((600,300,1082,700))),('Neu, Probe-Arena',op(o+'b_arena.jpg').crop((400,392,824,744)))]
m=Image.new('RGB',(1942,1612),(15,15,15))
for k,(t,i) in enumerate(p): i=i.resize((966,801),3); lab(i,18,16,t,28); m.paste(i,(976*(k%2),811*(k//2)))
m.save(o+'vergleich-im-browser.jpg',quality=90)
