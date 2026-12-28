# Vergleich: Malerei oben, Modell unten, beide beschriftet, gleicher Grund. vergleich.sh <aus-Ordner> <ziel.jpg> <Text>
cd ~/w/kr; FREI=1 /tmp/bv/bin/python schau.py /tmp/ab/w.png $1/netz.npz ~/w/kr/$1/T_Krieger 'idle:0@0,idle:0@-90,idle:0@180' 0 1.12 1.75 2.42 400 2>&1 | grep Error
/tmp/bv/bin/python - "$2" "$3" <<'P'
import cv2,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
a=cv2.imread('/tmp/ab/w.png',-1).astype('f4');b=cv2.imread('/tmp/ab/bl/k1.png')[...,:3];s=.00286*400*1.0;H,W=a.shape[:2];bg=np.array([112,112,112.]);al=a[...,3:]/255;m=a[...,:3]*al+bg*(1-al)
b=cv2.resize(b,None,fx=s,fy=s,interpolation=3);y0=int(752*s-(1.12*400+H/2));M=np.full_like(m,112);z=W/3
for i,(c,l,r) in enumerate(((245.5,60,430),(592,480,700),(965,780,1150))):
    x0=int((c-l)*s);q=b[max(0,y0):y0+H,int(l*s):int(r*s)];cx=int(z*(i+.5));o=max(0,-y0);M[o:o+len(q),cx-x0:cx-x0+q.shape[1]]=q
sep=np.full((56,W,3),40.);V=np.vstack([sep,M,sep,m]).clip(0,255).astype('u1');I=Image.fromarray(V[...,::-1]);d=ImageDraw.Draw(I);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
d.text((24,9),'PAINTING (the drawing you chose)',font=f,fill=(255,255,255));d.text((24,56+H+9),sys.argv[2],font=f,fill=(255,220,120));I.save(sys.argv[1],quality=92)
P
