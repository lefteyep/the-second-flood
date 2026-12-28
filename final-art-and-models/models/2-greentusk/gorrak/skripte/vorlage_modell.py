"""vorlage_modell.py : painting above, 3D model below, labelled, same scale, plain ground"""
from PIL import Image,ImageDraw,ImageFont; import numpy as np
B='/mnt/project-files/footmen/bilder/v3/'; O='/mnt/project-files/footmen/modelle/gorrak/bilder/'; F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); bg=(128,127,127)
def box(a): m=np.asarray(a)[...,3]>40; y=np.flatnonzero(m.sum(1)>2); x=np.flatnonzero(m.sum(0)>2); return x[0],y[0],x[-1],y[-1]
def lab(im,y,t): d=ImageDraw.Draw(im); b=d.textbbox((26,y+20),t,font=F); d.rectangle((b[0]-12,b[1]-9,b[2]+12,b[3]+9),fill=(20,20,22)); d.text((26,y+20),t,font=F,fill=(245,240,225))
s=Image.open(B+'orcs-gorrak-v4-modellblatt.png').convert('RGB'); k=1.25; H=int(880*k); W=int(1500*k); im=Image.new('RGB',(W,2*H),bg); im.paste(s.crop((0,0,1500,880)).resize((W,H),3),(0,0))
for n,cx in(('f',266),('s',745),('b',1226)):
    a=Image.open(f'/root/w/v_{n}.png'); x0,y0,x1,y1=box(a); f=812*k/(y1-y0); a=a.resize((int(a.width*f),int(a.height*f)),3); top=int(H+850*k-y1*f)
    if n=='s': A=np.asarray(a).copy(); g=A[:,:,3]; xs=np.flatnonzero((g[:int(a.height*.55)]>40).any(0)); mx=(xs[0]+xs[-1])/2; w_=int(480*k); x=int(cx*k-mx); l=int(max(0,mx-w_/2)); a=a.crop((l,0,min(a.width,l+w_),a.height)); im.paste(a,(x+l,top),a)
    else: im.paste(a,(int(cx*k-a.width/2),top),a)
lab(im,0,'Painting'); lab(im,H,'3D model'); im.save(O+'gorrak-painting-and-model.jpg',quality=91)
s=Image.open(B+'koepfe-gorrak-b.png').convert('RGB'); im=Image.new('RGB',(1500,1500),bg); im.paste(s.crop((30,200,555,725+62)).resize((750,int(750*587/525)),3).crop((0,0,750,750)),(0,0)); im.paste(s.crop((545,200,1070,725)).resize((750,750),3),(750,0)); im=Image.new('RGB',(1500,1580),bg)
im.paste(s.crop((20,250,570,825)).resize((750,784),3),(0,0)); im.paste(s.crop((549,250,1099,825)).resize((750,784),3),(750,0)); im.paste(bg,(750,300,770,784))
for i,n in enumerate('fs'): a=Image.open(f'/root/w/k_{n}.png').resize((750,750),3); im.paste(a,(750*i,810),a)
lab(im,0,'Painting'); lab(im,790,'3D model'); im.save(O+'gorrak-head-painting-and-model.jpg',quality=91)
