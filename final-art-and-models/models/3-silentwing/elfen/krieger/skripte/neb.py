"""Vergleich: Malerei oben, Modell unten, beschriftet. neb.py <aus> <Texturstamm> <Blatt> cf cs cb boden m ziel text [pose]"""
import sys,subprocess,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
aus,tex,bl,cf,cs,cb,bo,m,ziel,text=sys.argv[1:11]; R=[tuple(map(int,q.split('-'))) for q in os.environ.get('SPALTEN','40-432,480-698,755-1122').split(',')]; pose=sys.argv[11] if len(sys.argv)>11 else 'a'; cf,cs,cb,bo,m=map(float,(cf,cs,cb,bo,m)); px,W_,Hh,zm=map(float,os.environ.get("RAHMEN","430,1.55,2.16,1.0").split(",")); px=int(px)
r=subprocess.run(['/tmp/bv/bin/python','schau.py','/tmp/ab/w.png',aus+'/netz.npz',os.path.expanduser('~/w/kr/')+aus+'/T_'+tex,','.join(f'{pose}@{d}' for d in (0,-90,180)),'0',str(zm),str(W_),str(Hh),str(px)],env=dict(os.environ,FREI='1'),capture_output=True,text=True); print('\n'.join(l for l in r.stderr.split('\n') if 'Error' in l))
a=cv2.imread('/tmp/ab/w.png',-1).astype('f4'); H,W=a.shape[:2]; bg=np.array([112,112,112.]); al=a[...,3:]/255; md=a[...,:3]*al+bg*(1-al); b=cv2.imread(bl)[...,:3]; s=m*px; b=cv2.resize(b,None,fx=s,fy=s,interpolation=3); y0=int(bo*s-(zm*px+H/2)); M=np.full_like(md,112); z=W/3
for i,c in enumerate((cf,cs,cb)):
    l=max(0,int(c*s-z/2),int(R[i][0]*s)); q=b[max(0,y0):y0+H,l:int(min(c*s+z/2,R[i][1]*s))]; o=max(0,-y0); x=int(z*i+l-(c*s-z/2)); q=q[:H-o,:W-x]; M[o:o+len(q),x:x+q.shape[1]]=q
sep=np.full((56,W,3),40.); I=Image.fromarray(np.vstack([sep,M,sep,md]).clip(0,255).astype('u1')[...,::-1]); d=ImageDraw.Draw(I); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32); d.text((24,9),'PAINTING',font=f,fill=(255,255,255)); d.text((24,56+H+9),text,font=f,fill=(255,220,120)); I.save(ziel,quality=92)
