import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import glob
R=[('Hadrek','Hadrek','Nightsworn','Skull, crown and wax sit as painted'),('Tamrin','Tamrin','Steelcrown','Skin and eyes strong, beard a little clumpy'),('Yrsa','Yrsa','Steelcrown','Skin close, hairline still stiff'),('Iva','Harpoon heroine','Tideshell','Skin and curls good, crown greyer'),('Shezra','Shezra','Greentusk','Close, hair a little wiry'),('Gorrak','Gorrak','Greentusk','Good, but dark and hidden by the helmet'),('Orvell','Orvell','Steelcrown','Mouth open, chin beard black, not grey'),('Maelis','Maelis','Silentwing','Dark stain on the temple, braids like dough'),('Urmok','Urmok','Greentusk','Eyes pale instead of glowing, hair brown, not grey'),('Sunnive','Sunnive','Silentwing','Eyes too wide open, skin smooth, hair flat'),('Selka','Selka','Nightsworn','Brown blotches, black ball in the mouth'),('Thessar','Thessar','Silentwing','Face good, beard and hair like rubber'),('Chief','Bronzehorn chief','Bronzehorn','Hair broken into flat sheets, beard in spikes')]
f=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in p and 'Italic' not in p and 'Oblique' not in p and ('DejaVuSans-' in p or 'Liberation' in p or 'Rubik' in p)][0]
F=lambda s:ImageFont.truetype(f,s)
C=430;G=10;H=C+64;W=3*C+40;hd=110
S=Image.new('RGB',(2*W+20,hd+7*H+10),(24,25,28));d=ImageDraw.Draw(S)
d.text((20,18),'All 13 hero faces, strongest to weakest',font=F(40),fill=(240,236,225)); d.text((20,72),'Left: painting. Middle and right: finished 3D game file, same light for all. White cloth takes the team colour in the game.',font=F(22),fill=(170,170,170))
for k,(n,t,v,txt) in enumerate(R):
    col,row=(0,k) if k<7 else (1,k-7); x0=20+col*W; y0=hd+row*H; a=Image.fromarray(cv2.imread(f'paar_{n}.png')[...,::-1])
    bad=k>=10; d.text((x0,y0+4),f'{k+1}. {t}',font=F(28),fill=(255,150,120) if bad else (240,236,225)); w=d.textlength(f'{k+1}. {t}',font=F(28)); d.text((x0+w+18,y0+11),txt,font=F(21),fill=(180,180,180))
    for i in range(3):
        S.paste(a.crop((700*i,0,700*i+700,700)).resize((C,C),Image.LANCZOS),(x0+i*C+(6 if i else 0),y0+44))
    for i,l in ((0,'Painting'),(1,'3D model')):
        x=x0+i*C+(6 if i else 0); d.rectangle((x,y0+44,x+d.textlength(l,font=F(20))+16,y0+74),fill=(24,25,28)); d.text((x+8,y0+47),l,font=F(20),fill=(240,236,225))
S.save('koepfe-vergleich.jpg',quality=90);print(S.size)
