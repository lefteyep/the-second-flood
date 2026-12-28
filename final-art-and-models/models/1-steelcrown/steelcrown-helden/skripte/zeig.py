"""labelled result picture: Painting | 3D model | normal game camera, zoomed in"""
import sys
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/footmen/modelle/steelcrown-helden/bilder/'; import os; os.makedirs(D,exist_ok=True)
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
for k,s,n in(('tam','s1','tamrin'),('orv','s2','orvell')):
    a=Image.open(f'mal_{k}.png').convert('RGB'); H=1180; w=round(a.width*H/a.height); a=a.resize((w,H),3)
    g=Image.open(f'/root/{s}/ga.jpg').convert('RGB'); z=Image.open(f'/root/{s}/gb.jpg').convert('RGB'); h2=(H-60)//2
    g=g.crop((560,40,1520,40+round(960*h2/860))).resize((860,h2),3); z=z.crop((500,0,1500,round(1000*h2/860))).resize((860,h2),3)
    m=Image.new('RGB',(w+20+860,H+60),(24,24,26)); d=ImageDraw.Draw(m); m.paste(a,(0,60)); m.paste(g,(w+20,60)); m.paste(z,(w+20,60+h2+60))
    for x,y,t in((16,12,'Painting'),(w//2+16,12,'3D model'),(w+36,12,'3D model in the game, normal camera'),(w+36,60+h2+12,'3D model in the game, zoomed in')): d.text((x,y),t,font=F,fill=(235,232,225))
    m.save(D+n+'-vergleich.jpg',quality=92); print(m.size)
