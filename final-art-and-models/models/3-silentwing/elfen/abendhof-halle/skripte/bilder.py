"""Vergleich mit dem Blatt und Uebersicht im Spiel"""
import cv2,numpy as np
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
def schrift(im,L):
    p=Image.fromarray(im[...,::-1]); d=ImageDraw.Draw(p)
    for x,y,t in L: d.text((x,y),t,font=F,fill=(240,238,232),stroke_width=2,stroke_fill=(30,30,30))
    return np.array(p)[...,::-1]
s=cv2.imread('/mnt/project-files/footmen/bilder/v5/elfen/blaetter/ergebnis/8-kaserne-korrektur.png'); m=cv2.imread('/root/h/out/fein.png')
B=[s[:,0:590],s[:,600:1130],s[:,1150:1672]]; b=np.concatenate([cv2.resize(x,(int(x.shape[1]*900/941),900)) for x in B],1)
M=np.concatenate([m[:,i*900+a:i*900+z] for i,(a,z) in enumerate(((60,840),(100,800),(100,800)))],1); w=b.shape[1]; M=cv2.resize(M,(w,int(M.shape[0]*w/M.shape[1])),interpolation=cv2.INTER_AREA)
o=schrift(np.concatenate([b,M],0),[(20,16,'SHEET (the painting)'),(20,916,'3D MODEL (what I built)')]); cv2.imwrite('/root/h/out/vergleich.jpg',o,[1,92])
g=[cv2.imread(f'/root/h/test/aus/kas-{k}.jpg')[0:760,170:930] for k in ('0-1-34','0-2-34','0-3-34','3-ruin-34')]
g=np.concatenate([np.concatenate(g[:2],1),np.concatenate(g[2:],1)]); g=schrift(g,[(16,12,'Stage 1'),(776,12,'Stage 2'),(16,772,'Stage 3'),(776,772,'Destroyed')]); cv2.imwrite('/root/h/out/im-spiel.jpg',g,[1,92])
