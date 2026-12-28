"""punkte.py out.jpg titel zeile... : zeile = text|bild:x0,y0,x1,y1|bild:... ; Vorher, Nachher und wenn vorhanden das Gemaelde"""
import sys; from PIL import Image,ImageDraw,ImageFont
F=lambda s,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf',s); bg=(38,37,36); W=1800; H=560; Z=[]
for z in sys.argv[2:]:
    t,*bs=z.split('|'); I=[]
    for b in bs:
        p,c=b.rsplit(':',1); im=Image.open(p).convert('RGBA'); q=Image.new('RGBA',im.size,bg+(255,)); q.alpha_composite(im); im=q.convert('RGB').crop(tuple(map(int,c.split(',')))); I.append(im)
    w=(W-20*(len(I)+1))//len(I); h=min(H,min(round(i.height*w/i.width) for i in I)); o=Image.new('RGB',(W,h+100),bg); d=ImageDraw.Draw(o); d.text((20,8),t,font=F(30),fill=(236,228,214))
    for k,(i,n) in enumerate(zip(I,('Vorher','Nachher','Gemälde'))): s=h/i.height; i=i.resize((round(i.width*s),h),Image.LANCZOS); x=20+k*(w+20)+(w-i.width)//2; o.paste(i,(x,88)); d.text((x,52),n,font=F(24,''),fill=(200,190,175))
    Z.append(o)
o=Image.new('RGB',(W,sum(z.height for z in Z)+10),bg); y=0
for z in Z: o.paste(z,(0,y)); y+=z.height
o.save(sys.argv[1],quality=90); print(o.size)
