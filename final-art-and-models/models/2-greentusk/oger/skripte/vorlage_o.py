"""vorlage_o.py out.jpg : painting above, 3D model below, labelled, same scale"""
import sys; from PIL import Image,ImageDraw,ImageFont; import numpy as np
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); bg=(126,126,126); s=Image.open('/root/o/blatt.png').convert('RGB'); k=1.25; W,H=int(1672*k),int(880*k); im=Image.new('RGB',(W,2*H),bg); im.paste(s.crop((0,0,1672,880)).resize((W,H),3),(0,0))
def lab(y,t): d=ImageDraw.Draw(im); b=d.textbbox((26,y+20),t,font=F); d.rectangle((b[0]-12,b[1]-9,b[2]+12,b[3]+9),fill=(20,20,22)); d.text((26,y+20),t,font=F,fill=(245,240,225))
def ink(a): m=np.asarray(a)[...,3]>40; return np.flatnonzero(m.any(0)),np.flatnonzero(m.any(1))
for n,cx in(('f',291),('s',782),('b',1262)):
    a=Image.open(f'/root/w/v_{n}.png'); x,y=ink(a); a=a.crop((x[0],y[0],x[-1]+1,y[-1]+1)); im.paste(a,(int(cx*k-a.width/2),int(H+840*k-a.height)),a)
a=Image.open('/root/w/v_h.png'); x,y=ink(a); a=a.crop((x[0],y[0],x[-1]+1,y[-1]+1)); a=a.rotate(90,expand=True) if a.width>a.height else a; im.paste(a,(int(1545*k-a.width/2),int(H+135*k)),a)
lab(0,'Painting'); lab(H,'3D model'); im.save(sys.argv[1],quality=91)
