"""before/after sheet from the game pictures: python3 gvn.py before_dir after_dir out.jpg"""
import sys
from PIL import Image,ImageDraw,ImageFont
a,b,o=sys.argv[1:4]; f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
C=[('Chief','6.5_2.6',(770,0,1370,800),720),('Masked warrior','6.5_-3.4',(790,240,1110,667),720),('Axe bearer','6.5_-3.4',(0,340,480,790),0),('Archer','6.5_-3.4',(1200,390,1600,790),0)]
def pic(d,k,box,h): return Image.open(f'{d}/{k}.jpg').crop(box).resize((int((box[2]-box[0])*h/(box[3]-box[1])),h),3)
rows=[]
for rs,h in ((C[:2],860),(C[2:],560)):
    t=[]
    for n,k,box,_ in rs:
        for d,l in ((a,'Before'),(b,'After')):
            p=pic(d,k,box,h); w=Image.new('RGB',(p.width,h+44),(24,24,28)); w.paste(p,(0,44)); ImageDraw.Draw(w).text((12,7),f'{n}: {l}',font=f,fill=(240,230,210)); t.append(w)
    r=Image.new('RGB',(sum(x.width for x in t)+8*(len(t)-1),h+44),(24,24,28)); x=0
    for q in t: r.paste(q,(x,0)); x+=q.width+8
    rows.append(r)
W=max(r.width for r in rows); rows=[r.resize((W,int(r.height*W/r.width)),3) for r in rows]
s=Image.new('RGB',(W,sum(r.height for r in rows)+8)); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+8
s.save(o,quality=90); print(s.size)
