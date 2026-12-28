"""python kbild.py i : parts of the picture for Paulo, sculpt with the mouth as in the calm clips; i = 0 front whole, 1 head front, 2 head left profile, 3 game camera. python kbild.py z OUT : painting on top, 3D model below, labelled"""
import sys,os,numpy as np; from PIL import Image,ImageDraw,ImageFont
BG=(112,110,109); HS='/mnt/project-files/footmen/bilder/v4/dune/paulo/koepfe-rauk.png'
if sys.argv[1]!='z':
    import rauk,sicht; from sdr import *; from rauk import J
    i=int(sys.argv[1]); P=rauk.load()
    import schnauze; schnauze.openj(P,20 if i==0 else 7)
    s,c=sicht.scene(P); u=np.radians(3)
    a={0:lambda:sicht.shot(s,c,*sicht.VW['f'][:4],1.5,'/tmp/kb0.png'),1:lambda:sicht.shot(s,c,(np.cos(u),0,np.sin(u)),(100,0,754-207),200,200,3.6,'/tmp/kb1.png'),2:lambda:sicht.shot(s,c,(0,1,0),(680-585,0,754-207),200,200,3.6,'/tmp/kb2.png').rotate(10,Image.BICUBIC),3:lambda:sicht.shot(s,c,sicht.VW['g'][0],(60,0,300),560,680,1.5,'/tmp/kb3.png')}[i]()
    o=Image.new('RGB',a.size,BG); o.paste(a,(0,0),a); o.save(f'/tmp/kb{i}.jpg',quality=95)
else:
    f=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n); sh=Image.open(HS).convert('RGB'); bl=Image.open(__import__('sicht').SHEET).convert('RGB'); H=720
    top=[bl.crop((-12+12,100,468,780)),sh.crop((12,0,552,594)),sh.crop((535,0,1145,594))]; bot=[Image.open(f'/tmp/kb{i}.jpg') for i in(0,1,2)]; W=[508,720,720]
    def fit(i,w,h): k=min(w/i.width,h/i.height); return i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS)
    o=Image.new('RGB',(sum(W)+80,2*H+170),BG); d=ImageDraw.Draw(o)
    for r,(L,t) in enumerate(((top,'Painting'),(bot,'3D model'))):
        y=r*(H+80); d.text((20,y+18),t,font=f(42),fill=(255,255,255)); x=20
        for i,w in zip(L,W): j=fit(i,w,H); o.paste(j,(x+(w-j.width)//2,y+76)); x+=w+20
    o.save(sys.argv[2],quality=92)
